"""Predicting premium listings, with host-group-aware nested cross-validation.

Why this file is careful about validation
-----------------------------------------
1,194 hosts own the 5,603 priced listings, so one host contributes ~4.7 rows.
If folds are drawn at random, the same host appears in training and test and
the score is inflated. The primary estimate therefore uses
StratifiedGroupKFold on host_id (a listing is always predicted by a model that
has never seen that host), with hyper-parameters tuned inside each outer fold
on a grouped inner split. The random-fold estimate is reported alongside it so
the size of the leakage can be quantified.
"""
from __future__ import annotations

import json
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             classification_report, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import (GridSearchCV, GroupKFold, GroupShuffleSplit,
                                     StratifiedGroupKFold, StratifiedKFold,
                                     cross_val_predict)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from config import FIG, OUT, PALETTE, PLOT_RC, RANDOM_STATE, TEST_SIZE
from data import add_premium_label, load_listings, modelling_matrix

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)
plt.rcParams.update(PLOT_RC)

MODEL_ZOO = {
    "Logistic regression": {
        "est": LogisticRegression(max_iter=3000, class_weight="balanced",
                                  random_state=RANDOM_STATE),
        "grid": {"clf__C": [0.1, 1.0, 10.0]},
        "scale": True,
    },
    "Decision tree": {
        "est": DecisionTreeClassifier(class_weight="balanced", random_state=RANDOM_STATE),
        "grid": {"clf__max_depth": [4, 6, 10], "clf__min_samples_leaf": [1, 10, 30]},
        "scale": False,
    },
    "Random forest": {
        "est": RandomForestClassifier(n_estimators=400, class_weight="balanced_subsample",
                                      n_jobs=-1, random_state=RANDOM_STATE),
        "grid": {"clf__max_depth": [None, 12], "clf__min_samples_leaf": [1, 5]},
        "scale": False,
    },
    "Gradient boosting": {
        "est": HistGradientBoostingClassifier(random_state=RANDOM_STATE),
        "grid": {"clf__learning_rate": [0.05, 0.1], "clf__max_leaf_nodes": [15, 31]},
        "scale": False,
    },
}


def make_pipeline(est, num_cols, cat_cols, scale: bool) -> Pipeline:
    num_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    pre = ColumnTransformer([
        ("num", Pipeline(num_steps), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False,
                              min_frequency=0.01), cat_cols),
    ])
    return Pipeline([("pre", pre), ("clf", est)])


def evaluate(y_true, y_pred, y_proba) -> dict:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
    }


def nested_group_cv(pipe, X, y, groups, grid, name) -> tuple[dict, np.ndarray, np.ndarray]:
    """Outer StratifiedGroupKFold(5); inner GroupKFold(3) for tuning only."""
    outer = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    oof_pred = np.zeros(len(y), dtype=int)
    oof_proba = np.zeros(len(y), dtype=float)
    chosen = []
    for tr, te in outer.split(X, y, groups):
        search = GridSearchCV(pipe, grid, cv=GroupKFold(n_splits=3), scoring="f1",
                              n_jobs=-1, refit=True)
        search.fit(X.iloc[tr], y.iloc[tr], groups=groups[tr])
        oof_pred[te] = search.predict(X.iloc[te])
        oof_proba[te] = search.predict_proba(X.iloc[te])[:, 1]
        chosen.append(search.best_params_)
    res = evaluate(y, oof_pred, oof_proba)
    res["chosen_params"] = chosen
    return res, oof_pred, oof_proba


def listing_level_cv(pipe, X, y) -> float:
    """Random 5-fold CV: the same host may appear in train and test."""
    pred = cross_val_predict(pipe, X, y, cv=StratifiedKFold(5, shuffle=True,
                                                            random_state=RANDOM_STATE),
                             method="predict", n_jobs=-1)
    return round(float(f1_score(y, pred)), 4)


