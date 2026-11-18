"""Add the introduction/conclusion content INTO the team deck, in place.

Edits `hk-strr-project/slides/CDS3004_TeamDeck_CORRECTED.pptx` directly — no new
deck is produced. A safety copy is written to /tmp before anything is touched.

Additions:
  A  a one-line hook on the title slide
  B  a Q1-Q4 roadmap
  C  the "one dataset, four techniques" framing
  D  a question-by-question answer recap in the closing
  E  the 0.81 vs 0.75 lesson in the closing

Safe to run twice: if the roadmap slide is already present, it stops.

    python tools/add_intro_conclusion_inplace.py
"""
from __future__ import annotations

import copy
import shutil
from datetime import datetime
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

DECK = Path(__file__).resolve().parents[1] / "slides" / "CDS3004_TeamDeck_CORRECTED.pptx"
HOOK = "Nearly half of Hong Kong's 6,614 listings have never been reviewed."
ROADMAP_KICKER = "PART 1 · HOW THIS TALK IS ORGANISED"
RED = RGBColor(0xF8, 0x71, 0x71)


def shape_by_id(slide, sid):
    for sh in slide.shapes:
        if sh.shape_id == sid:
            return sh
    raise KeyError(sid)


def set_text(shape, text):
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


def set_bullet(shape, label, detail):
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


def emphasis(shape, color=RED):
    for p in shape.text_frame.paragraphs:
        for r in p.runs:
            r.font.color.rgb = color
            r.font.bold = True


def clone_slide(prs, ref, position):
    new = prs.slides.add_slide(ref.slide_layout)
    for shp in list(new.shapes):
        shp._element.getparent().remove(shp._element)
    for shp in ref.shapes:
        new.shapes._spTree.append(copy.deepcopy(shp._element))
    lst = prs.slides._sldIdLst
    sld_id = lst[-1]
    lst.remove(sld_id)
    lst.insert(position, sld_id)
    return new


def already_done(prs) -> bool:
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame and ROADMAP_KICKER in sh.text_frame.text:
                return True
    return False


def main() -> None:
    if not DECK.exists():
        raise SystemExit(f"not found: {DECK}")

    backup = Path("/tmp") / f"TeamDeck_CORRECTED_backup_{datetime.now():%Y%m%d_%H%M%S}.pptx"
    shutil.copy2(DECK, backup)
    print(f"backup -> {backup}")

    prs = Presentation(DECK)
    print(f"opened {DECK.name}: {len(prs.slides._sldIdLst)} slides")

    if already_done(prs):
        print("roadmap slide already present — nothing to do")
        return

    ref = prs.slides[22]      # limitations slide: same kicker/title/bullet styling

    # ---------------------------------------------------------------- A: hook
    s1 = prs.slides[0]
    if not any(sh.has_text_frame and HOOK[:30] in sh.text_frame.text for sh in s1.shapes):
        box = s1.shapes.add_textbox(Inches(0.67), Inches(3.72), Inches(11.4), Inches(0.42))
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = HOOK
        r.font.size = Pt(17)
        r.font.bold = True
        r.font.color.rgb = RED
        r.font.name = "Arial"
        print("  + hook line on slide 1")

    # ------------------------------------- B + C: roadmap slide after slide 3
    intro = clone_slide(prs, ref, 3)
    set_text(shape_by_id(intro, 2), ROADMAP_KICKER)
    set_text(shape_by_id(intro, 3), "Four Questions, Four Techniques")
    roadmap = [
        ("Q1 Who supplies the market?",
         "  Concentration analysis: host portfolios, an inequality curve, district shares."),
        ("Q2 Is it one market or several?",
         "  K-Means on ten standardised features, checked against Ward clustering and DBSCAN."),
        ("Q3 What drives the price?",
         "  Gradient boosting, validated with host-grouped nested cross-validation."),
        ("Q4 Which bundles mean expensive?",
         "  Apriori association rules over 38 discretised features."),
        ("One dataset throughout:",
         "  6,614 listings from the Inside Airbnb snapshot of 20 September 2026."),
    ]
    for sid, (label, detail) in zip([4, 5, 6, 7, 8], roadmap):
        set_bullet(shape_by_id(intro, sid), label, detail)
    intro.notes_slide.notes_text_frame.text = (
        "Twenty-five seconds. Do not read all five lines — read the four questions as a list, "
        "then the last line. This is the map the audience will use for the next 15 minutes, and "
        "it tells them four different people answer four different questions."
    )
    print("  + new slide 4: roadmap and techniques")

    # ------------------------------- D + E: answers slide before the closing
    answers = clone_slide(prs, ref, len(prs.slides._sldIdLst) - 1)
    set_text(shape_by_id(answers, 2), "PART 1 / CLOSING · THE ANSWERS")
    set_text(shape_by_id(answers, 3), "What We Found, Question by Question")
    recap = [
        ("Q1 Who supplies it:", "  63% of listings belong to operators holding ten or more."),
        ("Q2 One market or several:",
         "  five segments, and a third of the market is cheap, professional and unreviewed."),
        ("Q3 What drives the price:",
         "  capacity and unit type, not amenities; F1 0.75 on hosts never seen in training."),
        ("Q4 Which bundles:",
         "  a whole flat for five or more guests with an elevator is premium 91% of the time."),
        ("The lesson:",
         "  our first score was 0.81. It was wrong, because the same host sat in training and "
         "test. Split by host, it is 0.75."),
    ]
    for sid, (label, detail) in zip([4, 5, 6, 7, 8], recap):
        set_bullet(shape_by_id(answers, sid), label, detail)
    emphasis(shape_by_id(answers, 8))
    answers.notes_slide.notes_text_frame.text = (
        "Thirty seconds. Four answers, one sentence each — do not elaborate, the detail was "
        "already presented. Then slow down for the last line: 0.81 was too good to be true, and "
        "finding that out is the most useful thing this project taught us."
    )
    print("  + new slide 26: answer recap and the 0.81/0.75 lesson")

    prs.save(DECK)
    print(f"saved in place: {DECK.name} ({len(prs.slides._sldIdLst)} slides)")


if __name__ == "__main__":
    main()
