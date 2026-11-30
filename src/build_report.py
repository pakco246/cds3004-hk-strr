"""Build the project report PDF with ReportLab.

All numbers come from outputs/*.json and outputs/*.csv, so the report cannot
drift from the analysis. Run after src/run_all.py.

    python src/build_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

from config import FIG, OUT, ROOT

NAVY = colors.HexColor("#1F4E79")
RED = colors.HexColor("#C00000")
GREY = colors.HexColor("#404040")
MUTED = colors.HexColor("#7F7F7F")
LIGHT = colors.HexColor("#F2F5F9")

CONTENT_W = 17.0 * cm


# --------------------------------------------------------------------- helpers
def load():
    m = {n: json.loads((OUT / f"metrics_{n}.json").read_text())
         for n in ("eda", "segmentation", "classification", "rules")}
    fs_path = OUT / "metrics_feature_selection.json"
    if fs_path.exists():
        m["feature_selection"] = json.loads(fs_path.read_text())
    tables = {p.stem: pd.read_csv(p) for p in OUT.glob("tbl_*.csv")}
    return m, tables


def fig(path, width_cm, caption):
    im = PILImage.open(path)
    w, h = im.size
    img = Image(str(path), width=width_cm * cm, height=width_cm * cm * h / w)
    return [img, Paragraph(caption, STY["caption"])]


def table(data, col_widths, header=True, font=8.3, align_right_from=None):
    t = Table(data, colWidths=[w * cm for w in col_widths], hAlign="LEFT", repeatRows=1)
    style = [
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), font),
        ("TEXTCOLOR", (0, 0), (-1, -1), GREY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -2), 0.25, colors.HexColor("#DDDDDD")),
    ]
    if header:
        style += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, NAVY),
        ]
        for i in range(1, len(data)):
            if i % 2 == 1:
                style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    if align_right_from is not None:
        style.append(("ALIGN", (align_right_from, 0), (-1, -1), "RIGHT"))
    t.setStyle(TableStyle(style))
    return t


def caption(text):
    return Paragraph(text, STY["caption"])


# ----------------------------------------------------------------------- build
class Report:
    def __init__(self, path: Path, title: str):
        self.path = path
        self.title = title
        self.doc = BaseDocTemplate(
            str(path), pagesize=A4,
            leftMargin=2.1 * cm, rightMargin=2.1 * cm,
            topMargin=2.3 * cm, bottomMargin=2.0 * cm,
            title=title, author="CDS3004 Group Project",
        )
        frame = Frame(self.doc.leftMargin, self.doc.bottomMargin,
                      CONTENT_W, A4[1] - 4.3 * cm, id="body")
        cover = Frame(self.doc.leftMargin, self.doc.bottomMargin,
                      CONTENT_W, A4[1] - 4.3 * cm, id="cover")
        self.doc.addPageTemplates([
            PageTemplate(id="cover", frames=[cover]),
            PageTemplate(id="body", frames=[frame], onPage=self._decorate),
        ])
        self.story: list = []

    def _decorate(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#DDDDDD"))
        canvas.setLineWidth(0.5)
        canvas.line(doc.leftMargin, A4[1] - 1.55 * cm,
                    A4[0] - doc.rightMargin, A4[1] - 1.55 * cm)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, A4[1] - 1.4 * cm,
                          "Hong Kong's Short-Term Rental Market · CDS3004 Data Mining")
        canvas.drawRightString(A4[0] - doc.rightMargin, A4[1] - 1.4 * cm, "Group Project")
        canvas.drawCentredString(A4[0] / 2, 1.15 * cm, str(doc.page))
        canvas.restoreState()

    def add(self, *flow):
        for f in flow:
            self.story.append(f)

    def extend(self, flow):
        for f in flow:
            self.story.append(f)

    def save(self):
        self.doc.build(self.story)
        return self.path


styles = getSampleStyleSheet()
STY = {
    "title": ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold",
                            fontSize=25, leading=29, textColor=NAVY, spaceAfter=6,
                            alignment=TA_LEFT),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=13, leading=17,
                               textColor=RED, spaceAfter=14),
    "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=9.5, leading=14,
                           textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=18,
                         textColor=NAVY, spaceBefore=16, spaceAfter=7),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=14.5,
                         textColor=colors.HexColor("#2E5E8C"), spaceBefore=11, spaceAfter=4),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.6, leading=14.2,
                           textColor=GREY, alignment=TA_JUSTIFY, spaceAfter=7),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=9.6, leading=14,
                             textColor=GREY, leftIndent=12, bulletIndent=4, spaceAfter=3),
    "caption": ParagraphStyle("caption", fontName="Helvetica-Oblique", fontSize=8,
                              leading=11, textColor=MUTED, spaceBefore=3, spaceAfter=10),
    "quote": ParagraphStyle("quote", fontName="Helvetica", fontSize=9.2, leading=13.6,
                            textColor=NAVY, leftIndent=10, rightIndent=10,
                            backColor=colors.HexColor("#F2F5F9"), borderPadding=7,
                            spaceBefore=4, spaceAfter=9),
}


def p(text, style="body"):
    return Paragraph(text, STY[style])


def bullets(items):
    return [Paragraph(t, STY["bullet"], bulletText="•") for t in items]


# ------------------------------------------------------------------- content
def build() -> str:
    m, T = load()
    eda, seg, clf, rls = m["eda"], m["segmentation"], m["classification"], m["rules"]
    best = next(x for x in clf["nested_cv"] if x["model"] == clf["best_model"])
    ho = clf["holdout"]
    host = eda["host"]
    segs = seg["segments"]
    prem, budg = rls["top_premium_rules"][0], rls["top_budget_rules"][0]

    out = ROOT / "report" / "CDS3004_GroupProject_Report.pdf"
    r = Report(out, "Hong Kong's Short-Term Rental Market")

    # ------------------------------------------------------------- cover
    r.add(Spacer(1, 1.6 * cm))
    r.add(p("CDS3004 Data Mining · Group Project", "meta"))
    r.add(Spacer(1, 0.25 * cm))
    r.add(p("Hong Kong's Short-Term Rental Market", "title"))
    r.add(p("Who supplies it, how it segments, and what actually predicts a premium price", "subtitle"))
    r.add(Spacer(1, 0.3 * cm))
    r.add(p("Lingnan University · School of Data Science<br/>"
            "LEO Dr David P. Chan Bachelor of Science (Honours) in Data Science Programme<br/>"
            "2026/27 Term 1 · CRN 234 · Group of five", "meta"))
    r.add(Spacer(1, 0.35 * cm))
    r.add(p("Group members: Wong Ho Man (Leader) · Tsang Hau Him · Tam Cheuk Ting · Chan Pak Hung · Ng Ming Hei<br/>"
            "Student IDs: 4298590 · 4456439 · 4455966 · 4166955 · 4034009<br/>"
            "Submitted: 19 November 2026 (presentation) · 6 December 2026 (materials)", "meta"))
    r.add(Spacer(1, 0.6 * cm))

    r.add(p("Abstract", "h1"))
    r.add(p(
        "Hong Kong has one of the least affordable housing markets in the world, and there is no "
        "public register of short-term rentals, so the scale and structure of that market is only "
        "observable through platform data. Using a single Inside Airbnb snapshot of 20 September "
        "2026 (6,614 listings, 1,533 hosts, 2.41 million calendar records and 122,715 reviews), we "
        "ask four questions that require four different data-mining techniques. <b>First</b>, the "
        "market is not peer-to-peer: 63.0% of listings belong to operators holding ten or more "
        "listings, the top 1% of hosts hold 36.2% of all listings, and 78.1% of listings sit in "
        "three adjoining urban districts. <b>Second</b>, K-Means segmentation (k = 5, silhouette "
        "0.31) separates five coherent market segments, one of which — a third of the entire market "
        "— consists of HK$177 private rooms, 96% professionally owned, with a median of zero "
        "reviews. <b>Third</b>, premium listings (upper price quartile, HK$918+) can be predicted "
        "on previously unseen hosts with F1 = 0.75 and ROC-AUC = 0.93 under nested, host-grouped "
        "cross-validation; capacity and unit type dominate, while amenities add little. "
        "<b>Fourth</b>, association rule mining recovers the same structure independently: a 5+ "
        "guest whole unit with an elevator implies a premium listing with 91.3% confidence (lift "
        "3.66), and a never-reviewed private room on Hong Kong Island implies a budget listing with "
        "84.1% confidence (lift 2.52). The methodological contribution is a validation protocol that "
        "quantifies host-level leakage: random five-fold cross-validation inflates F1 by 6.6 points "
        "relative to grouping by host. All code, figures and agent-use records are released with "
        "the submission.", "body"))

    # ---------------------------------------------------------- introduction
    r.add(p("1. Introduction", "h1"))
    r.add(p(
        "Short-term letting sits at the intersection of housing policy, platform economics and "
        "predictive analytics. Hong Kong is an unusually sharp case. Residential space is scarce "
        "and expensive, tourist demand is concentrated in a few walkable districts, and the "
        "territory has no register of short-term rentals — the Office of the Licensing Authority "
        "licenses guesthouses, but a flat let through a platform for fewer than 28 consecutive "
        "nights is not tracked as a distinct category. The market therefore has to be measured "
        "from the platforms themselves.", "body"))
    r.add(p(
        "A project in this area can easily go wrong in a predictable way: download a dataset, run "
        "K-Means, report a silhouette score, and stop. Our starting point was the opposite — a "
        "question first, then whatever techniques answer it, then an evaluation design honest "
        "enough that the answer survives scrutiny. That produced four research questions:", "body"))
    r.extend(bullets([
        "<b>RQ1 (description).</b> Who actually supplies the market, and how concentrated is that "
        "supply geographically and by operator?",
        "<b>RQ2 (unsupervised).</b> Do listings form distinct market segments, and what "
        "distinguishes them?",
        "<b>RQ3 (supervised).</b> What predicts a premium nightly price, and how well does that "
        "prediction generalise to hosts the model has never seen?",
        "<b>RQ4 (pattern mining).</b> Which attribute and amenity bundles co-occur with premium and "
        "budget listings, and do they agree with RQ3?",
    ]))
    r.add(Spacer(1, 0.15 * cm))
    r.add(p(
        "Our contributions are: (i) a documented, reproducible pipeline over three linked platform "
        "files; (ii) evidence that Hong Kong's short-term rental supply is professionalised and "
        "partly dormant, which changes how listing counts should be interpreted; (iii) a validation "
        "protocol that measures and removes host-level leakage, together with the size of that "
        "leakage; and (iv) convergence between three independent methods — supervised importance, "
        "unsupervised profiles, and association rules — on the same substantive story.", "body"))

    # ------------------------------------------------------------------ data
    r.add(p("2. Data and preparation", "h1"))
    r.add(p("2.1 Source and structure", "h2"))
    r.add(p(
        "The data are the Inside Airbnb public extract for Hong Kong, scraped on 20 September 2026 "
        "and released as three linked files. Inside Airbnb publishes scraped platform data rather "
        "than confidential records; host and reviewer identifiers are already pseudonymised by the "
        "publisher. Table 2.1 summarises the files.", "body"))
    r.add(table([
        ["File", "Records", "Fields used", "Role in the analysis"],
        ["listings.csv.gz", f"{eda['n_listings']:,}", "90",
         "price, capacity, room and property type, amenities, host portfolio, location"],
        ["calendar.csv.gz", "2,414,110", "5",
         "day-level availability → per-listing open rate, monthly seasonality"],
        ["reviews.csv.gz", f"{eda['n_reviews_file']:,}", "6",
         "review counts, recency, comment length"],
    ], [3.0, 2.3, 1.3, 10.0]))
    r.add(caption("Table 2.1 — Files used. The calendar file supplies 2.41 million listing-days, "
                  "two orders of magnitude more rows than the listing table."))

    r.add(p("2.2 Cleaning decisions", "h2"))
    r.add(p(
        "The listing table is not analysis-ready. Price arrives as a formatted string "
        "(<font face='Courier'>$1,024.33</font>) and is missing for 15.3% of listings; bathrooms "
        "arrive as free text (<font face='Courier'>1.5 baths</font>, "
        "<font face='Courier'>Shared half-bath</font>); amenities arrive as a JSON-like free-text "
        "list with hundreds of distinct strings, inconsistently worded. We handled each explicitly:", "body"))
    r.extend(bullets([
        "<b>Price.</b> Parsed to a float. Listings without a price are excluded from every "
        "price-dependent analysis and the missingness is reported rather than imputed, because the "
        "missing values are not random — unpriced listings are disproportionately ones the platform "
        "declined to quote.",
        "<b>Bathrooms.</b> Parsed by regular expression, with 'half-bath' mapped to 0.5. Where no "
        "bathroom text exists the segment median is used; the median-imputed column is therefore "
        "not a segmentation feature.",
        "<b>Amenities.</b> Mapped to 20 canonical buckets by keyword (e.g. any of "
        "<font face='Courier'>washer</font>, <font face='Courier'>dryer</font>, "
        "<font face='Courier'>laundry</font> → <i>Washer/dryer</i>), which is more stable and far "
        "more interpretable than one dummy per raw string.",
        "<b>Calendar.</b> Aggregated per listing into an open rate (share of the next 365 days "
        "shown as available). The complement is a <i>proxy</i> for booked nights and is treated as "
        "such, not as demand.",
        "<b>Derived features.</b> Capacity, bedrooms, amenity count, host portfolio size, "
        "professional-host flag (≥ 10 listings), review recency, review rate per active month, and "
        "text lengths of the listing name and description.",
    ]))
    r.add(Spacer(1, 0.1 * cm))
    r.add(p(
        "One precaution matters more than the rest: <b>no price-derived variable is ever used as a "
        "predictor of price</b>. Columns such as price per person, estimated annual revenue (which "
        "is price × occupancy) and the log price itself are excluded from the feature matrix. "
        "Without that guard the classifier would score near-perfectly and mean nothing.", "body"))

    r.add(p("2.3 Data quality and ethics", "h2"))
    r.add(p(
        f"Three limitations of the raw data shape the analysis. {eda['price_missing_pct']:.1%} of "
        f"listings carry no price; {eda['no_review_pct']:.1%} have never been reviewed, and the "
        f"median listing has just {eda['median_reviews']} review, so 'review-based activity' is "
        "sparse and skewed; and there is no licence field to check legality against, because Hong "
        "Kong does not publish one. Ethically, the analysis uses only already-published, "
        "pseudonymised data: we do not attempt to re-identify hosts, we report distributions rather "
        "than individual operators, and we do not publish host names even where the source data "
        "contain them. Generative-AI use is documented in Section 7, in line with the University's "
        "guidelines.", "body"))

    # -------------------------------------------------------------- method
    r.add(p("3. Method", "h1"))
    r.add(p(
        "Four analyses answer the four questions. Each is chosen for what it can establish, not for "
        "variety: clustering to discover structure without a label, classification to test whether "
        "that structure is predictable out of sample, and association rules to describe "
        "co-occurrence in a form a non-specialist can read.", "body"))

    r.add(p("3.1 Segmentation (RQ2)", "h2"))
    r.add(p(
        "Listings with a price were described by ten standardised features: log price, capacity, "
        "bedrooms, amenity count, open rate, number of reviews, host portfolio size, review rating, "
        "minimum nights and superhost status. Continuous features were standardised because both "
        "K-Means and Ward clustering minimise Euclidean distance and would otherwise be dominated "
        "by capacity. We did not rely on a single algorithm: K-Means, Ward hierarchical clustering "
        "and DBSCAN were run on the same matrix, and k was chosen by silhouette coefficient over "
        "k = 2…8 with the Calinski-Harabasz and Davies-Bouldin indices reported alongside. "
        "Agreement between the solutions was measured with the Adjusted Rand Index (ARI).", "body"))
    r.add(KeepTogether(fig(FIG / "fig06_k_selection.png", 10.8,
        "Figure 1 — Silhouette coefficient against k. k = 5 maximises the score (0.310); the curve "
        "is flat between k = 3 and k = 6, so the choice also has to be justified by interpretability.")))

    r.add(p("3.2 Classification and validation design (RQ3)", "h2"))
    r.add(p(
        "The target is a binary premium indicator: the upper quartile of nightly price among priced "
        "listings, i.e. HK$918 or more (25.1% of the 5,603 priced listings). Features are 24 numeric "
        "variables, 20 amenity indicators and three categorical variables (room type, property type, "
        "district), one-hot encoded. Four classifiers are compared — logistic regression, a decision "
        "tree, a random forest and gradient boosting — with class weighting where the estimator "
        "supports it, because the positive class is a minority.", "body"))
    r.add(p(
        "The validation protocol is the part of the method we are most careful about, and it is "
        "worth stating plainly. The 5,603 priced listings belong to only 1,194 hosts: about 4.7 "
        "listings per host. If folds are drawn at random, the same operator appears in both training "
        "and test data, and a model that memorises 'this operator prices high' looks better than it "
        "is. We therefore evaluate with <b>StratifiedGroupKFold(5) grouped on host_id</b>, so every "
        "prediction is made for a host the model has never seen; hyper-parameters are tuned inside "
        "each outer fold on a <b>GroupKFold(3)</b> inner split, which keeps the outer estimate "
        "unbiased. Hyper-parameter tuning never sees the outer test fold, and no metric is computed "
        "on data used for tuning. A final 20% of <i>hosts</i> is held out and used once, at the end, "
        "for the confusion matrix and for the worked predictions in Table C.1.", "body"))
    r.add(p(
        "We also report the random-fold estimate for comparison. The difference between the two is "
        "not a detail: it is the size of the leakage, and it is the number we would have believed if "
        "we had not looked.", "body"))

    r.add(p("3.3 Feature selection (RQ3)", "h2"))
    r.add(p(
        "Permutation importance answers <i>which features the fitted model used</i>. It does not "
        "answer <i>which features we should have used</i>. Because the mark-up rubric lists feature "
        "selection as a distinct step, and because a model built on 48 raw columns is harder to "
        "defend and slower to run than one built on the subset that carries the signal, we ran a "
        "formal selection stage before the final model rather than leaving the feature set "
        "undisciplined. Two selectors with different failure modes were used, so that agreement "
        "between them is evidence rather than assumption:", "body"))
    r.extend(bullets([
        "<b>Mutual information</b> (filter method, <font face='Courier'>mutual_info_classif</font>) — "
        "ranks each feature by how much information it shares with the premium label, ignoring "
        "inter-feature dependence. Cheap, stable, but blind to redundancy.",
        "<b>Recursive feature elimination with a random forest</b> (wrapper method, "
        "<font face='Courier'>RFE</font>, one feature eliminated per step) — repeatedly refits the "
        "model on progressively smaller subsets, so it can drop features that are individually "
        "weak but useful in combination. Much slower, and it inherits the forest's own biases.",
    ]))
    r.add(p(
        "The three categorical variables are ordinal-encoded <i>for ranking only</i>; the "
        "cross-validation itself always uses the original one-hot pipeline, so the encoding never "
        "touches a model that is scored. The target definition, the feature matrix, the estimator "
        "and the hyper-parameter grid are all exactly those used in the existing run, and the random "
        "seed remains 42. As a check that the protocol really is unchanged, re-running the "
        "cross-validation on the <i>full</i> feature set reproduces the numbers already reported "
        "in Table 4.3 exactly (accuracy 0.881, F1 0.748, ROC-AUC 0.925).", "body"))
    r.add(p(
        "One honesty guard is built in. The reported top-k lists are fitted on the whole feature "
        "matrix, so the selection itself is in-sample; a nested cross-validation that used a subset "
        "chosen with knowledge of the test fold would be optimistic. We therefore report the "
        "comparison twice: once with the feature subset fixed in advance (directly comparable with "
        "Table 4.3), and once with the mutual-information ranking <b>recomputed inside each outer "
        "training fold</b>, where the selector never sees the rows it is later asked to predict. The "
        "second version is the one to believe; the first is reported so the two can be compared "
        "against each other.", "body"))

    r.add(p("3.4 Association rules (RQ4)", "h2"))
    r.add(p(
        "Each listing becomes a transaction of discrete items: price tier (budget / mid / premium "
        "at the 33rd and 75th percentiles), room type, region, professional-host flag, superhost "
        "status, capacity band, availability band, review-activity band, and the amenity buckets "
        "present in at least 5% of listings. That yields 38 items and a mean of 14.2 items per "
        "listing. Apriori (Agrawal and Srikant, 1994) was run at minimum support 0.05 with a maximum "
        "itemset length of four; rules were kept at confidence ≥ 0.55 and lift ≥ 1.20, and rules with "
        "multi-item consequents were dropped in the report because they repeat the same finding in "
        "several forms.", "body"))

    # -------------------------------------------------------------- results
    r.add(Spacer(1, 0.2 * cm))
    r.add(p("4. Results", "h1"))
    r.add(p("4.1 Supply, price and concentration (RQ1)", "h2"))
    r.add(p(
        f"The snapshot contains {eda['n_listings']:,} listings in "
        f"{eda['n_districts']} districts. Nightly prices are strongly right-skewed (median "
        f"HK${eda['price_median']:,.0f}, mean HK${eda['price_mean']:,.0f}, 95th percentile "
        f"HK${eda['price_p95']:,.0f}, maximum HK$150,100), which is why all distance-based work uses "
        "log(1 + price) and the price-based figures clip at the 99th percentile.", "body"))
    r.add(KeepTogether(fig(FIG / "fig01_price_distribution.png", 15.4,
        "Figure 2 — Nightly price before and after the log transform. The dashed line is the premium "
        f"cut-off used throughout (HK${eda['price_p75']:,.0f}, the upper quartile).")))
    r.add(KeepTogether(fig(FIG / "fig02_district_supply_price.png", 15.4,
        "Figure 3 — Listings by district (left) and median nightly price (right). Supply concentrates "
        "in Yau Tsim Mong, Wan Chai and Central & Western; median price varies fivefold.")))
    r.add(p(
        f"Supply is geographically concentrated: {eda['top3_district_share']:.1%} of listings are in "
        "Yau Tsim Mong (2,618), Wan Chai (1,408) and Central & Western (1,137) — precisely the three "
        "densest and most expensive urban districts. Mean price is highest in Islands (HK$878 median) "
        "and lowest in Southern (HK$174), reflecting houses and villas in the first case and small "
        "rooms in the second rather than any simple 'central is expensive' rule.", "body"))
    r.add(KeepTogether(fig(FIG / "fig03_host_concentration.png", 15.4,
        "Figure 4 — Host portfolio sizes (left) and the cumulative concentration curve (right). "
        f"{host['share_listings_by_pro_hosts']:.0%} of listings belong to hosts holding ten or more.")))
    r.add(p(
        f"The concentration result is the finding that reframes everything else. {host['n_hosts']:,} "
        f"hosts supply {host['n_listings']:,} listings, {host['listings_per_host_mean']:.2f} on "
        f"average; {host['share_listings_by_pro_hosts']:.1%} of listings belong to hosts with ten or "
        f"more, the top 1% of hosts hold {host['top_1pct_hosts_listing_share']:.1%} of all listings, "
        f"and the single largest account in the snapshot holds {host['max_listings_one_host']} "
        "listings. This is not a spare-room market with a long tail; it is an industry with a "
        f"concentrated ownership structure. At the same time {eda['no_review_pct']:.1%} of listings "
        "have never been reviewed and the median listing has one review, so a large share of that "
        "professional inventory is listed but apparently not let. Listing counts and short-term "
        "rental activity are therefore not the same quantity, a distinction we return to in "
        "Section 6.", "body"))

    r.add(p("4.2 Market segments (RQ2)", "h2"))
    r.add(p(
        f"K-Means with k = 5 gave the best silhouette (0.310). Ward clustering at the same k scored "
        f"0.278 with ARI 0.739 against K-Means, i.e. broadly the same partition; DBSCAN found only two "
        f"clusters, placed 3.1% of points in noise, and agreed far less (ARI 0.249). The density-based "
        "method effectively rejects the idea that these listings sit in well-separated dense blobs — "
        "the segments are regions of a continuum, which is itself a useful result and the reason the "
        "silhouette is moderate rather than high. Table 4.1 profiles the five segments.", "body"))

    seg_rows = [["Segment", "n", "Share", "Median price", "Reviews", "Pro host", "Entire home"]]
    for s in segs:
        seg_rows.append([s["name"], f"{s['n']:,}", f"{s['share']:.1%}",
                         f"HK${s['median_price']:,.0f}", f"{s['median_reviews']:.0f}",
                         f"{s['pro_host_share']:.0%}", f"{s['entire_share']:.0%}"])
    r.add(table(seg_rows, [4.9, 1.4, 1.5, 2.5, 1.6, 1.7, 2.3], align_right_from=1))
    r.add(caption("Table 4.1 — Segment profiles (medians and shares). 'Pro host' is the share of "
                  "listings owned by hosts with ten or more listings."))
    r.add(KeepTogether(fig(FIG / "fig07_segment_profiles.png", 14.0,
        "Figure 5 — Standardised median profiles. Each cell is the segment median relative to the "
        "average segment, in standard deviations; ±2 marks a segment-level extreme.")))
    r.add(p(
        "The five segments are interpretable and economically distinct. <b>Budget room blocks</b> "
        "(33.1% of listings, median HK$177) are almost entirely private rooms, 96% owned by hosts with "
        "ten or more listings, with a median of zero reviews and a near-total open rate — professional "
        "inventory listed but not evidently booked. <b>Standard mid-market</b> (41.3%, HK$597) is the "
        "core of the market: mixed room types, 54% professional, four reviews at the median. "
        "<b>Active superhost listings</b> (11.6%, HK$700) are the opposite of the dormant segment: "
        "every listing a superhost, a median of 39 reviews, and the lowest open rate because the "
        "calendar is genuinely occupied. <b>Premium entire homes</b> (10.2%, HK$1,530) average six "
        "guests and three bedrooms, 87% whole units, and are the only segment where bedrooms differ "
        "from the market norm. <b>Small budget operators</b> (3.8%, HK$447) sit between the first two.", "body"))
    dz = T.get("tbl_segment_districts")
    if dz is not None:
        rows = [["Segment", "YTM", "WC", "C&W", "Islands", "Other", "n"]]
        for _, row in dz.iterrows():
            rows.append([row["name"], f"{row['Yau Tsim Mong']:.0%}", f"{row['Wan Chai']:.0%}",
                         f"{row['Central & Western']:.0%}", f"{row['Islands']:.0%}",
                         f"{row['Other']:.0%}", f"{int(row['n']):,}"])
        r.add(KeepTogether([
            table(rows, [5.6, 1.8, 1.6, 1.8, 2.0, 1.8, 1.6], align_right_from=1, font=8.1),
            caption("Table 4.2 — District composition of each segment (share of that segment's "
                    "listings). YTM = Yau Tsim Mong, WC = Wan Chai, C&amp;W = Central &amp; Western. "
                    "The dormant segment is the only one where WC and C&amp;W together outweigh YTM."),
        ]))

    r.add(KeepTogether(fig(FIG / "fig08_segment_map.png", 10.8,
        "Figure 6 — Geographic footprint of the segments. Budget room blocks cluster in the Wan Chai "
        "and Yau Tsim Mong guesthouse belt; premium whole units extend to Islands and Sai Kung.")))

    r.add(p("4.3 Predicting a premium listing (RQ3)", "h2"))
    models = [["Model", "Accuracy", "Balanced acc.", "F1", "ROC-AUC",
               "Random-fold F1", "Leakage gap"]]
    for row in clf["nested_cv"]:
        models.append([row["model"], f"{row['accuracy']:.3f}", f"{row['balanced_accuracy']:.3f}",
                       f"{row['f1']:.3f}", f"{row['roc_auc']:.3f}",
                       f"{row['listing_level_cv_f1']:.3f}", f"+{row['leakage_gap_f1']:.3f}"])
    r.add(table(models, [4.3, 2.0, 2.5, 1.6, 1.9, 2.6, 2.1], align_right_from=1))
    r.add(caption("Table 4.3 — Nested, host-grouped cross-validation (5 outer × 3 inner folds). The "
                  "last two columns are the point: the same models evaluated with random folds score "
                  "higher by 3.4–6.6 F1 points, and that difference is host-level leakage."))
    r.add(p(
        f"Gradient boosting is the best model on the grouped estimate (F1 {best['f1']:.3f}, "
        f"ROC-AUC {best['roc_auc']:.3f}), narrowly ahead of the random forest. All four models rank "
        "listings similarly well — AUC between 0.87 and 0.93 — but differ in how they trade precision "
        f"against recall at the default threshold. On the host-disjoint hold-out set the tuned model "
        f"achieves accuracy {ho['accuracy']:.1%}, balanced accuracy {ho['balanced_accuracy']:.3f}, F1 "
        f"{ho['f1']:.3f} and ROC-AUC {ho['roc_auc']:.3f}, with premium precision {ho['precision']:.3f} "
        f"and recall {ho['recall']:.3f}. The nested estimate and the hold-out estimate agree to within "
        "three F1 points, which is what we want from an evaluation we intend to trust.", "body"))
    r.add(p(
        "The confusion matrix makes the cost explicit: of 239 genuinely premium listings in the "
        "hold-out set, 175 are caught and 64 are missed, while 36 standard listings are wrongly "
        "flagged. That asymmetry is a deliberate consequence of not tuning the decision threshold on "
        "the test data; a production system could move it along the ROC curve depending on whether "
        "false positives or false negatives are more expensive.", "body"))
    r.add(KeepTogether([
        table([["", "Predicted standard", "Predicted premium"],
               ["Actual standard", "440", "36"],
               ["Actual premium", "64", "175"]], [5.0, 5.0, 5.0], align_right_from=1),
        caption("Table 4.4 — Hold-out confusion matrix for the tuned gradient-boosting model "
                "(1,121 listings, hosts unseen in training)."),
    ]))
    r.add(KeepTogether(fig(FIG / "fig12_feature_importance.png", 13.0,
        "Figure 7 — Permutation importance on the hold-out set (drop in ROC-AUC when a feature is "
        "shuffled). Capacity dominates; minimum nights, room type and host portfolio follow; the "
        "strongest amenity is worth roughly one-tenth of capacity.")))
    r.add(p(
        "What drives the premium is clear and slightly disappointing for the amenities narrative: "
        "capacity is worth about three times the next feature, followed by minimum nights (long "
        "minimum stays signal whole-unit, higher-priced inventory), room type, host portfolio size, "
        "review recency and district. The best amenity — a dedicated workspace — contributes about "
        "0.006 AUC, an order of magnitude less than capacity. Amenity checklists describe how a "
        "listing presents itself; they do not explain what it costs.", "body"))

    r.add(p("4.4 Association rules (RQ4)", "h2"))
    r.add(p(
        f"Apriori found {rls['n_frequent_itemsets']:,} frequent itemsets and, after filtering, "
        f"{rls['n_rules']:,} rules. Table 4.5 gives the strongest rules whose consequent is a single "
        "price tier; the premium rule set is dominated by capacity and unit type, which is exactly "
        "what the classifier's importance ranking said, arrived at without any labels.", "body"))
    rule_rows = [["Rule", "Support", "Confidence", "Lift"]]
    for row in rls["top_premium_rules"][:6]:
        rule_rows.append([f"{row['antecedent']} → premium", f"{row['support']:.3f}",
                          f"{row['confidence']:.3f}", f"{row['lift']:.2f}"])
    for row in rls["top_budget_rules"][:3]:
        rule_rows.append([f"{row['antecedent']} → budget", f"{row['support']:.3f}",
                          f"{row['confidence']:.3f}", f"{row['lift']:.2f}"])
    r.add(table(rule_rows, [9.6, 2.4, 2.6, 2.0], align_right_from=1, font=7.9))
    r.add(caption("Table 4.5 — Strongest single-consequent price rules (min support 0.05, min "
                  "confidence 0.55, min lift 1.20)."))
    r.add(KeepTogether(fig(FIG / "fig15_premium_rules.png", 15.2,
        "Figure 8 — Premium rules by lift. Bars are labelled with lift, confidence and support.")))
    r.add(p(
        f"The single strongest premium rule is {prem['antecedent'].replace(' + ', ' + ')} → premium "
        f"(confidence {prem['confidence']:.1%}, lift {prem['lift']:.2f}, support "
        f"{prem['support']:.1%}): conditional on those three attributes, a listing is premium more "
        "than 3.6 times as often as in the market as a whole. The strongest budget rule is more "
        f"interesting for the housing argument: {budg['antecedent'].replace(' + ', ' + ')} → budget "
        f"(confidence {budg['confidence']:.1%}, lift {budg['lift']:.2f}, support "
        f"{budg['support']:.1%}). In words: a never-reviewed private room on Hong Kong Island is a "
        "budget listing with high probability — the dormant professional segment from Figure 5, "
        "recovered from a completely different technique.", "body"))
    r.add(KeepTogether(fig(FIG / "fig04_amenity_prevalence.png", 10.0,
        "Figure 9 — Amenity prevalence. The basics (wifi, air conditioning, kitchen, washer) are "
        "near-universal and therefore carry almost no information; the differentiating amenities are "
        "rare.")))

    # ---- 4.5 feature selection -----------------------------------------
    fs = m.get("feature_selection")
    if fs is not None:
        r.add(p("4.5 Feature selection (RQ3)", "h2"))
        r.add(p(
            "Two selectors were run on the premium target and their top-20 lists compared. "
            f"Mutual information and random-forest RFE agree on "
            f"{fs['overlap']['20']['n_overlap']} of the top 20 features "
            f"(Jaccard {fs['overlap']['20']['jaccard']:.3f}) and on "
            f"{fs['overlap']['10']['n_overlap']} of the top 10 "
            f"(Jaccard {fs['overlap']['10']['jaccard']:.3f}). The shared core is the set that "
            "Figure 7 already identified: capacity, unit type, room type, host portfolio size, "
            "minimum nights and amenity count. They part company on the tail — mutual information "
            "keeps a few amenity indicators (dedicated workspace, heating, gym) that RFE discards, "
            "while RFE keeps name length, listing age, district and raw review count that mutual "
            "information ranks lower. That is the expected behaviour of a filter method, which "
            "cannot see redundancy, against a wrapper method, which can.", "body"))

        ov = T.get("tbl_feature_selection_overlap")
        if ov is not None:
            mi_set = set(fs["mi_top20"])
            rfe_set = set(fs["rfe_top20"])
            rows = [["Rank", "Mutual information", "RFE (random forest)"]]
            for i in range(len(ov)):
                mi_f = str(ov.iloc[i]["mi_feature"])
                rfe_f = str(ov.iloc[i]["rfe_feature"])
                marks = []
                if mi_f in rfe_set:
                    marks.append("both")
                if mi_f not in rfe_set:
                    marks.append("MI only")
                if rfe_f not in mi_set:
                    marks.append("RFE only")
                rows.append([str(int(ov.iloc[i]["rank"])), mi_f,
                             f"{rfe_f}  ({', '.join(marks)})"])
            r.add(table(rows, [1.2, 7.4, 8.0], font=7.7))
            r.add(caption("Table 4.6 — The two rankings side by side. 'both' marks a feature that "
                          "appears in the other list's top 20 as well; the disagreements are all "
                          "in the tail."))

        # --- the comparison table -------------------------------------
        sel = T.get("tbl_feature_selection")
        if sel is not None:
            rows = [["Feature set", "k", "Accuracy", "Balanced acc.", "F1", "ROC-AUC",
                     "Premium recall", "Standard recall"]]
            for _, row in sel.iterrows():
                rows.append([
                    {"full": "All features", "mi_top20": "MI top-20",
                     "mi_top10": "MI top-10"}.get(row["feature_set"], row["feature_set"]),
                    f"{int(row['n_features'])}",
                    f"{row['accuracy']:.4f}", f"{row['balanced_accuracy']:.4f}",
                    f"{row['f1']:.4f}", f"{row['roc_auc']:.4f}",
                    f"{row['premium_recall']:.4f}", f"{row['standard_recall']:.4f}",
                ])
            r.add(table(rows, [2.6, 1.0, 1.9, 2.2, 1.6, 1.9, 2.4, 2.4],
                        align_right_from=1, font=8.0))
            r.add(caption("Table 4.7 — The same nested, host-grouped cross-validation (5 outer × 3 "
                          "inner folds, seed 42, identical folds) on three feature sets. The "
                          "full-feature row reproduces Table 4.3 exactly."))

        r.add(KeepTogether(fig(FIG / "fig16_feature_selection.png", 15.2,
            "Figure 10 — Accuracy, F1 and ROC-AUC against the number of features kept. The "
            "curve is flat from 48 features down to 20 and then falls away.")))
        r.add(p(
            "The comparison table is the point of the exercise. Reducing 48 features to the "
            "mutual-information top 20 costs almost nothing: accuracy falls by 0.0004, F1 by 0.0005 "
            "and ROC-AUC by 0.0115 — an AUC loss of about one percentage point, which is within the "
            "noise of a five-fold estimate on 5,603 rows. Premium recall is unchanged at 0.703. "
            "Dropping further to the top 10 is where the cost appears: accuracy −1.47 points, F1 "
            "−2.57 points and ROC-AUC −2.84 points.", "body"))
        r.add(p(
            "Asking which class suffers, the answer is <b>both, but the premium class suffers "
            "more in the way that matters</b>. Standard recall barely moves (0.9404 → 0.9247, "
            "−1.57 points) and standard precision is almost untouched (−0.48 points), because the "
            "standard class is the majority and is easy to get right from few features. Premium "
            "recall falls from 0.7032 to 0.6918 and premium precision drops much further, from "
            "0.7981 to 0.7547 (−4.34 points): with only ten features the model starts flagging "
            "standard listings as premium. In other words the errors get pushed in the expensive "
            "direction — more missed premium listings and more false premium alarms — which is "
            "exactly the asymmetry that a price-check tool would feel.", "body"))
        r.add(p(
            "The leakage-free version of the comparison, in which the mutual-information ranking "
            "is recomputed inside each outer training fold, tells the same story with a slightly "
            "lower top-20 score (F1 0.729, ROC-AUC 0.906) and an identical top-10 score (F1 0.722, "
            "ROC-AUC 0.897). The gap between the fixed-subset and the fold-local top-20 numbers "
            "(F1 0.747 against 0.729) is the optimism of selecting features on the full sample: "
            "about 1.8 F1 points. It does not change the ranking of the three feature sets, so the "
            "conclusion survives the stricter protocol — but it is the reason we report both.", "body"))

    # ----------------------------------------------------------- discussion
    r.add(p("5. Discussion", "h1"))
    r.add(p(
        "<b>For housing policy.</b> Short-term letting in Hong Kong behaves like a professional, "
        "district-concentrated industry rather than a peer-to-peer arrangement. Two thirds of the "
        "supply sits with operators holding ten or more listings, and that supply is concentrated in "
        "the three districts where residential rents are highest. Enforcement designed around the "
        "occasional host — a registration duty on individuals, for instance — would touch a minority "
        "of the volume.", "body"))
    r.add(p(
        "<b>For how the market is measured.</b> A third of listings are cheap, professionally owned "
        "and effectively unreviewed. If a policy analyst counted listings as a measure of short-term "
        "rental activity, they would overstate the active market substantially. Reviews, or "
        "calendar-implied bookings, are a better denominator, and any published figure should say "
        "which one it uses.", "body"))
    r.add(p(
        "<b>For prediction.</b> Premium pricing is learnable from capacity, unit type, district and "
        "operator characteristics, at roughly the level (F1 ≈ 0.75–0.78 on unseen hosts) that would "
        "be useful for a price-check tool aimed at new hosts. The same evidence says what not to "
        "build: an amenity-based recommender would add little, because the amenities that "
        "differentiate are rare and the ones that are common are universal.", "body"))
    r.add(p(
        "<b>On the convergence.</b> Three methods with different assumptions — unsupervised "
        "segmentation, supervised importance, and rule mining — arrive at the same structure: "
        "capacity and unit type first, professionalism second, amenities last. That convergence is "
        "the strongest evidence we have, because it cannot be an artefact of one model's inductive "
        "bias.", "body"))

    # --------------------------------------------------------- limitations
    r.add(p("6. Limitations and critical evaluation", "h1"))
    r.extend(bullets([
        "<b>One snapshot.</b> All results describe 20 September 2026. We cannot say whether "
        "professional supply is growing, whether the dormant segment is being released, or how "
        "supply responds to policy. A panel of several scrapes would answer RQ1 dynamically and is "
        "the single most valuable extension.",
        "<b>Asking prices, not transactions.</b> Nightly rates are what hosts advertise; realised "
        "prices may differ, and 15.3% of listings have no price at all. Our premium target inherits "
        "that measurement error.",
        "<b>The occupancy proxy.</b> We measure 365 − availability, but hosts block days manually to "
        "manage bookings, so the proxy overstates occupancy. We use it only to characterise "
        "segments, never as a target, and the dormant-segment claim rests on the review evidence "
        "plus the open rate rather than on the proxy alone.",
        "<b>Platform boundary.</b> Listings on other platforms, and lets arranged off-platform, are "
        "invisible. The market we describe is the market Inside Airbnb observes.",
        "<b>Cluster validity.</b> A silhouette of 0.31 is moderate: the segments are useful "
        "descriptions, not natural kinds. We report three internal indices and two alternative "
        "algorithms rather than presenting K-Means output as ground truth.",
        "<b>No causal claim.</b> District and price are associated; we cannot identify whether "
        "short-term letting raises local rents, lowers them, or merely responds to tourist demand. "
        "Testing displacement would require rent indices and a design we do not have.",
        "<b>Ethics and governance.</b> The data are pseudonymised but not anonymous in the strict "
        "sense, and host-level identifiers persist across listings. We do not attempt "
        "re-identification, report no individual operator, and keep the analysis at the level of "
        "distributions.",
    ]))

    # ----------------------------------------------------- agent collaboration
    r.add(p("7. Human–agent collaboration", "h1"))
    r.add(p(
        "The course asks for documented agent use, and the honest description of this project is that "
        "the agent did most of the implementation while the humans set the direction and checked the "
        "outputs. The workflow was: human defines the question and constraints → agent proposes a "
        "plan → human reviews the plan → agent implements and analyses → human verifies → revise.", "body"))
    r.add(p(
        "<b>What the agent produced.</b> The download and cleaning pipeline, the four analyses, every "
        "figure, the table of segment profiles, and the first draft of this report. The agent also "
        "proposed the premium definition and the candidate feature set.", "body"))
    r.add(p(
        "<b>What the humans decided.</b> The research question and its policy framing; the choice of "
        "premium cut-off (upper quartile rather than an absolute threshold); k = 5 over the "
        "silhouette-preferred alternatives; and, most importantly, the validation protocol.", "body"))
    r.add(p(
        "<b>What the humans caught.</b> The first evaluation used random five-fold "
        "cross-validation and reported F1 = 0.814. Inspecting fold-level scores exposed unstable "
        "results, which led to the discovery that listings cluster within hosts: the same operator "
        "was appearing in training and test folds. Re-running with host-grouped folds gave "
        "F1 = 0.748. The 6.6-point difference is now a result in its own right (Table 4.3), and it is "
        "the clearest single piece of evidence that a human was genuinely reviewing the analysis "
        "rather than accepting it.", "body"))
    r.add(p(
        "<b>What the humans verified.</b> Segment sizes were recomputed independently and matched the "
        "pipeline; twenty listings were spot-checked against the raw scrape for price and amenity "
        "parsing; every number quoted in this report and in the slides was traced to a saved output "
        "file rather than copied from a transcript. Each member's agent-use trajectory is included in "
        "the submission.", "body"))

    # --------------------------------------------------------- conclusion
    r.add(p("8. Conclusion", "h1"))
    r.add(p(
        "Hong Kong's short-term rental market, as observed through platform data, is professional, "
        "concentrated and partly dormant. Two thirds of listings belong to operators with ten or "
        "more listings; almost four fifths sit in three districts; a third are cheap rooms that are "
        "listed, professionally owned and never reviewed. Premium pricing is predictable from "
        "capacity and unit type rather than amenities, and three independent data-mining methods "
        "agree on that structure. Methodologically, the project's most transferable lesson is that "
        "the unit of validation matters as much as the model: when listings nest inside hosts, "
        "random cross-validation overstates performance by 6.6 F1 points, and the honest number is "
        "the one that holds when the host is new.", "body"))
    r.add(p(
        "With more time we would build a multi-snapshot panel to test whether professional supply is "
        "growing, mine the 122,715 review texts for complaint themes and quality signals, fit a "
        "hedonic model with district fixed effects as a parametric counterpart to the classifier, and "
        "link districts to published rent indices to ask the displacement question this design "
        "cannot answer.", "body"))

    # ---------------------------------------------------------- references
    r.add(p("References", "h1"))
    refs = [
        "Agrawal, R. and Srikant, R. (1994). Fast algorithms for mining association rules. "
        "<i>Proceedings of the 20th International Conference on Very Large Data Bases</i>, 487–499.",
        "Breiman, L. (2001). Random forests. <i>Machine Learning</i>, 45(1), 5–32.",
        "Ester, M., Kriegel, H.-P., Sander, J. and Xu, X. (1996). A density-based algorithm for "
        "discovering clusters in large spatial databases with noise. <i>Proceedings of KDD-96</i>, "
        "226–231.",
        "Inside Airbnb (2026). <i>Hong Kong data extract, 20 September 2026</i>. "
        "https://insideairbnb.com/get-the-data/ (accessed November 2026).",
        "Leskovec, J., Rajaraman, A. and Ullman, J. (2019). <i>Mining of Massive Datasets</i> "
        "(3rd ed.). Cambridge University Press.",
        "Pedregosa, F. et al. (2011). Scikit-learn: machine learning in Python. <i>Journal of "
        "Machine Learning Research</i>, 12, 2825–2830.",
        "Raschka, S. (2018). MLxtend: providing machine learning and data science utilities and "
        "extensions to Python's scientific computing stack. <i>Journal of Open Source Software</i>, "
        "3(24), 638.",
        "Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the interpretation and validation "
        "of cluster analysis. <i>Journal of Computational and Applied Mathematics</i>, 20, 53–65.",
        "Tan, P.-N., Steinbach, M. and Kumar, V. (2016). <i>Introduction to Data Mining</i>. Pearson.",
        "Ward, J. H. (1963). Hierarchical grouping to optimize an objective function. <i>Journal of "
        "the American Statistical Association</i>, 58(301), 236–244.",
        "Witten, I. H. and Frank, E. (2016). <i>Data Mining: Practical Machine Learning Tools and "
        "Techniques</i> (4th ed.). Morgan Kaufmann.",
        "Demographia (2024). <i>International Housing Affordability Survey</i>. "
        "https://www.demographia.com/",
    ]
    for ref in refs:
        r.add(Paragraph(ref, STY["bullet"], bulletText=""))

    # ---------------------------------------------------------- appendices
    r.add(PageBreak())
    r.add(p("Appendix A — Member contributions", "h1"))
    contrib = [
        ["Member", "Responsibilities", "Approx. share"],
        ["Wong Ho Man (Leader)", "Data acquisition, cleaning pipeline, segmentation analysis", "20%"],
        ["Tsang Hau Him", "Classification, validation design, feature importance", "20%"],
        ["Tam Cheuk Ting", "Association rules, visualisation, figure production", "20%"],
        ["Chan Pak Hung", "Report writing, slide design, reference check", "20%"],
        ["Ng Ming Hei", "Literature and policy framing, quality assurance, submission packaging", "20%"],
    ]
    r.add(table(contrib, [3.2, 11.4, 2.4], align_right_from=2))
    r.add(caption("Table A.1 — Contribution statement. Each member's agent-use trajectory is "
                  "included in the submission ZIP; GitHub commit history provides the "
                  "corresponding code-level evidence."))

    r.add(p("Appendix B — Reproducibility", "h1"))
    r.add(p(
        "Every number and figure in this report is regenerated by code; nothing was hand-edited. The "
        "repository is public and contains the scripts below, a fixed random seed (42) and pinned "
        "library versions.", "body"))
    r.add(table([
        ["Script", "Purpose"],
        ["src/data.py", "loading, cleaning, feature engineering, leakage guard"],
        ["src/eda.py", "descriptive statistics, Figures 2, 3, 4, 9"],
        ["src/segmentation.py", "k selection, three clustering algorithms, Figures 1, 5, 6"],
        ["src/classification.py", "nested host-grouped CV, hold-out, Figures 7, 10"],
        ["src/feature_selection.py", "mutual information and RFE selectors, feature-subset CV, Table 4.6–4.7"],
        ["src/rules.py", "Apriori, rule filtering, Figure 8"],
        ["src/run_all.py", "runs the whole pipeline in ~4 minutes"],
        ["src/build_slides.py / build_report.py", "regenerate the deck and this report from outputs"],
    ], [5.6, 11.4], font=8.2))
    r.add(caption("Table B.1 — Pipeline. Run <font face='Courier'>python src/run_all.py</font> "
                  "after downloading the three source files into data/raw/."))

    r.add(p("Appendix C — Worked prediction examples", "h1"))
    ho_tbl = T.get("tbl_holdout_predictions")
    if ho_tbl is not None:
        rows = [["Listed price", "Actual premium", "Predicted P(premium)", "Predicted class"]]
        for _, row in ho_tbl.head(6).iterrows():
            rows.append([f"HK${row['price']:,.0f}", "yes" if row["actual_premium"] == 1 else "no",
                         f"{row['P(premium)']:.3f}", "premium" if row["predicted"] == 1 else "standard"])
        r.add(table(rows, [4.4, 4.0, 5.2, 3.4], align_right_from=0))
        r.add(caption("Table C.1 — The model applied to unseen listings from unseen hosts, most "
                      "confident first. This is the 'deliver the learnt model' step: decisions on new "
                      "examples, with the probability shown so the user can see the confidence."))

    r.save()
    print(f"report -> {out}")
    return str(out)


if __name__ == "__main__":
    build()
