"""Unsupervised segmentation of HK short-term rental listings.

Compares K-Means, Ward hierarchical clustering and DBSCAN on the same
standardised feature space, selects k with the silhouette coefficient, and
profiles the resulting market segments.
"""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score,
                             davies_bouldin_score, silhouette_score)
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

from config import CLUSTER_COLORS, FIG, OUT, PLOT_RC, RANDOM_STATE
from data import load_listings

plt.rcParams.update(PLOT_RC)

SEGMENT_FEATURES = [
    "price_log", "accommodates", "bedrooms", "amenity_count",
    "open_rate_365", "number_of_reviews", "host_listings",
    "review_scores_rating", "minimum_nights", "superhost",
]


def build_matrix(df: pd.DataFrame):
    work = df[df["price"].notna()].copy()
    X = work[SEGMENT_FEATURES].copy()
    X["number_of_reviews"] = np.log1p(X["number_of_reviews"])
    X["host_listings"] = np.log1p(X["host_listings"])
    X["minimum_nights"] = X["minimum_nights"].clip(upper=90)
    X = X.fillna(X.median(numeric_only=True))
    X["review_scores_rating"] = X["review_scores_rating"].fillna(
        X["review_scores_rating"].median())
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    return work, X, Xs


def choose_k(Xs: np.ndarray, k_range=range(2, 9)) -> pd.DataFrame:
    rows = []
    for k in k_range:
        km = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE)
        lab = km.fit_predict(Xs)
        rows.append({
            "k": k,
            "inertia": round(float(km.inertia_), 1),
            "silhouette": round(float(silhouette_score(Xs, lab)), 4),
            "calinski_harabasz": round(float(calinski_harabasz_score(Xs, lab)), 1),
            "davies_bouldin": round(float(davies_bouldin_score(Xs, lab)), 4),
        })
    return pd.DataFrame(rows)


