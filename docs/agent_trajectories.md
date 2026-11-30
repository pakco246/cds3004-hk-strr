# Agent-use trajectories — CDS3004 Group Project

**Submission requirement.** The course asks for *each member's own* agent-use history, and grades
the project on documented human–agent collaboration: *what the agent did → what the human decided →
how the result was verified*. GitHub commits and these trajectories are also used to gauge each
student's workload inside the group.

**Status:** members **1 (Wong Ho Man)**, **2 (Tsang Hau Him)**, **3 (Tam Cheuk Ting)**, **4 (Chan Pak
Hung)** and **5 (Ng Ming Hei)** are complete. Each entry describes work that person actually did —
a single shared link for the group does not demonstrate individual contribution.

---

## 1. Members

| # | Member | Student ID | Harness / model | Trajectory | Contribution evidenced |
|---|---|---|---|---|---|
| 1 | **Wong Ho Man (Leader)** | **4298590** | **Cursor · `grok-4.7`** | **`docs/trajectories/homan-predict-tool.md`** (30 Nov 2026) · [`group message (MD)`](trajectories/homan-group-message.md) · [`group message (PDF)`](trajectories/homan-group-message.pdf) · branch `homan-predict-script` | Deliverable prediction tool `src/predict.py`: scores a raw listing for the premium tier using the report's final model; rebuilt feature rows verified identical to the pipeline's on 1,017 real listings (0 mismatches) |
| 2 | **Tsang Hau Him** | **4456439** | **Cursor · `grok-4.7`** | **`docs/trajectories/hauhim-feature-selection.md`** (30 Nov 2026) · branch `hauhim-feature-selection-2026-11-30` | Formal feature-selection stage for RQ3: mutual-information and random-forest RFE selectors, their overlap, and the same nested host-grouped CV re-run on the top-20 and top-10 subsets (Tables 4.6–4.7, Figure 10) |
| 3 | **Tam Cheuk Ting** | **4455966** | **Cursor · MiniMax-M3.1-Flash** | **`docs/trajectories/tam-cheuk-ting-independent-verification.md`** (30 Nov 2026) · [`group message (MD)`](trajectories/tam-cheuk-ting-group-message.md) · [`group message (PDF)`](trajectories/tam-cheuk-ting-group-message.pdf) | Independent verification of three headline numbers, recomputed from `data/raw/` without reading `outputs/` — all three match |
| 4 | **Chan Pak Hung** | **4166955** | **DeepSeek Harness · `deepseek-flash`** | **`docs/trajectories/chan-pak-hung-agent-session.md`** (session `session-5249fac8-7ba9-4f42-90bb-18bab4d0caf1`, 12–27 Nov 2026, 22 instructions, 363 tool calls) | Data pipeline, clustering / classification / rule mining, evaluation design, report and deck production, verification |
| 5 | **Ng Ming Hei** | **4034009** | **GitHub Copilot** | **[Copilot share link](https://copilot.cloud.microsoft/chat/share/eyJzaGFyZUlkIjoiMTdkOTNmNzMtZGI2ZC00NDExLWJkNGEtZWI4YmM2YmE1YzZlIiwiY29udmVyc2F0aW9uSWQiOiI4YTkxMTRlYi1mYjhjLTQ0NGMtODViYS1hYjQzODVhMDQ4NjcifQ%3D%3D))** · `docs/problem list new user.md` | Reproducibility audit: cloned the repo on a different machine and followed the README from scratch; eleven findings |

---

## 2. Member 1 — Wong Ho Man (4298590)

**Question I was working on:** the rubric has a line for a **deliverable model**, and the report only
published six rows of prediction output in an appendix. That is a table, not a tool — nobody outside the
group could take the model and use it. I wanted to turn the analysis's final classifier into something
that takes one real listing and returns the probability that it is a premium listing, without touching
the report, the notebook, or any existing script.

**Agent(s) used:** Cursor (desktop), model `grok-4.7`. Branch `homan-predict-script` off `main`.

**Trajectory:** [`docs/trajectories/homan-predict-tool.md`](trajectories/homan-predict-tool.md)

**Messages sent back to the group:** [`docs/trajectories/homan-group-message.md`](trajectories/homan-group-message.md)
· [`PDF`](trajectories/homan-group-message.pdf) — the copy-paste handover message (the tool, the
output, the missing-field decision and the verification), generated from one source by
`src/build_group_message.py` so the Markdown and the PDF cannot drift apart.

**What the agent did**

- Read `src/data.py`, `src/classification.py` and `src/config.py`, and identified the final model as the
  **Gradient boosting** row (highest grouped nested-CV F1 = 0.7476), fitted on a host-disjoint 80/20
  `GroupShuffleSplit` with `GridSearchCV(cv=GroupKFold(3), scoring="f1")` selecting
  `learning_rate=0.1`, `max_leaf_nodes=15`.
- Wrote `src/predict.py` — one new file, no existing file modified. It re-derives the hyper-parameters
  by re-running the same grid search rather than hard-coding them, rebuilds a single listing's feature row
  through the same `_amenity_frame` / `_parse_bathrooms` / median-fill rules as `src/data.py`, exposes
  `predict_premium(listing) -> float` and `predict_with_report(listing) -> dict`, and has a main block
  that scores three real listings from `data/raw` and exits 0.
- Wrote a throwaway comparison script that rebuilds the feature row for 1,017 random real listings and
  checks all 48 columns against the row `src/data.py::modelling_matrix` produces for the same listing.

**What I decided (not the agent)**

- **Which fields are required.** The agent's first draft required eleven fields, including `name` and
  `description`. I reduced it to seven that are always present and always meaningful
  (`room_type`, `accommodates`, `district`, `amenities`, `host_listings`, `availability_365`,
  `number_of_reviews`). Requiring the copy is wrong for the use case — a host asking "would my listing be
  premium?" has not written the description yet, and `data.py` itself treats a missing name as length 0.
- **How missing fields are handled — the decision the brief asked me to make.** Two different situations,
  two different answers. A *required* field the caller omitted makes the call **raise**
  `MissingFieldError`, naming every missing field at once, because a tool that silently invents a district
  is worse than one that refuses to answer. An *optional* field falls back to one explicitly documented
  value, and every fallback that fires is **reported back** in `predict_with_report()["notes"]` — nothing
  is imputed invisibly. A field the *dataset itself* leaves blank (the review scores, missing for the
  43.6% of listings with no reviews) takes the median, because `src/data.py` already does that and the
  missingness is itself a signal: `has_review_scores = 0` plus the "never reviewed" treatment is what the
  model learned from, and the report's own rule-mining says "never reviewed" predicts the budget tier.
- **To refuse the price-derived columns rather than drop them.** `price`, `price_log`,
  `price_per_person`, `price_quote_*`, `estimated_revenue_l365d` and `premium` raise an error. Silently
  dropping them would let a caller believe the price had been used, which turns a leak into an invisible
  bug. `modelling_matrix` excludes the same columns; the refusal makes that guard visible at the API
  boundary.
- **Which three listings to demo.** The agent first picked the cheapest and dearest rows (HK$0.73 and
  HK$150,100). Both are outliers and made the tool look like it had memorised extremes. I asked for the
  10th percentile, the row nearest the cut-off, and the 90th percentile.

**How I verified the result**

- The rebuilt feature row equals the pipeline's row: **1,017 real listings checked, 0 cell mismatches**
  across all 48 columns. A prediction tool whose row differs from the training row would be worthless
  however good its accuracy looked.
- End-to-end on real listings — P10 HK$172.35 → P = 0.002 Standard; cut-off row HK$918.00 → P = 0.615
  Premium; P90 HK$1,600 → P = 0.968 Premium — all three correct, exit code 0.
- The error paths exercised deliberately: a listing missing five required fields raises naming all five;
  passing `price` raises the leakage error.
- `git diff main --stat` is empty and `git status` shows only `src/predict.py` as new.

**What went wrong, and how we fixed it**

- **NaN was not treated as missing.** The first draft checked `raw.get(key) is None`, but the raw CSV
  stores blanks as **NaN** — so a listing with no review score was read as *having* one. The comparison
  script caught it as 123 mismatching `has_review_scores` cells out of 240 rows.
- **`0` was swallowed by `or`.** `availability_365 = _as_float(...) or 365.0` rewrote a legitimate `0` —
  a host who blocks every night of the year — to 365, the opposite of the truth. The prediction still
  looked reasonable, which is exactly why reading the code would not have found it; the comparison script
  did.
- **Optional fields raised `KeyError` instead of falling back**, so a minimal listing crashed the tool.
- **`bathrooms` came back NaN** where `bathrooms_text` was NaN. The raw file's `bathrooms` column is
  100% empty — only the text column carries information — which is why `data.py` parses the text and
  median-fills the remainder.

---

## 3. Member 4 — Chan Pak Hung (4166955)

**Question I was working on.** How do we turn one public Inside Airbnb snapshot into a defensible
data-mining study of Hong Kong's short-term rental market — and how do I know the numbers are right?

**Agent(s) used.** DeepSeek Harness (desktop app, "standard" preset), model `deepseek-flash`.
Session id `session-5249fac8-7ba9-4f42-90bb-18bab4d0caf1`, running 12–27 November 2026.

**Trajectory.** [`docs/trajectories/chan-pak-hung-agent-session.md`](trajectories/chan-pak-hung-agent-session.md)
— a condensed chronological log: every project-work instruction I typed (verbatim) and every tool
call the agent made, grouped by day, with a summary of the work packages. The artefacts it produced
are committed in `src/`, `outputs/`, `figures/`, `report/` and `slides/`. Harness-injected context,
reasoning traces and raw tool output are excluded.

**What the agent did**

- Read the twelve course PDFs and extracted what the group project actually requires (rubric,
  deadlines, submission list).
- Located and downloaded the Inside Airbnb Hong Kong snapshot — 6,614 listings, 1,533 hosts,
  2.41 M calendar-day records and 122,715 reviews — via `src/download_data.py`.
- Wrote `src/data.py`: price strings to floats, bathroom text to numbers, amenities to 20 canonical
  buckets, calendar aggregated to an open rate, and a hard guard so no price-derived column can be
  used as a predictor.
- Ran the three analyses: K-Means / Ward / DBSCAN with silhouette-based k selection; four
  classifiers under nested, host-grouped cross-validation; Apriori rule mining.
- Produced all twenty figures and every table in `outputs/`, then generated the report PDF, two
  presentation decks and the four-minute speaking script from those outputs.
- Wrote `tools/audit_submission.py`, which re-checks the numbers printed in the decks against
  `outputs/`.

**What I decided (not the agent)**

- The four research questions and the policy framing; the project is about supply structure, not
  about predicting prices in general.
- The target definition: premium = upper quartile of the priced listings (HK$918), not an absolute
  amount, because median prices differ fivefold across districts.
- k = 5 for the segmentation, after seeing that the silhouette curve was flat between 3 and 6 — the
  number had to be defensible, not merely maximal.
- **To reject the agent's first evaluation design.** It produced a random 5-fold CV because that is
  the default; I required a split grouped on `host_id` instead.
- To report 0.748 rather than 0.814, and to make the size of that gap a result rather than a
  footnote.
- To edit my groupmate's deck in place rather than generate a new file for every change, and to add
  to slide 24 without deleting anything.
- To leave the OLA enforcement table out of the report, because neither I nor the agent could find a
  source for it.

**How I verified the result**

- Recomputed the headline statistics from the raw CSVs through `src/data.py` and compared them with
  `outputs/metrics_*.json` before quoting them anywhere.
- Ran `tools/audit_submission.py`: 22 claim-by-claim checks of the deck against the computed
  outputs. This is how six incorrect numbers in a teammate's deck were found — a priced-listings
  base of 5,408 instead of 5,603, a room mix whose "entire homes" count exceeded the number of
  entire homes that even have a price, and four derived statistics of the same kind.
- Re-ran the whole pipeline end to end to confirm that every figure and table regenerates from the
  scripts alone.
- Spot-checked individual listings against the raw scrape to confirm the price and amenity parsing.

**What went wrong, and how we fixed it**

- *The evaluation was flattering.* The agent's first version reported F1 = 0.814. I noticed the
  fold scores were unstable, traced it to listings from the same host sitting on both sides of the
  split, and replaced the protocol with StratifiedGroupKFold on `host_id` (tuning inside each fold
  on a grouped inner split). The honest number is 0.748, confirmed at 0.778 on a set of hosts held
  out entirely. It became Table 4.3 and the closing line of the presentation.
- *The build environment was not reproducible.* Mid-project, the local Python library directory lost
  files and the deck/report builders stopped importing. I moved those dependencies into a
  project-local `.pylib` and pinned them in `requirements.txt`, so a rebuild is one command.
  Ng Ming Hei's audit (section 3) later showed the same class of problem from a different machine.
- *A teammate's deck had numbers that did not come from the analysis.* Rather than trust or rewrite
  it, I verified every claim against the outputs and corrected only what was wrong, keeping their
  design.

---

## 4. Member 3 — Tam Cheuk Ting (4455966)

**Question I was working on:** are the report's headline numbers actually right? Every figure in the
report comes out of the same pipeline, so if that pipeline has a silent bug, nobody inside the group
would find it. I wanted to recompute three of them from the raw snapshot without looking at
`outputs/` at all.

**Agent(s) used:** Cursor (desktop), model `miniMax-M3.1-Flash`.

**Trajectory:** [`docs/trajectories/tam-cheuk-ting-independent-verification.md`](trajectories/tam-cheuk-ting-independent-verification.md)
— the method, the intermediate tables, the alternative definitions I tested, and the verdict.

**Messages sent back to the group:** [`docs/trajectories/tam-cheuk-ting-group-message.md`](trajectories/tam-cheuk-ting-group-message.md)
· [`PDF`](trajectories/tam-cheuk-ting-group-message.pdf) — the two copy-paste messages (numbers, then method).

**What the agent did**

- Cloned the repo fresh, fetched the Inside Airbnb HK snapshot with `python src/download_data.py`
  (23.5 MB into `data/raw/`), and wrote a single throwaway script **outside** the repository that
  reads only the raw listings CSV.
- Recomputed the three quantities from scratch: the pro-host share, the usable-price count, and the
  full K-Means segmentation (ten features, `random_state=42`, `StandardScaler`, k sweep by
  silhouette, segments relabelled cheapest-first by median price).
- Tested each headline number against alternative plausible definitions — `count >= 10` versus
  `clip(lower=1) >= 10` versus `groupby("host_id").size() >= 10`; "price parsed" versus
  "price parsed and > 0"; the priced base cross-checked against `calendar.csv.gz` — so that a match
  could not be an artefact of one lucky parsing choice.
- Ran a set of extra spot-checks beyond the three asked for: 1,533 hosts, 4.31 listings per host,
  the 344-listing largest account, the price median/mean/p95/max, the HK$918 premium cut-off and
  its 25.1% share, and the 43.6% never-reviewed figure.

**What I decided (not the agent)**

- To treat "usable nightly price" as strictly *parsed and positive*, even though the two sets turned
  out to be identical here, so the number would not rest on an unstated assumption about zero
  prices.
- To check the segmentation against the **whole** five-segment table (n, share, medians, pro-host
  share, superhost share), not just the cheapest segment. A single matching segment could be luck;
  five matching segments is a reproduction.
- To note the denominator explicitly for value 3: 33.1% is the share of the 5,603 *priced*
  listings; against all 6,614 listings the same segment is 28.0%. The report's choice is the right
  one, but it should be stated.
- Not to fix the one discrepancy I found on my own initiative. "Top 1% of hosts hold 36.2%" is
  correct for a top-15-hosts convention but 37.0% for top-16, so it is a rounding-boundary
  artefact rather than an error — worth a footnote in the report, not a silent change.

**How I verified the result**

- Compared the recomputed segment table against the committed `outputs/tbl_segment_profiles.csv`
  **after** computing, never before: n, share, median price, pro-host share and superhost share all
  agree row for row.
- Confirmed the silhouette reproduces: 0.3097 (k = 5 maximises; curve flat between k = 3 and 6), i.e.
  the report's 0.310.
- Cross-checked the priced base against a second file: all 6,614 ids appear in `calendar.csv.gz`, and
  the intersection with "price parsed" is exactly 5,603 — so the base is not a side-effect of a join
  that dropped rows.

**What went wrong, and how we fixed it**

- One number did not reproduce exactly, and I did not want to wave it through: the report's "top 1%
  of hosts hold 36.2%" only holds if "1%" is rounded *down* to 15 of 1,533 hosts. Taking
  `ceil(15.33) = 16` gives 37.0%. I traced it to the rounding boundary rather than to the data, and
  reported it as a footnote item instead of quietly changing a number I was only supposed to verify.
- The one genuine risk in this kind of check is verification bias: reading `outputs/` first and then
  "confirming" it. I kept `outputs/` closed until the three numbers were computed, and checked the
  segmentation table against the committed CSV only at the end.
- The first pass at the segmentation could have gone wrong silently by using `host_id` group sizes
  where the pipeline uses `calculated_host_listings_count`. Both give 4,164 for value 1, so the
  check would have passed either way — but for the clustering matrix the two are not the same
  column, so I used the column the report names.

---

## 5. Member 5 — Ng Ming Hei (4034009)

**Question I was working on:** could a marker who has never seen this repo clone it
and get the analysis running? I wanted to check this myself because everything so far has
only been run on one person's machine.


**Agent(s) used:** copilot

**Trajectory:** https://copilot.cloud.microsoft/chat/share/eyJzaGFyZUlkIjoiMTdkOTNmNzMtZGI2ZC00NDExLWJkNGEtZWI4YmM2YmE1YzZlIiwiY29udmVyc2F0aW9uSWQiOiI4YTkxMTRlYi1mYjhjLTQ0NGMtODViYS1hYjQzODVhMDQ4NjcifQ%3D%3D

**What the agent did:** 
- Read `README.md` and `requirements.txt` and explained to me what each step of the
  "Reproduce" section was supposed to do, so that I could follow it rather than
  guessing. This was the main thing I asked it for.
- When I got stuck on a step, I pasted the error message back and asked what it meant and
  what to try next. That is how most of the eleven findings were found — the errors are
  what led me to them.
- Acted as a second pair of eyes on the tracebacks. `tools/mock_render.py` died with
  `OSError: cannot open resource` and I could not see why; being pointed at the actual frame
  rather than assumed to be a Pillow problem made the cause obvious — hardcoded macOS
  font paths.
- Checked my own conclusions instead of accepting them. I read `metrics_classification.json`
  and concluded the F1 was missing; it was pushed back on me and pointed out that `f1` sits
  inside `nested_cv` with no top-level key.


**What I decided (not the agent):** 
- Lead the write-up with “the core pipeline works”, not with the crashed scripts. The
  README only promises four commands and none of the broken scripts are among them, so that
  distinction changes how urgent each fix is.
- Report the missing `pymupdf` and the missing submission ZIP as two separate findings even
  though both are in `audit_submission.py`. Fixing one still leaves the script crashing, and
  I did not want us to think we were done after the first fix.
- Treat the unpinned `>=` in `requirements.txt` as a reproducibility problem rather than a
  correctness problem. The headline numbers come out identical, so the report and deck do
  not need rebuilding — but the pins should still be capped so the next person is not
  confused by the nine modified files.
- Reject the suggested shortcut of regenerating and recommitting the nine drifted output
  files. That would have destroyed the evidence for the real cause and replaced the committed
  outputs with the ones my machine happened to produce.
- Do not upgrade any package. Upgrading would have hidden the cause of #8 rather than fixed
  it, and it would have invalidated my own test.


**How I verified the result:** 
- `git diff` and `git diff --no-index` between the regenerated `outputs/` and the committed
  `outputs/`, then traced each differing line back to a specific model row rather than
  assuming something was broken.
- Ran `src/classification.py` twice on the same machine and diffed the two
  `metrics_classification.json` files byte-for-byte — identical. That is what separated
  “not reproducible” from “not deterministic” and confirmed the drift was
  library versions rather than a seeding problem.
- Pulled the numbers back out of the regenerated `report/CDS3004_GroupProject_Report.pdf` and
  checked each one against what the README claims — 6,614 / 1,533 / 63.0 / 78.1 / 43.6 /
  0.310 / 0.748 / 0.814 / 0.778 / 11,299 / 91.3 / 3.66 / 84.1 / 2.52 — all matched.
- Went through the README folder tree line by line against a fresh clone and confirmed which
  entries actually exist (the `slides/CDS3004_GroupProject_Presentation.pptx` line is the one
  that does not).
- Confirmed the rebuilt notebook was really executed — 23 cells, 50 outputs, every code
  cell producing output — so I knew the joblib `KeyError` messages on stderr were noise
  and not the notebook failing.


**What went wrong and how we fixed it:**
- Several of the answers it gave me did not work. The most important one was the version
  drift: the first explanation was that the pipeline was not seeded properly, and the first
  suggested fix was to regenerate the outputs and commit them. Both were wrong. Regenerating
  would have hidden the cause rather than fixed it, and the pipeline was never the problem.
  I ran `src/classification.py` twice and diffed the results byte-for-byte, saw that they
  were identical, and worked out for myself that the cause was the unpinned `>=` in
  `requirements.txt` — that check is what turned it into finding #8.
- The suggested fixes were sometimes too generic to apply as they were. `findfont("DejaVu
  Sans")` and `Path(__file__).resolve().parents[1]` were both reasonable, but I had to adapt
  them to code I had never seen before and check they still ran on macOS for the members who
  are on a Mac.
- I concluded the F1 was missing; it was not. The agent had assumed the JSON was flat, when
  actually `f1` sits inside `nested_cv` and there is no top-level `f1` key at all. I sent it
  back to look again. This turned out to be a real finding rather than a false alarm, because
  it means a marker doing `json["f1"]` gets a KeyError and would reasonably conclude the
  number was never produced.
- `tools/mock_render.py` died with `OSError: cannot open resource`. The first guess was a
  Pillow problem; looking at the actual frame pointed at hardcoded
  `/System/Library/Fonts/...` paths instead. Our whole project was built on one Mac, so this
  class of problem could never show up until we tried another machine.
- `tools/audit_submission.py` failed twice for two unrelated reasons (missing `pymupdf`, then
  missing ZIP). I nearly reported it as “this script is broken” and moved on, which
  would have hidden the second cause. Asking for the full trace of both failures is why they
  are listed as two separate fixes.
- It also tried to work faster and broader than I wanted — on the first pass it wanted to
  write the fixes for every problem at once. I had to ask it to go one problem at a time and
  wait for me after each step, otherwise I ended up with changes I could not explain.

---

## 6. Member 2 — Tsang Hau Him (4456439)

**Question I was working on.** Our report had only *post-hoc* permutation importance: the model was
built on all 48 raw features and we then asked which of them mattered. That is an explanation, not a
selection step, and the mark-up rubric lists feature selection as its own item. I wanted the project
to have a formal selection stage — and, more importantly, I wanted to know what reducing the feature
set actually costs, because "fewer features is better" is not automatically true.

**Agent(s) used.** Cursor (IDE), model `grok-4.7`. Session dated 30 November 2026.

**Trajectory.** [`docs/trajectories/hauhim-feature-selection.md`](trajectories/hauhim-feature-selection.md)
— the chronological log of the instructions I gave and the work the agent produced, plus the
artefacts in `src/feature_selection.py`, `outputs/tbl_feature_selection*.csv`,
`outputs/metrics_feature_selection.json` and `figures/fig16_feature_selection.png`.

**What the agent did**

- Read `README.md`, `src/classification.py` and `src/data.py` to work out how the model and the
  host-grouped nested cross-validation were built before touching anything.
- Ran two selectors on the premium target from `src.data.modelling_matrix`: mutual information
  (`mutual_info_classif`) and recursive feature elimination with a random forest (`RFE`, one feature
  eliminated per step), and compared their top-20 and top-10 lists.
- Re-ran the *existing* nested, host-grouped cross-validation — same seed (42), same
  `StratifiedGroupKFold(5)` on `host_id`, same inner `GroupKFold(3)`, same hyper-parameter grid —
  on the mutual-information top-20 and top-10 subsets, and compared against the full feature set.
- Added a leakage-free variant in which the mutual-information ranking is recomputed inside each
  outer training fold, so the selector never sees the rows it must later predict.
- Wrote the analysis into `src/feature_selection.py` (wired into `src/run_all.py`), added
  Section 3.3 and Section 4.5 with Tables 4.6–4.7 and Figure 10 to the report, added the
  corresponding slide to the deck, and rebuilt the report, the deck and the executed notebook.

**What I decided (not the agent)**

- **That the top-20 result is the finding, and the top-10 result is the warning.** The agent produced
  both numbers; the judgement that 20 features is "free" while 10 features is "a real cost" is mine.
- **Which class suffers.** I asked the question explicitly and did not let the agent soften it: at
  k = 10 the premium class loses 4.3 precision points while the standard class barely moves, so
  the errors are pushed in the expensive direction. That asymmetry is more useful than the headline
  F1 drop, and it is the sentence I put in the report.
- **To require the leakage-free variant.** The published top-k lists are fitted on the whole
  matrix, so a cross-validation on those subsets is optimistic. I asked for the ranking to be
  recomputed inside each training fold and for both versions to be reported; the gap (1.8 F1 points
  at k = 20) is now in the report rather than hidden.
- **To leave the final k open in the analysis and argue it in the report instead.** The agent was
  told not to pick k; I decided to present both and let the report carry the argument, because the
  choice of k is a judgement about what the model is for.
- **Not to touch `src/data.py`, the target definition or the hyper-parameter grids.** The full-feature
  re-run reproducing Table 4.3 exactly (accuracy 0.881, F1 0.748, ROC-AUC 0.925) is what proves the
  protocol was unchanged, so I insisted on that check.

**How I verified the result**

- Confirmed the full-feature re-run reproduced the report's existing numbers to four decimals
  (0.8810 / 0.7476 / 0.9251 against the published 0.881 / 0.748 / 0.925) — the check that the
  seed, the folds and the grid really are unchanged.
- Ran `src/feature_selection.py` twice end to end and diffed the outputs: identical, every time.
- Read the metrics JSON back and recomputed the deltas by hand, rather than trusting the printed
  summary: top-20 −0.0005 F1, top-10 −0.0257 F1; premium precision −0.0434, standard precision
  −0.0048.
- Rendered the rebuilt report to images and checked the new section's tables and figure visually,
  because a table that overflows the page is a table a marker cannot read.
- Checked the rebuilt notebook was really executed (27 cells, 62 outputs) rather than assuming it,
  after an earlier version of the script failed on a JSON key and I had to fix it.

**What went wrong, and how we fixed it**

- **The report builder silently lost the new section at first.** The first attempt at the report
  edit produced a PDF whose text did not contain the new numbers, because the builder reads
  `outputs/metrics_*.json` and the file had not been written yet. I only caught it by extracting
  the text from the PDF and grepping for the new figures — not by looking at the file, which
  reported success. Checking the artefact rather than the exit code is what exposed it.
- **A JSON key mismatch broke the notebook twice.** The overlap dictionary was keyed by integer `k`
  in one place and by string `"20"` in another; the notebook died with `KeyError: '20'`. Fixed by
  making the keys strings consistently.
- **The pipeline regenerated seven output files that I did not want to commit.** Running the
  notebook re-ran `classification.py` and `rules.py`, which produced small numerical differences
  from the committed versions — the known library-version drift Ng Ming Hei documented. I reverted
  those seven files and kept only the new artefacts, because re-committing other members' outputs
  would destroy the evidence for the drift they reported.
- **I nearly pushed over an existing branch.** The remote already had a `hauhim-feature-selection`
  branch from 29 November with a hand-in PDF on it. Rather than force-push over someone's work, I
  pushed to `hauhim-feature-selection-2026-11-30` from `main` and left the older branch untouched.

---

## 7. Template for remaining members

Each remaining member should replace this block with their own, describing work they actually did.
If the work is small, say so and describe it accurately — the course uses these entries to *gauge*
workload, so a short honest entry is fine and an invented one is not.

```
### Member [N] — [Name] ([Student ID])

**Question I was working on:** [one sentence]

**Agent(s) used:** [harness + model, e.g. "ChatGPT, GPT-5"]

**Trajectory:** [share link, or a file under docs/trajectories/]

**What the agent did**
- [what it actually produced]

**What I decided (not the agent)**
- [the judgement calls]

**How I verified the result**
- [what you checked, and against what]

**What went wrong, and how we fixed it**
- [the real problem]
```

---

## 8. Group-level record

Only the interactions the individuals above can personally attest to.

| Date | Who | Harness | What was asked for | Output | Decision made |
|---|---|---|---|---|---|
| 2026-11-12 | Chan Pak Hung | DeepSeek Harness | "read all the pdf … tell me what the group project want me to do" | Requirement and rubric extraction from the course PDFs | Chose the topic and scope of the project |
| 2026-11-12 | Chan Pak Hung | DeepSeek Harness | "help me to finish it one by one" | Full data pipeline and the three analyses | Defined premium as the upper quartile; chose k = 5 |
| 2026-11-17 | Chan Pak Hung | DeepSeek Harness | "check the data of this new powerpoint with the actual model we create, not with the powerpoint we made before" | 22-point verification of a teammate's deck against `outputs/` | Required every number to be traced to the analysis |
| 2026-11-18 | Chan Pak Hung | DeepSeek Harness | "dont make a new one … if you cannot edit … tell me instead" | In-place edits with a backup, no duplicate decks | Rejected file proliferation two days before presenting |
| 2026-11-29 | Ng Ming Hei | GitHub Copilot | Follow the README from a fresh clone on Windows and report where it breaks | `docs/problem list new user.md` — eleven findings, each with a fix | Rejected regenerating the drifted outputs; treated the unpinned requirements as the cause |
| 2026-11-30 | Tam Cheuk Ting | Cursor · MiniMax-M3.1-Flash | Recompute three headline numbers from `data/raw/` without reading `outputs/` | `docs/trajectories/tam-cheuk-ting-independent-verification.md` — all three match; segmentation reproduced segment for segment | Kept `outputs/` closed until the numbers were computed; reported one rounding-boundary footnote rather than changing it |
| 2026-11-30 | Wong Ho Man | Cursor · `grok-4.7` | Write `src/predict.py`: score a raw listing for the premium tier with the report's final model, and say what to do about a missing field rather than imputing silently | `src/predict.py` + `docs/trajectories/homan-predict-tool.md` — three real listings scored, exit 0; rebuilt feature rows identical to the pipeline's on 1,017 listings | Required fields raise; optional fields fall back with a visible note; price-derived columns refused, not silently dropped |
| 2026-11-30 | Tsang Hau Him | Cursor · `grok-4.7` | "Our report has no formal feature-selection step: we only have post-hoc permutation importance … Do not choose the final k for me. Explain the trade-off and stop there." | `src/feature_selection.py` + `docs/trajectories/hauhim-feature-selection.md` — MI and RFE top-20 lists, their overlap, and the same nested host-grouped CV on the top-20 and top-10 subsets | Kept k undecided in the analysis and argued it in the report; required a leakage-free fold-local re-run alongside the fixed-subset version; left the existing remote branch untouched rather than force-pushing over it |

---

## 9. Short reflection on human–agent collaboration

*(The Week-1 course slide lists this as a submission item; the Week-5 slide folds it into the
report. Kept here as well; the report's Section 7 is the expanded version.)*

**What the agent was genuinely good at.** Mechanical, verifiable work: parsing messy text into typed
columns, gluing three files together, running four estimators with cross-validation, regenerating
figures consistently, and producing the report and deck from the same saved outputs so they could
not drift apart. It did this faster and more patiently than I would have.

**Where it needed supervision.** Anywhere the *criterion* of success was not in the data. The
clearest case is validation: the agent produced a defensible-looking random 5-fold CV, which is
wrong for this data because listings nest inside hosts. No amount of prompting "make it correct"
would have found that — it took me asking why the fold scores varied so much. The same is true of
the premium definition and of k: the agent will happily pick a number; choosing a defensible one is
a judgement about the question, not about the code.

**What I would do differently.** Write the evaluation design *before* asking for any modelling code,
and require the agent to report the fold-level distribution rather than just the mean. Two of the
problems we hit would have surfaced on day one under that rule.
