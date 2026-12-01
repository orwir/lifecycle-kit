# Task review

A task's two review rounds, each read by a reviewer agent with no author context, and the two briefs the maintainer reads; written for those agents and that maintainer. It does not cover the maintainer's own read of the diff, the comprehensive reviews (`codebase_review.md`, `ia_review.md`, `ux_review.md`, `design_review.md`, `llm_review.md`, all on `review_machinery.md`), or a release gate, though the rules every brief keeps (*Brief rules*) hold too for a brief outside a task that points at them.

The kit's `clarify` skill runs the plan round, its `review` skill the work round, its `handback` skill the hand-back brief and its `complete` skill the close-out; the reviewer's instructions are the kit's `agents/reviewer.md` (`antigravity/agents/lifecycle-reviewer.md` in Antigravity).

## Terms

- **Round:** the **plan round**, at *Clarify*, before any code; or the **work round**, between *Implement & stop* and *Complete*. Nothing else is a round.
- **Pass:** one reviewer's read within a round. In the work round only a `Real bug` buys that reviewer a **second pass**, and there is never a third: what it leaves disputed is a D-row.
- **Lens:** the questions a reviewer asks: `base`, `person-facing` or `model-facing`; a **lens reviewer** is a person- or model-facing one (*Lens reviewers*).
- **Packet:** the developer's plan packet and hand-off packet, and the reviewer's plan return and return packet. A packet is never shown to the maintainer.
- **Brief:** what the maintainer reads of a round, the Clarify or the hand-back brief.
- **D-row:** a question a brief puts to the maintainer, with options and a recommended one. A D-row for a one-way door has among its options the simplest that meets the goal, where one exists, doing nothing where that is one; a disputed finding and a work-round `split` keep the options *Brief rules* sets them.
- **One-way door:** a choice that changes user-visible behaviour, is hard to undo, moves the ticket's scope (adds to or drops from its goal) or spends. Every other choice is a **two-way door**. A follow-up filed for what lies outside the goal is a two-way door once it passes the bar (*Developer rules*); the rule the task changes, met at another site, is no follow-up but the task's own scope, which a D-row widens or leaves. A choice the developer could make is a D-row only when it is a one-way door; a two-way door the developer takes, as a `Taken:` line, or `Taken after go:` once the plan is accepted (*Developer rules*). A choice the ticket, an accepted drawing or a doc already settles is neither. Three D-rows stand whatever the door, since none is a choice the developer makes: a disputed finding, a work-round `split`, and an exploitable finding left unfixed where the project it is in names no private channel. A plan-round `split` the developer accepts is acted on (*The plan round*, step 4) and named in the brief's *Reviewed*; one the developer disputes is a disputed finding.
- **Required:** a finding the severity table marks so (*Return packet*).
- **Dispute:** a finding the developer does not act on as its return asks, which becomes a D-row: **on evidence** where its locations do not show what its evidence says they show, or an `inferred` or unmarked one could not be proven (*Developer rules*); **on scope** where it holds but is not the developer's to act on — a decision rather than a defect, a permission only the maintainer grants, outside the diff. A disputed `split` is on scope.
- **Accepted:** a plan whose status reads `accepted <date>`, set at the maintainer's "go", or where *The plan round* awaits none.
- **Launch:** a reviewer starts as a fresh agent whose whole task is its packet: a subagent where the assistant can launch one, otherwise a fresh session the packet is pasted into, with the return pasted back. From the launch until the return arrives, the plan or the tree is the reviewer's: nothing in it is edited. A reviewer runs at its role's effort, not the session's: the plan reviewer at the highest level the assistant's sessions routinely run, a work reviewer one level below. Each assistant's adapter maps the two to its own control; where an assistant has none, its adapter says so, and its reviewers inherit the session's.
- **The operating contract:** the repository's `AGENTS.md`. **Triage:** the maintainer's validation of an issue as ready to work, on a board its move from Backlog to Ready. **Spend:** money a task spent or asks to spend, such as a paid check.

In the templates, `<…>` is a slot, `[…]` an optional part and `|` between alternatives a choice; inside a table's cells, alternatives are joined by "or".

## When it runs

| Task | Plan round | Work round |
| --- | --- | --- |
| tracked, the plan has one of the four shapes | runs | runs |
| tracked, the plan has none | skipped: the plan is still written into the issue, and the Clarify brief says so | runs |
| untracked | skipped: no issue holds a plan | runs, with an `untracked:` packet |
| untracked micro-task: one obvious change, nothing to decide | skipped: no plan | skipped, and the hand-back brief says so |

