---
name: review
description: Run the work round for the task done in this session (the method's task_review.md) — hand-off packet against the accepted plan, a reviewer per lens, fixes, hand-back brief
argument-hint: "[issue or PR number; empty for an untracked task]"
---

Task: $ARGUMENTS — an issue number, a PR number, or empty for a task with no issue (where nothing substitutes `$ARGUMENTS`, what the maintainer named). An untracked micro-task skips the round, and the handback skill renders its brief.

You are the developer and you run the whole round here. The maintainer reads only the brief at the end, so print nothing but the one line in § 2.

## 0. Before anything

1. `lifecycle` is the kit's command: on PATH when the kit's plugin is enabled (Claude Code or Antigravity), otherwise `bin/lifecycle` (`bin/lifecycle.cmd` on Windows) in a checkout of the kit.
2. `lifecycle doctor --json`:
   - a finding whose fix is `upgrade` waits: the task's edits are in the tree, and the round needs nothing a port brings; the session start carries it to the next task;
   - a `block` whose fix is `adopt` or `update-kit`, or a failure of the command: stop and tell the maintainer what it printed;
   - a `note` whose fix is `tidy`: run `lifecycle tidy`, which fast-forwards the primary checkout's integration branch to origin's, and never its `--remove`, which is the maintainer's word; a refusal it prints (exit 1) is no failure of the command; where this session is in the primary checkout, read AGENTS.md again, and the gate counts the fast-forward as an edit (§ 1 step 6);
   - anything else: carry on.
3. `lifecycle config` prints the settings. Below, *§* is a section of the kit's `task_review.md`.
4. **The gate** is `gate.commands`, in order; with none, the lint and test commands AGENTS.md § Commands gives; with neither, the gate is `not run`, and the brief says so.
5. Of the sections of `task_review.md` this round reads, print those this session does not hold yet: `lifecycle method task_review.md Terms "When it runs" "The work round" "Hand-off packet" "Return packet" "Brief rules" "Developer rules" "Where the packets land"`, never the guide whole. Read `AGENTS.md` § Task workflow too, and do any step it adds before the hand-back (a design close, a sync check) where it says.
6. **The task.** An empty argument is an untracked task. A number is told by `gh pr view <N> --json number,headRefName,closingIssuesReferences`, which succeeds only for a PR:
   - it fails: `<N>` is an issue, `<issue>`;
   - a PR closing exactly one issue: `<PR>` is the number and `<issue>` the issue it closes;
   - a PR closing none or several: ask the maintainer which issue holds the plan; review it untracked only on their word;
   - a PR whose `headRefName` is not `git branch --show-current`: stop and tell the maintainer.

## 1. Render the hand-off packet — gather, don't recall

1. **Coordinates.** `lifecycle base` prints `<base>`, the full SHA of the commit the task's work is measured from: where HEAD forked from the integration branch. Where it fails, stop and tell the maintainer what it printed. Then `git status --short` and `git diff --stat <base>`. On a branch with no `<PR>` from § 0, `gh pr view --json number,state,baseRefName`: an `OPEN` one is `<PR>`. The flow and its diff command are § Hand-off packet's: the integration branch (`branches.integration`), a branch, or `<PR>` checked out here. List every new file by path.
2. **Lenses:** none are chosen here. § 2 reads them after the last edit, since a fix for a red gate (step 6) can touch a lens's path.
3. **The plan.** `gh issue view <issue>`, the tree held to its `## Plan`:
   - accepted (`**Status:** accepted <date>`): carry on;
   - still `proposed`: never accepted; stop and tell the maintainer before rendering anything;
   - no `## Plan`, an issue filed before the plan round: *Reconciliation* takes the ticket's technical-details boxes, each landed, dropped or added beyond the ticket, any deviation from its mechanism named as one; *Departures* and *Scenarios* read `none: no plan`;
   - untracked: one line of intent first; *Reconciliation*, *Departures* and *Scenarios* read `none: untracked`.
4. **Reconciliation.** One line per box of the plan, `landed`, `at Complete` for a `[STEP]` box whose step runs at *Complete*, or `dropped: <why>`, and an `added beyond the plan: <why>` line per path the tree changed outside them. Tick every landed box still open, `lifecycle plan <issue> tick <path or words>…`, and where a bug's evidence `[STEP]` box is among them and confirms its hypothesis, `lifecycle plan <issue> confirm <what it found>` (the clarify skill's § 1 step 2, `skills/clarify/SKILL.md` in the folder `lifecycle where` prints).
5. **Scenarios.** One line per WHEN line of the plan's *Behaviour*: the test that fails without the change, or `not covered: <why>`, a scenario no test can score naming how it is scored. The same ids go on *Verification*. "Fails without" is proven on a worktree of the base, never by `git stash`:
   1. `git worktree add --detach <scratch folder>/<dir> <base>`, `<base>` from step 1, with the new or changed test files copied in;
   2. run those tests there by `gate.targeted`, `{root}` the worktree and `{tests}` the tests in the form it takes; with none, by the targeted run AGENTS.md § Commands gives, pointed at the worktree; with neither, the scenario reads `not covered: no targeted run`;
   3. check the run loaded the code under test from the worktree: one that loaded this tree is run again from the worktree, or reads `not covered: the targeted run loaded this tree`; a run that collected no tests reads `not covered: the targeted run collected none`;
   4. `git worktree remove --force <worktree>`.
