"""Version-B deck: simpler slides for the 20-minute, five-speaker presentation.

Text is deliberately sparse — one idea per slide, one takeaway line, and the
full words live in the speaker notes and in the printed script (build_script.py).

    python src/build_slides_b.py
"""
from __future__ import annotations

from PIL import Image as PILImage
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from build_slides import (DEFAULT_MEMBERS, H, LIGHT, M, MUTED, NAVY, PALE, PINK,
                          RED, ROSE, WHITE, W, Deck)
from config import FIG, ROOT
from script_b import (PART, SLIDES, clock, cumulative_start, words)

GREY = RGBColor(0x40, 0x40, 0x40)
PART_TAG = {1: "OPENING / CLOSING", 2: "QUESTION 1", 3: "QUESTION 2",
            4: "QUESTION 3", 5: "QUESTION 4"}


def stat_cards(deck, slide, stats, y, h=Inches(1.35), value_pt=30, label_pt=11.5):
    n = len(stats)
    gap = Inches(0.2)
    w = int((W - 2 * M - gap * (n - 1)) / n)
    for i, (value, label) in enumerate(stats):
        x = M + i * (w + gap)
        # long labels (district names) need a smaller value size than numbers
        vp = value_pt if len(str(value)) <= 12 else value_pt * 0.62
        rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        rect.fill.solid()
        rect.fill.fore_color.rgb = LIGHT
        rect.line.fill.background()
        rect.shadow.inherit = False
        deck._text(slide, x + Inches(0.12), y + Inches(0.22), w - Inches(0.24), Inches(0.6),
                   str(value), size=vp, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        deck._text(slide, x + Inches(0.12), y + h - Inches(0.62), w - Inches(0.24), Inches(0.65),
                   str(label), size=label_pt, color=GREY, align=PP_ALIGN.CENTER, spacing=1.05)


def part_badge(deck, slide, part: int, seconds: int):
    tag = f"PART {part}  ·  {PART_TAG[part]}  ·  {PART[part]['who']}  ·  ~{seconds}s"
    deck._text(slide, W - Inches(6.6), Inches(0.42), Inches(5.95), Inches(0.3), tag,
               size=9.5, bold=True, color=RED, align=PP_ALIGN.RIGHT)


def notes_for(s) -> str:
    start = clock(cumulative_start(s["n"] - 1))
    lines = [f"【這頁在做什麼】{s['cn']}",
             f"⏱ 約 {s['seconds']} 秒  ·  口頭稿 {words(s)} 字  ·  全場第 {start} 開始",
             "",
             "SAY（照讀可以，但最好先讀兩次再抬頭講）："]
    lines += s["say"]
    if s.get("graph"):
        lines += ["", "指著圖，這樣講："]
        lines += [f"· {g}" for g in s["graph"]]
    if s.get("handover"):
        lines += ["", f"交棒：{s['handover']}"]
    lines += ["", f"底部結論句：{s['takeaway']}"] if s.get("takeaway") else []
    return "\n".join(lines)


def build() -> str:
    d = Deck()

    for s in SLIDES:
        kind = s["kind"]
        slide = d._slide()

        # ---------------------------------------------------------- title
        if kind == "title":
            d._rect(slide, 0, 0, W, Inches(3.5), NAVY)
            d._text(slide, M, Inches(0.75), Inches(12), Inches(0.3),
                    "CDS3004 DATA MINING  ·  GROUP PROJECT  ·  19 NOVEMBER 2026",
                    size=11.5, bold=True, color=PALE)
            d._text(slide, M, Inches(1.15), Inches(12), Inches(0.9),
                    s["title"], size=40, bold=True, color=WHITE)
            d._text(slide, M, Inches(2.15), Inches(11.6), Inches(0.9),
                    s["subtitle"], size=17, color=ROSE, spacing=1.1)
            d._text(slide, M, Inches(3.25), Inches(11), Inches(0.3),
                    "A 20-minute presentation in five parts", size=12,
                    color=RGBColor(0xBF, 0xD3, 0xE6))
            d._text(slide, M, Inches(4.05), Inches(11.5), Inches(1.7),
                    "\n".join(DEFAULT_MEMBERS), size=12, color=GREY, spacing=1.4)

        # ------------------------------------------------------- question
        elif kind == "question":
            d._rect(slide, 0, 0, W, Inches(0.13), NAVY)
            part_badge(d, slide, s["part"], s["seconds"])
            d._text(slide, M, Inches(1.45), Inches(11.4), Inches(1.9), s["title"],
                    size=38, bold=True, color=NAVY, spacing=1.05)
            if s.get("points"):
                d._bullets(slide, s["points"], M, Inches(3.9), Inches(10.5), Inches(1.8),
                           size=19, gap=14)

        # ---------------------------------------------------------- stats
        elif kind == "stats":
            d._rect(slide, 0, 0, W, Inches(0.13), NAVY)
            part_badge(d, slide, s["part"], s["seconds"])
            d._text(slide, M, Inches(0.85), Inches(11.4), Inches(0.95), s["title"],
                    size=31, bold=True, color=NAVY)
            stat_cards(d, slide, s["stats"], Inches(2.9), h=Inches(1.9),
                       value_pt=32 if len(s["stats"]) <= 4 else 24)

        # --------------------------------------------------------- points
        elif kind == "points":
            d._rect(slide, 0, 0, W, Inches(0.13), NAVY)
            part_badge(d, slide, s["part"], s["seconds"])
            d._text(slide, M, Inches(0.85), Inches(11.4), Inches(0.95), s["title"],
                    size=31, bold=True, color=NAVY)
            top = Inches(2.2)
            if s.get("stats"):
                stat_cards(d, slide, s["stats"], Inches(2.35), h=Inches(1.5))
                top = Inches(4.35)
            d._bullets(slide, s["points"], M, top, Inches(11.6), Inches(2.4),
                       size=17.5, gap=12)

        # ---------------------------------------------------------- graph
        elif kind == "graph":
            d._rect(slide, 0, 0, W, Inches(0.13), NAVY)
            part_badge(d, slide, s["part"], s["seconds"])
            d._text(slide, M, Inches(0.8), Inches(11.4), Inches(0.8), s["title"],
                    size=28, bold=True, color=NAVY)
            d._image(slide, s["image"], M, Inches(1.7), W - 2 * M,
                     Inches(3.95) if s.get("takeaway") else Inches(4.4))
            if s.get("points"):
                d._text(slide, M, Inches(5.72), Inches(11.8), Inches(0.35),
                        "   ·   ".join(s["points"]), size=10.5, color=MUTED)

        # ------------------------------------------------------ takeaways
        elif kind == "takeaways":
            d._rect(slide, 0, 0, W, Inches(0.13), NAVY)
            part_badge(d, slide, s["part"], s["seconds"])
            d._text(slide, M, Inches(0.85), Inches(11.4), Inches(0.9), s["title"],
                    size=31, bold=True, color=NAVY)
            for i, line in enumerate(s["points"]):
                y = Inches(2.35) + i * Inches(1.35)
                d._text(slide, M, y, Inches(0.9), Inches(0.7), str(i + 1), size=34,
                        bold=True, color=RED)
                d._text(slide, M + Inches(1.0), y + Inches(0.05), Inches(10.8), Inches(1.1),
                        line, size=19, color=GREY, spacing=1.15)

        # ---------------------------------------------------------- thanks
        elif kind == "thanks":
            d._rect(slide, 0, 0, W, H, NAVY)
            d._text(slide, M, Inches(2.6), Inches(11.6), Inches(1.0), s["title"],
                    size=40, bold=True, color=WHITE)
            d._text(slide, M, Inches(3.85), Inches(11.2), Inches(0.9), s["subtitle"],
                    size=14, color=ROSE, spacing=1.15)
            d._text(slide, W - Inches(2.6), Inches(6.6), Inches(2.0), Inches(0.4),
                    str(s["n"]), size=11, color=PALE, align=PP_ALIGN.RIGHT)
            Deck.notes(slide, notes_for(s))
            continue

        # ------------------------------------------------ takeaway bar
        if s.get("takeaway"):
            bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, M, Inches(6.25),
                                         W - 2 * M, Inches(0.72))
            bar.fill.solid()
            bar.fill.fore_color.rgb = PINK
            bar.line.fill.background()
            bar.shadow.inherit = False
            d._text(slide, M + Inches(0.3), Inches(6.25), Inches(11.6), Inches(0.72),
                    s["takeaway"], size=15.5, bold=True, color=RGBColor(0x8B, 0x1A, 0x1A),
                    anchor=MSO_ANCHOR.MIDDLE)

        d.footer(slide, f"CDS3004 Data Mining  ·  Group Project  ·  slide {s['n']}")
        Deck.notes(slide, notes_for(s))

    out = ROOT / "slides" / "CDS3004_GroupProject_Presentation_vB.pptx"
    d.save(out)
    print(f"deck B -> {out} ({len(d.prs.slides._sldIdLst)} slides)")
    return str(out)


if __name__ == "__main__":
    build()
