# Review machinery

What every comprehensive review shares, whatever it reviews, and what a study runs on (*The five kinds*): how a review is tracked and run, how its claims are checked, the working document, how findings are labelled, how action items close, the private route, the close-out and the Decision register. Written for whoever runs a review and for the maintainer who reads its record. Each kind's guide defines only what differs — its stance, backbone, phases, verdict set and severity translation — plus its *At task time* questions, what a task's work reviewer asks of one diff on the kind's behalf (`task.md` § The work round); a task's own plan and work rounds are `task.md`, not this.

## The five kinds

| Order | Kind   | Guide                | Asks                                                                             |
| ----- | ------ | -------------------- | -------------------------------------------------------------------------------- |
| 1     | IA     | `ia_review.md`       | Is the right information in the right place, for the decision its reader makes? |
| 2     | LLM    | `llm_review.md`      | What does the product tell its model, and how does it know the replies are good? |
| 3     | UX     | `ux_review.md`       | Do the journeys work?                                                            |
| 4     | Design | `design_review.md`   | Is the visual system coherent?                                                   |
| 5     | Code   | `codebase_review.md` | Does the code still hold its claims, and what can go?                            |

**Order.** Each kind runs on its own, but when several are due they run in the table's order, so each takes the ones before it as given. IA settles which screens, commands and messages exist, which UX walks and design styles. LLM settles what the model is told, so UX judges the replies people actually see. UX removes steps, settings and screens, so design systematizes what survives. The code review comes last: every other review's fixes land in code, and it reads the code that ships.

A review of any kind starts by reading the open work of the latest review of every kind (*Phase 0 reads*): a question parked in a UX review must be visible to the next code review, and the other way round.

**A study** is work whose result is an answer, a measurement or a trial rather than a change, and that is none of the five kinds: what a flow costs, whether a practice pays, how other tools do something. It runs when the maintainer asks for one, on this file, as a kind with no guide, on its own and outside the order. Its topic stands for the kind wherever this file names one. Its skeleton sets the phases, waves and close-out metrics a guide would give. It does without what only a guide holds: *When to use*, a verdict set and *At task time* questions, so its close-out has no task-time yield. A re-measure it wants is a line on its parent issue's checklist, or a child issue where it needs a session of its own, naming what to measure and when (*Action items*); the next study of its topic takes it up (*Phase 0 reads*).

## When a review is due

Each kind's guide names its triggers under *When to use*. They are checked, not remembered: at every release prep the kit's release skill goes through them, computing what can be computed — days and releases since the last review of each kind, growth since that review's baseline, bug issues by area since then — and names each trigger that fired. The test suite's are counted from its lines (`codebase_review.md` § When to use). A fired trigger is a proposal to the maintainer, never a review started on its own; when several fire, they run in the order above.

## How a review runs

**A parent issue first.** Before Phase 0 the review gets a parent issue in the project's tracker, holding its goal, its scope, the working document's path and the model family and host that run its claim checks (*Claim check*): the lead asks the maintainer in Phase 0's brief (*The brief at each stop*) whether another family runs them, the session's own recommended, and records the answer on the issue. Its number heads the working document, and everything the review leaves to do hangs off it (*Action items*).

**A question, never a hypothesis.** The request a review runs from may carry the maintainer's hypothesis ("drop the coverage floor"). The parent issue states its goal as the question that hypothesis raises ("does the floor earn its keep?"), and every brief the review writes, a phase agent's or a claim check's, carries that question alone: a review handed a hypothesis tends to conclude it. The document's *Where the request's premise fails* answers the request itself (*Working document*).

**A lead and phase agents.** The session that opens the review leads it: it writes the skeleton and Phase 0, keeps the plan file, and owns everything that spans phases. Each later phase runs as a phase agent — a subagent where the assistant can launch one, a fresh session otherwise — so no single context has to hold the whole review, and independent phases run at the same time.

1. **Skeleton** (the lead). Fill in the phase table (skip phases deliberately; customise the domain phases), take the Phase 0 baseline, write the header.
2. **Phases** (phase agents, in waves). A phase that reads another phase's output waits for it, and for that output's claim check; the rest of its wave runs in parallel. Each kind's guide names its waves. Each wave's output passes its claim check before it reaches the maintainer or a later wave (*Claim check*).
3. **Execution.** Fixes the maintainer authorizes land phase by phase (*Landing fixes*).
4. **Close-out** (the lead). Re-run the baseline, close every open item, write the ledger, the yield and the register, then the conclusion, checked last, and freeze the document (*Close-out*).

