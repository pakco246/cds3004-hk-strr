"""Build the copy-paste group message (MD + PDF) for the prediction tool.

The message a member sends back to the group is the deliverable, not the code.
This script keeps the Markdown and the PDF in sync by generating both from one
source of truth: the `CONTENT` structure below.

    python src/build_group_message.py

Outputs:
    docs/trajectories/homan-group-message.md
    docs/trajectories/homan-group-message.pdf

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
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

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
#
# The CJK font is used for *all* body text, not just Chinese: the standard
# Type-1 fonts (Helvetica) have no glyph for the em-dash, curly quotes or the
# ellipsis used throughout the message, and those would render as "?" boxes.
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
        CJK_BOLD = _name
        break
    except Exception:
        continue

# When no CJK font could be embedded, fall back to ASCII-safe punctuation so
# the PDF never shows tofu boxes.
if CJK == "Helvetica":
    for _a, _b in (("—", "-"), ("–", "-"), ("“", '"'), ("”", '"'),
                   ("’", "'"), ("…", "..."), ("→", "->")):
        pass  # handled in _sanitise()

styles = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("t", fontName=CJK_BOLD, fontSize=19, leading=24,
                            textColor=NAVY, spaceAfter=4),
    "sub": ParagraphStyle("s", fontName=CJK, fontSize=10.5, leading=15,
                          textColor=RED, spaceAfter=12),
    "h1": ParagraphStyle("h1", fontName=CJK_BOLD, fontSize=13.5, leading=18,
                         textColor=NAVY, spaceBefore=10, spaceAfter=5),
    "h2": ParagraphStyle("h2", fontName=CJK_BOLD, fontSize=10.8, leading=14,
                         textColor=colors.HexColor("#2E5E8C"), spaceBefore=8,
                         spaceAfter=3),
    "body": ParagraphStyle("b", fontName=CJK, fontSize=9.2, leading=13.2,
                           textColor=GREY, alignment=TA_JUSTIFY, spaceAfter=5),
    "li": ParagraphStyle("li", fontName=CJK, fontSize=9.2, leading=13.2,
                         textColor=GREY, alignment=TA_JUSTIFY, spaceAfter=2,
                         leftIndent=12, bulletIndent=3),
    # Code blocks use the embedded CJK font too, NOT Courier: Courier has no
    # Chinese glyphs, so a listing name inside a code block (e.g. the
    # "Sunrise inn 陽光旅館 …" output line) would render as a row of tofu
    # boxes. MSYH is monospaced enough for this purpose.
    "code": ParagraphStyle("c", fontName=CJK, fontSize=7.6, leading=9.8,
                           textColor=colors.HexColor("#1A1A1A"), spaceAfter=1),
    "cn": ParagraphStyle("cn", fontName=CJK, fontSize=9, leading=13,
                         textColor=GREY, spaceAfter=4),
    "small": ParagraphStyle("sm", fontName=CJK, fontSize=8.2, leading=11,
                            textColor=MUTED, spaceAfter=3),
    "note": ParagraphStyle("n", fontName=CJK, fontSize=8.8,
                           leading=12.6, textColor=MUTED, alignment=TA_LEFT,
                           spaceAfter=4),
}

# --------------------------------------------------------------------------- #
# The message content — one source for both outputs.
# Blocks: ("h1"|"h2"|"p"|"ul"|"code"|"table"|"note", payload)
# --------------------------------------------------------------------------- #
LINKS = {
    "tool": "https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/src/predict.py",
    "branch": "https://github.com/pakco246/cds3004-hk-strr/tree/homan-predict-script",
    "commit": "https://github.com/pakco246/cds3004-hk-strr/commit/1e48501ab65170916de9d5de06cb40c272d76bc0",
    "pr": "https://github.com/pakco246/cds3004-hk-strr/pull/new/homan-predict-script",
    "traj": "https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/docs/trajectories/homan-predict-tool.md",
    "group": "https://github.com/pakco246/cds3004-hk-strr/blob/homan-predict-script/docs/agent_trajectories.md",
}

OUTPUT_BLOCK = """[PREDICT] final model: Gradient boosting | params: {'clf__learning_rate': 0.1, 'clf__max_leaf_nodes': 15} | trained on 4,888 listings from 1,194 hosts | seed 42
[PREDICT] premium cut-off: HK$918 (top quartile of asking price)

--- three real listings from data/raw ---

[budget listing (P10)] a
  actual price        : HK$172.35
  actual tier         : Standard
  predicted P(premium): 0.002
  predicted class     : Standard
  fallbacks applied   : review_scores_rating: training median 4.7 (no review score); review_scores_location: training median 4.88 (no review score); review_scores_value: training median 4.67 (no review score); review_scores_cleanliness: training median 4.66 (no review score); first_review/last_review: never reviewed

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

