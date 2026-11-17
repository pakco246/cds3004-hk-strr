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
| 5 | Ng Ming Hei | 4034009 | [Agent / harness] | [Trajectory link or file] | [Actual contribution evidenced] |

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

**Question I was working on:** [Fill in your genuine experience]

**Agent(s) used:** [Fill in the actual agent / harness and model]

**Trajectory:** [Add a genuine share link or file path]

**What the agent did:** [Describe actual assistance]

**What I decided (not the agent):** [Describe actual decisions]

**How I verified the result:** [Describe checks actually performed]

**What went wrong and how we fixed it:** [Describe actual issue and resolution]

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
