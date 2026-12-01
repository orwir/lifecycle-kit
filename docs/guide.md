# The kit in a repository

What the kit keeps in a repository, how it stays current, and its settings. The first section is for the agent the front page's install prompt sends here; the rest is reference for it and for you.

## Put a repository on the kit

Agent instructions. Commit nothing: the maintainer reads the diff and gives the go-ahead. Change nothing beyond this machine's agent setup and the repository's tree; where a step below would, it stops for the maintainer.

1. **An empty repository** is a new project: stop and tell the maintainer, before anything is installed. A new project starts from its idea, captured into the ideas home by the capture skill, which sets a home up where there is none; the home runs the method's `project_kickstart.md` in a run of its own, and its day zero comes back to the steps below.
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

     Where an Antigravity surface does not expose plugin `bin/` on `PATH`, add `~/.gemini/config/plugins/lifecycle/bin` to `PATH`. Recommended permission grants in Antigravity: `read_file` on `~/.gemini/config/plugins/lifecycle` so reading `method/` never prompts, and `command(lifecycle doctor)` / `config` / `method` / `where` / `version` / `tally` / `check`. Under Antigravity's terminal sandbox, network commands (`gh`, `git push`, `lifecycle board`/`ci`/`merge`/`release`/`gap`/`plan`) run outside the sandbox, and base-verification worktrees (`git worktree add --detach`) should use the OS temp directory or run outside the sandbox.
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

   Claude Code loads it on `/reload-plugins`: ask the maintainer to run it, and go on once `lifecycle version` answers. If it never answers, stop and report what it printed. A new session holds none of this: there the maintainer pastes the install prompt again, and the steps go on from the first one not done. In Antigravity the plugin ships enabled globally, so no per-repository settings file is needed: `.lifecycle.toml` alone gates `SessionStart`.
4. **Write `.lifecycle.toml`** at the root, by *Settings* below, from what the repository says: its integration branch, a board its `CONTRIBUTING.md` or `AGENTS.md` names (the upgrade then fixes it in place, by `lifecycle board setup`), the gate, which runs everything its CI runs on the tree (`method/project_kickstart.md` § Day-zero guardrails), never the hooks' subset, a release workflow in `.github/workflows/`, the roots of its test suite and of the source it tests, and each lens's paths: every path where its surfaces live, by `method/review_machinery.md` § Surface tags, since a lens launches only when a diff touches one. Leave out a table the repository has no use for, and ask the maintainer what the repository does not settle.
5. **Run the upgrade skill** (`/lifecycle:upgrade` in Claude Code, `/upgrade` in Antigravity, `skills/upgrade/SKILL.md` otherwise). A first move compares each guide in the repository named like one in the kit's `method/` with the kit's and shows the maintainer every difference, then runs `lifecycle upgrade --adopt`, which deletes each one whose text is the kit's and keeps the rest; an older copy among them goes by hand once compared. The repository reads the kit's guides from the installed kit, and its own guides, such as `design_language.md` or its own `README.md` index, stay. It ports the templates into the repository's own files and makes each step of the kit's `UPGRADING.md` that applies here, as `lifecycle doctor` prints them; a later step can undo an earlier one, so it makes their net effect. Whatever files a step lists, the repository's accepted ADRs, released CHANGELOG sections and frozen records (its review documents, `docs/product/idea.md` and any other record its `AGENTS.md` calls frozen) stay as written, as the skill's step 5 names them. A step that changes something outside the tree, such as a branch on GitHub, waits for the maintainer's go-ahead, as the skill says.
6. **Hand back** by the upgrade skill's last step, naming as well the settings written at steps 3 and 4. The work round it runs adds `.lifecycle.toml` (and `.claude/settings.json` in Claude Code) to its diff, so a reviewer reads the settings every later round runs on.

## What a repository holds

Two files hold a repository's side of it, beside the files its templates port into:

- `.lifecycle.toml`: hand-written settings (*Settings*).
- `.lifecycle.lock`: written by `lifecycle upgrade`, holding the kit release the repository last upgraded to and the text of each template it follows at that release.

The guides are not copied in: every agent reads them from the installed kit, in `method/` of the folder `lifecycle where` prints, and links on GitHub point at the kit. A repository's own guides, such as `design_language.md`, keep their folder.

## Staying current

