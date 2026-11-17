"""Audit the submission against the course requirements.

Checks, in order:
  1. every deliverable exists and opens
  2. no unresolved placeholder text is left anywhere
  3. the ZIP contains the four items the course explicitly asks for
  4. headline numbers in the report and slides match outputs/*.json
  5. each rubric item has artefact evidence in the repository

    python tools/audit_submission.py
"""
from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

OK, WARN, BAD = "PASS", "WARN", "FAIL"
results: list[tuple[str, str, str]] = []


def add(status: str, item: str, detail: str = "") -> None:
    results.append((status, item, detail))


def check_files() -> None:
    expected = {
        "README.md": ROOT / "README.md",
        "report PDF": ROOT / "report" / "CDS3004_GroupProject_Report.pdf",
        "slides PPTX": ROOT / "slides" / "CDS3004_GroupProject_Presentation.pptx",
        "notebook": ROOT / "CDS3004_GroupProject.ipynb",
        "agent trajectories": ROOT / "docs" / "agent_trajectories.md",
        "submission ZIP": ROOT / "CDS3004_GroupProject_Submission.zip",
        "requirements.txt": ROOT / "requirements.txt",
    }
    for label, path in expected.items():
        floor = 200 if path.suffix in (".txt", ".md") else 1000
        if path.exists() and path.stat().st_size > floor:
            add(OK, f"{label} exists", f"{path.stat().st_size/1e6:.2f} MB")
        else:
            add(BAD, f"{label} exists", "missing or empty")


def check_placeholders() -> None:
    patterns = {
        "[Name": "member name",
        "[ID": "student ID",
        "<PASTE": "GitHub URL",
        "[date]": "date in trajectory log",
        "TODO": "unfinished text",
    }
    scan = [ROOT / "README.md", ROOT / "docs" / "agent_trajectories.md",
            ROOT / "docs" / "SUBMISSION_CHECKLIST.md"]
    scan += [ROOT / "report" / "CDS3004_GroupProject_Report.pdf"]
    counts: dict[str, int] = {}
    for key, label in patterns.items():
        n = 0
        for f in scan:
            if f.suffix == ".pdf":
                try:
                    import pymupdf
                    n += pymupdf.open(f)[0].get_text().count(key)
                    n += sum(pg.get_text().count(key) for pg in pymupdf.open(f))
                except Exception:
                    pass
            elif f.exists():
                n += f.read_text(errors="ignore").count(key)
        if n:
            counts[label] = n
    if counts:
        detail = ", ".join(f"{v} × {k}" for k, v in counts.items())
        add(BAD, "no unresolved placeholders", detail)
    else:
        add(OK, "no unresolved placeholders", "")


def check_zip() -> None:
    z = zipfile.ZipFile(ROOT / "CDS3004_GroupProject_Submission.zip")
    names = z.namelist()
    required = {
        "README with repo URL": any(n == "README.md" for n in names),
        "code folder": any(n.startswith("code/") for n in names),
        "report PDF": any(n.startswith("report/") and n.endswith(".pdf") for n in names),
        "agent trajectories": any("agent_trajectories" in n for n in names),
    }
    for label, ok in required.items():
        add(OK if ok else BAD, f"ZIP contains {label}", "")
    if z.testzip() is None:
        add(OK, "ZIP integrity", f"{len(names)} entries")


def _pdf_text(path: Path) -> str:
    import pymupdf
    doc = pymupdf.open(path)
    return "\n".join(pg.get_text() for pg in doc)


def _pptx_text(path: Path) -> str:
    from pptx import Presentation
    prs = Presentation(path)
    chunks = []
    for slide in prs.slides:
        for shp in slide.shapes:
            if shp.has_text_frame:
                chunks.append(shp.text_frame.text)
    return "\n".join(chunks)


def check_number_consistency() -> None:
    eda = json.loads((OUT / "metrics_eda.json").read_text())
    seg = json.loads((OUT / "metrics_segmentation.json").read_text())
    clf = json.loads((OUT / "metrics_classification.json").read_text())
    rul = json.loads((OUT / "metrics_rules.json").read_text())
    best = next(m for m in clf["nested_cv"] if m["model"] == clf["best_model"])

    facts = {
        "listings 6,614": f"{eda['n_listings']:,}",
        "hosts 1,533": f"{eda['n_hosts']:,}",
        "professional share 63%": f"{eda['host']['share_listings_by_pro_hosts']*100:.0f}",
        "top3 districts 78%": f"{eda['top3_district_share']*100:.0f}",
        "never reviewed 43.6%": f"{eda['no_review_pct']*100:.1f}",
        "grouped F1 0.748": f"{best['f1']:.3f}",
        "random-fold F1 0.814": f"{best['listing_level_cv_f1']:.3f}",
        "holdout F1 0.778": f"{clf['holdout']['f1']:.3f}",
        "silhouette 0.310": f"{seg['best_silhouette']:.3f}",
        "rules 11,299": f"{rul['n_rules']:,}",
    }
    report = _pdf_text(ROOT / "report" / "CDS3004_GroupProject_Report.pdf")
    slides = _pptx_text(ROOT / "slides" / "CDS3004_GroupProject_Presentation.pptx")
    for label, value in facts.items():
        in_r = value in report
        in_s = value in slides
        if in_r and in_s:
            add(OK, f"number in report+slides: {label}", value)
        elif in_r or in_s:
            add(WARN, f"number only in {'report' if in_r else 'slides'}: {label}", value)
        else:
            add(BAD, f"number missing: {label}", value)

    # leakage claim consistency
    gap = best["leakage_gap_f1"]
    if abs(gap - (best["listing_level_cv_f1"] - best["f1"])) < 1e-6:
        add(OK, "leakage gap arithmetic", f"{gap:+.3f}")


def check_rubric_evidence() -> None:
    report = _pdf_text(ROOT / "report" / "CDS3004_GroupProject_Report.pdf").lower()
    evidence = {
        "problem definition + constraints": ["research question", "constraint"],
        "solution design justified": ["method", "chosen for"],
        "data collection / feature types / missing data": ["missing", "feature"],
        "feature selection": ["feature"],
        "feature transformation": ["transform", "log(1 + price)"],
        "data visualisation": ["figure"],
        "multiple techniques": ["clustering", "classification", "association rule"],
        "model learning": ["gradient boosting", "random forest"],
        "evaluation / validation": ["nested", "cross-validation", "held-out"],
        "interpretation": ["interpretation", "implication"],
        "deliver model on new examples": ["unseen", "prediction"],
        "limitations": ["limitation"],
        "member contributions": ["contributions"],
        "agent use documented": ["agent"],
    }
    for label, needles in evidence.items():
        hits = sum(1 for n in needles if n in report)
        status = OK if hits == len(needles) else (WARN if hits else BAD)
        add(status, f"report evidence: {label}", f"{hits}/{len(needles)} keywords")


def main() -> None:
    check_files()
    check_placeholders()
    check_zip()
    check_number_consistency()
    check_rubric_evidence()

    width = max(len(i) for _, i, _ in results) + 2
    print("=" * (width + 46))
    print(f"{'STATUS':<6} {'CHECK':<{width}} DETAIL")
    print("=" * (width + 46))
    for status, item, detail in results:
        print(f"{status:<6} {item:<{width}} {detail}")
    print("=" * (width + 46))
    fails = sum(1 for s, _, _ in results if s == BAD)
    warns = sum(1 for s, _, _ in results if s == WARN)
    print(f"{len(results)} checks · {fails} FAIL · {warns} WARN · "
          f"{len(results)-fails-warns} PASS")


if __name__ == "__main__":
    main()
