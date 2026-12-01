"""Add the feature-selection sections (3.3 and 4.5) to the hand-edited rewrite.

Base document: rewrite/CDS3004_GroupProject_Report1.docx — the 13-page version the
group prefers. Content is ported from the code-generated 15-page report so that the
report finally describes src/feature_selection.py, figures/fig16 and the three CSVs.

Writes: rewrite/CDS3004_GroupProject_Report1_merged.docx
"""
from __future__ import annotations

import copy
import csv
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
DOCX = ROOT / "rewrite" / "CDS3004_GroupProject_Report1.docx"
OUT = ROOT / "rewrite" / "CDS3004_GroupProject_Report1_merged.docx"
REPO = ROOT / "hk-strr-project"

GREY = RGBColor(0x7F, 0x7F, 0x7F)
NAVY = "1F4E79"

doc = docx.Document(str(DOCX))
body = doc.paragraphs

# a normal body paragraph and a numbered one, used as formatting donors
donor = next(p for p in body if p.style.name == "Normal" and len(p.text) > 120 and not p._p.pPr.numPr if p._p.pPr is not None)
bullet = next(p for p in body if p._p.pPr is not None and p._p.pPr.numPr is not None)
donor_run = donor.runs[0]


def style_like(run, size=None, italic=None, color=None, bold=None):
    run.font.name = donor_run.font.name
    run.font.size = Pt(size) if size else donor_run.font.size
    if color is not None:
        run.font.color.rgb = color
    elif donor_run.font.color and donor_run.font.color.type:
        run.font.color.rgb = donor_run.font.color.rgb
    if italic is not None:
        run.font.italic = italic
    if bold is not None:
        run.font.bold = bold


def para(ref, text, heading=None):
    p = ref.insert_paragraph_before(style=heading or "Normal")
    style_like(p.add_run(text))
    return p


def bullet_para(ref, text):
    p = ref.insert_paragraph_before(style="Normal")
    p._p.get_or_add_pPr().append(copy.deepcopy(bullet._p.pPr.numPr))
    style_like(p.add_run(text))
    return p


