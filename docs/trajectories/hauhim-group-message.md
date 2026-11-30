# Hau Him — Task A done: formal feature selection for RQ3

Hi all, feature-selection step is done. Branch: `hauhim-feature-selection-2026-11-30` (based on `main`).
Two commits, nothing else touched: `src/data.py` unchanged, target definition unchanged, hyper-parameter
grids unchanged, same seed 42 and same folds.

## The two rankings

**Mutual information** (filter) and **recursive feature elimination with a random forest** (wrapper) on the
premium target from `src.data.modelling_matrix`.

| # | Mutual information | RFE (random forest) |
|---|---|---|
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

**Overlap: 16/20 shared (Jaccard 0.67); 8/10 shared (Jaccard 0.67).** All disagreements are in the tail —
MI keeps three amenity indicators (dedicated workspace, heating, gym) that RFE drops; RFE keeps name length,
listing age, district and raw review count. The shared core is exactly what the permutation importance already
said: capacity, unit type, room type, host portfolio size, minimum nights, amenity count.

## The comparison table

Same model (gradient boosting), same `StratifiedGroupKFold(5)` on `host_id`, same inner `GroupKFold(3)`,
same grid, same seed, same folds.

| Feature set | k | Accuracy | Bal. acc. | F1 | ROC-AUC | Premium precision | Premium recall | Standard recall |
|---|---|---|---|---|---|---|---|---|
| All features | 48 | 0.8810 | 0.8218 | **0.7476** | **0.9251** | 0.7981 | 0.7032 | 0.9404 |
| MI top-20 | 20 | 0.8806 | 0.8216 | 0.7471 | 0.9136 | 0.7968 | 0.7032 | 0.9400 |
| MI top-10 | 10 | 0.8663 | 0.8083 | 0.7219 | 0.8967 | 0.7547 | 0.6918 | 0.9247 |

The full-feature row reproduces Table 4.3 of the report exactly (0.881 / 0.748 / 0.925) — that is the check
that the protocol really is unchanged.

## Which class suffers at k = 10?

**The premium class**, and it is worth being precise about how.

| | Premium precision | Premium recall | Standard precision | Standard recall |
|---|---|---|---|---|
| top-20 vs full | −0.0013 | 0.0000 | −0.0001 | −0.0004 |
| top-10 vs full | **−0.0434** | −0.0114 | −0.0048 | −0.0157 |

Standard recall barely moves (−1.6 points) because standard is the majority and is easy to get right from a
few features. Premium precision drops 4.3 points — with ten features the model starts flagging standard
listings as premium. So the errors get pushed in the expensive direction: more missed premium listings *and*
more false premium alarms. That is the asymmetry a price-check tool would actually feel.

## The trade-off (k left open, as asked)

- **48 → 20 is essentially free.** F1 −0.0005, ROC-AUC −0.0115 (about one AUC point, within the noise of a
  five-fold estimate on 5,603 rows). Premium recall is unchanged at 0.703. Twenty features carries the same
  information as forty-eight.
- **48 → 10 is a real cost.** F1 −0.0257 (2.6 points), ROC-AUC −0.0284, accuracy −1.5 points, and the loss
  is concentrated on the minority class.
- **One caveat I want on the record.** The published top-k lists are fitted on the whole feature matrix, so a
  cross-validation on those subsets is optimistic. I also ran it with the MI ranking recomputed *inside each
  outer training fold*: top-20 F1 0.729 (not 0.747), top-10 F1 0.722. So selecting on the full sample is
  worth about 1.8 F1 points. The ordering of the three feature sets is unchanged either way, so the conclusion
  holds — but both versions are in the report.

**I have deliberately not chosen k.** My reading: 20 is the defensible default for the report's headline model
(it is free, and it makes the model easier to explain and to deploy), and 10 is where the cost becomes visible
and should be reported as such rather than adopted. But that is a call for whoever presents RQ3.

## What I changed

- `src/feature_selection.py` (new, wired into `src/run_all.py`) — the analysis
- `outputs/tbl_feature_selection.csv`, `tbl_feature_selection_overlap.csv`,
  `tbl_feature_selection_ranking.csv`, `metrics_feature_selection.json`
- `figures/fig16_feature_selection.png` — accuracy / F1 / ROC-AUC against k
- Report: new Section 3.3 (method) and Section 4.5 (results), Tables 4.6–4.7, Figure 10
- Deck: one new slide (12) — `src/build_slides.py` only; the .pptx itself is not committed, as before
- Notebook: new section 4b, rebuilt and re-executed (27 cells, 62 outputs)
- `docs/agent_trajectories.md` — my member-2 entry, and `docs/trajectories/hauhim-feature-selection.md`

## Verification

- Full-feature re-run reproduces the published Table 4.3 to four decimals.
- `src/feature_selection.py` run twice end to end — outputs identical, `git diff` empty.
- Deltas recomputed by hand from the JSON, not read off the printed summary.
- Report rendered to images and the new tables/figure checked visually.
- The seven output files the notebook re-generated (the known library drift Ming Hei found) were **reverted** —
  I kept only the new artefacts, so the evidence for that drift is intact.

## Two housekeeping notes

1. The remote already had a `hauhim-feature-selection` branch from 29 Nov with a `Feature_Selection_HandIn.pdf`
   on it. I did **not** force-push over it. My work is on `hauhim-feature-selection-2026-11-30`, based on
   `main`, so the two can be compared and merged by whoever owns that branch.
2. `git` on this machine is shared, so if you switch branches mid-session please `git checkout` back before
   committing — my commit briefly ended up on someone else's branch earlier and I have moved it back.

Happy to rebase onto `main` once the other tasks land, or to change k if the group prefers a different call.