6. **The gate.** If it did not run in this session after the last edit, run it now; a red gate is fixed before the packet, since the round runs on a green one (§ When it runs). Report the numbers; what still could not run goes under `NOT RUN`, with its reason.

The rest of the packet follows § Hand-off packet's shape and rules: *Where to look* takes the hunks you are least sure of, and *Docs* ends with what AGENTS.md's added steps produced, or `none`.

## 2. Launch the reviewers

In the work round, `lifecycle lenses <base>`, run now, after the last edit, names the lenses: `base`, and each lens one of whose `paths` the diff from the base touches. An upgrade's port into `AGENTS.md` or `CONTRIBUTING.md` takes the base lens only. Where it fails, stop and tell the maintainer what it printed.

One reviewer per lens, all at once, in the background, each with the packet carrying its lens on the `Lens:` line as its whole task; the reviewer definition carries the rules. Each runs at its role's level (§ Terms, *Launch*): in Claude Code, `effort: "xhigh"` for the plan reviewer and a claim check and `"high"` for a work reviewer, unless `CLAUDE_CODE_EFFORT_LEVEL` is set, which runs every launch at its own level; in Antigravity, the session's, as `antigravity/agents/lifecycle-reviewer.md` says. The first of these the agent can do:

1. **The kit's reviewer agent:** in Claude Code, one `Agent` call per lens in one message, `subagent_type: "lifecycle:reviewer"`, `run_in_background: true` and its level; in Antigravity, one `invoke_subagent` call per lens in one turn, `TypeName: "lifecycle-reviewer"`, `Workspace: "inherit"` (never `"branch"` or `"share"`, so it reads the uncommitted tree), then end the turn to wait for the reactive wakeup. The kit's hook holds it to commands that read.
2. **A general-purpose subagent** per lens at its level, whose task is the definition — in Antigravity, `antigravity/agents/lifecycle-reviewer.md`, otherwise `agents/reviewer.md`, in the folder `lifecycle where` prints, without its front matter — above the packet (in Antigravity, `TypeName: "self"`, `Workspace: "inherit"`, since built-in `research` has no network for `gh`). Use it where the first is not listed: a plugin installed in this session is not always picked up at once. No guard fires for it: the brief marks that lens `(read-only guard off)`, and the plan round's mark `(no guard)`.
3. **A fresh session per lens the maintainer opens:** the definition and that lens's packet in one file in a scratch folder outside the tree, which the maintainer pastes into a new session, pasting the return back. The request names its level to open that session at where the assistant maps one, and otherwise says the session's own level applies. The brief marks that lens `(pasted)`.

The clarify skill launches its one plan reviewer by this list too.

Print one line: the reviewers launched, by lens, and that the brief follows; for pasted sessions, the request to paste each file, with its path. Edit nothing until every return arrives (§ Terms, *Launch*).

## 3. Act on the returns

By § The work round, step 3, and § Return packet's table, each finding's evidence checked first (§ Developer rules):

- the plan's records go by `lifecycle plan <issue>`: a two-way choice by `add taken-after-go <what — why>`, a fix that leaves the accepted plan by `add departure <section or box>: <what changed> — <why>`, a `Drift-prone` finding's `Watch:` line by `add watch`, an unfiled gap by `add not-filed --body-file`;
- a follow-up past the bar (§ Developer rules) is filed first, labelled as the repository's `AGENTS.md` says, with `lifecycle board <new> Backlog` where the settings name a board, and the brief's row carries its number, title and link;
- a `Real bug`'s second pass goes to the same reviewer: in Claude Code, `SendMessage` to the subagent; in Antigravity, `send_message` to the idle subagent's `conversationId`; for a pasted session, a second file the maintainer pastes into the same session;
- the gate runs again after the last edit; a red gate is fixed before the hand-back.

## 4. Hand back

Render the brief by the handback skill. The packets stay in the reviewer calls' prompts and results.
