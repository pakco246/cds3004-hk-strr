# Member 2 — Tsang Hau Him (4456439) — feature selection for RQ3

**Session.** Cursor (IDE), model `grok-4.7`, 30 November 2026.
**Branch.** `hauhim-feature-selection-2026-11-30` (based on `main`).
**Question.** The report had only post-hoc permutation importance. The mark-up rubric lists
*feature selection* as its own item, so the project needed a formal selection stage — and, more
importantly, I needed to know what reducing the feature set actually costs.

---

## 1. The instruction I gave the agent

> Read README.md in this repository first, then src/classification.py, so you understand how the
> model and the host-grouped nested cross-validation work. Do not modify any file yet.
>
> Our report has no formal feature-selection step: we only have post-hoc permutation importance.
> I want to add one. Do this:
>
> 1. Using the feature matrix from src.data.modelling_matrix, run two selectors on the premium
>    target: mutual information (SelectKBest) and recursive feature elimination with a random
>    forest. Report the top 20 features from each, and how much the two lists overlap.
> 2. Re-run the existing nested, host-grouped cross-validation with only the top-10 and only the
>    top-20 features (from mutual information), and compare accuracy, F1 and ROC-AUC against the
>    full feature set. Keep the same random seed and the same folds.
> 3. Show me the comparison table, and tell me the cost of dropping to 10 features — which class
>    suffers, premium or standard?
> 4. Do not choose the final k for me. Explain the trade-off and stop there.
>
> Constraints: do not touch src/data.py, do not change the target definition, do not re-tune
> hyper-parameters differently from the existing run, and do not write any file until I say so.

---

## 2. What the agent produced

### 2.1 The two rankings

Mutual information (`mutual_info_classif`, seed 42) and recursive feature elimination with a random
forest (`RFE`, `RandomForestClassifier(n_estimators=200, class_weight="balanced_subsample")`, one
feature eliminated per step).

**Mutual information, top 20**

| # | Feature | MI | # | Feature | MI |
|---|---|---|---|---|---|
| 1 | host_listings | 0.1647 | 11 | open_rate_365 | 0.0496 |
| 2 | accommodates | 0.1591 | 12 | review_scores_rating | 0.0355 |
| 3 | property_type_g | 0.1465 | 13 | review_scores_cleanliness | 0.0345 |
| 4 | bedrooms | 0.1237 | 14 | am_Dedicated workspace | 0.0339 |
| 5 | room_type | 0.1128 | 15 | am_Heating | 0.0325 |
| 6 | minimum_nights | 0.1003 | 16 | days_since_last_review | 0.0313 |
| 7 | amenity_count | 0.0909 | 17 | desc_len | 0.0289 |
| 8 | beds | 0.0900 | 18 | am_Gym | 0.0284 |
| 9 | n_amenity_buckets | 0.0620 | 19 | has_review_scores | 0.0278 |
| 10 | availability_365 | 0.0503 | 20 | reviews_per_month_calc | 0.0266 |

**RFE (random forest), top 20**

| # | Feature | # | Feature |
|---|---|---|---|
| 1 | availability_365 | 11 | n_amenity_buckets |
| 2 | host_listings | 12 | days_since_last_review |
| 3 | property_type_g | 13 | name_len |
| 4 | accommodates | 14 | listing_age_days |
| 5 | amenity_count | 15 | district |
| 6 | desc_len | 16 | beds |
| 7 | minimum_nights | 17 | review_scores_cleanliness |
| 8 | room_type | 18 | reviews_per_month_calc |
| 9 | open_rate_365 | 19 | number_of_reviews |
| 10 | bedrooms | 20 | review_scores_rating |

**Overlap.** 16 of the top 20 are shared (Jaccard 0.667); 8 of the top 10 are shared (Jaccard 0.667).
The disagreements are all in the tail: mutual information keeps three amenity indicators
(`am_Dedicated workspace`, `am_Heating`, `am_Gym`) that RFE drops, while RFE keeps `name_len`,
`listing_age_days`, `district` and `number_of_reviews`.

### 2.2 The comparison table

Same model (gradient boosting, the one the report presents), same `StratifiedGroupKFold(5)` on
`host_id`, same inner `GroupKFold(3)`, same hyper-parameter grid, same seed 42, same folds.

| Feature set | k | Accuracy | Balanced acc. | F1 | ROC-AUC | Premium precision | Premium recall | Standard recall |
|---|---|---|---|---|---|---|---|---|
| All features | 48 | 0.8810 | 0.8218 | **0.7476** | **0.9251** | 0.7981 | 0.7032 | 0.9404 |
| MI top-20 | 20 | 0.8806 | 0.8216 | 0.7471 | 0.9136 | 0.7968 | 0.7032 | 0.9400 |
| MI top-10 | 10 | 0.8663 | 0.8083 | 0.7219 | 0.8967 | 0.7547 | 0.6918 | 0.9247 |

