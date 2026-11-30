# Independent verification — Tam Cheuk Ting (4455966)

**What this file is.** A record of an independent recomputation of three headline numbers in the
report, performed **without** reading or trusting anything in `outputs/`. The point was to act as a
second pair of eyes: every number in the report comes out of one pipeline, so a silent bug in that
pipeline would be invisible from the inside. Everything here was computed directly from the raw
snapshot in `data/raw/`.

| | |
|---|---|
| Harness | Cursor (desktop), this agent session |
| Model | MiniMax-M3.1-Flash |
| Date | 2026-11-30 |
| Machine | Windows 11, Python 3.13.14, pandas 3.1.1, numpy 2.5.3, scikit-learn 1.9.1 |
| Scope | Read-only. No file in the repository was modified; no branch was created. |
| Data | `data/raw/listings_full.csv.gz` (6,614 listings, 90 columns), fetched with `python src/download_data.py` (23.5 MB) |

## 1. Method

1. Cloned `https://github.com/pakco246/cds3004-hk-strr.git` into a fresh folder and ran
   `python src/download_data.py`, which pulls the Inside Airbnb Hong Kong snapshot dated
   2026-09-20 into `data/raw/`.
2. Wrote one throwaway script **outside** the repository that reads only `data/raw/listings_full.csv.gz`
   and recomputes the three quantities from scratch: price strings parsed with
   `pd.to_numeric(s.str.replace(r"[$,]", ""))`, amenities parsed from the raw JSON string, and the
   clustering matrix rebuilt by hand from the ten features the report names.
3. `outputs/` was never opened as an input. The committed `outputs/tbl_segment_profiles.csv` was
   looked at **after** the numbers were computed, purely to compare.
4. For the clustering I reproduced the pipeline's own definition of the feature matrix rather than
   guessing it: `price_log = log1p(price)`, `number_of_reviews → log1p`,
   `host_listings → log1p`, `minimum_nights` clipped at 90, missing values filled with the column
   median, then `StandardScaler`. K-Means with `random_state=42`, `n_init=10` for the k sweep and
   `n_init=20` for the final fit; segments relabelled from cheapest to most expensive by median
   price.

## 2. Value 1 — share of listings whose host holds 10 or more listings

Column used: `calculated_host_listings_count` (int64, no missing values, min 1, median 20, max 344).

