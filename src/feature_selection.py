"""Formal feature selection for the premium-listing classifier.

Why this file exists
---------------------
The report so far only had *post-hoc* permutation importance: the model was
built on every feature and we then asked which features mattered. That is an
explanation, not a selection step. This module adds the missing step:

  1. two filter/wrapper selectors on the premium target
     - mutual information (SelectKBest-equivalent, mutual_info_classif)
     - recursive feature elimination with a random forest
  2. how much the two rankings agree
  3. the *existing* nested, host-grouped cross-validation re-run on the
     top-10 and top-20 subsets, against the full feature set

Everything else is deliberately untouched: the target definition still comes
from data.add_premium_label(df, 0.75), the feature matrix is still
data.modelling_matrix, the model and the hyper-parameter grid are still the
ones defined in classification.MODEL_ZOO, and RANDOM_STATE is still 42. The
full-feature-set re-run therefore reproduces the numbers already in the report
(F1 0.748 / ROC-AUC 0.925) exactly, which is the check that the folds and the
seed really are unchanged.

Two honesty guards
------------------
* The selectors are fitted on the whole feature matrix, so the *reported*
  top-20 lists are in-sample. The CV comparison below is therefore run twice:
  once with a fixed feature subset (fast, directly comparable to the report's
  numbers) and once with the mutual-information ranking recomputed **inside
  each outer training fold** (leakage-free). The second version is the one
  that should be believed; the first is reported so the two can be compared.
* src/data.py is not modified, and no hyper-parameter is re-tuned differently
  from the existing run.

Outputs
-------
outputs/tbl_feature_selection.csv     comparison table (full / top-20 / top-10)
outputs/tbl_feature_selection_ranking.csv  both rankings side by side
outputs/metrics_feature_selection.json everything, machine-readable
figures/fig16_feature_selection.png   accuracy / F1 / ROC-AUC vs number of features
"""
from __future__ import annotations

import json
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import RFE, mutual_info_classif
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedGroupKFold
from sklearn.preprocessing import OrdinalEncoder

from config import FIG, OUT, PALETTE, PLOT_RC, RANDOM_STATE
from classification import MODEL_ZOO, make_pipeline
from data import add_premium_label, load_listings, modelling_matrix

plt.rcParams.update(PLOT_RC)

MODEL_NAME = "Gradient boosting"      # the model the report presents
TOP_KS = (20, 10)


# ---------------------------------------------------------------- helpers
def evaluate(y_true, y_pred, y_proba) -> dict:
    """Same metric set as classification.evaluate, plus a per-class split."""
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
    }


def per_class(y_true, y_pred) -> dict:
    """Precision/recall for each class, so we can say *who* suffers."""
    return {
        "premium": {
            "precision": round(float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)), 4),
        },
        "standard": {
            "precision": round(float(precision_score(y_true, y_pred, pos_label=0, zero_division=0)), 4),
            "recall": round(float(recall_score(y_true, y_pred, pos_label=0, zero_division=0)), 4),
        },
    }


def encode_for_selection(X: pd.DataFrame, cat_cols: list[str]) -> pd.DataFrame:
    """Ordinal-encode the categorical columns so the selectors can read them.

    Only the *ranking* uses this frame; the cross-validation still uses the
    original categorical columns and the original one-hot pipeline.
    """
    out = X.copy()
    if cat_cols:
        enc = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
        out[cat_cols] = enc.fit_transform(X[cat_cols].astype(str))
    return out.astype(float)