**A phase agent's brief** holds everything it needs and nothing of the conversation: the plan file, the Phase 0 baseline, the review's question, the project's contract docs, its phase's sub-checks, the questions in priority order, and a stop rule — report as soon as they are answered. It returns the phase's Checks-run block, findings and proposed action items in the per-phase format, and nothing else.

**What the lead keeps.** Phase agents analyse, and the lead synthesizes: it launches each wave's claim check, acts on its return, brings each stop to the maintainer in its brief (*The brief at each stop*), and writes what crosses phases: cross-phase blocks, decision shapes, the ledger, the register and the conclusion. It verifies nothing on its own word: whoever wrote a claim, a phase agent or the lead, the claim check reads it in a context that did not make it.

**A time box per wave.** Parallel agents spend in a burst, so the lead states how many agents, the claim check among them, and how long before launching a wave. An agent still running at its time box reports what it has, with the gaps marked unverified. A return too speculative or too broad to act on is not salvaged: rerun the phase with a tighter brief (named files, one question).

**Pickup.** A phase that runs in a later session starts from the plan file, the Phase 0 baseline and the contract docs — never from an earlier conversation. Findings and decisions go into the plan, not into the chat.

**Severe findings pause the review.** If an early phase finds architectural rot or a security exposure, surface it in a pause's brief and wait: escalating is itself a valid output.

**Minimum viable review.** Each kind names its shortest loop. A deliberate short review, recorded as one, beats an abandoned full one, which catches nothing.

### Phase 0 reads

Every kind's Phase 0 reads, before anything changes:

- **The last review of its own kind:** its per-phase yield (*Close-out*), to choose where to read deep; and its parent issue's open children and unticked leftovers, which this review absorbs — taking each into its own parent, filing it, or dropping it with a reason — before closing the old parent. A short review of the kind since the last full one, such as a code review's test-suite review, is read beside it the same way, never in its place: each holds what the other skipped.
- **The latest review of each other kind,** and a short one since it: its parent's open children and leftovers, read so this review neither repeats nor contradicts them.
- **The register rows** of the latest review of each kind, and of a short review of a kind since its last full one: its Open rows and its Accepted-risk rows whose trigger has not fired, copied into this plan's register with their origin. A fired trigger reopens its row, and an answer recorded on that review's parent issue since its close-out takes the place of the frozen row's status.
- **The `Watch:` lines** tasks have landed (`git log --grep "Watch:"`), each a trigger nothing had met when it was written (`task.md` § Acting on a return): each one this review's surface meets is checked as an Accepted-risk row's trigger is. One that has fired is a finding of this review; one that has not waits for the next; one a later issue or commit settled is passed over.
- **The open issues in the review's scope:** a finding one of them already covers cites it, and a severity weighs what it records of production, which the code alone does not show.
- **The project's contract docs**, plus whatever the kind's own ground-rules read names.

A review document from before this machinery has no parent issue: its open `[ ]` and `[DEFERRED]` items count as its parent's leftovers, and its yield is read from its findings tables.

A study counts as a kind here. The latest study of each topic is read as another kind's latest review, and its register rows are carried with theirs. A re-measure reads the last study of its topic as the last review of its own kind, and copies that study's baseline in with its origin. A document not named as a study (*Working document*) is not read as one.

### Claim check

What a review found is checked in a context that did not make it. An author's own check reads inside the frame its brief and its reading set, so a misread intent, a guessed cause or a headline that runs past its table survives it.

**When.** Once per wave, as its phases return, before the wave's output reaches the maintainer or a later wave that reads it, Phase 0's findings going with the first wave's; once more at close-out, on the conclusion and *Where the request's premise fails* (*Close-out*). Each counts in its wave's time box.

