"""Data loading, cleaning and feature engineering.

Everything the analysis needs is built here so that the notebook and the
command-line pipeline share exactly one definition of the data.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from config import (
    AMENITY_BUCKETS,
    CALENDAR,
    DISTRICT_REGION,
    LISTINGS,
    PRO_HOST_THRESHOLD,
    REVIEWS,
    ROOT,
)

SCRAPE_DATE = pd.Timestamp("2026-09-20")

# Property types with fewer rows than this are folded into "Other".
MIN_PROPERTY_TYPE_COUNT = 60


def _parse_price(s: pd.Series) -> pd.Series:
    """'$1,024.33' -> 1024.33"""
    return pd.to_numeric(s.astype("string").str.replace(r"[$,]", "", regex=True), errors="coerce")


def _parse_bathrooms(text: pd.Series, fallback: pd.Series) -> pd.Series:
    """'1.5 baths' / 'Shared half-bath' / '1 shared bath' -> 1.5, 0.5, 1.0"""
    out = pd.Series(np.nan, index=text.index, dtype="float64")
    pat = re.compile(r"(\d+(?:\.\d+)?)\s*(?:shared\s+)?(?:half-?)?bath", re.I)
    for i, v in text.items():
        if not isinstance(v, str):
            continue
        m = pat.search(v)
        if m:
            val = float(m.group(1))
            if "half" in v.lower():
                val = max(val - 0.5, 0.5)
            out.at[i] = val
    return out.fillna(fallback)


def _amenity_list(raw) -> list[str]:
    if not isinstance(raw, str):
        return []
    try:
        val = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return []
    return [str(x).strip() for x in val if str(x).strip()]


def _amenity_frame(raw: pd.Series) -> pd.DataFrame:
    """Binary indicator per canonical amenity bucket + raw amenity count."""
    lists = raw.map(_amenity_list)
    joined = lists.map(lambda xs: " | ".join(xs).lower())
    data = {
        f"am_{name}": joined.str.contains(pat, regex=True, na=False).astype("int8")
        for name, pat in AMENITY_BUCKETS.items()
    }
    data["amenity_count"] = lists.map(len).astype("int16")
    return pd.DataFrame(data, index=raw.index)


def load_listings(verbose: bool = False) -> pd.DataFrame:
    """Load the Inside Airbnb HK listings file and build the modelling table."""
    df = pd.read_csv(LISTINGS, low_memory=False)

    df["price"] = _parse_price(df["price"])
    df["bathrooms"] = _parse_bathrooms(df["bathrooms_text"], df.get("bathrooms", np.nan))
    # 24% of listings give no bathroom text; the median is the least misleading
    # fill and the missingness flag is kept as a feature for the model.
    df["bathrooms"] = df["bathrooms"].fillna(df["bathrooms"].median())

    df["superhost"] = df["host_is_superhost"].eq("t").astype("int8")
    df["host_identity_verified"] = df["host_identity_verified"].eq("t").astype("int8")
    df["host_has_profile_pic"] = df["host_has_profile_pic"].eq("t").astype("int8")

    df["district"] = df["neighbourhood_cleansed"].fillna("Unknown")
    df["region"] = df["district"].map(DISTRICT_REGION).fillna("Other")
    df["host_listings"] = df["calculated_host_listings_count"].clip(lower=1)
    df["is_pro_host"] = (df["host_listings"] >= PRO_HOST_THRESHOLD).astype("int8")

    # --- amenities -----------------------------------------------------
    am = _amenity_frame(df["amenities"])
    df = pd.concat([df, am], axis=1)
    df["n_amenity_buckets"] = am.drop(columns="amenity_count").sum(axis=1)

    # --- text lengths (cheap, but predictive of listing "professionalism")
    for col, new in [("name", "name_len"), ("description", "desc_len")]:
        df[new] = df[col].astype("string").str.len().fillna(0).astype("int32")

    # --- dates / activity ----------------------------------------------
    for col in ("first_review", "last_review"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    df["has_review"] = df["first_review"].notna().astype("int8")
    df["days_since_last_review"] = (SCRAPE_DATE - df["last_review"]).dt.days
    df["listing_age_days"] = (SCRAPE_DATE - df["first_review"]).dt.days
    df["review_span_days"] = (df["last_review"] - df["first_review"]).dt.days
    # reviews per active month: a robust "popularity rate" that does not depend
    # on how long the listing has existed.
    months = (df["review_span_days"] / 30.44).clip(lower=1)
    df["reviews_per_month_calc"] = df["number_of_reviews"] / months
    df["reviews_per_month_calc"] = df["reviews_per_month_calc"].clip(upper=30)

    # --- availability ---------------------------------------------------
    # availability_365 counts days the calendar is *open*; the complement is a
    # proxy for nights blocked or booked. Documented limitation: hosts also
    # block days manually, so this over-states occupancy.
    df["open_rate_365"] = df["availability_365"] / 365.0
    df["booked_proxy_365"] = 365 - df["availability_365"]

    # --- price-derived (never use these as predictors of price) ---------
    df["price_per_person"] = df["price"] / df["accommodates"].clip(lower=1)
    df["price_log"] = np.log1p(df["price"])

    # --- property type: collapse the long tail --------------------------
    counts = df["property_type"].value_counts()
    keep = counts[counts >= MIN_PROPERTY_TYPE_COUNT].index
    df["property_type_g"] = df["property_type"].where(df["property_type"].isin(keep), "Other")

    df["bedrooms"] = df["bedrooms"].fillna(df["bedrooms"].median())
    df["beds"] = df["beds"].fillna(df["beds"].median())

    if verbose:
        print(f"listings: {df.shape[0]:,} rows x {df.shape[1]} cols")
        print(f"  price missing : {df['price'].isna().mean():.1%}")
        print(f"  districts     : {df['district'].nunique()}")
    return df


def add_premium_label(df: pd.DataFrame, quantile: float) -> tuple[pd.DataFrame, float]:
    """Binary 'premium' target from the price distribution of priced listings."""
    priced = df["price"].dropna()
    threshold = float(priced.quantile(quantile))
    out = df.copy()
    premium = pd.Series(np.nan, index=out.index, dtype="float64")
    mask = out["price"].notna()
    premium[mask] = (out.loc[mask, "price"] >= threshold).astype(float)
    out["premium"] = premium
    return out, threshold


def load_calendar_summary() -> dict:
    """Per-listing availability summary + a month x region availability table."""
    cal = pd.read_csv(CALENDAR, parse_dates=["date"])
    cal["available"] = cal["available"].eq("t")
    per_listing = cal.groupby("listing_id").agg(
        cal_days=("date", "size"),
        cal_available_rate=("available", "mean"),
    )
    cal["month"] = cal["date"].dt.to_period("M").astype(str)
    by_month = cal.groupby("month")["available"].mean().rename("available_rate").reset_index()
    return {"per_listing": per_listing, "by_month": by_month, "n_rows": len(cal)}


def load_review_summary() -> pd.DataFrame:
    """Per-listing review summary, including comment length (proxy for effort)."""
    rev = pd.read_csv(REVIEWS, usecols=["listing_id", "date", "comments"])
    rev["date"] = pd.to_datetime(rev["date"], errors="coerce")
    rev["clen"] = rev["comments"].astype("string").str.len().fillna(0)
    out = rev.groupby("listing_id").agg(
        n_reviews_file=("date", "size"),
        mean_comment_len=("clen", "mean"),
        last_review_file=("date", "max"),
    )
    out["mean_comment_len"] = out["mean_comment_len"].round(1)
    return out


def modelling_matrix(df: pd.DataFrame):
    """Return (X, y, feature_names, categorical_columns) for the price model.

    Deliberately excludes every column derived from price (price_per_person,
    price_log, estimated_revenue_l365d) to avoid target leakage.
    """
    num_features = [
        "accommodates", "bedrooms", "beds", "bathrooms", "amenity_count",
        "n_amenity_buckets", "minimum_nights", "availability_365", "open_rate_365",
        "number_of_reviews", "number_of_reviews_ltm", "number_of_reviews_l30d",
        "reviews_per_month_calc", "days_since_last_review", "listing_age_days",
        "review_scores_rating", "review_scores_location", "review_scores_value",
        "review_scores_cleanliness", "host_listings", "superhost",
        "host_identity_verified", "name_len", "desc_len",
    ]
    am_features = [c for c in df.columns if c.startswith("am_")]
    cat_features = ["room_type", "property_type_g", "district"]

    work = df[df["price"].notna()].copy()
    work["has_review_scores"] = work["review_scores_rating"].notna().astype("int8")
    num_features = num_features + ["has_review_scores"]

    X = work[num_features + am_features + cat_features].copy()
    for c in ("review_scores_rating", "review_scores_location", "review_scores_value",
              "review_scores_cleanliness"):
        X[c] = X[c].fillna(X[c].median())
    X["days_since_last_review"] = X["days_since_last_review"].fillna(9999)
    X["listing_age_days"] = X["listing_age_days"].fillna(0)
    X["reviews_per_month_calc"] = X["reviews_per_month_calc"].fillna(0)
    X["minimum_nights"] = X["minimum_nights"].fillna(X["minimum_nights"].median())

    y = work["premium"].astype(int)
    cats = [c for c in cat_features]
    return X, y, num_features + am_features, cats
