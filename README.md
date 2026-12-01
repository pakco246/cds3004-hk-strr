# Hong Kong's Short-Term Rental Market

**CDS3004 Data Mining — Group Project (CRN 234, 2026/27 Term 1)**
Lingnan University · School of Data Science

> **GitHub repository:** https://github.com/pakco246/cds3004-hk-strr

Who supplies Hong Kong's short-term rental market, how does it segment, and what actually predicts a
premium nightly price? We answer this with three linked Inside Airbnb files for Hong Kong
(6,614 listings, 1,533 hosts, 2.41 M calendar records, 122,715 reviews) using clustering,
classification with nested host-grouped cross-validation, and association rule mining.

---

## Headline findings

| # | Finding | Evidence |
|---|---|---|
| 1 | **The market is professional, not peer-to-peer.** 63.0% of listings belong to hosts holding 10+ listings; the top 1% of hosts hold 36.2% of supply; the largest single account holds 344 listings. | Figure 3, host concentration |
| 2 | **Supply is geographically concentrated.** 78.1% of listings sit in Yau Tsim Mong, Wan Chai and Central & Western — the three densest, most expensive districts. | Figure 2 |
| 3 | **A third of the market is dormant.** The "Budget room blocks" segment is 33.1% of listings at a median HK$177/night, 96% professionally owned, with a median of zero reviews. | Figure 5, Table 4.1 |
| 4 | **Capacity and unit type drive price, amenities barely matter.** Predicting the premium tier (top quartile, HK$918+) reaches F1 0.748 / ROC-AUC 0.925 on *unseen hosts*; capacity is ~3x the next most important feature. | Table 4.3, Figure 7 |
| 5 | **Random 5-fold CV overstates performance by 6.6 F1 points** because listings nest inside hosts. Grouping folds by `host_id` removes the leak. | Table 4.3, Section 3.2 |
| 6 | **Feature selection is nearly free down to 20 features and costly at 10.** Mutual information and random-forest RFE agree on 16 of the top 20; dropping to 20 features costs 0.0005 F1, dropping to 10 costs 2.6 F1 points and lands the loss on the premium class. | Tables 4.6–4.7 |
| 7 | **Three independent methods agree**: {5+ guests, entire home, elevator} → premium at 91.3% confidence, lift 3.66; {private room, Hong Kong Island, never reviewed} → budget at 84.1%, lift 2.52. | Table 4.5, Figure 8 |

---

## Repository layout

```
.
├── README.md
├── CDS3004_GroupProject.ipynb      # executed notebook: the full analysis, with outputs
├── requirements.txt
├── data/
│   └── raw/                        # not committed — run src/download_data.py
├── src/
│   ├── config.py                   # paths, constants, amenity buckets, plot style
│   ├── data.py                     # loading, cleaning, feature engineering, leakage guard
│   ├── eda.py                      # descriptive stats + Figures 2, 3, 4, 9
│   ├── segmentation.py             # K-Means / Ward / DBSCAN, Figures 1, 5, 6
│   ├── classification.py           # nested host-grouped CV, Figures 7, 10
│   ├── feature_selection.py        # MI + RFE selectors, feature-subset CV, Tables 4.6–4.7
│   ├── rules.py                    # Apriori, Figure 8
│   ├── download_data.py            # fetch the three source files
│   ├── run_all.py                  # runs the whole pipeline (~4 min)
│   ├── build_slides.py             # regenerates the presentation from outputs/
│   ├── build_report.py             # regenerates the report PDF from outputs/
│   └── predict.py                  # deliverable model: score one raw listing for the premium tier
├── tools/
│   ├── make_notebook.py            # rebuilds and executes the notebook
│   └── mock_render.py              # layout preview for the .pptx
├── figures/                        # all figures (PNG, 200 dpi)
├── outputs/                        # tables (CSV) and metrics (JSON) for every number quoted
├── report/CDS3004_GroupProject_Report.pdf
├── slides/
│   ├── CDS3004_TeamDeck_CORRECTED.pptx   # the 27-slide team deck as presented
│   └── CDS3004_GroupProject_Presentation_vB.pptx   # 20-slide simplified version
└── docs/
    ├── agent_trajectories.md       # per-member agent-use record (course requirement)
    └── trajectories/               # the individual session records linked from it
```

---

## Reproduce

```bash
# 1. install
python -m pip install -r requirements.txt

# 2. get the data (~22 MB, Inside Airbnb, scrape of 2026-09-20)
python src/download_data.py

# 3. run everything: EDA, segmentation, classification, rules, figures, tables, metrics
python src/run_all.py

# 4. (optional) rebuild the deliverables from the saved outputs
python src/build_report.py
python src/build_slides.py
python tools/make_notebook.py

# 5. (optional) use the delivered model on three real listings
python src/predict.py
```

Expected runtime: about 4 minutes on a laptop (the nested cross-validation dominates).
Everything is seeded with `RANDOM_STATE = 42`.

The notebook `CDS3004_GroupProject.ipynb` is already executed, so it can be read without running
anything.

---

## Method summary

