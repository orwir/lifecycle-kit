---
name: review
description: Review the task done in this session — the work round by one reviewer where the diff is risky, then the hand-back brief (the method's task.md)
argument-hint: "[issue or PR number; empty for a task with no issue]"
---

Task: $ARGUMENTS — an issue number, a PR number, or empty for a task with no issue (where nothing substitutes `$ARGUMENTS`, what the maintainer named).

You are the developer. The maintainer reads only the brief, so print nothing else but the one line at step 4.

1. **Before anything.** Read `method/task.md` whole, in the folder `lifecycle where` prints, unless this session holds it (`lifecycle` is on PATH where the kit's plugin is enabled, else `bin/lifecycle` in a checkout of the kit). `lifecycle config` gives the gate (`task.md` § The flow). Read `AGENTS.md` § Task workflow, and do any step it adds before the hand-back.
2. **The task.** A number is a PR where `gh pr view <N> --json number,headRefName,closingIssuesReferences` succeeds: its issue is the one it closes, and one closing none or several asks the maintainer which issue holds the plan; a `headRefName` other than `git branch --show-current` stops for the maintainer. Otherwise the number is the issue. Its plan must read `accepted`; a `proposed` one stops for the maintainer; an issue with no plan, one obvious change, skips the round and goes to step 5.
3. **Coordinates.** `lifecycle base` prints `<base>`, where HEAD forked from the integration branch; a failure stops for the maintainer. Then `git status --short`, `git diff --shortstat <base>`, and each untracked new file `git ls-files --others --exclude-standard` lists, with its lines. Tick each landed box in the issue, written as `task.md` § The plan says. The gate runs if it has not since the last edit; a red gate is fixed first.
4. **The round,** where `task.md` § The work round finds the diff risky, or cannot place it: the hand-off packet by its shape, and one reviewer launched with it as its whole task, by the first route `task.md` § Reviewers names that this assistant offers (in Claude Code, `Agent` with `subagent_type: "lifecycle:reviewer"`). Print one line: the reviewer launched, and that the brief follows. Edit nothing until its return, then act on it by `task.md` § Acting on a return, each `Taken after go:` line and departure added to the plan as `task.md` § The plan says. The gate runs again after the last edit, and a red gate is fixed before the brief.
5. **The hand-back,** by `task.md` § The brief: *Under it*'s size from step 3's counts, taken again after the last edit; *For you* names each `[STEP]` box left for *Complete*.
