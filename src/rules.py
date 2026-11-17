"""Association-rule mining: which amenity/attribute bundles imply a premium price.

Each listing becomes a transaction of discretised items (amenity buckets,
room type, region, host type, capacity, review activity, price tier). Apriori
then finds rules, and we focus on rules whose consequent is a price tier.
"""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

from config import (FIG, MIN_CONFIDENCE, MIN_LIFT, MIN_SUPPORT, OUT,
                    PALETTE, PLOT_RC)
from data import load_listings

plt.rcParams.update(PLOT_RC)

AMENITY_MIN_PREVALENCE = 0.05


def build_transactions(df: pd.DataFrame, n_price_tiers: int = 3) -> pd.DataFrame:
    priced = df[df["price"].notna()].copy()
    tiers = pd.qcut(priced["price"], q=[0, 1 / 3, 0.75, 1.0],
                    labels=["Budget", "Mid", "Premium"])
    priced["price_tier"] = tiers

    am_cols = [c for c in priced.columns if c.startswith("am_")]
    keep = [c for c in am_cols if priced[c].mean() >= AMENITY_MIN_PREVALENCE]

    def items(row) -> list[str]:
        out = [f"Price={row['price_tier']}",
               f"Room={row['room_type'].replace(' home/apt', '')}",
               f"Region={row['region']}",
               f"Host={'Professional' if row['is_pro_host'] else 'Small'}",
               f"Superhost={'Yes' if row['superhost'] else 'No'}",
               f"Capacity={'1-2' if row['accommodates'] <= 2 else ('3-4' if row['accommodates'] <= 4 else '5+')}",
               f"Open={'Low' if row['open_rate_365'] < 0.5 else 'High'}"]
        nrev = row["number_of_reviews"]
        out.append("Reviews=None" if nrev == 0 else ("Reviews=1-9" if nrev < 10 else "Reviews=10+"))
        for c in keep:
            if row[c] == 1:
                out.append(c.replace("am_", ""))
        return out

    records = [items(r) for _, r in priced.iterrows()]
    te = TransactionEncoder()
    arr = te.fit(records).transform(records, sparse=False)
    return priced, pd.DataFrame(arr, columns=te.columns_, index=priced.index)


def mine(onehot: pd.DataFrame, min_support: float = MIN_SUPPORT):
    itemsets = apriori(onehot, min_support=min_support, use_colnames=True,
                       max_len=4, low_memory=False)
    rules = association_rules(itemsets, metric="confidence",
                              min_threshold=MIN_CONFIDENCE, num_itemsets=len(itemsets))
    rules = rules[(rules["lift"] >= MIN_LIFT) & (rules["confidence"] >= MIN_CONFIDENCE)]
    rules["antecedent"] = rules["antecedents"].apply(lambda s: " + ".join(sorted(s)))
    rules["consequent"] = rules["consequents"].apply(lambda s: " + ".join(sorted(s)))
    rules = rules.sort_values(["lift", "confidence"], ascending=False)
    return itemsets, rules


def scatter_figure(rules: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    sc = ax.scatter(rules["support"] * 100, rules["confidence"] * 100,
                    c=rules["lift"], cmap="viridis", s=22, alpha=0.75)
    fig.colorbar(sc, ax=ax, label="Lift")
    ax.set(title=f"{len(rules):,} rules above lift {MIN_LIFT} (support vs. confidence)",
           xlabel="Support (%)", ylabel="Confidence (%)")
    fig.savefig(FIG / "fig14_rules_scatter.png")
    plt.close(fig)
    return "fig14_rules_scatter.png"


def premium_rules_figure(top: pd.DataFrame) -> str:
    top = top.iloc[::-1]          # strongest rule at the top of the chart
    labels = [f"{a}  ==>  {c}" for a, c in zip(top["antecedent"], top["consequent"])]
    fig, ax = plt.subplots(figsize=(10.5, 0.42 * len(top) + 2.2))
    y = np.arange(len(top))
    ax.barh(y, top["lift"], color=PALETTE[1], alpha=0.85)
    ax.axvline(1.0, color="grey", ls=":")
    for i, (lift, conf, sup) in enumerate(zip(top["lift"], top["confidence"], top["support"])):
        ax.text(lift + 0.02, i, f"lift {lift:.2f} | conf {conf:.0%} | sup {sup:.1%}",
                va="center", fontsize=8.5)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.5)
    ax.set_xlim(1.0, max(top["lift"]) * 1.28)
    ax.set(title="Rules that imply a premium listing", xlabel="Lift over random co-occurrence")
    fig.savefig(FIG / "fig15_premium_rules.png")
    plt.close(fig)
    return "fig15_premium_rules.png"


def run() -> dict:
    print("[ASSOCIATION RULES]")
    df = load_listings()
    priced, onehot = build_transactions(df)
    print(f"  transactions: {onehot.shape[0]:,} listings x {onehot.shape[1]} items")
    print(f"  mean items per listing: {onehot.sum(axis=1).mean():.1f}")

    itemsets, rules = mine(onehot)
    print(f"  frequent itemsets: {len(itemsets):,}; rules kept: {len(rules):,}")

    rules_out = rules[["antecedent", "consequent", "support", "confidence", "lift"]].round(4)
    rules_out.to_csv(OUT / "tbl_rules_all.csv", index=False)
    scatter_figure(rules)

    # Keep only rules with a single-item consequent: multi-item consequents
    # ("Price=Premium + Kitchen") duplicate the same finding several times and
    # are much harder to read in a report.
    single = rules[rules["consequents"].apply(len) == 1]
    prem = single[single["consequent"] == "Price=Premium"].head(12)
    budget = single[single["consequent"] == "Price=Budget"].head(8)
    prem.to_csv(OUT / "tbl_rules_premium.csv", index=False)
    budget.to_csv(OUT / "tbl_rules_budget.csv", index=False)
    if len(prem):
        premium_rules_figure(prem)

    metrics = {
        "n_transactions": int(onehot.shape[0]),
        "n_items": int(onehot.shape[1]),
        "mean_items_per_listing": round(float(onehot.sum(axis=1).mean()), 2),
        "n_frequent_itemsets": int(len(itemsets)),
        "n_rules": int(len(rules)),
        "n_single_consequent_rules": int((rules["consequents"].apply(len) == 1).sum()),
        "params": {"min_support": MIN_SUPPORT, "min_confidence": MIN_CONFIDENCE,
                   "min_lift": MIN_LIFT, "max_len": 4},
        "top_premium_rules": prem.round(4).to_dict(orient="records"),
        "top_budget_rules": budget.round(4).to_dict(orient="records"),
        "overall_top_rules": rules_out.head(10).to_dict(orient="records"),
    }
    (OUT / "metrics_rules.json").write_text(json.dumps(metrics, indent=2, default=str))
    print("\n  top premium rules:")
    print(prem[["antecedent", "confidence", "lift", "support"]].to_string(index=False))
    return metrics


if __name__ == "__main__":
    run()