- **The four shapes,** where plans have shipped holes: a rule that must hold at more than one entry point; persisted, billed, auth or safety state; a wait, retry or failure the user sees; a decision that wants an ADR. One plan round per plan; what it leaves disputed is the maintainer's.
- **The work round** runs once the local gate is green, its review before the hand-back and its step 5 before *Complete*, on the uncommitted tree or a branch's diff. Nothing is pushed for it; on a branch, the PR is opened at *Complete*.
- **An untracked task** puts nothing on the board, and its hand-back brief is its only record, so it finishes in its session. One that needs a second session, or makes a decision worth keeping, gets an issue then and is tracked from there.
- **The rounds answer what the gate cannot:** lint, format, the suite and any coverage floor are the gate's, and no packet re-argues them.

## The plan round

The developer session runs the whole round. The maintainer sees one line when the reviewer launches and the Clarify brief when the round ends, and nothing else.

1. **Plan.** The developer reads the ticket and the code the change touches, and writes the issue's *Plan* with `Status: proposed`, before the round. Then the developer asks the plan the plan questions, *Scale* to *Reuse* (*Reviewer rules*), and writes each answer where the plan holds it: a scenario, a `Changes:` or `Removes:` line, a seam, a box, a D-row, a `Taken:` line or a `Watch:` line. An answer that changes nothing adds nothing, and the plan keeps no record of the asking. A plan the developer did not write, found `proposed` with no round's mark, is asked the same before its round.
2. **Hand off.** The developer launches the reviewer with the plan packet.
3. **Review.** The reviewer reads the plan against the code (*Reviewer rules*) and returns the plan return.
4. **Act.** The developer checks each finding's evidence (*Developer rules*), then folds every required finding that holds into the plan, an exploitable one with no location or detail (*Return packet*). Each `Decision pending` and each *For the maintainer* question the developer cannot settle is sorted by its door (*Terms*): a one-way one becomes a D-row; a two-way one is taken, at the reviewer's recommendation or at the developer's own pick with the reviewer's option named, and written as a `Taken:` line. A question with no option is sorted the same way, the developer's answer as its recommendation. A disputed finding becomes a D-row (*Brief rules*), on evidence or on scope (*Terms*). A `split`: the part split off is filed as its own issue, and the plan narrowed to what it keeps. The same write of the plan marks the round run, with what the brief needs: `Status: proposed, plan round <date>[ (no guard) | (pasted)]: <nothing required | <r> required, <f> folded[, D… disputed on <evidence | scope>]>[; also D… disputed on <evidence | scope>][; split off #<M>]`: the required count's outcomes add up to it, and every other dispute follows `also`. A session that finds the mark renders the Clarify brief from it and the plan, with no second round; in a mark from before 0.14.0, which carries a verdict and a count of findings, the required count is the folded and the disputed together, and a `split` verdict names the issue split off; a `D… disputed` naming no kind, from 0.14.0, is rendered as it stands.
5. **Accept.** The developer renders the Clarify brief. The maintainer answers its D-rows, may veto a choice taken alone by naming it, and says "go"; the developer writes each answer and veto into the plan's *Decisions*, sets `Status: accepted <date>`, and only then writes code.

A skipped round runs steps 1 and 5. When a skipped round's brief has nothing to answer, the plan is clear, the task having passed triage, so no "go" is awaited: the developer sets the plan accepted and goes straight on. A plan that carries a drawing still waits for "go", which accepts the drawing.

## Plan packet

Read by the reviewer. Claims with coordinates, never the plan pasted: the reviewer reads it in the issue. Self-contained.

```
Plan review: #<N> <title>
Ticket: <the command or link that shows issue N>
Shape: <which of the four, and where the plan meets it>
Read first: <the docs, ADR sections or guides the plan is held to> | none
Rests on: <facts about the code the plan assumes, each with a coordinate — "<rule> is enforced only in <path:line>"> | none
Taken alone: <choices in the plan the maintainer has not made; every issue filed, `Watch:` line and `Not filed:` entry> | none
Open: <what the developer could not settle> | none
```

## Plan return

Read by the developer: the return packet's form, with the plan questions. Only findings that change the plan count: `Real bug` (the plan as written ships a defect), `Drift` (it contradicts the code, a doc or an ADR), `Decision pending` (a choice the plan leaves open, with a recommended option). Wording and taste are not findings.

```
Required: <n> (<ids>) | none
[Split: <what this issue keeps, what is filed>]

P1 · <severity> · <the plan's section | path:line>
Claim: <what breaks, or which rule it breaks>
Evidence: <seen | inferred> — <what shows it, each location as path:line>
Action: <the change to the plan>

Verified clean: scale yes · seams yes · defaults yes · state yes · changes yes · decisions yes · reuse yes
  (a finding id in place of "yes" where it is not)
For the maintainer: <questions the reviewer could not settle; every Decision pending with a recommended option> | none
```

## Clarify brief

What the maintainer reads before any code: the issue holds the plan, and the brief what will happen, what must be answered and what may be vetoed, by *Brief rules*.

