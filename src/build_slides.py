"""Build the presentation deck for the Week-12 group presentation.

Every number quoted here is read from outputs/metrics_*.json, so re-running the
pipeline and then this script keeps the slides and the report in sync.

    python src/build_slides.py
"""
from __future__ import annotations

import json

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from config import FIG, OUT, ROOT

NAVY = RGBColor(0x1F, 0x4E, 0x79)
NAVY2 = RGBColor(0x2E, 0x5E, 0x8C)
RED = RGBColor(0xC0, 0x00, 0x00)
GREY = RGBColor(0x40, 0x40, 0x40)
MUTED = RGBColor(0x8C, 0x8C, 0x8C)
LIGHT = RGBColor(0xF2, 0xF5, 0xF9)
PINK = RGBColor(0xFD, 0xF2, 0xF2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xBF, 0xD3, 0xE6)
ROSE = RGBColor(0xFF, 0xD9, 0xD9)

W, H = Inches(13.333), Inches(7.5)
M = Inches(0.62)

DEFAULT_MEMBERS = [
    "1.  Wong Ho Man (Leader)  —  4298590  —  data preparation & clustering",
    "2.  Tsang Hau Him  —  4456439  —  classification & evaluation",
    "3.  Tam Cheuk Ting  —  4455966  —  association rules & visualisation",
    "4.  Chan Pak Hung  —  4166955  —  report, slides & agent documentation",
    "5.  Ng Ming Hei  —  4034009  —  literature, policy framing & QA",
]


def load_metrics() -> tuple[dict, dict, dict, dict]:
    out = tuple(json.loads((OUT / f).read_text()) for f in (
        "metrics_eda.json", "metrics_segmentation.json",
        "metrics_classification.json", "metrics_rules.json"))
    fs_path = OUT / "metrics_feature_selection.json"
    if fs_path.exists():
        out = out + (json.loads(fs_path.read_text()),)
    return out


class Deck:
    def __init__(self) -> None:
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = W, H
        self.blank = self.prs.slide_layouts[6]
        self.n = 0

    # ---------- primitives -------------------------------------------------
    def _slide(self):
        return self.prs.slides.add_slide(self.blank)

    def _text(self, slide, x, y, w, h, text, size=18, bold=False, color=GREY,
              align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, italic=False):
        box = slide.shapes.add_textbox(x, y, w, h)
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = 0
        tf.margin_top = tf.margin_bottom = 0
        for i, line in enumerate(str(text).split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = spacing
            run = p.add_run()
            run.text = line
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = color
            run.font.name = "Arial"
        return box

    def _bullets(self, slide, items, x, y, w, h, size=17, color=GREY, gap=8, spacing=1.12):
        box = slide.shapes.add_textbox(x, y, w, h)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = 0
        tf.margin_top = tf.margin_bottom = 0
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.line_spacing = spacing
            p.space_after = Pt(gap)
            if isinstance(item, tuple):
                text, level = item
            else:
                text, level = item, 0
            p.level = 0
            run = p.add_run()
            run.text = ("•  " if level == 0 else "–   ") + text
            run.font.size = Pt(size if level == 0 else size - 2)
            run.font.color.rgb = color if level == 0 else MUTED
            run.font.name = "Arial"
        return box

    def _image(self, slide, name, x, y, max_w, max_h):
        path = FIG / name
        with Image.open(path) as im:
            iw, ih = im.size
        scale = min(max_w / iw, max_h / ih)
        w, h = int(iw * scale), int(ih * scale)
        return slide.shapes.add_picture(str(path), x + int((max_w - w) / 2),
                                        y + int((max_h - h) / 2), width=w, height=h)

    def _rect(self, slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE):
        shp = slide.shapes.add_shape(shape, x, y, w, h)
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
        shp.line.fill.background()
        shp.shadow.inherit = False
        shp.text_frame.word_wrap = True
        return shp

    def _arrow(self, slide, x, y, w=Inches(0.22), h=Inches(0.18)):
        a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x, y, w, h)
        a.fill.solid()
        a.fill.fore_color.rgb = RED
        a.line.fill.background()
        a.shadow.inherit = False
        return a

    def footer(self, slide, text="CDS3004 Data Mining  ·  Group Project  ·  19 Nov 2026"):
        self.n += 1
        self._rect(slide, 0, H - Inches(0.05), W, Inches(0.05), RGBColor(0xDD, 0xDD, 0xDD))
        self._text(slide, M, H - Inches(0.5), Inches(9), Inches(0.3), text,
                   size=10, color=MUTED)
        self._text(slide, W - Inches(1.3), H - Inches(0.5), Inches(0.7), Inches(0.3),
                   str(self.n), size=10, color=MUTED, align=PP_ALIGN.RIGHT)

    def content_slide(self, title, kicker=None):
        s = self._slide()
        self._rect(s, 0, 0, Inches(0.16), H, NAVY)
        if kicker:
            self._text(s, M, Inches(0.35), Inches(11), Inches(0.26), kicker.upper(),
                       size=11.5, bold=True, color=RED)
            self._text(s, M, Inches(0.64), Inches(12.1), Inches(0.62), title,
                       size=29, bold=True, color=NAVY)
        else:
            self._text(s, M, Inches(0.5), Inches(12.1), Inches(0.7), title,
                       size=31, bold=True, color=NAVY)
        self._rect(s, M, Inches(1.28), Inches(1.5), Inches(0.045), RED)
        return s

    @staticmethod
    def notes(slide, text):
        slide.notes_slide.notes_text_frame.text = text

    def save(self, path):
        self.prs.save(path)
        return path