**Who.** A fresh agent with no author context, read-only, launched by the first route `task.md` § Reviewers names: the kit's reviewer agent, which takes this packet, where the kit is installed, and otherwise a subagent or a fresh session given the reviewer's definition above the packet. It runs at the reviewer definition's effort, and on the model family the parent issue records. Where that is another family than the session's, the lead writes each packet to a file outside the tree and gives the maintainer its path and one line for a fresh session on the host that offers the family: launch the kit's reviewer agent with this file's packet as its task, at the reviewer definition's level where that host's assistant maps one, and print its return whole. The maintainer pastes the return back. Claims whose source lies outside the repository, such as a page or a paper, go in a packet of their own. On either family, that packet goes to a subagent or a fresh session given the reviewer's definition, one that can read the source, in place of the kit's reviewer agent, which reads only the tree and GitHub. A second family does not share the author's blind spots. Where that family's limits bind, the packet carries only the load-bearing claims: those a `Real bug`, `Drift` or `Decision pending` row, an action item or the conclusion rests on.

**The packet:** claims with coordinates, never the author's reasoning or the conversation, and self-contained. Fixes land between waves, so each claim is read at the commit it was made at, not on the tree as it stands.

```
Claim check: <kind> review, <wave <k> | close-out>
Document: <the working document's path>, <at <commit> | uncommitted>
Read at: <the commit the wave's claims were read at | at close-out, the commit each held row was read at, by its wave>
Question: <the review's question, as the parent issue states it>
Claims: <each by its id: the finding rows, the verdict rows that map to a label other than Acceptable, the Snapshot counts, the action items' fix directions, the claims in the output a later wave reads | the sentences of the conclusion and of Where the request's premise fails, numbered>
```

**The return:** one line per claim, and nothing before or after it. The checker reads each source at the packet's *Read at* commit (`git show <commit>:<path>`), and a close-out sentence against the document's held rows. The source read is a `path:line` at that commit, a commit's sha, an issue's link, the command run, or a page's URL with the day it was read and the page's own date where it shows one; a claim about intent is judged against the commit, ADR or issue that set the line, not against the claim's own quote of it.

```
<claim id> · true · <the source read>
<claim id> · partly true · <the source read> — <the wrong detail, and what is right>
<claim id> · false · <the source read> — <what the source shows>
<claim id> · unverifiable · <what was read> — <the run or read that would settle it>
```

**What holds.** The lead records the return in the phase's *Claim check* block and acts on each line:

- **true:** the claim stands.
- **partly true:** the row, action item or sentence is corrected to the source.
- **false:** a row is struck through in its table, with what the source shows, and its action items and decision shapes go; an action item's fix direction alone is rewritten from the source, or the item dropped where none follows from it; a sentence is removed.
- **unverifiable:** a row, a count or a fix direction stays, marked `unverifiable — <the run or read that would settle it>`, and stays out of the conclusion until a run or a read settles it; a sentence moves to the conclusion's list of what it leaves out. A claim the check did not reach in its time box is marked the same way. The usual case is a count from a run the checker may not repeat, a test suite's or an eval's.

Only what holds enters the conclusion, and the conclusion names each claim it leaves out as unverifiable, with the run or read that would settle it.

### The brief at each stop

What the maintainer reads of a review: one brief at the end of Phase 0, after each wave once its claim check is acted on, at a pause and at close-out. It keeps the rules under the template in `task.md` § The brief, the parent issue standing in for a task's issue and the working document for its plan and packets, and "proceed" is its go-ahead.

```
**<Kind> review [#<P>](<parent issue URL>)** · <Phase 0 | Wave <k> | Paused at Phase <n> | Close-out> · <<n> decision(s)[, <m> question(s)] | <m> question(s) | nothing to answer>, <waiting | going on | closed>

<what this stop covers, in one plain sentence: the scope Phase 0 set | what the wave's phases read | what made the review pause | what the review concluded>; the document at `<commit>`.

**Found**
- <a finding that bears on a decision or on what comes next, in plain words[; unverifiable until <the run or read that would settle it>]>

**What can go:** <the removals and collapses found, the biggest first | nothing, and why>

**D<i>.** <the question, ending in "?">
- A: <option>. <consequence>
- B: <option>. <consequence>
- Recommended: A. <why>

**Q<j>.** <a fact only you can give, ending in "?"> Waits on it: <the phases or steps that cannot run without it>.

**Next:** <<the phases that run now>, <n> agents with the claim check, about <time>[; held until <the rows> are answered: <the phases>] | <the next wave's phases>, <n> agents with the claim check, about <time>, once you say "proceed" | nothing runs until you answer | the fixes you authorized, each as its hand-back | none: the review is closed>

**For you:** <answer <the D-rows>[ and <the Q-rows>], then say "proceed" | answer <the rows> when you can: <the phases held> start once they are answered | answer <the rows> when you can; nothing waits on them | answer <the rows> when you choose: each answer is recorded on the parent issue | nothing to answer; <say "proceed" | <the phases> are running | the review is closed>>.
```

