"""Download the three source files from Inside Airbnb into data/raw/.

The raw files are not committed to the repository (22 MB), so this script is
the documented way to reproduce the analysis from scratch.

    python src/download_data.py
"""
from __future__ import annotations

import gzip
import shutil
import urllib.request
from pathlib import Path

from config import DATA_RAW

BASE = "https://data.insideairbnb.com/china/hk/hong-kong/2026-09-20"
FILES = {
    "listings_full.csv.gz": f"{BASE}/data/listings.csv.gz",
    "calendar.csv.gz": f"{BASE}/data/calendar.csv.gz",
    "reviews.csv.gz": f"{BASE}/data/reviews.csv.gz",
}


def main() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = DATA_RAW / name
        if dest.exists():
            print(f"skip   {name} (already present)")
            continue
        print(f"fetch  {name} ...", end=" ", flush=True)
        tmp = dest.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(dest)
        size = dest.stat().st_size / 1e6
        print(f"{size:.1f} MB")
    print("\nAll files present in", DATA_RAW)
    print("Next:  python src/run_all.py")


if __name__ == "__main__":
    main()
