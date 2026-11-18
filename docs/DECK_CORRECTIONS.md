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
