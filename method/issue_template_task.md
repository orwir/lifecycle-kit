---
name: Task
about: Feature, refactor, docs, or infra work
---

<!-- The lifecycle kit reads this where a repository has none; a repository may
     copy it to .github/ISSUE_TEMPLATE/task.md. Apply the label AGENTS.md names by
     hand (task covers feature, refactor, docs, infra — no single auto-label fits).
     Note for agents: non-interactive `gh issue create --body` bypasses this
     template — read this file and reproduce its structure.
     Written in two stages. At capture: Goal, Context and Related, each filled or
     reading `none`, and nothing about how. Replace each `<…>` with your own
     words, and of `a | b` keep one. At Clarify, whoever picks the issue up adds
     the Plan, from the code as it stands then, and keeps it true until the issue
     closes. -->

## Goal

One or two sentences: the outcome, not the steps.

## Context

State of the **system**, not of the work — work state lives on the project board
where the repository keeps one, otherwise in the issue's state and its plan.
Why now, constraints, links to prior discussion or ADRs.

## Related

Issues, ADRs, PRs, external docs. | none

## Plan

<!-- Written at Clarify, from the code as it stands then; left as it is at capture. -->

**Status:** proposed | accepted YYYY-MM-DD

### Simplicity

- Exists: <what the system already has that does this or nearly does, found by searching>
- Simpler: <a smaller change to what exists, or nothing at all, and why it does not do>
- Merges and goes: <what this merges with, and what goes because of it, with what depends on that> | none
- Case: <the real case each new piece answers: a need someone has or a failure that happened>

### Behaviour

One scenario per line, from the side of whoever uses it, failure paths included:

- WHEN <situation> THEN <what they see or get, and for how long>
- Changes: <existing behaviour that changes, and what depends on it> | none

**Seams:** <every entry point the rule must hold at> | one surface

### Technical details

A task-list checkbox per file path or step. The marker carries the change type:
`[NEW]`, `[MODIFY]`, `[DELETE]`, or `[STEP]` for a step with no file (evidence to
gather, a setting, a run, a step at *Complete*). The checkbox carries progress
(GitHub renders it as a progress bar on the issue list — never edit prose to
track progress).

- [ ] `[NEW]` `packages/foo/bar.py` — what it does
- [ ] `[MODIFY]` `apps/api/handler.py` — what changes
- [ ] `[DELETE]` `packages/foo/legacy.py` — why it can go
- [ ] `[STEP]` <the step> — why

### Decisions

D-rows for the maintainer and `Taken:` lines for the choices made without them, as
the lifecycle kit's [task.md § Doors](https://github.com/orwir/lifecycle-kit/blob/main/method/task.md#doors) sets them;
`Watch:` lines and a kit gap GitHub refused, as its
[§ Acting on a return](https://github.com/orwir/lifecycle-kit/blob/main/method/task.md#acting-on-a-return) does.

- **D1.** (<part> | none) <question> (A) <option> · (B) <option> — recommended A | picked A: <why>
- Taken: <what> — <why>
- Taken after go: <what> — <why>
- Watch: <the risk> — <its trigger>
- Kit gap, not filed: <what the task met in one of the kit's guides, in the kit's words, naming nothing of this repository>

### Verification

How "done" is proven: a test per scenario that fails without the change, and the
behaviour to observe; a command only beyond the gate.

### Departures

Where the work left the accepted plan, each written when it happens, as
[task.md § The plan](https://github.com/orwir/lifecycle-kit/blob/main/method/task.md#the-plan)
sets them. | none

- <the section or box it amends>: <what changed> — <why>
