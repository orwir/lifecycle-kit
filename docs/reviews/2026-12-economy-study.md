# lifecycle-kit — Economy Study

Parent issue: #118
Goal: What does a task cost in each repository on kit 1.x against its baseline, what moved it, and where could it cost less?
Scope: Claude Code session logs of the task sessions in murmur, kotland and the kit, 2026-11-17 to 2026-12-08, against `docs/reviews/2026-12-economy-review.md` §1 and §4a; the kit at `next` `42377b8` (v1.2.0); murmur's own checkpoints (orwir/murmur#1140, orwir/murmur#1126). Out: gengfu and the ideas home, which have not reached #118's count and wait (§0.2); Antigravity sessions, whose logs are not Claude Code's (one kotland conversation since the move, 2026-12-04, not read); each product's own costs.
Phases skipped deliberately: none. A study's skeleton: Phase 0, Phase 1 (cost against the baseline), Phase 2 (where the cost goes, and what could cost less), Phase 3 (the implementer trial D2 chose, after it runs), Phase 4 (what passes between a session and its subagents, the maintainer's request of 2026-12-08 with the trial's issues), close-out.

**How to use this file**

- Dollars are API-equivalent at Opus 5.5 list prices, the baseline's: $4/M input, $20/M output, $5/M and $8/M cache writes (5 min, 1 h), $0.20/M cache reads. Sessions run on a subscription, so read them as relative weight, not a bill.
- A task session ran the clarify and the review skill, or launched a plan reviewer and a work reviewer: murmur's sessions before 1.0 ran its own task procedure, whose skills the logs do not name.
- 1.x is compared against the baseline rebuilt by this study's scripts, with the recorded baseline beside it (§0.1): the economy review's scripts aged out.
- The scripts and their aggregated output are in `2026-12-economy-study/`. `econ.py` reads the folder map from a file outside the tree, since the folder names are local paths, some of private repositories.
- Frozen at close-out; the parent issue carries what follows.

## Conclusion

1. On kit 1.x murmur's median task fell from $46.73, its rebuilt baseline ($44.51 recorded), to $28.23 (−40%, p 0.05), nearly all of it from dropping `max` effort: like with like at `xhigh` it moved −8% (p 0.79).
2. Kotland's median shows no detectable change, $18.86 to $23.17 (p 0.66): its process cost held, and the rise sits in implementation.
3. The kit's −18% (p 0.49) rests on six sessions from the cut's first hours, a reference only.
4. The text read on every task fell as #118 recorded (murmur 32,176 to 10,070 characters; kotland 17,762 to 7,925, 8,547 now), but neither median separates that cut from effort and task mix.
5. The main session re-reading its own context is the largest single part of a task on murmur and kotland, about a third, though the reviewers together take more.
6. #123's cost case on 1.x is about $0.91 a task (3.8%), and cache paid twice about $0.39 a task: neither is worth new machinery for its cost.
7. Moving implementation into a subagent saved nothing detectable: from go $15.36 against $17.27 (−11%, p 0.78); against task size it cost more, no more detectably (2.06× its clarify against 1.83×, p 0.38; $6.28 per 100 lines against $4.14, p 0.26). The main session's cost from go fell by two-thirds, and the implementer spent most of it again, on its 52.7K-token base, a cold start of $0.84–1.95 and cache rewrites of $0.61–1.49. With the base cut to a reviewer's and the rewrites gone, the cold start kept, it would sit level with one session against task size (1.85× against 1.83×). D4 ended the trial.
8. What passes between a session and its subagents is small: packets of 0.5–3.3K characters and returns of 4.7–8.5K, $0.02–0.04 each to carry. A subagent's cost is what its fresh context loads, reads and writes; the trial's implementer re-read a median 169K characters the main session had already read.
9. Compaction pays: against a threshold raised to the 1M-token window, compacting where Claude Code does saves a compacted session $4.90–8.45 net, 17–20% of its cost, so raising the threshold would cost more. What it loses was not measured; the maintainer takes a written record of the task's state as the way across it (#123).
10. Two loads ride in every context of their kind: the MCP servers' instructions in each Claude Code reviewer, $0.09–0.29 a task, and murmur's `MEMORY.md`, $0.23–0.35 a murmur task in subagents alone.

Left out as unverifiable, with what would settle each:

- Whether a compaction harmed any task: a read of each compacted session's work after its compaction, against its plan: murmur's 13, kotland's 4, the kit's 2, and the trial's #1130, whose main session and implementer both compacted (set aside by the maintainer, 2026-12-08).
- Whether a Claude Code agent definition can leave out the MCP servers' instructions: Claude Code's agent documentation, then one reviewer launch read for its `mcp_instructions_delta`.
- Whether the trial changed quality: five tasks settle nothing; the work round's first-pass findings over more tasks would.
- Gengfu and the ideas home: not measured until they reach #118's count (`remeasure-gengfu-ideas`).
- Phase 1's four unverified notes, each with its settling read there.

## Where the request's premise fails

11. #118 asked whether cutting each repository to what its own work needs paid off. The re-measure cannot show it: murmur's fall is effort, at like effort within noise, and kotland moved within noise the other way; neither median separates the text cut from effort and task mix.
12. Its baseline method had aged out: rebuilt, it reproduces murmur's and kotland's recorded selections exactly, but not the kit's (its n, median or range) or any repository's machine minutes.
13. "About five tasks" had not come in gengfu (one) or the ideas home (no task, four sessions): both wait.
14. Two premises raised on the way did not hold: #123's 4–6K tokens a read was about 0.5K; and moving implementation into a subagent, which seemed right, saved nothing measurable.

## Questions for the maintainer

None.

---

## Phase 0 — The baseline and the reads (lead)

### 0.1 The method, rebuilt and calibrated

- `econ.py` rebuilds the economy review's § Method: API messages deduplicated by id, subagents attributed to the phase the parent was in when they started, a skill's start opening its phase, machine minutes as every gap between events except those ending in a maintainer's message. `agg.py` reads its output into `phase0.txt`.
- Calibrated against the recorded baseline two ways: task sessions started before 2026-12-02 that ended on or after 2026-11-23, and those whose log was modified on or after 2026-11-23, the economy review's § Method.
- Corrected after wave 1's claim check (Phase 0 #1, Phase 1 #6 and #7): the first version selected by the sessions' dates alone, counted a session that launched reviewers but named no skill as a task, and read no 1.x reviewer's return. `econ.py` and `agg.py` were fixed and their output regenerated; the table below is the regenerated one.

#### Snapshot (Phase 0)

| Repository | Recorded (economy review §1, §2, §4a) | Rebuilt, by the sessions' dates | Rebuilt, by § Method (the log's mtime) |
| --- | --- | --- | --- |
| kit | n=35, $17.33, $6.66–28.36, 44 min | n=33, $17.92, $6.66–47.92, 57 min | n=43, $18.41, $6.66–208.76, 57 min |
| murmur | n=21, $44.51, $11.26–93.20, 78 min; `max` n=7 $63.13, `xhigh` n=14 $30.53 | n=1 | n=21, $44.51, $11.26–93.20, 105 min |
| kotland | n=6, $18.86, $13.16–43.48, 47 min | n=6, $18.86, $13.16–43.48, 51 min | the same |
| gengfu | n=3, $10.16, $7.99–14.24 | n=4, $12.16, $7.99–16.48, 40 min | n=6, $14.20, $7.99–19.12, 59 min |

Murmur, every task session before 1.0 (logs from 2026-11-17): n=26, $46.73, 111 min; `max` n=12 $62.54; `xhigh` n=14 $30.53.

Source: `2026-12-economy-study/phase0.txt`. The kit's 1.x figure is compared against the first set, kotland's against the second, which equals the recorded, and murmur's against every task session before 1.0 (n=26), Phase 1's baseline; corrected at close-out.

### 0.2 Readiness: #118's "Not before"

| Repository | Moved to 1.x | Task sessions on 1.x since | Measured now |
| --- | --- | --- | --- |
| murmur | orwir/murmur#1139, 2026-12-03 | 19 | yes |
| kotland | orwir/kotland#30, 2026-12-03 | 6 | yes |
| kit | v1.0.0, 2026-12-02 | 6 | yes, as a reference: the economy review's own subject, not in #118's table |
| gengfu | orwir/gengfu#72, 2026-12-03 | 1 | waits for about five |
| the ideas home | orwir/ideas `f3fd01b`, 2026-12-03 | 0 tasks; 4 sessions | waits for five sessions |

Source: `phase0.txt`, *Task sessions on 1.x*; Antigravity's `conversation_summaries.db`, read for workspaces since 2026-12-03.

### 0.3 Reads

