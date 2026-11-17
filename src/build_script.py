"""Build the printable 5-speaker presentation script (PDF).

Reads src/script_b.py so the printed script and the PowerPoint speaker notes
are always the same text.

    python src/build_script.py
"""
from __future__ import annotations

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
from script_b import (PART, SLIDES, TOTAL_WORDS, clock, cumulative_start,
                      words)

NAVY = colors.HexColor("#1F4E79")
RED = colors.HexColor("#C00000")
GREY = colors.HexColor("#333333")
MUTED = colors.HexColor("#7F7F7F")
LIGHT = colors.HexColor("#F2F5F9")
PINK = colors.HexColor("#FDF2F2")

W, H = A4
CONTENT_W = W - 4.0 * cm

# Chinese support: embed a system CJK font so the hints render everywhere.
CJK = "Helvetica"
for candidate in ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
                  "/Library/Fonts/Arial Unicode.ttf"):
    try:
        pdfmetrics.registerFont(TTFont("CJK", candidate))
        CJK = "CJK"
        break
    except Exception:
        continue

styles = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=22, leading=26,
                            textColor=NAVY, spaceAfter=4),
    "sub": ParagraphStyle("s", fontName="Helvetica", fontSize=12, leading=16,
                          textColor=RED, spaceAfter=12),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=18,
                         textColor=NAVY, spaceBefore=4, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11, leading=14,
                         textColor=colors.HexColor("#2E5E8C"), spaceBefore=10, spaceAfter=3),
    "body": ParagraphStyle("b", fontName="Helvetica", fontSize=9.3, leading=13.2,
                           textColor=GREY, alignment=TA_JUSTIFY, spaceAfter=4),
    "say": ParagraphStyle("say", fontName="Helvetica", fontSize=10.4, leading=15.4,
                          textColor=colors.HexColor("#111111"), alignment=TA_LEFT,
                          spaceAfter=5),
    "cn": ParagraphStyle("cn", fontName=CJK, fontSize=9.2, leading=13,
                         textColor=MUTED, spaceAfter=4),
    "small": ParagraphStyle("sm", fontName="Helvetica", fontSize=8, leading=11,
                            textColor=MUTED, spaceAfter=3),
    "q": ParagraphStyle("q", fontName="Helvetica-Bold", fontSize=9.6, leading=13,
                        textColor=NAVY, spaceBefore=6, spaceAfter=2),
    "a": ParagraphStyle("a", fontName="Helvetica", fontSize=9.3, leading=13,
                        textColor=GREY, spaceAfter=2),
}


def say_box(lines) -> Table:
    flow = [Paragraph(l.replace("&", "&amp;"), S["say"]) for l in lines]
    t = Table([[flow]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("LINEBEFORE", (0, 0), (0, -1), 3, RED),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def graph_box(lines) -> Table:
    flow = [Paragraph("Point at the chart and say:", S["small"])]
    flow += [Paragraph("&bull; " + l, S["a"]) for l in lines]
    t = Table([[flow]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFFBF0")),
        ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor("#ED7D31")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def plan_table() -> Table:
    rows = [["Part", "Speaker", "Covers", "Slides", "Clock", "Time"]]
    for pid, p in PART.items():
        rows.append([f"{pid}", p["role"], "", p["slides"], p["clock"], f"{p['minutes']:.1f} min"])
    rows[0] = ["Part", "What it covers", "Speaker", "Slides", "Clock", "Time"]
    data = [rows[0]]
    for pid, p in PART.items():
        data.append([str(pid), p["role"], p["who"], p["slides"], p["clock"],
                     f"{p['minutes']:.1f} min"])
    t = Table(data, colWidths=[1.2 * cm, 6.6 * cm, 2.2 * cm, 3.0 * cm, 3.4 * cm, 1.8 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("TEXTCOLOR", (0, 1), (-1, -1), GREY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#DDDDDD")),
    ]))
    return t


def part_words(pid: int) -> int:
    return sum(words(s) for s in SLIDES if s["part"] == pid)


def pace_table() -> Table:
    data = [["Part", "Speaker", "Words", "@100 wpm", "@110 wpm", "@120 wpm"]]
    for pid, p in PART.items():
        w = part_words(pid)
        data.append([str(pid), p["who"], str(w), f"{w/100:.1f} min",
                     f"{w/110:.1f} min", f"{w/120:.1f} min"])
    data.append(["", "TOTAL", str(TOTAL_WORDS), f"{TOTAL_WORDS/100:.1f} min",
                 f"{TOTAL_WORDS/110:.1f} min", f"{TOTAL_WORDS/120:.1f} min"])
    t = Table(data, colWidths=[1.4 * cm, 3.2 * cm, 2.0 * cm, 3.2 * cm, 3.2 * cm, 3.2 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -2), "Helvetica"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("TEXTCOLOR", (0, 1), (-1, -1), GREY),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, LIGHT]),
        ("BACKGROUND", (0, -1), (-1, -1), PINK),
        ("LINEBELOW", (0, 1), (-1, -2), 0.25, colors.HexColor("#DDDDDD")),
    ]))
    return t