done."""

EXAMPLE_BLOCK = """import sys; sys.path.insert(0, "src")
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
# -> 0.9905"""

MISSING_BLOCK = """predict_premium({"room_type": "Entire home/apt", "accommodates": 4})
# MissingFieldError: missing required field(s): district, amenities, host_listings,
#                    availability_365, number_of_reviews | required = …"""

NOTES_BLOCK = """notes: ['beds: corpus median 1 used',
        'host_is_superhost: unknown, treated as False',
        'first_review/last_review: never reviewed',
        'property_type: derived from room_type -> Entire rental unit', …]"""

BLOCKED_BLOCK = """ValueError: price-derived field(s) are not accepted as predictors: price |
            the target IS the price tier, so these would leak the answer"""

FALLBACK_TABLE = [
    ["Field", "Fallback", "Why"],
    ["`bedrooms`, `beds`, `minimum_nights`", "corpus median", "same as `data.py`"],
    ["`bathrooms`", "corpus median (1.0)",
     "the raw file's `bathrooms` column is **100% empty**; only `bathrooms_text` has "
     "information, so `data.py` parses the text and median-fills the rest"],
    ["`review_scores_*` (4 fields)",
     "training median, `has_review_scores = 0`",
     "43.6% of listings have no reviews yet; the missingness *is* the signal — the "
     "report's own rule-mining says “never reviewed” predicts the budget tier"],
    ["`first_review`, `last_review`",
     "“never reviewed”: `days_since_last_review = 9999`, `listing_age_days = 0`, "
     "`reviews_per_month_calc = 0`",
     "same treatment `data.py` applies"],
    ["`number_of_reviews_ltm`, `_l30d`", "0", "“no recent reviews”"],
    ["`name`, `description`", "`\"\"` (length 0)",
     "`data.py` treats a missing name as length 0; you should not have to write the "
     "copy to ask the question"],
    ["`property_type`", "derived from `room_type`", "keeps the categorical row valid"],
    ["`host_is_superhost`, `host_identity_verified`, `host_has_profile_pic`", "`False`",
     "unknown host attributes"],
]

LINKS_TABLE = [
    ["What", "Where"],
    ["The tool", f"[`src/predict.py`]({LINKS['tool']})"],
    ["Branch", f"[`homan-predict-script`]({LINKS['branch']})"],
    ["Commit", f"[`1e48501`]({LINKS['commit']})"],
    ["PR", LINKS["pr"]],
    ["My trajectory", f"[`docs/trajectories/homan-predict-tool.md`]({LINKS['traj']})"],
    ["Group trajectory record",
     f"[`docs/agent_trajectories.md`]({LINKS['group']}) (section 2)"],
]

