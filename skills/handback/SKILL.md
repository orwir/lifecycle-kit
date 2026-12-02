---
name: handback
description: Render the hand-back brief of the work round for the task done in this session (the method's task_review.md) — the one thing the maintainer reads
argument-hint: "[issue or PR number; empty for an untracked task]"
---

Task: $ARGUMENTS — an issue number, a PR number, or empty for an untracked task (where nothing substitutes `$ARGUMENTS`, what the maintainer named). A PR number is told from an issue, and its issue found, as the review skill's § 0 step 6 says (`skills/review/SKILL.md` in the folder `lifecycle where` prints); below, `<issue>` is the issue that holds the plan.

Of the sections of the kit's `task_review.md` this brief reads, print those this session does not hold yet: `lifecycle method task_review.md Terms "Hand-back brief" "Brief rules" "Developer rules"`, never the guide whole (`lifecycle` is on PATH when the kit's plugin is enabled, otherwise `bin/lifecycle` or `bin/lifecycle.cmd` in a checkout of the kit). This renders the work round's brief; the plan round's is the clarify skill's. You are the developer; the reader is the maintainer. The review skill ends with this render; run it on its own to render again after a correction or an answer.

## Gather, don't recall

1. **Coordinates.** `git status --short`, `git branch --show-current`; the flow and, on a branch or PR, `gh pr view --json number,url,baseRefName,state`, an `OPEN` PR being the flow's. The issue's link by `gh issue view <issue> --json url -q .url`.
2. **What changed** is the tree after the round's fixes, not the hand-off's summary; *You see* links each drawing the task closed. *Size*: `lifecycle base` prints `<base>`; `git diff --shortstat <base>` gives the changed files and lines, a staged new file among them, and each path `git ls-files --others --exclude-standard` prints, every untracked file one by one, adds one file and its lines.
3. **Decisions pending,** numbered D1, D2, …, by § Terms and § Brief rules; none the maintainer already answered at this hand-back, a made answer or veto showing only in *What changed*.
4. **Taken alone,** by § Brief rules: the plan's `Taken after go:` lines — in a plan with none, accepted before that lead, the `Taken:` lines this session wrote since its acceptance — and the hand-off's *Decisions taken alone*, spend aside; each follow-up's title and link by `gh issue view <new> --json title,url`, with `--repo <the repository it landed in>` for a gap filed by `lifecycle gap`; every `Not filed:` entry and `Watch:` line in the plan.
5. **Spent:** from the hand-off's *Decisions taken alone*.
6. **The gate** is `gate.commands`, else AGENTS.md § Commands' lint and tests. If the tree changed after its last run in this session, run it now; a red gate goes back to the review skill's § 3, and no brief is rendered on it. *Verified* takes how many tests fail without the change from the hand-off's *Verification*.
7. **Reviewed** is the line `lifecycle tally` prints from a `--return "<lens>: <its Required: line>"` per return, a second pass's under its lens again, and an `--outcome <lens>:<id>=<fixed | D<n>:<evidence | scope> | private:<channel and link> | same:<lens>:<id>>` per required finding, `same:` for a defect another return reports; `--help` names its flags for the rest of the round.
8. **For you** names, among the non-routine *Complete* steps, each `[STEP]` box the reconciliation left `at Complete`.

## Output

The brief alone, by § Hand-back brief and § Brief rules: where the message must end on a question, that question is *For you*'s go-ahead.
