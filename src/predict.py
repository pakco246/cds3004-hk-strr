"""Score a *raw* listing dictionary for 'premium' (top-quartile nightly price).

What this module is for
------------------------
The project report only publishes six rows of prediction output, so nobody can
actually use the model. This script turns the analysis into a usable tool: give
it one listing's raw fields, get back the probability that the listing belongs
to the premium tier.

What it guarantees
------------------
1. The model is rebuilt with **the same pipeline and the same hyper-parameters
   as the final model in `src/classification.py`**:
      * `HistGradientBoostingClassifier(random_state=42)`
      * `make_pipeline(...)` from `src/classification.py` (median imputer +
        one-hot encoder with `min_frequency=0.01`, `handle_unknown="ignore"`)
      * the final-model grid `{"clf__learning_rate": [0.05, 0.1],
        "clf__max_leaf_nodes": [15, 31]}` searched with
        `GridSearchCV(cv=GroupKFold(3), scoring="f1")`
      * trained on the same host-disjoint 80/20 `GroupShuffleSplit`
        (`test_size=0.20`, `random_state=42`)
   The final model in `classification.py` is the *Gradient boosting* row (highest
   grouped nested-CV F1 = 0.7476); its chosen parameters are
   `learning_rate=0.1`, `max_leaf_nodes=15`. We re-run that search here rather
   than hard-coding the numbers, so the tool cannot silently drift from the
   report if the grid changes.

2. `predict_premium()` takes **raw** fields (a JSON-ish listing), not a
   pre-built feature row. The row is rebuilt through the *same* cleaning and
   feature engineering as `src/data.py` (`load_listings` -> `add_premium_label`
   -> `modelling_matrix`), so the tool sees exactly the representation the
   model was fitted on.

Columns this tool CANNOT accept (and why)
------------------------------------------
Anything **price-derived**. The target is literally the price tier (price >=
HK$918, the 75th percentile of asking prices), so any price-derived column is
the answer, not a predictor:

    price, price_log, price_per_person, price_quote_price_per_night,
    price_quote_total_price, price_quote_raw, price_quote_checkin_date,
    price_quote_checkout_date, estimated_revenue_l365d

The same columns are excluded from the training matrix in
`src/data.py::modelling_matrix` (see its "price-derived (never use these as
predictors of price)" guard). Accepting them here would be target leakage and
would make the tool useless: it would return ~1.0 for every premium listing and
~0.0 for every standard one without learning anything.

The derived label itself (`premium`) is likewise not an input.

How missing fields are handled (my decision, stated explicitly)
---------------------------------------------------------------
Nothing is imputed silently. Two kinds of "missing" are distinguished:

* **A field the caller simply did not supply** -> the *required* set raises
  `MissingFieldError` naming every missing field. For the *optional* set each
  field has one explicit, documented fallback, and every fallback that is
  applied is reported back to the caller in `predict_with_report()["notes"]`,
  so it is never invisible.
* **A field the dataset itself leaves blank** (e.g. the review scores, which
  are missing for the 43.6% of listings that have no reviews yet) -> handled
  exactly as `src/data.py` handles them: `has_review_scores = 0` and the
  score columns take the training median; the "no reviews" state is itself
  informative (the report shows it predicts a budget tier).

Required fields (missing -> MissingFieldError):
    room_type, accommodates, district, amenities, host_listings,
    availability_365, number_of_reviews

Optional fields and their documented fallbacks (see OPTIONAL_FIELDS above
for the full list and the reasoning behind each one):
    bedrooms, beds, minimum_nights -> corpus median
    bathrooms                       -> corpus median
    review scores                   -> training median, has_review_scores = 0
    first_review / last_review      -> "never reviewed"
    number_of_reviews_ltm/_l30d     -> 0
    name / description               -> ""
    property_type                   -> derived from room_type
    host flags                       -> False

Usage
-----
    python src/predict.py                  # score three real listings
    from predict import predict_premium    # score your own listing
    predict_premium({"room_type": "Entire home/apt", ...})
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV, GroupKFold, GroupShuffleSplit

# `src` is the script directory, so the flat project imports work both when
# this file is run as a script and when it is imported as `src.predict`.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from classification import MODEL_ZOO, make_pipeline  # noqa: E402
from config import (  # noqa: E402
    AMENITY_BUCKETS,
    LISTINGS,
    PREMIUM_QUANTILE,
    PRO_HOST_THRESHOLD,
    RANDOM_STATE,
    TEST_SIZE,
)
from data import (  # noqa: E402
    MIN_PROPERTY_TYPE_COUNT,
    SCRAPE_DATE,
    _amenity_frame,
    _parse_bathrooms,
    add_premium_label,
    load_listings,
    modelling_matrix,
)

# --------------------------------------------------------------------------- #
# The final model in src/classification.py (highest grouped nested-CV F1).
# --------------------------------------------------------------------------- #
FINAL_MODEL_NAME = "Gradient boosting"

# Fields the tool cannot responsibly invent a value for. If one of these is
# absent from the listing dictionary the call raises MissingFieldError naming
# every missing field. Nothing is imputed silently.
REQUIRED_FIELDS = (
    "room_type",
    "accommodates",
    "district",
    "amenities",
    "host_listings",
    "availability_365",
    "number_of_reviews",
)

# Every other accepted field has one explicit fallback. Each fallback is
# applied only when the field is absent (or NaN), is listed in the notes
# returned by predict_with_report(), and never happens silently.
#
# The fallbacks reproduce exactly what src/data.py does to the corpus:
#   bedrooms, beds, minimum_nights -> the corpus median
#   bathrooms                       -> the corpus median (the raw file's
#                                     `bathrooms` column is 100% empty, so
#                                     data.py parses `bathrooms_text` and
#                                     median-fills the remainder)
#   review score fields             -> "no reviews" treatment: the training
#                                     median, with has_review_scores = 0
#   first_review / last_review      -> "never reviewed" treatment:
#                                     days_since_last_review = 9999,
#                                     listing_age_days = 0,
#                                     reviews_per_month_calc = 0
#   number_of_reviews_ltm/_l30d     -> 0 ("no recent reviews")
#   name / description               -> "" (length 0; data.py fills
#                                     name_len / desc_len with 0)
#   property_type                   -> derived from room_type
#   host flags                       -> False (unknown host attributes)
OPTIONAL_FIELDS = (
    "bathrooms",
    "review_scores_rating",
    "review_scores_location",
    "review_scores_value",
    "review_scores_cleanliness",
    "bedrooms",
    "beds",
    "minimum_nights",
    "property_type",
    "first_review",
    "last_review",
    "number_of_reviews_ltm",
    "number_of_reviews_l30d",
    "host_is_superhost",
    "host_identity_verified",
    "host_has_profile_pic",
    "name",
    "description",
)

# room_type -> property_type, used when the caller does not supply a
# property_type. The mapping mirrors the raw file's dominant pairing.
ROOM_TYPE_TO_PROPERTY = {
    "Entire home/apt": "Entire rental unit",
    "Entire room": "Entire rental unit",
    "Entire place": "Entire rental unit",
    "Private room": "Private room in rental unit",
    "Shared room": "Room in rental unit",
    "Hotel room": "Room in hotel",
}

REVIEW_SCORE_COLS = (
    "review_scores_rating",
    "review_scores_location",
    "review_scores_value",
    "review_scores_cleanliness",
)

# Price-derived columns are the target, not a predictor, so they are refused
# outright rather than ignored (see the module docstring).
PRICE_DERIVED_BLOCKED = (
    "price",
    "price_log",
    "price_per_person",
    "price_quote_price_per_night",
    "price_quote_total_price",
    "price_quote_raw",
    "price_quote_checkin_date",
    "price_quote_checkout_date",
    "estimated_revenue_l365d",
    "premium",
)


class MissingFieldError(ValueError):
    """Raised when a required field is absent from the listing dictionary."""


class _Reference:
    """Everything the tool needs from the training data.

    Holds the fitted pipeline plus the constants that `src/data.py` derives
    from the corpus (medians, the property-type keep-list, the amenity
    buckets). Keeping them here means a single listing is cleaned with exactly
    the same rules as the 6,603 training rows.
    """

    def __init__(self) -> None:
        self.df = load_listings()
        df, threshold = add_premium_label(self.df, PREMIUM_QUANTILE)
        X, y, num_cols, cat_cols = modelling_matrix(df)
        groups = df.loc[X.index, "host_id"].to_numpy()

        self.threshold = float(threshold)
        self.num_cols = list(num_cols)
        self.cat_cols = list(cat_cols)
        self.columns = list(X.columns)

        # Medians as computed on the modelling matrix (the same table the
        # model was fitted on), so imputation matches the training data.
        self.median = {c: float(X[c].median()) for c in X.columns
                       if pd.api.types.is_numeric_dtype(X[c])}
        # data.py median-fills bedrooms/beds/bathrooms on the FULL corpus
        # (priced and unpriced) before the priced-only modelling matrix is
        # built, so those three medians come from `self.df`.
        self.bedroom_median = float(self.df["bedrooms"].median())
        self.beds_median = float(self.df["beds"].median())
        self.bathroom_median = float(self.df["bathrooms"].median())

        # Property-type keep-list: same rule as data.py (>= 60 rows).
        counts = self.df["property_type"].value_counts()
        self.property_keep = set(counts[counts >= MIN_PROPERTY_TYPE_COUNT].index)

        # ---- final model: identical to classification.py ------------------
        spec = MODEL_ZOO[FINAL_MODEL_NAME]
        gss = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE,
                                random_state=RANDOM_STATE)
        tr_idx, _ = next(gss.split(X, y, groups))
        grid = GridSearchCV(
            make_pipeline(spec["est"], num_cols, cat_cols, spec["scale"]),
            spec["grid"],
            cv=GroupKFold(n_splits=3),
            scoring="f1",
            n_jobs=-1,
            refit=True,
        )
        grid.fit(X.iloc[tr_idx], y.iloc[tr_idx], groups=groups[tr_idx])
        self.model = grid.best_estimator_
        self.best_params = grid.best_params_
        self.n_train = int(len(tr_idx))
        self.n_hosts = int(len(np.unique(groups)))


_REFERENCE: _Reference | None = None


def get_reference() -> _Reference:
    """Load the data and fit the final model once, then cache it."""
    global _REFERENCE
    if _REFERENCE is None:
        _REFERENCE = _Reference()
    return _REFERENCE


# --------------------------------------------------------------------------- #
# Raw listing -> feature row (mirrors src/data.py)
# --------------------------------------------------------------------------- #
def _is_missing(value) -> bool:
    """True for None and for NaN/NaT/empty-string values.

    The raw Inside Airbnb CSV stores blanks as NaN, not None, so a naive
    `raw.get(key) is None` check would silently treat "no review score" as
    "has a review score".
    """
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _as_float(value, default: float | None = None) -> float | None:
    if _is_missing(value):
        return default
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return default if np.isnan(out) else out


def _parse_bathroom_value(value, fallback: float) -> float:
    """Accept a number ('1.5') or free text ('1.5 baths', 'Shared half-bath')."""
    if _is_missing(value):
        return fallback
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    text = str(value)
    parsed = _parse_bathrooms(pd.Series([text], index=[0]),
                              pd.Series([np.nan], index=[0]))
    got = float(parsed.iloc[0])
    return got if not np.isnan(got) else fallback


def _amenities_to_json(value) -> str:
    """`data.py` reads the raw file's amenities column as a JSON string."""
    if isinstance(value, str):
        try:
            json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return "[]"
        return value
    if value is None:
        return "[]"
    if isinstance(value, (list, tuple, set)):
        return json.dumps([str(v).strip() for v in value if str(v).strip()])
    return "[]"