```
**Plan [#<N>](<issue URL>)** · <the task in a few plain words> · <<n> decision(s) | ready | going ahead>

Today <what is so now>. After this, <what will be so>.

**What we plan**
- You see: <what a user or operator will see differently>
- Under it: <the approach, in a sentence or two>; <n> file(s)

**Scenarios to check**
- WHEN <situation> THEN <outcome>

**D1.** <the question, naming its part, ending in "?">
- A: <option>. <consequence>
- B: <option>. <consequence>
- Recommended: A. <why>

**Taken alone** (veto by naming one)
- <what> — <why>.
- Filed [<#M | <kit owner>/<kit repository>#M>](<issue URL>) <title> — <what was found; why not here>.
- Not filed: <the gap's title> — <why no issue could be filed>.
- Watch: <the risk: what breaks, and how it shows> — <its trigger>; name it to have it filed.

**Reviewed:** <the reviewer[ (read-only guard off) | (pasted)] asked for <r> required change(s): <all are in the plan | each outcome that occurred: <f> in the plan, D… disputed on <evidence | scope>> | the reviewer[ (read-only guard off) | (pasted)] asked for no required change>[; also D… disputed on <evidence | scope>][; split off #<M>] | skipped: no rule held at several entry points, no persisted, billed, auth or safety state, no wait, retry or failure a user sees, no decision for an ADR

**For you:** <answer D1[–D<n>], then say "go" | nothing to answer; say "go" | nothing to answer after a skipped review, and no drawing: going ahead>.
```

## The work round

The developer session runs the whole round. The maintainer sees one line when the reviewers launch, the hand-back brief when the round ends, and the brief again only where step 5 renders it; nothing else.

1. **Hand off.** The developer renders the hand-off packet and launches the reviewers its lenses call for (*Lens reviewers*) at once, each with the packet and its own *Lens* line.
2. **Review.** Each reviewer reads the tree against the packet (*Reviewer rules*) and returns its return packet.
3. **Act.** The developer checks each finding's evidence (*Developer rules*), then fixes every finding that holds: each required one, and each `Cleanup` and `Minor` inside the diff — one defect two returns report is one finding — and re-runs the gate. Each `Decision pending` and each *For the maintainer* question the developer cannot settle is sorted by its door, as at the plan round: a two-way one is made in the tree and written as a `Taken after go:` line (*Developer rules*). What the brief must ask becomes a D-row (*Brief rules*). A `Real bug`'s reviewer gets its second pass: a reply per finding id — `fixed <how>` / `disputed: the evidence does not hold — <what the locations show>` / `disputed: <why it is not the developer's to act on>` / `deferred #N` / `watch: <trigger>` / `reported privately` — to the same reviewer, which keeps its context, and its second return is acted on the same way. A `disputed` reply is for the reviewer's information: the dispute goes to the brief. Without a second pass, no reply is written: the brief's *Reviewed* line carries the tally.
4. **Hand back.** The developer renders the hand-back brief.
5. **Land.** The maintainer answers the brief's D-rows, may veto a choice taken alone by naming it, and gives *Complete*'s go-ahead, in one message or several. Before anything lands, the developer makes each answer: its pick and reason go under the plan's *Departures* (for an untracked task, into the commit body alone), the tree is made the pick where it is not, and the gate runs again. A pick bigger than the size its option stated, and any veto, which the brief gives no size, end in the brief rendered again, and *Complete* waits for a new go-ahead. That brief shows a made answer or veto only in *What changed*. Naming a `Watch:` line is no veto: it leaves the tree as it is, and *Complete* files it.

### Lens reviewers

Every diff is read by the base reviewer, and a diff that touches one of a lens's paths by that lens's reviewer too, one per lens however many of its paths the diff touches, asking what the comprehensive reviews would otherwise find months later:

| Lens          | Launched when the diff touches                                                   | Asks                                                                          |
| ------------- | -------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| base          | anything                                                                         | the work-round questions (*Reviewer rules*), then `codebase_review.md` § At task time |
| person-facing | a path of what a person reads or drives: `[web]` `[desktop]` `[tui]` `[cli]` `[bot]` | § At task time of `ia_review.md`, `ux_review.md` and `design_review.md`       |
| model-facing  | a path of what a language model reads, or the eval that scores its replies: `[llm]` | `llm_review.md` § At task time                                                |

- A lens launches only when the diff from the base touches one of its paths, `review.lenses.<lens>.paths` in `.lifecycle.toml`, read as git pathspecs by `lifecycle lenses`; a lens with no paths never launches. The surface tags, `review_machinery.md`'s, say which paths a repository lists under each lens, and `review.lenses` names each lens's references too.
- A lens reviewer asks only its lens's questions, against the references they name — the intent doc's IA section, the design-language reference, the prompt documentation — so no question is asked twice. A question the diff's surface does not have reads `n/a` in *Verified clean*, with why.

