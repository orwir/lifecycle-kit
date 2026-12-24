# Agent instructions — lifecycle-kit

You are working in `orwir/lifecycle-kit`: the maintainer's project lifecycle — the method in `method/`, the `lifecycle` command in `tools/`, and the skills, reviewer and Claude Code and Antigravity adapters over them ([docs/guide.md](docs/guide.md#how-the-kit-is-built)). Every repository on the kit runs what lands here, so a change here is a change to all of them.

**Hard gates:** never commit, push or tag without the maintainer's explicit go-ahead, except WIP commits pushed to the task's branch (`method/task.md` § The flow); never ship a release, by a push or by starting its workflow, without that release's own "proceed"; never bypass hooks with `--no-verify`; never commit or print secrets.

## Commands

- Test: `python -m pytest tests -q -p no:cacheprovider -n auto --maxprocesses 4`, needing `pytest` and `pytest-xdist`; four workers, not one per core: on a 16-core PC one per core took three times the memory to save a third of the time
- Validate the plugin: `claude plugin validate .`, failing on its errors, not its warnings: since Claude Code 2.1.337 it warns that claude.ai refuses a plugin with files in `bin/`, the folder that puts `lifecycle` on PATH, and the kit does not publish there (where `agy` is installed, `agy plugin validate --json .` checks the Antigravity plugin too, ignoring multi-tool warnings on `AGENTS.md`, `hooks/hooks.json` and `.claude-plugin/`)
- Lint: `ruff check tools tests && ruff format --check tools tests`
- The gate, all of the above: `[gate] commands` in `.lifecycle.toml`, in order. The git hooks, `.githooks/` (`git config core.hooksPath .githooks` once per clone), run less: `pre-commit` scans the staged changes for secrets with gitleaks, and says so where it is not installed; `pre-push` runs only the lint, since the skills run the gate on the tree before they land and CI reads every landing
- Run the command from a checkout: `bin/lifecycle <subcommand>` (`bin/lifecycle.cmd` from cmd or PowerShell)

## Rules

- **Tools are standard-library Python 3.11+.** No dependency: they run in every repository, in its git hooks and CI, whatever its stack.
- **Simplicity first:** `method/task.md` § Simplicity first holds for the kit's own code, guides and tests: each earns its place by a real case.
- **Mechanics that guard a step live in the tools, the rest in the skills' words.** A step that cannot be undone, or that an agent has got wrong — a push, a merge, a CI read, a board move, a guard — is a `lifecycle` subcommand with a test, and the skill calls it.
- **Skills keep to the portable Agent Skills subset**: `name`, `description`, and the body. A Claude-only field is harmless where others ignore it (`argument-hint`, `disable-model-invocation`), but no step may depend on one.
- **The adapters stay thin.** `.claude-plugin/`, `hooks/`, `.antigravity-plugin/`, `hooks.json`, `hooks-reviewer.json`, `agents.json`, `antigravity/agents/` and `bin/` wire the tools into Claude Code and Antigravity and hold no logic of their own; any other agent runs `bin/lifecycle` from a clone and reads `skills/`.
- **Repository specifics never enter the kit.** A skill reads them from the repository: structured values from `.lifecycle.toml`, everything else from its `AGENTS.md` or a file the skill names, such as a release section in `CONTRIBUTING.md`.

## Task workflow

A kit issue runs the task every repository on the kit runs (`method/task.md`), by the kit's own skills: clarify writes the plan into the issue and runs the plan round, review runs the work round and hands back, and complete lands the task on the maintainer's go-ahead (`/lifecycle:clarify <N>`, `/lifecycle:review <N>`, `/lifecycle:complete <N>` in Claude Code; `/clarify <N>`, `/review <N>`, `/complete <N>` in Antigravity), reading this repository's settings from `.lifecycle.toml`.

