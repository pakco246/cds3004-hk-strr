"""Build the copy-paste group message (MD + PDF) for the feature-selection task.

The message a member sends back to the group is the deliverable, not the code.
This script keeps the Markdown and the PDF in sync by generating both from one
source of truth: the `CONTENT` structure below.

    python src/build_fs_group_message.py

Outputs:
    docs/trajectories/hauhim-group-message.md
    docs/trajectories/hauhim-group-message.pdf

If you edit the Markdown by hand, edit `CONTENT` here instead and re-run, or
the two will drift.
"""
from __future__ import annotations

import html
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)

from config import ROOT

NAVY = colors.HexColor("#1F4E79")
RED = colors.HexColor("#C00000")
GREY = colors.HexColor("#333333")
MUTED = colors.HexColor("#6E6E6E")
LIGHT = colors.HexColor("#F2F5F9")
CODE_BG = colors.HexColor("#F6F6F6")

W, H = A4
CONTENT_W = W - 4.0 * cm

# Chinese support: embed a system CJK font so the hints render everywhere.
# Windows first (this repo is developed on Windows), then the macOS paths the
# other members' machines have.
CJK = "Helvetica"
CJK_BOLD = "Helvetica-Bold"
for _name, _path, _idx in (
    ("MSYH", r"C:\Windows\Fonts\msyh.ttc", 0),
    ("MSYHBD", r"C:\Windows\Fonts\msyhbd.ttc", 0),
    ("ArialUni", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", None),
):
    try:
        pdfmetrics.registerFont(TTFont(_name, _path, subfontIndex=_idx)
                                if _idx is not None else TTFont(_name, _path))
        CJK = _name
        if _name == "MSYHBD":
            CJK_BOLD = _name
        break
    except Exception:
        continue

styles = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=21, leading=25,
                            textColor=NAVY, spaceAfter=4),
    "sub": ParagraphStyle("s", fontName="Helvetica", fontSize=11, leading=15,
                          textColor=RED, spaceAfter=12),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=14, leading=18,
                         textColor=NAVY, spaceBefore=10, spaceAfter=5),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.8, leading=14,
                         textColor=colors.HexColor("#2E5E8C"), spaceBefore=8,
                         spaceAfter=3),
    "body": ParagraphStyle("b", fontName="Helvetica", fontSize=9.2, leading=13.2,
                           textColor=GREY, alignment=TA_JUSTIFY, spaceAfter=5),
    "li": ParagraphStyle("li", fontName="Helvetica", fontSize=9.2, leading=13.2,
                         textColor=GREY, alignment=TA_JUSTIFY, spaceAfter=2,
                         leftIndent=12, bulletIndent=3),
    "code": ParagraphStyle("c", fontName="Courier", fontSize=7.4, leading=9.4,
                           textColor=colors.HexColor("#1A1A1A"), spaceAfter=1),
    "cn": ParagraphStyle("cn", fontName=CJK, fontSize=9, leading=13,
                         textColor=GREY, spaceAfter=4),
    "small": ParagraphStyle("sm", fontName="Helvetica", fontSize=8.2, leading=11,
                            textColor=MUTED, spaceAfter=3),
    "note": ParagraphStyle("n", fontName="Helvetica-Oblique", fontSize=8.8,
                           leading=12.6, textColor=MUTED, alignment=TA_LEFT,
                           spaceAfter=4),
}

# --------------------------------------------------------------------------- #
# The message content — one source for both outputs.
# Blocks: ("h1"|"h2"|"p"|"ul"|"code"|"table"|"note"|"rule", payload)
# --------------------------------------------------------------------------- #
LINKS = {
    "branch": "https://github.com/pakco246/cds3004-hk-strr/tree/hauhim-feature-selection-2026-11-30",
    "commit": "https://github.com/pakco246/cds3004-hk-strr/commit/3632315",
    "pr": "https://github.com/pakco246/cds3004-hk-strr/pull/new/hauhim-feature-selection-2026-11-30",
    "traj": "https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/docs/trajectories/hauhim-feature-selection.md",
    "group": "https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/docs/agent_trajectories.md",
    "script": "https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/src/feature_selection.py",
    "table": "https://github.com/pakco246/cds3004-hk-strr/blob/hauhim-feature-selection-2026-11-30/outputs/tbl_feature_selection.csv",
}

