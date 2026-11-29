# Reproducibility check — running the project from a fresh clone

**By:** Ng Ming Hei (Task C)
**Date:** 29 November 2026
**What I tested on:** Windows 11, PowerShell, Python 3.13.14, git 2.43.0

## Why I did this

Everything in this repo so far has been run on one person's laptop, by one person. If the
marker clones it and it falls over, that is a much bigger problem than any missing feature.
So I cloned it into a brand new folder on this machine and followed the README from scratch,
without touching anything from the original working copy, to see where a first-time reader
would get stuck.

## What I ran

```bash
git clone https://github.com/pakco246/cds3004-hk-strr.git
cd cds3004-hk-strr
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt   # ~4 min
.venv\Scripts\python src/download_data.py                # ~10 s, 23.5 MB
.venv\Scripts\python src/run_all.py                      # 219 s
```

After that I also ran the optional step-4 commands (`src/build_report.py`,
`src/build_slides.py`, `tools/make_notebook.py`), because I wanted to be sure the deck and
report rebuild too — not just the analysis.

## The good news first

**The core pipeline works.** All four README commands ran clean, no errors, on a machine that
has never seen this repo before. `run_all.py` finished in 219 seconds and wrote all 15
figures, 16 tables and 4 metrics files.

I then checked the numbers the README quotes, against the regenerated `outputs/` and against
the rebuilt PDF. Every single headline number matched exactly:

| Claim in README | Regenerated value |
|---|---|
| 6,614 listings / 1,533 hosts | ✅ |
| 63.0% pro-host, 78.1% top-3 districts, 43.6% never reviewed | ✅ |
| price p75 = HK$918, 15.3% missing price | ✅ |
| k = 5, silhouette 0.310, ARI 0.739 (Ward) / 0.249 (DBSCAN) | ✅ |
| F1 0.748, ROC-AUC 0.925, random-fold F1 0.814, hold-out F1 0.778 | ✅ |
| 11,299 rules, top rule confidence 91.3%, lift 3.66 | ✅ |

I also ran `src/classification.py` twice on the same machine and diffed the two
`metrics_classification.json` byte-for-byte — identical. So the pipeline itself is
deterministic; the small differences I mention later are not randomness.

So the honest headline is: **a marker who follows the README literally will get the analysis
running and get the right numbers.** The problems I hit are in the auxiliary scripts that the
README never mentions, plus two places where the README is wrong in a way that makes correct
results look wrong.

---

## Problems, in the order I would fix them

### 1. `tools/audit_submission.py` crashes on a clean install — `pymupdf` is missing

This was the first thing that actually broke. `audit_submission.py` does `import pymupdf` in
three places, but `requirements.txt` doesn't list it:

```
requirements.txt:  pandas, numpy, scikit-learn, matplotlib, mlxtend, Pillow,
                    reportlab, python-pptx, nbformat, nbclient, ipykernel
```

So after a fresh `pip install -r requirements.txt`:

```
File "tools/audit_submission.py", line 97, in _pdf_text
    import pymupdf
ModuleNotFoundError: No module named 'pymupdf'
```

**Fix:** add `pymupdf>=1.24` to `requirements.txt`. (Small trap: the package was renamed —
the old one is `fitz`, the new one is `pymupdf`. The import in the code has to stay
`import pymupdf`.)

This one matters more than it looks, because `audit_submission.py` is our own pre-submission
check. It has clearly never been run in a clean environment.

### 2. `tools/audit_submission.py` crashes a second time if the submission ZIP isn't there

Even with `pymupdf` installed, the script assumes `CDS3004_GroupProject_Submission.zip`
already exists:

```
File "tools/audit_submission.py", line 82, in check_zip
    z = zipfile.ZipFile(ROOT / "CDS3004_GroupProject_Submission.zip")
FileNotFoundError: [Errno 2] No such file or directory
```

But the ZIP is in `.gitignore`, so a fresh clone will never have it. You have to run
`tools/package_submission.py` first.

**Fix:** guard it — if the ZIP is missing, print a warning telling you to run
`package_submission.py` first, rather than crashing.

### 3. `tools/mock_render.py` doesn't work on Windows — hardcoded macOS font paths

```python
FONT_PATHS = {
    False: "/System/Library/Fonts/Supplemental/Arial.ttf",
    True:  "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
}
```

On Windows:

```
File "PIL/ImageFont.py", line 891, in truetype
OSError: cannot open resource
```

Pillow doesn't ship a TrueType font of its own, so there's no fallback and it dies on the
first slide. This is listed in the README's folder tree, which makes it look runnable.

**Fix:** resolve the font through matplotlib instead — `findfont("DejaVu Sans")` — since
matplotlib is already a dependency and always installed. Or fall back to
`ImageFont.load_default()`.

The same macOS-only assumption shows up in `src/build_script.py:36` and
`src/build_my_part_script.py:35` (`/System/Library/Fonts/Supplemental/Arial Unicode.ttf`).
Those two happen to survive on Windows because they try a list of paths and fall back, but
the intent is clearly Mac-only.

### 4. `tools/fix_team_deck.py` and `tools/add_intro_conclusion.py` point at someone's Mac

