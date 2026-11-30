# 獨立驗算結果 — 發返 group

**CDS3004 Group Project · Task E 獨立驗算**
Tam Cheuk Ting (4455966) · 2026-11-30

> 呢份文件包含兩段可以直接複製貼去 group 嘅文字。第一段係**數字**，第二段係**方法**。
> 完整技術記錄喺 `docs/trajectories/tam-cheuk-ting-independent-verification.md`。

---

## 訊息 1 — 數字

1. Host 持有 10 個或以上 listing 嘅比例：**4,164 / 6,614 = 62.96%**（報告 63.0%）— match
2. 有可用夜價嘅 listing：**5,603 / 6,614**（報告 5,603 / 6,614）— match
3. 最便宜 K-Means 分群嘅市場佔比：**n = 1,854，佔 33.089%**（報告 33.1%，n = 1,854）— match

我自己重跑 clustering（十個 feature、seed 42、StandardScaler），k = 5 得最大 silhouette = **0.3097**（報告 0.310），而且五個分群逐個對上，唔止總數啱。

**結論：搵唔到 pipeline 有靜默 bug。**

---

## 訊息 2 — 方法

方法：fresh clone 個 repo，run `python src/download_data.py` 攞返 2026-09-20 嘅 Inside Airbnb HK snapshot，然後喺 repo 以外寫咗一支一次性 script，淨係讀 `data/raw/listings_full.csv.gz` 自己砌返所有嘢，唔靠項目 pipeline、亦冇睇 `outputs/`（計完先對照，避免「睇住答案倒推」）。

(1) 試咗三種 host 計法（`count >= 10`、`clip(lower=1) >= 10`、`groupby(host_id).size() >= 10`），全部一樣得 4,164，個數唔靠任何解析假設。

(2) `price` 係字串，用 regex 去 `$,` 再轉數字 → 5,603，冇一個係 <= 0；再用 `calendar.csv.gz` 交叉檢查過（6,614 個 id 全部在 calendar，與「price 成功」交集正好 5,603），確保個 base 唔係 join 漏行造成。

(3) clustering 照報告列嘅十個 feature 自己重建矩陣（log1p transform、min_nights clip 90、中位數填缺、StandardScaler），`random_state=42`，k=2..8 sweep，k=5 得最大 silhouette 0.3097、k=3..6 曲線平坦，同報告一致；再按中位價由平到貴重新編號，五個分群嘅 n / share / 中位價 / pro-host 比例 / superhost 比例全部逐行對上 `outputs/tbl_segment_profiles.csv`。

另外順手抽查咗 1,533 hosts、4.31 listings/host、最大帳戶 344、價格中位數/均值/p95/最大值、premium 門檻 HK$918（25.1%）、43.6% 無評價 — 全部 match。

一個小提醒（唔影響上面三個數字）：報告「top 1% hosts 持 36.2%」，因為 1,533 hosts 嘅 1% = 15.33，取 15 係 36.2%、取 ceil 16 就係 37.0%。數本身啱，係 rounding 邊界，建議加句註腳說明取 top 15，免得 marker 覺得唔一致。

完整記錄（方法、逐步表格、三種替代定義）已放 `docs/trajectories/tam-cheuk-ting-independent-verification.md`，並喺 `docs/agent_trajectories.md` 加咗 member 3 嘅一節。

