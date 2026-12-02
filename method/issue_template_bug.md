---
name: Bug report
about: Defect or regression — behavior differs from what is documented or expected
labels: ["type/bug"]
---

<!-- The lifecycle kit reads this where a repository has none; a repository may
     copy it to .github/ISSUE_TEMPLATE/bug.md. An issue takes the label AGENTS.md
     names, which a copy puts in place of type/bug. Keep prose tight. Note for agents:
     non-interactive `gh issue create --body` bypasses this template — read this
     file and reproduce its structure.
     Written in two stages. At capture: what was observed, Goal through Related,
     each section filled or reading `none`, and Root cause, the one section a
     capture may leave out, when it is already known. Replace each `<…>` with
     your own words, and of `a | b` keep one. At Clarify, whoever picks the issue
     up confirms the root cause or keeps it a hypothesis, adds the Plan, and keeps
     it true until the issue closes. -->

## Goal

One sentence: what does "fixed" look like?

## Context

**Impact:** <who is affected>, <how often>; <blocks | hinders | annoys>

State of the **system**, not of the work — work state lives on the project board
where the repository keeps one, otherwise in the issue's state and its plan.
Version where it happens, environment, when it started.

## Reproduction

Numbered steps from a clean state. Exact commands and inputs.

1. …
2. …

## Expected vs actual

- **Expected:** …
- **Actual:** … (paste the relevant log lines or output, trimmed)

## Related

Issues, ADRs, PRs, external docs. | none

## Root cause

<!-- Left out at capture unless already known. At Clarify it is confirmed, or
     kept a hypothesis until the plan's evidence lands. -->

**Hypothesis:** <the evidence that would confirm it> | **Confirmed YYYY-MM-DD:** <the evidence, as coordinates>

Name the file (`path/to/file.py`), the invariant that breaks, and why.

## Plan

<!-- Written at Clarify, from the code as it stands then; left as it is at capture. -->

**Status:** proposed | accepted YYYY-MM-DD

### Simplicity

- Exists: <what the system already has that does this or nearly does, found by searching>
- Simpler: <a smaller change to what exists, or nothing at all, and why it does not do>
- Merges and goes: <what this merges with, and what goes because of it, with what depends on that> | none
- Case: <the real case each new piece answers: a need someone has or a failure that happened>

### Behaviour

- WHEN <the reproduction> THEN <the expected result> — fails today
- WHEN <a neighbouring case the fix must keep> THEN <what it does today>
- Changes: <existing behaviour the fix changes, and what depends on it> | none

**Seams:** <every entry point with the same defect, or the one function that owns the rule> | one surface

### Technical details

A task-list checkbox per file path or step. The marker carries the change type:
`[NEW]`, `[MODIFY]`, `[DELETE]`, or `[STEP]` for a step with no file (evidence to
gather, a setting, a run, a step at *Complete*). The checkbox carries progress
(GitHub renders it as a progress bar on the issue list — never edit prose to
track progress).

- [ ] `[MODIFY]` `path/to/file.py` — what changes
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

The test that reproduces the bug and fails before the fix, the neighbours' tests,
and the observable behaviour that flips; a command only beyond the gate.

### Departures

Where the work left the accepted plan, each written when it happens, as
[task.md § The plan](https://github.com/orwir/lifecycle-kit/blob/main/method/task.md#the-plan)
sets them. | none

- <the section or box it amends>: <what changed> — <why>