CONTENT: list[tuple[str, object]] = [
    ("title", "Deliverable model delivered — `src/predict.py`"),
    ("sub", "**From:** Wong Ho Man (member 1) · **Date:** 30 Nov 2026 · "
            "**Branch:** `homan-predict-script`"),
    ("rule", None),

    ("h1", "TL;DR"),
    ("p", "The rubric's “deliverable model” line now has something you can "
          "actually run. `src/predict.py` takes one listing's **raw fields** and "
          "returns the probability that it is a **premium listing** (top-quartile "
          "nightly price, HK$918+), using the same final model as the report."),
    ("code", "git checkout homan-predict-script\npython src/predict.py"),
    ("p", "Output (exit code 0):"),
    ("code", OUTPUT_BLOCK),
    ("h2", "Links"),
    ("table", LINKS_TABLE),
    ("rule", None),

    ("h1", "1. What it does"),
    ("code", EXAMPLE_BLOCK),
    ("p", "`predict_with_report(listing)` returns the same probability **plus** the "
          "predicted class and the list of fallbacks that were applied, if you want "
          "to show the reasoning."),

    ("h1", "2. It is the report's model, not a new one"),
    ("ul", [
        "Same estimator, same hyper-parameters, same seed as the final model in "
        "`src/classification.py`: **Gradient boosting**, `learning_rate=0.1`, "
        "`max_leaf_nodes=15`, `random_state=42`.",
        "Same host-disjoint 80/20 `GroupShuffleSplit` and the same "
        "`GridSearchCV(cv=GroupKFold(3), scoring=\"f1\")` — the tool **re-runs** that "
        "search rather than hard-coding the numbers, so it cannot silently drift "
        "away from the report if the grid changes.",
        "The single listing is put through the **same cleaning and feature "
        "engineering** as the corpus (`_amenity_frame`, `_parse_bathrooms`, the same "
        "median fills), then through the same `make_pipeline` (median imputer + "
        "one-hot encoder, `min_frequency=0.01`).",
    ]),
    ("p", "**How I know the two really agree:** I rebuilt the feature row for "
          "**1,017 random real listings** and compared all 48 columns against the row "
          "`src/data.py::modelling_matrix` produces for the same listing. **0 "
          "mismatches.** (Re-verified on a fresh random sample of 1,264 rows after "
          "rebasing onto the latest `main` — still 0.) A prediction tool whose input "
          "representation differed from the training one would be worthless no "
          "matter how good its accuracy looked, so this was the check that mattered."),

    ("h1", "3. The decision I had to make: what happens when a field is missing"),
    ("p", "The brief asked me to decide this rather than impute silently. I did "
          "**not** use one blanket rule, because there are two genuinely different "
          "situations."),
    ("h2", "(a) A field you did not supply → required fields raise"),
    ("p", "Required set (7): `room_type`, `accommodates`, `district`, `amenities`, "
          "`host_listings`, `availability_365`, `number_of_reviews`."),
    ("code", MISSING_BLOCK),
    ("p", "It names **every** missing field at once, not just the first. A tool that "
          "quietly invents a district is worse than one that refuses to answer."),
    ("h2", "(b) A field you did not supply → optional fields fall back, visibly"),
    ("p", "Everything else has **one** documented fallback, and every fallback that "
          "fires is **reported back**:"),
    ("table", FALLBACK_TABLE),
    ("p", "`predict_premium()` returns only the float, so use `predict_with_report()` "
          "if you want the notes:"),
    ("code", NOTES_BLOCK),
    ("p", "**Nothing is imputed silently.**"),

    ("h1", "4. The columns it cannot accept"),
    ("p", "Anything **price-derived**, because the target *is* the price tier — so "
          "those are the answer, not a predictor:"),
    ("code", "price, price_log, price_per_person, price_quote_price_per_night,\n"
             "price_quote_total_price, price_quote_raw, price_quote_checkin_date,\n"
             "price_quote_checkout_date, estimated_revenue_l365d, premium"),
    ("p", "Passing one of these **raises an error** rather than being silently "
          "dropped:"),
    ("code", BLOCKED_BLOCK),
    ("p", "`src/data.py::modelling_matrix` excludes the same columns from training; "
          "refusing them at the API boundary makes that leakage guard visible "
          "instead of implicit. This is the one place where I chose to be strict "
          "rather than convenient: if we silently dropped them, someone could "
          "reasonably believe the price had been used."),

    ("h1", "5. Why three listings and not the extremes"),
    ("p", "My first draft demoed the cheapest and dearest rows in the market (HK$0.73 "
          "and HK$150,100). Both are outliers and made the tool look like it had "
          "memorised the extremes rather than modelled anything. It now uses the "
          "**10th percentile**, the row **nearest the cut-off**, and the **90th "
          "percentile** — three classifications, all correct."),

    ("h1", "6. Two things worth knowing"),
    ("h2", "No existing file was modified"),
    ("p", "`git diff main --stat` is empty apart from the trajectory records; "
          "`src/predict.py` is the only new code file."),
    ("h2", "The check that caught the bugs"),
    ("p", "I wrote a throwaway script (outside the repo) that rebuilds each "
          "listing's feature row and diffs it against the pipeline's. It found four "
          "bugs that reading the code would not have caught:"),
    ("ul", [
        "**NaN was not treated as missing.** The raw CSV stores blanks as `NaN`, "
        "not `None`, so a listing with no review score was read as *having* one — "
        "`has_review_scores` was wrong on 123 of 240 rows checked.",
        "**`0` was swallowed by `or`.** `availability_365 = _as_float(...) or 365.0` "
        "rewrote a legitimate `0` — a host who blocks every night of the year — into "
        "365. The prediction still looked plausible; the tool was simply reasoning "
        "about a backwards input.",
        "Optional fields raised `KeyError` instead of falling back, so a minimal "
        "listing crashed.",
        "`bathrooms` came back `NaN` where `bathrooms_text` was `NaN`.",
    ]),
    ("p", "All four are fixed and the row-equality check is clean."),

    ("h1", "7. Suggested next step"),
    ("p", "This is a **tool**, so if we want the “deliverable model” line to be "
          "fully covered, the natural next step is a short section in the report (or "
          "one extra slide) saying the model is now usable: what the input contract "
          "is, what the cut-off means, and that the training distribution is the "
          "September 2026 snapshot. Say the word and I will write it."),
    ("rule", None),
    ("note", f"*Full detail, including the four bugs and how they were caught, is in "
             f"[`docs/trajectories/homan-predict-tool.md`]({LINKS['traj']}). My entry "
             f"is section 2 of [`docs/agent_trajectories.md`]({LINKS['group']}).*"),
]


