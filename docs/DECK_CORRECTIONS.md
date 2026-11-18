# Corrections applied to the team deck

Source: `Hong Kong Short-Term Rental Market Presentation.pptx - 副本.pptx` (24 slides)
Output: `Hong Kong Short-Term Rental Market Presentation - CORRECTED.pptx` (25 slides)

Regenerate at any time with:

```bash
python tools/fix_team_deck.py
```

The script copies the original and edits it by slide index and shape id, so the
groupmate's design is untouched. Nothing is rewritten from scratch.

---

## 1. Numbers corrected (all re-derived from `outputs/`)

| Slide | Was | Now | Why |
|---|---|---|---|
| 2 | "5,408 priced listings (81.8%)" | "5,603 priced listings (84.7%)" | 6,614 listings, 1,011 without a price → 5,603 (84.7%). The old pair was internally consistent but used a base that no filter reproduces. |
| 3 | "n = 5,408 priced" | "n = 5,603 priced" | same base as above |
| 3 | 59.3% (3,209) · 38.6% (2,086) · 2.1% (113) | 63.0% (3,529) · 35.1% (1,966) · 1.9% (108) | recomputed on the priced subset. The old figure claimed **2,086** entire homes with a price, but the dataset contains only **1,966** — the row could not have come from the data. |
| 3 | three bars drawn to the old percentages | bars rescaled to 63.0 / 35.1 / 1.9 | otherwise the text and the graphic contradict each other |
| 3 | "HK$779 mean nightly rate · 34 avg nights/year" | "HK$838 mean nightly rate · HK$475 median" | mean of priced listings is HK$838; occupancy averages 30 nights (31.7 priced) and the counter is a weak proxy, so the median price is more defensible than a nights figure |
| 5 | "82.5% multi-listing share (2+)" | "84.6%" | share of listings from hosts with 2+ listings = 5,592 / 6,614 |
| 18 | "3.2× stronger driver" | "3.3×" | permutation importance 0.0682 / 0.0207 = 3.30 |
| 18 | "HK$27,121 estimated annual revenue per unit" | "HK$26,739 mean … · median HK$0" | mean is 26,739; the median is HK$0, so quoting only the mean overstates a typical listing |

**Verified as already correct** (no change): 63% from 10+ hosts; 4.3 listings per
host; 344 maximum; top 10% of hosts hold over two-thirds (68.1%) and solo hosts
15.5%; 78% in three districts and the district counts; the five segment shares
and prices; 86% / 0.75 / 0.92 / 0.78; the four association rules and their lift.

## 2. Claim removed or downgraded

| Slide | Was | Now | Why |
|---|---|---|---|
| 18, 22 | "Cap. 349 Stay Effect — 28+ day lets command furnished premiums" | card renamed "Cap. 349 Boundary"; body now reads "Context: 28+ day lets sit outside guesthouse licensing" | we never tested a price premium for 28+ day lets. Stating it as a finding is unsupported; as legal context it is accurate. |

## 3. The map on slide 13

The slide showed a hand-drawn polygon with seven dots and two circles, captioned
"Spatial Hotspot Density Schematic", with a legend saying red = Yau Tsim Mong and
navy = Wan Chai — i.e. colours meant districts, while slide 11 uses colours for
segments.

Replaced with `figures/figB5_map_wide.png`: every one of the 5,603 priced
listings plotted from its own coordinates, coloured by the same five segments as
slide 11 (dormant budget rooms in red). Caption and legend rewritten so the
colours mean the same thing on both slides.

## 4. New slide 24 — "How We Used the AI Agent"

The deck had no agent-use slide, and the course grades documented human–agent
work. The slide is a **clone of the limitations slide** (same kicker, title rule
and bullet styling), inserted before the closing slide, so the visual system is
unchanged. Five bullets: what the agent implemented, what humans decided, what a
human caught, what humans verified, and where the session logs are.

Slide numbering after this point shifts by one: **agent use = 24, closing = 25**.
The opening part is still slides 1–3.

---

## Two things you must still do — I cannot do them for you

1. **Slide 9 (OLA enforcement table).** The inspection and conviction figures
   (20,431 inspections, 167 convictions, 71.1%) are not in our analysis and not in
   the report. Either add the Home Affairs Department / OLA source and year here
   *and* in the report, or delete the slide. I added a speaker note on that slide
   as a reminder — it does not appear on screen.
2. **Slide 3 (Cap. 349 penalty).** "HK$500,000 fine and 3 years prison" is a legal
   statement; cite the ordinance (Cap. 349, s. 5) in the footnote or the report
   appendix so it can be checked.

Everything else on the deck now matches `outputs/metrics_*.json` and
`outputs/tbl_*.csv`.

---

## 5. Descriptions corrected (they contradicted the district data)

`outputs/tbl_segment_districts.csv` gives the real district mix per segment. Four
of the five sentences on slide 13, plus one line on slide 22, did not match it.

