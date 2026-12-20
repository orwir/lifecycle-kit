---
name: complete
description: Land a task on the maintainer's explicit go-ahead ("lgtm", "complete the task") — a commit always; the push, CI, the issue, the board and the branch where the repository has each
argument-hint: "[issue number; empty for a task with no issue]"
---

Task: $ARGUMENTS — the issue number, or empty for a task with no issue (where nothing substitutes `$ARGUMENTS`, what the maintainer named); a PR number is told from an issue as the review skill's step 2 says.

This runs only on the maintainer's explicit go-ahead to land this task, in their own latest message: "lgtm", "complete the task" or the like. "go" or "implement" authorize code, never landing; "ship it" is asked about; an earlier approval covers only what it named. With the go-ahead, the steps run as one batch. `lifecycle config` gives the integration branch, the gate and any board; `AGENTS.md` § Task workflow may add or replace a step.

1. **Before it lands.** Where HEAD is not on the task's branch, the session finds it by `task.md` § The flow. Each answer to the hand-back is made in the tree and added to the plan; a veto, or a pick bigger than its option's stated size, renders the hand-back again and waits for a new go-ahead. The gate passes after the last edit, or the batch stops. Files in `git status --short` that are not this task's are left out and reported. Each `Watch:` line the maintainer named is filed as an issue, labelled as `AGENTS.md` says, with `lifecycle board <new> Backlog` where there is a board; one that is a kit gap, from another repository, is filed on the kit by `task.md` § Acting on a return, with neither.
2. **Commit** the task's files, staged by name, by `lifecycle checkpoint -F <file>`: the task's one commit takes one Conventional Commit message by `task.md` § Landing, from a file outside the tree, and is pushed to the task's branch on `origin` where there is one. A refusal naming another session's checkpoint stops the batch for the maintainer. A failing hook is fixed at its cause, never skipped with `--no-verify`; a fix that changed a file runs the gate again. Any other refusal holds the task with its line, nothing landed: step 3 lands only what step 2 kept and pushed.
3. **Land,** as the *Landing* line in `AGENTS.md` says the repository lands, a missing line read as a push:
   - by a push: `lifecycle land`, which pushes HEAD to `origin`'s integration branch, then deletes the task's branch there, a deletion refused leaving it, named, or, with no remote, fast-forwards the integration branch where it is checked out. A refusal that says to rebase is `git fetch origin`, a rebase onto `origin/<integration>` (onto `<integration>` with no remote) and the gate, then `lifecycle land` again only on green; any other holds the task, and a conflict stops with nothing landed. Then, with a remote, `lifecycle ci <the pushed commit> --ref <integration>`.
   - a hotfix, on `hotfix/<name>`: step 2 pushed it; `lifecycle ci <the pushed commit> --ref <branch>`; the release lands it, and steps 4 and 5 wait for it.
   - by a pull request: step 2 pushed the branch; its open PR, or `gh pr create --base <integration> --body-file <file>` from the repository's PR template, or a plain body where it has none; `lifecycle ci --pr <PR>`; on green, `lifecycle merge <PR>`, which squash-merges and deletes the branch where nothing on it is lost.

   CI reading `passed`, `no CI`, `no PR CI` or `superseded` goes on, and so does `missing` on a push, a `paths` filter skipping it most often; `failed`, a PR's `missing` or a merge refused holds the task, a PR left open. A read that ended unread (`running`, `waiting`, a `lifecycle:` error, no line) runs again, and still unread stops the batch. Red CI on a push reopens an issue its `Closes` closed, with a comment naming the failed jobs, and moves the card back to In Progress. A conflict stops with nothing pushed.
4. **Close.** A `Closes #<N>` closes the issue only on the default branch; elsewhere, `gh issue close <N>`, with no comment: GitHub's timeline names the commit. Each `[STEP]` box left for *Complete* runs now and is ticked; one that fails reopens the issue with a comment and moves the card back to In Progress. With every `[STEP]` box run, `## Implementation` is deleted from the body read fresh, by `task.md` § Landing.
5. **Board and checkout:** `lifecycle board <N> Done` where there is a board; in the primary checkout, `git switch <integration>`; then `lifecycle tidy`, which fast-forwards the primary checkout's integration branch to `origin`'s and deletes the landed branches no checkout holds. Its `--remove`, which removes the landed worktrees, is the maintainer's word alone.
6. **Report** in this shape, whether the batch landed, held or stopped, but for step 1's hand-back rendered again. It keeps the rules under the template in `task.md` § The brief, the readings of these steps standing in for the plan and packets; a step the repository does not have says nothing, and the coordinates line is left out where nothing was committed. A landing is held by anything in steps 1 to 4 that holds the task, stops the batch or reopens the issue; a hotfix push whose CI went on waits for the release.

   ```
   **Landing[ [#<N>](<issue URL>)]** · <the task in a few plain words> · <done | held: <what holds it> | waits for the release on hotfix/<name>>

   <the commit's short SHA> on <the branch>[, PR <link> merged][; CI <its reading>[, <the run's link>]]

   - <one bullet per thing not routine: an issue filed, a file left out, a hook's line saying a check did not run, a checkpoint held, a branch `lifecycle land` left, a step skipped or failed with why; held, what landed and what stays open or was reopened>

   **For you:** <each thing waiting on the maintainer, in plain words: what holds the landing, with the ways on, recommended first; tidy's landed worktrees, counted, which "remove" removes; a primary checkout tidy left to them; a kit gap GitHub refused, to file; a step only they can take; last, on a landing that is done, ending this session: asked where the host gives the agent a way to end its own, else theirs to end>.
   ```
7. **End the session** on the maintainer's word, after a landing that is done, by the way the host gives the agent to end its own session and no other: ending it frees its processes and its checkout.
