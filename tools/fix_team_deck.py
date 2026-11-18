"""Produce a corrected copy of the team's deck, without touching its design.

Every edit is addressed by slide index and shape id, so nothing else moves.
Run from the project folder:

    python tools/fix_team_deck.py

Output: "Hong Kong Short-Term Rental Market Presentation - CORRECTED.pptx"
next to the original, in the course folder.
"""
from __future__ import annotations

import copy
import shutil
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu, Inches

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from config import FIG  # noqa: E402

COURSE = Path(__file__).resolve().parents[2]
SRC = COURSE / "Hong Kong Short-Term Rental Market Presentation.pptx - 副本.pptx"
DST = COURSE / "Hong Kong Short-Term Rental Market Presentation - CORRECTED.pptx"

TRACK_W = 5.41  # inches, the grey track behind each room-mix bar

changes: list[str] = []


def shape_by_id(slide, sid):
    for sh in slide.shapes:
        if sh.shape_id == sid:
            return sh
    raise KeyError(f"shape {sid} not on slide")


def set_text(shape, text: str) -> None:
    """Replace a shape's text, keeping the first run's formatting."""
    tf = shape.text_frame
    p = tf.paragraphs[0]
    if not p.runs:
        p.text = text
        return
    p.runs[0].text = text
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)
    for extra in tf.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)


def set_bullet(shape, label: str, detail: str) -> None:
    p = shape.text_frame.paragraphs[0]
    runs = p.runs
    runs[0].text = label
    if len(runs) > 1:
        runs[1].text = detail
        for r in runs[2:]:
            r._r.getparent().remove(r._r)
    else:
        r = p.add_run()
        r.text = detail
        r.font.size = runs[0].font.size
        r.font.bold = False


def bar(shape, share: float) -> None:
    shape.width = Emu(int(Inches(TRACK_W * share)))


