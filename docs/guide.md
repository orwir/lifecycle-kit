# The kit in a repository

What the kit keeps in a repository, how it stays current, and its settings. The first section is for the agent the front page's install prompt sends here; the rest is reference for it and for you.

## Put a repository on the kit

Agent instructions. Commit nothing: the maintainer reads the diff and gives the go-ahead. Change nothing beyond this machine's agent setup and the repository's tree; where a step below would, it stops for the maintainer.

1. **An empty repository** is a new project: stop and tell the maintainer, before anything is installed. A new project starts from its idea in the ideas home, by the method's `idea_gauntlet.md`; the home runs the method's `project_kickstart.md` in a run of its own, and its day zero comes back to the steps below.
2. **The kit on this machine.**
   - Claude Code: when `claude plugin list` has no `lifecycle@lifecycle-kit`:

     ```
     claude plugin marketplace add orwir/lifecycle-kit
     claude plugin install lifecycle@lifecycle-kit
     ```

   - Any other agent: clone `orwir/lifecycle-kit` where the maintainer says, and leave it where later sessions find it. Put the clone's `bin/` on PATH, so `lifecycle` answers (`bin/lifecycle.cmd` from cmd or PowerShell), and point the agent's skill loading at the clone's `skills/`. In the maintainer's global agent instructions, name the clone's path (where the agent loads no skills, it finds them there) and a pull of it, `git -C <clone> pull`, run at a task's start before `lifecycle doctor`; a pull that fails is reported to the maintainer, and the task goes on with the release the clone holds. The reviewer's definition is in `agents/`, and `lifecycle where` names the folder.
3. **Turn the kit on.** In Claude Code the plugin is off by default: merge these lines into the repository's committed `.claude/settings.json`.

   ```json
   {
     "extraKnownMarketplaces": {
       "lifecycle-kit": { "source": { "source": "github", "repo": "orwir/lifecycle-kit" }, "autoUpdate": true }
     },
     "enabledPlugins": { "lifecycle@lifecycle-kit": true }
   }
   ```

   Claude Code loads it on `/reload-plugins`: ask the maintainer to run it, and go on once `lifecycle where` answers. If it never answers, stop and report what it printed. A new session holds none of this: there the maintainer pastes the install prompt again, and the steps go on from the first one not done.
4. **Write `.lifecycle.toml`** at the root, by *Settings* below, from what the repository says: its integration branch, a board its `CONTRIBUTING.md` or `AGENTS.md` names (`lifecycle board setup` fixes it in place, on the maintainer's go-ahead), the gate, which runs everything its CI runs on the tree (`method/project_kickstart.md` § Day-zero guardrails), never the hooks' subset, a release workflow in `.github/workflows/`, and a lens table for each surface a person or a language model reads, with the paths that hold it and the docs a lens reviewer reads it against. Leave out a table the repository has no use for, and ask the maintainer what the repository does not settle.
5. **Name the kit in `AGENTS.md`:** one line saying the repository's tasks run by the lifecycle kit's `task.md`, in `method/` of the folder `lifecycle where` prints, with its clarify, review, complete and release skills; where the repository has no `AGENTS.md`, it starts with that line. Nothing else is copied: the kit reads its issue templates from `method/` where the repository has none, and the maintainer copies a template by hand where they want one.
6. **Hand back** the diff, `.lifecycle.toml`, `AGENTS.md` and, in Claude Code, `.claude/settings.json`, with each setting step 4 could not read from the repository and what was asked for it.

## What a repository holds

`.lifecycle.toml`, its hand-written settings (*Settings*), and the line in its `AGENTS.md` that names the kit. The guides are not copied in: every agent reads them from the installed kit, in `method/` of the folder `lifecycle where` prints, and links on GitHub point at the kit. A repository's own guides, such as `design_language.md`, keep their folder.

## Staying current

`lifecycle doctor` runs at every session start through the plugin, and before a task by the repository's `AGENTS.md` where no plugin runs it. A release reaches every repository at once: the Claude plugin by the marketplace's `autoUpdate` that step 3 turns on, and a clone by the pull step 2 writes into the maintainer's global agent instructions, run before a task. Nothing checks the kit's remote for you, so an unpulled clone stays on its release. A release that breaks what a repository holds, such as a settings key, a command or a path its files name, carries a step in the kit's `UPGRADING.md`, which the repository's own task makes. A settings key the kit no longer reads is read past, and `doctor` names it with that step until it goes.

Where a clone has linked worktrees, a task that lands from one moves the integration branch on `origin` past the primary checkout's: a session opened there would read an older `AGENTS.md`, and a worktree whose hooks point there would run older hooks. The complete skill fast-forwards it after each landing, and `doctor` notes one left behind by any other push, which the clarify skill then fast-forwards.

The commands behind it: `lifecycle doctor` says what a repository needs before its next task, opening with the installed release; `lifecycle board` puts issues' cards in a board column, and `lifecycle board setup` creates a board or fixes one in place; `lifecycle base` prints the commit a task's work is measured from, and `lifecycle lenses` the reviewers its diff calls; `lifecycle ci` waits on the CI a push started, or a pull request's checks, and says how it ended; `lifecycle merge` squash-merges a feature branch's pull request for the complete skill, reads how that ended from the pull request's state, and deletes its branch on GitHub and here wherever nothing on it is lost, leaving a linked worktree's branch with its worktree, which go by `git worktree remove` and `git branch -D` on the maintainer's word, since tidy keeps a squash-merged worktree; `lifecycle release <commit>` dispatches the release workflow on a reviewed commit and watches the run; `lifecycle tidy` fast-forwards the primary checkout's integration branch to `origin`'s wherever git allows it, and lists the linked worktrees whose own work has landed, which `lifecycle tidy --remove` removes with their branches. A worktree with edits, untracked files, a commit not on the integration branch (a squash merge leaves them off it) or, on a branch, none of its own (a fresh session's), a lock, a rebase, merge, cherry-pick, revert or bisect under way, or the integration or default branch checked out stays, and so does the checkout tidy runs in, which a run from another checkout, such as the primary one, removes. A worktree on a detached HEAD, as archiving a session leaves one in some assistants or `git worktree add --detach` makes one, names no branch: it goes once its HEAD is on the integration branch and every commit its HEAD's reflog records as made there, if any, has landed. The branch it held is then checked out nowhere, so tidy also lists the local branches no checkout holds, but the integration branch and the default one, the branch `origin/HEAD` names where the clone knows it, and `--remove` deletes each whose head is on the integration branch and whose own commits, if any, have landed. A worktree a process holds open stays where Windows shows it; elsewhere nothing shows whether a session still has one open, so `--remove` runs on the maintainer's word. A removed worktree's git-ignored files go with its folder: a local `.env` or settings file, a virtual environment, build output.

