# Deliverable model delivered — `src/predict.py`
**From:** Wong Ho Man (member 1) · **Date:** 30 Nov 2026 · **Branch:** `homan-predict-script`

---

## TL;DR

The rubric's “deliverable model” line now has something you can actually run. `src/predict.py` takes one listing's **raw fields** and returns the probability that it is a **premium listing** (top-quartile nightly price, HK$918+), using the same final model as the report.

```
git checkout homan-predict-script
python src/predict.py
```

Output (exit code 0):

```
[PREDICT] final model: Gradient boosting | params: {'clf__learning_rate': 0.1, 'clf__max_leaf_nodes': 15} | trained on 4,888 listings from 1,194 hosts | seed 42
[PREDICT] premium cut-off: HK$918 (top quartile of asking price)

--- three real listings from data/raw ---

[budget listing (P10)] a
  actual price        : HK$172.35
  actual tier         : Standard
  predicted P(premium): 0.002
  predicted class     : Standard
  fallbacks applied   : review_scores_rating: training median 4.7 (no review score); review_scores_location: training median 4.88 (no review score); review_scores_value: training median 4.67 (no review score); review_scores_cleanliness: training median 4.66 (no review score); first_review/last_review: never reviewed

[near the cut-off] Sunrise inn 陽光旅館 其中2個房間 尖沙咀地鐵站 (步行只需20秒)  特色房間
  actual price        : HK$918.00
  actual tier         : Premium
  predicted P(premium): 0.615
  predicted class     : Premium

[premium listing (P90)] (DF) Cozy 2 Bedrooms in TsimShaTsui | TST Retreat
  actual price        : HK$1,600.00
  actual tier         : Premium
  predicted P(premium): 0.968
  predicted class     : Premium

done.
```

### Links