Both of these have:

```python
COURSE = Path("/Users/parcochan/Library/CloudStorage/OneDrive/個人/LU/26-27/sem1/CDS3004 Data Mining/hk-strr-project")
```

That's an absolute path on one member's machine. Anywhere else:

```
File "shutil.py", line 453, in copy2
FileNotFoundError: [WinError 2] 找不到指定的文件
```

`tools/add_intro_conclusion_inplace.py` also writes its backup to `/tmp/`, which on Windows
resolves to `C:\tmp\` — which doesn't exist.

**Fix:** use `Path(__file__).resolve().parents[1]` for the repo root, and
`tempfile.gettempdir()` instead of `/tmp`. Honestly these three look like one-off scripts
from when the deck was being put together — if nobody needs them again, deleting them is
cleaner than fixing them.

### 5. The README's folder tree names a slides file that isn't actually in the repo

| README says | What's actually there |
|---|---|
| `slides/CDS3004_GroupProject_Presentation.pptx` | **Not committed.** What's in the repo is `CDS3004_GroupProject_Presentation_vB.pptx` (20 slides) and `CDS3004_TeamDeck_CORRECTED.pptx` (27 slides). The file the README names only exists after you run `src/build_slides.py`. |
| `figures/` — "all figures (PNG, 200 dpi)" | True for `fig01`–`fig15`, but the repo also ships `figB1`–`figB5`, which the README never mentions. They're made by `src/figures_b.py`, also never mentioned. |

**Fix:** correct the `slides/` line, and either mention `figures_b.py` / `build_slides_b.py` /
`build_script.py` in the tree or move them under a separate "other scripts" heading.

This is the most visible error in the README — it's the first thing a marker will notice.

### 6. `f1` is in the JSON, but not where you'd expect it

The task asked me to check that `outputs/metrics_classification.json` contains `"f1": 0.7476`.
It does — but only nested inside `nested_cv`:

```
top-level keys: n_rows, n_features, n_hosts, premium_threshold_hkd, premium_rate,
                validation, nested_cv, best_model, best_params, holdout,
                confusion_matrix, classification_report, top_features
```

There is **no top-level `"f1"` key**. The 0.7476 is the gradient-boosting row of
`nested_cv`; the hold-out F1 is separately at `holdout.f1` (0.7778). If you (or a marker)
writes `json.load(...)["f1"]` you get a `KeyError` and you'd think the number was missing.

`outputs/metrics_eda.json` is fine — `"n_listings": 6614` is right there at the top level.

**Fix:** either document the exact path, or add a flat summary block to
`metrics_classification.json` (e.g. `"best_model_f1": 0.7476`). The README's results table
also quotes ~15 numbers without saying which file each one lives in — `docs/SUBMISSION_CHECKLIST.md`
§5 has a good "claim → file" table, but the README doesn't point to it.

### 7. A clean run leaves `git status` dirty — `metrics_all.json` isn't gitignored

Right after step 3:

```
?? outputs/metrics_all.json
```

`run_all.py` writes it, but `.gitignore` doesn't cover it. `docs/SUBMISSION_CHECKLIST.md` says
"Every figure is regenerated by `python src/run_all.py`", so a marker who runs the pipeline
and then commits will either accidentally commit a new file or wonder if they're meant to.

**Fix:** add `outputs/metrics_all.json` to `.gitignore`, or commit it on purpose.

### 8. A clean install doesn't reproduce the committed `outputs/` exactly

After `run_all.py`, nine committed files show as modified:

```
 M figures/fig10_model_comparison.png
 M figures/fig13_roc.png
 M outputs/metrics_classification.json
 M outputs/metrics_rules.json
 M outputs/tbl_feature_importance.csv
 M outputs/tbl_holdout_predictions.csv
 M outputs/tbl_model_comparison.csv
 M outputs/tbl_rules_budget.csv
 M outputs/tbl_rules_premium.csv
```

This is **not** randomness — I confirmed that by running the classification twice and getting
identical output. It's version drift. `requirements.txt` uses `>=` with no upper bound, so
`pip install` gave me pandas 3.1.1, numpy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2,
mlxtend 0.25.0 — but the committed outputs were clearly made with older versions
(pandas 2.x / numpy 1.x era).

What actually changed:

| | committed | fresh install |
|---|---|---|
| Random forest F1 | 0.7443 | 0.7430 |
| Random forest accuracy | 0.8735 | 0.8715 |
| Decision tree random-fold F1 | 0.7418 | 0.7469 |

The headline numbers are stable (0.7476, 0.778, 11,299, 6,614 all reproduce exactly), so the
report and deck are unaffected. But the mid-table numbers drift by ~0.001–0.005 and the PNGs
change bytes.

**Fix:** cap the versions in `requirements.txt`, e.g.

```
pandas>=2.0,<3.0
numpy>=1.24,<3.0
scikit-learn>=1.3,<2.0
matplotlib>=3.7,<4.0
```

and add a line to the README saying the committed outputs were generated with a particular
set of versions, so a small difference in the third decimal is expected and not a bug.

### 9. `tools/make_notebook.py` works but looks like it exploded

The README's step 4 lists this next to two 7-second commands, which is misleading — it
re-runs the whole analysis inside the notebook and took ~6 minutes on my machine. Before the
success line it also prints about twenty of these:

```
File ".../joblib/externals/loky/backend/resource_tracker.py", line 386, in main
    del cache[rtype][name]