- **When it waits.** Phase 0's brief and a pause's wait for the maintainer's word, and close-out's ends the review, its open rows answered on the parent issue. After a wave, the brief waits only for what reads an open answer: each phase of the next wave that reads none launches as the brief is printed, each that reads one is held until it is answered, and *Next* names both. Where every phase of the next wave reads one, nothing launches and the review waits. A phase that reads what a fix changes waits for that fix as for an open answer: until it is answered, and, where it is authorized, until it lands (*Landing fixes*), so later phases see earlier fixes.
- **Numbered across the review.** D-rows and Q-rows are numbered across the review, never per brief: a row still open rides to every later brief under the number it was first asked with, until it is answered. A D-row is a `Decision pending` finding, a decision shape or the fixes a wave asks to land now, its number written beside it as a Q-row's is in its section, and its answer goes into its register row.
- **"proceed"** is its go-ahead, as "go" is a task's (`task.md` § The brief): an open D-row takes its recommendation, its register row `Decided`. An answer without it settles only the rows it names.
- **A Q-row** asks a fact only the maintainer has, which no read the review can make settles: what production runs, what an outside service does, what a signed-in page shows. It has no recommended answer, so no go-ahead answers it, "all recommended" included, and nothing it names as waiting on it launches until it is answered. It is written in the document's *Questions for the maintainer* when asked, with its number, its words and what waits on it, and its answer beside it when given.
- **At close-out** each claim that rests on a Q-row still open is unverifiable (*Claim check*), and the conclusion names the question in its words beside its number; an answer after the freeze is recorded on the parent issue (*The parent after close-out*).
- ***Found*** says a claim the check left unverifiable as such in its own bullet; a struck claim never reaches the brief. Phase 0's brief has no *Found* and no count: its findings and baseline reach the maintainer in wave 1's brief, once checked with wave 1's. ***Next*** states each wave's agents and time box before it launches (*A time box per wave*).

## Landing fixes

A fix the maintainer authorizes during a review is that review's work and runs the project's task workflow (`task.md`): each phase's authorized fixes land as one hand-back, with its own work round and its own go-ahead, under the parent issue.

An item of one of four kinds, where plans have shipped holes, is not fixed inside the review; it becomes a child issue and gets its own plan round: a rule that must hold at more than one entry point; persisted, billed, auth or safety state; a wait, retry or failure the user sees; a decision that wants an ADR.

## Working document

`docs/reviews/YYYY-MM-<kind>-review.md`, with the exact name its kind's guide gives, tracked: the permanent record of what was found, decided and shipped. It is written while the review runs and frozen at close-out — not edited afterwards, whatever lands later. The parent issue and its children carry what follows.

A study's document is `docs/reviews/YYYY-MM-<topic>-study.md`, titled `{project} — {Topic} Study`, and every re-measure keeps its topic. A study that measures keeps each script it measured with, and the output each number comes from, in `docs/reviews/YYYY-MM-<topic>-study/` beside the document. That output is aggregated: it never includes the session logs the script read. The claim check's packet cites that output as each count's source, at the *Read at* commit, or in the tree while the output is uncommitted. The checker reads the output and the script instead of running the script, and a re-measure runs the same scripts. Session logs and scratch folders age out.

```
# {project} — {Kind} Review

Parent issue: #{P}
Goal: {one line: the question the review answers, never a hypothesis}
Scope: {surfaces / source roots in}. Out: {what is deliberately not reviewed, and why}.
Phases skipped deliberately: {list, or "none"}.

**How to use this file**

- Phases run in the waves the kind's guide names; fixes land in phase order, so later
  phases can assume earlier ones landed.
- Each task starts with a 1–2 line **Why** and a **Scope** list.
- Each task is a prompt, not a design: its first deliverable is a short analysis
  (findings + suggested changes); it is implemented only once the maintainer authorizes.
- Broken state between tasks is fine; fix at checkpoints (end of phase or of session).
- Frozen at close-out; the parent issue carries what follows.

## Conclusion

{Written last, at close-out, from what held; then what it leaves out as unverifiable.}

## Where the request's premise fails

{What the request the review ran from assumed that the evidence does not hold, or "none", with why.}

## Questions for the maintainer

{Each Q-row as it is asked: its number, its words, what waits on it, then its answer and date once given (*The brief at each stop*). "None" until one is asked.}
```

