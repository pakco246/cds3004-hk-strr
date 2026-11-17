"""Exploratory analysis: descriptive statistics and the EDA figures."""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import FIG, OUT, PALETTE, PLOT_RC
from data import load_calendar_summary, load_listings, load_review_summary

plt.rcParams.update(PLOT_RC)


def _save(fig, name: str) -> str:
    path = FIG / name
    fig.savefig(path)
    plt.close(fig)
    print(f"  figure -> {name}")
    return str(path)


def price_distribution(df: pd.DataFrame, threshold: float) -> str:
    priced = df["price"].dropna()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    fig.subplots_adjust(wspace=0.26)
    axes[0].hist(priced.clip(upper=priced.quantile(0.99)), bins=50, color=PALETTE[0], alpha=0.85)
    axes[0].set(title="Raw price (HK$)",
                xlabel="HK$ per night", ylabel="Listings")
    axes[0].axvline(threshold, color=PALETTE[1], ls="--", lw=1.6,
                    label=f"Premium cut-off HK${threshold:,.0f}")
    axes[0].legend()
    axes[1].hist(np.log1p(priced), bins=50, color=PALETTE[2], alpha=0.85)
    axes[1].set(title="log(1 + price)",
                xlabel="log(1 + HK$ per night)", ylabel="Listings")
    fig.suptitle("Nightly price is strongly right-skewed", y=1.02, fontsize=14, fontweight="bold")
    return _save(fig, "fig01_price_distribution.png")


def district_summary(df: pd.DataFrame) -> pd.DataFrame:
    g = (df.groupby("district")
           .agg(listings=("id", "size"),
                median_price=("price", "median"),
                pro_host_share=("is_pro_host", "mean"),
                entire_share=("room_type", lambda s: (s == "Entire home/apt").mean()))
           .sort_values("listings", ascending=False))
    g["share_of_market"] = g["listings"] / g["listings"].sum()
    g = g.round(3)
    g.to_csv(OUT / "tbl_district_summary.csv")
    return g


