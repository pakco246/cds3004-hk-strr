"""Assemble the submission ZIP required by the course.

Contents (one ZIP file):
  1. README.md            — includes the public GitHub repository URL
  2. code/                — the project code as it exists in the GitHub repo
  3. report/              — project report, PDF only
  4. slides/              — presentation deck
  5. docs/                — agent-use trajectories (one record per member)
  6. figures/             — every figure at full resolution

    python tools/package_submission.py
"""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "CDS3004_GroupProject_Submission.zip"

INCLUDE_DIRS = {
    "src": ["*.py"],
    "tools": ["*.py"],
    "report": ["*.pdf"],
    "slides": ["*.pptx"],
    "docs": ["*.md", "*.pdf", "*.png"],
    "script": ["*.pdf", "*.md"],
    "figures": ["*.png"],
}
INCLUDE_FILES = ["README.md", "requirements.txt", ".gitignore",
                 "CDS3004_GroupProject.ipynb"]


def main() -> None:
    if ZIP.exists():
        ZIP.unlink()
    missing = []
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name in INCLUDE_FILES:
            src = ROOT / name
            if src.exists():
                z.write(src, f"code/{name}" if name.endswith((".ipynb",)) else name)
            else:
                missing.append(name)
        for folder, patterns in INCLUDE_DIRS.items():
            base = ROOT / folder
            if not base.exists():
                missing.append(folder + "/")
                continue
            for pat in patterns:
                for f in sorted(base.rglob(pat)):        # recursive: docs/trajectories/ too
                    rel = f.relative_to(base)
                    arc = (f"code/{folder}/{rel}" if folder in ("src", "tools")
                           else f"{folder}/{rel}")
                    z.write(f, arc)
    size = ZIP.stat().st_size / 1e6
    print(f"submission -> {ZIP.name}  ({size:.1f} MB)")
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
    by_top: dict[str, int] = {}
    for n in names:
        by_top[n.split("/")[0]] = by_top.get(n.split("/")[0], 0) + 1
    for k, v in sorted(by_top.items()):
        print(f"  {k:<12} {v} file(s)")
    if missing:
        print("  WARNING missing:", ", ".join(missing))


if __name__ == "__main__":
    main()