- **A comprehensive review, or a study the maintainer asks for,** runs on the method's `review_machinery.md`, its record in `docs/reviews/`.
- **Parts a decision can touch:** the method, the `lifecycle` command, the skills and the reviewer, the adapter.
- **Labels:** an issue split off or deferred takes `enhancement`, `bug` or `documentation`.
- **The board** is [orwir's project 17](https://github.com/users/orwir/projects/17), named in `.lifecycle.toml`: the skills move its cards with `lifecycle board`, and moving a card from Backlog to Todo, and the order within Todo, are the maintainer's triage call; on that call, `lifecycle board <N>... Todo [--after <M>]` places the cards in the order given, never one at a time to the top, which reverses it.
- **A task starts on `next`**, where tasks land, while a session's worktree is cut from `main`, the last release. Before a task first reads the code in a fresh worktree — at clarify, as an untracked task's first step, or picking a task up cold — `git fetch origin` and `git rebase origin/next`, then read this file again: the session loaded the release's copy. The task's branch is then found, or cut from there at go (`method/task.md` § The flow); it started on `next` already, and its landing rebases; a `hotfix/<name>` branch starts at the last release's tag and stays off `next` (§ Releasing). The session start's `lifecycle doctor` notes a fresh branch behind `origin/next`.
- **A task lands on `next`** by `lifecycle land`, the complete skill's push of the task's commit, then of its branch's deletion, with no release of its own: its line under `## Unreleased` at the top of `CHANGELOG.md`, and its steps under the same heading in `UPGRADING.md` where it has any (§ Change → docs), with no version bump and no tag. A release ships them (§ Releases).
- **A Dependabot pull request** into `next`, one for each new major of an action the workflows use, is no task: no issue and no rounds. Once its checks are green, the maintainer reads the major's release notes for what they do not run (the pushes `release.yml` and `branches.yml` make, and `codeql.yml`) and squash-merges it on its page.
- **The installed plugin runs the rounds**, not this checkout: its skills read the method from its own `method/` (the folder `lifecycle where` prints), and `lifecycle doctor` notes when it is older than the release `main` serves, and how to update it. A fix to the method reaches the kit's own rounds once it is released.

## Branching and commits

Work lands on `next` from the task's branch, or from a Dependabot pull request (§ Task workflow), and reaches `main` only by a release (§ Releases). GitHub's default branch stays `main`, which the marketplace serves; by GitHub's rulesets `main` only goes forward and a `v*` tag never moves. One Conventional Commit per task (`feat:`, `fix:`, `docs:`, `refactor:`), its subject imperative and under 72 characters, its body as `method/task.md` § Landing says; a Dependabot bump's commit is `chore(deps): …`, and a release's `chore(release): v<version>`.

## Change → docs

| Change | Also update |
|---|---|
| a `lifecycle` subcommand added, renamed or removed, or a skill's steps | `README.md` and `docs/guide.md` where they name them |
| how a repository goes on the kit | `docs/guide.md` § Put a repository on the kit, and the README's install prompt |
| a `.lifecycle.toml` key | `docs/guide.md` § Settings |
| anything a repository picks up | the task's one line under `## Unreleased` in `CHANGELOG.md`, linking its issue where it has one |
| a change that breaks what a repository holds: a command, a flag, a setting key or a path its tracked files may name (its docs, permission rules, hooks, scripts, CI), replaced, renamed or removed, a new command a skill runs in place of another among them; or a change to what a key or a file it holds means | a step under `## Unreleased` in `UPGRADING.md` naming the files it changes, and for a spelling replaced, renamed or removed the old one, with the `git grep` that lists it, since the installed kit names only the new spelling; the release is major |
| a fix to a recipe a repository instantiates (a workflow, a hook, a script in `project_kickstart.md`) | where a repository on the kit still holds the old text, a step under `## Unreleased` in `UPGRADING.md` naming the file each repository made from it, never a changelog line alone, since the copy changes by no other route; the release is major, though nothing breaks |
| a guide added, renamed or removed | its line in `method/README.md` |

## Releases

The version lives in `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json` (kept identical, enforced by `tests/test_antigravity.py`), and every change that should reach repositories is a release, tagged `v<version>`. The marketplace serves `main`, so `main` holds only released commits. A release ships everything that has landed on `next` since the last one, at the end of a working session or at once for a bug that reaches repositories, and the largest change among them sets its version:

- **patch** — a guide, a skill or the tools, fixed or clarified.
- **minor** — something added, changed or removed that breaks nothing: a skill, a subcommand, a setting, a rule, a template's text.
- **major** — anything with a step in `UPGRADING.md` (§ Change → docs): a change that breaks what a repository holds, or a fix to a recipe whose old text it still holds, major though it is a fix.

A patch or a minor release asks nothing of a repository. Repositories stay on their cached copy until the version changes, so a commit without a bump reaches no one.

Each `UPGRADING.md` step (§ Change → docs) is one line, worded so a repository's agent can make it, naming the file it changes. The release dates them, and a repository's own task makes each one.

### Releasing

The kit's release section, which the release skill (`skills/release/SKILL.md`) reads for the kit's specifics; its phases, stops and CI read are the skill's:

- **The release branch** is `next`, brought onto its remote head by `git fetch origin` and `git rebase origin/next` (§ Task workflow), or, for a fix that must ship without what `next` holds, a `hotfix/<name>` branch cut from the last release's tag, wherever these lines name `next`.
- **The version** lives in `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json`, picked by the list above over what landed since the last tag (`git log v<last>..origin/next`).
- **A Dependabot bump** landed since the last tag gets its line in `CHANGELOG.md` in the release commit, since other repositories call `branches.yml`, and that commit moves the same pin in `method/project_kickstart.md` § CI/CD recipe, which Dependabot does not read. The moved pin owes no step in `UPGRADING.md`: a repository's own Dependabot moves its copy.
- **The release commit** renames `## Unreleased` to `## [<version>] — <date>`, dated the day of the commit, in `CHANGELOG.md` and, where it holds one, `UPGRADING.md`; those files, both `plugin.json` files and a recipe whose pin moved are committed by name as `chore(release): v<version>` and pushed with `git push origin HEAD:next`, which ships nothing.
- **Checks:** none beyond the gate and CI. Until `main` holds `.github/workflows/release.yml`, the stop names the terminal push below as the maintainer's step in place of `lifecycle release`: GitHub starts by hand only a workflow its default branch holds.
- **Ship the reviewed commit,** not `next`'s head, so whatever landed since waits for the next release: `lifecycle release <sha>`, or, with no session at hand, the form of the same workflow on GitHub (Actions, release, Run workflow), given the full SHA. In one push it fast-forwards `main` to the commit and makes its tag, or it fails with neither moved; a refusal because `main` holds a commit `next` lacks stops for the maintainer. Where the workflow cannot run, the maintainer makes its push from a terminal: `git push --atomic origin <sha>:refs/heads/main <sha>:refs/tags/v<version>`.
- **Verify:** after `git fetch --tags origin`, `origin/main` and the tag are both at the shipped commit.
- **A hotfix branch** is merged into `next` once it ships, by the skill.
