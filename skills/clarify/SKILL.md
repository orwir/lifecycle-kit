---
name: clarify
description: Run the plan round at Clarify for an issue (the method's task_review.md) — the plan in the issue, the plan packet, the reviewer, the Clarify brief
argument-hint: "<issue number>"
---

Task: $ARGUMENTS — the issue number given with the invocation (where nothing substitutes `$ARGUMENTS`, the number the maintainer named). A task with no issue has no plan and skips this round; the review skill runs its work round untracked.

You are the developer and you run the whole round here, before any code. The maintainer reads only the brief at the end, so print nothing but the one line in § 3.

## 0. Before anything

1. `lifecycle` is the kit's command: on PATH when the kit's plugin is enabled (Claude Code or Antigravity), otherwise `bin/lifecycle` (`bin/lifecycle.cmd` on Windows) in a checkout of the kit.
2. Where the settings name a board (`lifecycle config`), `lifecycle board <N> "In Progress"`.
3. `lifecycle doctor --json`:
   - a finding whose fix is `upgrade`, with no task's edits in the tree: run the upgrade skill now, alone; it lands by its own *Complete*, and this round starts after it;
   - the same, with an accepted plan's edits in the tree: the upgrade waits until this task lands;
   - a `block` whose fix is `adopt` or `update-kit`, or a failure of the command: stop and tell the maintainer what it printed;
   - a `note` whose fix is `tidy`: run `lifecycle tidy`, which fast-forwards the primary checkout's integration branch to origin's, and never its `--remove`, which is the maintainer's word; a refusal it prints (exit 1) is no failure of the command; where this session is in the primary checkout, read AGENTS.md again;
   - anything else: carry on.
4. `lifecycle config` prints the settings. Below, *§* is a section of the kit's `task_review.md`.
5. Of the sections of `task_review.md` this round reads, print those this session does not hold yet: `lifecycle method task_review.md Terms "When it runs" "The plan round" "Plan packet" "Plan return" "Return packet" "Clarify brief" "Brief rules" "Developer rules" "Plan questions" "Where the packets land"`, never the guide whole. The plan's sections are the repository's issue templates (`.github/ISSUE_TEMPLATE/`). Read `AGENTS.md` § Task workflow too, and do any step it adds to this round (a drawing, an evidence source) where it says.

## 1. Write the plan into the issue — gather, don't recall

1. **The ticket.** `gh issue view <N>` and the code the change touches: every path, caller and entry point it meets. A *Plan* already in the issue, whose state `lifecycle plan <N>` prints, is where this session continues:
   - `proposed`, unmarked: check it against the code and ask it the plan questions (§ The plan round, step 1), then run its round;
   - `proposed, plan round …` (§ The plan round, step 4): the round ran; render the Clarify brief (§ 5) from the mark and the plan;
   - `accepted`: *Clarify* is over, and the work continues from its ticked boxes and the tree.
2. **The root cause.** A bug's root cause is a hypothesis until real data confirms it, from the evidence sources AGENTS.md § Task workflow names (logs, the database, a live probe). The issue's *Root cause* opens with its status, as the bug template's slot gives it: `**Confirmed <YYYY-MM-DD>:**` with the evidence as coordinates, or, where the data does not confirm it, `**Hypothesis:**` with the evidence that would, which the plan's first box, a `[STEP]`, takes; where how to get that evidence is a one-way door (§ Terms), a D-row asks. When that box lands, the lead becomes `**Confirmed <YYYY-MM-DD>:**` with what it found; evidence that refutes the hypothesis leaves the lead as it is, and a departure says what replaced it.
3. **The plan.** The template's `## Plan`, with `**Status:** proposed`, as the body's last section. An issue in an older shape gets its plan now: its technical details, options and verification move in, checked against the code.
   - A WHEN … THEN line per scenario, failure paths included; *Seams*; a box per path, and a `[STEP]` box per step with no file, one at *Complete* among them; a D-row per one-way door the ticket leaves open and a `Taken:` line per two-way choice you make (§ Terms, § Developer rules); *Verification*; *Departures* `none`.
   - Every D-row names the part it touches in its slot, `(<part> | none)`: one AGENTS.md § Task workflow names, your own words where it names none, or `none` for a docs or process choice.
   - *Verification* names a test per WHEN line; a scenario no test can score names how it is scored, or says `not covered: <why>`. That each test fails without the change is the work round's to prove.
   - Coordinates, never payload: an attack is described by its shape and where the evidence sits. No live person is named: invent a name of the same shape, or give a count.
   - Then ask the plan the plan questions (§ Plan questions), as § The plan round, step 1 says, and write each answer where the plan holds it.
4. **Write it.** The plan section to a file in a scratch folder outside the tree, then `lifecycle plan <N> write <file>`, which keeps the body above the plan and the status as they stand. Where steps 2 or 3 write above the plan, the whole body, from `gh issue view <N> --json body -q .body` read fresh, goes by `write --body <file>`. Every later change to the plan goes by `lifecycle plan` too.
5. **The drawing.** Where AGENTS.md § Task workflow names drawn surfaces and the change touches one, draw it now, as part of the plan, by `design_workflow.md`. Each open decision is a D-row, and the brief's *You see* links the drawing. The reviewer cannot see it, so the packet states its region and decisions in words.

## 2. Render the plan packet

By § Plan packet's shape and rules, line for line.

## 3. Launch the reviewer

Launch one reviewer with the plan packet as its whole task, by the review skill's § 2 (`skills/review/SKILL.md` in the folder `lifecycle where` prints), and print its one line. Edit nothing until the return arrives (§ Terms, *Launch*).

## 4. Act on the return

By § The plan round, step 4:

- first check each finding's evidence, by § Developer rules: one whose locations do not show what its evidence says they show, or an `inferred` or unmarked one you cannot prove, is disputed on evidence;
- fold every `Real bug` and `Drift` that holds into the plan, which stays `proposed`; an exploitable one goes in with no location or detail;
- every `Decision pending`, and every *For the maintainer* question you cannot settle, goes by its door (§ Terms): a one-way one becomes a D-row with its recommended option; a two-way one is taken, at the reviewer's recommendation or at your own pick with the reviewer's option named, and written as a `Taken:` line (§ Developer rules); a question with no option goes the same way, your answer as its recommendation;
- a finding you dispute becomes a D-row naming its kind (§ Brief rules): the reviewer's position as A, yours as B;
- a follow-up the return asks for goes by the bar (§ Developer rules): one that passes is filed, a gap in a kit guide by `lifecycle gap` and any other as a capture labelled as the repository's `AGENTS.md` says, with `lifecycle board <new> Backlog` where the settings name a board, and the brief carries it; one that does not goes as § Developer rules sends it;
- a `split`: file the part split off as a capture, the template's sections above the plan, labelled as the repository's `AGENTS.md` says, and, where the settings name a board, `lifecycle board <new> Backlog`; narrow this plan to what it keeps, and name `<new>` on the write below;
- write the plan back with the round's mark in the same write: `lifecycle plan <N> write <file> --required "<the return's Required: line>"`, an `--outcome <id>=<folded | D<n>:<evidence | scope>>` per required finding, and `--also`, `--split <new>` and `--guard` (its `--help`) for the rest of the round;
- one plan round per plan: what stays disputed goes to the maintainer, never to a second pass.

## 5. The Clarify brief

Render it by § Clarify brief's template and § Brief rules:

1. The first line links the issue, from `gh issue view <N> --json url -q .url`, names the task in a few plain words, and ends in the status (§ Brief rules): how many D-rows, or `ready`. The goal is today against after, `Today <…>. After this, <…>.`, from the issue's *Context* and *Goal*; *Under it* ends with the number of files the plan's boxes change.
2. *Taken alone*, by § Brief rules: the plan's `Taken:` lines that might draw the maintainer's attention, and every follow-up filed, its title and link by `gh issue view <M> --json title,url`. A gap in a kit guide is named as `lifecycle gap` printed it, its title and link read with `--repo` on the repository it landed in, each `Not filed:` entry in the plan is carried with its title and why, and each `Watch:` line with its risk and its trigger (§ Developer rules).
3. *Reviewed* is the line `lifecycle plan <N>` prints from the round's mark.
4. *For you* is the last block, and nothing follows it. Before it is printed, ask the brief § Brief rules' two questions.

## 6. On "go"

1. First one `write` of all the answers and vetoes change, each vetoed `Taken:` line giving way to the maintainer's pick, from the plan as the issue holds it (§ 4's file, else the body read fresh, by `--body`); then each answer, `lifecycle plan <N> answer D<n> <letter> <why>`. A `Watch:` line the maintainer names is filed now, the way an issue past the bar is filed (§ 4), and `lifecycle plan <N> filed <reference> <words of the line>` puts it in the line's place; the reply at "go" names each issue filed, with its link, and each line left unfiled, with why.
2. `lifecycle plan <N> accept`, which writes each D-row left unanswered as picked at "go" and dates the plan, and only then write code.
3. A correction to the drawing before "go" is a redraw and a brief rendered again, not a new round.
4. "go" opens implementation, never landing: *Complete* waits for its own go-ahead. From here the plan changes only as § Developer rules says: a choice taken alone by `lifecycle plan <N> add taken-after-go`, a change to the plan by `add departure`.