def _property_type_for(raw: dict, ref: _Reference) -> tuple[str, bool]:
    """Return (property_type_g, was_derived)."""
    prop = raw.get("property_type")
    derived = False
    if _is_missing(prop):
        prop = ROOM_TYPE_TO_PROPERTY.get(str(raw.get("room_type", "")).strip())
        derived = True
    prop = str(prop).strip() if prop is not None else ""
    if prop not in ref.property_keep:
        prop = "Other"
    return prop, derived


def build_feature_row(raw: dict, ref: _Reference) -> tuple[pd.DataFrame, list[str]]:
    """Turn one raw listing dict into the model's feature row.

    Returns (one-row DataFrame with exactly the training columns, list of
    notes describing every fallback that was applied).
    """
    if not isinstance(raw, dict):
        raise TypeError(f"listing must be a dict, got {type(raw).__name__}")

    blocked = [c for c in PRICE_DERIVED_BLOCKED if c in raw]
    if blocked:
        raise ValueError(
            "price-derived field(s) are not accepted as predictors: "
            + ", ".join(blocked)
            + " | the target IS the price tier, so these would leak the answer"
        )

    missing = [f for f in REQUIRED_FIELDS if _is_missing(raw.get(f))]
    if missing:
        raise MissingFieldError(
            "missing required field(s): " + ", ".join(missing)
            + f" | required = {', '.join(REQUIRED_FIELDS)}"
        )

    notes: list[str] = []

    # --- raw scalars ------------------------------------------------------
    # Note: `or` must not be used here — 0 is a legitimate value for
    # availability_365 (a host who blocks every night) and for accommodates.
    room_type = str(raw["room_type"]).strip()
    district = str(raw["district"]).strip()
    accommodates = _as_float(raw.get("accommodates"), 1.0)
    if accommodates is None:
        accommodates = 1.0
    bedrooms = _as_float(raw.get("bedrooms"))
    minimum_nights = _as_float(raw.get("minimum_nights"))
    host_listings = int(_as_float(raw["host_listings"], 1.0) or 1.0)
    host_listings = max(1, host_listings)
    availability_365 = _as_float(raw["availability_365"], 365.0)
    if availability_365 is None:
        availability_365 = 365.0
    number_of_reviews = _as_float(raw["number_of_reviews"], 0.0)
    if number_of_reviews is None:
        number_of_reviews = 0.0
    name = "" if _is_missing(raw.get("name")) else str(raw["name"])
    description = "" if _is_missing(raw.get("description")) else str(raw["description"])

    # data.py fills these three with the corpus median before modelling.
    if bedrooms is None:
        bedrooms = ref.bedroom_median
        notes.append(f"bedrooms: corpus median {bedrooms:g} used")
    if minimum_nights is None:
        minimum_nights = ref.median["minimum_nights"]
        notes.append(f"minimum_nights: corpus median {minimum_nights:g} used")

    # bathrooms: median fallback mirrors data.py's own median fill.
    bathrooms = _parse_bathroom_value(raw.get("bathrooms"), ref.bathroom_median)
    if _is_missing(raw.get("bathrooms")):
        notes.append(f"bathrooms: corpus median {ref.bathroom_median:g} used")

    beds = _as_float(raw.get("beds"))
    if beds is None:
        beds = ref.beds_median
        notes.append(f"beds: corpus median {beds:g} used")

    # --- host flags --------------------------------------------------------
    def _flag(key: str) -> int:
        value = raw.get(key)
        if _is_missing(value):
            notes.append(f"{key}: unknown, treated as False")
            return 0
        if isinstance(value, str):
            return int(value.strip().lower() in {"t", "true", "1", "yes"})
        return int(bool(value))

    superhost = _flag("host_is_superhost")
    identity_verified = _flag("host_identity_verified")
    has_profile_pic = _flag("host_has_profile_pic")

    # --- reviews -----------------------------------------------------------
    # has_review_scores mirrors data.py: it is 1 iff the rating is present.
    has_review_scores = int(not _is_missing(raw.get("review_scores_rating")))
    scores = {}
    for col in REVIEW_SCORE_COLS:
        value = _as_float(raw.get(col))
        if value is None:
            value = ref.median[col]
            notes.append(f"{col}: training median {value:g} (no review score)")
        scores[col] = value

    first_review = _as_datetime(raw.get("first_review"))
    last_review = _as_datetime(raw.get("last_review"))
    has_review = int(first_review is not None)
    if first_review is None:
        notes.append("first_review/last_review: never reviewed")
    if last_review is None:
        days_since_last_review = np.nan       # -> 9999, as in data.py
    else:
        days_since_last_review = float((SCRAPE_DATE - last_review).days)
    if first_review is None:
        listing_age_days = np.nan             # -> 0, as in data.py
    else:
        listing_age_days = float((SCRAPE_DATE - first_review).days)
    if first_review is None or last_review is None:
        review_span_days = np.nan
    else:
        review_span_days = float((last_review - first_review).days)

    if review_span_days is not None and not np.isnan(review_span_days):
        months = max(review_span_days / 30.44, 1.0)
        reviews_per_month_calc = min(number_of_reviews / months, 30.0)
    else:
        reviews_per_month_calc = np.nan       # -> 0, as in data.py

    n_reviews_ltm = _as_float(raw.get("number_of_reviews_ltm"))
    if n_reviews_ltm is None:
        n_reviews_ltm = 0.0
        notes.append("number_of_reviews_ltm: 0 (no recent reviews)")
    n_reviews_l30d = _as_float(raw.get("number_of_reviews_l30d"))
    if n_reviews_l30d is None:
        n_reviews_l30d = 0.0
        notes.append("number_of_reviews_l30d: 0 (no recent reviews)")

    # --- amenities ---------------------------------------------------------
    amenities_json = _amenities_to_json(raw.get("amenities"))
    am = _amenity_frame(pd.Series([amenities_json], index=[0]))
    amenity_count = int(am["amenity_count"].iloc[0])
    n_amenity_buckets = int(am.drop(columns="amenity_count").sum(axis=1).iloc[0])

    # --- categorical --------------------------------------------------------
    property_type_g, prop_derived = _property_type_for(raw, ref)
    if prop_derived:
        notes.append(f"property_type: derived from room_type -> {property_type_g}")

    row = {
        "accommodates": accommodates,
        "bedrooms": bedrooms,
        "beds": beds,
        "bathrooms": bathrooms,
        "amenity_count": amenity_count,
        "n_amenity_buckets": n_amenity_buckets,
        "minimum_nights": minimum_nights,
        "availability_365": availability_365,
        "open_rate_365": availability_365 / 365.0,
        "number_of_reviews": number_of_reviews,
        "number_of_reviews_ltm": n_reviews_ltm,
        "number_of_reviews_l30d": n_reviews_l30d,
        "reviews_per_month_calc": reviews_per_month_calc,
        "days_since_last_review": days_since_last_review,
        "listing_age_days": listing_age_days,
        "review_scores_rating": scores["review_scores_rating"],
        "review_scores_location": scores["review_scores_location"],
        "review_scores_value": scores["review_scores_value"],
        "review_scores_cleanliness": scores["review_scores_cleanliness"],
        "host_listings": host_listings,
        "superhost": superhost,
        "host_identity_verified": identity_verified,
        "name_len": len(name),
        "desc_len": len(description),
        "has_review_scores": has_review_scores,
        "room_type": room_type,
        "property_type_g": property_type_g,
        "district": district,
    }
    for name_ in AMENITY_BUCKETS:
        row[f"am_{name_}"] = int(am[f"am_{name_}"].iloc[0])

    X_row = pd.DataFrame([row])

    # The remaining NaNs are exactly the ones data.py fills in
    # modelling_matrix; we apply the same fills here.
    X_row["days_since_last_review"] = X_row["days_since_last_review"].fillna(9999)
    X_row["listing_age_days"] = X_row["listing_age_days"].fillna(0)
    X_row["reviews_per_month_calc"] = X_row["reviews_per_month_calc"].fillna(0)
    X_row["minimum_nights"] = X_row["minimum_nights"].fillna(ref.median["minimum_nights"])

    X_row = X_row.reindex(columns=ref.columns)
    if X_row[ref.num_cols].isna().any().any():
        bad = [c for c in ref.num_cols if X_row[c].isna().any()]
        raise ValueError(f"feature row has NaN in numeric columns: {bad}")
    return X_row, notes


