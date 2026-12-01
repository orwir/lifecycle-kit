# lifecycle-kit — Economy Review

Parent issues: #89 (reviewers), #90 (the text every task reads), #91 (economy in every flow); reshaped: #34, #26, #51, #66, #44, #72. The decision register at the end records the answers.
Goal: say what each flow of the kit costs in tokens, money and time, what each part buys, and where cost can go without losing quality.
Scope: Claude Code transcripts from 2026-11-21 to 2026-12-01 in every repository on the kit (145 sessions, 566 subagents), the kit at `next` `c7fce05`, and its 25 open issues.
Out: the cost of each repository's own product (paid APIs, CI minutes), and Antigravity sessions (no transcripts read).

**How to use this file**

- Dollars are API-equivalent at Opus 5.5 list prices: $4/M input, $20/M output, $5/M and $8/M cache writes (5 min, 1 h), $0.20/M cache reads. They are the 2026-11-23 baseline's prices, so the two compare. Sessions run on a subscription, so read them as relative weight, not a bill.
- "Kit task" means a session that ran both the clarify and the review skill in this repository (n=35, one 9-task marathon left out).
- "Machine minutes" count every gap between events except those that end in a message from the maintainer, so they hold reviewer waits, gates and CI, and leave out the time the maintainer took to answer.
- Savings are estimates until a trial measures them. Each lever says how it would be measured.

---

## Conclusion

**A kit task costs $17 and 44 machine minutes, and the process, not the code, takes most of both.** Implementation is 13% of the cost and 14% of the time. The plan round, the work round and the close-out take the rest. Against the 2026-11-23 baseline ($19, n=13) the median held while the method text grew by two thirds.

**These shares are the kit's; murmur and kotland differ in kind (§4a).** On murmur the main session's context is the largest cost, not the reviewers.

**The money goes to three things**, none of them the method text itself:

