# Five real tasks — one per member

**Why this file exists.** The course grades the project on presentation, code, report **and** each
member's agent-use trajectory, and uses trajectories plus GitHub commits to judge individual
workload. A blank trajectory file is an incomplete submission; a fabricated one is dishonest
practice. These five tasks are real work that is genuinely still missing, sized so one person can
finish a task in an evening. Each produces something that goes into the submission, so the
trajectory that comes out of it is true.

**Deadline:** all five finished and pushed by **30 November**. Merge and rebuild on 1–2 December.

---

## Rules for everyone

1. Work on your **own branch**, never on `main`:
   `git checkout -b yourname-task`
2. Do not edit files outside your task. If your change needs another file, ask first.
3. Save your agent conversation link (**ChatGPT → Share → Create link**) before you close the tab.
4. Write 4 lines in `docs/agent_trajectories.md` using the template at the bottom of this file.
5. If your output changes a number in the report, tell the group lead — do not edit the report
   yourself.

---

## Task A — Feature selection study
**Owner:** Tsang Hau Him · **Time:** ~90 min · **Rubric:** criterion 4 (feature selection), 3/6 → 5/6

**Why:** the report has permutation importance (which explains a fitted model) but no formal
selection step (which chooses the features). The rubric asks for the second one.

**Message to send:**

> 我們的報告缺一個正式的特徵選擇步驟——目前只有模型訓練完之後的重要性分析。想請你做一個實驗：用 mutual information 和 RFE 各挑一次特徵，保留 top-10 和 top-20，重跑按房東分組的交叉驗證，做一張 F1／AUC 的前後對比表。大約 90 分鐘，開自己的 branch。完成後把 agent 分享連結貼到 docs/agent_trajectories.md。

**Prompt to paste:**

```
Read README.md in this repository first, then src/classification.py, so you understand how the
model and the host-grouped nested cross-validation work. Do not modify any file yet.

Our report has no formal feature-selection step: we only have post-hoc permutation importance.
I want to add one. Do this:

1. Using the feature matrix from src.data.modelling_matrix, run two selectors on the premium
   target: mutual information (SelectKBest) and recursive feature elimination with a random
   forest. Report the top 20 features from each, and how much the two lists overlap.
2. Re-run the existing nested, host-grouped cross-validation with only the top-10 and only the
   top-20 features (from mutual information), and compare accuracy, F1 and ROC-AUC against the
   full feature set. Keep the same random seed and the same folds.
3. Show me the comparison table, and tell me the cost of dropping to 10 features — which class
   suffers, premium or standard?
4. Do not choose the final k for me. Explain the trade-off and stop there.

Constraints: do not touch src/data.py, do not change the target definition, do not re-tune
hyper-parameters differently from the existing run, and do not write any file until I say so.
```

**Deliverable:** a new subsection (about 200 words) plus one comparison table, handed to the group
lead for the report. **Trajectory must show:** which k you chose and why, in one sentence.

---

## Task B — Delivery script for the model
**Owner:** Wong Ho Man · **Time:** ~90 min · **Rubric:** criterion 11 (deliver the learnt models), 4/6 → 6/6

**Why:** the report shows six example predictions in a table. The rubric asks whether the model can
be applied to new examples. A small script that takes ordinary listing fields and returns a
probability answers that directly.

**Message to send:**

> 報告的「交付模型」目前只有附錄 C 的六行預測結果。想請你寫一支小工具 src/predict.py：輸入一個新樓盤的原始欄位（價格以外的），輸出它屬於 premium 的機率。用三筆真實 listing 測試，把結果貼給我看。約 90 分鐘。

**Prompt to paste:**

```
Read README.md and src/classification.py first. Do not modify existing files.

Write a new file src/predict.py that:
1. Loads the data through src.data.load_listings and builds the model with the same pipeline and
   the same hyper-parameters as the final model in src/classification.py (random seed 42).
2. Exposes a function predict_premium(listing: dict) -> float that accepts a dictionary of RAW
   listing fields (room_type, accommodates, bedrooms, bathrooms, minimum_nights, district,
   amenities list, host_listings, availability_365, number_of_reviews, review score fields,
   name, description) and returns the probability of being a premium listing. It must apply the
   same cleaning and feature engineering as the pipeline — not assume a pre-built feature row.
3. Has a __main__ block that scores three real listings taken from data/raw, prints their actual
   price, actual tier, predicted probability and predicted class, and exits with code 0.
4. Documents in a comment which columns it cannot accept (anything price-derived) and why.

Then run it and show me the output. If a required field is missing from a listing, decide what to
do and tell me your choice instead of silently imputing.
```

**Deliverable:** `src/predict.py` that runs, plus one short paragraph for Appendix C.
**Trajectory must show:** what you decided about missing fields.

---

