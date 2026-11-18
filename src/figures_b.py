"""Simplified figures used only by the Version-B (presentation) deck.

Each chart answers one spoken sentence, with as little reading as possible:
  figB1  five segments, bar length = share of market
  figB2  same models scored two ways (the leakage story)
  figB3  top six price drivers, in plain language
  figB4  four association rules, by lift
"""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import FIG, OUT, PALETTE, PLOT_RC

plt.rcParams.update(PLOT_RC)

SHORT_NAME = {
    "Budget room blocks (dormant)": "Budget rooms\n(dormant)",
    "Small budget operators": "Small budget\noperators",
    "Standard mid-market": "Standard\nmid-market",
    "Active superhost listings": "Active\nsuperhosts",
    "Premium entire homes": "Premium\nentire homes",
}

FEATURE_LABEL = {
    "accommodates": "How many guests fit",
    "minimum_nights": "Minimum nights required",
    "room_type": "Room type (whole flat vs room)",
    "host_listings": "Host's number of listings",
    "days_since_last_review": "Days since last review",
    "district": "District",
}


def fig_segments() -> str:
    seg = json.loads((OUT / "metrics_segmentation.json").read_text())["segments"]
    df = pd.DataFrame(seg).sort_values("median_price")
    labels = [SHORT_NAME.get(n, n) for n in df["name"]]
    colors = [PALETTE[1] if "dormant" in n else PALETTE[0] for n in df["name"]]

    fig, ax = plt.subplots(figsize=(12.2, 4.4))
    bars = ax.barh(labels, df["share"] * 100, color=colors, height=0.62)
    for bar, (_, row) in zip(bars, df.iterrows()):
        ax.text(bar.get_width() + 0.8, bar.get_y() + bar.get_height() / 2,
                f"{row['share']*100:.0f}% of listings   ·   HK${row['median_price']:,.0f}/night"
                f"   ·   {row['median_reviews']:.0f} "
                f"{'review' if row['median_reviews'] == 1 else 'reviews'}",
                va="center", fontsize=10.5)
    ax.set_xlim(0, df["share"].max() * 100 * 1.9)
    ax.set_xlabel("Share of all listings in the market (%)")
    ax.set_title("Five kinds of listings — bar length = share of the market",
                 pad=12, fontsize=13)
    ax.tick_params(axis="y", labelsize=11)
    fig.savefig(FIG / "figB1_segments.png")
    plt.close(fig)
    return "figB1_segments.png"


def fig_leakage() -> str:
    res = pd.DataFrame(json.loads((OUT / "metrics_classification.json").read_text())["nested_cv"])
    short = {"Logistic regression": "Logistic\nregression", "Decision tree": "Decision\ntree",
             "Random forest": "Random\nforest", "Gradient boosting": "Gradient\nboosting"}
    labels = [short.get(m, m) for m in res["model"]]
    idx = range(len(res))
    fig, ax = plt.subplots(figsize=(12.2, 4.4))
    w = 0.36
    b1 = ax.bar([i - w / 2 for i in idx], res["listing_level_cv_f1"], w,
                label="Random split  (the easy, wrong way)", color=PALETTE[3])
    b2 = ax.bar([i + w / 2 for i in idx], res["f1"], w,
                label="Split by host  (the honest way)", color=PALETTE[0])
    for bars in (b1, b2):
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.006,
                    f"{bar.get_height():.2f}", ha="center", fontsize=10)
    ax.set_xticks(list(idx))
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylim(0.6, 0.95)
    ax.set_ylabel("F1 score")
    ax.legend(loc="upper left", fontsize=9.5)
    ax.set_title("Same four models, scored two different ways", pad=12, fontsize=13)
    fig.savefig(FIG / "figB2_leakage.png")
    plt.close(fig)
    return "figB2_leakage.png"


def fig_drivers() -> str:
    imp = pd.read_csv(OUT / "tbl_feature_importance.csv").head(6).iloc[::-1]
    imp["label"] = imp["feature"].map(lambda f: FEATURE_LABEL.get(f, f))
    fig, ax = plt.subplots(figsize=(12.2, 4.2))
    ax.barh(imp["label"], imp["importance"], color=PALETTE[0], height=0.6)
    for i, v in enumerate(imp["importance"]):
        ax.text(v + 0.0015, i, f"{v:.3f}", va="center", fontsize=10.5)
    ax.set_xlim(0, imp["importance"].max() * 1.22)
    ax.set_xlabel("How much the model relies on it (drop in ROC-AUC when shuffled)")
    ax.set_title("What actually moves the price", pad=12, fontsize=13)
    ax.tick_params(axis="y", labelsize=11)
    fig.savefig(FIG / "figB3_drivers.png")
    plt.close(fig)
    return "figB3_drivers.png"