| Definition | Listings | Share |
|---|---|---|
| `count >= 10` (no clipping) | 4,164 | 62.957% |
| `count.clip(lower=1) >= 10` (the pipeline's definition) | 4,164 | 62.957% |
| Recomputed from the data itself: `df.groupby("host_id").size() >= 10` | 4,164 | 62.957% |

All three definitions agree exactly, so the number does not depend on any parsing decision.

**My number: 4,164 / 6,614 = 62.96% → 63.0%. Report: 63.0%. Match.**

## 3. Value 2 — listings with a usable nightly price

The raw `price` column is a string: `'$1,024.33'`, `'$150,100.00'`, or empty.

- Parsed with `pd.to_numeric(price.str.replace(r"[$,]", "", regex=True), errors="coerce")`.
- Parsed successfully: **5,603**. Unparseable / missing: **1,011** (15.29% of rows).
- Sanity checks: no parsed value is ≤ 0 (min 0.73, max 150,100), so "parsed" and "usable" are the
  same set here; the maximum price is exactly the HK$150,100 the report quotes.
- Independent cross-check: all 6,614 listing ids appear in `calendar.csv.gz`, and the intersection of
  "present in calendar" and "price parsed" is also exactly 5,603 — the priced base is not a
  side-effect of a join that dropped rows.

**My number: 5,603 out of 6,614. Report: 5,603 out of 6,614. Match.**

## 4. Value 3 — the cheapest K-Means segment

Clustering matrix rebuilt from the raw file: the ten features named in the report
(`price_log`, `accommodates`, `bedrooms`, `amenity_count`, `open_rate_365`, `number_of_reviews`,
`host_listings`, `review_scores_rating`, `minimum_nights`, `superhost`), restricted to the 5,603
priced listings, log-transformed and median-imputed as above, then standardised.

Silhouette by k (`n_init=10`, seed 42):

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| silhouette | 0.2700 | 0.2880 | 0.2968 | **0.3097** | 0.2725 | 0.2706 | 0.2812 |

k = 5 maximises the silhouette, and the curve is flat between k = 3 and k = 6 — the same shape the
report describes. The final fit (`n_init=20`) gives silhouette **0.3097**, i.e. 0.310.

Segments, relabelled cheapest-first by median price:

| Segment | n | share | median price | pro-host share | superhost share |
|---|---|---|---|---|---|
| 0 | 1,854 | 33.089% | HK$177.33 | 96.2% | 0.2% |
| 1 | 215 | 3.837% | HK$447.03 | 73.5% | 1.4% |
| 2 | 2,314 | 41.299% | HK$597.25 | 53.6% | 0.0% |
| 3 | 651 | 11.619% | HK$700.00 | 41.2% | 100.0% |
| 4 | 569 | 10.155% | HK$1,530.00 | 33.9% | 10.5% |

The cheapest segment is reproduced exactly: **n = 1,854**, share **33.089% → 33.1%**, median
HK$177, 96% professional ownership, median zero reviews. The full five-segment table — n, shares,
medians, pro-host shares and superhost shares — matches the committed
`outputs/tbl_segment_profiles.csv` row for row.

Note on the denominator: 33.1% is the share of the **priced** population (1,854 / 5,603). Measured
against all 6,614 listings the same segment is 28.0%. The report uses the priced base, which is the
right choice for a segmentation of priced listings, but the denominator is worth stating explicitly.

**My number: 33.1% (n = 1,854), silhouette 0.3097. Report: 33.1% (n = 1,854), silhouette 0.310. Match —
the segment is reproduced exactly, with no difference to explain.**

## 5. Additional spot-checks (not required, done for confidence)

| Quantity | Report | Recomputed from raw |
|---|---|---|
| Total listings | 6,614 | 6,614 |
| Distinct hosts | 1,533 | 1,533 |
| Average listings per host | 4.31 | 4.31 |
| Largest single account | 344 listings | 344 |
| Price median / mean / p95 / max | 475 / 838 / 2,243 / 150,100 | 475 / 838 / 2,243.4 / 150,100 |
| Premium cut-off (upper quartile of priced) | HK$918, 25.1% | HK$918.00, 25.1% |
| Listings never reviewed | 43.6% | 43.59% |
| Median reviews per listing | 1 | 1 |

One item did **not** reproduce exactly: the report's "top 1% of hosts hold 36.2% of all listings".
With 1,533 hosts, 1% is 15.33 hosts. Taking the top 15 hosts gives 36.2% — the report's figure — but
taking the top 16 (i.e. `ceil`) gives 37.0%. The number is correct for a "top 15 hosts" convention
and is a rounding-boundary artefact rather than an error; it is worth a footnote in the report so a
marker cannot call it inconsistent.

## 6. Verdict

| # | Quantity | My number | Report's number | Result |
|---|---|---|---|---|
| 1 | Listings whose host holds ≥ 10 listings | 4,164 / 6,614 = 62.96% (63.0%) | 63.0% | **Match** |
| 2 | Listings with a usable nightly price | 5,603 / 6,614 | 5,603 / 6,614 | **Match** |
| 3 | Cheapest K-Means segment share | 33.089% (n = 1,854), silhouette 0.3097 | 33.1% (n = 1,854), silhouette 0.310 | **Match — segment reproduced exactly** |

No silent bug found. The pipeline's three headline numbers survive an independent recomputation
from the raw snapshot, and the clustering reproduces segment for segment, not just in aggregate.