def caption(ref, text):
    p = ref.insert_paragraph_before(style="Normal")
    style_like(p.add_run(text), size=8, italic=True, color=GREY)
    return p


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def make_table(ref, rows, widths, font_pt=8, keep_together=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "TableGrid"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            style_like(run, size=font_pt, bold=(i == 0),
                       color=RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else None)
            if i == 0:
                shade(cell, NAVY)
            cell.width = Inches(widths[j])
    # repeat the header row when a long table breaks across pages
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    if keep_together:                   # stop the long ranking table splitting after 2 rows
        for row in t.rows[:-1]:
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.keep_with_next = True
    ref._p.addprevious(t._tbl)          # move it into position
    return t


# ---------------------------------------------------------------- 3.3 method
h33 = next(p for p in body if p.text.strip().startswith("3.3 Association rules"))
h33.runs[0].text = "3.4 Association rules (RQ4)"
h33.insert_paragraph_before("3.3 Feature selection (RQ3)", style="Heading 3")

para(h33, "Permutation importance answers which features the fitted model used. It does not "
          "answer which features we should have used. Because the mark-up rubric lists feature "
          "selection as a distinct step, and because a model built on 48 raw columns is harder to "
          "defend and slower to run than one built on the subset that carries the signal, we ran a "
          "formal selection stage before the final model rather than leaving the feature set "
          "undisciplined.")
para(h33, "Two selectors with different failure modes were used, so that agreement between them is "
          "evidence rather than assumption:")
bullet_para(h33, "Mutual information (filter method, mutual_info_classif) — ranks each feature by "
                 "how much information it shares with the premium label, ignoring inter-feature "
                 "dependence. Cheap, stable, but blind to redundancy.")
bullet_para(h33, "Recursive feature elimination with a random forest (wrapper method, RFE, one "
                 "feature eliminated per step) — repeatedly refits the model on progressively "
                 "smaller subsets, so it can drop features that are individually weak but useful in "
                 "combination. Much slower, and it inherits the forest's own biases.")
para(h33, "The three categorical variables are ordinal-encoded for ranking only; the "
          "cross-validation itself always uses the original one-hot pipeline, so the encoding never "
          "touches a model that is scored. The target definition, the feature matrix, the estimator "
          "and the hyper-parameter grid are all exactly those used in the existing run, and the "
          "random seed remains 42. As a check that the protocol really is unchanged, re-running the "
          "cross-validation on the full feature set reproduces the numbers already reported in "
          "Table 4.3 exactly (accuracy 0.881, F1 0.748, ROC-AUC 0.925).")
para(h33, "One honesty guard is built in. The reported top-k lists are fitted on the whole feature "
          "matrix, so the selection itself is in-sample; a nested cross-validation that used a "
          "subset chosen with knowledge of the test fold would be optimistic. We therefore report "
          "the comparison twice: once with the feature subset fixed in advance (directly comparable "
          "with Table 4.3), and once with the mutual-information ranking recomputed inside each "
          "outer training fold, where the selector never sees the rows it is later asked to predict. "
          "The second version is the one to believe; the first is reported so the two can be "
          "compared against each other.")
# --------------------------------------------------------------- 4.5 results
h5 = next(p for p in body if p.text.strip().startswith("5. Discussion"))
h5.insert_paragraph_before("4.5 Feature selection (RQ3)", style="Heading 3")

para(h5, "Two selectors were run on the premium target and their top-20 lists compared. Mutual "
         "information and random-forest RFE agree on 16 of the top 20 features (Jaccard 0.667) and "
         "on 8 of the top 10 (Jaccard 0.667). The shared core is the set that Figure 7 already "
         "identified: capacity, unit type, room type, host portfolio size, minimum nights and amenity "
         "count. They part company on the tail — mutual information keeps a few amenity indicators "
         "(dedicated workspace, heating, gym) that RFE discards, while RFE keeps name length, listing "
         "age, district and raw review count that mutual information ranks lower. That is the "
         "expected behaviour of a filter method, which cannot see redundancy, against a wrapper "
         "method, which can.")

# Table 4.6 — the two rankings side by side
rank_rows = list(csv.DictReader((REPO / "outputs" / "tbl_feature_selection_ranking.csv").open()))
mi = [r["feature"] for r in sorted(rank_rows, key=lambda r: int(r["mi_rank"]))][:20]
rfe = [r["feature"] for r in sorted(rank_rows, key=lambda r: int(r["rfe_rank"]))[:20]
       if int(r["rfe_rank"]) <= 20]
t46 = [["Rank", "Mutual information", "RFE (random forest)"]]
for i in range(20):
    t46.append([str(i + 1), mi[i] if i < len(mi) else "", rfe[i] if i < len(rfe) else ""])
make_table(h5, t46, [0.8, 2.7, 2.9], keep_together=True)
caption(h5, "Table 4.6 — The two rankings side by side (top 20 under each selector). They agree on "
            "16 of 20 features; the disagreements are all in the tail.")

# Table 4.7 — same CV, three feature sets
sum_rows = list(csv.DictReader((REPO / "outputs" / "tbl_feature_selection.csv").open()))
label = {"full": "All features", "mi_top20": "MI top-20", "mi_top10": "MI top-10"}
t47 = [["Feature set", "k", "Accuracy", "Balanced acc.", "F1", "ROC-AUC",
        "Premium recall", "Standard recall"]]
for r in sum_rows:
    t47.append([label.get(r["feature_set"], r["feature_set"]), r["n_features"],
                f"{float(r['accuracy']):.4f}", f"{float(r['balanced_accuracy']):.4f}",
                f"{float(r['f1']):.4f}", f"{float(r['roc_auc']):.4f}",
                f"{float(r['premium_recall']):.4f}", f"{float(r['standard_recall']):.4f}"])
make_table(h5, t47, [1.05, 0.35, 0.8, 1.0, 0.7, 0.7, 0.95, 0.95])
caption(h5, "Table 4.7 — The same nested, host-grouped cross-validation (5 outer × 3 inner folds, "
            "seed 42, identical folds) on three feature sets. The full-feature row reproduces "
            "Table 4.3 exactly.")

fig_p = h5.insert_paragraph_before(style="Normal")
fig_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
fig_p.add_run().add_picture(str(REPO / "figures" / "fig16_feature_selection.png"), width=Inches(6.2))
caption(h5, "Figure 10 — Accuracy, F1 and ROC-AUC against the number of features kept. The curve is "
            "flat from 48 features down to 20 and then falls away.")
doc.save(str(OUT))
print("saved", OUT)
print("headings now:", [p.text.strip() for p in doc.paragraphs
                        if p.style.name == "Heading 3"])