def _as_datetime(value):
    if value is None:
        return None
    ts = pd.to_datetime(value, errors="coerce")
    if pd.isna(ts):
        return None
    return ts


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #
def predict_with_report(listing: dict) -> dict:
    """Score one raw listing and return probability, class and fallback notes."""
    ref = get_reference()
    X_row, notes = build_feature_row(listing, ref)
    proba = float(ref.model.predict_proba(X_row)[0, 1])
    klass = int(ref.model.predict(X_row)[0])
    return {
        "probability": proba,
        "predicted_class": "Premium" if klass == 1 else "Standard",
        "notes": notes,
    }


def predict_premium(listing: dict) -> float:
    """Return the probability that a raw listing belongs to the premium tier.

    `listing` is a dictionary of RAW fields, e.g.
        {"room_type": "Entire home/apt", "accommodates": 4, "bedrooms": 2,
         "bathrooms": 1.5, "minimum_nights": 1, "district": "Yau Tsim Mong",
         "amenities": ["Wifi", "Kitchen", "Elevator"], "host_listings": 3,
         "availability_365": 300, "number_of_reviews": 42,
         "review_scores_rating": 4.9, "review_scores_location": 4.8,
         "review_scores_value": 4.7, "review_scores_cleanliness": 4.9,
         "name": "Bright 2BR with harbour view", "description": "..."}

    Price-derived fields are rejected (see the module docstring).
    """
    return predict_with_report(listing)["probability"]


