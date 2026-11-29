# Agent-use trajectories — CDS3004 Group Project

**This file is a submission requirement.** The course asks for *each member's agent-use history*
(e.g. a shared chat link), and the project is graded on documented *human–agent collaboration*:

> "what the agent did → what the human decided → how the result was verified"

The instructor also states that **GitHub commits and agent trajectories are used to gauge each
student's workload** in a group. So this file needs to be personal, specific and complete — a single
shared link for the whole group does **not** demonstrate individual contribution.

---

## 1. Fill this table in before submitting

Replace every `[bracketed]` field. Keep the links public or accessible to the instructor
(ChatGPT share links, Claude Code/DeepSeek Harness transcripts, Copilot chat exports, screenshots in
`docs/trajectories/`).

| # | Member | Student ID | Agent / harness used | Trajectory link | Main contribution evidenced |
|---|---|---|---|---|---|
| 1 | Wong Ho Man (Leader) | 4298590 | [Agent / harness] | [Trajectory link or file] | [Actual contribution evidenced] |
| 2 | Tsang Hau Him | 4456439 | [Agent / harness] | [Trajectory link or file] | [Actual contribution evidenced] |
| 3 | Tam Cheuk Ting | 4455966 | [Agent / harness] | [Trajectory link or file] | [Actual contribution evidenced] |
| 4 | Chan Pak Hung | 4166955 | [Agent / harness] | [Trajectory link or file] | [Actual contribution evidenced] |
| 5 | Ng Ming Hei | 4034009 | copilot | (https://copilot.cloud.microsoft/chat/share/eyJzaGFyZUlkIjoiMTdkOTNmNzMtZGI2ZC00NDExLWJkNGEtZWI4YmM2YmE1YzZlIiwiY29udmVyc2F0aW9uSWQiOiI4YTkxMTRlYi1mYjhjLTQ0NGMtODViYS1hYjQzODVhMDQ4NjcifQ%3D%3D) | [Actual contribution evidenced] |

### How to produce a shareable link

- **ChatGPT**: open the conversation → *Share* → *Create link* → paste the `https://chatgpt.com/s/...`
  URL. (This is the format the course slide uses.)
- **DeepSeek Harness / Claude Code / Codex**: export or screenshot the session; save under
  `docs/trajectories/` and link the file (e.g. `docs/trajectories/member1-session.pdf`).
- **GitHub Copilot in VS Code**: copy the chat transcript, or screenshot the relevant exchanges.

> Trajectories must be genuine. Editing a transcript or inventing a link is misconduct under the
> University's dishonest-practice regulations.

---

## 2. Template for each member (copy one block per person)

### Member 1 — Wong Ho Man (Leader)

**Student ID:** 4298590

**Question I was working on:** [Fill in your genuine experience]

**Agent(s) used:** [Fill in the actual agent / harness and model]

**Trajectory:** [Add a genuine share link or file path]

**What the agent did:** [Describe actual assistance]

**What I decided (not the agent):** [Describe your actual decisions]

**How I verified the result:** [Describe checks actually performed]

**What went wrong and how we fixed it:** [Describe actual issue and resolution]

### Member 2 — Tsang Hau Him

**Student ID:** 4456439

**Question I was working on:** [Fill in your genuine experience]

**Agent(s) used:** [Fill in the actual agent / harness and model]

**Trajectory:** [Add a genuine share link or file path]

**What the agent did:** [Describe actual assistance]

**What I decided (not the agent):** [Describe actual decisions]

**How I verified the result:** [Describe checks actually performed]

**What went wrong and how we fixed it:** [Describe actual issue and resolution]

### Member 3 — Tam Cheuk Ting

**Student ID:** 4455966

**Question I was working on:** [Fill in your genuine experience]

**Agent(s) used:** [Fill in the actual agent / harness and model]

**Trajectory:** [Add a genuine share link or file path]

**What the agent did:** [Describe actual assistance]

**What I decided (not the agent):** [Describe actual decisions]

**How I verified the result:** [Describe checks actually performed]

**What went wrong and how we fixed it:** [Describe actual issue and resolution]

### Member 4 — Chan Pak Hung

**Student ID:** 4166955

**Question I was working on:** [Fill in your genuine experience]

**Agent(s) used:** [Fill in the actual agent / harness and model]

**Trajectory:** [Add a genuine share link or file path]

**What the agent did:** [Describe actual assistance]

**What I decided (not the agent):** [Describe actual decisions]

**How I verified the result:** [Describe checks actually performed]

**What went wrong and how we fixed it:** [Describe actual issue and resolution]

### Member 5 — Ng Ming Hei

**Student ID:** 4034009

**Question I was working on:** could a marker who has never seen this repo clone it
and get the analysis running? I wanted to check this myself because everything so far has
only been run on one person's machine.


**Agent(s) used:** copilot

**Trajectory:** https://copilot.cloud.microsoft/chat/share/eyJzaGFyZUlkIjoiMTdkOTNmNzMtZGI2ZC00NDExLWJkNGEtZWI4YmM2YmE1YzZlIiwiY29udmVyc2F0aW9uSWQiOiI4YTkxMTRlYi1mYjhjLTQ0NGMtODViYS1hYjQzODVhMDQ4NjcifQ%3D%3D

**What the agent did:** 
- Read `README.md` and `requirements.txt` and explained to me what each step of the
  &quot;Reproduce&quot; section was supposed to do, so that I could follow it rather than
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

**Question I was working on:** [one sentence]

**Agent(s) used:** [harness + model, e.g. "DeepSeek Harness, deepseek-v4-flash"]

**Trajectory:** [link or file path]

**What the agent did**

- [e.g. wrote `src/data.py` to parse price strings and amenity lists]

**What I decided (not the agent)**

- [e.g. chose the premium cut-off as the upper quartile, because an absolute HK$ threshold is not
  comparable across districts]
- [e.g. rejected the agent's suggestion to impute the 15.3% missing prices; we excluded them instead]

**How I verified the result**

- [e.g. recomputed the segment sizes in a separate cell and matched them against `outputs/tbl_segment_profiles.csv`]
- [e.g. spot-checked 20 listings against the raw scrape for price/amenity parsing]

**What went wrong and how we fixed it**

- [e.g. the agent's first evaluation used random 5-fold CV and reported F1 0.814; I noticed unstable
  fold scores, found the host-level leakage, and re-ran with `StratifiedGroupKFold` grouped on
  `host_id` → F1 0.748. This became Table 4.3 in the report.]

---

## 3. Group-level record (already true for this repository)

These are the documented agent interactions behind the committed code. Members should extend this list
with their own sessions.

| Date | Who | Agent | Prompt (abridged) | Output | Human decision |
|---|---|---|---|---|---|
| [date] | Wong Ho Man | [agent] | [Prompt actually used] | [Output] | [Decision actually made] |
| [date] | Tsang Hau Him | [agent] | [Prompt actually used] | [Output] | [Decision actually made] |
| [date] | Tam Cheuk Ting | [agent] | [Prompt actually used] | [Output] | [Decision actually made] |
| [date] | Chan Pak Hung | [agent] | [Prompt actually used] | [Output] | [Decision actually made] |
| [date] | Ng Ming Hei | [agent] | [Prompt actually used] | [Output] | [Decision actually made] |

---

## 4. Short reflection on human–agent collaboration

*(The Week-1 course slide lists this as a submission item; the Week-5 slide folds it into the report.
Both are satisfied if the report's Section 7 is kept and this file is included.)*

**What the agent was genuinely good at.** Mechanical, verifiable work: parsing messy text into typed
columns, gluing three files together, running four estimators with cross-validation, and regenerating
figures consistently. It did this faster and more patiently than we would have.

**Where it needed supervision.** Anything where the *criterion* of success was not in the data. The
clearest case is validation: the agent produced a defensible-looking random 5-fold CV. It was wrong for
this data because listings nest inside hosts, and no amount of prompting "make it correct" would have
found that — it took a human asking "why do the fold scores vary so much?". The same applies to the
premium definition and to k: the agent will happily pick a number; choosing a defensible one is a
judgement about the question, not about the code.

**What we would do differently.** Write the evaluation design *before* asking for any modelling code,
and require the agent to report the fold-level distribution, not just the mean. Two of the bugs we
found would have surfaced on day one under that rule.