def mi_ranking(X_num: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Mutual information between each feature and the premium target."""
    mi = mutual_info_classif(X_num.values, y.values, random_state=RANDOM_STATE,
                             discrete_features=False)
    order = np.argsort(-mi)
    return pd.DataFrame({
        "feature": X_num.columns[order],
        "mutual_information": np.round(mi[order], 5),
        "mi_rank": np.arange(1, len(order) + 1),
    })


def rfe_ranking(X_num: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Recursive feature elimination with a random forest, one feature at a time."""
    rf = RandomForestClassifier(n_estimators=200, class_weight="balanced_subsample",
                                n_jobs=-1, random_state=RANDOM_STATE)
    rfe = RFE(estimator=rf, n_features_to_select=1, step=1)
    rfe.fit(X_num.values, y.values)
    rank = rfe.ranking_
    order = np.argsort(rank, kind="stable")     # elimination order, best kept longest
    return pd.DataFrame({
        "feature": X_num.columns[order],
        "rfe_rank": rank[order],
        "rfe_position": np.arange(1, len(order) + 1),
    })


# ---------------------------------------------------------------- CV
def cv_fixed_subset(X, y, groups, num_cols, cat_cols, cols, spec) -> dict:
    """Nested host-grouped CV on a fixed feature subset.

    Identical protocol to classification.nested_group_cv: outer
    StratifiedGroupKFold(5) on host_id, inner GroupKFold(3) for tuning only.
    Because the seed and the row order are unchanged, the folds are the same
    folds as the original run.
    """
    cols = list(cols)
    num = [c for c in cols if c in num_cols]
    cat = [c for c in cols if c in cat_cols]
    Xs = X[cols]

    outer = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    oof_pred = np.zeros(len(y), dtype=int)
    oof_proba = np.zeros(len(y), dtype=float)
    for tr, te in outer.split(Xs, y, groups):
        pipe = make_pipeline(spec["est"], num, cat, spec["scale"])
        search = GridSearchCV(pipe, spec["grid"], cv=GroupKFold(n_splits=3),
                              scoring="f1", n_jobs=-1, refit=True)
        search.fit(Xs.iloc[tr], y.iloc[tr], groups=groups[tr])
        oof_pred[te] = search.predict(Xs.iloc[te])
        oof_proba[te] = search.predict_proba(Xs.iloc[te])[:, 1]
    res = evaluate(y, oof_pred, oof_proba)
    res["per_class"] = per_class(y, oof_pred)
    res["n_features"] = len(cols)
    return res


def cv_fold_local_mi(X_num, X, y, groups, num_cols, cat_cols, k, spec) -> dict:
    """Leakage-free variant: the MI ranking is recomputed inside each training fold.

    The selector only ever sees the training rows of the fold it is applied to,
    so no information from the test fold leaks into the feature choice.
    """
    outer = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    oof_pred = np.zeros(len(y), dtype=int)
    oof_proba = np.zeros(len(y), dtype=float)
    for tr, te in outer.split(X, y, groups):
        mi = mutual_info_classif(X_num.values[tr], y.values[tr],
                                 random_state=RANDOM_STATE, discrete_features=False)
        cols = list(X_num.columns[np.argsort(-mi)[:k]])
        num = [c for c in cols if c in num_cols]
        cat = [c for c in cols if c in cat_cols]
        pipe = make_pipeline(spec["est"], num, cat, spec["scale"])
        search = GridSearchCV(pipe, spec["grid"], cv=GroupKFold(n_splits=3),
                              scoring="f1", n_jobs=-1, refit=True)
        search.fit(X[cols].iloc[tr], y.iloc[tr], groups=groups[tr])
        oof_pred[te] = search.predict(X[cols].iloc[te])
        oof_proba[te] = search.predict_proba(X[cols].iloc[te])[:, 1]
    res = evaluate(y, oof_pred, oof_proba)
    res["per_class"] = per_class(y, oof_pred)
    res["n_features"] = k
    return res


# ---------------------------------------------------------------- figure
def selection_figure(rows: pd.DataFrame) -> str:
    """Accuracy / F1 / ROC-AUC against the number of features used."""
    labels = [f"{r['n_features']}\nfeatures" for _, r in rows.iterrows()]
    metrics = [("accuracy", "Accuracy"), ("f1", "F1"), ("roc_auc", "ROC-AUC")]
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.5))
    for ax, (key, title) in zip(axes, metrics):
        vals = [r[key] for _, r in rows.iterrows()]
        ax.plot(range(len(vals)), vals, "o-", color=PALETTE[0], lw=2)
        for i, v in enumerate(vals):
            ax.annotate(f"{v:.3f}", (i, v), textcoords="offset points",
                        xytext=(0, 7), ha="center", fontsize=8.5)
        ax.set_xticks(range(len(vals)))
        ax.set_xticklabels(labels, fontsize=8.5)
        ax.set_ylim(min(vals) - 0.05, max(vals) + 0.02)
        ax.set_title(title)
    fig.suptitle("Nested host-grouped CV — performance against the number of features "
                 "(mutual-information subset)", fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG / "fig16_feature_selection.png")
    plt.close(fig)
    return "fig16_feature_selection.png"