## Surface tags

One list for every kind. A tagged check applies only to that surface, untagged checks apply everywhere, and a tagged block the project lacks is recorded as *n/a*, never skipped silently.

| Tag             | Surface                                                     |
| --------------- | ----------------------------------------------------------- |
| `[web]`         | a browser-facing surface                                    |
| `[desktop]`     | a desktop GUI                                               |
| `[tui]`         | a terminal UI                                               |
| `[cli]`         | a command-line tool                                         |
| `[bot]`         | a chat-platform bot                                         |
| `[llm]`         | anything that sends text to a language model and acts on the reply |
| `[web-service]` | a deployed container or daemon                              |

## Findings

- **Every finding carries its evidence:** `seen — <the command run, or the text quoted with its path:line>` where a source shows the claim as stated, or `inferred — <the chain it rests on>` where it rests on reasoning, an absence or behaviour at run time, the marks a task's findings carry (`task.md` § Returns). A verdict row carries the same (*Verdict sets*).
- **A claim about intent quotes its source.** Why a line, a rule or a number exists is quoted from the commit, ADR or issue that set it, with its sha or link (`git log -L`, `git blame`), never read off the code; where no source is found, the claim is `inferred` and names what was searched.
- **A recommendation reads the decision it would change.** Before an action item changes a line, its phase reads what set it — the ADR, the commit, the issue — and an item that reverses a decision names it and answers its rationale.
- **A cause no source shows is a hypothesis.** An action item whose finding is `inferred` opens its fix with `Hypothesis:`, and its first step is the check that would confirm it.
- **A universal claim lists its cases.** "Every", "any", "none" or "only" lists the cases it covers, or names the counterexample it searched for and how.
- **Delegate phases, keep the synthesis.** A phase agent writes its phase's findings; the claim check verifies them (*Claim check*), and the lead writes everything that spans phases (*How a review runs*).
- **Numbering.** A finding is numbered per phase (`P3 #5`). An action item gets a kebab-case slug, unique across the plan, that survives into commit messages and issue titles; it cites the findings it addresses (`Addresses P10 #3, #4`).
- **Severity is a commitment.** Each label changes the default action; pick deliberately.
- **File and line references are links** (`[path:line](path#L123)`); a line anchor is fine in a frozen record.
- **Unrun is not passed.** A check that could not run (tool missing, credentials absent, service down) is recorded as *unrun* with its reason, never folded into a clean phase.
- **"What can go?"** Every phase closes with a written one-line answer: what did it reveal that can be deleted, collapsed or made cheaper? "Nothing" is a valid answer, but it is written. Where a finding admits an additive fix (wrap, guard, extend) and a subtractive one (delete, inline, collapse), the subtractive one is the default; an additive recommendation states its reason.

### Per-phase format

```
## Phase N — Topic

[Optional 1-2 line "Why"]

### N.1 Subsection name
- The check, scan or read, specific enough to pick up cold; the expected files and commands

#### Checks run (Phase N)
- One line per sub-check, ending in exactly one of: clean · finding → #k · unrun (why) · n/a.
  Clean is recorded, not omitted: this block tells the next reviewer the surface was walked.

#### Snapshot (Phase N)
[Optional — an inventory that is itself evidence: counts, decision tables]

#### Findings (Phase N)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | One-sentence summary; a follow-up sentence if the row needs it. | `path:line` (link) | seen — `git grep -n X` finds it only here | **Severity** |

#### Action items (Phase N)
- [ ] **`slug-name`** — Short title. Addresses #1. Concrete edits with paths; acceptance criteria when non-obvious.

#### Claim check (Phase N)
- The return's line per claim, then what it did: stands · corrected · struck · unverifiable.

What can go: {one line}
```

### Severity vocabulary

Exactly these labels; each carries a default action, and each kind's guide translates their meaning to its surface.