| Slide | Was | Now | Measured share |
|---|---|---|---|
| 13 | Premium homes: "Mid-Levels, Sheung Wan, and coastal retreats" | "37% Yau Tsim Mong, 23% Wan Chai; only 10% Central & Western" | the largest block is **Yau Tsim Mong (36.9%)**, not Mid-Levels (C&W = 9.8%) |
| 13 | Dormant blocks: "Tightly packed in Yau Tsim Mong and Wan Chai" | "Wan Chai 30%, Yau Tsim Mong 25%, Central & Western 23%" | C&W holds 23% and was omitted |
| 13 | Superhosts: "Tsim Sha Tsui and Causeway Bay" | "56% Yau Tsim Mong (Tsim Sha Tsui), 11% Wan Chai (Causeway Bay)" | 55.9% / 10.8% |
| 13 | Small operators: "Scattered older walk-up tenement blocks" | "54% Yau Tsim Mong; older walk-up blocks" | they are not scattered — 54% are in one district |
| 13 | Caption: dormant rooms sit "in Yau Tsim Mong and Wan Chai" | "mainly in Wan Chai, Yau Tsim Mong and Central & Western" | 30 / 25 / 23% |
| 22 | "Compliance: 28+ day minimum stays shape pricing" | "Compliance: 28+ day lets fall outside guesthouse licensing" | never tested; now stated as law, not as a finding |

## 6. Verification

After the corrections the deck was scanned for every superseded value
(`5,408`, `81.8%`, `HK$779`, `82.5%`, `3.2×`, `27,121`, `2,086`, `3,209`,
`Stay Effect`): none remain, in slide text, tables or speaker notes. Every number
on the deck now traces to `outputs/metrics_*.json` or `outputs/tbl_*.csv`, apart
from the two externally sourced items listed above.

---

## 7. Checked against the project outputs (not against another deck)

Every numeric claim in the corrected deck was matched to a computed value from
`src/data.py` + `outputs/`. 22 checks:

| Claim in deck | Deck says | Computed | Result |
|---|---|---|---|
| Listings | 6,614 | 6,614 | pass |
| Hosts | 1,533 | 1,533 | pass |
| Priced listings / share | 5,603 / 84.7% | 5,603 / 84.7% | pass |
| Mean · median nightly rate | HK$838 · HK$475 | 838.0 · 475.0 | pass |
| Room mix (private/entire/shared+hotel) | 63.0% (3,529) / 35.1% (1,966) / 1.9% (108) | identical | pass |
| Hosts with 10+ listings | 63% | 63.0% | pass |
| Listings from 2+ hosts | 84.6% | 84.55% | pass |
| Mean listings per host | 4.3 | 4.31 | pass |
| Largest account | 344 | 344 | pass |
| Solo hosts' share of supply | 15.5% | 15.5% | pass |
| Top 10% of hosts | "over two-thirds" | 68.1% | pass |
| Three districts' share | 78% | 78.1% | pass |
| Three districts' counts | 2,618 / 1,408 / 1,137 / 1,451 | identical | pass |
| Listings clustered | 5,603 | 5,603 | pass |
| Dormant segment | 33% · 1,854 · HK$177 · 96% · 0 reviews | identical | pass |
| Segment sizes | 2,314 / 1,854 / 651 / 569 / 215 | identical | pass |
| Segment district shares (slide 13) | 52/30 · 30/25/23 · 56/11 · 37/23/10 · 54 | `tbl_segment_districts.csv` | pass |
| Premium cut-off | HK$918 = top 25% | 918.0 / 25.1% | pass |
| Positive class size | "roughly 1,400" | 1,405 | pass |
| Model scores | 86% · 0.75 · 0.92 · 0.78 | 0.860 · 0.748 · 0.925 · 0.778 | pass |
| Capacity multiplier | 3.3× | 3.29× | pass |
| Annual revenue per unit | HK$26,739 mean · median HK$0 | 26,739.3 · 0.0 | pass |
| Zero-review share (slide 21) | **was** "one-third" | **43.6%** | **fixed** |
| Dormant segment reviews (slide 22) | **was** "(0 reviews)" | median 0, not all | **fixed** |

### Two statements in images that I cannot edit

1. **Slide 6 chart annotation** says "one 50+ account, 511 listings". The 50–99
   band actually holds **511 listings across 7 accounts**; no single account has
   511. Harmless, but wrong if anyone reads the axis note closely.
2. **Slide 9 table** (OLA inspections and convictions) is external data with no
   source in the project. See §5 above — cite it or cut the slide.

---

## 8. Introduction and conclusion additions (presenter's own part)

Applied **in place** to `slides/CDS3004_TeamDeck_CORRECTED.pptx` (now 27
slides) with `tools/add_intro_conclusion_inplace.py`, which backs the file up to
`/tmp` before writing and refuses to run twice. No existing slide was reworded or
deleted.

| # | Slide | Addition |
|---|---|---|
| A | 1 | Hook line under the subtitle: "Nearly half of Hong Kong's 6,614 listings have never been reviewed." |
| B + C | **4 (new)** | "Four Questions, Four Techniques" — Q1–Q4 with the technique used for each, plus "one dataset throughout: 6,614 listings, 20 September 2026" |
| D + E | **26 (new)** | "What We Found, Question by Question" — one answer per question, then the lesson in red: our first score was 0.81, it was wrong, split by host it is 0.75 |

**Numbering after the additions:** the presenting part is now slides **1–4** and
**24–27** (24 limitations · 25 agent use · 26 answers · 27 closing). Every slide
from 4 onwards shifted by one, and the closing is now 27.

**Speaking time:** intro 2:55, conclusion 2:15 → **5:10** in total, against the
4:00 the 20-minute plan assumed. This needs one of two decisions from the group:
take +1 minute, or trim ~70 seconds elsewhere.
