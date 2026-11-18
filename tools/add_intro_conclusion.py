"""Add the introduction/conclusion content to the team deck.

Starts from the corrected deck and writes a new file; the corrected deck is left
untouched so the previous state is never lost.

Additions (agreed with the presenter):
  A  a one-line hook on the title slide
  B  a Q1-Q4 roadmap
  C  the "one dataset, four techniques" framing
  D  a question-by-question answer recap in the closing
  E  the 0.81 vs 0.75 lesson in the closing

B + C share one new slide after slide 3; D + E share one new slide before the
closing slide. Nothing existing is deleted or reworded.

    python tools/add_intro_conclusion.py
"""
from __future__ import annotations

import copy
import shutil
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

COURSE = Path(__file__).resolve().parents[2]
SRC = COURSE / "Hong Kong Short-Term Rental Market Presentation - CORRECTED.pptx"
DST = COURSE / "Hong Kong Short-Term Rental Market Presentation - INTRO+CONCLUSION.pptx"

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


def style_emphasis(shape, color=RED):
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


def main() -> None:
    shutil.copy2(SRC, DST)
    prs = Presentation(DST)
    ref = prs.slides[22]                      # limitations slide: same visual system
    log = []

    # ---------------------------------------------------------------- A: hook
    s1 = prs.slides[0]
    box = s1.shapes.add_textbox(Inches(0.67), Inches(3.72), Inches(11.4), Inches(0.42))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = "Nearly half of Hong Kong's 6,614 listings have never been reviewed."
    r.font.size = Pt(17)
    r.font.bold = True
    r.font.color.rgb = RED
    r.font.name = "Arial"
    log.append("Slide 1: hook line added under the subtitle")

    # ------------------------------------- B + C: roadmap slide after slide 3
    intro = clone_slide(prs, ref, 3)
    set_text(shape_by_id(intro, 2), "PART 1 · HOW THIS TALK IS ORGANISED")
    set_text(shape_by_id(intro, 3), "Four Questions, Four Techniques")
    intro_bullets = [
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
    for sid, (label, detail) in zip([4, 5, 6, 7, 8], intro_bullets):
        set_bullet(shape_by_id(intro, sid), label, detail)
    intro.notes_slide.notes_text_frame.text = (
        "Twenty-five seconds. Do not read all five lines — read the four questions as a list, "
        "then say the last line. This is the map the audience will use for the next 15 minutes, "
        "and it tells them that four different people will answer four different questions."
    )
    log.append("New slide 4: Q1-Q4 roadmap + 'one dataset, four techniques'")

    # ------------------------------- D + E: answers slide before the closing
    answers = clone_slide(prs, ref, len(prs.slides._sldIdLst) - 1)
    set_text(shape_by_id(answers, 2), "PART 1 / CLOSING · THE ANSWERS")
    set_text(shape_by_id(answers, 3), "What We Found, Question by Question")
    answer_bullets = [
        ("Q1 Who supplies it:",
         "  63% of listings belong to operators holding ten or more."),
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
    for sid, (label, detail) in zip([4, 5, 6, 7, 8], answer_bullets):
        set_bullet(shape_by_id(answers, sid), label, detail)
    style_emphasis(shape_by_id(answers, 8))     # the lesson stands out in red
    answers.notes_slide.notes_text_frame.text = (
        "Thirty seconds. Four answers, one sentence each — do not elaborate, the detail has "
        "already been presented. Then slow down for the last line: the 0.81 number was too good "
        "to be true, and finding that out is the most useful thing this project taught us."
    )
    log.append("New slide 26: question-by-question answer recap + the 0.81/0.75 lesson")

    prs.save(DST)
    print(f"saved -> {DST.name}  ({len(prs.slides._sldIdLst)} slides)")
    for line in log:
        print("  ·", line)
    print("\nNew numbering for the presenting part:")
    for i in (1, 2, 3, 4, 24, 25, 26, 27):
        s = prs.slides[i - 1]
        title = ""
        for sh in s.shapes:
            if sh.has_text_frame and len(sh.text_frame.text) > 12:
                title = sh.text_frame.text.split("\n")[0][:60]
                break
        print(f"  slide {i:>2}: {title}")


if __name__ == "__main__":
    main()