KeyError: 'C:\\Users\\...\\joblib_memmapping_folder_10988_...'
```

The notebook is actually fine — 23 cells, all code cells produced output, 50 outputs total.
The KeyErrors are a known joblib/loky teardown race on Windows when `n_jobs=-1` memmaps are
cleaned up. But to a first-time reader it looks like a crash, and I'd have stopped reading
there.

**Fix:** silence the joblib `resource_tracker` noise, or set `n_jobs=1` on the notebook path.

### 10. `docs/agent_trajectories.md` is still the blank template

Running the audit after fixing the two crashes above:

```
FAIL   no unresolved placeholders     5 × date in trajectory log
```

The file still has five literal `[date]` placeholders and every member's row is still
`[Agent / harness]` / `[Trajectory link or file]` / `[Actual contribution evidenced]`.

That's expected — it's our own remaining assignment, and `docs/SUBMISSION_CHECKLIST.md`
lists it under "Fill in the personal details". But two things are worth noting: the README's
"Team and contributions" table already has real names and IDs and links to
`docs/agent_trajectories.md` as if it were complete, and our own pre-submission gate is
currently red on this check.

### 11. Smaller things worth knowing

- **The notebook in the repo was executed on someone else's Mac** and still contains
  `project root : /Users/parcochan/Library/CloudStorage/...` in its output. Not a functional
  problem (the README says the notebook is already executed), but it exposes a member's
  folder structure and looks sloppy if a marker opens it. Re-running
  `tools/make_notebook.py` on the final machine fixes it.
- **`src/figures_b.py` has a dead function.** `fig_map_wide()` is defined *after* the
  `if __name__ == "__main__":` block, so `python src/figures_b.py` only produces figB1–figB4,
  never figB5 — even though `figB5_map_wide.png` is committed and
  `tools/fix_team_deck.py` needs it. If anyone regenerates the figures they'll silently lose
  it.
- **`src/` has six files the README never mentions**: `figures_b.py`, `build_slides_b.py`,
  `build_script.py`, `build_my_part_script.py`, `build_compat_note.py`, `script_b.py`. They
  all run, but they overwrite committed artefacts (`slides/…_vB.pptx`,
  `script/…_Script_vB.pdf`, `figures/figB*.png`) with byte-different versions.
- **No Python version is stated anywhere.** The project was built on 3.12 (the notebook
  metadata says so). It ran fine on my 3.13, but a reader doesn't know what to install.
- **`requirements.txt` has no `python_requires` floor** for the same reason.
- **The README's runtime claim is right** — 219 s for `run_all.py` is genuinely "about 4
  minutes". But `pip install` (~4 min) and `make_notebook.py` (~6 min) aren't mentioned at all,
  and those are actually the slow steps.

---

## Which of these would stop a marker from running the code at all?

**None of them.** All four commands in the README's "Reproduce" section passed on a clean
Windows machine with a fresh virtual environment. A marker following the README literally
gets the analysis running and gets the right numbers.

What could stop them is the two things that aren't failures but *look* like failures:

- the nested `f1` (finding 6) — the number is there, but a marker who greps for `"f1"` at the
  top level won't find it
- the nine modified files after `run_all.py` (finding 8) — the marker will think they broke
  something, when really it's just unpinned dependencies

And the three auxiliary scripts that do hard-crash (findings 1–4) are ones the README never
tells anyone to run, so they only matter to us.

## Priority summary

| # | Fix | Where | Blocks the marker? |
|---|---|---|---|
| 1 | Add `pymupdf>=1.24` | `requirements.txt` | No — but breaks `audit_submission.py` |
| 2 | Handle missing ZIP gracefully | `tools/audit_submission.py` | No — same script |
| 3 | Cross-platform font lookup | `tools/mock_render.py` | No |
| 4 | Resolve paths from the repo, use `tempfile.gettempdir()` | `tools/fix_team_deck.py`, `tools/add_intro_conclusion*.py` | No |
| 5 | Fix the folder tree | `README.md` | No, but it's the visible error |
| 6 | Expose `f1` at top level or document the path | `outputs/metrics_classification.json` / `README.md` | No, but makes a number look missing |
| 7 | Gitignore `metrics_all.json` | `.gitignore` | No |
| 8 | Cap library versions + explain the drift | `requirements.txt` / `README.md` | No, but makes correct output look wrong |
| 9 | Silence the joblib noise | `tools/make_notebook.py` | No, but looks like a crash |
| 10 | Fill in the trajectories | `docs/agent_trajectories.md` | Course requirement, not code |
| 11 | State the Python version, add a "where each number lives" table, fix `fig_map_wide()`, document or remove the six extra scripts | README / `src/figures_b.py` | No |

**Short version: the README works.** If we fix items 1–6 and 8, there's basically nothing
left that could trip up someone running this for the first time.
