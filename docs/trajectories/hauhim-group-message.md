# Feature selection done — formal selection step for RQ3
**From:** Tsang Hau Him (member 2) · **Date:** 30 Nov 2026 · **Branch:** `hauhim-feature-selection-2026-11-30`

---

## TL;DR

The report had only *post-hoc* permutation importance — the model was built on all 48 raw features and we then asked which of them mattered. That is an explanation, not a selection step. This adds the missing step: two selectors on the premium target, and the *existing* nested host-grouped CV re-run on their subsets with the same seed and the same folds.

**Nothing else was touched.** `src/data.py` unchanged, target definition unchanged, hyper-parameter grids unchanged. The full-feature re-run reproduces the report's Table 4.3 exactly — 0.881 / 0.748 / 0.925 — which is the check that the protocol really is unchanged.

```
git checkout hauhim-feature-selection-2026-11-30
python src/feature_selection.py     # ~3 minutes
```

### Links

| What | Where |
| --- | --- |
| Branch | [`hauhim-feature-selection-2026-11-30`](https://github.com/pakco246/cds3004-hk-strr/tree/hauhim-feature-selection-2026-11-30) |
| Commits | [`3632315`](https://github.com/pakco246/cds3004-hk-strr/commit/3632315) — the analysis; `f70a2c5` — the trajectory |
| Pull request | https://github.com/pakco246/cds3004-hk-strr/pull/new/hauhim-feature-selection-2026-11-30 |
| My trajectory | [`docs/trajectories/hauhim-feature-selection.md`](https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/docs/trajectories/hauhim-feature-selection.md) |

---

## 1. The comparison table

Same model (gradient boosting), same `StratifiedGroupKFold(5)` on `host_id`, same inner `GroupKFold(3)`, same hyper-parameter grid, same seed 42, same folds. Only the feature set changes.

| Feature set | k | Accuracy | Bal. acc. | F1 | ROC-AUC | Premium precision | Premium recall | Standard recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All features | 48 | 0.8810 | 0.8218 | **0.7476** | **0.9251** | 0.7981 | 0.7032 | 0.9404 |
| MI top-20 | 20 | 0.8806 | 0.8216 | 0.7471 | 0.9136 | 0.7968 | 0.7032 | 0.9400 |
| MI top-10 | 10 | 0.8663 | 0.8083 | 0.7219 | 0.8967 | 0.7547 | 0.6918 | 0.9247 |

**48 → 20 is essentially free.** F1 −0.0005, ROC-AUC −0.0115 (about one AUC point, within the noise of a five-fold estimate on 5,603 rows), premium recall unchanged at 0.703. **48 → 10 is a real cost:** F1 −0.0257 (2.6 points), ROC-AUC −0.0284, accuracy −1.5 points.

---

## 2. Which class suffers at k = 10?

**The premium class**, and it is worth being precise about how.

|  | Premium precision | Premium recall | Standard precision | Standard recall |
| --- | --- | --- | --- | --- |
| top-20 vs full | −0.0013 | 0.0000 | −0.0001 | −0.0004 |
| top-10 vs full | **−0.0434** | −0.0114 | −0.0048 | −0.0157 |

Standard recall barely moves (−1.6 points) because standard is the majority and is easy to get right from a few features. Premium precision drops 4.3 points — with ten features the model starts flagging standard listings as premium. So the errors get pushed in the **expensive** direction: more missed premium listings *and* more false premium alarms. That is the asymmetry a price-check tool would actually feel.

---

## 3. The two rankings and how much they overlap

**Mutual information** (filter method) and **recursive feature elimination with a random forest** (wrapper method), both on the premium target from `src.data.modelling_matrix`.

| # | Mutual information | RFE (random forest) |
| --- | --- | --- |
| 1 | host_listings | availability_365 |
| 2 | accommodates | host_listings |
| 3 | property_type_g | property_type_g |
| 4 | bedrooms | accommodates |
| 5 | room_type | amenity_count |
| 6 | minimum_nights | desc_len |
| 7 | amenity_count | minimum_nights |
| 8 | beds | room_type |
| 9 | n_amenity_buckets | open_rate_365 |
| 10 | availability_365 | bedrooms |
| 11 | open_rate_365 | n_amenity_buckets |
| 12 | review_scores_rating | days_since_last_review |
| 13 | review_scores_cleanliness | name_len |
| 14 | am_Dedicated workspace | listing_age_days |
| 15 | am_Heating | district |
| 16 | days_since_last_review | beds |
| 17 | desc_len | review_scores_cleanliness |
| 18 | am_Gym | reviews_per_month_calc |
| 19 | has_review_scores | number_of_reviews |
| 20 | reviews_per_month_calc | review_scores_rating |

**Overlap: 16/20 shared (Jaccard 0.67); 8/10 shared (Jaccard 0.67).** All the disagreements are in the tail — mutual information keeps three amenity indicators (dedicated workspace, heating, gym) that RFE drops, while RFE keeps name length, listing age, district and raw review count. The shared core is exactly what the permutation importance already said: capacity, unit type, room type, host portfolio size, minimum nights, amenity count.

---

## 4. The caveat I want on the record

The published top-k lists are fitted on the whole feature matrix, so a cross-validation on those subsets is optimistic. I also ran it with the mutual-information ranking recomputed **inside each outer training fold**, so the selector never sees the rows it must later predict.

| Feature set | Accuracy | F1 | ROC-AUC |
| --- | --- | --- | --- |
| All features (fixed) | 0.8810 | 0.7476 | 0.9251 |
| Fold-local MI top-20 | 0.8715 | 0.7289 | 0.9057 |
| Fold-local MI top-10 | 0.8663 | 0.7219 | 0.8967 |

Selecting on the full sample is worth about **1.8 F1 points** at k = 20. The *ordering* of the three feature sets is unchanged either way, so the conclusion holds — but both versions are in the report, because the fixed-subset numbers alone would have looked better than they are.

---

## 5. The ~200-word subsection for the report

This is the text that goes into Section 4.5. It is already in the report PDF I rebuilt, so it only needs pasting if you are editing the .tex/.docx directly.

Two selectors were run on the premium target and their top-20 lists compared. Mutual information and random-forest RFE agree on 16 of the top 20 features (Jaccard 0.67) and on 8 of the top 10; the shared core is capacity, unit type, room type, host portfolio size, minimum nights and amenity count, and the disagreements are all in the tail. The same nested, host-grouped cross-validation was then re-run on the mutual-information subsets, with the identical seed and folds: reducing 48 features to 20 costs 0.0005 F1 and 0.0115 ROC-AUC, which is within the noise of a five-fold estimate on 5,603 rows, and leaves premium recall unchanged at 0.703. Dropping to 10 is where the cost appears — F1 falls 2.6 points and ROC-AUC 2.8 points. The loss falls on the minority class: premium precision drops from 0.798 to 0.755 while standard recall barely moves, so the errors are pushed in the expensive direction. A leakage-free variant, in which the ranking is recomputed inside each outer training fold, confirms the ordering (top-20 F1 0.729, top-10 F1 0.722).

---

## 6. What I changed

| What | Where |
| --- | --- |
| The analysis | [`src/feature_selection.py`](https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/src/feature_selection.py) (new, wired into `src/run_all.py`) |
| The comparison table | [`outputs/tbl_feature_selection.csv`](https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/outputs/tbl_feature_selection.csv) |
| The two rankings | `outputs/tbl_feature_selection_overlap.csv`, `tbl_feature_selection_ranking.csv` |
| Everything, machine-readable | `outputs/metrics_feature_selection.json` |
| The figure | `figures/fig16_feature_selection.png` — accuracy / F1 / ROC-AUC against k |
| The report | new Section 3.3 (method) and Section 4.5 (results), Tables 4.6–4.7, Figure 10 |
| The deck | one new slide (12) — `src/build_slides.py` only; the .pptx is not committed, as before |
| The notebook | new section 4b, rebuilt and re-executed (27 cells, 62 outputs) |
| The trajectory record | [`docs/agent_trajectories.md`](https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/docs/agent_trajectories.md) (section 6) |

---

## 7. How I verified it

- The full-feature re-run reproduces the published Table 4.3 to four decimals (0.8810 / 0.7476 / 0.9251 against 0.881 / 0.748 / 0.925).
- `src/feature_selection.py` was run twice end to end and the outputs diffed — identical, `git diff` empty.
- The deltas were recomputed by hand from `outputs/metrics_feature_selection.json` rather than read off the printed summary.
- The rebuilt report was rendered to images and the new tables and figure checked visually — a table that overflows the page is a table a marker cannot read.
- The rebuilt notebook was confirmed to be genuinely executed (27 cells, 62 outputs).

One thing worth flagging: running the notebook re-ran `classification.py` and `rules.py`, which regenerated seven output files with small differences from the committed ones — the known library-version drift Ming Hei documented. **I reverted those seven files** and kept only the new artefacts, so the evidence for that drift is intact.

---

## 8. Two housekeeping notes

- The remote already had a `hauhim-feature-selection` branch from 29 Nov with a `Feature_Selection_HandIn.pdf` on it. I did **not** force-push over it. My work is on `hauhim-feature-selection-2026-11-30`, based on `main`, so the two can be compared and merged by whoever owns that branch.
- `git` on this machine is shared between us, so if you switch branches mid-session please `git checkout` back before committing — one of my commits briefly ended up on someone else's branch earlier, and I have moved it back.

---

## 9. The trade-off, with k left open

**I have deliberately not chosen k**, as the brief asked. My reading, for whoever presents RQ3: **20** is the defensible default for the report's headline model — it is free, and it makes the model easier to explain and to deploy — while **10** is where the cost becomes visible and should be reported as such rather than adopted. But that is a call for the group, and I am happy to change it.

Happy to rebase onto `main` once the other tasks land.

---

*Full detail, including how the leakage-free variant works and the four things that went wrong, is in [`docs/trajectories/hauhim-feature-selection.md`](https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/docs/trajectories/hauhim-feature-selection.md). My entry is section 6 of [`docs/agent_trajectories.md`](https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/docs/agent_trajectories.md).*