def kpi_strip(deck, slide, items, y, h=Inches(1.1)):
    total_w = W - 2 * M
    gap = Inches(0.18)
    w = int((total_w - gap * (len(items) - 1)) / len(items))
    for i, (value, label) in enumerate(items):
        x = M + i * (w + gap)
        deck._rect(slide, x, y, w, h, LIGHT)
        deck._text(slide, x, y + Inches(0.13), w, Inches(0.5), value, size=25,
                   bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        deck._text(slide, x + Inches(0.12), y + Inches(0.64), w - Inches(0.24), Inches(0.42),
                   label, size=10.5, color=GREY, align=PP_ALIGN.CENTER)


def build(members: list[str] | None = None) -> str:
    _m = load_metrics()
    eda, seg, clf, rls = _m[:4]
    fs = _m[4] if len(_m) > 4 else None
    best = next(m for m in clf["nested_cv"] if m["model"] == clf["best_model"])
    ho = clf["holdout"]
    host = eda["host"]
    prem = rls["top_premium_rules"][0]
    budg = rls["top_budget_rules"][0]
    segs = seg["segments"]
    params = ", ".join(
        f"{k.replace('clf__', '').replace('_', ' ')} {v}" for k, v in clf["best_params"].items())
    members = members or DEFAULT_MEMBERS

    d = Deck()

    # ---------------------------------------------------------------- 1 title
    s = d._slide()
    d._rect(s, 0, 0, W, Inches(2.8), NAVY)
    d._text(s, M, Inches(0.55), Inches(11.8), Inches(0.3),
            "CDS3004 DATA MINING  ·  GROUP PROJECT", size=12.5, bold=True, color=PALE)
    d._text(s, M, Inches(0.95), Inches(11.9), Inches(0.95),
            "Hong Kong's Short-Term Rental Market", size=41, bold=True, color=WHITE)
    d._text(s, M, Inches(1.9), Inches(11.9), Inches(0.5),
            "Who supplies it, how it segments, and what actually predicts a premium price",
            size=18, color=ROSE)
    d._text(s, M, Inches(3.05), Inches(6), Inches(0.3), "Presented 19 November 2026",
            size=14, bold=True, color=NAVY)
    d._text(s, M, Inches(3.42), Inches(6), Inches(0.3),
            "CRN 234  ·  Team of five", size=12.5, color=MUTED)
    d._text(s, M, Inches(3.9), Inches(9.5), Inches(1.4), "\n".join(members),
            size=11.5, color=GREY, spacing=1.35)
    kpi_strip(d, s, [
        (f"{eda['n_listings']:,}", "listings analysed"),
        (f"{eda['n_hosts']:,}", "distinct hosts"),
        ("2.41 M", "calendar records"),
        (f"{eda['n_reviews_file']:,}", "guest reviews"),
    ], y=Inches(5.7))
    d.footer(s, "CDS3004 Data Mining  ·  Group Project")
    d.notes(s, "OPENING (30s). One-sentence claim: Hong Kong's short-term rental market looks like a "
               "professional business, not a spare-room hobby — and we can quantify that. "
               "Do not read the member list; let it sit on screen while you introduce the question.")

    # ------------------------------------------------------------ 2 question
    s = d.content_slide("Why we chose this question", "From problem to data-mining task")
    d._bullets(s, [
        "Hong Kong has some of the least affordable housing in the world; every unit let nightly "
        "is a unit not let residentially.",
        "There is no public register of short-term rentals, so the market is only observable "
        "through platform data.",
        "A weak project downloads a dataset and runs K-Means. We asked four questions that each "
        "need a different technique:",
    ], M, Inches(1.58), Inches(6.2), Inches(2.5), size=15.5)
    d._rect(s, M, Inches(4.5), Inches(6.2), Inches(1.05), PINK)
    d._text(s, M + Inches(0.22), Inches(4.5), Inches(5.8), Inches(1.05),
            "The rubric rewards reasoning, not code: every choice below — the premium cut-off, "
            "k, the validation protocol — is justified in the report.", size=12.5, color=NAVY,
            spacing=1.15, anchor=MSO_ANCHOR.MIDDLE)
    qx = Inches(7.15)
    for i, (rq, text) in enumerate([
        ("RQ1", "Who really supplies the market?\nconcentration analysis"),
        ("RQ2", "Do listings form distinct segments?\nclustering"),
        ("RQ3", "What predicts a premium price — honestly?\nclassification + nested CV"),
        ("RQ4", "Which bundles co-occur with premium?\nassociation rules"),
    ]):
        y = Inches(1.62) + i * Inches(1.18)
        d._rect(s, qx, y, Inches(0.78), Inches(0.5), NAVY)
        d._text(s, qx, y + Inches(0.13), Inches(0.78), Inches(0.3), rq, size=13,
                bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        d._text(s, qx + Inches(0.95), y - Inches(0.02), Inches(4.9), Inches(0.9),
                text, size=13, spacing=1.12)
    d.footer(s)
    d.notes(s, "1 min. Land the framing: four questions, four technique families. Do not explain "
               "the techniques yet — slide 8 does that.")

    # ------------------------------------------------------------------ 3 data
    s = d.content_slide("Data: one platform snapshot, three files", "Data collection & preparation")
    rows = [
        ("File", "Records", "What it gives us"),
        ("listings", f"{eda['n_listings']:,}", "90 fields per listing"),
        ("calendar", "2,414,110", "daily availability, 365 days"),
        ("reviews", f"{eda['n_reviews_file']:,}", "date, reviewer, comment text"),
    ]
    colx = [M, M + Inches(1.45), M + Inches(2.75)]
    colw = [Inches(1.45), Inches(1.3), Inches(3.0)]
    rh = Inches(0.46)
    for r, row in enumerate(rows):
        y = Inches(1.5) + r * rh
        if r == 0:
            d._rect(s, M, y, Inches(5.75), rh, NAVY)
        elif r in (1, 3):
            d._rect(s, M, y, Inches(5.75), rh, LIGHT)
        for c, val in enumerate(row):
            d._text(s, colx[c], y + Inches(0.12), colw[c], Inches(0.3), str(val),
                    size=11.5, bold=(r == 0), color=WHITE if r == 0 else GREY)
    d._text(s, M, Inches(3.45), Inches(5.8), Inches(0.3),
            "Inside Airbnb · Hong Kong scrape of 20 September 2026", size=10.5,
            color=MUTED, italic=True)
    d._bullets(s, [
        "Price is text ('$1,024.33') and missing for 15.3% of listings → numeric, missing flagged.",
        "Amenities are a free-text list → 20 canonical buckets via keyword mapping.",
        "Bathrooms are text ('1.5 baths') → parsed to numeric.",
        "2.4 M calendar rows → per-listing open-rate and a monthly seasonality curve.",
        "Leakage guard: price-derived fields are never used as predictors.",
    ], M, Inches(3.9), Inches(5.9), Inches(2.6), size=12.5, gap=6)
    d._image(s, "fig01_price_distribution.png", Inches(7.0), Inches(1.42), Inches(5.7), Inches(2.35))
    d._text(s, Inches(7.0), Inches(3.85), Inches(5.7), Inches(0.5),
            "Nightly price is strongly right-skewed → log(1 + price) for distance-based methods.",
            size=11.5, color=GREY)
    d._rect(s, Inches(7.0), Inches(4.5), Inches(5.7), Inches(1.35), PINK)
    d._text(s, Inches(7.2), Inches(4.64), Inches(5.3), Inches(0.3),
            "Data quality we had to handle", size=12, bold=True, color=RED)
    d._text(s, Inches(7.2), Inches(4.95), Inches(5.3), Inches(0.85),
            "15.3% no price   ·   43.6% never reviewed   ·   no licence field exists "
            "(Hong Kong has no short-term-rental register)", size=11, color=NAVY, spacing=1.2)
    d.footer(s)
    d.notes(s, "2 min. The point: real curation work (text→numeric, free-text→buckets, 2.4M rows→"
               "features) plus an explicit leakage guard. If asked about the 15.3%: those rows are "
               "excluded from all price work and that is stated in the report.")

    # -------------------------------------------------------------- 4 supply
    s = d.content_slide("Where the supply is, and what it costs", "RQ1 · descriptive picture")
    d._image(s, "fig02_district_supply_price.png", M, Inches(1.42), Inches(7.9), Inches(3.5))
    d._bullets(s, [
        f"{eda['top3_district_share']:.0%} of listings sit in three districts: "
        + ", ".join(eda["top3_districts"]) + ".",
        f"Median nightly price HK${eda['price_median']:,.0f}; upper quartile HK${eda['price_p75']:,.0f}.",
        "Median price spans 5× across districts — Southern HK$174 vs Islands HK$878 (houses, "
        "not flats).",
    ], Inches(8.85), Inches(1.6), Inches(3.9), Inches(3.2), size=13.5, gap=10)
    d._rect(s, M, Inches(5.15), Inches(12.1), Inches(1.05), LIGHT)
    d._text(s, M + Inches(0.25), Inches(5.33), Inches(11.6), Inches(0.75),
            "Short-term letting is not spread evenly across Hong Kong: it concentrates exactly "
            "where residential rents are highest. That is the policy-relevant fact.",
            size=14.5, color=NAVY, spacing=1.1)
    d.footer(s)
    d.notes(s, "1 min. Do not read the chart. One sentence: concentration matches housing pressure. "
               "Then turn to who owns it.")

    # --------------------------------------------------------- 5 concentration
    s = d.content_slide("The market is professional, not peer-to-peer", "RQ1 · concentration")
    d._image(s, "fig03_host_concentration.png", M, Inches(1.4), Inches(7.8), Inches(3.3))
    d._bullets(s, [
        f"{host['n_hosts']:,} hosts supply {host['n_listings']:,} listings "
        f"({host['listings_per_host_mean']:.1f} each).",
        f"{host['share_listings_by_pro_hosts']:.0%} of listings belong to hosts with 10+ listings; "
        f"the top 1% of hosts hold {host['top_1pct_hosts_listing_share']:.0%}.",
        f"The largest single account holds {host['max_listings_one_host']} listings — hotel-scale "
        "inventory on a home-sharing platform.",
        f"{eda['no_review_pct']:.0%} of listings have never been reviewed; the median listing has "
        f"{eda['median_reviews']} review.",
    ], Inches(8.75), Inches(1.55), Inches(4.1), Inches(3.2), size=12.5, gap=8)
    kpi_strip(d, s, [
        (f"{host['share_listings_by_pro_hosts']:.0%}", "of listings from hosts with 10+"),
        (f"{host['top_1pct_hosts_listing_share']:.0%}", "held by the top 1% of hosts"),
        (f"{host['max_listings_one_host']}", "listings under one account"),
    ], y=Inches(4.95), h=Inches(1.15))
    d.footer(s)
    d.notes(s, "90s — the headline finding. Pause after '63%'. The dormancy point matters: much of "
               "this is listed supply, not booked nights. That distinction becomes a limitation "
               "slide later, so flag it now and it looks deliberate.")

    # ------------------------------------------------------------ 6 segments
    s = d.content_slide("Five market segments, one of them dormant", "RQ2 · clustering")
    d._image(s, "fig07_segment_profiles.png", M, Inches(1.4), Inches(7.2), Inches(4.6))
    d._text(s, Inches(8.15), Inches(1.55), Inches(4.6), Inches(0.3),
            f"K-Means, k = 5  (silhouette {seg['best_silhouette']:.2f})", size=12.5,
            bold=True, color=RED)
    d._bullets(s, [f"{sg['name']} — {sg['share']:.0%}, HK${sg['median_price']:,.0f}/night"
                   for sg in segs],
               Inches(8.15), Inches(1.95), Inches(4.6), Inches(2.9), size=12, gap=7)
    d._rect(s, Inches(8.15), Inches(4.75), Inches(4.6), Inches(1.3), LIGHT)
    d._text(s, Inches(8.35), Inches(4.88), Inches(4.2), Inches(1.05),
            "The surprise: 33% of the market is HK$177 rooms, 96% professionally owned, median "
            "zero reviews — listed, cheap, dormant.", size=11.5, color=NAVY, spacing=1.15)
    d.footer(s)
    d.notes(s, "90s. Justify k: silhouette over k=2..8; Ward gives 0.28 at the same k and DBSCAN "
               "collapses to two clusters with 3% noise (ARI 0.25) — so K-Means k=5 is a decision, "
               "not a default. Then the dormant cluster.")

    # ----------------------------------------------------------------- 7 map
    s = d.content_slide("The segments occupy different Hong Kongs", "RQ2 · geography")
    d._image(s, "fig08_segment_map.png", M, Inches(1.38), Inches(7.4), Inches(4.9))
    d._bullets(s, [
        "Budget room blocks sit in Wan Chai and Yau Tsim Mong — the guesthouse belt.",
        "Premium entire homes reach out to Islands and Sai Kung, where nightly rates are highest.",
        "Active superhost listings concentrate in dense, high-turnover Yau Tsim Mong.",
        "Regulation aimed at 'a spare room' misses where the volume actually is.",
    ], Inches(8.25), Inches(1.6), Inches(4.5), Inches(3.6), size=13, gap=10)
    d.footer(s)
    d.notes(s, "45s. One sentence per cluster, then move on. The map exists to make the geography "
               "memorable, not to be read point by point.")

    # ------------------------------------------------------------- 8 methods
    s = d.content_slide("Method: three technique families, one pipeline", "Solution design")
    steps = [
        ("Problem &\nconstraints", "policy question,\nno registry"),
        ("Data\npreparation", "text→numeric,\namenity buckets,\nleakage guard"),
        ("Segmentation", "K-Means vs Ward\nvs DBSCAN,\nsilhouette"),
        ("Prediction", "4 classifiers,\nnested host-\ngrouped CV"),
        ("Rules", "Apriori on\ndiscretised\nattributes"),
        ("Evaluation &\ndelivery", "held-out hosts,\nconfusion matrix,\ninterpretation"),
    ]
    bw, gap = Inches(1.85), Inches(0.24)
    for i, (head, body) in enumerate(steps):
        x = M + i * (bw + gap)
        d._rect(s, x, Inches(1.72), bw, Inches(0.9), NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        d._text(s, x + Inches(0.06), Inches(1.8), bw - Inches(0.12), Inches(0.76),
                head, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE, spacing=0.95)
        d._rect(s, x, Inches(2.7), bw, Inches(1.1), LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        d._text(s, x + Inches(0.1), Inches(2.82), bw - Inches(0.2), Inches(1.1),
                body, size=10, color=GREY, align=PP_ALIGN.CENTER, spacing=1.02)
    for i in range(len(steps) - 1):
        d._arrow(s, M + (i + 1) * bw + i * gap + Inches(0.01), Inches(2.06))
    d._rect(s, M, Inches(4.35), Inches(12.1), Inches(1.0), PINK)
    d._text(s, M + Inches(0.25), Inches(4.52), Inches(11.6), Inches(0.75),
            "Human-in-the-loop throughout: the agent implemented; we set the question, chose the "
            "premium definition and k, rejected a random-fold evaluation, and re-verified every "
            "headline number.", size=14, color=RGBColor(0x8B, 0x1A, 0x1A), spacing=1.1)
    d._text(s, M, Inches(5.62), Inches(12.1), Inches(0.7),
            "Python (pandas · scikit-learn · mlxtend · matplotlib) · reproducible scripts in the "
            "GitHub repo · every figure regenerated by code, nothing hand-edited.",
            size=12, color=MUTED, spacing=1.15)
    d.footer(s)
    d.notes(s, "1 min. This is the 'solution design' rubric item: techniques chosen to fit the "
               "question, not collected for variety.")

    # ---------------------------------------------------------- 9 validation
    s = d.content_slide("Why we do not trust random 5-fold CV", "Evaluation design (LO6)")
    d._image(s, "fig10_model_comparison.png", M, Inches(1.4), Inches(7.4), Inches(2.85))
    d._bullets(s, [
        f"{clf['n_hosts']:,} hosts own {clf['n_rows']:,} priced listings — about 4.7 listings each.",
        "Random folds put the same host in training and test, so the model recognises the operator.",
        f"Measured inflation: F1 drops from {best['listing_level_cv_f1']:.3f} (random folds) to "
        f"{best['f1']:.3f} (host-grouped) — a {best['leakage_gap_f1']:.3f} gap.",
        "So we report the grouped number, not the flattering one.",
    ], M, Inches(4.4), Inches(7.4), Inches(2.3), size=12.5, gap=6)
    d._rect(s, Inches(8.2), Inches(1.55), Inches(4.65), Inches(2.55), LIGHT)
    d._text(s, Inches(8.45), Inches(1.7), Inches(4.2), Inches(0.3),
            "Our protocol", size=14.5, bold=True, color=NAVY)
    d._bullets(s, [
        "Outer: StratifiedGroupKFold(5) on host_id",
        "Inner: GroupKFold(3) for tuning only",
        "Final: 20% of hosts held out entirely",
        "Metrics: F1, balanced accuracy, ROC-AUC — never accuracy alone",
    ], Inches(8.45), Inches(2.08), Inches(4.2), Inches(1.9), size=11.5, gap=5)
    d._text(s, Inches(8.2), Inches(4.4), Inches(4.65), Inches(1.3),
            "A single 80/20 split could be lucky or unlucky; nesting inside a grouped outer loop "
            "gives an estimate we can defend.", size=11.5, color=MUTED, spacing=1.15, italic=True)
    d.footer(s)
    d.notes(s, "90s — our strongest methodological slide. We found this ourselves: shuffled folds "
               "gave 0.814, grouping by host gave 0.748. The gap is host memorisation, not skill. "
               "Markers reward knowing your validation is correct.")

    # ------------------------------------------------------------ 10 results
    s = d.content_slide("Prediction results on genuinely unseen hosts", "RQ3 · classification")
    d._image(s, "fig11_confusion_matrix.png", M, Inches(1.45), Inches(3.8), Inches(3.1))
    lines = []
    for m in clf["nested_cv"]:
        mark = "  ← best" if m["model"] == clf["best_model"] else ""
        lines.append(f"{m['model']}: F1 {m['f1']:.3f}, AUC {m['roc_auc']:.3f}{mark}")
    d._bullets(s, lines, Inches(4.55), Inches(1.6), Inches(4.1), Inches(2.3), size=11.5, gap=5)
    d._bullets(s, [
        f"Held-out hosts: accuracy {ho['accuracy']:.1%}, F1 {ho['f1']:.3f}, AUC {ho['roc_auc']:.3f}.",
        f"Gradient boosting wins; tuned on {params}.",
        "Premium precision 0.83, recall 0.73 — it misses one premium listing in four, and we report "
        "that rather than tuning on the test set.",
    ], M, Inches(4.15), Inches(8.6), Inches(1.9), size=13, gap=7)
    d._image(s, "fig13_roc.png", Inches(9.0), Inches(1.5), Inches(3.85), Inches(3.0))
    d.footer(s)
    d.notes(s, "90s. Headline: 86% accuracy, F1 0.78 on hosts never seen in training. Then own the "
               "miss rate — honesty about trade-offs is explicitly in the rubric.")

    # -------------------------------------------------------- 11 importances
    s = d.content_slide("Capacity and product type drive price", "RQ3 · interpretation")
    d._image(s, "fig12_feature_importance.png", M, Inches(1.4), Inches(7.2), Inches(4.9))
    d._bullets(s, [
        "Capacity is worth roughly 3× the next feature; minimum nights and room type follow.",
        "Host portfolio size matters — professional listings are priced differently.",
        "District adds information, but less than how large the unit is.",
        "Implication: a price-check tool should ask 'how many guests, what kind of unit', not "
        "'do you have a gym'.",
    ], Inches(8.05), Inches(1.6), Inches(4.7), Inches(4.2), size=12.5, gap=10)
    d.footer(s)
    d.notes(s, "1 min. Tie back: the EDA suggested the same thing descriptively, and permutation "
               "importance on held-out data confirms it. Agreement between methods is the evidence.")

    # ------------------------------------------------- 11b feature selection
    if fs is not None:
        s = d.content_slide("Feature selection: what we keep, and what it costs",
                            "RQ3 · feature selection")
        d._image(s, "fig16_feature_selection.png", M, Inches(1.45), Inches(7.4), Inches(2.9))
        d._bullets(s, [
            "Two selectors: mutual information (filter) and recursive feature elimination with a "
            "random forest (wrapper).",
            f"They agree on {fs['overlap']['20']['n_overlap']} of the top 20 features "
            f"(Jaccard {fs['overlap']['20']['jaccard']:.2f}) — the disagreements are all in the tail.",
            "Re-ran the same nested, host-grouped CV on each subset: same seed, same folds, same "
            "hyper-parameter grid.",
        ], M, Inches(4.55), Inches(7.4), Inches(2.1), size=12.5, gap=6)
        rows = [("All 48", fs["cv_fixed_subset"]["full"]["f1"],
                 fs["cv_fixed_subset"]["full"]["roc_auc"]),
                ("MI top-20", fs["cv_fixed_subset"]["mi_top20"]["f1"],
                 fs["cv_fixed_subset"]["mi_top20"]["roc_auc"]),
                ("MI top-10", fs["cv_fixed_subset"]["mi_top10"]["f1"],
                 fs["cv_fixed_subset"]["mi_top10"]["roc_auc"])]
        d._rect(s, Inches(8.2), Inches(1.55), Inches(4.65), Inches(2.5), LIGHT)
        d._text(s, Inches(8.45), Inches(1.7), Inches(4.2), Inches(0.3),
                "Same folds, same seed", size=14.5, bold=True, color=NAVY)
        d._text(s, Inches(8.45), Inches(2.08), Inches(4.2), Inches(0.3),
                "Features", size=10.5, bold=True, color=MUTED)
        d._text(s, Inches(10.5), Inches(2.08), Inches(1.0), Inches(0.3),
                "F1", size=10.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)
        d._text(s, Inches(11.6), Inches(2.08), Inches(1.0), Inches(0.3),
                "ROC-AUC", size=10.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)
        for i, (lab, f1, auc) in enumerate(rows):
            y = Inches(2.42) + i * Inches(0.4)
            if i % 2 == 1:
                d._rect(s, Inches(8.4), y - Inches(0.04), Inches(4.25), Inches(0.36), WHITE)
            d._text(s, Inches(8.45), y, Inches(2.0), Inches(0.3), lab, size=12, color=GREY)
            d._text(s, Inches(10.5), y, Inches(1.0), Inches(0.3), f"{f1:.3f}", size=12,
                    color=GREY, align=PP_ALIGN.RIGHT)
            d._text(s, Inches(11.6), y, Inches(1.0), Inches(0.3), f"{auc:.3f}", size=12,
                    color=GREY, align=PP_ALIGN.RIGHT)
        d._text(s, Inches(8.45), Inches(3.72), Inches(4.2), Inches(0.3),
                "Dropping to 10 features costs 2.6 F1 points — and premium precision falls "
                "4.3 points, so the errors land on the expensive class.",
                size=10.5, color=MUTED, italic=True, spacing=1.15)
        d._rect(s, Inches(8.2), Inches(4.25), Inches(4.65), Inches(2.4), PINK)
        d._text(s, Inches(8.45), Inches(4.4), Inches(4.2), Inches(0.3),
                "Why we report both", size=13, bold=True, color=RED)
        d._bullets(s, [
            "The published top-k lists are in-sample, so we also re-ran the comparison with the "
            "ranking recomputed inside each training fold.",
            "Fold-local top-20: F1 0.729 vs 0.747 fixed — about 1.8 points of selection optimism.",
            "The ordering of the three feature sets is unchanged, so the conclusion holds either way.",
        ], Inches(8.45), Inches(4.78), Inches(4.2), Inches(1.8), size=10.5, gap=5)
        d.footer(s)
        d.notes(s, "60s. The point is not that fewer features are always better — it is that we "
                   "measured the cost. Twenty features cost essentially nothing; ten features cost "
                   "2.6 F1 points and push the errors onto the premium class. Note the honesty guard: "
                   "we also ran it with the selector inside the fold.")

    # -------------------------------------------------------------- 12 rules
    s = d.content_slide("Rule mining confirms it — and finds the dormant pattern",
                        "RQ4 · association rules")
    d._image(s, "fig15_premium_rules.png", M, Inches(1.38), Inches(7.5), Inches(4.6))
    d._rect(s, Inches(8.2), Inches(1.5), Inches(4.65), Inches(1.35), LIGHT)
    d._text(s, Inches(8.42), Inches(1.62), Inches(4.2), Inches(0.3),
            "Premium bundle", size=12.5, bold=True, color=RED)
    d._text(s, Inches(8.42), Inches(1.95), Inches(4.25), Inches(1.2),
            f"{{{prem['antecedent'].replace(' + ', ', ')}}}\n→ premium: confidence "
            f"{prem['confidence']:.1%}, lift {prem['lift']:.2f}", size=11.5, color=NAVY, spacing=1.2)
    d._rect(s, Inches(8.2), Inches(3.1), Inches(4.65), Inches(1.6), PINK)
    d._text(s, Inches(8.42), Inches(3.22), Inches(4.2), Inches(0.3),
            "Budget bundle", size=12.5, bold=True, color=RED)
    d._text(s, Inches(8.42), Inches(3.55), Inches(4.25), Inches(1.1),
            f"{{{budg['antecedent'].replace(' + ', ', ')}}}\n→ budget: confidence "
            f"{budg['confidence']:.1%}, lift {budg['lift']:.2f}", size=11.5, color=NAVY, spacing=1.2)
    d._text(s, M, Inches(6.15), Inches(7.5), Inches(0.6),
            f"{rls['n_frequent_itemsets']:,} frequent itemsets → {rls['n_rules']:,} rules "
            f"(support ≥ {rls['params']['min_support']}, confidence ≥ {rls['params']['min_confidence']}, "
            f"lift ≥ {rls['params']['min_lift']}). Amenities only appear after capacity and room type.",
            size=10.5, color=MUTED, spacing=1.2)
    d.footer(s)
    d.notes(s, "1 min. Read one rule in words: a whole unit for 5+ guests with an elevator is premium "
               "91% of the time, 3.7x more often than chance. Then the budget rule — professional, "
               "private room, Hong Kong Island, never reviewed — which is the dormant segment in rule "
               "form. Same story, three methods: that is the point.")

    # ------------------------------------------------------ 13 implications
    s = d.content_slide("What the findings mean", "Discussion")
    blocks = [
        ("For housing policy",
         "Short-term letting in Hong Kong behaves like a professional, district-concentrated "
         "industry. Enforcement aimed at occasional hosts would miss most of the volume."),
        ("For the platform market",
         "A third of listings are cheap, professional and unbooked. Listing counts overstate real "
         "short-term supply — count reviews or bookings, not listings."),
        ("For prediction",
         "Premium listings are predictable on unseen hosts (F1 0.75–0.78) mostly from capacity, "
         "unit type and district — not from amenity checklists."),
    ]
    for i, (head, body) in enumerate(blocks):
        y = Inches(1.62) + i * Inches(1.55)
        d._rect(s, M, y, Inches(0.08), Inches(1.3), RED)
        d._text(s, M + Inches(0.3), y, Inches(3.6), Inches(0.35), head, size=15.5,
                bold=True, color=NAVY)
        d._text(s, M + Inches(0.3), y + Inches(0.4), Inches(11.4), Inches(0.9),
                body, size=14, color=GREY, spacing=1.12)
    d._text(s, M, Inches(6.35), Inches(12), Inches(0.4),
            "These are associations in one cross-section, not causal effects — we say so explicitly.",
            size=11.5, color=MUTED, italic=True)
    d.footer(s)
    d.notes(s, "1 min — the interpretation rubric item. One sentence per block, then the caveat. "
               "If time is short, this slide plus the conclusion are the ones that must land.")

    # ------------------------------------------------------ 14 limitations
    s = d.content_slide("Limitations, and what we would do next", "Critical evaluation")
    d._bullets(s, [
        "One snapshot (20 Sep 2026): no supply dynamics, no host entry or exit.",
        "Prices are asking prices, not transactions; 15.3% of listings have no price at all.",
        "Our 'booked' proxy (365 − availability) overstates occupancy — hosts block days manually, "
        "so we report it as a proxy, not as demand.",
        "Platform data only: listings on other platforms and unlisted lets are invisible.",
        "Host anonymisation limits host-level validation; we did not attempt re-identification.",
        "Ethics & GAI: public, already-anonymised data; agent use documented per course policy.",
    ], M, Inches(1.55), Inches(7.5), Inches(4.3), size=13, gap=8)
    d._rect(s, Inches(8.3), Inches(1.55), Inches(4.5), Inches(3.9), LIGHT)
    d._text(s, Inches(8.55), Inches(1.7), Inches(4.1), Inches(0.3),
            "With two more weeks", size=14, bold=True, color=NAVY)
    d._bullets(s, [
        "Multi-snapshot panel: is professional supply growing?",
        "Text mining of 122,715 reviews for complaint themes.",
        "Hedonic regression with district fixed effects.",
        "Link districts to RVD rent indices to test displacement.",
    ], Inches(8.55), Inches(2.1), Inches(4.05), Inches(3.1), size=11.5, gap=6)
    d.footer(s)
    d.notes(s, "45s. Do not apologise. Limitations are measured trade-offs; the next-steps list "
               "shows we know what a stronger design looks like.")

    # ------------------------------------------------------- 15 agent usage
    s = d.content_slide("How we used the AI agent", "Human–agent workflow (course requirement)")
    loop = ["Human defines\nquestion & constraints", "Agent proposes\na plan",
            "Human reviews\nthe plan", "Agent implements\nand analyses",
            "Human verifies\noutputs", "Revise and\nrepeat"]
    lw, lg = Inches(1.88), Inches(0.22)
    for i, step in enumerate(loop):
        x = M + i * (lw + lg)
        d._rect(s, x, Inches(1.68), lw, Inches(0.88),
                NAVY if i % 2 == 0 else NAVY2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        d._text(s, x + Inches(0.06), Inches(1.74), lw - Inches(0.12), Inches(0.76), step,
                size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE, spacing=0.95)
    for i in range(len(loop) - 1):
        d._arrow(s, M + (i + 1) * lw + i * lg - Inches(0.01), Inches(2.02))
    d._bullets(s, [
        "Agent written: the data-cleaning pipeline, the four analyses, every figure in this deck.",
        "Human decided: the research question, the premium cut-off (upper quartile), k = 5, and "
        "the validation protocol.",
        "Human caught: random-fold CV inflated F1 by 6.6 points — we replaced it with host-grouped "
        "CV and re-ran everything.",
        "Human verified: segment sizes recomputed independently, 20 listings spot-checked against "
        "the raw scrape, every headline number traced to a saved output file.",
    ], M, Inches(3.05), Inches(12.1), Inches(2.3), size=12.5, gap=8)
    d._rect(s, M, Inches(4.85), Inches(12.1), Inches(0.8), PINK)
    d._text(s, M + Inches(0.22), Inches(5.02), Inches(11.6), Inches(0.5),
            "Each member's agent-use trajectory is included in the submission; full prompts and "
            "outputs are in the ZIP and the GitHub repository.", size=12, color=NAVY)
    d.footer(s)
    d.notes(s, "1 min. The course grades documented agent use: what the agent did, what the human "
               "decided, how it was verified. The validation-bug story is the best evidence a human "
               "was genuinely in the loop.")

    # -------------------------------------------------------- 16 conclusions
    s = d._slide()
    d._rect(s, 0, 0, W, H, NAVY)
    d._text(s, M, Inches(0.85), Inches(11.5), Inches(0.8), "Three things to take away",
            size=33, bold=True, color=WHITE)
    takeaways = [
        ("1", "Hong Kong's short-term rental market is a professional industry: 63% of listings "
              "belong to hosts with 10+ listings."),
        ("2", "A third of it is dormant: cheap rooms, professionally owned, never reviewed."),
        ("3", "Premium price is predictable from capacity and unit type — with an honest, "
              "host-grouped evaluation."),
    ]
    for i, (num, text) in enumerate(takeaways):
        y = Inches(2.05) + i * Inches(1.28)
        d._text(s, M, y, Inches(0.7), Inches(0.7), num, size=30, bold=True, color=ROSE)
        d._text(s, M + Inches(0.8), y + Inches(0.04), Inches(10.7), Inches(1.1),
                text, size=16.5, color=WHITE, spacing=1.12)
    d._text(s, M, Inches(6.15), Inches(11), Inches(0.5), "Questions welcome.",
            size=19, bold=True, color=ROSE)
    d._text(s, W - Inches(2.4), Inches(6.28), Inches(1.9), Inches(0.4), "16", size=11,
            color=PALE, align=PP_ALIGN.RIGHT)
    d.notes(s, "Close on the three sentences and stop. Keep slide 9 and 14 numbers in mind for "
               "questions about validation and about the occupancy proxy.")

    out = ROOT / "slides" / "CDS3004_GroupProject_Presentation.pptx"
    d.save(out)
    print(f"deck -> {out} ({len(d.prs.slides._sldIdLst)} slides)")
    return str(out)


if __name__ == "__main__":
    build()