A task files an issue only where it paid for it: a failure, a rework, or a wrong step followed as written; anything unseen is a `Watch:` line in the commit instead, which a brief shows you and files when you name it. A gap a task finds in one of the kit's guides, or a pattern reusable across projects, that passes the same bar is filed on the kit as soon as the task finds it, by `gh issue create --repo orwir/lifecycle-kit`, in the kit's words. A vulnerability in the kit is reported privately instead, by the kit's [security policy](../.github/SECURITY.md), never in a public issue. The kit's own task changes the guide.

## Settings

```toml
# .lifecycle.toml
[branches]
integration = "main"      # the one long-lived branch: where tasks land and releases are cut

[board]                   # omit where the repository keeps no board; `lifecycle board setup` prints it
owner = "orwir"
number = 9

[gate]                    # the local gate, in order
commands = ["scripts/check.sh"]

[release]                 # omit when the repository ships no release by a workflow
workflow = "release.yml"  # what `lifecycle release <commit>` dispatches on the reviewed commit

[review.lenses.person-facing]   # omit a lens the repository has no surface for
paths = ["web/", "i18n/"]       # git pathspecs: a diff touching one launches this lens
read = ["docs/design_language.md — every reader-facing word and component"]

[review.lenses.model-facing]    # what a language model reads, or the eval scoring its replies
paths = ["prompts/", "evals/"]
read = ["docs/prompts.md — the prompt documentation"]
```

A work round's reviewers are the base reviewer, on every diff, and each lens whose `paths` the diff from the base touches, as `lifecycle lenses` names them: `person-facing` asks the UX, IA and design reviews' task-time questions, `model-facing` the LLM review's, each against its `read` entries. With no lens table, the base reviewer reads alone.

Any other key is an error, so a typo fails loudly, save those an older kit read: `[review] allow`, `[gate] targeted`, `[suite]`, `[context]`, `[templates]`, `[guides]` and `[branches] protected`. The kit reads past them, and past a `.lifecycle.lock` beside the file, and `lifecycle doctor` names each until the repository deletes it, by the kit's `UPGRADING.md`.

## How the kit is built

| Layer | Holds | Run by |
|---|---|---|
| `method/` | the guides: kickstart, the task, the review kinds, the templates | anyone who reads |
| `tools/lifecycle/` | the `lifecycle` command: settings, doctor, board, base, lenses, ci, merge, release, tidy, hooks | any agent, a git hook, CI, a person |
| `skills/`, `agents/` | clarify, review, complete, release; the read-only reviewer, which also runs a comprehensive review's claim check | any agent that loads Agent Skills |
| `.claude-plugin/`, `hooks/`, `bin/` | the Claude Code adapter: marketplace, plugin manifest, hook wiring, the command on PATH | Claude Code |

The skills keep to what every Agent Skills tool reads; anything only one assistant understands sits in its adapter. `lifecycle where` names the kit's folder. The tools are standard-library Python 3.11 or later, so they run wherever a repository does.
