# Member 1 — Wong Ho Man — deliverable prediction tool (`src/predict.py`)

**Date:** 30 November 2026 · **Branch:** `homan-predict-script` · **File added:** `src/predict.py`
(one new file; no existing file in the repository was modified)

---

## 1. The question I was working on

The submission rubric has a line for a **deliverable model**, and the report only published six rows of
prediction output in an appendix. That is a table, not a tool — nobody outside the group could take the
model and use it. The gap was that the "delivery model" item could only be scored 4/6.

So the task was: turn the analysis's final classifier into something that takes **one real listing** and
returns the probability that it is a premium listing, without touching the report, the notebook, or any
existing script.

## 2. The agent I used

Cursor (desktop), model `grok-4.7`. Working branch `homan-predict-script` off `main`.

The instruction I gave it was to read `README.md` and `src/classification.py`, not modify existing files,
and write `src/predict.py` with four requirements: rebuild the model with the same pipeline and
hyper-parameters as the final model (seed 42); expose `predict_premium(listing: dict) -> float` that
accepts **raw** listing fields and applies the same cleaning and feature engineering; have a main block
that scores three real listings from `data/raw` and exits 0; and document in a comment which columns it
cannot accept and why. The instruction explicitly said that if a required field is missing I had to
**decide what to do and say so**, rather than imputing silently.

## 3. What the agent did

- Read `src/data.py`, `src/classification.py` and `src/config.py`, and worked out that the final model in
  `classification.py` is the **Gradient boosting** row (highest grouped nested-CV F1 = 0.7476), trained on
  a host-disjoint 80/20 `GroupShuffleSplit` with `GridSearchCV(cv=GroupKFold(3), scoring="f1")` choosing
  `learning_rate=0.1`, `max_leaf_nodes=15`.
- Wrote `src/predict.py` (~640 lines, heavily commented) with:
  - `_Reference` — loads the data through `src.data.load_listings`, calls `add_premium_label` and
    `modelling_matrix`, then re-runs the *same* grid search to fit the final model. The hyper-parameters
    are re-derived, not hard-coded, so the tool cannot silently drift from the report if the grid changes.
  - `build_feature_row(raw, ref)` — rebuilds a single listing's feature row through the same
    `_amenity_frame`, `_parse_bathrooms` and median-fill rules that `src/data.py` applies to the corpus.
  - `predict_premium(listing) -> float` and `predict_with_report(listing) -> dict` (the latter also
    returns the list of fallbacks that were applied).
  - `main()` — picks three real listings from `data/raw` by price percentile (P10, nearest to the
    HK$918 cut-off, P90), prints actual price, actual tier, predicted probability and predicted class,
    and returns 0.
- Ran it, and then **wrote a throwaway verification script** (outside the repository) that rebuilds the
  feature row for 1,017 random real listings and compares every one of the 48 columns against the row
  that `src/data.py::modelling_matrix` produces for the same listing.

## 4. What I decided (not the agent)

**Which fields are required versus optional.** The agent's first draft made eleven fields required,
including `bedrooms`, `minimum_nights`, `name` and `description`. I changed that. Requiring `name` and
`description` is wrong for the use case — a host asking "would my listing be premium?" does not need to
have written the copy first, and `data.py` itself treats a missing name as length 0. The required set is
now the seven fields that are genuinely always present in Inside Airbnb data and always meaningful:
`room_type`, `accommodates`, `district`, `amenities`, `host_listings`, `availability_365`,
`number_of_reviews`.

**How missing fields are handled — the decision the instruction asked me to make.** I did not choose a
single blanket rule, because there are two genuinely different situations:

1. *A field the caller did not supply.* For the required set the call **raises** `MissingFieldError`
   naming every missing field at once (not just the first), because a tool that silently invents a
   district is worse than one that refuses to answer. For the optional set, each field has **one
   explicit fallback**, and every fallback that fires is **reported back** in
   `predict_with_report()["notes"]` — so nothing is imputed invisibly. `predict_premium()` returns only
   the float, so the notes channel is there for anyone who wants to see them.
2. *A field the dataset itself leaves blank* — the review scores, which are missing for the 43.6% of
   listings that have no reviews yet. Here the **median is the right answer**, because `src/data.py`
   already does exactly that, and the *missingness itself* is a signal: `has_review_scores = 0` plus the
   "never reviewed" treatment (`days_since_last_review = 9999`, `listing_age_days = 0`,
   `reviews_per_month_calc = 0`) is what the model learned from, and the report's own rule-mining result
   says "never reviewed" predicts the budget tier.