# The ~200-word subsection that goes into the report (Section 4.5).
REPORT_SECTION = """Two selectors were run on the premium target and their top-20 lists compared. Mutual information and random-forest RFE agree on 16 of the top 20 features (Jaccard 0.67) and on 8 of the top 10; the shared core is capacity, unit type, room type, host portfolio size, minimum nights and amenity count, and the disagreements are all in the tail. The same nested, host-grouped cross-validation was then re-run on the mutual-information subsets, with the identical seed and folds: reducing 48 features to 20 costs 0.0005 F1 and 0.0115 ROC-AUC, which is within the noise of a five-fold estimate on 5,603 rows, and leaves premium recall unchanged at 0.703. Dropping to 10 is where the cost appears — F1 falls 2.6 points and ROC-AUC 2.8 points. The loss falls on the minority class: premium precision drops from 0.798 to 0.755 while standard recall barely moves, so the errors are pushed in the expensive direction. A leakage-free variant, in which the ranking is recomputed inside each outer training fold, confirms the ordering (top-20 F1 0.729, top-10 F1 0.722)."""

RANKING_TABLE = [
    ["#", "Mutual information", "RFE (random forest)"],
    ["1", "host_listings", "availability_365"],
    ["2", "accommodates", "host_listings"],
    ["3", "property_type_g", "property_type_g"],
    ["4", "bedrooms", "accommodates"],
    ["5", "room_type", "amenity_count"],
    ["6", "minimum_nights", "desc_len"],
    ["7", "amenity_count", "minimum_nights"],
    ["8", "beds", "room_type"],
    ["9", "n_amenity_buckets", "open_rate_365"],
    ["10", "availability_365", "bedrooms"],
    ["11", "open_rate_365", "n_amenity_buckets"],
    ["12", "review_scores_rating", "days_since_last_review"],
    ["13", "review_scores_cleanliness", "name_len"],
    ["14", "am_Dedicated workspace", "listing_age_days"],
    ["15", "am_Heating", "district"],
    ["16", "days_since_last_review", "beds"],
    ["17", "desc_len", "review_scores_cleanliness"],
    ["18", "am_Gym", "reviews_per_month_calc"],
    ["19", "has_review_scores", "number_of_reviews"],
    ["20", "reviews_per_month_calc", "review_scores_rating"],
]

CV_TABLE = [
    ["Feature set", "k", "Accuracy", "Bal. acc.", "F1", "ROC-AUC",
     "Premium precision", "Premium recall", "Standard recall"],
    ["All features", "48", "0.8810", "0.8218", "**0.7476**", "**0.9251**",
     "0.7981", "0.7032", "0.9404"],
    ["MI top-20", "20", "0.8806", "0.8216", "0.7471", "0.9136",
     "0.7968", "0.7032", "0.9400"],
    ["MI top-10", "10", "0.8663", "0.8083", "0.7219", "0.8967",
     "0.7547", "0.6918", "0.9247"],
]

DELTA_TABLE = [
    ["", "Premium precision", "Premium recall", "Standard precision", "Standard recall"],
    ["top-20 vs full", "−0.0013", "0.0000", "−0.0001", "−0.0004"],
    ["top-10 vs full", "**−0.0434**", "−0.0114", "−0.0048", "−0.0157"],
]

LEAKFREE_TABLE = [
    ["Feature set", "Accuracy", "F1", "ROC-AUC"],
    ["All features (fixed)", "0.8810", "0.7476", "0.9251"],
    ["Fold-local MI top-20", "0.8715", "0.7289", "0.9057"],
    ["Fold-local MI top-10", "0.8663", "0.7219", "0.8967"],
]

CHANGED_TABLE = [
    ["What", "Where"],
    ["The analysis", f"[`src/feature_selection.py`]({LINKS['script']}) (new, wired into `src/run_all.py`)"],
    ["The comparison table", f"[`outputs/tbl_feature_selection.csv`]({LINKS['table']})"],
    ["The two rankings", "`outputs/tbl_feature_selection_overlap.csv`, `tbl_feature_selection_ranking.csv`"],
    ["Everything, machine-readable", "`outputs/metrics_feature_selection.json`"],
    ["The figure", "`figures/fig16_feature_selection.png` — accuracy / F1 / ROC-AUC against k"],
    ["The report", "new Section 3.3 (method) and Section 4.5 (results), Tables 4.6–4.7, Figure 10"],
    ["The deck", "one new slide (12) — `src/build_slides.py` only; the .pptx is not committed, as before"],
    ["The notebook", "new section 4b, rebuilt and re-executed (27 cells, 62 outputs)"],
    ["The trajectory record", f"[`docs/agent_trajectories.md`]({LINKS['group']}) (section 6)"],
]