QA = [
    ("Why five groups?",
     "We tried k from two to eight and took the highest silhouette score, which was five (0.31). "
     "We also ran Ward clustering, which gives a very similar split (ARI 0.74), and DBSCAN, which "
     "finds only two clusters with 3% noise. So five is a choice we tested, not a default.",
     "輪廓係數 0.31 最高；Ward 結果相近；DBSCAN 只找到 2 群 → 5 群有依據。"),
    ("Why not report the 0.81 score?",
     "Because it is inflated. 1,194 hosts own 5,603 listings, so a random split puts the same host "
     "in training and test. Splitting by host gives 0.75, and a separate held-out set of hosts "
     "gives 0.78. We report the number that survives.",
     "0.81 是 host 洩漏；按房東分組 0.75，holdout 0.78，兩者一致。"),
    ("Why define 'expensive' as the top 25%?",
     "An absolute price is not comparable across districts: the median is HK$174 in Southern and "
     "HK$878 in Islands. A relative cut-off puts the expensive listings of every district in the "
     "same class, and it is not driven by a few extreme listings.",
     "絕對價格跨區不可比，用相對分位數。"),
    ("Why classification instead of regression on price?",
     "Prices are heavy-tailed — the maximum is HK$150,100 — and the practical question is "
     "binary: is this listing in the premium tier? Classification metrics (F1, ROC-AUC) also match "
     "what we are asked to evaluate. We still use log price inside the clustering.",
     "價格重尾；決策問題本身是二元；log 價格用於分群。"),
    ("Is the 'dormant' group real, or just missing data?",
     "Two independent signals: 43.6% of all listings have no review at all and the median is one, "
     "and that group has a very high open rate. But we are explicit that occupancy is a proxy — "
     "hosts can block days by hand — so we use it to describe segments, never as a target.",
     "評論數＋可用率兩個證據；但入住率是代理指標，不當預測目標。"),
    ("Any privacy or ethics issues?",
     "The data are already public and pseudonymised. We do not attempt re-identification, we do "
     "not name any operator, and we report only aggregates. Our use of AI tools is documented.",
     "公開已匿名、不做 re-identification、只報聚合、GAI 使用有紀錄。"),
    ("What would you do with more time?",
     "A panel of several snapshots to see whether professional supply is growing; text mining of "
     "the 122,715 reviews; a hedonic regression with district fixed effects; and linking districts "
     "to rent indices to test displacement.",
     "多期快照、評論文字探勘、hedonic 回歸、串租金指數。"),
]


class Script:
    def __init__(self, path):
        self.doc = BaseDocTemplate(str(path), pagesize=A4,
                                   leftMargin=2.0 * cm, rightMargin=2.0 * cm,
                                   topMargin=1.9 * cm, bottomMargin=1.7 * cm,
                                   title="CDS3004 presentation script (Version B)")
        frame = Frame(self.doc.leftMargin, self.doc.bottomMargin, CONTENT_W,
                      H - 3.6 * cm, id="f")
        self.doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=self._deco)])
        self.story = []
        self.part = ""

    def _deco(self, canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, H - 1.25 * cm,
                          "CDS3004 Data Mining — presentation script (Version B, 20 minutes)")
        canvas.drawRightString(W - doc.rightMargin, H - 1.25 * cm,
                               "five speakers · 20 minutes")
        canvas.setStrokeColor(colors.HexColor("#DDDDDD"))
        canvas.line(doc.leftMargin, H - 1.45 * cm, W - doc.rightMargin, H - 1.45 * cm)
        canvas.drawCentredString(W / 2, 1.0 * cm, str(doc.page))
        canvas.restoreState()

    def add(self, *f):
        for x in f:
            self.story.append(x)

    def build(self):
        self.doc.build(self.story)