`lifecycle doctor` runs at every session start through the plugin, and before a task by the repository's `AGENTS.md` where no plugin runs it. A release that changes only guide wording, a skill or the tools asks nothing of a repository: it reads the release at once. One that changes a template the repository follows, or writes a step in the kit's `UPGRADING.md`, asks for an upgrade, and `doctor` names its fix with the steps, the templates and what the kit changed, each change by its group (Added, Changed, Fixed or Removed). The upgrade runs alone, with its own round and commit, before a task's plan or an untracked task's first edit; one that comes due while a task's edits are in the tree waits until that task lands. It replaces each file a template ports into that the repository kept word for word (usually the issue and PR templates), and the agent ports the rest and makes each step, oldest release first, leaving the repository's accepted ADRs, released CHANGELOG sections and frozen records as written. This machine's kit takes a new release on its own route from step 2: the Claude plugin by the marketplace's `autoUpdate` that step 3 turns on, Antigravity by re-running `agy plugin install https://github.com/orwir/lifecycle-kit` or `git -C ~/.gemini/config/plugins/lifecycle pull --ff-only` (Antigravity auto-updates only Marketplace plugins), and a clone by the pull step 2 writes into the maintainer's global agent instructions, run before a task. Nothing checks the kit's remote for you, so an unpulled clone or GitHub install stays on its release.

Where a clone has linked worktrees, a task that lands from one moves the integration branch on `origin` past the primary checkout's: a session opened there would read an older `AGENTS.md`, and a worktree whose hooks point there would run older hooks. The complete skill fast-forwards it after each landing, and `doctor` notes one left behind by any other push, which the clarify and review skills then fast-forward.