def district_figure(g: pd.DataFrame) -> str:
    top = g.head(12).iloc[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    fig.subplots_adjust(wspace=0.45)
    axes[0].barh(top.index, top["listings"], color=PALETTE[0])
    axes[0].set(title="Listings by district", xlabel="Number of listings")
    axes[0].set_xlim(0, top["listings"].max() * 1.18)
    for i, v in enumerate(top["listings"]):
        axes[0].text(v + 25, i, f"{v:,}", va="center", fontsize=9)
    axes[1].barh(top.index, top["median_price"], color=PALETTE[1])
    axes[1].set(title="Median nightly price by district", xlabel="HK$ per night")
    axes[1].set_yticklabels([])
    for i, v in enumerate(top["median_price"]):
        if pd.notna(v):
            axes[1].text(v + 12, i, f"{v:,.0f}", va="center", fontsize=9)
    fig.suptitle("Supply is concentrated in three districts; median price spans 5x",
                 y=1.02, fontsize=14, fontweight="bold")
    return _save(fig, "fig02_district_supply_price.png")


def host_concentration(df: pd.DataFrame) -> dict:
    counts = df["host_id"].value_counts()
    portfolio = df.groupby("host_id").size()
    share_pro = float(df["is_pro_host"].mean())
    # cumulative share of listings by host size (largest first)
    ordered = portfolio.sort_values(ascending=False)
    cum = ordered.cumsum() / ordered.sum()

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    bins = [0, 1, 2, 4, 9, 19, 49, 99, 1000]
    labels = ["1", "2", "3-4", "5-9", "10-19", "20-49", "50-99", "100+"]
    cut = pd.cut(df["host_listings"], bins=bins, labels=labels, right=True)
    vc = cut.value_counts().reindex(labels)
    axes[0].bar(vc.index, vc.values, color=PALETTE[0])
    axes[0].set(title="Listings by host portfolio size", ylabel="Listings", xlabel="Listings per host")
    axes[0].tick_params(axis="x", rotation=35)
    for i, v in enumerate(vc.values):
        axes[0].text(i, v + 30, f"{v:,}", ha="center", fontsize=9)

    axes[1].plot(np.arange(1, len(cum) + 1) / len(cum), cum.values, color=PALETTE[1], lw=2)
    axes[1].plot([0, 1], [0, 1], ls=":", color="grey", label="Perfect equality")
    axes[1].set(title="Cumulative share of listings by host rank",
                xlabel="Top x% of hosts", ylabel="Share of all listings")
    axes[1].legend(loc="lower right")
    fig.suptitle(f"{len(counts):,} hosts own {len(df):,} listings — "
                 f"{share_pro:.0%} of listings sit with hosts holding 10+",
                 y=1.03, fontsize=13.5, fontweight="bold")
    _save(fig, "fig03_host_concentration.png")

    top1_share = float(ordered.head(max(1, int(len(ordered) * 0.01))).sum() / ordered.sum())
    return {
        "n_hosts": int(len(counts)),
        "n_listings": int(len(df)),
        "listings_per_host_mean": round(float(len(df) / len(counts)), 2),
        "share_listings_by_pro_hosts": round(share_pro, 4),
        "top_1pct_hosts_listing_share": round(top1_share, 4),
        "max_listings_one_host": int(ordered.max()),
    }


def amenity_prevalence(df: pd.DataFrame) -> str:
    cols = [c for c in df.columns if c.startswith("am_")]
    prev = df[cols].mean().sort_values(ascending=False)
    prev.index = [c.replace("am_", "") for c in prev.index]
    prev = prev.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.barh(prev.index, prev.values * 100, color=PALETTE[2])
    ax.set(title="Amenity prevalence across listings", xlabel="% of listings")
    for i, v in enumerate(prev.values * 100):
        ax.text(v + 0.8, i, f"{v:.0f}%", va="center", fontsize=9)
    ax.set_xlim(0, 108)
    return _save(fig, "fig04_amenity_prevalence.png")


def availability_seasonality() -> str:
    cal = load_calendar_summary()
    m = cal["by_month"]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(m["month"], m["available_rate"] * 100, marker="o", color=PALETTE[0], lw=2)
    ax.set(title="Share of listings shown as available, by month",
           ylabel="% of listing-days available", xlabel="Month")
    ax.tick_params(axis="x", rotation=45)
    return _save(fig, "fig05_availability_seasonality.png")


def correlation_with_price(df: pd.DataFrame) -> pd.DataFrame:
    num = ["accommodates", "bedrooms", "beds", "bathrooms", "amenity_count",
           "n_amenity_buckets", "minimum_nights", "availability_365",
           "number_of_reviews", "reviews_per_month_calc", "host_listings",
           "superhost", "desc_len", "review_scores_rating", "review_scores_location"]
    priced = df[df["price"].notna()]
    corr = (priced[num + ["price_log"]].corr()["price_log"]
            .drop("price_log").sort_values(key=abs, ascending=False))
    out = corr.round(3).to_frame("corr_with_log_price")
    out.to_csv(OUT / "tbl_price_correlations.csv")
    return out


def run() -> dict:
    print("[EDA]")
    df = load_listings(verbose=True)
    priced = df["price"].dropna()
    threshold = float(priced.quantile(0.75))

    price_distribution(df, threshold)
    g = district_summary(df)
    district_figure(g)
    host_stats = host_concentration(df)
    amenity_prevalence(df)
    availability_seasonality()
    corr = correlation_with_price(df)

    rev = load_review_summary()
    stats = {
        "n_listings": int(len(df)),
        "n_hosts": int(df["host_id"].nunique()),
        "n_districts": int(df["district"].nunique()),
        "price_missing_pct": round(float(df["price"].isna().mean()), 4),
        "price_median": round(float(priced.median()), 2),
        "price_mean": round(float(priced.mean()), 2),
        "price_p75": round(threshold, 2),
        "price_p95": round(float(priced.quantile(0.95)), 2),
        "price_max": round(float(priced.max()), 2),
        "room_type_mix": {k: int(v) for k, v in df["room_type"].value_counts().items()},
        "entire_share": round(float((df["room_type"] == "Entire home/apt").mean()), 4),
        "no_review_pct": round(float(df["first_review"].isna().mean()), 4),
        "median_reviews": int(df["number_of_reviews"].median()),
        "top3_district_share": round(float(g["listings"].head(3).sum() / g["listings"].sum()), 4),
        "top3_districts": g.index[:3].tolist(),
        "n_reviews_file": int(rev["n_reviews_file"].sum()),
        "mean_comment_len": round(float(rev["mean_comment_len"].mean()), 1),
        "host": host_stats,
        "top_price_correlations": corr.head(6).to_dict(),
    }
    (OUT / "metrics_eda.json").write_text(json.dumps(stats, indent=2))
    print(f"  -> {OUT/'metrics_eda.json'}")
    return stats


if __name__ == "__main__":
    s = run()
    print(json.dumps({k: v for k, v in s.items() if k != "top_price_correlations"}, indent=2)[:1200])