def k_selection_figure(scores: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(scores["k"], scores["silhouette"], marker="o", color=CLUSTER_COLORS[0], lw=2)
    best = scores.loc[scores["silhouette"].idxmax()]
    ax.scatter([best["k"]], [best["silhouette"]], s=140, facecolor="none",
               edgecolor=CLUSTER_COLORS[1], lw=2, zorder=5)
    ax.annotate(f"best k={int(best['k'])}\nsilhouette={best['silhouette']:.3f}",
                (best["k"], best["silhouette"]), textcoords="offset points",
                xytext=(12, 6), fontsize=10, color=CLUSTER_COLORS[1])
    ax.set(title="Choosing the number of segments (K-Means)",
           xlabel="k", ylabel="Silhouette coefficient")
    fig.savefig(FIG / "fig06_k_selection.png")
    plt.close(fig)
    return "fig06_k_selection.png"


def compare_algorithms(Xs: np.ndarray, best_k: int) -> pd.DataFrame:
    rows = []
    km = KMeans(n_clusters=best_k, n_init=20, random_state=RANDOM_STATE)
    km_lab = km.fit_predict(Xs)
    rows.append({"algorithm": "K-Means", "n_clusters": best_k,
                 "noise_pct": 0.0,
                 "silhouette": round(float(silhouette_score(Xs, km_lab)), 4),
                 "davies_bouldin": round(float(davies_bouldin_score(Xs, km_lab)), 4)})

    agg = AgglomerativeClustering(n_clusters=best_k, linkage="ward")
    agg_lab = agg.fit_predict(Xs)
    rows.append({"algorithm": "Ward hierarchical", "n_clusters": best_k,
                 "noise_pct": 0.0,
                 "silhouette": round(float(silhouette_score(Xs, agg_lab)), 4),
                 "davies_bouldin": round(float(davies_bouldin_score(Xs, agg_lab)), 4)})

    # DBSCAN radius from the k-distance plot, min_samples = 2 * dimensionality
    min_samples = 2 * Xs.shape[1]
    nn = NearestNeighbors(n_neighbors=min_samples).fit(Xs)
    dist, _ = nn.kneighbors(Xs)
    eps = float(np.percentile(dist[:, -1], 90))
    db = DBSCAN(eps=eps, min_samples=min_samples)
    db_lab = db.fit_predict(Xs)
    mask = db_lab != -1
    sil = float(silhouette_score(Xs[mask], db_lab[mask])) if len(set(db_lab[mask])) > 1 else np.nan
    rows.append({"algorithm": "DBSCAN", "n_clusters": int(len(set(db_lab)) - (1 if -1 in db_lab else 0)),
                 "noise_pct": round(float((~mask).mean() * 100), 1),
                 "silhouette": round(sil, 4) if sil == sil else np.nan,
                 "davies_bouldin": np.nan})
    table = pd.DataFrame(rows)
    table["ari_vs_kmeans"] = [
        1.0,
        round(float(adjusted_rand_score(km_lab, agg_lab)), 4),
        round(float(adjusted_rand_score(km_lab, db_lab)), 4),
    ]
    return table, km_lab


def name_segment(row: pd.Series) -> str:
    """Deterministic, human-readable name from the segment's own profile."""
    if row["median_price"] >= 1000:
        return "Premium entire homes"
    if row["superhost_share"] >= 0.8:
        return "Active superhost listings"
    if row["median_price"] <= 300:
        return "Budget room blocks (dormant)"
    if row["pro_host_share"] >= 0.65:
        return "Small budget operators"
    return "Standard mid-market"


def relabel_by_price(work: pd.DataFrame, labels: np.ndarray) -> np.ndarray:
    """Number segments 0..k-1 from cheapest to most expensive."""
    med = work.assign(_l=labels).groupby("_l")["price"].median().sort_values()
    mapping = {old: new for new, old in enumerate(med.index)}
    return np.array([mapping[x] for x in labels])


def profile_segments(work: pd.DataFrame, labels: np.ndarray) -> tuple[pd.DataFrame, pd.DataFrame]:
    work = work.copy()
    work["segment"] = labels
    agg = work.groupby("segment").agg(
        n=("id", "size"),
        median_price=("price", "median"),
        median_accommodates=("accommodates", "median"),
        median_bedrooms=("bedrooms", "median"),
        median_amenities=("amenity_count", "median"),
        median_open_rate=("open_rate_365", "median"),
        median_reviews=("number_of_reviews", "median"),
        pro_host_share=("is_pro_host", "mean"),
        superhost_share=("superhost", "mean"),
        entire_share=("room_type", lambda s: (s == "Entire home/apt").mean()),
        top_district=("district", lambda s: s.value_counts().index[0]),
    )
    agg["share"] = agg["n"] / agg["n"].sum()
    agg["name"] = agg.apply(name_segment, axis=1)
    agg = agg.round(3)

    # heatmap of standardised means for interpretation
    prof = work.groupby("segment")[SEGMENT_FEATURES].median().astype(float)
    prof_std = (prof - prof.mean()) / prof.std(ddof=0).replace(0, 1)
    return agg, prof_std


def profile_figure(prof_std: pd.DataFrame, agg: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(10, 0.9 * len(prof_std) + 2.2))
    im = ax.imshow(prof_std.values, cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
    ax.set_xticks(range(prof_std.shape[1]))
    ax.set_xticklabels(prof_std.columns, rotation=40, ha="right", fontsize=9.5)
    ax.set_yticks(range(prof_std.shape[0]))
    labels = [f"{agg.loc[i,'name']}\n(n={agg.loc[i,'n']:,}, HK${agg.loc[i,'median_price']:,.0f}/night)"
              for i in prof_std.index]
    ax.set_yticklabels(labels, fontsize=10)
    ax.grid(False)
    for i in range(prof_std.shape[0]):
        for j in range(prof_std.shape[1]):
            ax.text(j, i, f"{prof_std.values[i, j]:.1f}", ha="center", va="center",
                    fontsize=8.5, color="black")
    fig.colorbar(im, ax=ax, label="Median vs. segment average (z-score)", shrink=0.8)
    ax.set_title("What distinguishes each segment (median profiles)", pad=12)
    fig.savefig(FIG / "fig07_segment_profiles.png")
    plt.close(fig)
    return "fig07_segment_profiles.png"


def map_figure(work: pd.DataFrame, labels: np.ndarray, names: dict) -> str:
    work = work.copy()
    work["segment"] = labels
    fig, ax = plt.subplots(figsize=(8, 6.4))
    for s, grp in work.groupby("segment"):
        ax.scatter(grp["longitude"], grp["latitude"], s=9, alpha=0.65,
                   color=CLUSTER_COLORS[s % len(CLUSTER_COLORS)],
                   label=f"{names.get(s, f'S{s}')} (n={len(grp):,})")
    ax.set(title="Geographic footprint of the segments",
           xlabel="Longitude", ylabel="Latitude")
    ax.legend(markerscale=2.2, loc="upper left", fontsize=9)
    ax.set_aspect("equal", adjustable="datalim")
    fig.savefig(FIG / "fig08_segment_map.png")
    plt.close(fig)
    return "fig08_segment_map.png"


def run() -> dict:
    print("[SEGMENTATION]")
    df = load_listings()
    work, X, Xs = build_matrix(df)
    print(f"  clustering matrix: {Xs.shape[0]:,} listings x {Xs.shape[1]} features")

    scores = choose_k(Xs)
    scores.to_csv(OUT / "tbl_k_selection.csv", index=False)
    k_selection_figure(scores)
    best_k = int(scores.loc[scores["silhouette"].idxmax(), "k"])
    print(f"  best k by silhouette = {best_k} (silhouette={scores['silhouette'].max():.3f})")

    table, km_lab = compare_algorithms(Xs, best_k)
    km_lab = relabel_by_price(work, km_lab)
    table.to_csv(OUT / "tbl_algorithm_comparison.csv", index=False)
    print(table.to_string(index=False))

    profiles, prof_std = profile_segments(work, km_lab)
    profiles.to_csv(OUT / "tbl_segment_profiles.csv")

    # district composition by segment: where each segment actually sits
    top_districts = ["Yau Tsim Mong", "Wan Chai", "Central & Western", "Islands", "Other"]
    dz = work.assign(segment=km_lab, district_g=work["district"].where(
        work["district"].isin(top_districts[:-1]), "Other"))
    cross = (pd.crosstab(dz["segment"], dz["district_g"], normalize="index")
               .reindex(columns=top_districts).fillna(0).round(3))
    cross["name"] = profiles["name"]
    cross["n"] = profiles["n"]
    cross.to_csv(OUT / "tbl_segment_districts.csv")
    profile_figure(prof_std, profiles)
    names = profiles["name"].to_dict()
    map_figure(work, km_lab, names)

    # PCA view for the report
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    Z = pca.fit_transform(Xs)
    fig, ax = plt.subplots(figsize=(7.5, 5))
    for s in sorted(set(km_lab)):
        m = km_lab == s
        ax.scatter(Z[m, 0], Z[m, 1], s=7, alpha=0.55,
                   color=CLUSTER_COLORS[s % len(CLUSTER_COLORS)], label=f"S{s}")
    ax.set(title=f"Segments in PCA space ({pca.explained_variance_ratio_.sum():.0%} of variance)",
           xlabel=f"PC1 ({pca.explained_variance_ratio_[0]:.0%})",
           ylabel=f"PC2 ({pca.explained_variance_ratio_[1]:.0%})")
    ax.legend(markerscale=2.5, fontsize=9)
    fig.savefig(FIG / "fig09_pca_segments.png")
    plt.close(fig)

    metrics = {
        "n_clustered": int(Xs.shape[0]),
        "n_features": int(Xs.shape[1]),
        "chosen_k": best_k,
        "silhouette_by_k": scores.set_index("k")["silhouette"].to_dict(),
        "best_silhouette": round(float(scores["silhouette"].max()), 4),
        "algorithm_comparison": table.to_dict(orient="records"),
        "segments": profiles.reset_index().to_dict(orient="records"),
        "pca_variance_explained": round(float(pca.explained_variance_ratio_.sum()), 3),
    }
    (OUT / "metrics_segmentation.json").write_text(json.dumps(metrics, indent=2, default=str))
    print(f"  segments:\n{profiles[['n','share','median_price','pro_host_share','entire_share','top_district']].to_string()}")
    return metrics


if __name__ == "__main__":
    run()