def model_comparison_figure(results: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(9.8, 4.6))
    metrics = ["accuracy", "balanced_accuracy", "f1", "roc_auc"]
    x = np.arange(len(results))
    width = 0.2
    for i, m in enumerate(metrics):
        ax.bar(x + i * width, results[m], width, label=m, color=PALETTE[i % len(PALETTE)])
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(results["model"], rotation=12)
    ax.set_ylim(0.45, 1.0)
    ax.set(title="Nested, host-grouped cross-validation (5 outer x 3 inner folds)",
           ylabel="Score")
    ax.legend(ncol=4, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.18))
    fig.savefig(FIG / "fig10_model_comparison.png")
    plt.close(fig)
    return "fig10_model_comparison.png"


def confusion_figure(cm: np.ndarray, name: str) -> str:
    fig, ax = plt.subplots(figsize=(4.6, 4))
    im = ax.imshow(cm, cmap="Blues")
    for (i, j), v in np.ndenumerate(cm):
        ax.text(j, i, f"{v:,}", ha="center", va="center", fontsize=13,
                color="white" if v > cm.max() * 0.55 else "black")
    ax.set(xticks=[0, 1], yticks=[0, 1],
           xticklabels=["Standard", "Premium"], yticklabels=["Standard", "Premium"],
           xlabel="Predicted", ylabel="Actual",
           title=f"Hold-out confusion matrix — {name}\n(hosts never seen in training)")
    ax.grid(False)
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.savefig(FIG / "fig11_confusion_matrix.png")
    plt.close(fig)
    return "fig11_confusion_matrix.png"


def importance_figure(imp: pd.DataFrame) -> str:
    top = imp.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5.2))
    ax.barh(top["feature"], top["importance"], color=PALETTE[0])
    ax.set(title="Permutation importance — what actually drives the premium",
           xlabel="Drop in ROC-AUC when the feature is shuffled")
    fig.savefig(FIG / "fig12_feature_importance.png")
    plt.close(fig)
    return "fig12_feature_importance.png"


def roc_figure(curves: dict) -> str:
    fig, ax = plt.subplots(figsize=(5.8, 4.9))
    for i, (name, (fpr, tpr, auc)) in enumerate(curves.items()):
        ax.plot(fpr, tpr, lw=2, color=PALETTE[i % len(PALETTE)],
                label=f"{name} (AUC {auc:.3f})")
    ax.plot([0, 1], [0, 1], ls=":", color="grey")
    ax.set(title="ROC — out-of-fold, unseen-host predictions",
           xlabel="False positive rate", ylabel="True positive rate")
    ax.legend(fontsize=8.5, loc="lower right")
    fig.savefig(FIG / "fig13_roc.png")
    plt.close(fig)
    return "fig13_roc.png"


