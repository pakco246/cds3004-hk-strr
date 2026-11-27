# 五段訊息（可直接複製到 group）

每段都可以獨立發送，收到的人不需要看其他段落就明白要做什麼。
建議逐段私訊給對應的人，不要在 group 一次貼五段（大家會只讀第一段）。

**共通規則（發訊息時不用重複，但要口頭講一次）**
- 開自己的 branch：`git checkout -b <你的名字>-<任務>`
- 不要改 main，不要同時改同一個檔案
- 完成後把 ChatGPT 分享連結貼進 `docs/agent_trajectories.md`
- 死線：**11 月 30 日**

---

## 訊息 1 — 給 Tsang Hau Him（Task A：特徵選擇）

```
Hau Him，想拜託你一件事，大約 90 分鐘。

【為什麼】我們報告現在只有「模型訓練完之後」的特徵重要性，但評分表有一項是「特徵選擇」——要有正式揀特徵的步驟。補這一節，那項可以從 3/6 升到 5/6。

【怎麼做】
1. 開 branch：git checkout -b hauhim-feature-selection
2. 把下面整段貼進 ChatGPT（或你慣用的 agent）
3. 佢會問你 top-10 定 top-20，你自己決定，唔好叫佢幫你揀
4. 完成後把比較表 + 200 字左右的小節 send 返 group，並把分享連結貼入 docs/agent_trajectories.md

【貼呢段畀 agent】
Read README.md in this repository first, then src/classification.py, so you understand how the model and the host-grouped nested cross-validation work. Do not modify any file yet.

Our report has no formal feature-selection step: we only have post-hoc permutation importance. I want to add one. Do this:

1. Using the feature matrix from src.data.modelling_matrix, run two selectors on the premium target: mutual information (SelectKBest) and recursive feature elimination with a random forest. Report the top 20 features from each, and how much the two lists overlap.
2. Re-run the existing nested, host-grouped cross-validation with only the top-10 and only the top-20 features (from mutual information), and compare accuracy, F1 and ROC-AUC against the full feature set. Keep the same random seed and the same folds.
3. Show me the comparison table, and tell me the cost of dropping to 10 features — which class suffers, premium or standard?
4. Do not choose the final k for me. Explain the trade-off and stop there.

Constraints: do not touch src/data.py, do not change the target definition, do not re-tune hyper-parameters differently from the existing run, and do not write any file until I say so.

死線：11 月 30 日。有咩卡住隨時搵我。
```

---

## 訊息 2 — 給 Wong Ho Man（Task B：predict.py）

```
Ho Man，想拜託你做一件大約 90 分鐘的事。

【為什麼】評分表有一項是「交付模型」——而我們現在只有報告附錄裡六行預測結果，冇人可以真正拿個模型去用。寫一支小工具就補到，那項可以從 4/6 升到 6/6。

【怎麼做】
1. 開 branch：git checkout -b homan-predict-script
2. 把下面整段貼進 ChatGPT
3. 佢會問你「缺欄位點算」，你要自己決定（例如用中位數、還是報錯），並寫低你揀咗乜
4. 完成後把 src/predict.py 同執行輸出 send 返 group，連結貼入 docs/agent_trajectories.md

【貼呢段畀 agent】
Read README.md and src/classification.py first. Do not modify existing files.

Write a new file src/predict.py that:
1. Loads the data through src.data.load_listings and builds the model with the same pipeline and the same hyper-parameters as the final model in src/classification.py (random seed 42).
2. Exposes a function predict_premium(listing: dict) -> float that accepts a dictionary of RAW listing fields (room_type, accommodates, bedrooms, bathrooms, minimum_nights, district, amenities list, host_listings, availability_365, number_of_reviews, review score fields, name, description) and returns the probability of being a premium listing. It must apply the same cleaning and feature engineering as the pipeline — not assume a pre-built feature row.
3. Has a __main__ block that scores three real listings taken from data/raw, prints their actual price, actual tier, predicted probability and predicted class, and exits with code 0.
4. Documents in a comment which columns it cannot accept (anything price-derived) and why.

Then run it and show me the output. If a required field is missing from a listing, decide what to do and tell me your choice instead of silently imputing.

死線：11 月 30 日。
```