def main() -> None:
    shutil.copy2(SRC, DST)
    prs = Presentation(DST)

    # ---------------------------------------------------------------- slide 2
    s = prs.slides[1]
    for sh in s.shapes:
        if sh.has_text_frame and "5,408" in sh.text_frame.text:
            set_text(sh, "Platform Lens: Inside Airbnb snapshot captures 5,603 priced "
                         "listings (84.7%).")
            changes.append("Slide 2: 5,408 (81.8%) → 5,603 (84.7%)")

    # ---------------------------------------------------------------- slide 3
    s = prs.slides[2]
    set_text(shape_by_id(s, 11), "Listing Breakdown by Room Type (n = 5,603 priced)")
    set_text(shape_by_id(s, 19), "63.0% (3,529)")
    set_text(shape_by_id(s, 21), "35.1% (1,966)")
    set_text(shape_by_id(s, 23), "1.9% (108)")
    set_text(shape_by_id(s, 12),
             "Baseline activity: HK$838 mean nightly rate · HK$475 median")
    bar(shape_by_id(s, 6), 0.630)
    bar(shape_by_id(s, 7), 0.351)
    bar(shape_by_id(s, 8), 0.019)
    changes.extend([
        "Slide 3: room mix 59.3/38.6/2.1% → 63.0/35.1/1.9% and the three bars rescaled to match",
        "Slide 3: HK$779 mean · 34 nights → HK$838 mean · HK$475 median "
        "(the occupancy figure was not reproducible)",
    ])

    # ---------------------------------------------------------------- slide 5
    s = prs.slides[4]
    set_text(shape_by_id(s, 8), "84.6%")
    changes.append("Slide 5: multi-listing share 82.5% → 84.6%")

    # ---------------------------------------------------------------- slide 9
    s = prs.slides[8]
    s.notes_slide.notes_text_frame.text = (
        "CHECK BEFORE PRESENTING: the OLA inspection and conviction figures on this slide "
        "are not part of our analysis. Either cite the Home Affairs Department source and "
        "year here and in the report, or delete this slide. Do not present an uncited "
        "government statistic."
    )
    changes.append("Slide 9: speaker note added — OLA table needs a citation or removal")

    # --------------------------------------------------------------- slide 13
    s = prs.slides[12]
    old_pic = shape_by_id(s, 3)
    left, top, width, height = old_pic.left, old_pic.top, old_pic.width, old_pic.height
    old_pic._element.getparent().remove(old_pic._element)
    s.shapes.add_picture(str(FIG / "figB5_map_wide.png"), left, top,
                         width=width, height=height)
    set_text(shape_by_id(s, 6), "Each dot is one listing, plotted from its coordinates (n = 5,603)")
    set_text(shape_by_id(s, 7),
             "Colours follow the five segments from the previous slide; the dormant budget "
             "rooms (red) sit mainly in Wan Chai, Yau Tsim Mong and Central & Western.")
    # the five descriptions below now match the district shares in
    # outputs/tbl_segment_districts.csv instead of an impression of the map
    set_bullet(shape_by_id(s, 9), "Standard Mid-Market (2,314):",
               " 52% Yau Tsim Mong; 30% on Hong Kong Island.")
    set_bullet(shape_by_id(s, 10), "Budget Dormant Blocks (1,854):",
               " Wan Chai 30%, Yau Tsim Mong 25%, Central & Western 23%.")
    set_bullet(shape_by_id(s, 11), "Active Superhosts (651):",
               " 56% Yau Tsim Mong (Tsim Sha Tsui), 11% Wan Chai (Causeway Bay).")
    set_bullet(shape_by_id(s, 12), "Premium Entire Homes (569):",
               " 37% Yau Tsim Mong, 23% Wan Chai; only 10% Central & Western.")
    set_bullet(shape_by_id(s, 13), "Small Budget Operators (215):",
               " 54% Yau Tsim Mong; older walk-up blocks.")
    changes.append("Slide 13: hand-drawn 'schematic' replaced with the real per-listing map "
                   "and its legend corrected")

    # --------------------------------------------------------------- slide 18
    s = prs.slides[17]
    set_text(shape_by_id(s, 11), "3.3× stronger driver than minimum nights.")
    set_text(shape_by_id(s, 12), "Cap. 349 Boundary")
    set_text(shape_by_id(s, 13),
             "Context: 28+ day lets sit outside guesthouse licensing.")
    set_text(shape_by_id(s, 15),
             "HK$26,739 mean estimated annual revenue per unit · median HK$0.")
    changes.extend([
        "Slide 18: 3.2× → 3.3×",
        "Slide 18: card 'Cap. 349 Stay Effect' (untested claim) → 'Cap. 349 Boundary', "
        "body stated as legal context",
        "Slide 18: HK$27,121 → HK$26,739 mean, with the median (HK$0) shown",
    ])

    # ------------------------------------------------- new agent-use slide
    src = prs.slides[22]                      # the limitations slide, same visual system
    new = prs.slides.add_slide(src.slide_layout)
    for shp in list(new.shapes):
        shp._element.getparent().remove(shp._element)
    for shp in src.shapes:
        new.shapes._spTree.append(copy.deepcopy(shp._element))

    # move it from the end to just before the closing slide
    lst = prs.slides._sldIdLst
    new_id = lst[-1]
    lst.remove(new_id)
    lst.insert(23, new_id)

    set_text(shape_by_id(new, 2), "PART 1 / CLOSING · HUMAN–AGENT WORKFLOW")
    set_text(shape_by_id(new, 3), "How We Used the AI Agent")
    bullets = [
        ("Agent Implemented:", " the cleaning pipeline, four analyses, and every figure in "
                               "this deck."),
        ("Human Decided:", " the research question, the premium cut-off, k = 5, and the "
                           "validation protocol."),
        ("Human Caught:", " random-fold CV inflated F1 by 6.6 points — replaced with "
                          "host-grouped validation."),
        ("Human Verified:", " segment sizes recomputed and 20 listings spot-checked against "
                            "the raw scrape."),
        ("Documented:", " each member's agent session log is included in the submission."),
    ]
    for sid, (label, detail) in zip([4, 5, 6, 7, 8], bullets):
        set_bullet(shape_by_id(new, sid), label, detail)
    new.notes_slide.notes_text_frame.text = (
        "The course grades documented human–agent work: what the agent did, what the human "
        "decided, how it was verified. Keep this to 30 seconds."
    )
    changes.append("New slide 24: 'How We Used the AI Agent' (cloned from the limitations "
                   "slide, so the styling is identical)")

    # --------------------------------------------------------------- slide 22
    s = prs.slides[21]
    for sh in s.shapes:
        if sh.has_text_frame and "28+ day minimum stays shape pricing" in sh.text_frame.text:
            set_text(sh, "Compliance: 28+ day lets fall outside guesthouse licensing.")
            changes.append("Slide 22: '28+ day minimum stays shape pricing' (untested) → "
                           "stated as legal fact")

    # --------------------------------------------------------------- slide 21/22
    s = prs.slides[20]
    set_bullet(shape_by_id(s, 7), "Filter Dormant Inventory:",
               " 43.6% of listings have never been reviewed.")
    changes.append("Slide 21: 'one-third of listings generate zero reviews' (33%) → the measured "
                   "43.6% have never been reviewed")
    s = prs.slides[21]
    set_bullet(shape_by_id(s, 13), "Active Supply:",
               " 33% dormant room blocks (median 0 reviews).")
    changes.append("Slide 22: '33% dormant room blocks (0 reviews)' → '(median 0 reviews)', "
                   "so the 33% and the review statistic are not confused")

    prs.save(DST)
    print(f"saved -> {DST.name}")
    for c in changes:
        print("  ·", c)


if __name__ == "__main__":
    main()
