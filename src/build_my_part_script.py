"""Build the presenter's own script: introduction + conclusion, 4 minutes at 120 wpm.

Output: script/CDS3004_My_Part_Script_4min.pdf

The script is written to a word budget (4:00 x 120 wpm = 480 words) so that the
timing holds when read aloud. Each slide carries its clock start, its duration,
its word count, a one-line Chinese cue, and (where there is a chart) the exact
sentence to say while pointing.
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

NAVY = colors.HexColor("#0F2942")
RED = colors.HexColor("#C00000")
GREY = colors.HexColor("#333333")
MUTED = colors.HexColor("#7F7F7F")
LIGHT = colors.HexColor("#F2F5F9")
AMBER = colors.HexColor("#FFFBF0")

W, H = A4
CW = W - 4.0 * cm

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
    "title": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=20, leading=24,
                            textColor=NAVY, spaceAfter=4),
    "sub": ParagraphStyle("s", fontName="Helvetica", fontSize=11, leading=15,
                          textColor=RED, spaceAfter=10),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                         textColor=colors.HexColor("#2E5E8C"), spaceBefore=10, spaceAfter=3),
    "body": ParagraphStyle("b", fontName="Helvetica", fontSize=9.2, leading=13,
                           textColor=GREY, alignment=TA_JUSTIFY, spaceAfter=4),
    "say": ParagraphStyle("say", fontName="Helvetica", fontSize=10.6, leading=15.6,
                          textColor=colors.HexColor("#111111"), alignment=TA_LEFT,
                          spaceAfter=5),
    "cn": ParagraphStyle("cn", fontName=CJK, fontSize=9, leading=13,
                         textColor=MUTED, spaceAfter=4),
    "small": ParagraphStyle("sm", fontName="Helvetica", fontSize=8, leading=11,
                            textColor=MUTED, spaceAfter=3),
}

# (slide, clock, seconds, cn cue, say lines, point lines, handover)
SCRIPT = [
    dict(n=1, clock="0:00", secs=18,
         cn="標題頁＋hook。紅字那句要慢，說完停半秒再繼續，不要急著報組員名單。",
         say=["Good morning. We are group five, and our topic is short-term renting in Hong Kong.",
              "Nearly half of the listings in our data have never had a single guest.",
              "We wanted to know why."],
         point=["The red line under the title is the hook — say it, then pause before the next slide."]),

    dict(n=2, clock="0:17", secs=41,
         cn="背景＋資料。四個數字只需語氣帶過，唔好逐個讀出嚟；重點係「所以只能靠平台數據」。",
         say=["Hong Kong has very expensive housing, and every flat let to tourists is a flat not "
              "let to a family.",
              "But there is no public register of short-term rentals, so the only way to see this "
              "market is through the platforms.",
              "We used one public snapshot from Inside Airbnb, taken on the twentieth of "
              "September: 6,614 listings, 1,533 hosts, two point four million days of calendar "
              "data, and about 122,000 reviews.",
              "Everything you see tonight comes from those three files."],
         point=["Sweep your hand across the four numbers; do not read each one."]),

    dict(n=3, clock="1:00", secs=48,
         cn="供給結構＋法律界線。左邊講「賣房間唔係賣屋」，右邊講 28 日界線，兩句就夠。",
         say=["Two facts about the supply.",
              "First the room mix. Among the 5,603 listings with a price, 63 per cent are private "
              "rooms, 35 per cent are whole flats, and 2 per cent are shared or hotel rooms. So "
              "this market sells mostly rooms, not homes.",
              "Second, the legal line. Under Cap 349, stays under 28 days need a guesthouse "
              "licence — and the maximum penalty is a HK$500,000 fine and three years in prison.",
              "Twenty-eight days or more sits outside the licence, and that boundary splits the "
              "market between nightly tourists and long-stay tenants."],
         point=["Left: point at the top bar only.",
                "Right: point at \"Maximum Penalty\" while you say the fine and the prison term — "
                "that line is on the slide, so let the room read it with you."]),

    dict(n=4, clock="1:49", secs=24,
         cn="路線圖（新增）。這頁的功能係交接，唔係內容：講完四個問題就交棒。",
         say=["We asked four questions, and each needed a different technique.",
              "Who supplies the market? Concentration analysis.",
              "Is it one market or several? Clustering.",
              "What drives the price? Gradient boosting, honestly validated.",
              "Which combinations mean expensive? Association rules.",
              "One dataset: 6,614 listings, four techniques, four speakers."],
         point=["Read the four questions as a list, one beat each — no explanation, that is Part 2.",
                "Point at the last line on the slide when you say \"one dataset\"."],
         handover="\"Part 2 answers the first question — [Name 2].\""),

    dict(n=24, clock="2:13", secs=52,
         cn="限制。語氣要穩定，唔好道歉；每點一句，講完即走。",
         say=["What this study cannot tell you.",
              "It is one snapshot, so no trends.",
              "Prices are asking prices, not what guests paid — and because they are asked rates "
              "before discount, every price we quote is an upper bound.",
              "Our occupancy measure is a proxy, because hosts block days by hand. That makes the "
              "market look busier than it is, so the dormant third is, if anything, an "
              "understatement.",
              "And we see one platform only — direct serviced-apartment lets are invisible to us.",
              "Finally, we show that listings and rents are concentrated in the same districts, "
              "not that one causes the other."],
         point=None),

    dict(n=25, clock="2:41", secs=26,
         cn="Agent 那一頁：agent 做實作，人做決定，人抓到錯誤。最後一句預告下一頁。",
         say=["The course asks how we used AI.",
              "The agent wrote the cleaning pipeline and every figure you have seen. We chose the "
              "question, the premium cut-off, and the number of groups.",
              "And we caught the mistake you are about to hear.",
              "Each member's session log is in the submission."],
         point=None),

    dict(n=26, clock="3:07", secs=42,
         cn="答案頁（新增）。四句快速回收，然後慢下來講紅色那句 —— 這句係全場最值錢。",
         say=["So, four answers.",
              "Who supplies it: 63 per cent of listings belong to operators with ten or more.",
              "How many markets: five, and a third is cheap, professional and unreviewed.",
              "What drives price: capacity and unit type, not amenities.",
              "Which bundles: a whole flat, five guests, an elevator — premium 91 per cent of the "
              "time.",
              "And the lesson: our first score was 0.81. It was wrong, because the same host sat "
              "in training and test. Split by host, it is 0.75."],
         point=["Slow down only for the red line. Everything above it stays at normal pace."]),

    dict(n=27, clock="3:50", secs=19,
         cn="收尾。三句就停，唔好再加新內容；停一秒，然後講「questions」。",
         say=["Three things to take away.",
              "63 per cent come from commercial operators. A third of the market is dormant. And "
              "capacity and unit type drive the price.",
              "Thank you — we are happy to take questions."],
         point=["Point at each of the three cards as you say its number."]),
]

QA = [
    ("Why does \"nearly half\" differ from \"a third\"?",
     "They measure different things. 43.6% of all listings have never been reviewed; the "
     "one-third is the dormant segment — cheap, professionally owned, unreviewed.",
     "43.6% 係「從未有人評論」；三分之一係「便宜＋專業＋無評論」那個分群，兩者不同。"),
    ("Why is your premium cut-off HK$918?",
     "It is the top quartile of the 5,603 priced listings, so it is relative — Southern's median "
     "is HK$174 and Islands is HK$878, an absolute figure would not be comparable.",
     "上四分位，因為跨區絕對價格不可比。"),
    ("Why not report the 0.81 score?",
     "Because the same host appeared in training and test. Split by host, it is 0.75 — and a "
     "separate held-out set of hosts gives 0.78.",
     "0.81 是 host 洩漏；按房東分組 0.75，holdout 0.78。"),
    ("Where does the HK$500,000 penalty come from?",
     "Cap 349, the Hotel and Guesthouse Accommodation Ordinance — that is the statutory maximum "
     "for operating a guesthouse without a licence.",
     "出自 Cap 349 條例訂明的最高罰則；如被追問請對方查該條例第 5 條。"),
    ("Where do the OLA enforcement numbers come from?",
     "Not from our analysis — that slide's figures come from the Home Affairs Department's "
     "enforcement statistics, not from the Inside Airbnb data.",
     "注意：如果未引用來源，唔好答「我們的數據」；要講係 HAD 的執法統計。"),
    ("What would you do with more time?",
     "A panel of several snapshots to see whether professional supply is growing, and text mining "
     "of the 122,715 reviews.",
     "多期快照、評論文字探勘。"),
]


def say_box(lines):
    flow = [Paragraph(l.replace("&", "&amp;"), S["say"]) for l in lines]
    t = Table([[flow]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("LINEBEFORE", (0, 0), (0, -1), 3, RED),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def point_box(lines):
    flow = [Paragraph("While pointing:", S["small"])] + \
           [Paragraph("&bull; " + l.replace("&", "&amp;"), S["body"]) for l in lines]
    t = Table([[flow]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER),
        ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor("#ED7D31")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def words_of(item):
    return sum(len(l.split()) for l in item["say"])


def plan_table():
    rows = [["Slide", "Clock", "Seconds", "Words", "Section"]]
    elapsed = 0
    for it in SCRIPT:                     # clocks are derived, never hand-typed
        it["clock"] = f"{elapsed // 60}:{elapsed % 60:02d}"
        elapsed += it["secs"]
    for it in SCRIPT:
        section = ("Introduction" if it["n"] <= 4 else "Conclusion")
        rows.append([str(it["n"]), it["clock"], str(it["secs"]), str(words_of(it)), section])
    total_w = sum(words_of(i) for i in SCRIPT)
    total_s = sum(i["secs"] for i in SCRIPT)
    rows.append(["", f"{total_s // 60}:{total_s % 60:02d}", str(total_s), str(total_w), "TOTAL"])
    t = Table(rows, colWidths=[1.6 * cm, 2.0 * cm, 2.2 * cm, 2.0 * cm, 4.0 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("TEXTCOLOR", (0, 1), (-1, -1), GREY),
        ("ALIGN", (1, 0), (3, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, LIGHT]),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#FDF2F2")),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEBELOW", (0, 1), (-1, -2), 0.25, colors.HexColor("#DDDDDD")),
    ]))
    return t


def build() -> str:
    out = ROOT / "script" / "CDS3004_My_Part_Script_4min.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    total_words = sum(words_of(i) for i in SCRIPT)
    header = (f"CDS3004 — my part: introduction and conclusion · {total_words} words · "
              f"about {total_words/120:.1f} min at 120 wpm")
    doc = BaseDocTemplate(str(out), pagesize=A4, leftMargin=2.0 * cm, rightMargin=2.0 * cm,
                          topMargin=1.9 * cm, bottomMargin=1.7 * cm,
                          title="My part — introduction and conclusion (4 minutes)")
    frame = Frame(doc.leftMargin, doc.bottomMargin, CW, H - 3.4 * cm, id="f")

    def deco(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, H - 1.25 * cm, header)
        canvas.setStrokeColor(colors.HexColor("#DDDDDD"))
        canvas.line(doc.leftMargin, H - 1.42 * cm, W - doc.rightMargin, H - 1.42 * cm)
        canvas.drawCentredString(W / 2, 1.0 * cm, str(d.page))
        canvas.restoreState()

    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=deco)])

    story = [Paragraph("My part — introduction and conclusion", S["title"])]
    total_w = total_words
    story.append(Paragraph(
        f"At 120 words per minute, this script ({total_w} words) runs "
        f"{total_w/120:.1f} minutes of pure speech; with pauses and two slide changes expect about "
        f"{total_w/120 + 0.4:.1f} minutes. That is deliberately longer than 4:00 — slide 24 now "
        "carries the direction-of-bias lines. If the group enforces 4:00 exactly, the saving has to "
        "come from the slides before yours, not from this script.", S["sub"]))
    story.append(plan_table())
    story.append(Spacer(1, 0.25 * cm))
    story.append(Paragraph(
        "Blue box = say this. Grey line = what the slide is doing (Chinese, for you only). "
        "Orange box = the sentence to use while pointing. Do not read the bullets on the slide.",
        S["body"]))

    for it in SCRIPT:
        block = [Paragraph(f"Slide {it['n']}  ·  {it['clock']}  ·  {it['secs']}s  ·  "
                           f"{words_of(it)} words", S["h2"]),
                 Paragraph(it["cn"], S["cn"]),
                 say_box(it["say"])]
        if it["point"]:
            block += [Spacer(1, 0.12 * cm), point_box(it["point"])]
        if it.get("handover"):
            block += [Spacer(1, 0.08 * cm), Paragraph(f"Hand over: {it['handover']}", S["body"])]
        block.append(Spacer(1, 0.3 * cm))
        story.append(KeepTogether(block))

    story.append(PageBreak())
    story.append(Paragraph("If someone asks…", S["title"]))
    story.append(Paragraph("Answer the question that was asked, in one sentence, then stop.", S["body"]))
    for q, a, cn in QA:
        story.append(KeepTogether([
            Paragraph(q, S["h2"]),
            Paragraph(a.replace("&", "&amp;"), S["body"]),
            Paragraph("中文：" + cn, S["cn"]),
        ]))

    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("Your two sentences to memorise", S["h2"]))
    story.append(say_box([
        "Nearly half of Hong Kong's 6,614 listings have never had a single guest.",
        "Our first score was 0.81. It was wrong, because the same host sat in training and test. "
        "Split by host, it is 0.75.",
    ]))

    doc.build(story)
    print(f"script -> {out}  ({total_w} words, {sum(i['secs'] for i in SCRIPT)}s)")
    for it in SCRIPT:
        print(f"  slide {it['n']:>2}  {it['clock']:>5}  {words_of(it):>3}w  "
              f"{it['secs']:>3}s  -> {words_of(it)/120*60:>4.0f}s at 120 wpm")
    return str(out)


if __name__ == "__main__":
    build()