## Hand-off packet

Read by the reviewer: claims with coordinates, never the diff, and self-contained. The diff command shows every edit, uncommitted ones included, in a form the reviewer's read-only guard runs. Never paste a file's contents either: point at the command that shows them.

```
Review request: #<N> <title> | untracked: <one line of intent>
Lens: base | person-facing | model-facing
Flow: direct on <integration>, uncommitted (base <sha>) | branch <name> | PR #<M>, checked out here
Diff: git diff HEAD | git diff <the base's full SHA, which `lifecycle base` prints>
New files: <paths, which git diff does not show> | none
Ticket: <the command or link that shows issue N> | untracked
Read first: <the docs, ADR sections or guides the diff is held to, beyond the operating contract> | none

Summary: <what and why, one paragraph; what was removed, or why nothing could go>

Reconciliation (one line per box in the plan):
- <the box's tag> <path | the step> — landed | at Complete | dropped: <why> | added beyond the plan: <why>
- Departures from the accepted plan: <as recorded in the issue> | none

Scenarios (one line per scenario in the plan):
- WHEN <situation> — <test id> | not covered: <why>

Decisions taken alone: <the plan's `Taken:` and `Taken after go:` lines and the options picked since; hypotheses left untested and where they are marked; each spend and where it was asked; every issue filed, `Watch:` line and `Not filed:` entry> | none

Where to look (2-3 hunks):
- <path:line> — relies on <invariant>; enforced by <test> | stated only

Verification: <N passed[, coverage X%], lint clean>; fails without the change: <test ids>
NOT RUN: <what and why> | nothing
Docs: <files touched per the change → doc mapping>; CHANGELOG: "<the line>" | none, because <why>
```

## Return packet

