---
name: clarify
description: Clarify a task before any code — its plan written into the issue, the plan round run by one reviewer, the Clarify brief (the method's task.md)
argument-hint: "[issue number; empty for a task with no issue]"
---

Task: $ARGUMENTS — the issue number, or empty for a task with no issue (where nothing substitutes `$ARGUMENTS`, what the maintainer named).

You are the developer. The maintainer reads only the brief, so print nothing else but the one line at step 4.

1. **Before anything.** Read `method/task.md` whole, in the folder `lifecycle where` prints (`lifecycle` is on PATH where the kit's plugin is enabled, else `bin/lifecycle` or `bin/lifecycle.cmd` on Windows in a checkout of the kit). `lifecycle doctor`: a failure stops for the maintainer with what it printed; a `tidy` note runs `lifecycle tidy`, never its `--remove`. `lifecycle config` prints the settings; for an issue, where `[board]` names a board, `lifecycle board <N> "In Progress"`. Read `AGENTS.md` § Task workflow, and do any step it adds here where it says.
2. **The ticket:** `gh issue view <N>`, and its comments by `gh issue view <N> --comments`, or with no issue the maintainer's words, and the code the change touches. A plan already in the issue is where this continues: `accepted` means Clarify is over, and the work goes on from the task's branch, found by `task.md` § The flow; `proposed` is checked against the code and its round run.
3. **The plan,** by `task.md` § The plan, as the issue body's `## Plan` and `## Implementation`, its last two sections, the title and the ticket brought to it. With no issue, the plan stays in a file outside the tree and goes into the packet.
4. **The round:** the plan packet by `task.md` § The plan round, and one reviewer launched with it as its whole task, by the first route `task.md` § Reviewers names that this assistant offers (in Claude Code, `Agent` with `subagent_type: "lifecycle:reviewer"`; in Antigravity, `invoke_subagent` with `TypeName: "lifecycle-reviewer"`, `Workspace: "inherit"`, or `TypeName: "self"` with `antigravity/agents/lifecycle-reviewer.md` in the folder `lifecycle where` prints, without frontmatter, when not listed). Print one line: the reviewer launched, and that the brief follows. Edit nothing until its return.
5. **Act** on the return by `task.md` § Acting on a return. An issue filed in this repository takes the label `AGENTS.md` names and, where there is a board, `lifecycle board <new> Backlog`; a kit gap filed on the kit from another repository takes neither.
6. **The brief,** by `task.md` § The brief, the issue's link from `gh issue view <N> --json url -q .url`.
7. **On "go":** in one edit, each answer written into its D-row, each D-row left open as picked at its recommendation, each veto in place of its `Taken:` line, and `**Status:** accepted <date>`; then the task's branch, found or cut by `task.md` § The flow, and code. An issue the maintainer named from a `Watch:` line is filed now, as step 5 files one, its reference in the line's place.
