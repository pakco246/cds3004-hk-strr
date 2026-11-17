"""Shared configuration for the CDS3004 group project.

Project: Hong Kong's Short-Term Rental Market
Course : CDS3004 Data Mining, 2026/27 Term 1 (Lingnan University)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
FIG = ROOT / "figures"
OUT = ROOT / "outputs"
for _d in (FIG, OUT):
    _d.mkdir(parents=True, exist_ok=True)

LISTINGS = DATA_RAW / "listings_full.csv.gz"
CALENDAR = DATA_RAW / "calendar.csv.gz"
REVIEWS = DATA_RAW / "reviews.csv.gz"

RANDOM_STATE = 42
TEST_SIZE = 0.20
PREMIUM_QUANTILE = 0.75      # top quartile of nightly price = "premium"
PRO_HOST_THRESHOLD = 10      # >=10 listings in the scrape = professional operator
MIN_SUPPORT = 0.05
MIN_CONFIDENCE = 0.55
MIN_LIFT = 1.20

# --- Plot style (kept consistent across every figure) -----------------------
PALETTE = ["#1f4e79", "#c00000", "#2e7d32", "#ed7d31", "#6a3d9a", "#0f9b8e"]
CLUSTER_COLORS = ["#1f4e79", "#c00000", "#2e7d32", "#ed7d31", "#6a3d9a", "#0f9b8e"]

PLOT_RC = {
    "figure.dpi": 130,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": ":",
    "legend.frameon": False,
    "figure.facecolor": "white",
}

# HK's 18 districts grouped into the three conventional regions.
DISTRICT_REGION = {
    "Central & Western": "Hong Kong Island",
    "Wan Chai": "Hong Kong Island",
    "Eastern": "Hong Kong Island",
    "Southern": "Hong Kong Island",
    "Yau Tsim Mong": "Kowloon",
    "Sham Shui Po": "Kowloon",
    "Kowloon City": "Kowloon",
    "Wong Tai Sin": "Kowloon",
    "Kwun Tong": "Kowloon",
    "Kwai Tsing": "New Territories",
    "Tsuen Wan": "New Territories",
    "Tuen Mun": "New Territories",
    "Yuen Long": "New Territories",
    "North": "New Territories",
    "Tai Po": "New Territories",
    "Sha Tin": "New Territories",
    "Sai Kung": "New Territories",
    "Islands": "New Territories",
}

# Canonical amenity buckets: label -> regex over the raw Airbnb amenity text.
AMENITY_BUCKETS = {
    "Wifi": r"wifi|internet",
    "Kitchen": r"kitchen(?!ette)|cooking basics|dishes and silverware|refrigerator|stove|oven|microwave",
    "Air conditioning": r"air conditioning|ac -|window ac|split type",
    "Washer/dryer": r"washer|dryer|laundry",
    "Self check-in": r"self check-in|lockbox|keypad",
    "Dedicated workspace": r"workspace|desk|office",
    "Elevator": r"elevator|lift",
    "Gym": r"gym|exercise equipment|fitness",
    "Pool": r"pool",
    "Hot tub": r"hot tub|jacuzzi",
    "Balcony/view": r"balcony|patio|sea view|harbour|harbor view|city skyline|skyline view|waterfront|beach",
    "Parking": r"parking|garage",
    "Bathtub": r"bathtub|bath tub",
    "Heating": r"heating|heated",
    "Pets allowed": r"pets allowed|pet friendly",
    "Breakfast": r"breakfast",
    "Smoke alarm": r"smoke alarm",
    "Long-term stays": r"long term stays|long-term stays|monthly",
    "EV charger": r"ev charger|electric vehicle",
    "Private entrance": r"private entrance|entire (?:home|place)",
}
