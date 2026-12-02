---
name: complete
description: Land a task on the maintainer's explicit go-ahead ("lgtm", "complete the task") — a commit always; the push, CI, the issue, the board and the branch where the repository has each
argument-hint: "[issue number; empty for a task with no issue]"
---

Task: $ARGUMENTS — the issue number, or empty for a task with no issue (where nothing substitutes `$ARGUMENTS`, what the maintainer named); a PR number is told from an issue as the review skill's step 2 says.

This runs only on the maintainer's explicit go-ahead to land this task, in their own latest message: "lgtm", "complete the task" or the like. "go" or "implement" authorize code, never landing; "ship it" is asked about; an earlier approval covers only what it named. With the go-ahead, the steps run as one batch. `lifecycle config` gives the integration branch, the gate and any board; `AGENTS.md` § Task workflow may add or replace a step.

1. **Before it lands.** Each answer to the hand-back is made in the tree and added to the plan; a veto, or a pick bigger than its option's stated size, renders the hand-back again and waits for a new go-ahead. The gate passes after the last edit, or the batch stops. Files in `git status --short` that are not this task's are left out and reported. Each `Watch:` line the maintainer named is filed as an issue, labelled as `AGENTS.md` says, with `lifecycle board <new> Backlog` where there is a board; one that is a kit gap, from another repository, is filed on the kit by `task.md` § Acting on a return, with neither.
2. **Commit** the task's files, staged by name: one Conventional Commit by `task.md` § Landing, its message in a file outside the tree, passed with `-F`. A failing hook is fixed at its cause, never skipped with `--no-verify`; a fix that changed a file runs the gate again.
3. **Land,** where the repository has a remote:
   - on the integration branch, or a worktree branch that lands on it: `git push origin HEAD:<integration>`; a refusal is `git fetch origin`, a rebase onto `origin/<integration>` and the gate, then the push again only on green. Then `lifecycle ci <the pushed commit> --ref <integration>`.
   - on a `hotfix/<name>` branch: `git push -u origin <branch>` and `lifecycle ci <the pushed commit> --ref <branch>`; the release lands it, and steps 4 and 5 wait for it.
   - on a feature branch: `git push -u origin <branch>`; its open PR, or `gh pr create --base <integration> --body-file <file>` from the repository's PR template, or a plain body where it has none; `lifecycle ci --pr <PR>`; on green, `lifecycle merge <PR>`, which squash-merges and deletes the branch where nothing on it is lost.

   CI reading `passed`, `no CI`, `no PR CI` or `superseded` goes on, and so does `missing` on a push, a `paths` filter skipping it most often; `failed`, a PR's `missing` or a merge refused holds the task, a PR left open. A read that ended unread (`running`, `waiting`, a `lifecycle:` error, no line) runs again, and still unread stops the batch. Red CI on a push reopens an issue its `Closes` closed, with a comment naming the failed jobs, and moves the card back to In Progress. A conflict stops with nothing pushed.
4. **Close.** A `Closes #<N>` closes the issue only on the default branch; elsewhere, `gh issue close <N>`. A comment quotes at most the hand-back's *What changed*. Each `[STEP]` box left for *Complete* runs now and is ticked; one that fails reopens the issue with a comment and moves the card back to In Progress.
5. **Board and checkout:** `lifecycle board <N> Done` where there is a board; `lifecycle tidy`, which fast-forwards the primary checkout's integration branch. Its `--remove` is the maintainer's word alone.
6. **Report** a line per step with its coordinates — the issues filed, the commit, the push, the PR and merge, CI, the issue, the board, tidy — each step skipped with why, and each line a hook printed at the commit or the push saying a check did not run.