def build() -> str:
    out = ROOT / "script" / "CDS3004_Presentation_Script_vB.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = Script(out)

    # ---------------------------------------------------------------- cover
    doc.add(Spacer(1, 0.6 * cm))
    doc.add(Paragraph("Presentation script — Version B", S["sub"]))
    doc.add(Paragraph("Hong Kong's Short-Term Rental Market", S["title"]))
    doc.add(Paragraph(
        "Twenty minutes, five speakers. Each speaker takes one part and one question. "
        "Every slide has the words you can say, and the sentence to use while pointing at the "
        "chart. The same text is in the PowerPoint speaker notes.", S["body"]))
    doc.add(Spacer(1, 0.3 * cm))
    doc.add(Paragraph("The 20-minute plan", S["h2"]))
    doc.add(plan_table())
    doc.add(Spacer(1, 0.35 * cm))
    doc.add(Paragraph("Pace check — how long each part takes to say out loud", S["h2"]))
    doc.add(Paragraph(
        "The script is written for about 110 words per minute, the middle of your 100–120 range. "
        "Read the numbers below with your own speed in mind: if you speak at 100, the whole thing "
        "runs a little over 20 minutes, so drop one slide (slide 10 is the safest).", S["body"]))
    doc.add(pace_table())
    doc.add(Spacer(1, 0.25 * cm))
    doc.add(Paragraph("How to use this script", S["h2"]))
    for line in [
        "<b>Do not read it word for word.</b> Read it twice, then speak from the bullet points. "
        "The sentences are short on purpose.",
        "<b>The grey Chinese line</b> under each heading is only for you — it tells you what the "
        "slide is doing. Do not say it out loud.",
        "<b>The orange box</b> is the 'point at the chart' part. Say one sentence, point, pause, "
        "then the next sentence.",
        "<b>The pink line at the bottom of a slide</b> is the takeaway. Say it clearly, then move on.",
        "<b>Hand over by name.</b> 'I will hand over to [Name 2]' — this is the cue for the next "
        "person to stand up.",
        "<b>If you are running late</b>, skip slides 10, 13 and 17. That saves about 2.5 minutes "
        "and does not break the story.",
    ]:
        doc.add(Paragraph(line, S["body"], bulletText="•"))

    # ---------------------------------------------------------------- parts
    current_part = None
    seen_parts: set[int] = set()
    for s in SLIDES:
        pid = s["part"]
        if pid != current_part:
            doc.add(PageBreak())
            p = PART[pid]
            continued = " (continued — the closing)" if pid in seen_parts else ""
            seen_parts.add(pid)
            doc.add(Paragraph(f"Part {pid} — {p['who']}{continued}", S["h1"]))
            doc.add(Paragraph(
                f"{p['role']}  ·  slides {p['slides']}  ·  {p['clock']}  ·  "
                f"about {p['minutes']:.1f} minutes", S["sub"]))
            current_part = pid

        start = clock(cumulative_start(s["n"] - 1))
        head = (f"Slide {s['n']}  ·  {s['title']}  ·  starts {start}"
                f"  ·  ~{s['seconds']}s  ·  {words(s)} words")
        block = [Paragraph(head, S["h2"]), Paragraph(s["cn"], S["cn"])]
        if s.get("say"):
            block.append(say_box(s["say"]))
        if s.get("graph"):
            block.append(Spacer(1, 0.15 * cm))
            block.append(graph_box(s["graph"]))
        if s.get("takeaway"):
            block.append(Spacer(1, 0.12 * cm))
            block.append(Paragraph(
                f'<font color="#C00000">Bottom line to say:</font> <b>{s["takeaway"]}</b>',
                S["body"]))
        if s.get("handover"):
            block.append(Paragraph(f"<i>Hand over: {s['handover']}</i>", S["small"]))
        block.append(Spacer(1, 0.28 * cm))
        doc.add(KeepTogether(block))

    # ------------------------------------------------------------------ Q&A
    doc.add(PageBreak())
    doc.add(Paragraph("If someone asks…", S["h1"]))
    doc.add(Paragraph(
        "Answer in one sentence first, then give the number. Do not defend the whole project — "
        "answer the question that was asked.", S["body"]))
    for q, a, cn in QA:
        doc.add(KeepTogether([
            Paragraph(q, S["q"]),
            Paragraph(a, S["a"]),
            Paragraph("中文提示：" + cn, S["cn"]),
        ]))

    doc.add(Spacer(1, 0.4 * cm))
    doc.add(Paragraph("Last-minute checklist", S["h1"]))
    for line in [
        "Slide 1: replace [Name] with the real names before you present.",
        "Every speaker knows which slide number they start on.",
        "The person on slide 12 (the leakage slide) slows down — it is the most important minute.",
        "Someone watches the clock and gives a hand signal at the two-minute warning.",
        "End on slide 19 (three takeaways). Do not add new content after that.",
    ]:
        doc.add(Paragraph(line, S["body"], bulletText="•"))

    doc.build()
    print(f"script -> {out}")
    return str(out)


if __name__ == "__main__":
    build()