# ---------------------------------------------------------------- main
def run() -> dict:
    t0 = time.time()
    print("[FEATURE SELECTION]")
    df = load_listings()
    df, threshold = add_premium_label(df, 0.75)
    X, y, num_cols, cat_cols = modelling_matrix(df)
    groups = df.loc[X.index, "host_id"].to_numpy()
    print(f"  {X.shape[0]:,} priced listings x {X.shape[1]} raw features "
          f"({len(num_cols)} numeric, {len(cat_cols)} categorical) | "
          f"{len(np.unique(groups)):,} hosts | premium rate {y.mean():.1%} "
          f"(cut-off HK${threshold:,.0f})")

    X_num = encode_for_selection(X, cat_cols)

    # --- 1. the two selectors -----------------------------------------
    mi = mi_ranking(X_num, y)
    rfe = rfe_ranking(X_num, y)
    mi_list = mi["feature"].tolist()
    rfe_list = rfe["feature"].tolist()
    print(f"  selectors finished in {time.time() - t0:.0f}s")

    overlap = {}
    for k in TOP_KS:
        inter = [f for f in mi_list[:k] if f in set(rfe_list[:k])]
        union = set(mi_list[:k]) | set(rfe_list[:k])
        overlap[str(k)] = {
            "n_overlap": len(inter),
            "jaccard": round(len(inter) / len(union), 4),
            "shared": inter,
            "mi_only": [f for f in mi_list[:k] if f not in set(rfe_list[:k])],
            "rfe_only": [f for f in rfe_list[:k] if f not in set(mi_list[:k])],
        }
        print(f"  MI vs RFE top-{k}: {len(inter)}/{k} shared "
              f"(Jaccard {overlap[str(k)]['jaccard']:.3f})")
    # how far down the full rankings do the two methods agree?
    full_overlap = len(set(mi_list) & set(rfe_list))
    print(f"  the two methods rank the same {full_overlap}/{len(mi_list)} features "
          f"in total (every feature is ranked by both)")

    # --- 2. CV on the three feature sets -------------------------------
    spec = MODEL_ZOO[MODEL_NAME]
    results = {}
    for name, cols in [("full", list(X.columns)),
                       ("mi_top20", mi_list[:20]),
                       ("mi_top10", mi_list[:10])]:
        t = time.time()
        res = cv_fixed_subset(X, y, groups, num_cols, cat_cols, cols, spec)
        results[name] = res
        print(f"  {name:9s} k={res['n_features']:2d}  acc={res['accuracy']:.4f} "
              f"F1={res['f1']:.4f} AUC={res['roc_auc']:.4f} "
              f"bal_acc={res['balanced_accuracy']:.4f}  ({time.time() - t:.0f}s)")

    # --- 3. leakage-free check ----------------------------------------
    leakfree = {}
    for k in TOP_KS:
        t = time.time()
        res = cv_fold_local_mi(X_num, X, y, groups, num_cols, cat_cols, k, spec)
        leakfree[f"mi_top{k}"] = res
        print(f"  fold-local MI top-{k}: acc={res['accuracy']:.4f} "
              f"F1={res['f1']:.4f} AUC={res['roc_auc']:.4f}  ({time.time() - t:.0f}s)")

    # --- 4. the comparison table --------------------------------------
    rows = []
    for name in ["full", "mi_top20", "mi_top10"]:
        res = results[name]
        pc = res["per_class"]
        rows.append({
            "feature_set": name,
            "n_features": res["n_features"],
            "accuracy": res["accuracy"],
            "balanced_accuracy": res["balanced_accuracy"],
            "f1": res["f1"],
            "roc_auc": res["roc_auc"],
            "precision": res["precision"],
            "recall": res["recall"],
            "premium_recall": pc["premium"]["recall"],
            "premium_precision": pc["premium"]["precision"],
            "standard_recall": pc["standard"]["recall"],
            "standard_precision": pc["standard"]["precision"],
        })
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "tbl_feature_selection.csv", index=False)

    ranking = mi.merge(rfe[["feature", "rfe_rank", "rfe_position"]], on="feature", how="left")
    ranking["in_mi_top20"] = ranking["mi_rank"] <= 20
    ranking["in_rfe_top20"] = ranking["rfe_position"] <= 20
    ranking.to_csv(OUT / "tbl_feature_selection_ranking.csv", index=False)

    # side-by-side view of the two top-20 lists, for the report
    side = pd.DataFrame({
        "rank": range(1, 21),
        "mi_feature": mi_list[:20],
        "rfe_feature": rfe_list[:20],
    })
    side["shared"] = side["mi_feature"] == side["rfe_feature"]
    side.to_csv(OUT / "tbl_feature_selection_overlap.csv", index=False)

    print("\n" + table.to_string(index=False))
    fig_name = selection_figure(table)

    # --- 5. what does dropping to 10 features cost? --------------------
    full_row, top20_row, top10_row = rows[0], rows[1], rows[2]
    deltas = {
        "top20_vs_full": {k: round(top20_row[k] - full_row[k], 4)
                          for k in ["accuracy", "balanced_accuracy", "f1", "roc_auc"]},
        "top10_vs_full": {k: round(top10_row[k] - full_row[k], 4)
                          for k in ["accuracy", "balanced_accuracy", "f1", "roc_auc"]},
    }
    for k in ["premium_recall", "standard_recall", "premium_precision", "standard_precision"]:
        deltas["top20_vs_full"][k] = round(top20_row[k] - full_row[k], 4)
        deltas["top10_vs_full"][k] = round(top10_row[k] - full_row[k], 4)
    print(f"\n  top-20 vs full: {deltas['top20_vs_full']}")
    print(f"  top-10 vs full: {deltas['top10_vs_full']}")

    metrics = {
        "n_rows": int(X.shape[0]),
        "n_features_raw": int(X.shape[1]),
        "n_hosts": int(len(np.unique(groups))),
        "premium_rate": round(float(y.mean()), 4),
        "premium_threshold_hkd": round(float(threshold), 2),
        "model": MODEL_NAME,
        "protocol": ("StratifiedGroupKFold(5) on host_id with GridSearchCV(GroupKFold(3)) "
                     "inside each outer fold, RANDOM_STATE=42; identical to "
                     "src/classification.py"),
        "selectors": {
            "mutual_information": "sklearn mutual_info_classif, random_state=42",
            "rfe": "sklearn RFE with RandomForestClassifier(n_estimators=200, "
                   "class_weight='balanced_subsample'), one feature eliminated per step",
            "categorical_handling": ("ordinal-encoded for ranking only; the cross-validation "
                                     "uses the original one-hot pipeline"),
        },
        "mi_top10": mi_list[:10],
        "mi_top20": mi_list[:20],
        "rfe_top10": rfe_list[:10],
        "rfe_top20": rfe_list[:20],
        "overlap": overlap,
        "overlap_all_features": full_overlap,
        "cv_fixed_subset": results,
        "cv_fold_local_mi": leakfree,
        "comparison_table": rows,
        "deltas": deltas,
        "figure": fig_name,
    }
    (OUT / "metrics_feature_selection.json").write_text(json.dumps(metrics, indent=2))
    print(f"\n  wrote outputs/tbl_feature_selection.csv, "
          f"outputs/tbl_feature_selection_ranking.csv, "
          f"outputs/tbl_feature_selection_overlap.csv, "
          f"outputs/metrics_feature_selection.json, figures/{fig_name}")
    print(f"  total {time.time() - t0:.0f}s")
    return metrics


if __name__ == "__main__":
    run()