So: **required fields raise, optional fields fall back with a visible note, and dataset-level blanks
follow the pipeline's own median rule.** The full table of fallbacks is in the module docstring and in
`OPTIONAL_FIELDS`.

**Why the price-derived columns are refused rather than ignored.** The instruction asked the tool to
document which columns it cannot accept. I had the agent *raise* on them (`price`, `price_log`,
`price_per_person`, `price_quote_*`, `estimated_revenue_l365d`, `premium`) rather than silently drop
them. Silently dropping them would let a caller believe the price had been used, which is exactly the
misreading that turns a leak into an invisible bug. `src/data.py::modelling_matrix` excludes the same
columns; the refusal makes that guard visible at the API boundary.

**Which three listings to demo.** The agent initially picked the cheapest and dearest rows in the
market (HK$0.73 and HK$150,100). Both are outliers — one is a HK$0.73 listing, the other a
mis-priced luxury unit. They made the tool look like it had memorised the extremes rather than modelled
anything. I asked for the 10th percentile, the row nearest the cut-off, and the 90th percentile instead,
which is what the demo now uses.

## 5. How I verified the result

- **The important check: the rebuilt feature row must equal the pipeline's row.** I had the agent write a
  comparison script that, for 1,017 random real listings, rebuilds the row through `predict.py` and
  compares all 48 columns against `modelling_matrix`'s output for the same listing. Final result:
  **1,017 rows checked, 0 cell mismatches.** A prediction tool whose row differs from the training row
  would be worthless regardless of how good its accuracy looked.
- **End-to-end behaviour** on real listings (P10 = HK$172.35 → P = 0.002, Standard; cut-off row
  HK$918.00 → P = 0.615, Premium; P90 = HK$1,600 → P = 0.968, Premium), all three classified
  correctly, and the process exits 0.
- **The error paths**, deliberately exercised rather than assumed: `predict_premium({'room_type': …,
  'accommodates': 4})` raises `MissingFieldError` naming all five missing required fields;
  passing `price` raises the leakage error.
- **`git diff main --stat` is empty and `git status` shows only `src/predict.py` as new** — confirming the
  "do not modify existing files" constraint held.

## 6. What went wrong, and how we fixed it

Three real bugs, all found by the verification script rather than by reading the code. This is the part
worth recording, because each one would have shipped a silently wrong tool.

1. **NaN was not being treated as missing.** The agent's first draft checked `raw.get(key) is None`. But
   the raw Inside Airbnb CSV stores blanks as **NaN**, not `None` — so a listing with no review score was
   read as *having* a review score. The verification script caught this as 123 mismatching cells on
   `has_review_scores` out of 240 rows checked. Fixed with an `_is_missing()` helper that treats `None`,
   `NaN`, `NaT` and empty strings as missing.

2. **`0` was being swallowed by `or`.** After fixing (1), two rows still mismatched on
   `availability_365` and `open_rate_365`. The cause was `availability_365 = _as_float(...) or 365.0`:
   Python treats `0` as falsy, so a host who blocks **every** night of the year had their availability
   silently rewritten to 365 — the exact opposite of the truth. Fixed by dropping the `or` and testing
   for `None` explicitly. This is the bug I am most glad the comparison script caught, because it is
   invisible in the output: the prediction still looked reasonable, it was just reasoning about a
   backwards input.

3. **`raw["bedrooms"]` raised `KeyError` instead of falling back.** Optional fields were read by direct
   indexing, so a listing that legitimately omitted `bedrooms` crashed the tool rather than using the
   documented median. Found by testing a deliberately minimal listing. Fixed by reading all optional
   fields with `.get()`.

A fourth, smaller one: `bathrooms` came back NaN for rows whose `bathrooms_text` was NaN, because
`_parse_bathrooms` was reached with a NaN input. The raw file's `bathrooms` column is **100% empty** —
only `bathrooms_text` carries information — which is why `data.py` parses the text and median-fills the
remainder. The tool now does the same.

## 7. The output as delivered

```
[PREDICT] final model: Gradient boosting | params: {'clf__learning_rate': 0.1, 'clf__max_leaf_nodes': 15} | trained on 4,888 listings from 1,194 hosts | seed 42
[PREDICT] premium cut-off: HK$918 (top quartile of asking price)

--- three real listings from data/raw ---

[budget listing (P10)] a
  actual price        : HK$172.35
  actual tier         : Standard
  predicted P(premium): 0.002
  predicted class     : Standard
  fallbacks applied   : review_scores_rating: training median 4.7 (no review score); … first_review/last_review: never reviewed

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

`python src/predict.py` → exit code 0.

## 8. How to use it

```python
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

`predict_with_report(listing)` returns the same probability plus the predicted class and the list of
fallbacks that were applied.