# --------------------------------------------------------------------------- #
# Markdown
# --------------------------------------------------------------------------- #
def _md_inline(text: str) -> str:
    """Bold -> <b>, keep backticks as-is, escape pipes inside table cells."""
    return text.replace("**", "</b>").replace("<b>", "**").replace("</b>", "**")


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
            out.append(_md_inline(payload))
            out.append("")
        elif kind == "note":
            out.append(_md_inline(payload))
            out.append("")
        elif kind == "ul":
            for item in payload:
                out.append(f"- {_md_inline(item)}")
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


def _sanitise(text: str) -> str:
    """Replace punctuation the fallback font cannot render."""
    if CJK == "Helvetica":
        for a, b in (("—", "-"), ("–", "-"), ("“", '"'), ("”", '"'),
                     ("’", "'"), ("…", "..."), ("→", "->"), ("·", "-")):
            text = text.replace(a, b)
    return text


def _rich(text: str, style: ParagraphStyle) -> Paragraph:
    """Paragraph that supports **bold** and `code` and keeps CJK glyphs."""
    text = _sanitise(text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text, flags=re.S)
    text = re.sub(r"`(.+?)`", r'<font face="%s" size="8">\1</font>' % CJK,
                  text, flags=re.S)
    text = re.sub(r"\[(.+?)\]\((.+?)\)",
                  r'<link href="\2" color="#1F4E79"><u>\1</u></link>', text, flags=re.S)
    return Paragraph(text, style)


def _cell(text: str, style: ParagraphStyle) -> Paragraph:
    """Table cell: bold, code and markdown links, but the link TEXT only."""
    text = _sanitise(text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text, flags=re.S)
    text = re.sub(r"`(.+?)`", r'<font face="%s" size="7.8">\1</font>' % CJK,
                  text, flags=re.S)
    # Markdown link -> linked label; the raw URL is dropped (it is too long
    # for a table cell and the PDF already carries the link target).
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


def _md_table(rows: list[list[str]]) -> Table:
    """Table with the first row as a header.

    Column widths differ between the two tables in this document: the links
    table is two columns and needs a wide second one, the fallbacks table is
    three columns and needs a wide third one.
    """
    n_cols = len(rows[0])
    if n_cols == 2:
        widths = [CONTENT_W * 0.28, CONTENT_W * 0.72]
    else:
        widths = [CONTENT_W * 0.26, CONTENT_W * 0.26, CONTENT_W * 0.48]

    header = [_cell(c, ParagraphStyle(
        "th", parent=S["body"], fontName=CJK_BOLD, fontSize=8.8,
        leading=11.8, textColor=NAVY, alignment=TA_LEFT, spaceAfter=0))
        for c in rows[0]]
    body = [[_cell(c, ParagraphStyle(
        "td", parent=S["body"], fontSize=8.4, leading=11.8, textColor=GREY,
        alignment=TA_LEFT, spaceAfter=0)) for c in row] for row in rows[1:]]

    t = Table([header] + body, colWidths=widths, repeatRows=1)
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
            story.append(_rich(payload, S["title"]))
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
            story.append(_rich(payload, S["h1"]))
        elif kind == "h2":
            story.append(_rich(payload, S["h2"]))
        elif kind == "p":
            story.append(_rich(payload, S["body"]))
        elif kind == "note":
            story.append(_rich(payload, S["note"]))
        elif kind == "ul":
            items = [Paragraph("• " + _rich(i, S["li"]).text, S["li"])
                     for i in payload]
            for it in items:
                story.append(it)
            story.append(Spacer(1, 4))
        elif kind == "code":
            story.append(_code_block(payload))
            story.append(Spacer(1, 6))
        elif kind == "table":
            story.append(_md_table(payload))
            story.append(Spacer(1, 8))

    doc = BaseDocTemplate(
        str(ROOT / "docs" / "trajectories" / "homan-group-message.pdf"),
        pagesize=A4, leftMargin=2.0 * cm, rightMargin=2.0 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="Deliverable model delivered — src/predict.py",
        author="Wong Ho Man",
        subject="CDS3004 group project — prediction tool handover",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame])])
    doc.build(story)


def main() -> int:
    md_path = ROOT / "docs" / "trajectories" / "homan-group-message.md"
    md_path.write_text(build_markdown(), encoding="utf-8")
    print(f"wrote {md_path}")
    build_pdf()
    pdf_path = ROOT / "docs" / "trajectories" / "homan-group-message.pdf"
    print(f"wrote {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
