---
name: Task
about: Feature, refactor, docs, or infra work
---

<!-- Installs to .github/ISSUE_TEMPLATE/task.md. Apply the type/ label by hand
     (task covers feature, refactor, docs, infra — no single auto-label fits).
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

### Behaviour

One scenario per line, from the side of whoever uses it, failure paths included:

- WHEN <situation> THEN <what they see or get, and for how long>
- Changes: <existing behaviour that changes, and what depends on it> | none
- Removes: <existing behaviour that goes, and what depends on it> | none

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
the lifecycle kit's [task_review.md § Terms](https://github.com/orwir/lifecycle-kit/blob/main/method/task_review.md#terms)
and [task_review.md § Developer rules](https://github.com/orwir/lifecycle-kit/blob/main/method/task_review.md#developer-rules)
set them.

- **D1.** (<part> | none) <question> (A) <option> · (B) <option> — recommended A | picked A: <why>
- Taken: <what> — <why>
- Taken after go: <what> — <why>

### Verification

How "done" is proven: a test per scenario that fails without the change, and the
behaviour to observe; a command only beyond the gate the repository's `AGENTS.md`
holds.

### Departures

Where the work left the accepted plan, each written when it happens, as
[task_review.md § Developer rules](https://github.com/orwir/lifecycle-kit/blob/main/method/task_review.md#developer-rules)
sets them. | none

- <the section or box it amends>: <what changed> — <why>