LINKS_TABLE = [
    ["What", "Where"],
    ["Branch", f"[`hauhim-feature-selection-2026-11-30`]({LINKS['branch']})"],
    ["Commits", f"[`3632315`]({LINKS['commit']}) — the analysis; `f70a2c5` — the trajectory"],
    ["Pull request", LINKS["pr"]],
    ["My trajectory", f"[`docs/trajectories/hauhim-feature-selection.md`]({LINKS['traj']})"],
]

CONTENT: list[tuple[str, object]] = [
    ("title", "Feature selection done — formal selection step for RQ3"),
    ("sub", "**From:** Tsang Hau Him (member 2) · **Date:** 30 Nov 2026 · "
            "**Branch:** `hauhim-feature-selection-2026-11-30`"),
    ("rule", None),

    ("h1", "TL;DR"),
    ("p", "The report had only *post-hoc* permutation importance — the model was built on all "
          "48 raw features and we then asked which of them mattered. That is an explanation, "
          "not a selection step. This adds the missing step: two selectors on the premium "
          "target, and the *existing* nested host-grouped CV re-run on their subsets with the "
          "same seed and the same folds."),
    ("p", "**Nothing else was touched.** `src/data.py` unchanged, target definition unchanged, "
          "hyper-parameter grids unchanged. The full-feature re-run reproduces the report's "
          "Table 4.3 exactly — 0.881 / 0.748 / 0.925 — which is the check that the protocol "
          "really is unchanged."),
    ("code", "git checkout hauhim-feature-selection-2026-11-30\n"
             "python src/feature_selection.py     # ~3 minutes"),
    ("h2", "Links"),
    ("table", LINKS_TABLE),
    ("rule", None),

    ("h1", "1. The comparison table"),
    ("p", "Same model (gradient boosting), same `StratifiedGroupKFold(5)` on `host_id`, same "
          "inner `GroupKFold(3)`, same hyper-parameter grid, same seed 42, same folds. Only "
          "the feature set changes."),
    ("table", CV_TABLE),
    ("p", "**48 → 20 is essentially free.** F1 −0.0005, ROC-AUC −0.0115 (about one AUC point, "
          "within the noise of a five-fold estimate on 5,603 rows), premium recall unchanged at "
          "0.703. **48 → 10 is a real cost:** F1 −0.0257 (2.6 points), ROC-AUC −0.0284, "
          "accuracy −1.5 points."),
    ("rule", None),

    ("h1", "2. Which class suffers at k = 10?"),
    ("p", "**The premium class**, and it is worth being precise about how."),
    ("table", DELTA_TABLE),
    ("p", "Standard recall barely moves (−1.6 points) because standard is the majority and is "
          "easy to get right from a few features. Premium precision drops 4.3 points — with ten "
          "features the model starts flagging standard listings as premium. So the errors get "
          "pushed in the **expensive** direction: more missed premium listings *and* more false "
          "premium alarms. That is the asymmetry a price-check tool would actually feel."),
    ("rule", None),

    ("h1", "3. The two rankings and how much they overlap"),
    ("p", "**Mutual information** (filter method) and **recursive feature elimination with a "
          "random forest** (wrapper method), both on the premium target from "
          "`src.data.modelling_matrix`."),
    ("table", RANKING_TABLE),
    ("p", "**Overlap: 16/20 shared (Jaccard 0.67); 8/10 shared (Jaccard 0.67).** All the "
          "disagreements are in the tail — mutual information keeps three amenity indicators "
          "(dedicated workspace, heating, gym) that RFE drops, while RFE keeps name length, "
          "listing age, district and raw review count. The shared core is exactly what the "
          "permutation importance already said: capacity, unit type, room type, host portfolio "
          "size, minimum nights, amenity count."),
    ("rule", None),

    ("h1", "4. The caveat I want on the record"),
    ("p", "The published top-k lists are fitted on the whole feature matrix, so a "
          "cross-validation on those subsets is optimistic. I also ran it with the "
          "mutual-information ranking recomputed **inside each outer training fold**, so the "
          "selector never sees the rows it must later predict."),
    ("table", LEAKFREE_TABLE),
    ("p", "Selecting on the full sample is worth about **1.8 F1 points** at k = 20. The "
          "*ordering* of the three feature sets is unchanged either way, so the conclusion "
          "holds — but both versions are in the report, because the fixed-subset numbers alone "
          "would have looked better than they are."),
    ("rule", None),

    ("h1", "5. The ~200-word subsection for the report"),
    ("p", "This is the text that goes into Section 4.5. It is already in the report PDF I "
          "rebuilt, so it only needs pasting if you are editing the .tex/.docx directly."),
    ("note", REPORT_SECTION),
    ("rule", None),

    ("h1", "6. What I changed"),
    ("table", CHANGED_TABLE),
    ("rule", None),

    ("h1", "7. How I verified it"),
    ("ul", [
        "The full-feature re-run reproduces the published Table 4.3 to four decimals "
        "(0.8810 / 0.7476 / 0.9251 against 0.881 / 0.748 / 0.925).",
        "`src/feature_selection.py` was run twice end to end and the outputs diffed — "
        "identical, `git diff` empty.",
        "The deltas were recomputed by hand from `outputs/metrics_feature_selection.json` "
        "rather than read off the printed summary.",
        "The rebuilt report was rendered to images and the new tables and figure checked "
        "visually — a table that overflows the page is a table a marker cannot read.",
        "The rebuilt notebook was confirmed to be genuinely executed (27 cells, 62 outputs).",
    ]),
    ("p", "One thing worth flagging: running the notebook re-ran `classification.py` and "
          "`rules.py`, which regenerated seven output files with small differences from the "
          "committed ones — the known library-version drift Ming Hei documented. **I reverted "
          "those seven files** and kept only the new artefacts, so the evidence for that drift "
          "is intact."),
    ("rule", None),

    ("h1", "8. Two housekeeping notes"),
    ("ul", [
        "The remote already had a `hauhim-feature-selection` branch from 29 Nov with a "
        "`Feature_Selection_HandIn.pdf` on it. I did **not** force-push over it. My work is on "
        "`hauhim-feature-selection-2026-11-30`, based on `main`, so the two can be compared and "
        "merged by whoever owns that branch.",
        "`git` on this machine is shared between us, so if you switch branches mid-session "
        "please `git checkout` back before committing — one of my commits briefly ended up on "
        "someone else's branch earlier, and I have moved it back.",
    ]),
    ("rule", None),

    ("h1", "9. The trade-off, with k left open"),
    ("p", "**I have deliberately not chosen k**, as the brief asked. My reading, for whoever "
          "presents RQ3: **20** is the defensible default for the report's headline model — it "
          "is free, and it makes the model easier to explain and to deploy — while **10** is "
          "where the cost becomes visible and should be reported as such rather than adopted. "
          "But that is a call for the group, and I am happy to change it."),
    ("p", "Happy to rebase onto `main` once the other tasks land."),
    ("rule", None),
    ("note", f"*Full detail, including how the leakage-free variant works and the four things "
             f"that went wrong, is in "
             f"[`docs/trajectories/hauhim-feature-selection.md`]({LINKS['traj']}). My entry is "
             f"section 6 of [`docs/agent_trajectories.md`]({LINKS['group']}).*"),
]