---

## 訊息 3 — 給 Ng Ming Hei（Task C：重現測試）

```
Ming Hei，想請你做一次「外人第一次拿到這個 repo」的測試，大約 60 分鐘。

【為什麼】我們所有東西都只在一個人部電腦上跑過。如果老師 clone 下來跑唔起，那比任何缺功能都嚴重。你幫我找出所有「第一次會卡住」的地方。

【怎麼做】
1. 唔需要改 main；你可以直接喺一個新資料夾做
2. 把下面整段貼進 ChatGPT，佢會帶你逐步做
3. 完成後把你發現的問題清單 send 返 group（唔需要你修，只需要列出）
4. 連結貼入 docs/agent_trajectories.md

【貼呢段畀 agent】
You are testing this repository as a first-time user. Read nothing except README.md and requirements.txt before you start.

1. Clone the repository into a fresh folder outside the original one.
2. Follow ONLY the README steps, in order, from a clean Python environment. Do not copy the original folder's data or outputs.
3. Record every point where the README is wrong, incomplete or assumes something the reader cannot know — including missing folders, missing packages, wrong commands, and any step where the output differs from what the README claims.
4. Run src/run_all.py to the end. Then check that outputs/metrics_classification.json contains "f1": 0.7476 (allow ±0.01) and that outputs/metrics_eda.json contains "n_listings": 6614.
5. Give me a numbered list of fixes for the README, in priority order, and say which ones would stop a marker from running the code at all.

Do not change any file. Report first.

死線：11 月 30 日。
```

---

## 訊息 4 — 給全 group（Task D：報告一致性，由你負責）

```
【我呢邊會做的部分】報告同簡報有兩個位對唔上，我今個星期會補：
1. 簡報有講 Cap 349 的 28 日界線，報告完全冇提 → 我會加一段，並引用條例
2. 參考文獻 12 篇但正文只引用了 1 篇 → 我會把引用接返落正文

【想大家配合兩件事】
1. 11 月 30 日之前唔好改 report/ 內的任何檔案，我要一個人改，避免衝突
2. 如果你發現報告邊個數字同 outputs/ 對唔上，直接 tag 我，唔好自己改

另外：簡報我已經整理成一個版本（slides/CDS3004_TeamDeck_CORRECTED.pptx，27 頁），
之後交就交這一個，不要再交舊版本。
```

---

## 訊息 5 — 給 Tam Cheuk Ting（Task E：獨立驗算）

```
Cheuk Ting，想拜託你做一件大約 45 分鐘的驗算，唔需要寫新代碼。

【為什麼】我們報告所有數字都出自同一條 pipeline。如果那條 pipeline 有個靜默的 bug，沒有人會發現。你獨立算三個數字，就等於第二雙眼睛——評分表「評估」那一項很看重這個。

【怎麼做】
1. 唔要開 branch，唔需要改任何檔案
2. 把下面整段貼進 ChatGPT
3. 完成後把你算出的三個數字、和你用了什麼方法，send 兩段文字返 group
4. 連結貼入 docs/agent_trajectories.md

【貼呢段畀 agent】
Do not read or trust anything in outputs/. Work only from the raw files in data/raw/.

Independently compute these three values and write down each step:
1. The share of listings whose host holds 10 or more listings (report says 63.0%).
2. The number of listings that have a usable nightly price (report says 5,603 out of 6,614).
3. For the cheapest K-Means segment, its share of the market (report says 33.1%, n = 1,854).

For (3), you must reproduce the clustering yourself from the same ten features the report lists,
with the same seed, and state the silhouette you obtain. If you cannot reproduce the segment
exactly, say so and explain what differs.

Finish with: for each of the three values, "my number", "report's number", "match / mismatch".

死線：11 月 30 日。
```

---

## 發完之後

1. 自己記一份誰接了什麼（誰沒回覆，今晚就要追）
2. 11 月 30 日晚上檢查 `docs/agent_trajectories.md` 是否有五條真連結
3. 12 月 1–2 日合併、重跑 `python src/run_all.py`，確認數字沒有變
4. 12 月 3–4 日重建報告 PDF 與 ZIP