| Severity             | Meaning                                                    | Default action                                                         |
| -------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------- |
| **Real bug**         | Observable defect for users or operators                   | Fix this phase                                                         |
| **Drift**            | Out of sync with reality; not user-visible                 | Fix this phase if cheap; otherwise file                                |
| **Drift-prone**      | Will silently break in a known future scenario             | Document the trigger and the plan; fix when it fires                   |
| **Cleanup**          | Dead code or surface, stale comments, unused exports       | Fix this phase, mechanically                                           |
| **Minor**            | Inconsistency, style, a small gap                          | Fix only inside the immediate diff                                     |
| **Acceptable**       | Confirmed correct, or a deliberate trade-off               | Leave; note for the record                                             |
| **Decision pending** | Needs the maintainer's call (option A vs B vs C)           | Surface with a recommended option; add a register row; don't act alone |

Two items skip "fix this phase" whatever their label: one of the four kinds *Landing fixes* names becomes a child issue, and an exploitable one takes the private route.

An accepted risk is not an `Acceptable` finding: it is a register row with a revisit trigger, so the next review re-checks the trigger instead of re-finding the issue.

The labels are categories, not numbers. A ledger or a fix list sorts by label, then — where the kind records it — by how often the problem is met: a journey's frequency, a file's change rate, a request kind's share of traffic.

**Verdict sets.** An inventory phase gives each row a verdict — keep, merge, remove and the like — instead of a free-form finding. Each kind's verdict set maps every verdict to one of the labels above in a *Maps to* column, so a verdict row sorts and acts like any other finding. It carries its evidence like one, in an *Evidence* column beside the verdict, and a row whose verdict maps to a label other than `Acceptable` goes to the claim check (*Claim check*).

## Action items

Each action item is a checkbox keyed by its slug. At close-out every one ends in exactly one of these states, and none stays open in the document:

```
- [ ] **`slug`** — Open, while the review runs.
- [x] **`slug` [DONE]** — What shipped. (commit `abc1234`)
- [x] **`slug` [FILED → #N]** — A child of the parent issue: job-sized, with its details.
- [x] **`slug` [LEFT IN #P]** — A small leftover, waiting on the parent's checklist.
- [x] **`slug` [REPORTED PRIVATELY]** — No location, no detail (*The private route*).
- [x] **`slug` [NOT TAKEN]** — One clause of why. An accepted risk is a register row instead.
```

**Children and leftovers.** Work that needs its own plan, schedule or session becomes a child issue of the parent — job-sized, so several related items ride in one child rather than one issue each. A small item nobody needs yet waits as a line on the parent's checklist and becomes a child, with its details, when someone takes it up. Children are sub-issues where the tracker has them, otherwise linked from the parent's body.

**The parent after close-out.** It leaves the tracker's in-progress state and holds only follow-through. It closes when its checklist is empty and its children are closed, or when the next review of the same kind absorbs what is left (*Phase 0 reads*). No leftover outlives the next review of its kind. A decision taken on an Open register row after close-out is recorded on the parent, with the row's slug and the pick, since the frozen document cannot take it, and so is an answer to a question still open at the freeze, with its number.

**Commit references.** A commit body names the slug (`closes plan: handler-coverage`), so the plan, the history and the issues line up.

### Cross-phase blocks

When one finding blocks another, say so in the *blocking* phase's action items, not in the blocked one's findings:

> "Until `session-store-fix` lands, finding #2 (retry on stale session) cannot land cleanly — adding retries while the store returns stale rows just moves the bug."

### Decision shapes

When an action item has more than one reasonable path, present the paths as letters with a recommendation:

```
- [ ] **`dep-pinning-policy`** — Decide on dependency pinning policy. Addresses #4.
  - **(A) Pin majors** — one-time edit, no new tooling.
  - **(B) Lockfile** — reproducible, but ongoing bump churn.
  - **(C) Accept current looseness** — cheapest, a footgun.
  - **Recommended: (A).** Catches the real risk without the lockfile's upkeep.
```

The maintainer picks; the reviewer implements. Every letter-shaped item has a register row that links here by slug.

## The private route

An exploitable security finding never enters the working document, an issue or a close-out comment. It goes through the project's private disclosure channel — the one its security policy names — and the document records it as `[REPORTED PRIVATELY]`, with no location or detail, until the fix ships. A review document in a public repository is a public record, and so is every issue it files.

An exploitable finding in the kit itself — anything in the *Scope* of the kit's own policy, [SECURITY.md](../.github/SECURITY.md) — goes by that policy, whichever project's review or task meets it, never as a gap's issue: a gap's issue is public, and the vulnerability is in every repository on the kit.

## Close-out

The last phase of every kind. Each kind adds its own steps before these (a re-walk, a final scan):