# --------------------------------------------------------------------------- #
# Markdown
# --------------------------------------------------------------------------- #
def build_markdown() -> str:
    out: list[str] = []
    for kind, payload in CONTENT:
        if kind == "title":
            out.append(f"# {payload}")
        elif kind == "sub":
            out.append(payload)
            out.append("")
        elif kind == "rule":
            out.append("---")
            out.append("")
        elif kind == "h1":
            out.append(f"## {payload}")
            out.append("")
        elif kind == "h2":
            out.append(f"### {payload}")
            out.append("")
        elif kind == "p":
            out.append(payload)
            out.append("")
        elif kind == "note":
            out.append(payload)
            out.append("")
        elif kind == "ul":
            for item in payload:
                out.append(f"- {item}")
            out.append("")
        elif kind == "code":
            out.append("```")
            out.append(payload)
            out.append("```")
            out.append("")
        elif kind == "table":
            rows = payload
            out.append("| " + " | ".join(rows[0]) + " |")
            out.append("|" + "|".join([" --- "] * len(rows[0])) + "|")
            for row in rows[1:]:
                out.append("| " + " | ".join(row) + " |")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------- #
# PDF
# --------------------------------------------------------------------------- #
def _esc(text: str) -> str:
    """Escape for reportlab and turn **bold** into <b>."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text, flags=re.S)
    return text


def _rich(text: str, style: ParagraphStyle) -> Paragraph:
    """Paragraph that supports **bold** and `code` and keeps CJK glyphs."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text, flags=re.S)
    text = re.sub(r"`(.+?)`", r'<font face="Courier" size="8">\1</font>', text, flags=re.S)
    text = re.sub(r"\[(.+?)\]\((.+?)\)",
                  r'<link href="\2" color="#1F4E79"><u>\1</u></link>', text, flags=re.S)
    return Paragraph(text, style)