1. **Reviewer launches: 45% of a kit task.** 3.6 a task (1 plan, 2.6 work), about $2 each. Most of that is thinking: 81% of a reviewer's output.
2. **Re-reading the main session's context: 28%.** It starts at 79K tokens before the first word and passes 300K by the work round, and every call pays for all of it again.
3. **Thinking in the main session: 14%,** most of it at *Clarify* (65% of that phase's output).

**Effort is the largest single multiplier.** A third of murmur's task sessions ran at `max`: they cost $63 against $31 at `xhigh`, and their work reviewers found 2.19 required changes against 2.17. Double the price, the same yield.

**The plan round is the best buy in the kit; the work round's lenses overlap.** The plan reviewer returns 4.05 required changes a plan for $2 (only 4 of 55 plans came back clean). A work reviewer returns 1.43 for the same $2, and about half of each lens's required findings sit on the same lines another lens flagged. On the kit, whose diffs are prose read by both people and models, the three lenses converge. On murmur and kotland, whose surfaces are split, they mostly do not, and murmur already launches a lens only where its surface changed.

**The text is cheap to read and expensive to obey.** The always-read set (four task skills, `task_review.md`, the reviewer, `AGENTS.md`) costs about $1.30 a task to read: 8%. It grew 65% in ten days, and every rule added is one more thing each agent reconciles in thinking. That cost is real and unmeasured.

**Recommended:** pin the reviewers' effort (work reviewers at `high`), stop launching lenses that duplicate each other, put a budget on the always-read text, move the plan's state edits into `lifecycle`, and never run a task at `max`. Together an estimated 20–30% off a kit task and 3–6 minutes off the time the maintainer waits; murmur's `max` sessions halve. Each is a trial with a number to beat, not a certainty.

---

## 1. What a task costs now

### By repository

| Repository | Task sessions | Median | Range | Machine minutes |
| --- | --- | --- | --- | --- |
| lifecycle-kit | 35 | $17.33 | $6.66–28.36 | 44 |
| murmur | 21 | $44.51 | $11.26–93.20 | 78 |
| kotland | 6 | $18.86 | $13.16–43.48 | — |
| gengfu | 3 | $10.16 | $7.99–14.24 | — |

Murmur costs 2.6× the kit: a bigger codebase (its work reviewers make 63 calls to the kit's 27), a 22K `AGENTS.md`, a 90K base context, and `max` effort on 7 of 21 tasks ($63 median against $31 at `xhigh`).

### By phase, kit tasks

| Phase | Share of cost | Main session | Reviewers | Machine min | Main calls | Mean context |
| --- | --- | --- | --- | --- | --- | --- |
| Clarify (plan, plan round, brief) | 28% | $2.95 | $2.19 | 16 | 30 | 165K |
| Implement | 13% | $3.01 | — | 6 | 25 | 242K |
| Review (packet, lenses, fixes) | 47% | $2.03 | $4.83 | 14 | 21 | 304K |
| Hand-back and answers | 1% | $0.30 | — | 0.5 | 3 | 300K |
| Complete | 7% | $0.89 | — | 6 | 12 | 312K |

Medians per phase, so they do not add up to the task's median. Reviewers launched per task: 1.0 plan, 2.6 work, 0.2 more through a pasted or general-purpose launch.

### By what is paid for, kit tasks

| Component | Share | What drives it |
| --- | --- | --- |
| Main session, cache reads | 28% | context size × calls: 79K at start, 355K at peak, about 100 calls |
| Reviewers, output | 19% | 42–48K output tokens each, 81% thinking |
| Reviewers, cache writes | 16% | each reviewer writes its whole context fresh, on a 5-minute cache |
| Main session, output | 14% | 126K tokens a task, 48% thinking; 45K of it at *Clarify* |
| Main session, cache writes | 12% | everything read or written once |
| Reviewers, cache reads | 10% | about 30 calls each |

### Where the time goes

Output tokens are the clock: a reviewer's 45K output tokens and its 7–8 minutes are the same number. The maintainer waits twice: about 16 minutes from asking for a plan to the Clarify brief, about 14 from "done" to the hand-back. Close-out's 6 minutes are mostly waiting on CI, after the maintainer has said "lgtm", so nobody waits on them. The kit's gate is not a time sink: 21 seconds a session.

The maintainer reads two briefs a task, about 900 words: Clarify briefs median 480 words through November, 676 in the first 7 of December, hand-backs 430. Too few December briefs to call it a trend, and the installed kit (0.19.x) does not yet carry #79's plan questions, whose re-measure will cover them.

---

## 2. What each part buys

### Required findings per launch, kit

| Reviewer | Launches | Required per launch | Came back with none | Cost per launch | Cost per required finding |
| --- | --- | --- | --- | --- | --- |
| Plan | 55 | 4.05 | 4 | $1.99 | $0.49 |
| Work, base | 53 | 1.34 | 16 | $1.92 | $1.43 |
| Work, model-facing | 49 | 1.71 | 15 | $1.92 | $1.12 |
| Work, person-facing | 34 | 1.18 | 16 | $1.92 | $1.63 |

The work lenses share one cost figure, the median over all 136 work launches. The plan round finds three times as much per dollar, before any code exists to rework. Nothing in this review argues for touching it.

### The lenses overlap on the kit, not where the surfaces are split

On the kit, of each lens's required findings that cite a location, about half sit within 8 lines of a required finding from another lens in the same round: base 33 of 63, model-facing 40 of 86, person-facing 21 of 40.

Elsewhere, over every transcript left (murmur's go back to 2026-11-17):

| Repository | Rounds with more than one lens | Base findings co-located with a lens's | Model-facing | Person-facing |
| --- | --- | --- | --- | --- |
| murmur | 11 | 9 of 105 (9%) | 14 of 20 | 2 of 6 |
| kotland | 7 | 3 of 11 (27%) | 1 of 7 | 3 of 9 |

Murmur launched 48 base reviewers, 4 model-facing and 5 person-facing: its lenses already fire only where the diff touches their surface, and there they pay. Its model-facing lens found 4.5 required changes a launch, the most of any work reviewer; kotland's person-facing lens found 1.88, with 7 `Real bug`s in 8 launches. The samples are small, but they point one way: overlap is the kit's own shape, prose that people and models both read, not a property of lenses. Co-location is a proxy for duplication, not proof, but it agrees with the 2026-11-23 hand count (3 of the person-facing lens's 6 required findings duplicated another lens). Counting only the rest, a person-facing launch adds about 0.56 required findings of its own for $1.92, about $3.40 each: seven times the plan round's price.

On the kit the model-facing lens fires on nearly every task: its paths in `.lifecycle.toml` hold `method/`, `skills/` and `CHANGELOG.md`, which almost every task touches. The person-facing lens fired on 34 of 53 tasks, its paths only `README.md` and `docs/`, because the review skill says to launch a lens "where a path's lens is unclear".

### Effort

| Murmur | Sessions or launches | Median cost | Required per launch |
| --- | --- | --- | --- |
| Task session at `max` | 7 | $63.13 | — |
| Task session at `xhigh` | 14 | $30.53 | — |
| Work reviewer at `max` | 21 | $8.32 | 2.19 |
| Work reviewer at `xhigh` | 36 | $3.70 | 2.17 |
| Plan reviewer at `max` | 14 | — | 4.57 |
| Plan reviewer at `xhigh` | 36 | — | 3.53 |

Reviewers inherit the session's effort: every kit reviewer ran at `xhigh`, so there is no data on `high`. The plan reviewer may gain from effort (4.57 against 3.53, on different tasks); the work reviewer shows none.

---

## 3. The text every task reads

| File | v0.4.2, 2026-11-21 | `next`, 2026-12-01 | Growth |
| --- | --- | --- | --- |
| `method/task_review.md` | 26.2K chars | 44.8K | +71% |
| clarify, review, handback, complete skills | 27.1K | 41.5K | +53% |
| `agents/reviewer.md` | 4.2K | 5.1K | +23% |
| `AGENTS.md` | 5.3K | 10.5K | +100% |
| all of `method/` | 364K | 414K | +14% |

- **Per task**, the developer reads about 24K tokens of it, each of 3.6 reviewers about 16K: some 80K tokens of method before any code. Each reviewer reads `task_review.md` whole (34K chars a reviewer on average, 18% of everything it reads), though a plan reviewer needs its terms, the plan return and the plan questions, about a third. The developer's session reads it one to three times, as clarify, review and handback each ask.
- **What it costs directly:** about $1.30 a task, 8%, since cache reads are cheap. The growth since v0.4.2 added about $0.50.
- **What it costs indirectly is the larger part, and unmeasured:** every rule is one more thing each agent checks itself against. *Clarify*'s output is 65% thinking and a reviewer's 81%. The text grows on every task (each fix adds a sentence, nothing removes one), and no gate or question asks what a sentence costs the fleet.
- The rarely read guides (kickstart, gauntlet, comprehensive reviews) cost almost nothing per task: their weight is in the few flows that read them.

---

## 4. The other flows

| Flow | Cost | Machine time | Notes |
| --- | --- | --- | --- |
| Complete | $0.89, 12 calls | 6 min | mostly waiting on CI after "lgtm"; checked 2026-11-23 as not worth tuning, and still true |
| Release (kit) | about $1.30 | 10 min | cheap; releases now batch once per working session (3 since 2026-11-23, against several a day before) |
| Upgrade (per repository) | $2–3 on the kit, $12–35 on gengfu, $73 on murmur with a task's clarify | — | runs alone with its own round, so every minor release costs each repository on the kit an upgrade session |
| Plan edits | 6 whole-body rewrites a task (median, n=38) | — | each writes the issue's whole body back, 6.3K characters: about 1.6K output tokens and 20–30 s each, and a chance to reword an accepted plan |

Outside the kit, in this machine's setup: the main session's base context is 79K tokens before any work (90K in murmur), mostly the app's own tools, so every call starts at $0.016; and the app's plan pane takes about 15 calls a session at 300K context, about $0.90 a task. Neither is the kit's to change.

---

## 4a. The same claims on murmur and kotland

The sections above were measured on the kit. Murmur (a Discord bot with a web app and model prompts: three split surfaces, a large codebase) and kotland (a game) differ from it in kind, so each claim was measured again on them, task sessions from 2026-11-23.

| Claim | Kit | Murmur | Kotland | Verdict |
| --- | --- | --- | --- | --- |
| Median task | $17.33, 44 machine min | $44.51, 78 min | $18.86, 47 min | — |
| Implementation's share of cost | 14% | 31%, plus 13% after the hand-back | 22% | the process dominates on the kit and kotland; on murmur it is half |
| Reviewers' share of cost | 45% | 29% | 35% | kit-shaped: on murmur the main session is 67% |
| Main session re-reading its context | 28% | 45% | 34% | holds, and is murmur's largest cost: 267 calls a task, peak context 623K |
| Work launches a task | 2.6 | 1.2 | 2.8 | murmur launches lenses only on their surface |
| Required per plan launch / per work launch | 4.05 / 1.43 | 3.82 / 2.10 | 5.12 / about 1.6 | the plan round is the best buy everywhere; by 3× on the kit and kotland, 1.3× on murmur |
| Cost per launch, plan / work | $1.97 / $1.79 | $4.99 / $3.68 | $2.19 / $1.89 | murmur's reviewers read 2× the code (65–77 calls) |
| What a reviewer pays for | output 42–46%, reads 22% | reads 48%, output 26% | output 43–51%, reads 19–23% | on murmur, effort costs through exploration, not thinking: 97 calls a reviewer at `max` against 66.5 at `xhigh` |
| Lens overlap (base findings beside a lens's) | 54% | 9% | 27% | kit-shaped (§2) |
| Kit method text in what a reviewer reads | 32% | 5% | 28% | the kit's figure is inflated by its diffs being method text; on murmur, code dominates |
| A reviewer's base context | 17K | 31K | 19K | murmur's contract travels into every reviewer: `AGENTS.md` 21.7K characters and `.claude/rules/` 6.8K |
| Reviewers launched as a general-purpose agent with the definition pasted in | 6 of 186 | 31 of 109, in 14 sessions | 1 of 33 | murmur-only: 68K base context instead of 31K, and no read-only guard; the reviewer agent was not listed in those sessions, cause unknown |
| Plan rounds skipped | 1 of 38 | 1 of 10 | 1 of 7 | holds: the shape triggers almost never skip (D4) |
| D-rows per Clarify brief / per hand-back | 1.05 / 0.51 | 1.70 / 0.85 | 2.00 / 1.08 | murmur and kotland carry twice the decisions after the code is written; on murmur the phase after the hand-back, answers and landing, is 13% of the cost |
| Whole-body plan rewrites a task | 6 | 6 | 6 | holds |
| The app's plan-pane calls a session | 13 | 15 | 14 | holds; outside the kit |
| Test runs a task | 3, 19 s | 10, 275 s | — | the gate is a time cost on murmur only |
| Brief length, Clarify / hand-back | 490 / 455 words | 511 / 529 | 574 / 562 | longer where surfaces are richer |

What this adds to the levers:

- **E8, murmur's largest lever, is its main session's context,** not the method text or the reviewers. A session that runs implementation onward fresh from the accepted plan (the method already lets a cold session continue from the issue) would start the later ~130 calls about 180K tokens lighter: roughly $4 a murmur task (9%) and $1 a kit task (6%), less what the new session re-reads. A hypothesis, for a trial.
- **E9: the repository's own always-read text.** Murmur's contract and rules ride in its main session and in every reviewer, 14K tokens more a reviewer than the kit's. #90's budget could reach a repository's own `AGENTS.md` through the AGENTS template, measured the same way.
- **E10: the fallback launch.** Where the reviewer agent is not listed, the fallback costs twice the base context and runs without the guard. On murmur it was most launches in 14 sessions from 2026-11-17 to 11-25.
- **E1 and E2 gain weight on murmur:** effort there buys extra exploration (reads, 48% of its reviewers' cost), so a lower level saves on reads as well as thinking.
- **E3 and E4 lose weight on murmur:** its lenses already launch on their surface, and kit text is 5% of its reviewers' reading.
- **Decisions after the code** run about twice as many on murmur and kotland as on the kit. #79's re-measure, which counts decision rows at the hand-back, should report them per repository.

---

## 5. The levers, ranked

| # | Lever | Layer | Est. saving, kit task | Time | Quality risk | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | No task session or reviewer at `max` | the maintainer's setting | none on the kit; about 30% on murmur | halves the round where it applies | none seen | murmur: 2× cost, same work-round yield |
| E2 | Work reviewers pinned at `high`, the plan reviewer at `xhigh` | the reviewer adapter, the review skill | 5–10% | 2–3 min per work round | to measure | reviewer output is 81% thinking; `max` bought nothing over `xhigh` |
| E3 | Lenses launch only on their paths, or fold into one reviewer where a repository's surfaces converge | the method, the skills, the kit's settings | 7–15% on the kit; about none on murmur, whose lenses already launch on their surface | none (they run in parallel) | some unique findings lost: about 0.3 a task on the kit; on murmur, a lens missed where its paths are incomplete | about half of each lens's required findings co-located with another's on the kit, 9–27% of base's on murmur and kotland |
| E4 | A budget on the always-read text, and each reader reads only its part | the method, the skills, the tools | 3–6% now, and the ratchet stopped | small | none, if no rule is lost | +65% in ten days; reviewers read 3× the text they need |
| E5 | The plan's state edited by `lifecycle`, not by rewriting the whole body | the tools, the skills | 2–3% | 2–3 min a task | lower: no rewording of an accepted plan | 6 rewrites a task |
| E6 | Cut the plan round's shape triggers: it runs on 54 of 55 kit plans anyway | the method | ≈0 in dollars, less text | — | none | the skip path ran once in 55 |
| E7 | Close-out stops waiting on CI | the skills | — | 6 min, but nobody waits on it | a red push noticed later | not recommended |

E1 through E5 together: an estimated 20–30% off a kit task (about $12–14), and 3–6 minutes off the maintainer's two waits. Each lever says how it is measured; the baseline is this file.

- **E2's trial:** ten kit tasks with work reviewers at `high`. It passes if required findings per launch stay within the baseline's spread (1.18–1.71 by lens) and the cost per launch falls. The plan reviewer stays at `xhigh`, the best buy, and plausibly the one that uses its effort. In Claude Code an agent's definition carries its effort, and a skill may name the effort a launch takes; Antigravity's reviewer keeps whatever its own adapter allows.
- **E3's two shapes:** (a) the narrow one: a lens launches when the diff touches its paths, and "where unclear, launch it" goes; on the kit that leaves person-facing for `README.md` and `docs/`. (b) The wide one: one work reviewer asks every lens's questions the diff calls for, so the diff is read once. (a) is a settings and wording change; (b) reverses the lens split the kit inherited from the gist and wants its own trial, since one agent with every question may attend to each less. Murmur's and kotland's numbers rule (b) out as a rule for every repository: at most an option a repository whose surfaces converge, as the kit's do, may take.
- **E4's shape:** a gate test measures the always-read set in tokens against a number in the repository, so growth past it fails until the same diff raises the number, which the work round's *Simplicity* question then asks about. `task_review.md` is cut by reader (the developer's part, the reviewer's part), and each skill reads it once a session. Then one cut pass brings the set back toward its 2026-11-22 size, which is #26's pass aimed at the text that is read on every task instead of the text that is not.
- **E5's shape:** `lifecycle plan <N>` sets the status and the round's mark, ticks a box, and appends a `Taken`, `Watch`, departure or `Not filed` line, refusing to touch an accepted sentence. It fits #34, which already names "state kept as prose".

---

## 6. Decisions questioned

| Decision | Verdict | Why |
| --- | --- | --- |
| Two rounds a task | keep | the plan round is the best buy; the work round still finds 1.4 required per launch |
| A reviewer with no author context | keep | independence is what the rounds sell; its price is a fresh read |
| The plan round's four shapes | simplify (E6) | they fire on almost every plan; the text and the judgement cost more than the skip saves |
| Three lenses, one per surface (from the gist) | narrow, then trial a merge (E3) | they overlap on prose-heavy diffs |
| Reviewers inherit the session's effort | revert (E2) | the round's cost follows a setting chosen for something else |
| Every `Cleanup` and `Minor` inside the diff fixed | keep | about 5 a task, cheap to fix, and they are the quality the kit is for |
| A second pass only on a `Real bug` | keep | already rationed; its re-read costs $0.40–1.50 since reviewers cache for 5 minutes |
| The plan's writer asks the plan questions first (#79) | keep, re-measure as planned | unreleased, so no task has run on it yet; its Watch line on longer plans and costlier sessions is the economy check, and this file's numbers are its baseline |
| The whole issue body rewritten on each plan change | replace (E5) | mechanics an agent re-derives, at output-token prices |
| An upgrade runs alone with its own round | keep | the round is skipped already when nothing is ported; the lever is fewer minor releases |
| Batched releases | keep | already the cheap shape |
| Close-out waits on CI | keep (E7) | it costs no one's attention |

---

## 7. The open issues, re-validated

| Issue | Verdict | Change to its shape |
| --- | --- | --- |
| #81 release and completion briefs carry only what is new | keep, Ready | economy-positive as written: shorter reports, and the asks that get answered |
| #34 check briefs and returns by a subcommand | reshape | add E5's `lifecycle plan`; its worked examples go in only where they replace slot grammar of the same length, under E4's budget; drop the 25-line limit from its context, which no longer exists |
| #26 wording pass over the long, rarely read guides | re-scope or close | its own premise says those guides are read a few times a year; the pass pays on the always-read set (E4), which has grown 65% since the 2026-11-22 pass |
| #51 scaffold numbers never re-measured | split | the comment budget stays here; the board half joins #66, one issue on when a board earns its cost |
| #66 judge a board by its work over time | absorb #51's board half | as above |
| #44 design_workflow's per-change gate | keep, add the cost | its own data shows 26 of 36 re-stamps were bookkeeping: that is the economy case for dropping the per-change gate |
| #72 Dependabot, CodeQL, secret scanning | keep, add one question | each Dependabot PR run as a task costs about $17 through both rounds: the plan should say how a bot's bump lands (a micro-task with no rounds) |
| #88 default testing profile | keep | no economy effect beyond the audit it waits for |
| #87 the kit's own `[suite]` | keep | mechanical |
| #60 Windows timeout in `lifecycle home` | keep | a bug |
| #49 release gaps for auto-updated artifacts | keep | its prompts-in-a-prompt-free-phase item is a time cost, already named |
| #76, #47, #46, #41 recipes and guide gaps | keep | text in rarely read guides: no per-task cost |
| #52, #16, #15, #12, #11, #37, #2 newcomers, sharing, adoption | keep | no economy effect; #12's adopt skill is outside the always-read set |
| #40, #39, #38 the gauntlet and the ideas home | keep | no economy effect |

---

## 8. Economy in every flow: the shape

The danger is a cost line in every plan that says "none". The shape below asks only where a change multiplies, measures instead of guessing, and puts the number where the decision is made.

1. **Measured by a command, not re-derived.** This review's numbers came from five throwaway scripts. A `lifecycle` subcommand reads the assistant's session logs and prints, per task, the cost and machine time by phase, the reviewer launches with their yield, and the base context; and, per release, the always-read set's size. The log reader is Claude Code's format, so it is a thin adapter beside the tool-agnostic core, and the method names only "the assistant's session logs".
2. **Asked by a trigger, not a checklist.** A plan that adds recurring work — a step every task, session or release runs, a reviewer launch, a CI job, a paid call, or text an agent reads on every task — states what one run costs and how often it runs, and its D-rows' options carry that cost. Every other plan says nothing about cost. The plan reviewer's *Reuse* question ("is there a smaller shape?") is where the reviewer checks it.
3. **Budgeted where the kit multiplies.** The always-read set has a budget the gate measures (E4). On the kit, every change to it is a change to every task in every repository.
4. **Shown at the release.** The release stop names the change in the always-read set and how many repositories owe an upgrade: what this release costs the fleet. That fits #81's new release brief.
5. **Re-measured on a trigger.** As `lifecycle suite` says when the suite needs a review, the same command says when an economy re-measure is due: a number of releases since the last, or the per-task median moving past a stated band. The record is a file like this one, since session logs age out in about 30 days.

Out of this shape: each repository's own product costs. A repository with paid model calls already weighs them in `llm_review.md`.

---

## 9. Decisions for the maintainer

**The reviewer and its adapter**

**D1.** Should the reviewers' effort be pinned instead of inherited?
- A: work reviewers at `high`, the plan reviewer at `xhigh`, as a ten-task trial against §2's numbers. Saves an estimated 5–10% and 2–3 minutes per work round.
- B: every reviewer at `high`. Saves more, and risks the round that pays best.
- C: keep inheriting. Costs nothing to do; murmur's `max` sessions keep doubling.
- Recommended: A. The plan round is where effort may pay, and the work round showed none.

**The method and the skills**

**D2.** How should the work round's lenses change?
- A: a lens launches only when the diff touches its paths, and "where unclear, launch it" goes; a merged reviewer stays a later trial. Saves about one launch in three on the kit.
- B: one work reviewer asks every lens's questions the diff calls for. Saves the most on the kit; reverses the lens split, needs its own trial first, and only as a repository's option, since murmur's lenses find different things.
- C: keep three. About half of each lens's required findings keep arriving twice.
- Recommended: A, then B as a trial if A's yield holds.

**D3.** Should the always-read text get a budget?
- A: a gate test on its size, `task_review.md` cut by reader, read once a session, then a cut pass back toward the 2026-11-22 size, with #26 re-scoped to it. 3–6% now, and the growth stopped.
- B: the budget test only. Stops the growth, cuts nothing.
- C: no budget.
- Recommended: A.

**D4.** Should the plan round's shape triggers go, so a tracked task always runs it?
- A: yes; "When it runs" loses a row and a skipped round's brief variants. No behaviour changes on 54 of 55 plans.
- B: keep the triggers.
- Recommended: A.

**The `lifecycle` command**

**D5.** Should `lifecycle plan` take over the plan's state edits, folded into #34?
- A: yes, with #34 reshaped as §7 says. 2–3%, 2–3 minutes a task, and no accepted sentence reworded by accident.
- B: leave the rewrites to the agent.
- Recommended: A.

**Process**

**D6.** Economy in every flow (§8): its own task now, or later?
- A: its own issue now, shaped as §8, landing after D1–D3's trials so it measures them.
- B: only the measuring command now.
- C: later.
- Recommended: A.

**D7.** The issues: file and reshape as §7 says?
- A: file three issues — the reviewer economy trial (D1, D2), the always-read budget (D3, D4), economy in every flow (D6) — and edit #34, #26, #51, #66, #44 and #72 as §7 says.
- B: file only, leave the open issues as they are.
- Recommended: A.

Outside the kit: no task session at `max` (E1) is the maintainer's own setting, for `~/.claude/rules/` if it should hold everywhere.

### Decision register

Answered 2026-12-01:

- **D1 A,** with one condition: the effort per role is the method's, in no assistant's terms, and each adapter maps it, Antigravity's and any added later included. Filed as #89.
- **D2 A:** #89. The overlap was first measured on the kit alone; at the maintainer's question, murmur and kotland were measured too (§2), which keeps A and limits any merged reviewer to a repository's option. **D3 A** and **D4 A:** #90, with #26 re-scoped to the cut pass. **D5 A:** #34 reshaped.
- **D6 A,** out of the release that carries the rest: #91, in Backlog.
- Asked after the answers, murmur and kotland were measured against every claim (§4a), which adds E8–E10 and decisions D8–D10 below, answered the same day:
  - **D8, amended:** not every assistant can open a new session (the VS Code extension cannot), so the rule is an order of preference each adapter places its assistant in — a new session, else a subagent, else the same session. Filed as #92, in Ready after #26.
  - **D9 A,** widened: all always-on context is in the budget, a repository's own included. #90 re-titled and re-aimed.
  - **D10 A:** filed as #93, in Backlog; the maintainer looks at the next murmur session that falls back.
- **D7 A,** and a re-triage: Ready holds #89, #90, #34 and #26 in that order; #81, #72, #66, #60 and #51 went back to Backlog as not urgent.

---

## Method

- **Sessions:** every `~/.claude/projects/*/<session>.jsonl` modified since 2026-11-23, with `<session>/subagents/*.jsonl` attributed to the phase the parent was in when the subagent started. API messages deduplicated by message id.
- **Phases:** a skill's invocation (a `/lifecycle:<skill>` command or a `Skill` call) starts its phase; the first message from the maintainer after *Clarify* starts *Implement*, and one after the work round starts *Answers*.
- **Reviewers** are told by their first message: `Plan review:`, `Review request:` and its `Lens:` line. Required findings come from the return's `Required:` line, or its `Real bug` and `Drift` rows where an older return has none. Co-location: same file, within 8 lines, same session.
- **Text sizes** are `git show <tag>:<path> | wc -c`, at about 4 characters a token.
- The scripts are `econ.py`, `agg.py`, `yield.py`, `dup.py`, `eff_yield.py`, `gate.py`, `briefs.py` and `reads.py` in the session's scratchpad, which does not last; §8's command is where they would live.

### Open after §4a

**D8.** Should implementation run in a fresh session from the accepted plan (E8)?
- A: a trial on murmur, where it pays most: after "go", the maintainer starts a new session that continues from the issue; measure the later phases' cost against §4a.
- B: the same on every repository at once.
- C: no; keep one session a task.
- Recommended: A. It costs the maintainer a session switch, so it should prove its saving first.

**D9.** Should #90's budget reach a repository's own always-read contract (E9)?
- A: yes, through the AGENTS template, each repository measured by the same check.
- B: the kit's text only.
- Recommended: A. Murmur's contract adds 14K tokens to every reviewer.

**D10.** File the fallback launch on murmur (E10) as a bug?
- A: yes, with its cause a hypothesis until a murmur session shows why the reviewer agent was not listed.
- B: watch it: it may be gone since 2026-11-25.
- Recommended: A. It has seen instances, and each one also ran without the read-only guard.