## Task C — Fresh-clone reproducibility test
**Owner:** Ng Ming Hei · **Time:** ~60 min · **Rubric:** LO5 ("load large datasets", code that runs)

**Why:** everything so far has been run on one machine by one person. If the marker clones the repo
and the pipeline fails, that is worse than any missing feature.

**Message to send:**

> 想請你做一次「別人第一次拿到這個 repo」的測試：把 repo clone 到一個全新的資料夾，只照 README 的指示做，看會不會跑得起來。任何一步卡住都記下來。約 60 分鐘。

**Prompt to paste:**

```
You are testing this repository as a first-time user. Read nothing except README.md and
requirements.txt before you start.

1. Clone the repository into a fresh folder outside the original one.
2. Follow ONLY the README steps, in order, from a clean Python environment. Do not copy the
   original folder's data or outputs.
3. Record every point where the README is wrong, incomplete or assumes something the reader
   cannot know — including missing folders, missing packages, wrong commands, and any step where
   the output differs from what the README claims.
4. Run src/run_all.py to the end. Then check that outputs/metrics_classification.json contains
   "f1": 0.7476 (allow ±0.01) and that outputs/metrics_eda.json contains "n_listings": 6614.
5. Give me a numbered list of fixes for the README, in priority order, and say which ones would
   stop a marker from running the code at all.

Do not change any file. Report first.
```

**Deliverable:** `docs/REPRODUCIBILITY_CHECK.md` — what you ran, what broke, the fixes.
**Trajectory must show:** the list of problems you found, not the agent's summary.

---

## Task D — Report ↔ deck consistency and citations
**Owner:** Chan Pak Hung (group lead) · **Time:** ~60 min · **Rubric:** coherence, referencing

**Why:** the deck contains the Cap 349 / 28-day rule and an enforcement table that the report never
mentions; and 12 references are listed but only one is cited in the text.

**Work:**
1. Add a 3-sentence paragraph on the 28-day threshold (Cap 349) to Section 2 of the report, with
   the ordinance cited.
2. Add in-text citations where the claim is not ours: Tan et al. (2016) for the method chapter,
   Pedregosa et al. (2011) for scikit-learn, Raschka (2018) for mlxtend, Inside Airbnb (2026) for
   the data, and a source for the affordability claim (Demographia, or CSD/RVD figures).
3. Remove any reference that ends up uncited, so the list and the text match.
4. Proofread for numbers that disagree with `outputs/`.

**Deliverable:** revised report, rebuilt PDF.

---

## Task E — Independent verification of three numbers
**Owner:** Tam Cheuk Ting · **Time:** ~45 min · **Rubric:** criterion 9 (evaluation), credibility

**Why:** every number in the report was produced by one pipeline. A second person re-deriving three
of them is the cheapest possible defence against a silent bug.

**Message to send:**

> 想請你獨立驗算三個數字，不要用我們現成的 outputs 檔：63.0% 的樓盤屬於有 10 個以上樓盤的房東、5,603 個有價格的樓盤、33.1% 的 dormant 分群。用原始 CSV 自己算，把方法寫下來。約 45 分鐘。

**Prompt to paste:**

```
Do not read or trust anything in outputs/. Work only from the raw files in data/raw/.

Independently compute these three values and write down each step:
1. The share of listings whose host holds 10 or more listings (report says 63.0%).
2. The number of listings that have a usable nightly price (report says 5,603 out of 6,614).
3. For the cheapest K-Means segment, its share of the market (report says 33.1%, n = 1,854).

For (3), you must reproduce the clustering yourself from the same ten features the report lists,
with the same seed, and state the silhouette you obtain. If you cannot reproduce the segment
exactly, say so and explain what differs.

Finish with: for each of the three values, "my number", "report's number", "match / mismatch".
```

**Deliverable:** a two-paragraph verification note in `docs/`, and a one-line report to the lead.

---

## What to write in `docs/agent_trajectories.md`

Replace your row in the table and the block under "Member [N]" with:

```
| N | Your Name | your ID | ChatGPT (GPT-5) | https://chatgpt.com/s/xxxx | Task A: feature selection study |

### Member N — Your Name
**Question I was working on:** does formal feature selection cost us accuracy?

**Agent(s) used:** ChatGPT (GPT-5)

**Trajectory:** https://chatgpt.com/s/xxxx

**What the agent did**
- ran mutual information and RFE, re-ran the grouped CV for top-10 and top-20

**What I decided (not the agent)**
- kept 20 features, not 10, because F1 on premium dropped by X points at 10

**How I verified the result**
- re-ran the comparison myself in the notebook; checked the fold count and the seed

**What went wrong and how we handled it**
- <one honest sentence>
```

Everything in that template must be true. If the agent did something you did not check, do not
claim you verified it — write what you actually checked.