- **Delta table** against the Phase 0 baseline, every delta explained. The kind defines the metrics.
- **Simplification ledger.** Every removal and collapse from every phase in one ranked table: slug, what it removes, state. The top items not done this time are surfaced as decision shapes with register rows, so the maintainer leaves knowing the biggest simplifications even when none ship now. An empty ledger means the review didn't look; if that is truly the state of the surface, write the sentence saying so — never omit the section.
- **Every action item closed** in one of its states, with the parent issue's children filed and its checklist written.
- **Per-phase yield:** one line per phase with its findings by label, its unrun checks, and its claim check's count: the claims checked, then those corrected, struck and left unverifiable, naming the model family that checked. The next review of the same kind reads it to choose where to read deep, and whether the claim check pays.
- **Task-time yield:** the findings one change introduced, counted by the *At task time* question that should have caught them in that change's work round, and the classes no question covers. A finding counts against a question only where a work reviewer asked it of that change; one whose change no reviewer read is not counted against a question. A class no question covers that this review and the last of its kind both met gets a question in the kind's *At task time* (*Updating a guide*). The next review reads the count against its own: a falling one means the work round is catching them.
- **Decision register**, filled as the document's last section.
- **Conclusion**, written last, under the header: only what held in the claim checks, then each claim it leaves out as unverifiable, with the run or read that would settle it, or the open question by its number and words. Every number in it appears in a table of the document, and a universal claim lists its cases or names the counterexample it searched for. *Where the request's premise fails* is written beside it, and both go through the close-out claim check before the freeze (*Claim check*).
- **The close-out brief** (*The brief at each stop*), once the conclusion is checked, asking what is still open.
- **Freeze.** The document is not edited after close-out.

## Decision register

The last section of every review document: one table, a snapshot at close-out. Every `Decision pending` finding and every letter-shaped action item has a row, and nothing else does. The register is an index: the options and the rationale stay in the phase that raised them, and the row says what was asked, what was chosen, and where that choice is recorded.

It is the one thing a frozen document hands on besides its parent issue: the next review copies its rows by reading it, without editing it.

| Slug                 | Question                                                   | Options → recommended                                         | Origin                      | Status                                                              | Recorded at |
| -------------------- | ---------------------------------------------------------- | ------------------------------------------------------------- | --------------------------- | ------------------------------------------------------------------- | ----------- |
| `dep-pinning-policy` | Pin majors, lockfile, or accept looseness?                 | (A) majors · (B) lockfile · (C) accept → **A**                | P5 #4                       | Decided (A) 2026-06-14                                              | ADR-0021    |
| `logout-post`        | Should logout stay a `GET`?                                | (A) POST + CSRF · (B) leave → **B**                           | P5 #6, carried from 2026-03 | Accepted risk — revisit when the session carries more than identity | this row    |
| `single-dispatcher`  | Keep one dispatcher when the second transport bypasses it? | (A) collapse · (B) second transport adopts it · (C) keep → **A** | P3 #4                    | Open                                                                | —           |

Status vocabulary — exactly these four:

- **Open** — surfaced, not yet chosen.
- **Decided (X) YYYY-MM-DD** — the maintainer picked. *Recorded at* names where the rationale lives: an ADR when the choice changes an architecture claim, the issue when it schedules work, *this row* otherwise. The register is never the only copy of a significant decision.
- **Accepted risk — revisit when <trigger>** — a deliberate "leave it" is a decision, not an `Acceptable` finding. The trigger (a release, an event, a date) is what the next review re-checks.
- **Dropped (why)** — the question stopped mattering; one clause of why, so it isn't raised again.

Rules:

- **Carry-forward.** The next review of any kind copies every Open row and every Accepted-risk row whose trigger has not fired (*Phase 0 reads*); a fired trigger reopens its row.
- **Third-review rule.** A row entering its third review is decided in that review's Phase 0 — by the maintainer, or by default to the recommendation. Three carries means the answer is the recommendation, or the question is dropped.
- **Close-out block.** No action item is `[DONE]` while an Open row it depends on is still Open; note the block in the action item (*Cross-phase blocks*).
- **Decision shapes stay put.** The `(A) / (B) / (C)` block lives in the phase's action items; the register links to it by slug and never repeats the options.

## Updating a guide

Two reviews in a row needing the same hand-edit means the guide is wrong: file it on the kit from the review that found it. The rule holds for this file and for every kind's guide.
