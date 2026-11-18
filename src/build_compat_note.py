"""Compatibility note: using the Version-B script with the Version-A deck.

Version B was written slide-by-slide, so its script does not line up with
Version A's 16 slides. This produces a short PDF that says what maps to what,
and gives the exact replacement words for the three slides whose charts are
different, plus the two Version-A slides that Version B dropped.

    python src/build_compat_note.py
"""
from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

from build_script import (GREY, LIGHT, MUTED, NAVY, PINK, RED, S, graph_box,
                          say_box)
from config import ROOT

W, H = A4
CW = W - 4.0 * cm


def h(text, size=13):
    st = ParagraphStyle("h", parent=S["h1"], fontSize=size, spaceBefore=8, spaceAfter=4)
    return Paragraph(text, st)


def note(text):
    return Paragraph(text, S["body"])


def mapping_table() -> Table:
    rows = [["Part", "Version B slides (the script)", "Show on Version A", "What changes"]]
    rows += [
        ["1", "1, 2", "1, 2, 3", "B2 covers A2 and A3 together — speak it across both slides"],
        ["1", "18, 19, 20", "14, 16", "A16 is the close; there is no thank-you slide, so stop after 16"],
        ["2", "3, 4, 5, 6", "5, 4", "B4 + B5 are the same slide (A5). B6 is A4"],
        ["3", "7, 8, 9, 10", "6, 7", "B8 + B9 are one slide (A6), and the chart is a heatmap, not bars"],
        ["4", "11, 12, 13, 14", "9, 10, 11", "B12 is A9 — but A9's chart is different (see page 2)"],
        ["5", "15, 16, 17", "12, 13", "B16 is A12, which shows twelve rules, all in the same colour"],
        ["—", "(no script exists)", "8, 15", "Method slide and agent-use slide: new passages on page 2"],
    ]
    t = Table(rows, colWidths=[1.1 * cm, 4.3 * cm, 3.3 * cm, 8.1 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
        ("TEXTCOLOR", (0, 1), (-1, -1), GREY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#DDDDDD")),
    ]))
    return t


def block(title, cn, say_lines, graph_lines=None):
    flow = [h(title, 11), Paragraph(cn, S["cn"]), say_box(say_lines)]
    if graph_lines:
        flow += [Spacer(1, 0.12 * cm), graph_box(graph_lines)]
    flow.append(Spacer(1, 0.3 * cm))
    return KeepTogether(flow)