| What | Where |
| --- | --- |
| The tool | [`src/predict.py`](https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/src/predict.py) |
| Branch | [`homan-predict-script`](https://github.com/pakco246/cds3004-hk-strr/tree/homan-predict-script) |
| Commit | [`1e48501`](https://github.com/pakco246/cds3004-hk-strr/commit/1e48501ab65170916de9d5de06cb40c272d76bc0) |
| PR | https://github.com/pakco246/cds3004-hk-strr/pull/new/homan-predict-script |
| My trajectory | [`docs/trajectories/homan-predict-tool.md`](https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/docs/trajectories/homan-predict-tool.md) |
| Group trajectory record | [`docs/agent_trajectories.md`](https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/docs/agent_trajectories.md) (section 2) |

---

## 1. What it does

```
import sys; sys.path.insert(0, "src")
from predict import predict_premium

predict_premium({
    "room_type": "Entire home/apt", "accommodates": 6, "bedrooms": 3,
    "bathrooms": 2, "minimum_nights": 1, "district": "Yau Tsim Mong",
    "amenities": ["Wifi", "Kitchen", "Elevator", "Gym"], "host_listings": 2,
    "availability_365": 365, "number_of_reviews": 120,
    "review_scores_rating": 4.9, "review_scores_location": 5.0,
    "review_scores_value": 4.8, "review_scores_cleanliness": 4.9,
    "name": "Luxury 3BR harbour view", "description": "…",
})
# -> 0.9905
```

`predict_with_report(listing)` returns the same probability **plus** the predicted class and the list of fallbacks that were applied, if you want to show the reasoning.

## 2. It is the report's model, not a new one

- Same estimator, same hyper-parameters, same seed as the final model in `src/classification.py`: **Gradient boosting**, `learning_rate=0.1`, `max_leaf_nodes=15`, `random_state=42`.
- Same host-disjoint 80/20 `GroupShuffleSplit` and the same `GridSearchCV(cv=GroupKFold(3), scoring="f1")` — the tool **re-runs** that search rather than hard-coding the numbers, so it cannot silently drift away from the report if the grid changes.
- The single listing is put through the **same cleaning and feature engineering** as the corpus (`_amenity_frame`, `_parse_bathrooms`, the same median fills), then through the same `make_pipeline` (median imputer + one-hot encoder, `min_frequency=0.01`).

**How I know the two really agree:** I rebuilt the feature row for **1,017 random real listings** and compared all 48 columns against the row `src/data.py::modelling_matrix` produces for the same listing. **0 mismatches.** (Re-verified on a fresh random sample of 1,264 rows after rebasing onto the latest `main` — still 0.) A prediction tool whose input representation differed from the training one would be worthless no matter how good its accuracy looked, so this was the check that mattered.

## 3. The decision I had to make: what happens when a field is missing

The brief asked me to decide this rather than impute silently. I did **not** use one blanket rule, because there are two genuinely different situations.

### (a) A field you did not supply → required fields raise

Required set (7): `room_type`, `accommodates`, `district`, `amenities`, `host_listings`, `availability_365`, `number_of_reviews`.

```
predict_premium({"room_type": "Entire home/apt", "accommodates": 4})
# MissingFieldError: missing required field(s): district, amenities, host_listings,
#                    availability_365, number_of_reviews | required = …
```

It names **every** missing field at once, not just the first. A tool that quietly invents a district is worse than one that refuses to answer.

### (b) A field you did not supply → optional fields fall back, visibly

Everything else has **one** documented fallback, and every fallback that fires is **reported back**:

| Field | Fallback | Why |
| --- | --- | --- |
| `bedrooms`, `beds`, `minimum_nights` | corpus median | same as `data.py` |
| `bathrooms` | corpus median (1.0) | the raw file's `bathrooms` column is **100% empty**; only `bathrooms_text` has information, so `data.py` parses the text and median-fills the rest |
| `review_scores_*` (4 fields) | training median, `has_review_scores = 0` | 43.6% of listings have no reviews yet; the missingness *is* the signal — the report's own rule-mining says “never reviewed” predicts the budget tier |
| `first_review`, `last_review` | “never reviewed”: `days_since_last_review = 9999`, `listing_age_days = 0`, `reviews_per_month_calc = 0` | same treatment `data.py` applies |
| `number_of_reviews_ltm`, `_l30d` | 0 | “no recent reviews” |
| `name`, `description` | `""` (length 0) | `data.py` treats a missing name as length 0; you should not have to write the copy to ask the question |
| `property_type` | derived from `room_type` | keeps the categorical row valid |
| `host_is_superhost`, `host_identity_verified`, `host_has_profile_pic` | `False` | unknown host attributes |

`predict_premium()` returns only the float, so use `predict_with_report()` if you want the notes:

```
notes: ['beds: corpus median 1 used',
        'host_is_superhost: unknown, treated as False',
        'first_review/last_review: never reviewed',
        'property_type: derived from room_type -> Entire rental unit', …]
```

**Nothing is imputed silently.**

## 4. The columns it cannot accept

Anything **price-derived**, because the target *is* the price tier — so those are the answer, not a predictor:

```
price, price_log, price_per_person, price_quote_price_per_night,
price_quote_total_price, price_quote_raw, price_quote_checkin_date,
price_quote_checkout_date, estimated_revenue_l365d, premium
```

Passing one of these **raises an error** rather than being silently dropped:

```
ValueError: price-derived field(s) are not accepted as predictors: price |
            the target IS the price tier, so these would leak the answer
```

`src/data.py::modelling_matrix` excludes the same columns from training; refusing them at the API boundary makes that leakage guard visible instead of implicit. This is the one place where I chose to be strict rather than convenient: if we silently dropped them, someone could reasonably believe the price had been used.

## 5. Why three listings and not the extremes

My first draft demoed the cheapest and dearest rows in the market (HK$0.73 and HK$150,100). Both are outliers and made the tool look like it had memorised the extremes rather than modelled anything. It now uses the **10th percentile**, the row **nearest the cut-off**, and the **90th percentile** — three classifications, all correct.

## 6. Two things worth knowing

### No existing file was modified

`git diff main --stat` is empty apart from the trajectory records; `src/predict.py` is the only new code file.

### The check that caught the bugs

I wrote a throwaway script (outside the repo) that rebuilds each listing's feature row and diffs it against the pipeline's. It found four bugs that reading the code would not have caught:

- **NaN was not treated as missing.** The raw CSV stores blanks as `NaN`, not `None`, so a listing with no review score was read as *having* one — `has_review_scores` was wrong on 123 of 240 rows checked.
- **`0` was swallowed by `or`.** `availability_365 = _as_float(...) or 365.0` rewrote a legitimate `0` — a host who blocks every night of the year — into 365. The prediction still looked plausible; the tool was simply reasoning about a backwards input.
- Optional fields raised `KeyError` instead of falling back, so a minimal listing crashed.
- `bathrooms` came back `NaN` where `bathrooms_text` was `NaN`.

All four are fixed and the row-equality check is clean.

## 7. Suggested next step

This is a **tool**, so if we want the “deliverable model” line to be fully covered, the natural next step is a short section in the report (or one extra slide) saying the model is now usable: what the input contract is, what the cut-off means, and that the training distribution is the September 2026 snapshot. Say the word and I will write it.

---

*Full detail, including the four bugs and how they were caught, is in [`docs/trajectories/homan-predict-tool.md`](https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/docs/trajectories/homan-predict-tool.md). My entry is section 2 of [`docs/agent_trajectories.md`](https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/docs/agent_trajectories.md).*