The commands behind it: `lifecycle doctor` says what a repository needs before its next task; `lifecycle upgrade` brings its templates and lock to the installed release when the kit asks; `lifecycle upgrade --adopt` is a first move, which the upgrade skill runs; `lifecycle suite` prints the test suite's lines against its source's and their growth since the last test-suite or code review, and with `--time` the wall time of one whole run, and the release skill names each `due:` line naming a trigger as a test-suite review that is due; `lifecycle unreleased <commit>` names each entry a release's head still holds under an unreleased heading in its `CHANGELOG.md` or `UPGRADING.md`, read from the commit, and the release skill's stop moves them into the release before it ships; `lifecycle merge` squash-merges a feature branch's pull request for the complete skill, reads how that ended from the pull request's state, and deletes its branch on GitHub and here wherever nothing on it is lost, leaving a linked worktree's branch with its worktree, which go by `git worktree remove` and `git branch -D` on the maintainer's word, since tidy keeps a squash-merged worktree; `lifecycle lenses` names the reviewers a work round launches, the base reviewer and each lens whose `paths` the diff from the base touches, with the paths that called it, and the review skill launches those; `lifecycle context` prints the size of what every session and reviewer carries, `[context]`'s files, against its budget, and fails over it, so the gate holds a repository's always-on context; `lifecycle method <guide> <section>…` prints only the named sections of one of the kit's guides, which is how the skills and the reviewer read `task_review.md`; `lifecycle plan <N>` prints the state of an issue's plan (its status, the Clarify brief's *Reviewed*, the open boxes and D-rows) and makes every change the skills make to it, from its writing and the round's mark to a box ticked or a line added, keeping the body above the plan as it stands but for `confirm`'s *Root cause* lead and `write --body` before acceptance, and refusing any change that rewords or drops a line of an accepted plan; `lifecycle tally` counts the hand-back's *Reviewed* line from each return's `Required:` line and an outcome per required finding; `lifecycle check` holds a printed task brief to its template and the brief rules, as the Claude Code plugin's hook does at the end of every turn, sending the session back once to print a broken brief again; `lifecycle tidy` fast-forwards the primary checkout's integration branch to `origin`'s wherever git allows it, and lists the linked worktrees whose own work has landed, which `lifecycle tidy --remove` removes with their branches. A worktree with edits, untracked files, a commit not on the integration branch (a squash merge leaves them off it) or, on a branch, none of its own (a fresh session's), a lock, a rebase, merge, cherry-pick, revert or bisect under way, or the integration or default branch checked out stays, and so does the checkout tidy runs in, which a run from another checkout, such as the primary one, removes. A worktree on a detached HEAD, as archiving a session leaves one in some assistants or `git worktree add --detach` makes one, names no branch: it goes once its HEAD is on the integration branch and every commit its HEAD's reflog records as made there, if any, has landed. The branch it held is then checked out nowhere, so tidy also lists the local branches no checkout holds, but the integration branch and the default one, the branch `origin/HEAD` names where the clone knows it, and `--remove` deletes each whose head is on the integration branch and whose own commits, if any, have landed. A worktree a process holds open stays where Windows shows it; elsewhere nothing shows whether a session still has one open, so `--remove` runs on the maintainer's word. A removed worktree's git-ignored files go with its folder: a local `.env` or settings file, a virtual environment, build output.

A task files an issue only past a bar: a seen instance, a job of its own and a likely change; a trigger nothing has met is a `Watch:` line in the plan and the commit instead, which a brief shows you and files when you name it. A gap a task finds in one of the kit's guides, or a pattern reusable across projects, that passes the bar is filed as soon as the task finds it, and `lifecycle gap` files it: on the kit where the signed-in `gh` user can push to it, otherwise in the repository itself, labelled `kit-gap`. It is in the kit's words either way, so the kit's maintainer lifts it onto the kit from any repository they can read; where no issue can be filed, it waits in the task's plan until one can. A vulnerability in the kit is reported privately instead, by the kit's [security policy](../.github/SECURITY.md), never in a public issue. The kit's own task changes the guide (`method/task_review.md` § Developer rules).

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
# A targeted run on a worktree of the base, to prove a new test fails without the change:
# {root} is the worktree, {tests} the new tests in the form the command takes (here a filter).
targeted = "dotnet test {root} --filter {tests}"

[release]                 # omit when the repository ships no release by a workflow
workflow = "release.yml"  # what `lifecycle release <commit>` dispatches on the reviewed commit

[suite]                   # omit where the repository has no test suite; `lifecycle suite` reads it
tests = ["tests/"]        # git pathspecs of the test suite's roots
source = ["src/"]         # and of the source it tests
command = "dotnet test"   # optional: the whole suite, which `lifecycle suite --time` runs and times,
                          # from the repository root in the platform's shell (cmd.exe on Windows, sh elsewhere)
budget = 120              # optional, needs command: the seconds the suite may take, set from the time
                          # `lifecycle suite --time` prints with no budget; the machine and the date beside it

[context]                 # what every session and reviewer carries; `lifecycle context` in the gate reads it
files = ["AGENTS.md", ".claude/rules/"]   # git pathspecs, each file counted whole
descriptions = [".claude/skills/*/SKILL.md"]  # optional: only their front matter, which the assistant
                          # lists in every session
budget = 31500            # characters; set from the total `lifecycle context` prints with none,
                          # raised only by the diff that grows the set past it

[review]
allow = ["dotnet format --verify-no-changes"]   # read-only checks the reviewer may run

[review.lenses.person-facing]
paths = ["src/App/"]      # git pathspecs: the lens launches only when a diff touches one;
                          # a lens with no paths never launches
read = ["docs/guides/design_language.md — every new screen line reuses its components"]

# [templates]             # an ideas home's; a project omits it for its five (below)
# "ideas_home_template.md" = "AGENTS.md"   # the template, and the file it ports into
```

Without `[templates]`, a repository follows a project's templates: `agents_template.md` → `AGENTS.md`, `contributing_template.md` → `CONTRIBUTING.md`, and the issue and PR templates → `.github/ISSUE_TEMPLATE/bug.md`, `.github/ISSUE_TEMPLATE/task.md` and `.github/pull_request_template.md`. Naming any lists every template the repository follows: an ideas home follows only `ideas_home_template.md`, as the commented lines show.

`[guides] path` is retired: it named the folder that held a copy of the method before 0.8.0, and the upgrade reads it only to find that copy (`docs/guides/` by default). A later release stops reading it.

## How the kit is built

| Layer | Holds | Run by |
|---|---|---|
| `method/` | the guides: kickstart, task review, the review kinds, the templates | anyone who reads |
| `tools/lifecycle/` | the `lifecycle` command: settings, doctor, upgrade, board, base, lenses, ci, merge, release, unreleased, gap, home, suite, context, method, plan, tally, check, tidy, hooks | any agent, a git hook, CI, a person |
| `skills/`, `agents/` | capture, clarify, review, handback, complete, release, upgrade; the read-only reviewer, which also runs a comprehensive review's claim check | any agent that loads Agent Skills |
| `.claude-plugin/`, `hooks/`, `bin/` | the Claude Code adapter: marketplace, plugin manifest, hook wiring, the command on PATH | Claude Code |
| `.antigravity-plugin/`, `hooks.json`, `hooks-reviewer.json`, `agents.json`, `antigravity/agents/`, `bin/` | the Antigravity adapter: plugin manifest, `SessionStart` and per-agent reviewer hooks, `lifecycle-reviewer`, the command on PATH | Antigravity |

The skills keep to what every Agent Skills tool reads; anything only one assistant understands sits in its adapter. `lifecycle where` names the kit's folder. The tools are standard-library Python 3.11 or later, so they run wherever a repository does.