def build() -> str:
    out = ROOT / "script" / "CDS3004_Using_Script_with_VersionA.pdf"
    doc = BaseDocTemplate(str(out), pagesize=A4, leftMargin=2.0 * cm, rightMargin=2.0 * cm,
                          topMargin=1.9 * cm, bottomMargin=1.7 * cm,
                          title="Using the script with Version A")
    frame = Frame(doc.leftMargin, doc.bottomMargin, CW, H - 3.4 * cm, id="f")

    def deco(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, H - 1.25 * cm,
                          "CDS3004 Data Mining — using the Version-B script with the Version-A deck")
        canvas.setStrokeColor(colors.HexColor("#DDDDDD"))
        canvas.line(doc.leftMargin, H - 1.42 * cm, W - doc.rightMargin, H - 1.42 * cm)
        canvas.drawCentredString(W / 2, 1.0 * cm, str(d.page))
        canvas.restoreState()

    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=deco)])

    story = []
    story.append(Paragraph("Using the new script with Version A", S["title"]))
    story.append(Paragraph(
        "Short answer: about 85 per cent of it transfers. The script was written slide by slide "
        "for Version B, which has 20 slides in a slightly different order; Version A has 16. "
        "Three of Version A's charts are different, and Version A has two slides that Version B "
        "does not. This sheet tells you which words to keep and which to replace.", S["body"]))
    story.append(Spacer(1, 0.25 * cm))

    story.append(Paragraph(
        "If you have not sent the deck to the TA yet, present with Version B. The deck, the "
        "charts and the script were built together, and every speaker knows exactly where they "
        "start. Use Version A only if it is already submitted, or if your group prefers its more "
        "detailed slides.", ParagraphStyle("warn", parent=S["body"], backColor=PINK,
                                            borderPadding=6, borderColor=RED, borderWidth=0.6)))
    story.append(Spacer(1, 0.3 * cm))

    story.append(h("1. What maps to what"))
    story.append(mapping_table())
    story.append(Spacer(1, 0.2 * cm))
    story.append(note(
        "<b>Timing still works.</b> Version A has no separate question-transition slides, which "
        "removes about 165 words (1.5 minutes) from the script; the two new passages below add "
        "about 170 words back. The total stays near 20 minutes."))

    story.append(PageBreak())
    story.append(h("2. Replace these three chart descriptions"))
    story.append(note(
        "These are the only places where the words do not match the picture. Everything else in "
        "the script can be said as written."))

    story.append(block(
        "Version A slide 6 — five market segments (heatmap, not bars)",
        "A6 用熱圖（每列一個分群、每欄一個特徵），B8/B9 的「bar length」說法不能照讀。",
        ["We tried two groups, then three, up to eight, and five gave the clearest separation.",
         "This is the profile of each group. Each row is one group. Each column is one feature, "
         "and the colour says whether that group is above or below the market average. Red is "
         "higher, blue is lower.",
         "Read the first row. The cheapest group is high on open rate, high on host size, and "
         "very low on price and on reviews. That is a third of the market: cheap, professionally "
         "held, and almost never reviewed.",
         "Now the bottom row: whole flats, high on capacity, on bedrooms and on price.",
         "So the rows are not just different prices. They are five different businesses."],
        ["Point at the first row, then at the bottom row. Keep your hand still — do not read the "
         "numbers inside the heatmap."]))

    story.append(block(
        "Version A slide 9 — evaluation design (four models, four metrics)",
        "A9 是四個模型 × 四個指標的長條圖，沒有橙／藍對照；0.81 vs 0.75 要用旁邊的文字講。",
        ["Before the results, the way we tested them.",
         "Each cluster of bars is one model. The four bars inside it are accuracy, balanced "
         "accuracy, F1 and ROC-AUC.",
         "Notice that all four models sit in the same range: accuracy around 0.85 to 0.88, "
         "ROC-AUC around 0.87 to 0.93. So the model you choose matters less than how you test it.",
         "And that is the sentence next to the chart. With a random split, the score was 0.81. But "
         "1,194 hosts own 5,603 listings, so the same host ends up on both sides of the split, "
         "and the model memorises the host.",
         "When we split by host instead, the score dropped to 0.75. We report the lower number."],
        ["Point at the four clusters first, then at the bullet containing 0.814 and 0.748. Do not "
         "read the chart values one by one."]))

    story.append(block(
        "Version A slide 12 — association rules (twelve rules, one colour)",
        "A12 有十二條規則、全部同色；要點最底那條（最強）同右邊的 budget 規則。",
        ["Each line here is one rule, sorted by lift. Lift is how much more often the combination "
         "leads to an expensive listing than chance would.",
         "The strongest rule is at the bottom: a whole flat, five or more guests, with an "
         "elevator. Lift 3.66, and it is right 91 per cent of the time.",
         "The box on the right is the mirror image. A private room on Hong Kong Island with no "
         "reviews is a cheap listing 84 per cent of the time.",
         "And that cheap rule is the same dormant group we found with clustering. Three different "
         "methods, one story."],
        ["Point at the bottom bar, then at the box on the right. Do not read all twelve lines."]))

    story.append(Spacer(1, 0.2 * cm))
    story.append(h("3. Two slides that Version B does not have"))
    story.append(note(
        "Version A includes a method slide and an agent-use slide. Neither has a place in the "
        "Version-B script, so use these two passages — they cost about 40 seconds each."))

    story.append(block(
        "Version A slide 8 — method overview (new)",
        "B 沒有這一頁；A8 是方法總覽，用 40 秒帶過就好，不要逐個技術解釋。",
        ["This slide is how the three pieces fit together, and it is worth thirty seconds.",
         "We clean the data once, then use it three ways. Clustering finds groups. Classification "
         "tests whether price is predictable. Association rules describe which combinations go "
         "together.",
         "Evaluation sits at the end of all three, and that is exactly where the next slide "
         "starts."]))

    story.append(block(
        "Version A slide 15 — how we used the AI agent (new)",
        "課程硬性要求的一頁：agent 做了什麼、人決定了什麼、人怎樣發現錯誤。照讀也可以。",
        ["One required part of the project: how we used the AI agent.",
         "The agent wrote the cleaning pipeline and the four analyses, and produced every figure "
         "you have seen.",
         "We chose the question, the definition of expensive, and the number of groups.",
         "And we caught the validation mistake. The agent's first version used a random split. We "
         "noticed the fold scores were unstable, found that the same host was on both sides, and "
         "replaced it with a split by host. Everything you have seen is after that correction.",
         "Each member's session log is in the submission."]))

    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "One more thing to watch: Version A's slides carry more text and smaller charts, so your "
        "audience will read the slide instead of listening to you. If you present with A, say the "
        "first sentence before the slide appears, then talk to the audience, not to the screen.",
        S["body"]))

    doc.build(story)
    print(f"compat note -> {out}")
    return str(out)


if __name__ == "__main__":
    build()