# --------------------------------------------------------------------------- #
# Demo: three real listings from data/raw
# --------------------------------------------------------------------------- #
def _raw_dict(row: pd.Series) -> dict:
    """Extract the raw fields this tool accepts from a raw Inside Airbnb row."""
    return {
        "room_type": row["room_type"],
        "accommodates": row["accommodates"],
        "bedrooms": row["bedrooms"],
        "bathrooms": row["bathrooms_text"],
        "minimum_nights": row["minimum_nights"],
        "district": row["neighbourhood_cleansed"],
        "amenities": json.loads(row["amenities"]) if isinstance(row["amenities"], str) else [],
        "host_listings": row["calculated_host_listings_count"],
        "availability_365": row["availability_365"],
        "number_of_reviews": row["number_of_reviews"],
        "number_of_reviews_ltm": row["number_of_reviews_ltm"],
        "number_of_reviews_l30d": row["number_of_reviews_l30d"],
        "review_scores_rating": row["review_scores_rating"],
        "review_scores_location": row["review_scores_location"],
        "review_scores_value": row["review_scores_value"],
        "review_scores_cleanliness": row["review_scores_cleanliness"],
        "beds": row["beds"],
        "property_type": row["property_type"],
        "first_review": row["first_review"],
        "last_review": row["last_review"],
        "host_is_superhost": row["host_is_superhost"],
        "host_identity_verified": row["host_identity_verified"],
        "host_has_profile_pic": row["host_has_profile_pic"],
        "name": row["name"],
        "description": row["description"],
    }


