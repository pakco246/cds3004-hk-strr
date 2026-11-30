"""Build and execute the project notebook (CDS3004_GroupProject.ipynb).

The notebook is a thin narrative layer over src/: it calls the same functions
that produce the report and slides, so its outputs cannot drift from them.

    python tools/make_notebook.py
"""
from __future__ import annotations

from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "CDS3004_GroupProject.ipynb"

MD = "markdown"
CODE = "code"

cells: list[tuple[str, str]] = [
    (MD, """# Hong Kong's Short-Term Rental Market
### CDS3004 Data Mining — Group Project (CRN 234, 2026/27 Term 1)

**Who supplies it, how it segments, and what actually predicts a premium price.**

| Member | Student ID |
|---|---|
| Wong Ho Man (Leader) | 4298590 |
| Tsang Hau Him | 4456439 |
| Tam Cheuk Ting | 4455966 |
| Chan Pak Hung | 4166955 |
| Ng Ming Hei | 4034009 |

This notebook is the reproducible record of the project. It runs the full pipeline in five stages:

1. **Data** — load and clean the three Inside Airbnb files.
2. **Exploratory analysis** — price distribution, district supply, host concentration.
3. **Segmentation** — K-Means vs Ward vs DBSCAN, k chosen by silhouette.
4. **Classification** — premium price prediction with nested, host-grouped cross-validation.
5. **Feature selection** — mutual information and RFE selectors, then the same nested CV on the subsets.
6. **Association rules** — which attribute and amenity bundles imply a premium listing.

Data source: Inside Airbnb, Hong Kong extract scraped **20 September 2026**
(`data/raw/{listings,calendar,reviews}.csv.gz`). Run time for the whole notebook: about 4 minutes.

> **Reproducibility note.** All randomness is seeded (`RANDOM_STATE = 42`). Every figure and number
> in the report is produced by the same `src/` modules that this notebook calls."""),

    (MD, "## 0. Environment"),
    (CODE, """import sys, pathlib, json
ROOT = pathlib.Path.cwd()
if not (ROOT / "src").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd, numpy as np
pd.set_option("display.width", 160, "display.max_columns", 40)

import config, data, eda, segmentation, classification, feature_selection, rules
from IPython.display import Image, display, Markdown

print("project root :", ROOT)
print("data files   :", [p.name for p in sorted((ROOT/"data"/"raw").glob("*.gz"))])"""),

    (MD, """## 1. Data and cleaning

Three linked files. The listing table is the unit of analysis (one row per listing); the calendar
supplies day-level availability and the review table supplies activity features.

Key cleaning decisions: price is parsed from `"$1,024.33"` to a float; bathrooms from text; amenities
from a free-text list to 20 canonical buckets. **No price-derived variable is ever used as a predictor
of price** — see `data.modelling_matrix`."""),
    (CODE, """df = data.load_listings(verbose=True)
print()
print("Missing values in the columns that matter:")
na = df[["price","bathrooms_text","review_scores_rating","first_review",
         "minimum_nights","beds"]].isna().mean().sort_values(ascending=False)
display((na*100).round(1).to_frame("missing %"))
display(df[["id","district","room_type","price","accommodates","bedrooms",
            "host_listings","number_of_reviews","open_rate_365"]].head(8))"""),

    (MD, """## 2. Exploratory analysis

### 2.1 Price, districts and host concentration"""),
    (CODE, """eda_stats = eda.run()
print()
display(pd.read_csv(config.OUT/"tbl_district_summary.csv").head(10))"""),
    (CODE, """for f in ["fig01_price_distribution.png","fig02_district_supply_price.png",
          "fig03_host_concentration.png"]:
    display(Image(filename=str(config.FIG/f)))"""),
    (MD, """**Reading the result.** 63.0% of listings belong to hosts with ten or more listings; the top 1%
of hosts hold 36.2% of supply; 78.1% of listings sit in three districts. At the same time 43.6% of
listings have never been reviewed — so listing counts and actual short-term rental activity are not the
same quantity."""),

    (MD, """## 3. Segmentation (RQ2)

Ten standardised features, three algorithms, k chosen by silhouette. Hierarchical clustering should
recover roughly the same partition (high ARI); DBSCAN is included as a check on whether the segments are
genuinely separated blobs."""),
    (CODE, """seg_metrics = segmentation.run()
print()
display(pd.read_csv(config.OUT/"tbl_k_selection.csv"))
display(pd.read_csv(config.OUT/"tbl_algorithm_comparison.csv"))"""),
    (CODE, """display(pd.read_csv(config.OUT/"tbl_segment_profiles.csv")
        [["segment","name","n","share","median_price","median_reviews",
          "pro_host_share","entire_share","top_district"]])
for f in ["fig06_k_selection.png","fig07_segment_profiles.png","fig08_segment_map.png"]:
    display(Image(filename=str(config.FIG/f)))"""),
    (MD, """**Interpretation.** Five interpretable segments. The one that matters for the housing argument is
*Budget room blocks (dormant)*: a third of the market, median HK$177 per night, 96% professionally owned,
median zero reviews and a near-total open rate — inventory that is listed but evidently not let."""),

    (MD, """## 4. Classification (RQ3)

Target: `premium` = upper quartile of nightly price (HK$918, 25.1% of priced listings).

**Validation design.** 5,603 priced listings belong to 1,194 hosts (~4.7 each), so random folds leak
host information. The primary estimate uses `StratifiedGroupKFold(5)` grouped on `host_id`, with
hyper-parameters tuned inside each outer fold on `GroupKFold(3)`. The random-fold estimate is computed
alongside so the leakage can be measured rather than assumed."""),
    (CODE, """clf_metrics = classification.run()
print()
res = pd.read_csv(config.OUT/"tbl_model_comparison.csv")
display(res[["model","accuracy","balanced_accuracy","f1","roc_auc",
             "listing_level_cv_f1","leakage_gap_f1"]])"""),
    (CODE, """for f in ["fig10_model_comparison.png","fig11_confusion_matrix.png",
          "fig12_feature_importance.png","fig13_roc.png"]:
    display(Image(filename=str(config.FIG/f)))"""),
    (MD, """**Interpretation.** Gradient boosting is best (grouped nested F1 0.748, ROC-AUC 0.925), and the
host-disjoint hold-out agrees (F1 0.778, AUC 0.917). The gap to the random-fold estimate (0.814) is
**host-level leakage of 6.6 F1 points** — the single most important methodological result in the project.
Permutation importance says capacity dominates and amenities contribute little."""),

    (MD, """## 4b. Feature selection (RQ3)

Permutation importance is *post-hoc*. This step selects features *before* the model is built: mutual
information (filter) and recursive feature elimination with a random forest (wrapper). Then the same
nested, host-grouped cross-validation is re-run on the mutual-information top-20 and top-10 subsets —
same seed, same folds, same hyper-parameter grid — so the cost of reducing the feature set is measured
rather than assumed.

A leakage-free variant recomputes the mutual-information ranking **inside each outer training fold**,
so the selector never sees the rows it must later predict. Both versions are reported."""),
    (CODE, """fs_metrics = feature_selection.run()
print()
display(pd.read_csv(config.OUT/"tbl_feature_selection.csv"))
display(pd.read_csv(config.OUT/"tbl_feature_selection_overlap.csv"))"""),
    (CODE, """display(Image(filename=str(config.FIG/"fig16_feature_selection.png")))"""),
    (MD, """**Interpretation.** The two selectors agree on 16 of the top 20 features (Jaccard 0.67) and on
8 of the top 10; the disagreements are all in the tail. Dropping from 48 to 20 features costs 0.0005 F1
and 0.0115 ROC-AUC — essentially free. Dropping to 10 costs 2.6 F1 points, and the loss falls on the
**premium** class: premium precision falls from 0.798 to 0.755 while standard recall barely moves. The
fold-local version confirms the ordering (top-20 F1 0.729, top-10 F1 0.722), so the conclusion does not
depend on the selection having been made in-sample."""),

    (MD, """## 5. Association rules (RQ4)

Listings become transactions of discretised attributes (price tier, room type, region, host type,
capacity, availability, review activity) plus the amenity buckets present in at least 5% of listings."""),
    (CODE, """rule_metrics = rules.run()
print()
display(pd.read_csv(config.OUT/"tbl_rules_premium.csv").head(8))
display(pd.read_csv(config.OUT/"tbl_rules_budget.csv").head(5))"""),
    (CODE, """for f in ["fig14_rules_scatter.png","fig15_premium_rules.png"]:
    display(Image(filename=str(config.FIG/f)))"""),
    (MD, """**Interpretation.** The strongest premium rule — {5+ guests, entire home, elevator} → premium,
confidence 91.3%, lift 3.66 — and the strongest budget rule — {private room, Hong Kong Island, never
reviewed} → budget, confidence 84.1%, lift 2.52 — recover the same structure that the classifier and the
clustering found, from a third independent method."""),

    (MD, "## 6. Consolidated results"),
    (CODE, """summary = {
    "listings": eda_stats["n_listings"],
    "hosts": eda_stats["n_hosts"],
    "median_price_HKD": eda_stats["price_median"],
    "premium_cutoff_HKD": clf_metrics["premium_threshold_hkd"],
    "listings_held_by_pro_hosts_pct": round(eda_stats["host"]["share_listings_by_pro_hosts"]*100, 1),
    "top1pct_hosts_share_pct": round(eda_stats["host"]["top_1pct_hosts_listing_share"]*100, 1),
    "top3_district_share_pct": round(eda_stats["top3_district_share"]*100, 1),
    "never_reviewed_pct": round(eda_stats["no_review_pct"]*100, 1),
    "segments_k": seg_metrics["chosen_k"],
    "silhouette": seg_metrics["best_silhouette"],
    "best_model": clf_metrics["best_model"],
    "grouped_nested_f1": next(m["f1"] for m in clf_metrics["nested_cv"]
                              if m["model"] == clf_metrics["best_model"]),
    "random_fold_f1": next(m["listing_level_cv_f1"] for m in clf_metrics["nested_cv"]
                           if m["model"] == clf_metrics["best_model"]),
    "holdout_f1": clf_metrics["holdout"]["f1"],
    "holdout_auc": clf_metrics["holdout"]["roc_auc"],
    "feature_selection_overlap_top20": fs_metrics["overlap"]["20"]["n_overlap"],
    "f1_all_features": fs_metrics["cv_fixed_subset"]["full"]["f1"],
    "f1_mi_top20": fs_metrics["cv_fixed_subset"]["mi_top20"]["f1"],
    "f1_mi_top10": fs_metrics["cv_fixed_subset"]["mi_top10"]["f1"],
    "rules_mined": rule_metrics["n_rules"],
}
display(pd.Series(summary, name="value").to_frame())
print("\\nAll artefacts (figures, tables, metrics) are in outputs/ and figures/.")"""),
]


def build():
    nb = nbf.v4.new_notebook()
    nb.cells = [nbf.v4.new_markdown_cell(src) if kind == MD else nbf.v4.new_code_cell(src)
                for kind, src in cells]
    nb.metadata.update({
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    })
    print(f"building notebook with {len(nb.cells)} cells ...")
    client = NotebookClient(nb, timeout=1800, kernel_name="python3",
                            resources={"metadata": {"path": str(ROOT)}})
    client.execute()
    nbf.write(nb, str(OUT))
    print(f"notebook -> {OUT}")


if __name__ == "__main__":
    build()