**Data.** Three Inside Airbnb files. Price is parsed from `"$1,024.33"`; bathrooms from free text;
amenities from a free-text list into 20 canonical buckets; 2.41 M calendar rows aggregated into a
per-listing open rate. **No price-derived variable is ever used as a predictor of price.**

**Segmentation (RQ2).** Ten standardised features. K-Means, Ward hierarchical clustering and DBSCAN
compared on the same matrix; k chosen by silhouette over k = 2…8 with Calinski-Harabasz and
Davies-Bouldin reported. K-Means k = 5 (silhouette 0.310); Ward agrees (ARI 0.739), DBSCAN collapses
to two clusters with 3.1% noise (ARI 0.249).

**Classification (RQ3).** Target: upper price quartile (HK$918, 25.1% positive). Logistic regression,
decision tree, random forest and gradient boosting. Validation:
`StratifiedGroupKFold(5)` **grouped on `host_id`**, hyper-parameters tuned on an inner `GroupKFold(3)`
only, and a final 20% of *hosts* held out. The random-fold estimate is reported too, to measure the
leakage (6.6 F1 points).

**Feature selection (RQ3).** Two selectors on the premium target — mutual information (filter) and
recursive feature elimination with a random forest (wrapper). They agree on 16 of the top 20 features
(Jaccard 0.67); the disagreements are all in the tail. The same nested, host-grouped CV was then re-run
on the mutual-information top-20 and top-10 subsets, with the identical seed and folds: 20 features cost
essentially nothing (F1 0.748 → 0.747, ROC-AUC 0.925 → 0.914), 10 features cost 2.6 F1 points, and the
loss falls on the **premium** class (precision −4.3 points). A leakage-free variant recomputes the
ranking inside each training fold and confirms the ordering (top-20 F1 0.729, top-10 F1 0.722).

**Association rules (RQ4).** Listings as transactions of discretised attributes + amenities present in
≥ 5% of listings (38 items, 14.2 items per listing). Apriori, min support 0.05, confidence ≥ 0.55,
lift ≥ 1.20, single-item consequents.

---

## Results at a glance

| Model (nested, host-grouped CV) | Accuracy | Balanced acc. | F1 | ROC-AUC | Random-fold F1 |
|---|---|---|---|---|---|
| Logistic regression | 0.837 | 0.830 | 0.715 | 0.911 | 0.754 |
| Decision tree | 0.844 | 0.814 | 0.708 | 0.868 | 0.742 |
| Random forest | 0.874 | 0.827 | 0.744 | 0.927 | 0.807 |
| **Gradient boosting** | **0.881** | **0.822** | **0.748** | **0.925** | 0.814 |

Host-disjoint hold-out for the tuned gradient-boosting model: accuracy 86.0%, F1 0.778, ROC-AUC 0.917.

| Feature set (same nested host-grouped CV, same folds) | k | Accuracy | F1 | ROC-AUC | Premium precision | Premium recall |
|---|---|---|---|---|---|---|
| All features | 48 | 0.8810 | 0.7476 | 0.9251 | 0.7981 | 0.7032 |
| MI top-20 | 20 | 0.8806 | 0.7471 | 0.9136 | 0.7968 | 0.7032 |
| MI top-10 | 10 | 0.8663 | 0.7219 | 0.8967 | 0.7547 | 0.6918 |

| Segment | n | Share | Median price | Median reviews | Pro-host share |
|---|---|---|---|---|---|
| Budget room blocks (dormant) | 1,854 | 33.1% | HK$177 | 0 | 96% |
| Small budget operators | 215 | 3.8% | HK$447 | 1 | 74% |
| Standard mid-market | 2,314 | 41.3% | HK$597 | 4 | 54% |
| Active superhost listings | 651 | 11.6% | HK$700 | 39 | 41% |
| Premium entire homes | 569 | 10.2% | HK$1,530 | 5 | 34% |

---

## Limitations

One snapshot (20 Sep 2026), so no supply dynamics. Prices are asking prices, and 15.3% of listings have
none. The occupancy proxy (365 − availability) overstates demand because hosts block days manually.
Platform data only; Hong Kong has no short-term-rental register to validate against. Clusters are
useful descriptions, not natural kinds (silhouette 0.31). No causal claim: the link between short-term
letting and local rents is a correlation in one cross-section.

---

## Data, ethics and generative AI

Source: **Inside Airbnb**, Hong Kong extract, 20 September 2026,
<https://insideairbnb.com/get-the-data/>. Data are published by Inside Airbnb and are pseudonymised at
source; we do not attempt re-identification, do not report individual operators, and publish only
aggregates. Generative-AI use is documented in `docs/agent_trajectories.md` and in Section 7 of the
report, following the University's GAI guidelines.

---

## Team and contributions

| Member | Responsibilities |
|---|---|
| Wong Ho Man (Leader) | Data acquisition, cleaning pipeline, segmentation |
| Tsang Hau Him | Classification, validation design, feature importance |
| Tam Cheuk Ting | Association rules, visualisation, figures |
| Chan Pak Hung | Report, slides, references |
| Ng Ming Hei | Literature and policy framing, QA, submission packaging |

Every member's agent-use trajectory is in `docs/agent_trajectories.md`.