def main() -> int:
    ref = get_reference()
    print("[PREDICT] final model:", FINAL_MODEL_NAME,
          "| params:", ref.best_params,
          f"| trained on {ref.n_train:,} listings from {ref.n_hosts:,} hosts",
          "| seed 42")
    print(f"[PREDICT] premium cut-off: HK${ref.threshold:,.0f} "
          f"(top quartile of asking price)")

    raw = pd.read_csv(LISTINGS, low_memory=False)
    priced = raw[raw["price"].notna()].copy()
    priced["price_num"] = (priced["price"].astype("string")
                           .str.replace(r"[$,]", "", regex=True)
                           .astype(float))
    priced = priced.sort_values("price_num").reset_index(drop=True)

    # Three real listings, picked by price percentile rather than by the
    # extreme minimum/maximum: the cheapest and dearest rows in this market
    # are outliers (HK$0.73 and HK$150,100) and would not illustrate the model
    # well. We use the 10th percentile, the row closest to the cut-off, and
    # the 90th percentile.
    def _pick(q: float) -> pd.Series:
        target = priced["price_num"].quantile(q)
        return priced.loc[(priced["price_num"] - target).abs().idxmin()]

    picks = [
        ("budget listing (P10)", _pick(0.10)),
        ("near the cut-off", priced.loc[(priced["price_num"] - ref.threshold).abs().idxmin()]),
        ("premium listing (P90)", _pick(0.90)),
    ]

    print("\n--- three real listings from data/raw ---\n")
    for label, row in picks:
        listing = _raw_dict(row)
        result = predict_with_report(listing)
        actual_tier = "Premium" if row["price_num"] >= ref.threshold else "Standard"
        print(f"[{label}] {str(row['name'])[:58]}")
        print(f"  actual price        : HK${row['price_num']:,.2f}")
        print(f"  actual tier         : {actual_tier}")
        print(f"  predicted P(premium): {result['probability']:.3f}")
        print(f"  predicted class     : {result['predicted_class']}")
        if result["notes"]:
            print("  fallbacks applied   : " + "; ".join(result["notes"]))
        print()

    print("done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