PLAIN = {
    "Capacity=5+": "5+ guests",
    "Room=Entire": "whole flat",
    "Room=Private room": "private room",
    "Room=Shared room": "shared room",
    "Elevator": "elevator",
    "Kitchen": "kitchen",
    "Washer/dryer": "washer",
    "Self check-in": "self check-in",
    "Balcony/view": "balcony or view",
    "Long-term stays": "long stays allowed",
    "Reviews=None": "no reviews",
    "Reviews=10+": "many reviews",
    "Host=Professional": "professional host",
    "Region=Hong Kong Island": "Hong Kong Island",
    "Region=Kowloon": "Kowloon",
    "Region=New Territories": "New Territories",
    "Open=High": "calendar wide open",
    "Superhost=Yes": "superhost",
    "Price=Premium": "expensive",
    "Price=Budget": "cheap",
}


def plain_rule(antecedent: str, consequent: str) -> str:
    parts = [PLAIN.get(x.strip(), x.strip()) for x in antecedent.split(" + ")]
    return "  +  ".join(parts) + "\n\u2192 " + PLAIN.get(consequent, consequent)


def fig_rules() -> str:
    rul = json.loads((OUT / "metrics_rules.json").read_text())
    rows = []
    for r in rul["top_premium_rules"][:2] + rul["top_budget_rules"][:2]:
        rows.append((r["antecedent"], r["consequent"], r["confidence"], r["lift"]))
    df = pd.DataFrame(rows, columns=["antecedent", "consequent", "confidence", "lift"])
    df = df.sort_values("lift")
    labels = [plain_rule(a, c) for a, c in zip(df["antecedent"], df["consequent"])]
    colors = [PALETTE[1] if "Budget" in c else PALETTE[0] for c in df["consequent"]]

    fig, ax = plt.subplots(figsize=(12.4, 4.6))
    bars = ax.barh(labels, df["lift"], color=colors, height=0.55)
    for bar, (_, row) in zip(bars, df.iterrows()):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                f"right {row['confidence']*100:.0f}% of the time  \u00b7  {row['lift']:.1f}\u00d7 "
                f"better than guessing", va="center", fontsize=10.5)
    ax.axvline(1.0, color="grey", ls=":")
    ax.set_xlim(1.0, df["lift"].max() * 1.72)
    ax.set_xlabel("Lift  (1.0 = no better than guessing)")
    ax.set_title("What an expensive listing looks like — and what a cheap one looks like",
                 pad=12, fontsize=13)
    ax.tick_params(axis="y", labelsize=10.5)
    fig.savefig(FIG / "figB4_rules.png")
    plt.close(fig)
    return "figB4_rules.png"


def run() -> None:
    for fn in (fig_segments, fig_leakage, fig_drivers, fig_rules):
        print("  ", fn())


if __name__ == "__main__":
    run()


def fig_map_wide() -> str:
    """Wide version of the segment map, sized for the team deck's map slot."""
    from sklearn.cluster import KMeans

    import segmentation as sg
    from data import load_listings

    plt.rcParams.update(PLOT_RC)
    df = load_listings()
    work, X, Xs = sg.build_matrix(df)
    lab = KMeans(n_clusters=5, n_init=20, random_state=42).fit_predict(Xs)
    lab = sg.relabel_by_price(work, lab)
    profiles, _ = sg.profile_segments(work, lab)
    names = profiles["name"].to_dict()

    palette = {
        "Budget room blocks (dormant)": "#DC2626",
        "Small budget operators": "#ED7D31",
        "Standard mid-market": "#0F2942",
        "Active superhost listings": "#2E8B7F",
        "Premium entire homes": "#6A3D9A",
    }
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    for s in sorted(set(lab), key=lambda x: names.get(x, "")):
        m = lab == s
        nm = names.get(s, f"S{s}")
        ax.scatter(work["longitude"].values[m], work["latitude"].values[m],
                   s=13, alpha=0.6, linewidths=0,
                   color=palette.get(nm, "#64748B"),
                   label=f"{nm} (n={m.sum():,})")
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlim(113.84, 114.42)
    ax.set(xlabel="Longitude", ylabel="Latitude")
    ax.tick_params(labelsize=13)
    ax.xaxis.label.set_size(13)
    ax.yaxis.label.set_size(13)
    ax.legend(markerscale=2.2, fontsize=9.5, loc="upper left", frameon=True, framealpha=0.92)
    fig.savefig(FIG / "figB5_map_wide.png")
    plt.close(fig)
    return "figB5_map_wide.png"