Read by the developer. Every finding is a commitment: a location, a severity from the seven labels of [review_machinery.md § Severity vocabulary](review_machinery.md#severity-vocabulary), evidence, and its action. In a task the action is this table's, in place of the vocabulary's defaults:

| Severity         | In a task                                                                                                          |
| ---------------- | ------------------------------------------------------------------------------------------------------------------ |
| Real bug         | required: fixed before the hand-back                                                                               |
| Drift            | required: fixed before the hand-back                                                                               |
| Drift-prone      | a `Watch:` line with its trigger, filed only when the maintainer names it                                          |
| Cleanup          | fixed inside the diff; outside it, left                                                                            |
| Minor            | fixed inside the diff; outside it, left                                                                            |
| Acceptable       | recorded in the return                                                                                             |
| Decision pending | by its door (*Terms*): a D-row, with a recommended option, or a `Taken:` line, `Taken after go:` in the work round |

- **An exploitable finding**, whatever its label, is fixed in the task or goes by [review_machinery.md § The private route](review_machinery.md#the-private-route), never into a filed issue; one sent by the private route is counted in the hand-back as reported privately, with the channel and the report's private link. Where the project the finding is in names no private channel, an unfixed one becomes a D-row in the hand-back, which is private, and counts as reported privately. A fix for one the diff introduced is described like any other. For one in released code, no public record carries its location or detail until its fix ships: the issue and its plan, the commit, the PR's title and body, the CHANGELOG and the close-out comment.
- **The required count:** `Required:` counts the required findings and lists their ids, or reads `none`. A `Split:` line follows only where the diff, or at the plan round the plan, does two things that should land apart.
- **A finding is a block**, a blank line between two: a header with its id, its severity and where the fix goes, as `path:line`; then the claim, the evidence and the action, a line each of a sentence or two. The evidence names each location that shows the claim, and opens `seen` where one of them, or the header's, shows it as the claim says, or `inferred` where it rests on a chain of reasoning, an absence or behaviour at run time. Every path in the return, the evidence's included, is relative to the repository root.

```
Required: <n> (<ids>) | none
[Split: <what lands now, what is filed>]

R1 · <severity> · <path:line>
Claim: <what breaks, or which rule it breaks>
Evidence: <seen | inferred> — <what shows it, each location as path:line>
Action: <the severity table's action, made concrete>

Verified clean: scope yes · decisions yes · invariants yes · tests yes · truth yes · docs yes · simplicity yes · code at task time yes
  (a finding id in place of "yes" where it is not; a lens reviewer names its own questions by their leads)
For the maintainer: <questions the reviewer could not settle; every Decision pending with a recommended option> | none
```

## Hand-back brief

What the maintainer reads of the work round: a reader who was at *Clarify* but saw nothing of the round, and answers or vetoes from the brief alone, by *Brief rules*.

```
<**Hand-back [#<N>](<issue URL>)** | **Hand-back**> · <the task in a few plain words> · <<n> decision(s) | ready>

<the goal in one plain sentence>[ <untracked: what was asked and why, in a few sentences>]

**What changed**
- You see: <what a user or operator sees differently>
- Under it: <as planned | the departures from the accepted plan, each in a few words with why (veto one by naming it) | untracked or with no plan: what changed beneath that>
- Removed: <what is gone>
- Size: <n> file(s), +<added> −<deleted> lines
- Risk: <what landing does that a revert does not undo>; undo: <how>

**D1.** <the question, ending in "?">
- A: <option>. <consequence>. <in the tree now | <size in lines or files> to make>
- B: <option>. <consequence>. <in the tree now | <size in lines or files> to make>
- Recommended: A. <why>

**Taken alone** (veto by naming one)
- <what> — <why>.
- Filed [<#M | <kit owner>/<kit repository>#M>](<issue URL>) <title> — <what was found; why not here>.
- Not filed: <the gap's title> — <why no issue could be filed>.
- Watch: <the risk: what breaks, and how it shows> — <its trigger>; name it to have it filed as the task lands.

**Spent:** <amount, on what, where it was asked>

**Verified:** gate green · <<n> test(s) fail without the change (<where checked>) | no test fails without the change: <why>> | gate not run: <why>

**Not run:** <what, why>

**Reviewed:** <<the lenses that read the tree, each[ (read-only guard off) | (pasted)]> asked for <r> required fix(es)[ over a second pass]: <all made | each outcome that occurred: <f> made, D… disputed on <evidence | scope>, <p> reported privately (<channel and link>…)> | <the lenses> asked for no required fix>[; also D… disputed on <evidence | scope>][; <q> other finding(s) reported privately (<channel and link>…)] | skipped: one obvious change, nothing to decide

**For you:** <answer D1[–D<n>], then say | nothing to answer; say> "lgtm" to land <it | branch <name> | PR [#<M>](<PR URL>)>.[ <the non-routine Complete steps>]
```

## Brief rules

Every brief keeps these: a task's two, and each brief outside a task that points here — a comprehensive review's at each stop (`review_machinery.md` § The brief at each stop) and the upgrade's before it writes (the kit's upgrade skill) — whose own text says what stands in for a task's issue, plan and packets, and names its status and its go-ahead.

- **Chat markdown, as the template shows:** every lead bold, a list on the line after its lead, other content on the lead's line; a blank line between every two blocks and between D-rows, so no chat folds a lead into the list above it; nothing before the first line or after the last block, and no headings, tables or fenced blocks. A block with nothing in it is left out, and so is a bullet, and no count of zero is printed, save *Verified*'s tests that fail without the change: there a zero is the news, said in words with its reason.
- **Readable alone, in plain words:** the first line names what the brief is about in a few plain words, links its issue where it has one, and ends in the status: what the brief asks of the maintainer, or that it asks nothing. What the brief reports comes before its questions, so the maintainer knows what they answer about, and the detail stays in the brief's sources.
- ***For you* is the last block,** where a reader of a long message lands: it says what the maintainer does next, once, and nothing follows it, no question that asks it again.
- **Each bullet opens with its fact,** and the whole brief is in plain words: a term of the method the maintainer cannot act on is said as what it means — a plan round skipped for want of a shape, a reviewer launched without its guard.
- **Every row stands on its own, and names no finding id:** a row says in words what it rests on — "the reviewer asked", "disputed: the reviewer holds A, I hold B". "I" is whoever writes the brief, "you" the maintainer.
- **A D-row is answerable from the brief alone:** the question, ending in "?", on its own line; one bullet per option with its consequence; a last bullet with the recommended letter and its reason.
- **The go-ahead with a D-row left open** — "go", "lgtm", or the word a brief's own text names — takes its recommended option, written where that brief's decisions are kept, as taken at the go-ahead: a task's plan, a review's register.
- **Nothing in a brief that is not in its sources, and no new argument:** for a task, a packet, the plan or the tree.
- **As long as the decision needs:** no word count caps a brief, and its depth follows the topic. Before it is printed, whoever writes it asks of it: can the maintainer tell from the brief alone what the change is about, and make an informed decision? Does each line carry something that decision needs and the maintainer does not already know? A gap the first finds is filled; a line the second fails goes.

A task's two briefs keep these too:

- **The status and the goal:** the first line links the issue, names the task in a few plain words, and ends in how many D-rows the brief asks, `ready` where it asks none, or `going ahead` where a skipped plan round leaves nothing to answer and no drawing to accept (*The plan round*). The goal follows: at *Clarify* as today against after, two plain sentences from the issue's *Context* and *Goal*; at the hand-back in one plain sentence. The detail stays in the ticket, and an untracked hand-back gives it in a few sentences after the goal. The plan, or what changed, comes before the questions.
- **A D-row's question and options:** which choices are D-rows is *Terms*' rule, one-way doors and the three that stand whatever the door. The Clarify brief's question names the part of the system it touches, as `AGENTS.md` § Task workflow names them, or none for a docs or process choice. At the hand-back each option ends with what it takes against the tree: in the tree now, or its size to make. A disputed finding's question names its kind, on evidence or on scope (*Terms*), and its options are the reviewer's position as A and the developer's as B, a work-round `split`'s the split as A and the diff landed whole as B.
- ***Taken alone*** shows, one sentence each with its reason, the choices taken alone that might draw the maintainer's attention — one a reasonable reviewer could take the other way, one that reaches beyond this task, a hypothesis left untested and where it is marked — and every follow-up filed, by number, title and link, a gap in a kit guide named as `lifecycle gap` printed it, every gap no issue could be filed for, by its title and why, and every `Watch:` line, by its risk and its trigger, which the maintainer has filed by naming it (*Developer rules*). A minor one stays in the plan, unmentioned in the brief; the maintainer may veto it there by naming it, as any choice the brief shows. An untracked task has no plan to hold them, so its hand-back shows every choice taken alone, save an upgrade's steps that did not apply, which share one row naming each in a few words, their reasons going to the commit body (the kit's upgrade skill, its step 7). Not a row: a description of the implementation, a choice made at *Clarify* (the plan's `Taken:` lines from before its acceptance among them) or answered at the hand-back, a fix inside the plan's scope, a spend (the hand-back's *Spent*), a departure from the accepted plan (the hand-back's *Under it*).
- ***Reviewed*** says in plain words what the round asked for and what became of it: the required findings, one defect two returns report counted once, by each outcome that occurred (in the plan or fixed, disputed by its D-number and kind, split off, reported privately); after `also`, every other dispute by its D-number and kind; and every other finding sent by the private route, whatever its label, with its channel and private link. A reviewer subagent launched without the kit's guard is marked `(read-only guard off)`, where the plan round's mark says `(no guard)`; one read in a pasted session, `(pasted)`.

The Clarify brief points at the plan instead of repeating it. *Under it* ends with the number of files the plan's boxes change. Its *Scenarios to check* holds the scenarios a reader might argue with — a failure path, a wait, a default — not all of them. "go" opens implementation, never landing.

The hand-back brief's *Reviewed* names the reviewers that read the tree and says when one made a second pass. *What changed* is the tree after the round's fixes: its leads, one or two sentences each, a bullet with nothing to say left out, then *Size*, the diff from the base, new files counted, and *Risk* only where landing does what a revert does not undo — data, anything published, a deploy or release the landing itself starts, a spend. *Under it* reads `as planned`, or names each departure from the accepted plan in a few words with why — every *Departures* entry, every box dropped or added, and on a drawn surface every entry of the build's ledger (`design_workflow.md` step 4) — which the maintainer vetoes by naming it, as a choice taken alone; an untracked task, or an issue with no plan, says what changed beneath instead, with any box dropped or added beyond the ticket's. *Verified* carries a green gate's news, how many tests fail without the change: the pass count, coverage and lint are the gate's, and stay in the hand-off packet. *Spent* names each spend the task made, its amount and where it was asked. *For you* names the maintainer's action, where "lgtm" lands the work when it is not the integration branch, and only the non-routine *Complete* steps.

## Developer rules

- **An issue a task files passes the bar,** whatever asks for it — a follow-up for what lies outside the goal, one a return asks for, a gap in a kit guide — on three tests. **Seen:** a real instance, with coordinates — a repository, a run, a finding's `seen` evidence; a guide's text counts only where it contradicts another text or a case the task met shows it wrong, and a case it would get wrong that nothing has met is not seen. **A job of its own:** not the rule the task changes, met at another site, which is the task's scope: a D-row, at *Clarify* or with its size at the hand-back, to widen the plan to it, to leave it a `Watch:` line where nothing has met the rule there, or to file it where something has. **A likely change:** no known answer already settles it with nothing to change, such as a fix the repository already makes; one that does is a `Taken:` line naming the answer, `Taken after go:` once the plan is accepted. A plan-round `split` is planned work cut in two, not a follow-up.
- **What has no seen instance is a `Watch:` line, not an issue,** a `Drift-prone` finding always among it: `Watch: <the risk: what breaks, and how it shows> — <its trigger>`, the risk in plain words ("Y breaks silently", its cause left to the trigger), never the fields of a data shape, under the plan's *Decisions* (for an untracked task, in its hand-back) and in the commit body, where `git log --grep` and a comprehensive review's Phase 0 find it (`review_machinery.md` § Phase 0 reads). *Taken alone* carries it, and the maintainer's naming files it, outside the bar: at *Clarify*, before any code; at the hand-back, by *Complete*, with no new brief; its reference, marked named, takes the line's place. A `Watch:` line for a gap in a kit guide stays in the repository's plan and history, for the maintainer to name. An issue filed since the plan's acceptance that fails the bar, one the maintainer named aside, is closed as not planned, with a comment naming what replaces it — its `Watch:` line, the D-row or the known answer — and its record in the plan rewritten to match.
- A gap the task finds in one of the kit's guides, or a pattern reusable across projects, that passes the bar is filed when it is found, by `lifecycle gap`, its body in a file outside the tree: what the guide says, what the task met, and the gap, in the kit's words and naming no issue or surface of the repository. It lands on the kit for one who can write to it, and otherwise in the repository, labelled `kit-gap`, where the kit's maintainer lifts it onto the kit if they can read the repository; there it takes none of the repository's own rules for an issue (its templates, its labels, a card on its board). It is carried in *Taken alone* as a filed follow-up, named as `lifecycle gap` printed it. One whose filing `lifecycle gap` cannot confirm is looked for in that repository's issues before it is filed again. Where no issue can be filed, its title and body go into the plan's *Decisions* as `Not filed: <title> — <why>`, the body below it, and *Taken alone* carries it; a later `lifecycle gap` that files it replaces the entry with its reference, and an untracked task carries it in its hand-back. An exploitable finding in a kit guide is no gap to file: it goes by [review_machinery.md § The private route](review_machinery.md#the-private-route), never by `lifecycle gap`. The guide changes by the kit's own task, never in the repository.
- Every section of the plan and of a packet is filled or says `none`; a brief leaves an empty block out (*Brief rules*). An empty *Decisions* is a claim too, and the reviewer checks it.
- `NOT RUN` is honest: a gate that did not run in this session after the last edit runs before the packet or the brief is rendered, and what still could not run is listed with its reason.
- Do not pre-argue findings.
- Each finding's evidence is checked before the finding is acted on — fixed, folded, filed or sorted by its door. The developer reads the header's location and every location the evidence names, all before the first edit, so a line a fix moves is not read as a failed claim. Where the locations do not show what the evidence says they show — for a `seen` finding, the claim itself — the finding is disputed on evidence (*Terms*); an `inferred` or unmarked one whose locations hold goes on to its proof.
- An `inferred` finding, or one carrying neither mark, is proven before its fix: an absence by searching for what it says is missing; a chain of reasoning by reading each link it cites; a work-round `Real bug` by a test that fails on the tree the reviewer read and passes after the fix, or, where no test reaches it, in a prompt an eval case reads by that case failing where it runs free (a paid run only on its own go-ahead, as a spend), and anywhere else by the run or the read that shows it, named in the reply or the brief; a plan-round `Real bug` by reading the code its reasoning runs through, or, where only running would show it, by folding it as a scenario whose test must fail without the change. One that cannot be proven is disputed on evidence.
- The plan is in the issue before the plan round, and the maintainer's answers are in it before any code: a session that picks the task up cold continues from the issue, its ticked boxes and the tree, never from a conversation it did not see.
- A choice taken alone is written in the issue when it is taken, under the plan's *Decisions*: `Taken: <what> — <why>`, or `Taken after go: <what> — <why>` once the plan is accepted, with a "go" or without one, so the hand-back tells the choices the maintainer saw at acceptance from those made since. It names the reviewer's option where the developer's pick differs from it (for an untracked task, it goes into the hand-back and the commit body). After acceptance, one that changes the plan is a departure as well.
- After acceptance no sentence of the accepted plan is reworded. Its boxes are ticked as they land, a section's `none` gives way to its first entry, a filed issue's reference takes the place of the `Watch:` line or `Not filed:` entry it files, and an issue closed as not planned has its record rewritten, as above; everything else is added, each when it happens: a departure, which opens with the section or box it amends, `<section | box>: <what changed> — <why>`; a `Taken after go:` line; a `Watch:` line; a `Not filed:` entry. A departure through a one-way door (*Terms*) stops for the maintainer first.

## Reviewer rules

- A fresh agent with no author context, read-only on files: the developer's session shares the tree. Commands that read are allowed, the linter and the formatter in check mode among them. Anything that rewrites the tree or its index is not: a formatter or fixer that writes, a stash, a checkout, any edit. The test suite is the developer's: two coverage runs on one tree share their coverage files. `agents/reviewer.md` (`antigravity/agents/lifecycle-reviewer.md` in Antigravity) and the repository's `review.allow` name the commands. In the plan round the issue is read-only too.
- In the work round the packet is the map; the tree is the territory. Read the whole diff by the command the packet gives and every new file it lists, in full. The base reviewer verifies every claim against them: reads the test the packet says fails without the change, opens the doc it says it updated, checks the ticket box it says landed. A lens reviewer verifies only the claims its own questions rest on.
- In the plan round the plan is the map and the code is the territory. Read the plan in full and every path it names, check each fact the packet says it rests on, and look for what the plan does not name: the rule's other callers, the other transports and write paths, whatever depends on the behaviour it changes.
- In the plan round, ask the plan questions, in this order:
  1. **Scale** — does each scenario say what the user sees at real scale, including while it waits, retries or fails?
  2. **Seams** — does the plan name every entry point the rule must hold at — each transport, route, write path, job — and cover each, or reuse the one function that owns the rule?
  3. **Defaults** — what do absence, a cap, a truncation or an unknown value mean, and is that right for every case they cover?
  4. **State** — where does each piece of state come from, and when is it read or resolved?
  5. **Changes** — who depends on what the plan changes or removes, and is each one named?
  6. **Decisions** — is every one-way door the plan leaves open (*Terms*) asked, with a recommended option, every two-way door it takes written as a `Taken:` line, and none taken silently? Does every issue it files pass the bar (*Developer rules*)?
  7. **Reuse** — does existing code already do part of this, and is there a smaller shape?
- In the work round, the base reviewer asks, in this order:
  1. **Scope** — does the diff do what the accepted plan says, and only that, with every departure recorded under its *Departures*? Drive-by changes are findings even when correct.
  2. **Decisions** — would the maintainer have made each one the packet lists, and each one it omits? Did each one-way door among them (*Terms*) stop for the maintainer first? Does each issue filed since the plan's acceptance pass the bar (*Developer rules*), one the maintainer named aside? One that fails is `Drift`.
  3. **Invariants** — is every invariant the change relies on enforced by a test or a loader check, or only stated in prose? Does each rule the diff adds hold at every sibling — the other entry point, writer, route, transport or reply site?
  4. **Tests** — does each scenario in the plan, and each other new behaviour, have a test that fails without it, the refused, failed, empty and capped paths included, each asserting its true reason? Can every new test fail, with no skip, glob or parametrize that can run empty? Is the database real where it could be? Is each test at the cheapest level that catches the bug, and not repeated at another layer, where each layer mocking the other leaves the join untested? Does it assert the contract, failing on the bug and surviving a rewording? A test over prose guards the absence of the wrong claim or checks the rendered output, and pins wording only where a tool, a skill or a reader keys on it (a marker, a lead, a command) or where it holds two copies in step; a pin that fails on a rewording is converted to the contract it stands for or deleted, never pinned to the new words. Which tests does the change make obsolete, and are they gone in the same diff? For each test the diff deletes, is the behaviour it guarded gone from the code, or guarded by another test?
  5. **Truth** — is every sentence the diff adds, or leaves beside what it changes, true of the code for each reader and state it reaches: copy, messages, help, model-facing text, docs, comments? Comments within the repository's comment budget, present tense, why not what, no tombstones or issue-number changelogs.
  6. **Docs** — the change → doc mapping applied, the CHANGELOG line one claim, user-visible, under the cap, and nothing outside the diff still naming what it removed or renamed.
  7. **Simplicity** — what could go, and does any abstraction the diff touches still earn its shape? Did the diff bolt a special case or a one-off flag onto a flow whose shape should change instead? Does a restructure delete concepts, or only move them?

  Then it asks the code review's *At task time* questions (`codebase_review.md`).
- A lens reviewer asks its lens's *At task time* questions (*Lens reviewers*), in the order each guide lists them, and none of the base reviewer's.
- Every finding cites `path:line` in the form *Return packet* sets, or in the plan round the plan's section, says what breaks or which rule it breaks, and marks its evidence `seen` or `inferred` (*Return packet*). A finding without evidence is a question, and goes under *For the maintainer*.
- Name what was verified clean, so silence is never ambiguous.
- Never fix, rewrite or propose a redesign; the round is a read. Dead code, a stale comment or an unused export is `Cleanup`; a smaller shape for a flow is a `Decision pending`, with the shape named.
- The return is the only output: nothing before it, nothing after it.
- A built-in bug finder, where the assistant has one, may run first; its findings enter the return like any other, with the reviewer's own evidence.

## Where the packets land

The packets sit in each reviewer's task and its result, and nothing of them reaches GitHub, before the maintainer's approval or after: the rounds are the team's own process. The plan is not a packet: it lives in the issue, where the developer writes it and the maintainer accepts it, and a plan-round finding reaches GitHub only as the change it made to the plan, with the round's mark (*The plan round*, step 4) until `accepted <date>` replaces it. At *Complete*, a feature branch's PR body follows the repository's PR template, written for a reader who never saw the round: no packet field or finding id in it. What that reader needs, such as a decision, a deviation or a follow-up, goes into the PR body or an issue in their words. On the integration branch the close-out comment may quote the brief's *What changed* bullets.