**Deltas against the full feature set**

| | Accuracy | F1 | ROC-AUC | Premium precision | Premium recall | Standard precision | Standard recall |
|---|---|---|---|---|---|---|---|
| top-20 | −0.0004 | −0.0005 | −0.0115 | −0.0013 | 0.0000 | −0.0001 | −0.0004 |
| top-10 | −0.0147 | −0.0257 | −0.0284 | **−0.0434** | −0.0114 | −0.0048 | −0.0157 |

**The check that the protocol is unchanged.** The full-feature row reproduces Table 4.3 of the
report to four decimals (accuracy 0.8810 vs the published 0.881, F1 0.7476 vs 0.748, ROC-AUC 0.9251
vs 0.925). Same seed, same folds, same grid.

### 2.3 The leakage-free variant

The published top-k lists are fitted on the whole feature matrix, so a cross-validation on those
subsets is optimistic. The ranking was therefore recomputed **inside each outer training fold**, so
the selector never sees the rows it must later predict:

| Feature set | Accuracy | F1 | ROC-AUC |
|---|---|---|---|
| All features | 0.8810 | 0.7476 | 0.9251 |
| Fold-local MI top-20 | 0.8715 | 0.7289 | 0.9057 |
| Fold-local MI top-10 | 0.8663 | 0.7219 | 0.8967 |

The gap at k = 20 (F1 0.747 → 0.729) is the optimism of selecting features on the full sample:
about 1.8 F1 points. The *ordering* of the three feature sets is unchanged, so the conclusion
survives the stricter protocol.

### 2.4 Artefacts

| File | What it is |
|---|---|
| `src/feature_selection.py` | The analysis, runnable on its own and wired into `src/run_all.py` |
| `outputs/tbl_feature_selection.csv` | The comparison table above |
| `outputs/tbl_feature_selection_overlap.csv` | The two top-20 lists side by side |
| `outputs/tbl_feature_selection_ranking.csv` | Both rankings for all 48 features |
| `outputs/metrics_feature_selection.json` | Everything above, machine-readable |
| `figures/fig16_feature_selection.png` | Accuracy / F1 / ROC-AUC against the number of features |
| `report/…pdf` §3.3 and §4.5 | The method and the results, Tables 4.6–4.7, Figure 10 |
| `slides/…pptx` slide 12 | One slide for the presentation |

---

## 3. What I decided

- **The top-20 result is the finding; the top-10 result is the warning.** The agent produced both
  numbers; the judgement that 20 features is effectively free while 10 features is a real cost is
  mine, and it is what the report argues.
- **Which class suffers.** I asked for this explicitly and did not let it be softened. At k = 10 the
  premium class loses 4.3 precision points while the standard class barely moves: the errors are
  pushed in the expensive direction, which is what a price-check tool would actually feel.
- **To require the leakage-free variant** and to report both versions. The published top-k lists
  are in-sample; hiding that would have made the section look stronger than it is.
- **To leave k open.** The agent was told not to choose it, and I decided to present both subsets
  and argue the choice in the report instead — the value of k depends on what the model is for.
- **Not to touch `src/data.py`, the target definition or the grids.** The exact reproduction of
  Table 4.3 is the evidence that the protocol was untouched, so I insisted on that check.

---

## 4. How I verified it

- The full-feature re-run reproduces the published Table 4.3 to four decimals.
- `src/feature_selection.py` was run twice end to end and the outputs diffed: identical.
- The deltas were recomputed by hand from `outputs/metrics_feature_selection.json` rather than
  read off the printed summary.
- The rebuilt report was rendered to images and the new section's tables and figure were checked
  visually — a table that overflows the page is a table a marker cannot read.
- The rebuilt notebook was confirmed to be genuinely executed (27 cells, 62 outputs).

## 5. What went wrong

- **The report builder silently lost the new section at first.** The build reported success but the
  PDF did not contain the new numbers, because the builder reads `outputs/metrics_*.json` and the
  file had not been written yet. Extracting the PDF text and grepping for the new figures exposed
  it; trusting the exit code would not have.
- **A JSON key mismatch broke the notebook twice.** The overlap dictionary was keyed by integer `k`
  in one place and by string `"20"` in another, giving `KeyError: '20'`. Fixed by making the keys
  strings consistently.
- **The pipeline regenerated seven output files I did not want to commit.** Running the notebook
  re-ran `classification.py` and `rules.py`, producing small differences from the committed
  versions — the known library-version drift Ng Ming Hei documented. I reverted those seven files
  and kept only the new artefacts, because re-committing other members' outputs would have
  destroyed the evidence for the drift they reported.
- **I nearly pushed over an existing branch.** The remote already carried a `hauhim-feature-selection`
  branch from 29 November with a hand-in PDF. Rather than force-push over it, I pushed to
  `hauhim-feature-selection-2026-11-30` from `main` and left the older branch untouched.