def run() -> dict:
    print("[CLASSIFICATION]")
    df = load_listings()
    df, threshold = add_premium_label(df, 0.75)
    X, y, num_cols, cat_cols = modelling_matrix(df)
    groups = df.loc[X.index, "host_id"].to_numpy()
    print(f"  {X.shape[0]:,} listings x {X.shape[1]} raw features | "
          f"{len(np.unique(groups)):,} hosts | premium rate {y.mean():.1%} "
          f"(cut-off HK${threshold:,.0f})")

    # hold-out: split by host, so the test hosts are genuinely new
    gss = GroupShuffleSplit(n_splits=1, test_size=TEST_SIZE, random_state=RANDOM_STATE)
    tr_idx, te_idx = next(gss.split(X, y, groups))
    X_tr, X_te = X.iloc[tr_idx], X.iloc[te_idx]
    y_tr, y_te = y.iloc[tr_idx], y.iloc[te_idx]

    rows, curves = [], {}
    for name, spec in MODEL_ZOO.items():
        pipe = make_pipeline(spec["est"], num_cols, cat_cols, spec["scale"])
        res, pred, proba = nested_group_cv(pipe, X, y, groups, spec["grid"], name)
        lvl = listing_level_cv(make_pipeline(spec["est"], num_cols, cat_cols, spec["scale"]),
                               X, y)
        rows.append({"model": name, **res,
                     "listing_level_cv_f1": lvl,
                     "leakage_gap_f1": round(lvl - res["f1"], 4)})
        fpr, tpr, _ = roc_curve(y, proba)
        curves[name] = (fpr, tpr, res["roc_auc"])
        print(f"  {name:20s} grouped F1={res['f1']:.3f} AUC={res['roc_auc']:.3f} "
              f"| random-fold F1={lvl:.3f} (gap {lvl - res['f1']:+.3f})")

    results = pd.DataFrame(rows)
    results.to_csv(OUT / "tbl_model_comparison.csv", index=False)
    model_comparison_figure(results)
    roc_figure(curves)

    best_name = results.loc[results["f1"].idxmax(), "model"]
    print(f"  best model by grouped nested F1: {best_name}")

    # ---- final model on the host-disjoint hold-out
    spec = MODEL_ZOO[best_name]
    grid = GridSearchCV(make_pipeline(spec["est"], num_cols, cat_cols, spec["scale"]),
                        spec["grid"], cv=GroupKFold(n_splits=3), scoring="f1",
                        n_jobs=-1, refit=True)
    grid.fit(X_tr, y_tr, groups=groups[tr_idx])
    final = grid.best_estimator_
    y_pred = final.predict(X_te)
    y_proba = final.predict_proba(X_te)[:, 1]
    holdout = evaluate(y_te, y_pred, y_proba)
    cm = confusion_matrix(y_te, y_pred)
    confusion_figure(cm, best_name)
    report_txt = classification_report(y_te, y_pred,
                                       target_names=["Standard", "Premium"], digits=3)

    perm = permutation_importance(final, X_te, y_te, n_repeats=8,
                                  random_state=RANDOM_STATE, scoring="roc_auc", n_jobs=-1)
    imp = (pd.DataFrame({"feature": X_te.columns,
                         "importance": perm.importances_mean,
                         "std": perm.importances_std})
           .sort_values("importance", ascending=False))
    imp.to_csv(OUT / "tbl_feature_importance.csv", index=False)
    importance_figure(imp)

    demo = X_te.copy()
    demo["actual_premium"] = y_te.values
    demo["price"] = df.loc[X_te.index, "price"].values
    demo["P(premium)"] = y_proba.round(3)
    demo["predicted"] = y_pred
    demo_out = (demo[["price", "actual_premium", "P(premium)", "predicted"]]
                .sort_values("P(premium)", ascending=False).head(10).round(2))
    demo_out.to_csv(OUT / "tbl_holdout_predictions.csv")

    metrics = {
        "n_rows": int(X.shape[0]),
        "n_features": int(X.shape[1]),
        "n_hosts": int(len(np.unique(groups))),
        "premium_threshold_hkd": round(threshold, 2),
        "premium_rate": round(float(y.mean()), 4),
        "validation": {
            "primary": "StratifiedGroupKFold(5) on host_id, GridSearchCV(GroupKFold(3)) inside each fold",
            "comparison": "random StratifiedKFold(5) at listing level (same host can appear in both folds)",
        },
        "nested_cv": results.to_dict(orient="records"),
        "best_model": best_name,
        "best_params": grid.best_params_,
        "holdout": holdout,
        "confusion_matrix": cm.tolist(),
        "classification_report": report_txt,
        "top_features": imp.head(8).round(4).to_dict(orient="records"),
    }
    (OUT / "metrics_classification.json").write_text(json.dumps(metrics, indent=2))
    (OUT / "classification_report.txt").write_text(report_txt)
    print(f"  hold-out ({best_name}, unseen hosts): F1={holdout['f1']:.3f} "
          f"AUC={holdout['roc_auc']:.3f} acc={holdout['accuracy']:.3f}")
    print(report_txt)
    return metrics


if __name__ == "__main__":
    run()
