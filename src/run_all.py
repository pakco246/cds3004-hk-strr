"""Run the whole project end to end and write one combined metrics file.

Usage
-----
    python src/run_all.py            # everything (~3-4 minutes)
    python src/run_all.py --skip-ml  # EDA only
"""
from __future__ import annotations

import argparse
import json
import time

import matplotlib

matplotlib.use("Agg")

import classification
import eda
import feature_selection
import rules
import segmentation
from config import OUT


def main(skip_ml: bool = False) -> dict:
    t0 = time.time()
    print("=" * 70)
    print("CDS3004 Group Project — Hong Kong short-term rental market")
    print("=" * 70)
    out = {"generated_at": time.strftime("%Y-%m-%d %H:%M:%S")}

    out["eda"] = eda.run()
    if not skip_ml:
        out["segmentation"] = segmentation.run()
        out["classification"] = classification.run()
        out["feature_selection"] = feature_selection.run()
        out["rules"] = rules.run()

    (OUT / "metrics_all.json").write_text(json.dumps(out, indent=2, default=str))
    print("=" * 70)
    print(f"done in {time.time() - t0:.1f}s -> {OUT/'metrics_all.json'}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-ml", action="store_true")
    args = ap.parse_args()
    main(skip_ml=args.skip_ml)
