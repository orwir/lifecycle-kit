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

   - Antigravity (App, CLI, or IDE): install into `~/.gemini/config/plugins/lifecycle` (shared across all Antigravity surfaces):
     - With the `agy` CLI:

       ```
       agy plugin install https://github.com/orwir/lifecycle-kit
       ```

     - Without `agy` (Antigravity App or IDE):

       ```
       git clone https://github.com/orwir/lifecycle-kit ~/.gemini/config/plugins/lifecycle
       ```

     Where an Antigravity surface does not expose plugin `bin/` on `PATH`, add `~/.gemini/config/plugins/lifecycle/bin` to `PATH`. Recommended permission grants in Antigravity: `read_file` on `~/.gemini/config/plugins/lifecycle` so reading `method/` never prompts, and `command(lifecycle doctor)` / `config` / `where`.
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

   Claude Code loads it on `/reload-plugins`: ask the maintainer to run it, and go on once `lifecycle where` answers. If it never answers, stop and report what it printed. A new session holds none of this: there the maintainer pastes the install prompt again, and the steps go on from the first one not done. In Antigravity the plugin ships enabled globally, so no per-repository settings file is needed: `.lifecycle.toml` alone gates `SessionStart`.
4. **Write `.lifecycle.toml`** at the root, by *Settings* below, from what the repository says: its integration branch, a board its `CONTRIBUTING.md` or `AGENTS.md` names (`lifecycle board setup` fixes it in place, on the maintainer's go-ahead), the gate, which runs everything its CI runs on the tree (`method/project_kickstart.md` § Day-zero guardrails), never the hooks' subset, under a comment naming each check left to CI alone, its scan of commits aside, and why (§ Pre-commit: local == CI there), a release workflow in `.github/workflows/`, and a lens table for each surface a person or a language model reads, with the paths that hold it and the docs a lens reviewer reads it against. Leave out a table the repository has no use for, and ask the maintainer what the repository does not settle.
5. **Name the kit in `AGENTS.md`:** one line saying the repository's tasks run by the lifecycle kit's `task.md`, in `method/` of the folder `lifecycle where` prints, with its clarify, review, complete and release skills; where the repository has no `AGENTS.md`, it starts with that line. Nothing else is copied: the kit reads its issue templates from `method/` where the repository has none, and the maintainer copies a template by hand where they want one.
6. **Where its tasks run in cloud sessions,** whose host refuses to delete a branch, add `.github/workflows/branches.yml`. It calls the kit's own, at the last release, which deletes each branch with a `/` in its name once every commit on it has landed:

   ```yaml
   name: branches
   on:
     push:
       branches: [main]  # the integration branch
   permissions:
     contents: write  # a called workflow has no more than its caller grants
   jobs:
     landed:
       uses: orwir/lifecycle-kit/.github/workflows/branches.yml@main
   ```
7. **Hand back** the diff, `.lifecycle.toml`, `AGENTS.md`, the workflow of step 6 where it was added and, in Claude Code, `.claude/settings.json`, with each setting step 4 could not read from the repository and what was asked for it.

## What a repository holds

`.lifecycle.toml`, its hand-written settings (*Settings*), the line in its `AGENTS.md` that names the kit and, where its tasks run in cloud sessions, the workflow that deletes landed branches. The guides are not copied in: every agent reads them from the installed kit, in `method/` of the folder `lifecycle where` prints, and links on GitHub point at the kit. A repository's own guides, such as `design_language.md`, keep their folder.

## Staying current

`lifecycle doctor` runs at every session start through the plugin, and at the clarify skill's first step. A release reaches every repository at once: the Claude plugin by the marketplace's `autoUpdate` that step 3 turns on, Antigravity by re-running `agy plugin install https://github.com/orwir/lifecycle-kit` or `git -C ~/.gemini/config/plugins/lifecycle pull --ff-only` (Antigravity auto-updates only Marketplace plugins), and a clone by the pull step 2 writes into the maintainer's global agent instructions, run before a task. Nothing checks the kit's remote for you, so an unpulled clone or GitHub install stays on its release. A release that breaks what a repository holds, such as a settings key, a command or a path its files name, or fixes a recipe of `project_kickstart.md` whose old text it still holds, carries a step in the kit's `UPGRADING.md`, which the repository's own task makes, and is major: a patch or a minor release asks nothing.

Where a clone has linked worktrees, a task that lands from one moves the integration branch on `origin` past the primary checkout's: a session opened there would read an older `AGENTS.md`, and a worktree whose hooks point there would run older hooks. The complete skill fast-forwards it after each landing, and so does a fresh session's start in Claude Code, which runs tidy's pass before `doctor`; `doctor` notes one left behind by any other push, which the clarify skill then fast-forwards.

The commands behind it, each with its `--help`:

- `lifecycle doctor` says what a repository needs before its next task, opening with the installed release.
- `lifecycle board` puts issues' cards in a board column, by the issue's status where the host refuses GraphQL, as a cloud session's does, which sets no place in the column; `lifecycle board setup` creates a board or fixes one in place.
- `lifecycle base` prints the commit a task's work is measured from.
- `lifecycle lenses` names the reviewers a task's diff calls.
- `lifecycle checkpoint` keeps a task's work as its branch's one commit, made the first time and amended after, and pushes it to `origin` leased, refusing on the integration and default branches, and where `origin`'s copy is at a commit the branch never held, another session's checkpoint; `-F <file>` gives it the landing's message.
- `lifecycle ci` waits on the CI a push started, or a pull request's checks, and says how it ended: `missing` where a push ran fewer workflows than it starts.
- `lifecycle merge` squash-merges a task branch's pull request for the complete skill, only where its head is the commit that branch holds here, and deletes its branch wherever nothing on it is lost, a linked worktree's branch staying with its worktree.
- `lifecycle land` lands a task for the complete skill: a push moves `origin`'s integration branch to HEAD, then a second push, leased, deletes the task's branch there where HEAD holds every commit of it, or its patch, a deletion refused leaving the branch, named. It changes nothing where the integration branch holds a commit HEAD lacks, saying to rebase; where a commit to land still carries `wip: checkpoint`; where neither the clone nor `origin`, as last fetched, has the integration branch; or where the clone has no remote.
- `lifecycle release <commit>` dispatches the release workflow on a reviewed commit and watches the run.
- `lifecycle tidy` fast-forwards the primary checkout's integration branch to `origin`'s, deletes the landed branches no checkout holds, each line naming the commit one was at, and lists the landed worktrees, judged against `origin`'s integration branch or, in a clone with none, the local one, saying why it keeps each other one; `--remove` removes those worktrees, their git-ignored files with them, on the maintainer's word. A fresh session's start in Claude Code runs its fast-forward and its branch deletions, saying only what changed. Tidy keeps a squash-merged worktree for good, its commits being off the integration branch: it goes by `git worktree remove` and `git branch -D`, on the maintainer's word.

A gap a task finds in one of the kit's guides is filed on the kit by `task.md` § Acting on a return, and the kit's own task changes the guide. A vulnerability in the kit is reported privately instead, by the kit's [security policy](../.github/SECURITY.md), never in a public issue.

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

Any other key is an error, so a typo fails loudly.

## How the kit is built

| Layer | Holds | Run by |
|---|---|---|
| `method/` | the guides: kickstart, the task, the review kinds, the templates | anyone who reads |
| `tools/lifecycle/` | the `lifecycle` command, whose `--help` lists its subcommands | any agent, a git hook, CI, a person |
| `skills/`, `agents/` | clarify, review, complete, release; the read-only reviewer, which also runs a comprehensive review's claim check | any agent that loads Agent Skills |
| `.claude-plugin/`, `hooks/`, `bin/` | the Claude Code adapter: marketplace, plugin manifest, hook wiring, the command on PATH | Claude Code |
| `.antigravity-plugin/`, `hooks.json`, `hooks-reviewer.json`, `agents.json`, `antigravity/agents/`, `bin/` | the Antigravity adapter: plugin manifest, `SessionStart` and per-agent reviewer hooks, `lifecycle-reviewer`, the command on PATH | Antigravity |

The skills keep to what every Agent Skills tool reads; anything only one assistant understands sits in its adapter. `lifecycle where` names the kit's folder. The tools are standard-library Python 3.11 or later, so they run wherever a repository does.