- **The last study of this topic:** none; `docs/reviews/` holds no `-study.md`. The economy review is read for the baseline #118 names. Its register is answered (D1–D10, 2026-12-01), its children closed: #89, #90, #92, #93, #34 and #26 completed, #91 not planned. 1.0 (#105, #106) rewrote or cut several of them since; Phase 2 reads which of their levers 1.x still holds.
- **The latest review of each other kind:** the orchestration review (#92, closed) and the test-suite review, whose Open rows (`prose-pins-on-contact`, `brief-return-checks-into-34`, `snapshot-asserts-to-behaviour`, `suite-env-own-probe`, `kit-coverage-floor`, `suite-runtime-windows`) are about the kit's tests: none meets this study's surface.
- **`Watch:` lines this surface meets:** `88e18fd`'s two, both fired by this study (Phase 0 #1, #2); `7f26d90`'s, a reviewer launch refused for its effort falling to the unguarded fallback, which Phase 2 checks.
- **Open issues in scope:** #123, which waits for this study and takes its whole-body issue writes and reads a task as its measure (Phase 2); #119.
- **Murmur's checkpoints:** not fired. orwir/murmur#1140 waits for orwir/murmur#1139 (closed 2026-12-03) and three releases after it, orwir/murmur#1126 for orwir/murmur#1119 (closed 2026-12-02) and three after it; two have shipped since either (v3.16.1 2026-12-03, v3.17.0 2026-12-08).
- **The contract:** `AGENTS.md`.

#### Findings (Phase 0)

| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | The first re-measure of a local baseline found its method partly out of reach, as `88e18fd`'s Watch line foresaw: the economy review's scripts were gone. Rebuilt, it reproduces murmur's and kotland's recorded selections exactly by the review's own § Method rule, and comes nearest the kit's by the sessions' dates (n=33, $17.92 against n=35, $17.33; the range differs by a $47.92 session, likely the marathon the review left out). The machine minutes do not reproduce (kit 57 against 44, murmur 105 against 78), and capping idle gaps does not explain it. | `docs/reviews/2026-12-economy-review.md` § Method | seen — `phase0.txt:1-11`; `phase1.txt:32-45` (gaps capped) | **Drift** |
| 2 | The first measuring study to read several repositories' logs met `88e18fd`'s other Watch line: the folder names are local paths, some of private repositories. | `econ.py`, its docstring | seen — the map is an argument read from outside the tree; a case-blind `grep` of the study's files for the folder names and `C:/Users` finds none | **Acceptable** |

#### Action items (Phase 0)

- [x] **`remeasure-gengfu-ideas` [LEFT IN #118]** — Gengfu after about five tasks on 1.x (one so far), the ideas home after five sessions (four so far), and the kit after about five more tasks than its first six (Phase 1 #4), by these scripts. A line on #118's checklist.

#### Claim check (Phase 0)

Wave 1's, by Claude (Opus 5.5) as the kit's reviewer agent.

- P0 #1 · partly true — murmur's selection reproduces by the log-mtime rule; the kit's range does not; kotland's median by the skills alone. → corrected, with the scripts (§0.1).
- P0 #2 · true → stands.
- P0 Snapshot · partly true — the window was the sessions' end date, not the logs' mtime as labelled. → corrected: both windows now shown, regenerated.
- P0 §0.2 · true; the Antigravity read lies outside the repository and was not checked → stands.
- P0 §0.3, murmur's checkpoints · partly true — orwir/murmur#1126 waits on orwir/murmur#1119, not #1139. → corrected.

What can go: nothing in Phase 0.

---

## Phase 1 — A task's cost on 1.x, against the baseline

Why: #118's question, per repository.

### 1.1 Sub-checks

- Per repository (murmur, kotland, the kit): the 1.x task sessions' median cost, range and machine minutes, against the rebuilt baseline and the recorded one.
- Effort held apart: murmur's baseline mixes `max` and `xhigh` sessions; its 1.x sessions all ran at `xhigh`.
- By phase (clarify, implement, review, answers, complete) and by what is paid for (the main session's cache reads, writes and output; the reviewers'), as the economy review's §1.
- Reviewer launches a task, and required findings a launch, by reviewer.
- The text read on every task, before and after: #118's table against the files now.

Run by a phase agent, then rerun on `phase2.py`'s reviewer rule (a launch of agent type `lifecycle:reviewer` is a reviewer, its lens from the description; Required from the `SubagentHandback` message); the rerun's numbers agree with `sessions.json`'s phase totals within $0.0001 (`phase1.txt:67`). Rerun again by the lead after the claim check: `phase1.py` reads each reviewer's first return (it read the last, a second pass's where one ran), on `agg.py`'s corrected selection, so the set this phase called "Phase 0's set" is now the one that names the skills, and its separate figures are gone. The tables below are the regenerated ones. Scripts and output: `2026-12-economy-study/phase1.py`, `phase1.txt`, `phase1_text.py`, `phase1_text.txt`.

#### Checks run (Phase 1)

- Per repository, the 1.x task sessions' median cost, range and machine minutes, against the rebuilt baseline and the recorded one → finding → #1, #3, #4, #7
- Effort held apart, murmur's `max` and `xhigh` sessions compared separately as well as whole → finding → #1
- By phase and by what is paid for, before and on 1.x per repository → finding → #2, #3, #4
- Reviewer launches a task, and required findings a launch, by reviewer → finding → #2, #6, #8
- The text read on every task, before and after, against #118's table and the economy review's §3 → finding → #5
- What moved each median, from the phase and component tables → finding → #1, #2, #3, #4

#### Snapshot (Phase 1)

**A. A task session's cost** (`phase1.txt:14-30`, `:32-45`; p is a two-sided permutation test on the difference in medians, 20,000 shuffles)

| Repository | Recorded (§1) | Rebuilt baseline | 1.x | 1.x against rebuilt | Machine minutes: rebuilt → 1.x (recorded) |
|---|---|---|---|---|---|
| kit | n=35, $17.33, $6.66–28.36 | n=33, $17.92, $6.66–47.92 | n=6, $14.71, $10.34–65.58 | −18% (p 0.49); from the first skill on, $17.61 → $10.70, −39% (p 0.13) | 57 → 52 (44) |
| murmur | n=21, $44.51, $11.26–93.20 | every task session from 2026-11-17, n=26, $46.73, $11.26–152.78 | n=19, $28.23, $10.44–69.89 | −40% (p 0.05) | 111 → 71 (78) |
| kotland | n=6, $18.86, $13.16–43.48 | n=6, $18.86 (the recorded) | n=6, $23.17, $15.86–39.49 | +23% (p 0.66); from the first skill on, +10% (p 0.80) | 51 → 81; each gap capped at 10 min, 51 → 66 (47) |

**B. Murmur by effort** (`phase1.txt:9`, `:21-24`, `:40-42`, `:59-61`)

| | `max` | `xhigh` | 1.x (every session at `xhigh`) |
|---|---|---|---|
| Recorded | n=7, $63.13 | n=14, $30.53 | — |
| Task sessions from 2026-11-17 | n=12, $62.54 | n=14, $30.53 | n=19, $28.23: −8% against `xhigh` (p 0.79); from the first skill on, $29.83 → $27.96, −6% (p 0.86) |
| Session shape: main calls, peak context, base context | 290, 746K, 92K | 194, 504K, 93K | 214, 366K, 79K |

**C. By phase.** The phase's share of the set's summed cost, then the median main-session $ and median reviewer $ (`phase1.txt:66-93`).

| Set | Before the first skill | Clarify | Implement | Review | Answers | Complete | Process / implement + answers, medians |
|---|---|---|---|---|---|---|---|
| kit, rebuilt baseline | 1% | 27% ($2.68 / $1.97) | 15% ($2.16) | 47% ($2.26 / $5.82) | 1% | 9% ($0.81) | $13.78 / $2.32 |
| kit, 1.x | 43% (two sessions, #4) | 18% ($2.33 / $2.55) | 15% ($1.13) | 17% ($1.04 / $3.37) | 2% | 4% ($0.83) | $9.66 / $1.16 |
| murmur, `xhigh`, skills named | 5% | 24% ($5.41 / $3.55) | 31% ($8.08) | 16% ($1.96 / $3.33) | 14% ($2.52) | 9% | $15.63 / $9.51 |
| murmur, 1.x | 1% | 29% ($5.00 / $4.02) | 31% ($6.25) | 24% ($1.36 / $4.57) | 10% ($0.35) | 3% ($0.91) | $17.19 / $7.57 |
| kotland, skills named | 2% | 21% ($2.45 / $2.19) | 28% ($2.95) | 42% ($3.64 / $6.19) | 1% | 6% ($0.81) | $16.03 / $2.98 |
| kotland, 1.x | 5% | 22% ($3.39 / $2.39) | 19% ($4.30) | 34% ($2.75 / $6.11) | 3% | 8% ($0.81); release 8% | $15.92 / $6.36 |

**D. By what is paid for.** The share of the set's summed cost, then the median $ a session (`phase1.txt:95-107`). The recorded kit shares: main cache reads 28%, cache writes 12%, output 14%; reviewers' output 19%, cache writes 16%, cache reads 10%.

| Set | Main: cache reads | Main: cache writes | Main: output | Reviewers: output | Reviewers: cache writes | Reviewers: cache reads | Other subagents |
|---|---|---|---|---|---|---|---|
| kit, baseline | 29%, $4.96 | 12%, $2.12 | 13%, $2.56 | 18%, $3.45 | 15%, $2.50 | 12%, $1.81 | about 1% |
| kit, 1.x | 21%, $3.92 | 13%, $2.00 | 11%, $2.06 | 9%, $2.47 | 7%, $1.70 | 6%, $1.33 | 33% |
| murmur, `xhigh`, skills named | 45%, $12.73 | 12%, $3.58 | 10%, $3.22 | 5%, $1.97 | 6%, $1.90 | 10%, $3.50 | 11% |
| murmur, 1.x | 35%, $9.00 | 16%, $3.91 | 13%, $3.27 | 10%, $2.73 | 10%, $2.68 | 16%, $5.01 | under 1% |
| kotland, skills named | 34%, $4.39 | 14%, $2.72 | 14%, $2.81 | 15%, $3.89 | 12%, $2.81 | 8%, $1.78 | 3% |
| kotland, 1.x | 34%, $7.29 | 16%, $3.86 | 16%, $3.70 | 15%, $3.63 | 11%, $2.73 | 8%, $1.76 | under 1% |

**E. Reviewer launches and yield.** Launches a task, required findings a launch, median $ a launch (`phase1.txt:109-165`). Launches whose packet sat in a file are counted in their lens: 7 in the kit baseline, 1 on murmur 1.x, 3 on kotland 1.x. Required findings from each launch's first return, its `Required:` line; for murmur's baseline, from the `Real bug` and `Drift` rows of its older return table (marked `*`: 10 of 11 plan returns, 14 of 16 base returns, 1 of 2 person-facing, per the first run's `parsed` column; since `econ.py`'s reader took the rows fallback, the regenerated column counts them as lines).

| Set | Plan | Work, base | Model-facing | Person-facing | Work launches a task |
|---|---|---|---|---|---|
| kit, baseline | 1.00, 3.76, $2.00 | 1.06, 1.15, $2.18 | 1.03, 1.71, $2.12 | 0.73, 0.67, $1.92 | 2.82 |
| kit, 1.x | 1.00, 4.83, $2.55 | 1.00, 2.17, $2.00 | 0.67, 2.50, $1.37 | 0 | 1.67 |
| kit, recorded (§2) | 4.05 | 1.34 | 1.71 | 1.18 | 2.6 |
| murmur, `xhigh`, skills named | 0.79, 5.45\*, $3.70 | 1.14, 1.44\*, $3.33 | 0 | 0.14, 2.50\*, $3.33 | 1.29 |
| murmur, 1.x | 1.00, 3.95, $4.08 | 1.00, 2.37, $3.71 | 0.53, 1.60, $3.21 | 0.42, 0.88, $1.72 (3 of 8 found none) | 1.95 |
| kotland, skills named | 1.00, 3.67, $2.19 | 1.00, 1.33, $2.30 | 0.83, 1.40, $1.68 | 1.00, 1.17, $2.36 | 2.83 |
| kotland, 1.x | 1.00, 4.50, $2.39 | 1.00, 2.17, $2.57 | 0.83, 1.20, $1.62 | 1.00, 1.33, $1.77 | 2.83 |

Every 1.x session and every 1.x reviewer ran at `xhigh` (`phase1.txt:61`, `:64`, `:146-164`).

**F. The text read on every task**, counted as kit 0.20's `lifecycle context` counted it, a CRLF as one (`phase1_text.txt:3-20`).

| Repository | Before | At the move | Now | #118 |
|---|---|---|---|---|
| murmur (`AGENTS.md`, `.claude/rules/`, the commands' front matter) | 32,176 at `df6c2198` | 10,070 at `0e2108d1` | 10,070 at `origin/main` | 32,179 → about 10.1K |
| kotland (`AGENTS.md`, the card skill's front matter) | 17,762 at `7cb5adc^` | 7,925 at `7cb5adc` | 8,547 at `origin/main` (`AGENTS.md` +622) | 17,762 → 7,925 |
| kit (`task_review.md` or `task.md`, the task skills, the reviewer, `AGENTS.md`; bytes) | 101.9K at `c7fce05` (§3: 44.8 + 41.5 + 5.1 + 10.5) | 36.7K at v1.0.0 | 40.1K at v1.2.0 | not in #118's table |
| kit, one read each: the developer (the method and `AGENTS.md`) / a reviewer (the method and its definition) | 55.3K / 49.9K | 24.5K / 18.0K | 26.2K / 18.6K | — |

The last row leaves out the skills the developer runs and the `AGENTS.md` every reviewer reads (`agents/reviewer.md:17`): what each reads is more than it shows.

#### Findings (Phase 1)

| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | Murmur's median task fell from $46.73 (recorded $44.51) to $28.23 on 1.x, −40% (p 0.05), and nearly all of the fall is effort: the `max` sessions are gone (12 of 26 baseline sessions, median $62.54; none of 19 on 1.x). Like with like at `xhigh`, $30.53 → $28.23 is −8% (p 0.79), and −6% from the first skill on, both within noise. | `phase1.txt:21-24`, `:41-42` | seen — `phase1.txt:22` (`max` n=12, $62.54), `:23` (`xhigh` n=14, $30.53, −8%, p 0.79), `:61` (every 1.x session at `xhigh`) | **Acceptable** |
| 2 | At `xhigh`, murmur's main session got cheaper on 1.x and its reviewers dearer, and the two nearly cancel. Main-session cache reads fell from $12.73 to $9.00 a task (45% → 35%), the peak context from 504K to 366K, the answers phase from $2.52 to $0.35. The reviewers' share rose from 21% to 36%: work launches went from 1.29 to 1.95 a task as the model-facing (0 → 0.53) and person-facing (0.14 → 0.42) lenses began to fire. The person-facing lens returned 0.88 required findings a launch at its first pass; 3 of 8 launches found none. | `phase1.txt:60-61`, `:75-76`, `:103-104`, `:129-131`, `:144-147` | seen — the numbers as cited. inferred — the lenses fire because 1.x's review skill launches each lens whose paths the diff touches (`skills/review/SKILL.md:14`) through `lifecycle lenses`, and murmur kept its lens tables (orwir/murmur#1139, D3) | **Acceptable** |
| 3 | Kotland's median task shows no detectable change on 1.x: $18.86 → $23.17, +23% (p 0.66), and +10% (p 0.80) from the first skill on. Its process cost held ($16.03 → $15.92), and so did its work launches (2.83 a task before and after). The rise sits in implementation: implement plus answers grew from $2.98 to $6.36, main-session calls from 100 to 172, the maintainer's messages from 4 to 8 a session. A release phase, 8% of the 1.x set's cost, sits outside both figures. | `phase1.txt:25-27`, `:43-45`, `:63-64`, `:78-79`, `:92-93`, `:154-163` | seen — the numbers as cited. inferred — larger tasks (the task mix), not the kit: the process phases did not move | **Acceptable** |
| 4 | The kit's 1.x figure ($14.71, −18% against $17.92, p 0.49) rests on 6 sessions from the 11 hours after the cut, 2 of them not single tasks: one spent $57.07 of $65.58 before its first skill, $43.78 of it on research subagents; the other ran 191 machine minutes. From the first skill on, the median falls from $17.61 to $10.70 (−39%, p 0.13). The review phase's reviewers fell from $5.82 to $3.37 a task and work launches from 2.82 to 1.67, the person-facing lens dropping from 0.73 launches a task to 0. Six non-release kit commits landed after the last session started (2026-12-03 09:27Z): three inside that 191-minute session's span, and `87aec43`, `8cf02f1` and `fca6717` (12-05 to 12-07) with no kit task session in the Claude Code logs. | `phase1.txt:16-17`, `:34-35`, `:47-50`, `:68-69`, `:113-121` | seen — `phase1.txt` as cited; `git log --since=2026-12-03T09:27Z 42377b8` (`fc8ad20`, `8abf41f`, `7bfbfe6` at 10:51–11:21Z; `87aec43`, `8cf02f1`, `fca6717`); the session's span in `sessions.json`, 09:27–12:40Z. inferred — the last three ran in Antigravity, whose index holds kit-workspace conversations on those days (the lead's read, not claim-checked) | **Acceptable** |
| 5 | #118's text figures reproduce: murmur 32,176 → 10,070 (recorded 32,179 → 10,097, within 0.3%), kotland 17,762 → 7,925 exactly. Murmur's set has not changed since the move; kotland's `AGENTS.md` grew 622 characters (+8%) in four commits, and the kit's own set grew from 36.7K to 40.1K (+9%) since 1.0. That growth's direct cost is under $0.01 a kotland task. | `phase1_text.txt:4-11`, `:17-19` | seen — `phase1_text.txt` as cited; kotland's `git log 7cb5adc..origin/main -- AGENTS.md` lists 4 commits. inferred — the cost: 622 characters ≈ 155 tokens × 172 calls × $0.20/M | **Acceptable** |
| 6 | `econ.py` left `required` empty in all 299 rows of `sessions.json`, because reviewers return through a `SubagentHandback` tool call and its `subagents` kept only text blocks; it had no `Real bug` and `Drift` row fallback for murmur's older returns; and it counted a reviewer whose packet sat in a file as `other`: 11 launches in Phase 1's sets (7 in the kit baseline, 1 on murmur 1.x, 3 on kotland 1.x). So `sessions.json` undercounted work launches and put their cost under other subagents. Phase 2 #5 found the same independently. Fixed (`econ-reads-handback`). | `econ.py`, `subagents` and `required_count` | seen — `sessions.json` before the fix: no row with a `required` entry; after it, 208 of 299; `phase1.txt:111`, `:114-116`, `:145`, `:160-162` (the "file" count) | **Drift** |
| 7 | Phase 0's #1 is partly wrong: murmur's recorded selection does reproduce. Selected by the economy review's § Method rule (logs modified on or after 2026-11-23, started before 12-02, the skills named), it gives exactly n=21, $44.51, $11.26–93.20, `xhigh` n=14 $30.53, `max` n=7 $63.13. Phase 0's first run selected by each session's end date, and its `is_task` second arm (a plan and a work reviewer launched, no skill named) added 4 murmur sessions, which moved murmur's `xhigh` median from $30.53 to $38.56 and turned a −8% into a −27%; the same arm added one kotland and one kit session. Machine minutes still do not reproduce (murmur 105 against 78), and long idle gaps do not explain it: capping each gap at 10 minutes moves the kit only from 57 to 56. Corrected: the arm is dropped and Phase 0 shows both windows. | `agg.py`, `is_task` and the baseline's selection; Phase 0 #1 | seen — `phase1.txt:9` (by each log's current mtime), `:21-23`, `:34`; the arm's effect from the first run's output, before the arm was dropped | **Drift** |
| 8 | Of the kit's recorded yields (§2: plan 4.05, base 1.34, model-facing 1.71, person-facing 1.18), read from each launch's first return on the rebuilt task sessions, model-facing reproduces (1.71) and the others fall short (plan 3.76, base 1.15, person-facing 0.67), though 125 of the 126 returns have a `Required:` line. A yield comparison for the kit stands on the rebuilt baseline. | `docs/reviews/2026-12-economy-review.md:87-92` | seen — `phase1.txt:113-116`. inferred — §2 counted every launch in all 145 sessions, not only task sessions (53 base launches there against 35 here). unverified — the exact cause; counting every launch since 2026-11-23 with `phase1.py`'s reader would settle it | **Drift** |

#### Action items (Phase 1)

- [x] **`econ-reads-handback` [DONE]** — `econ.py` reads a reviewer's first `SubagentHandback` message, else its last text; takes Required from its `Required:` line, else from its `Real bug` and `Drift` rows (§ Method's fallback); and counts a launch of agent type `lifecycle:reviewer` as a reviewer, its lens from the description. `phase1.py` reads the first return too; `sessions.json`, `phase0.txt` and `phase1.txt` are regenerated. Addresses #6, and Phase 2 #5 (`econ-handback-returns`, merged here). (commit `17e0817`)
- [x] **`murmur-baseline-like-for-like` [DONE]** — As a correction: murmur's baseline is the recorded selection by § Method (n=21, $44.51; `xhigh` n=14, $30.53), which the scripts now reproduce exactly; `is_task`'s second arm, which compared unlike sessions, is dropped, and Phase 0 #1 is restated. Addresses #1, #7. (commit `17e0817`)
- [x] **`remeasure-gengfu-ideas` [LEFT IN #118]** — Merged into Phase 0's item, which now names the kit: its n=6 fall in the 11 hours after the cut, 2 of them not single tasks. Addresses #4.

Unverified, with what would settle each:

- Where `87aec43`, `8cf02f1` and `fca6717` were made: the kit-workspace conversations in Antigravity's index on 2026-12-05 to 12-07, read against those commits.
- Why murmur's base context fell by 14K tokens (93K → 79K) when its text cut is worth about 5.5K: one baseline session's first request, split by source.
- The recorded machine minutes: the economy review's own script, which aged out.
- The kit's recorded yields (#8): every launch since 2026-11-23 counted with `phase1.py`'s reader.

What can go: `agg.py`'s `is_task` second arm — DONE, dropped. Every 1.x session names the skills, and on the baseline the arm only added 6 sessions the recorded numbers left out (4 murmur, 1 kotland, 1 kit).

#### Claim check (Phase 1)

Wave 1's, by Claude (Opus 5.5) as the kit's reviewer agent.

- P1 #1 · true → stands.
- P1 #2 · partly true — the person-facing yield read each launch's last return, a second pass's where the reviewer was resumed. → corrected: 0.88 a launch at the first pass, 3 of 8 none.
- P1 #3 · true; a release phase sits outside both figures → stands, the release phase named.
- P1 #4 · partly true — six non-release commits landed after 09:27Z, not four, three inside the 191-minute session; $43.78 of the $57.07 went to subagents, not all of it. → corrected, on the regenerated figures.
- P1 #5 · true → stands.
- P1 #6 · true; `econ.py` also lacked § Method's row fallback → stands, the fallback added with the fix.
- P1 #7 · true → stands, restated in the past tense now the arm is dropped.
- P1 #8 · partly true — the reader took each launch's last return, so the rebuilt yields were lower bounds. → corrected: re-read from the first return, model-facing reproduces.
- P1 Snapshot A · true; the recorded column left out kotland's 47 minutes → stands, the 47 added.
- P1 Snapshot B, C, D · true → stand; regenerated on the corrected selection.
- P1 Snapshot E · partly true — the work lenses' yields came from the last return; murmur's person-facing 2.50 carried no star. → corrected: regenerated from the first return, the star added.
- P1 Snapshot F · true; the one-read row leaves out `AGENTS.md` for a reviewer and the skills for the developer → stands, with a note.
- P1 `econ-reads-handback` · partly true — `phase1.py` read the last handback, `phase2.py` the first, and the fix needed the row fallback. → corrected: both readers take the first return; the fallback kept.
- P1 `murmur-baseline-like-for-like` · true → done, as a correction.

What can go: the "Phase 0's set" rows, which the dropped arm made identical to the skills-named set — removed.

---

## Phase 2 — Where a 1.x task's cost goes, and what could cost less

Why: the maintainer's request of 2026-12-08, further optimizations beyond #123.

### 2.1 Sub-checks

- #123's measure on 1.x: whole-body issue writes and reads a task session, per repository, and the body's size.
- The main session's context: its base, peak, calls and cache-read share; compactions.
- Cache paid twice: the 1-hour cache written again after an idle gap; a reviewer's 5-minute cache at a second pass.
- Reviewer launches by kind, their cost and yield; launches by the unguarded fallback on 1.x (`7f26d90`'s Watch line).
- Other subagents: what they are and what they cost.
- The economy review's levers (E1–E10): which 1.x holds, which were cut or never tried (E8's trial under #92).
- Each lever found: its estimated saving, how a trial would measure it, its quality risk, ranked.

Run by a phase agent; scripts and output: `2026-12-economy-study/phase2.py`, `phase2.txt`.

#### Checks run (Phase 2)

- #123's measure on 1.x: whole-body issue writes and reads a task session, by repository, with what they cost → finding → #1
- The main session's context: base, peak, calls, cache-read share and compactions → finding → #2. What a compaction itself costs (its summary call and the rewrite after it) is unrun, for time: the usage of the call carrying the compact summary and of the first call after each `compact_boundary` would settle it.
- Cache paid twice: the main session's 1-hour cache after idle gaps, and the reviewers' 5-minute cache at a second pass → finding → #3
- Reviewer launches by kind, their cost and yield, and any unguarded fallback (`7f26d90`'s Watch line) → finding → #4, #5
- Other subagents, classified by script from each one's description and first message → finding → #6
- The economy review's levers E1–E10 in 1.x, and E8 under #92 → finding → #7, #2
- Levers beyond #123, ranked → finding → #2, #7 (the action items)

#### Snapshot (Phase 2)

The 31 sessions `agg.is_task`, `agg.on_1x` and `agg.MOVED` select: kit 6, murmur 19, kotland 6. Medians unless marked; text counted as tokens at 4 characters each.

**#123's measure** (`phase2.txt:2-23`)

| | kit | murmur | kotland | all |
|---|---|---|---|---|
| Body writes a session, median (max) | 6.5 (9) | 7 (11) | 8 (16) | 7 (16) |
| Writes patching a file (heredoc script, script, Edit) / writes retyping the full text | 30 / 5 | 133 / 2 | 46 / 1 | 209 / 8 |
| Body reads into context a session, median (max) | 8.5 (12) | 6 (20) | 7 (11) | 7 (20) |
| Reads redirected to a file (total) / piped through a filter (total) | 25 / 23 | 103 / 53 | 42 / 19 | 170 / 95 |
| Characters a read brings into context: median / median of reads ≥4K | 3,837 / 6,845 | 1,615 / 8,091 | 2,188 / 6,585 | 1,834 / 7,139 |
| Output plus carried context, a session | $0.36 (2.3%) | $0.34 (1.1%) | $0.38 (1.9%) | $0.35 (1.5%) |
| Calls holding a body read or write, and the context the next call re-reads | 14, $0.50 (3.7%) | 14, $0.54 (2.2%) | 14, $0.62 (2.9%) | 14, $0.56 (2.3%) |

**The main session's context** (`phase2.txt:27-57`)

| | kit | murmur | kotland | all |
|---|---|---|---|---|
| Base / peak / mean context | 78K / 308K / 207K | 79K / 366K / 220K | 78K / 365K / 222K | 79K / 365K / 215K |
| Calls | 91 | 214 | 172 | 185 |
| Cache reads: share of the main session / of the whole session | 45% / 22% | 56% / 34% | 52% / 31% | 53% / 33% |
| Sessions compacted (compactions) | 2 of 6 (3) | 13 of 19 (23) | 4 of 6 (5) | 19 of 31 (31) |

- Every compaction was automatic, at 364–370K tokens.
- Calls from implementation onward (implement, review, answers, complete): kit 38, murmur 131, kotland 92, at a mean context of 206–266K by phase (murmur's answers 206K, the kit's implementation 234K, the rest 235–266K).

**Where a task's cost goes**, median shares (`phase2.txt:186-189`): the main session's cache reads 33%, reviewers 38%, its output 13%, its cache writes 14%. The median session costs $24.82 (kit $14.71, murmur $28.23, kotland $23.17).

**Cache paid twice** (`phase2.txt:95-123`)

- Main session: 100 idle gaps of 5–60 minutes, none rewrote the cache; 4 gaps over 60 minutes, in 4 sessions, rewrote it, $7.45 in all (about $0.24 a task).
- Reviewer second passes: 12, costing $4.61 over a warm cache in all (about $0.15 a task), $0.20 of it from the kit's three that came back within 5 minutes. Six came back after more than 5 minutes, all on murmur or kotland; 3 of the 12 second returns held a required finding.
- Subagents write only the 5-minute cache; the main session the 1-hour cache, except 216K tokens on kotland.

**Launches by kind** (`phase2.txt:144-151`): mean cost and required findings a launch; *None* counts launches returning no required finding.

| Kind | Launches | A session | Cost | Required a launch | None |
|---|---|---|---|---|---|
| plan | 31 | 1.00 | $3.48 | 4.23 | 1 |
| work: base | 29 (+2 with the packet in a file) | 0.94 | $3.26 | 2.21 | 2 |
| work: model-facing | 18 (+1 in a file) | 0.58 | $2.54 | 1.61 | 5 |
| work: person-facing | 13 (+1 in a file) | 0.42 | $1.97 | 1.00 | 4 |

- All 95 launches ran as `lifecycle:reviewer` at `xhigh`; none fell back to the unguarded route (`phase2.txt:160`).
- A reviewer's cost by output / cache reads / 5-minute writes: kit 43/27/31%, murmur 27/46/28%, kotland 44/23/33% (`phase2.txt:154-156`).

**Other subagents** (`phase2.txt:171-177`)

- kit: 12 general-purpose agents in 3 of 6 sessions, $50.53 in all, each from a 55K base context against a kit reviewer's 15K: five studied another repository's history or logs ($33.36), five counted review records ($11.87), two searched for repeated tests ($5.30).
- kotland: 4 `web-fetch` reads of documentation pages, $0.94. murmur: none.

**E1–E10 in 1.x**

| Lever | State in 1.x | Evidence |
|---|---|---|
| E1: no session at `max` | holds: 31 of 31 sessions at `xhigh` | `phase2.txt:180-182` |
| E2: work reviewers at `high` | cut by `7f26d90` (#105) a day after #89 shipped it (`7defedf`), with no trial between; 95 of 95 launches at `xhigh` | `agents/reviewer.md:5`, `phase2.txt:145-151` |
| E3: a lens launches only on its paths | holds, through `lifecycle lenses` | `method/task.md:72`, `phase2.txt:148,150` |
| E4: a budget on the always-read text | cut by #106 (`d7801ca`): `lifecycle context` and `lifecycle method` gone, `task.md` (15,892 bytes) read whole; a kit reviewer's base context 15K (was 17K) | `tools/lifecycle/cli.py`, `phase2.txt:128` |
| E5: `lifecycle plan` edits the plan's state | cut by #106; plan edits back to `gh issue edit --body-file`, about 7 a task, patched by script | `method/task.md:44`, `phase2.txt:9` |
| E6: the plan round's shape triggers cut | holds: the round ran on 31 of 31 tasks | `phase2.txt:145` |
| E7: close-out waits on CI | kept, as recommended | — |
| E8: implementation in a fresh session | #92 closed by #105 without a trial; 1.x keeps only the rule that a cold session continues from the issue | `method/task.md:33`, #92's closing comment, 2026-12-02 |
| E9: the budget reaches a repository's own always-on text | cut with E4; a murmur reviewer's base context 21K against 15K elsewhere (was 31K against 17K) | `phase2.txt:131,128` |
| E10: the fallback launch | none on 1.x; its cause on murmur never confirmed (#93 closed by #105) | `phase2.txt:160` |

#### Findings (Phase 2)

| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | On 1.x, #123's measure costs about $0.91 a task, 3.8% of a session over all three repositories (the kit $0.86, 6.0%; murmur $0.88, 3.3%; kotland $1.00, 4.8%): output and carried context $0.35, plus $0.56 for the context the calls holding a body read or write make the next call re-read. 209 of 217 writes patch a file the body was redirected into rather than retype it, and a read brings about 0.5K tokens into context (about 1.8K for the 2.2 large reads a session), not #123's inferred 4–6K. #123's case on 1.x rests on effort and the body's bloat, not on cost. | orwir/lifecycle-kit#123, § Context | seen — `phase2.txt:3-10`, `:14-17`, `:20-23` | **Drift** |
| 2 | The main session re-reading its context is the largest single component of a session's cost on murmur and kotland, 34% and 31%, though the reviewers together take more (38% and 36%); over all three, a median of 185 calls at a mean context of 215K. Auto-compaction at about 365K caps the peak, and fired in 19 of 31 sessions (13 of 19 on murmur). From implementation onward murmur runs 131 calls at a mean context of 206–262K by phase, kotland 92, the kit 38. E8's fresh session was never trialled. | `method/task.md:33`; #92 | seen — `phase2.txt:27-30`, `:41-57`, `:186-189` | **Decision pending** |
| 3 | Cache paid twice is small: the 1-hour cache bridged all 100 gaps of 5–60 minutes; idle gaps over 60 minutes cost $7.45 across 31 sessions, and the 12 second passes $4.61 over a warm cache ($0.20 of it from the kit's three that came back within 5 minutes), about $0.39 a task together. Nothing worth new machinery. | main session and reviewer logs | seen — `phase2.txt:95-123` | **Acceptable** |
| 4 | All 95 reviewer launches on 1.x ran as `lifecycle:reviewer` at `xhigh`; none fell back to the unguarded route, so `7f26d90`'s Watch line has not fired. The plan round is still the best buy at 4.23 required findings a launch; the person-facing lens the weakest at 1.00, 4 of 13 launches returning none. | `agents/reviewer.md:5`; `method/task.md:173` | seen — `phase2.txt:144-151`, `:160` | **Acceptable** |
| 5 | `econ.py` misread 1.x reviewers: they return through the `SubagentHandback` tool, not as text, and its `subagents` kept only text blocks, so `sessions.json` held no Required count for any of the 31 sessions; and 4 launches whose packet sat in a file were classed `other`, $15.58 counted as other agents instead of reviewers (murmur $8.85, kotland $6.73). Fixed with Phase 1 #6 (`econ-reads-handback`): all 31 sessions now carry a Required count. | `econ.py`, `subagents` | seen — the first run's `phase2.txt:163` (0 of 31), now 31 of 31; `:165-167` test `subagent_kind` alone, which still says `other`: `subagents` reclassifies those launches by their agent type, and `sessions.json` now holds them as `(file)` reviewer kinds | **Drift** |
| 6 | The "other" subagents are the kit's research fan-outs in its own study-shaped tasks: 12 general-purpose launches, $50.53, in 3 of 6 kit sessions, each from a base context of 55K on the kit. Kotland's are 4 documentation fetches ($0.94); murmur has none. None is task machinery. | kit task sessions | seen — `phase2.txt:144`, `:171-177` | **Acceptable** |
| 7 | E2 (work reviewers at `high`) shipped in `7defedf` and was cut a day later by `7f26d90` without a trial, so effort's price in the work round was never measured. All 95 launches ran at `xhigh`; output is 27–44% of a reviewer's cost. | `agents/reviewer.md:5`; `7f26d90`'s body: "A reviewer launch names no effort level: the definition's xhigh applies to both rounds" | seen — `phase2.txt:145-156`; `git show 7f26d90` | **Decision pending** |

#### Action items (Phase 2)

- [x] **`fresh-session-after-go` [DONE]** (D2, widened by the maintainer and decided A 2026-12-08: an implementer subagent, the main session leading) — E8 again, now with a measured case (#92's closing gave "no measured case asks for one yet"). Addresses #2.
  - The question, widened: what is the main session for? Proposed split: the main session is where the maintainer talks and where decisions are made (*Clarify*, acting on returns, the brief, landing); a subagent is work by a contract, a packet in and a return out, no conversation (the reviewers today, an implementer next). *Clarify* stays in the main session: it is the conversation, and the plan round, still the best buy, rests on the planner's grasp of the code (the orchestration review's O2).
  - History: the orchestration review (2026-12-02) modelled this shape (S2) on 0.20, before the 1.0 cut; #92 and #100 closed unbuilt with 1.0, "no task has met the need". 1.x's numbers are this study's: murmur's main re-read 34% of a task, 13 of 19 sessions compacted.
  - Estimate, an upper bound, for a fresh context from "go": calls from implementation onward × 90K × $0.20/M — murmur 131 calls, about $2.4; kotland 92, about $1.7; the kit 38, about $0.7 — less the new context's cache writes, about $0.5–1.0. Net: murmur at most about $1.4–1.9 (5–7%), kotland at most about $0.7–1.2 (3–5%), the kit about nothing. The 90K offset lasts only until the old session's first compaction, and 13 of 19 murmur sessions and 4 of 6 kotland sessions compacted; what an avoided compaction saves is a separate item, not priced here. A subagent starts from a 15–21K base, not 79K, but writes only the 5-minute cache: each resume after the work round writes its context again (about $0.75 at 150K, the orchestration review §2).
  - Trial: five murmur tasks on 1.2.0, no kit change; at "go" the maintainer pastes the trial's line (on #118), and the main session launches one implementer subagent, described `Implement #<N>`, whose whole brief is the issue's accepted plan by `method/task.md`; the main session checks it by the gate and the diff, runs the review skill, and sends the work round's fixes back to the implementer. Measured once at least three have run, as Phase 3: cost, main calls, mean context and compactions from "go" on against Phase 1's murmur 1.x and `phase2.txt:42-45`; the implementer's base context, calls and rewrites on resume; required findings a work launch against murmur 1.x's 2.37 (first return); the maintainer's messages, rework and departures from "go" on.
  - Risk: reasoning from *Clarify* the issue does not hold is lost; the main session acts on returns without the implementation in its context.
  - **(A)** Trial on murmur only. **(B)** Keep one session a task, auto-compaction the cap. **(C)** Every repository at once. Route: an implementer subagent, or a new session the maintainer opens by hand.
  - **Recommended: (A), by the subagent route.** The subagent is the shape the question asks about, and every assistant on the kit launches one already (the reviewers); a new session tests only a hand-off, and only the desktop app starts one. Decided so, 2026-12-08.
  - Ran 2026-12-08 on five murmur tasks, measured in Phase 3; what follows from it is D4 (`implementer-subagent`).
- [x] **`work-reviewers-high` [NOT TAKEN]** (D3, decided B 2026-12-08: keep `xhigh`) — E2's trial, never run. Addresses #7.
  - Hypothesis: `high` cuts a work reviewer's output by about a third. Estimate: the work round costs about $4.7–5.9 a task (launches a session × median or mean cost, with or without the four file-packet launches; `phase2.txt:145-151`); a third off its 27–44% output share saves about $0.5–0.8 a task (2–3%). On murmur, where reads are 46% of a reviewer's cost, effort may buy exploration rather than thinking.
  - Trial: ten tasks with work reviewers at `high`; passes if required findings a launch stay within base 2.21 and the lenses' 1.0–1.6, and cost a launch falls.
  - Risk: missed findings; an effort named per launch reopens `7f26d90`'s Watch line.
  - **(A)** Run the trial. **(B)** Keep `xhigh` for both rounds.
  - **Recommended: (B).** At 2–3%, resting on reasoning, it does not pay for a second effort path and its risk. Revisit if the work round's share grows.
- [x] **`main-effort-implement` [NOT TAKEN]** — The main session at `high` while implementing. Addresses #2. Hypothesis: the whole main output is 13–16% of a session (about $3.2), implementation's part unmeasured (on the kit baseline Clarify alone holds 45K of 126K output tokens); a third off implementation's part is at most about $1 a task. The maintainer's own setting, not the kit's; no measured number supports it, and it carries the highest quality risk, the code being written at that level. **Recommended: not now;** revisit after `fresh-session-after-go` reports. Not taken at close-out: the trial ended (D4, A), and no measured number supports it.
- [x] **`123-measure-on-1x` [DONE]** — As a comment on #123, 2026-12-08, with the maintainer's order: #123 after the implementer trial, its Clarify reading the trial's result. Relayed #1: on 1.x its cost case is about $0.91 a task (3.8%; by repository $0.86–1.00, 3.3–6.0%), its reads about 0.5K tokens, not 4–6K, and it already patches rather than retypes; it stands on effort and the body's bloat. Addresses #1.
- [x] **`econ-handback-returns` [DONE]** — Merged into Phase 1's `econ-reads-handback`. Addresses #5.

What can go: nothing new to cut. 1.0's cut of E4, E5 and E9 cost almost nothing on 1.x: reviewer base contexts fell to 15–21K, and plan edits patch rather than retype. Cache paid twice and the app's plan-pane calls (4 a session, $0.20, outside the kit; `phase2.txt:87-90`) need no machinery.

#### Claim check (Phase 2)

Wave 1's, by Claude (Opus 5.5) as the kit's reviewer agent.

- P2 #1 · partly true — the share is 3.8% over all, 3.3–6.0% by repository, not 2–4%; kotland's is about $1.00. → corrected.
- P2 #2 · partly true — the largest single component, not the largest cost: the reviewers together take more; murmur's answers run at 206K. → corrected.
- P2 #3 · partly true — $4.61 is the excess over all 12 second passes, not the late ones'. → corrected.
- P2 #4 · true → stands.
- P2 #5 · partly true — the misread sits in `subagents`, not `required_count`. → corrected; fixed.
- P2 #6 · true; the kit's own base context is 55K → stands, 55K given.
- P2 #7 · true → stands.
- P2 Snapshots · true, except the context range (murmur's answers 206K, the kit's implementation 234K) and E4's 15,892, which is bytes. → corrected.
- P2 `fresh-session-after-go` · partly true — the saving is an upper bound: the offset ends at the first compaction. → corrected.
- P2 `work-reviewers-high` · partly true — the work round is about $4.7–5.9 a task, the saving $0.5–0.8 (2–3%); (B) unaffected. → corrected.
- P2 `main-effort-implement` · partly true — $3.2 is the whole main output; about $1 is an upper bound. → corrected.
- P2 `123-measure-on-1x` · partly true, as #1 → corrected.
- P2 `econ-handback-returns` · partly true — `phase1.py` needed the same change; the item duplicates Phase 1's. → merged, done.

What can go: nothing in Phase 2.

---

## Phase 3 — The implementer trial (lead)

Why: D2, decided A 2026-12-08 (`fresh-session-after-go`). Five murmur tasks ran the trial on 2026-12-08, all on kit 1.2.0: orwir/murmur#1122, #1130, #1131, #1114 and #1092.

### 3.1 Sub-checks

- Cost from "go" on, by who pays (the main session, the implementer, the reviewers), against wave 1's 19 murmur task sessions on 1.x (the control), raw and normalized by task size two ways: the same task's clarify, and the lines its pushed commit changed.
- The main session from go: calls, mean and peak context, compactions.
- The implementer: its base context, its calls and cost before its first edit, and what each resume rewrote.
- Required findings a work launch at the first return, against 2.37.
- The maintainer's messages from go; the departures and `Taken after go:` lines each issue records; whether the main session edited code from go.

Run by the lead: one question on five sessions. "Go" opens the implement phase as `econ.py` opens it, the maintainer's first message after the clarify skill started. Scripts and output: `econ.py` over murmur from 2026-12-08 into `trial_sessions.json`, then `phase3.py`, `phase3.txt`. Departures and `Taken after go:` lines counted from each issue's body, `gh issue view <N> -R orwir/murmur --json body`, read 2026-12-08 after all five closed.

#### Checks run (Phase 3)

- Cost from go against the control, raw and normalized → finding → #2
- The implementer's overheads, and the trial with them removed (estimated) → finding → #3
- The main session from go: calls, context, compactions → finding → #4
- Work yield at the first return, the maintainer's messages, departures, after-go lines and main-session edits → finding → #1, #5
- Not run: whether compaction harmed any control task. A read of the 13 compacted sessions' work after the compaction against their plans and hand-backs would settle it.

#### Snapshot (Phase 3)

**A. Each trial task** (`phase3.txt:6-10`, `:47-51`)

| Issue | Session | Lines, files changed | Session | Clarify | From go: main / implementer / reviewers | Main calls from go | Compacted | Maintainer's messages from go | Fixes sent to the implementer |
|---|---|---|---|---|---|---|---|---|---|
| orwir/murmur#1122 | 364bca35 | 294, 21 | $26.75 | $8.29 | $3.55 / $7.56 / $7.36 | 46 | no | 2 | 2 |
| orwir/murmur#1130 | 786918ab | 706, 37 | $48.37 | $9.58 | $5.65 / $22.34 / $10.80 | 66 | once, from go | 5 | 3 |
| orwir/murmur#1131 | 556051b2 | 195, 20 | $22.81 | $7.45 | $3.81 / $6.04 / $5.51 | 52 | no | 3 | 1 |
| orwir/murmur#1114 | 29573b73 | 88, 6 | $11.54 | $4.33 | $2.09 / $2.90 / $2.22 | 41 | no | 2 | 1 |
| orwir/murmur#1092 | afdce8b1 | 204, 10 | $15.62 | $6.52 | $2.69 / $4.03 / $2.38 | 39 | no | 3 | 0 |

**B. The trial against the control**, medians; p is Phase 1's permutation test (`phase3.txt:14-39`)

| Measure | Control, n=19 | Trial, n=5 | Change | p |
|---|---|---|---|---|
| Lines changed by the task's commit | 463 (n=16) | 204 | −56% | 0.30 |
| Clarify, with its plan round | $10.13 | $7.45 | −26% | 0.16 |
| Session | $28.23 | $22.81 | −19% | 0.51 |
| **From go: all** | $17.27 | $15.36 | −11% | 0.78 |
| From go, as a multiple of the same task's clarify | 1.83 | 2.06 | +13% | 0.38 |
| From go per 100 lines changed | $4.14 (n=16) | $6.28 | +52% | 0.26 |
| From go: main session | $10.32 | $3.55 | −66% | 0.02 |
| From go: implementer | — | $6.04 | | |
| From go: reviewers | $6.90 | $5.51 | −20% | 0.86 |
| From go: main calls | 153 | 46 | −70% | 0.02 |
| From go: main mean / peak context | 225K / 366K | 265K / 295K | +18% / −19% | 0.07 / 0.09 |
| Sessions compacted | 13 of 19 | 1 of 5 | | |
| The maintainer's messages from go | 4 | 3 | | 0.64 |
| Work launches | 2 | 2 | | |
| Machine minutes: session / from go | 71 / 46 | 52 / 38 | −27% / −18% | 0.21 / 0.39 |

**C. The implementer** (`phase3.txt:47-69`): base context, then its calls and cost before its first edit, its resume past 5 minutes, and what its base costs above a reviewer's (21.1K).

| Session | Base / peak | Calls, cost | Before its first edit | Late resume: gap, context rewritten, excess | Extra base |
|---|---|---|---|---|---|
| 364bca35 | 52.7K / 252K | 111, $7.56 | 36 calls, $1.95 | 659 s, 233K, $1.12 | $1.01 |
| 786918ab | 52.7K / 367K | 326, $22.34 | 31 calls, $1.73 | 732 s, 311K, $1.49 | $2.36 |
| 556051b2 | 52.7K / 221K | 96, $6.04 | 35 calls, $1.65 | 550 s, 202K, $0.97 | $0.91 |
| 29573b73 | 52.7K / 129K | 53, $2.90 | 15 calls, $0.84 | 474 s, 127K, $0.61 | $0.64 |
| afdce8b1 | 52.7K / 219K | 62, $4.03 | 23 calls, $1.42 | none | $0.54 |

- Each packet was the trial line's 484 characters; the first return 3.9–4.9K characters; the main session's check of it, by the gate and the diff, 9–14 calls reading 15–51K characters.
- Both overheads removed, estimated (`phase3.txt:61-69`): the implementer from a reviewer's base until its first resume past 5 minutes, and every call from that resume on made by the main session instead, at its own mean context from go and with the same output. From go, median $13.78, 1.85× its clarify, against the control's $17.27 and 1.83×: $0.54–1.88 a task less than the trial as run, median $1.58.

**D. Yield and the plan's record**

- Work reviewers' required findings at the first return: base 1.60 a launch (n=5, 1 none) against the control's 2.37 (n=19); model-facing 0 (n=1) against 1.60; person-facing 1.33 (n=3) against 0.88 (`phase3.txt:42-43`).
- Departures on the issue: trial 0, 13, 1, 0, 1 (median 1); the control's 18 issues, median 5 (0–14). `Taken after go:` lines: trial median 2 (1–13), control median 2 (0–9).
- No trial session's main session edited code from go (`phase3.txt:6-10`).

#### Findings (Phase 3)

| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | The trial ran as #118's line briefed it in 5 of 5 tasks: one general-purpose subagent described "Implement #<N>" launched at go with the 484-character packet, no code edited by the main session from go, and the work round's fixes sent to that subagent in 4 of 5 (one to three each; none in #1092). | the trial's line on #118 | seen — `phase3.txt:6-10`, `:47-51` | **Acceptable** |
| 2 | The trial shows no detectable change in cost. From go, a task cost $15.36 against the control's $17.27 (−11%, p 0.78); normalized by task size it cost more, 2.06× its clarify against 1.83× (p 0.38) and $6.28 per 100 lines against $4.14 (p 0.26). The session's −19% (p 0.51) rides on smaller tasks: clarify −26%, lines −56% (p 0.30). The main session's cost from go fell by two-thirds ($10.32 → $3.55, p 0.02), and the implementer spent most of it again ($6.04). | the implementer route | seen — `phase3.txt:14-39` | **Decision pending** |
| 3 | Where the saving went: three overheads of a fresh general-purpose context. Its base is 52.7K tokens against a reviewer's 21.1K, $0.54–2.36 a task; its cold start takes 15–36 calls and $0.84–1.95 before its first edit, and over its run it re-reads a median 169K characters the main session had already read (Phase 4 #3); and the work round takes 474–732 seconds, so in 4 of 5 tasks the fixes resumed it past its 5-minute cache, rewriting 127–311K tokens for $0.61–1.49. Removing the first and the last, estimated, saves $0.54–1.88 a task (median $1.58) and leaves the trial at 1.85× its clarify, level with the control's 1.83×: no saving against the size of the task. | the trial's sessions | seen — `phase3.txt:47-69`, `:76` (the implementer's re-read). inferred — the estimate's model: the main session making the calls from the late resume on, at its own mean context and with the same output | **Acceptable** |
| 4 | From go the main session made 46 calls against 153 and compacted in 1 of 5 sessions against 13 of 19; its mean context rose from 225K to 265K (p 0.07), since it carries Clarify's context through every call instead of compacting it away. | the main session | seen — `phase3.txt:22-25`, `:33`. inferred — the cause of the higher mean | **Acceptable** |
| 5 | Quality shows no change at n=5: work-base findings at the first return 1.60 against 2.37, departures a median 1 against 5, `Taken after go:` lines 2 against 2, the maintainer's messages from go 3 against 4. Five tasks settle no quality claim either way. | the trial's issues | seen — `phase3.txt:26`, `:42-43`; the issues' bodies, read 2026-12-08 | **Acceptable** |

#### Action items (Phase 3)

- [x] **`implementer-subagent` [NOT TAKEN]** (D4, decided A 2026-12-08: end the trial; no kit change) — After the trial: does the implementer stay a subagent? Addresses #2, #3.
  - **(A) End the trial;** one session a task stays, with no kit change. Nothing measured is lost or saved; the main session keeps compacting in about two of three murmur tasks, with no failure from it on record (unverified, Checks run).
  - **(B) Adopt it in the kit:** an implementer agent definition with a reviewer's tools plus Edit and Write, the work round's fixes made by the main session, and the method's Implement step naming the route; measured again over ten tasks across repositories. Estimated saving against the trial as run $0.54–1.88 a task (median $1.58), which against the task's size is none: 1.85× its clarify against the control's 1.83× (#3); it adds an agent definition, a method step and a second implementation route to every repository on the kit.
  - **(C) Five more murmur tasks with (B)'s two changes** before deciding: (B)'s agent definition must be released to reach murmur, so (B)'s change without its method text.
  - **Recommended: (A).** The trial shows the shape works, not that it pays: what the main session saves, a fresh context spends on its base, its cold start and its cache. Reopen it when a task's failure is traced to a compaction, or a task outgrows one context.

- [x] **`123-resume-scope` [DONE]** — The maintainer, 2026-12-08, after D4: a written record of the task's state is the safe way across a compaction, a failed process or a change of model or harness, without measuring what compaction loses. Relayed to #123 as a comment, 2026-12-08: its case is resuming, not cost; compaction and the handoff come into its scope; each trial implementer started from the issue alone and the route ran in 5 of 5 tasks (#1), though five tasks settle no quality claim (#5), so what a resuming session lacks is the state in flight; with A one session writes it; and its Clarify answers where that state lives, when it is written, what makes a compacted session read it again, and how a resume is tested. Addresses #2.

What can go: the trial's line on #118, D4 answered A.

#### Claim check (Phase 3)

Wave 2's, by Claude (Opus 5.5) as the kit's reviewer agent. The reviewer's guard refused a run of `phase3.py`, so it read the script against its output, the session costs in `trial_sessions.json`, the commits' sizes in murmur's history, and the 23 issues' bodies.

- P3 Snapshot A · true → stands.
- P3 Snapshot B · partly true — the lines row counted the three control tasks with no pushed commit as 0 lines. → corrected: `phase3.py` leaves a missing measure out, 463 (n=16) against 204, −56% (p 0.30); regenerated.
- P3 Snapshot C · partly true — the estimate kept the implementer's own cost of the calls it moved to the main session, paying their context twice. → corrected: the calls from the late resume on are moved whole; median $13.78, 1.85× its clarify.
- P3 Snapshot D · true → stands.
- P3 #1 · true → stands.
- P3 #2 · partly true, as Snapshot B → corrected; the conclusion stands.
- P3 #3 · partly true — the 169K re-read spans the implementer's run, not its cold start; and the estimate, as Snapshot C. → corrected: with both overheads gone the trial is level with the control against task size.
- P3 #4 · true → stands.
- P3 #5 · true → stands.
- P3 `implementer-subagent` · partly true — "$1–2" named no baseline. → corrected: $0.54–1.88 a task against the trial as run, median $1.58; (A) unaffected.
- P3 "go" · true → stands.
- P2 `fresh-session-after-go`'s added line, and the register row · true → stand.

What can go: nothing in Phase 3.

---

## Phase 4 — What passes between a session and its subagents (lead)

Why: the maintainer's request of 2026-12-08, with the trial's issues: how efficient the exchange between the main session and its subagents is, and what could be optimized.

### 4.1 Sub-checks

- What each kind of subagent receives (its packet) and returns, and what the main session pays to carry the return.
- What each loads before its packet: its base context by agent type, and what makes it.
- What it reads of sources the main session had already read, and what a session's launches each read alike: the method, the issue, the diff.
- What a resume rewrites.

Over the 36 task sessions on 1.x: wave 1's 31 (kit 6, murmur 19, kotland 6) and the trial's 5. Run by the lead in `phase3.py`, its section 5 (`phase3.txt:71-120`). A read counts a `Read` call, or a shell `cat`, `head`, `tail` or `sed -n` of a file, `gh issue view` and `git diff` or `git show`, matched to the main session's earlier reads by the path within the checkout, an issue by its number, and `git diff` and `git show` as one source whatever their arguments, so a subagent's diff counts as a re-read once the main session has run any; a read's carried cost is its tokens written once to the 5-minute cache and read by each later call of the subagent.

#### Checks run (Phase 4)

- Packets and returns, by kind of subagent → finding → #1
- Base context by agent type, and its parts from each launch's attachments and tool list → finding → #2, #4, #5
- Re-reads of what the main session had read; the method, the issue and the diff each launch reads → finding → #3, #6
- Resumes by gap → finding → #7
- Not run: whether a Claude Code agent definition can leave out the MCP servers' instructions (#4); Claude Code's agent documentation, then one reviewer launch read for its `mcp_instructions_delta`, would settle it.

#### Snapshot (Phase 4)

**A. By kind of subagent**, medians (`phase3.txt:72-77`)

| Kind | Launches | Base context | Packet, characters | Calls | Cost | Re-read of what the main session read: characters, carried | Return: characters, carried by the main session |
|---|---|---|---|---|---|---|---|
| plan | 36 | 20.9K | 3,190 | 53 | $3.03 | 152K, $0.51 | 8,540, $0.04 |
| work: base | 36 | 21.1K | 3,342 | 53 | $2.89 | 166K, $0.52 | 5,536, $0.02 |
| work: a lens | 37 | 20.6K | 2,938 | 33 | $1.86 | 97K, $0.24 | 5,087, $0.02 |
| implementer | 5 | 52.7K | 484 | 96 | $6.04 | 169K, $0.93 | 7,785, $0.03 |
| other (research, documentation fetches) | 17 | 53.3K | 2,979 | 18 | $2.07 | 0 | 4,712, $0.02 |

**B. What makes a base context** (`phase3.txt:79-105`)

| Agent type | Base, less the packet | Tools | Loaded only here, characters |
|---|---|---|---|
| general-purpose (n=17) | 52.6K | 49 | skill listing 21,760; deferred-tool list 16,651; agent listing 5,393 |
| `lifecycle:reviewer` (n=109) | 20.2K | 5 | — |

- Both carry the MCP servers' instructions (general-purpose 12,795 characters, a reviewer 19,646) and the instruction files: the maintainer's two rule files (about 3.5K and 4K), the repository's `AGENTS.md` (8.4–9.7K) and its auto-memory index `MEMORY.md`: murmur 16,389 characters, the kit 976, kotland 509.
- Carried by a session's subagents, median a task (`phase3.txt:100-104`): the MCP servers' instructions in reviewers $0.27 (murmur control), $0.29 (trial), $0.09 (kit), $0.16 (kotland); `MEMORY.md` $0.23 and $0.35 on murmur, $0.01 on the kit and kotland.
- 16 of 109 reviewer launches read `AGENTS.md` again (`phase3.txt:105`).

**C. What a session's launches each read alike**, medians over sessions (`phase3.txt:107-111`): murmur's control reads the method 60K characters across its launches, the diff 106K and the issue 64K; the trial 75K, 81K, 62K; the kit 50K, 58K, 69K; kotland 121K, 67K, 87K. Carried: the method $0.13–0.34 a session, the issue and the diff $0.24–0.73.

**D. Resumes, by gap** (`phase3.txt:113-119`): within 5 minutes, 10 ($1.01 excess in all); past 5 minutes, the implementer 4 ($4.19) and reviewers 10 ($6.95, about $0.19 a task over 36), at a median context of 218K and 160K; none past an hour.

#### Findings (Phase 4)

| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | What passes between contexts is small: packets of 2.9–3.3K characters to reviewers and 484 to the implementer, returns of 4.7–8.5K characters a launch, each carried by the main session for $0.02–0.04. Nothing there to cut. | `method/task.md` § The work round; the trial's line | seen — `phase3.txt:73-77` | **Acceptable** |
| 2 | What sets one kind of subagent above another is what its fresh context loads. A general-purpose agent starts at 52.6K tokens, a reviewer at 20.2K: it carries 49 tools against 5, and a skill listing, a deferred-tool list and an agent listing the reviewer does not. It is the implementer's first overhead (Phase 3 #3), and the kit's study agents' (Phase 2 #6). The base is still the smaller part of a launch: at the medians about $0.32 of a work-base launch's $2.89 and $1.26 of an implementer's $6.04; the rest is what the launch reads and writes. | the agent types | seen — `phase3.txt:73-86`. inferred — the listings are in the base, since the base's difference matches their size with the tools' schemas; the base's share, from the medians | **Acceptable** |
| 3 | Every subagent re-reads what it needs, by design, with no author context: a reviewer re-reads 97–166K characters of what the main session had read, the implementer 169K; a session's launches read the method 50–121K characters between them ($0.13–0.34), and the issue and the diff for $0.24–0.73. Put in the packet, the same tokens would sit in each context, saving only the calls that fetch them. | `agents/reviewer.md` § Read first; `method/task.md` § Reviewers | seen — `phase3.txt:73-77`, `:107-111`. inferred — the packet alternative | **Acceptable** |
| 4 | Every Claude Code reviewer carries the MCP servers' instructions, 19.6K characters, though it holds five tools and no MCP tool: $0.09–0.29 a task. The Antigravity reviewer has MCP inheritance off since `fca6717`, for the read-only guard; the Claude Code one has the tool list alone. | `agents/reviewer.md:4` | seen — `phase3.txt:85`, `:100-104`; `git show fca6717`. unverified — whether a Claude Code agent definition can leave them out (Checks run) | **Minor** |
| 5 | Murmur's auto-memory index, `MEMORY.md`, 16.4K characters against the kit's 1.0K and kotland's 0.5K, rides in every subagent of a murmur task, $0.23–0.35 a task, and in its main session too. It is murmur's own text, not the kit's. | murmur's auto-memory | seen — `phase3.txt:87-104` | **Acceptable** |
| 6 | 16 of 109 reviewer launches read `AGENTS.md` again, as `agents/reviewer.md:17` asks, though Claude Code had loaded it into their instructions: about 2.2K tokens each, about $0.02–0.035 a launch. | `agents/reviewer.md:17` | seen — `phase3.txt:105`. inferred — the cost | **Acceptable** |
| 7 | Subagents write only the 5-minute cache, so a resume past 5 minutes rewrites the whole context. For reviewers that is the second pass waiting for fixes and the gate: 10 such, $6.95 over 36 sessions, about $0.19 a task, by every resume (Phase 2 #3 found the mechanism on 31 sessions: 12 second passes, $4.61 over a warm cache in all, about $0.15 a task). For the implementer it is the work round's fixes: 4 of 5 trial tasks, $4.19 (Phase 3 #3). | subagents' cache | seen — `phase3.txt:113-119`; Phase 2 #3 | **Acceptable** |

#### Action items (Phase 4)

- [x] **`reviewer-mcp-instructions` [LEFT IN #118]** — Check whether a Claude Code agent definition can leave out the MCP servers' instructions; where it can, set it in `agents/reviewer.md`, as `fca6717` did for the Antigravity reviewer. About $0.1–0.3 a task. A line on #118's checklist, taken with the next change to the adapter. Addresses #4.
- [x] **`murmur-memory-index` [NOT TAKEN]** — For the maintainer, not the kit: murmur's `MEMORY.md` at 16.4K characters is read by every call of every context in a murmur task. Murmur's own call. Addresses #5.

What can go: nothing in the exchange itself. Implementer overheads go with D4's (A).

#### Claim check (Phase 4)

Wave 2's, by the same check.

- P4 read rule · partly true — `git diff` and `git show` are one source, whatever their arguments. → corrected: 4.1 says so.
- P4 Snapshots A–D · true → stand.
- P4 #1 · true → stands.
- P4 #2 · partly true — the headline ran past the table: the base is the smaller part of a launch, about $0.32 of a work-base launch's $2.89 and $1.26 of an implementer's $6.04. → corrected.
- P4 #3 · true → stands.
- P4 #4 · true → stands.
- P4 #5 · true → stands.
- P4 #6 · partly true — "under $0.03" holds only for a lens launch. → corrected: about $0.02–0.035.
- P4 #7 · partly true — the figures are this phase's own; Phase 2 #3 found 12 second passes, $4.61, about $0.15 a task. → corrected: both given.
- P4 `reviewer-mcp-instructions` · true → stands.
- P4 `murmur-memory-index` · true → stands.

What can go: nothing in Phase 4.

---

## Close-out

### Run at close-out: what a compaction saves

Phase 2's unrun check, after D4 left one session a task and every compaction in it, and the maintainer's question of a later compaction (`compaction.py`, `compaction.txt`). Each session is replayed against one that compacts only when its context would pass the 1M-token window #123 records: each compaction the session made adds the tokens it dropped to what the replay still holds, read again by every later call, until the replay reaches the window and compacts there. Against that saving: the session's compactions' cost (its summary calls, estimated, and the cache written after each) less the replay's own.

| Repository | Task sessions on 1.x | Compacted (compactions) | Context before / at the next call, median | Would reach the window (compactions there) | Reads saved a compacted session, median | Compactions' cost, the session's / the replay's, median | Net; share of the session, median | Seconds a compacted session |
|---|---|---|---|---|---|---|---|---|
| kit | 6 | 2 (3) | 368K / 97K | 0 | $9.78 | $1.33 / $0 | $8.45; 20% | 99 |
| murmur | 19 | 13 (23) | 367K / 94K | 3 (3) | $5.69 | $0.86 / $0 | $4.90; 17% | 75 |
| kotland | 6 | 4 (5) | 370K / 104K | 0 | $6.39 | $0.98 / $0 | $5.42; 20% | 67 |

- seen — `compaction.txt:3-5`. inferred — the summary call's cost: the log holds no usage for it, so it is priced as its context read from cache plus `postTokens` of output (about 18–25K); and the window, from #123's *Out of scope*.
- What a compaction loses was not measured: the maintainer, 2026-12-08, takes a written record of the task's state as the safe way across it whatever it loses (`123-resume-scope`).

### Delta table

Against Phase 0's baseline (§0.1) and Phase 1's 1.x figures.

| Metric | Repository | Baseline | Now | Explained |
|---|---|---|---|---|
| Median task | murmur | $44.51 recorded; $46.73 rebuilt (n=26) | $28.23 (n=19) | −40% (p 0.05), nearly all effort: no session at `max`; at `xhigh` −8% (p 0.79) (Phase 1 #1) |
| Median task | kotland | $18.86 (n=6) | $23.17 (n=6) | +23% (p 0.66), no detectable change; the rise in implementation, the process cost held (Phase 1 #3) |
| Median task | kit | $17.33 recorded; $17.92 rebuilt (n=33) | $14.71 (n=6) | −18% (p 0.49), a reference on six sessions from the cut's first hours (Phase 1 #4) |
| From go, the implementer as a subagent | murmur | $17.27 (the control, n=19) | $15.36 (n=5) | −11% (p 0.78), more against task size; ended by D4 (Phase 3 #2) |
| Text read on every task | murmur | 32,176 characters | 10,070 | the move's cut, unchanged since (Phase 1 #5) |
| Text read on every task | kotland | 17,762 | 8,547 | the move's cut to 7,925, then `AGENTS.md` +622 (Phase 1 #5) |
| Machine minutes, median | murmur / kotland / kit | 111 / 51 / 57 | 71 / 81 / 52 | not explained: the recorded minutes (78, 47, 44) do not reproduce (Phase 0 #1), and kotland's rise is 66 with each gap capped at 10 minutes (Phase 1 Snapshot A) |

### Simplification ledger

| Slug | What it removes | State |
|---|---|---|
| `implementer-subagent` | the trial's line on #118; and avoided, never added: an implementer agent definition and a second implementation route in every repository | not taken: D4, A |
| `murmur-memory-index` | about 16K characters of murmur's `MEMORY.md` from every context of a murmur task, $0.23–0.35 a task in subagents alone | not taken by the kit: murmur's own |
| `reviewer-mcp-instructions` | 19.6K characters of MCP server instructions from every Claude Code reviewer, $0.09–0.29 a task | left in #118, unverified that Claude Code allows it |
| `is_task`'s second arm | six unlike sessions from the rebuilt baseline | done, `17e0817` |

What the study found already gone: 1.0's cut of E4, E5 and E9 cost almost nothing on 1.x (Phase 2, What can go).

### Action items

Every item is closed in its phase: done, `econ-reads-handback`, `murmur-baseline-like-for-like`, `fresh-session-after-go`, `123-measure-on-1x`, `econ-handback-returns`, `123-resume-scope`; left in #118, `remeasure-gengfu-ideas`, `reviewer-mcp-instructions`; not taken, `work-reviewers-high`, `main-effort-implement`, `implementer-subagent`, `murmur-memory-index`. No child issue is filed.

### Per-phase yield

Every claim check by Claude (Opus 5.5) as the kit's reviewer agent.

- **Phase 0:** Drift 1, Acceptable 1; unrun none; claim check 5 claims, 3 corrected, 0 struck, 0 unverifiable.
- **Phase 1:** Drift 3, Acceptable 5; unrun none, four unverified notes listed; claim check 16 claims, 5 corrected, 0 struck, 0 unverifiable.
- **Phase 2:** Drift 2, Decision pending 2, Acceptable 3; unrun one, a compaction's own cost, run at close-out; claim check 13 claims, 10 corrected, 0 struck, 0 unverifiable.
- **Phase 3:** Decision pending 1, Acceptable 4; unrun one, whether compaction harmed a control task, set aside by the maintainer; claim check 13 claims, 5 corrected, 0 struck, 0 unverifiable. The checker's guard refused a run of `phase3.py`, so it read the script against its output.
- **Phase 4:** Minor 1, Acceptable 6; unrun one, whether a Claude Code agent definition can leave out the MCP servers' instructions; claim check 14 claims, 4 corrected, 0 struck, 0 unverifiable.

The checks corrected 27 of 61 claims and struck none: most corrections were a figure read from the wrong return or set, or a headline wider than its table. Several were script errors that moved numbers: Phase 0's mislabelled window, `phase1.py` reading each reviewer's last return (Phase 1 #2, #8, Snapshot E, `econ-reads-handback`), and Phase 3's zero-padded sizes and double-counted estimate. The check paid.

### Task-time yield

None counted, as a study has none (`review_machinery.md` § The five kinds): no finding is a defect a reviewed change introduced. The Drift rows are the economy review's method ageing out (Phase 0 #1, Phase 1 #8), this study's own scripts (Phase 1 #6, #7, Phase 2 #5) and #123's estimate of a read (Phase 2 #1).

### Claim check (close-out)

By Claude (Opus 5.5) as the kit's reviewer agent, on the conclusion, the premise section and the close-out's own sections.

- C1 · partly true — the −40% is against the rebuilt $46.73, not the recorded $44.51; and Phase 0's Source line named the wrong set for murmur. → corrected, both.
- C2–C6 · true → stand.
- C7 · partly true — the estimate removes the base and the rewrites, not the cold start; the size-normalized rises carry p 0.38 and 0.26. → corrected.
- C8 · partly true — a launch's cost is also what it writes. → corrected.
- C9 · partly true — "raising its threshold" rested on a never-compacting replay, which two murmur sessions would carry past 1M tokens. → corrected: `compaction.py` replays a threshold raised to the window; the medians hold.
- C10 · true → stands.
- Unverifiable U1 · partly true — the read it named was narrower than "any task". → corrected: every compacted session named. U2–U5 · true → stand.
- P11, P13, P14 · true → stand. P12 · partly true — the kit's n and median do not reproduce either. → corrected.
- X1 · partly true, as C9 → corrected, regenerated.
- X2 · partly true — row 7's explanation rested on figures no table holds. → corrected.
- X3 · partly true — `reviewer-mcp-instructions` is not yet on #118's checklist, #123 holds no comment for `123-resume-scope`, and #118 still carries the trial's line; the ledger counted additions avoided as removals. → the ledger corrected; the three hold once #118's update and #123's comment, drafted with this close-out, are posted, which waits for the maintainer's go-ahead and comes before the commit.
- X4 · partly true — more than two corrections were script errors. → corrected.
- X5 · partly true — `123-resume-scope` ran past #1 and #5. → corrected.

What can go: nothing.

## Decision register

| Slug | Question | Options → recommended | Origin | Status | Recorded at |
| --- | --- | --- | --- | --- | --- |
| `fresh-session-after-go` | Open a fresh session at "go", to stop re-reading Clarify's context through implementation? Widened by the maintainer, 2026-12-08: what is the main session for, and could it lead, with work in subagents? | (A) a murmur trial / (B) one session a task / (C) every repository → A, by an implementer subagent | Phase 2 #2 | Decided: A, by the subagent route; its trial measured in Phase 3 | wave 1's brief, D2, 2026-12-08 |
| `work-reviewers-high` | Run work reviewers at `high`, E2's never-run trial? | (A) a ten-task trial / (B) keep `xhigh` for both rounds → B | Phase 2 #7 | Decided: B | wave 1's brief, D3, 2026-12-08 |
| `implementer-subagent` | After the trial, does the implementer stay a subagent? | (A) end the trial, one session a task / (B) adopt it in the kit, with a lean implementer agent and the fixes in the main session / (C) five more murmur tasks with (B)'s two changes → A | Phase 3 #2, #3 | Decided: A | wave 2's brief, D4, 2026-12-08 |