def _code_block(text: str) -> Table:
    """Monospaced block inside a light box, preserving line breaks."""
    lines = text.split("\n")
    flow = [Paragraph(html.escape(line, quote=False).replace(" ", "&nbsp;") or "&nbsp;",
                      S["code"]) for line in lines]
    t = Table([[flow]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


# Column widths per table, chosen to fit the page.
TABLE_WIDTHS = {
    "rank": (0.08, 0.46, 0.46),
    "cv": (0.15, 0.06, 0.10, 0.10, 0.10, 0.11, 0.14, 0.12, 0.12),
    "delta": (0.20, 0.20, 0.20, 0.20, 0.20),
    "leakfree": (0.40, 0.20, 0.20, 0.20),
    "links": (0.22, 0.78),
    "changed": (0.26, 0.74),
}


def _md_table(rows: list[list[str]], widths: tuple[float, ...]) -> Table:
    """Table with the first row as a header."""
    header = [Paragraph(_esc(c), ParagraphStyle(
        "th", parent=S["body"], fontName="Helvetica-Bold", fontSize=8.8,
        leading=11.5, textColor=NAVY, alignment=TA_LEFT, spaceAfter=0))
        for c in rows[0]]
    body = [[Paragraph(_esc(c), ParagraphStyle(
        "td", parent=S["body"], fontSize=8.4, leading=11.5, textColor=GREY,
        alignment=TA_LEFT, spaceAfter=0)) for c in row] for row in rows[1:]]
    t = Table([header] + body, colWidths=[CONTENT_W * w for w in widths],
              repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
        ("LINEBELOW", (0, 0), (-1, 0), 1, NAVY),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D4E0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def build_pdf() -> None:
    story = []
    for kind, payload in CONTENT:
        if kind == "title":
            story.append(Paragraph(_esc(payload), S["title"]))
        elif kind == "sub":
            story.append(_rich(payload, S["sub"]))
        elif kind == "rule":
            story.append(Spacer(1, 6))
            story.append(Table([[""]], colWidths=[CONTENT_W], rowHeights=[0.8],
                                style=TableStyle([("BACKGROUND", (0, 0), (-1, -1),
                                                         colors.HexColor("#C9D4E0"))])))
            story.append(Spacer(1, 6))
        elif kind == "h1":
            story.append(Spacer(1, 4))
            story.append(Paragraph(_esc(payload), S["h1"]))
        elif kind == "h2":
            story.append(Paragraph(_esc(payload), S["h2"]))
        elif kind == "p":
            story.append(_rich(payload, S["body"]))
        elif kind == "note":
            story.append(_rich(payload, S["note"]))
        elif kind == "ul":
            for i in payload:
                story.append(Paragraph("• " + _rich(i, S["li"]).text, S["li"]))
            story.append(Spacer(1, 4))
        elif kind == "code":
            story.append(_code_block(payload))
            story.append(Spacer(1, 6))
        elif kind == "table":
            story.append(_md_table(payload, TABLE_WIDTHS[_table_key(payload)]))
            story.append(Spacer(1, 8))

    doc = BaseDocTemplate(
        str(ROOT / "docs" / "trajectories" / "hauhim-group-message.pdf"),
        pagesize=A4, leftMargin=2.0 * cm, rightMargin=2.0 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="Feature selection done — formal selection step for RQ3",
        author="Tsang Hau Him",
        subject="CDS3004 group project — feature selection for RQ3",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame])])
    doc.build(story)


def _table_key(rows: list[list[str]]) -> str:
    """Pick the column-width profile for a table from its header."""
    header = [str(c).lower() for c in rows[0]]
    if header and header[0] == "#":
        return "rank"
    if "feature set" in header and "roc-auc" in header:
        return "cv"
    if header and header[0] == "":
        return "delta"
    if header and header[0] == "feature set":
        return "leakfree"
    if header and header[0] == "what":
        return "changed" if len(header) == 2 else "links"
    return "links"


def main() -> int:
    md_path = ROOT / "docs" / "trajectories" / "hauhim-group-message.md"
    md_path.write_text(build_markdown(), encoding="utf-8")
    print(f"wrote {md_path}")
    build_pdf()
    pdf_path = ROOT / "docs" / "trajectories" / "hauhim-group-message.pdf"
    print(f"wrote {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
