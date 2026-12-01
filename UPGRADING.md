# Upgrading

What each kit release asks of every repository on the kit beyond its templates,
newest first, one step per line, each naming the file it changes. `lifecycle doctor`
prints the steps a repository owes, oldest release first, and the upgrade skill makes
them. Every step, released or to come, leaves a repository's accepted ADRs, released
CHANGELOG sections and frozen records as written whatever files it lists, by the upgrade
skill's step 5, which names them: a step need not repeat it, and a step's own exception
holds beside it. The release's `Repositories:` entries in [CHANGELOG.md](CHANGELOG.md)
say in one claim each what its steps do. A task's steps wait under `## Unreleased`
at the top until a release dates them.

## Unreleased

- in `.lifecycle.toml`, where the repository has a test suite, a `[suite]` table names its roots as git pathspecs, `tests` for the suite and `source` for the code it tests (the roots its CI's test and coverage steps name), and may name `command`, the run of the whole suite as its gate runs it, written for the platform's shell (cmd.exe on Windows, sh elsewhere) run from the repository root, and `budget`, the seconds that run may take, which the maintainer sets from a run `lifecycle suite --time` measured on their machine, the machine and the date in a comment beside it; `lifecycle suite` then reads it at release prep; a repository with no test suite, such as an ideas home, has no step to make.
- in `.claude/settings.json` or any other assistant's tracked permission settings, and in any tracked hook that guards a command by its spelling, a rule that asks before or denies `gh pr merge` also catches `lifecycle merge` by the command's name, `lifecycle` or `lifecycle.cmd` in any case, whatever path leads to it and with either slash (`bin/lifecycle merge`, `.\bin\lifecycle.cmd merge`), since the complete skill lands a pull request with `lifecycle merge`; a rule that asks before or denies `lifecycle release` catches it by the command's name the same way.
- in a tracked hook's refusal messages and in `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md` and the other tracked docs, a sentence that sends an agent to land a pull request with `gh pr merge` names `lifecycle merge` in its place, and one that says a guard asks before `gh pr merge` names `lifecycle merge` beside it (`git grep -n -F "gh pr merge"` lists them).

## [0.18.0] — 2026-11-23

- on GitHub, where the repository is public and its `SECURITY.md` (at the root, in `.github/` or in `docs/`) sends reporters to GitHub's private vulnerability reporting, on the maintainer's go-ahead: where `gh api repos/{owner}/{repo}/private-vulnerability-reporting` prints `"enabled":false`, turn it on with `gh api -X PUT repos/{owner}/{repo}/private-vulnerability-reporting` and read it back; a private repository has no such setting (the read returns 404), and nothing changes there.
- in the git hooks (`.githooks/`, `.husky/`, `lefthook.yml`, a local hook in `.pre-commit-config.yaml`, and any script they call), a step that skips a check where its tool is not installed, with no word (`if command -v <tool>` and no `else`; `git grep -n -e "command -v" -e "which " -e "hash " -- .githooks .husky lefthook.yml .pre-commit-config.yaml scripts` lists the usual guards, and each hook file is read too), prints instead, on every run where the tool is missing, a line naming the tool and saying its check did not run, and under pre-commit that hook takes `verbose: true`, so the line shows when the hook passes; a fallback that does the same work another way, such as a path converter, stays as it is.

## [0.17.0] — 2026-11-23

- in `CONTRIBUTING.md`, beyond what the CONTRIBUTING template's port changes, the release checklist's milestone steps (confirm the milestone is clean before the bump, the dispatch step's recheck of that milestone on a moved branch, close it after the ship, and the hotfix note that skips them) stay as the repository's own text where it has an open milestone holding an open issue (`gh api "repos/{owner}/{repo}/milestones?state=open" --jq '.[] | select(.open_issues > 0) | .title'` lists them), worded to run for a release a milestone names and no other, and go with the port where it has none; the milestones themselves stay as they are, and the steps are renumbered to match.
- on GitHub, where `.lifecycle.toml` names a `[board]`, on the maintainer's go-ahead: run `lifecycle board setup`, which keeps each Status option's id while it adds the missing of Backlog, Ready, In Progress and Done, links the repository and files its open issues and its cards with no Status; then the maintainer makes, in the board's web UI, each workflow step it prints and checks each value it asks to confirm, Auto-add's repository and filter `is:issue is:open -label:kit-gap` among them, since no API turns a workflow on or reads its value: the upgrade's hand-back carries those lines for the maintainer, and counts only the setup run as made.

## [0.15.0] — 2026-11-22

- in `AGENTS.md`, `CONTRIBUTING.md` and any other doc that says it (such as `docs/README.md`), beyond what the AGENTS template's port changes, a sentence that sends a gap found in one of the lifecycle kit's guides, or a pattern reusable across projects, to the kit ("filed on the kit as an issue", "filed on the lifecycle kit") says instead that it is filed with `lifecycle gap`: on the kit for one who can push to it, otherwise in this repository, labelled `kit-gap` (`git grep -n -i -e "on the kit" -e "on the lifecycle kit"` lists the candidates); accepted ADRs and released CHANGELOG sections stay as written.

## [0.10.0] — 2026-11-22

- in every tracked file, `AGENTS.md` and `CONTRIBUTING.md` among them, a pointer at the lifecycle kit's `method/README.md` takes the section's new home, in the form the file already links the kit: § Use in a project becomes the kit's own `docs/guide.md` (`https://github.com/orwir/lifecycle-kit/blob/main/docs/guide.md`), § Bootstrap a new idea becomes `idea_gauntlet.md` § The ideas home, and § Change a guide becomes `task_review.md` § Developer rules (`git grep -n -i -e "use in a project" -e use-in-a-project -e "bootstrap a new idea" -e bootstrap-a-new-idea -e "change a guide" -e change-a-guide` lists them, by heading or slug); accepted ADRs and released CHANGELOG sections stay as written.

## [0.9.0] — 2026-11-22

- in the workflow `[release] workflow` names in `.lifecycle.toml` (`.github/workflows/release.yml` by the recipe), every job that deploys, publishes or tags carries the two refusals of the recipe's `ship` job in `project_kickstart.md` § CI/CD recipe, copied from there word for word: right after the job's checkout and before anything it builds or ships, with the version from `refuse` in `VERSION`, and under the recipe's names, which `lifecycle release` reads. `Refuse a head the review did not read` reads the branch's live head with `git ls-remote`, not `$GITHUB_SHA`, against the reviewed commit, and `Refuse a version released already` reads the version's tag. Both run in bash, with `shell: bash` where the job runs on a Windows runner, since in pwsh they fail on every run and read as a moved branch. Every such job carries them, the build alone not being enough: re-running only the failed jobs keeps the first dispatch's head and skips `refuse` and every job that passed. Where every such job holds both already, nothing changes; a repository with no `[release]` has no step to make.

## [0.8.0] — 2026-11-22

- in `.lifecycle.toml`, where `[templates]` names `"idea_gauntlet.md" = "AGENTS.md"` (an ideas home), it names `"ideas_home_template.md" = "AGENTS.md"` instead.
- in every tracked file, the repository's own guides in the guides folder included (`AGENTS.md` and any nested one, `CONTRIBUTING.md`, `README.md`, `CHANGELOG.md`, `.claude/commands/`, `.claude/rules/`, `docs/` with `docs/README.md`, `scripts/`, the guides folder's own guides such as `design_language.md`, and an ideas home's idea folders, `archive/` and logs), a link or path to one of the kit's files in the guides folder, in any form (`docs/guides/<file>`, `guides/<file>`, `../guides/<file>`, or a bare `<file>` from a guide beside it), opens the kit's file on GitHub instead, as `https://github.com/orwir/lifecycle-kit/blob/main/method/<file>`: the kit's files are the copies gone from the guides folder once the upgrade skill has run its comparison (those the upgrade's output names deleted, and any older copy removed after it), `git grep -n -F -e <name>` for each name lists the candidates (`README.md` only where it follows `guides/`), and a link to a guide still in the folder, the repository's own, stays.
- in `AGENTS.md`, `CONTRIBUTING.md` and any other doc that says it (such as `docs/README.md`), a sentence that says the guides folder holds a copy of the lifecycle kit's method, or that a guide edit is pushed to the kit at Complete (`lifecycle guides push`), says instead that the kit's guides are read from the installed kit, and that a gap found in one is filed on the kit as an issue when it is found.
- in `.claude/settings.json`, the allow rules for `lifecycle guides check` and `lifecycle upgraded` go, and where it allow-lists the kit's other reads, `Bash(lifecycle where:*)` joins them.

## [0.7.0] — 2026-11-21

- in `AGENTS.md` and `CONTRIBUTING.md`, a sentence that only credits the lifecycle kit, its plugin or its hook with refusing a `cd <absolute path>` prefix or a PowerShell here-string goes, and one that holds a rule as well keeps the rule and drops the credit: the rule stays where the repository already states it, with its own reason, and names no machine's hook.

## [0.4.0] — 2026-11-21

- on GitHub and in every clone (its `.git/config`), a repository with a production branch and an integration branch moves to one `main`, as its own upgrade run alone: a task in flight waits with its files in the tree, and nothing else lands until the release that ends the move. `git fetch --prune origin`, then check that `origin/<production>` is an ancestor of `origin/<integration>`; where it is not, stop and list `git log origin/<integration>..origin/<production>`. On the maintainer's go-ahead, delete the production branch on GitHub, rename the integration branch to `main` there, and let a GitHub environment that limits deployments to the production branch take `main` and `hotfix/*`. In each clone: `git branch -D <production>`, `git branch -m <integration> main`, `git fetch --prune origin`, `git branch -u origin/main main`, `git remote set-head origin -a`. Land the rest of this release's lines on `main`. The release that ends the move is the maintainer's to ask for; as the first through the new workflow, the release skill probes the workflow before it ships.
- in `.lifecycle.toml`, delete `protected` under `[branches]`, set `integration = "main"` where the first step moved the repository to `main`, and add `[release]` with `workflow = "release.yml"` where the repository ships releases by a workflow.
- in `.github/workflows/`, the workflow that ran on a push to the production branch becomes `release.yml` by `project_kickstart.md` § CI/CD recipe: dispatched on the reviewed commit, its refusal steps named as there, one run at a time, the tag created last. A check that ran only on the release PR moves into it, a job that guarded the production branch goes, and `ci.yml` runs on pushes to the integration branch.
- where the first step moved the repository to `main`, in `.github/workflows/`, the git hooks (`.pre-commit-config.yaml` or `.githooks/`), `scripts/`, `README.md` and `docs/` outside `docs/adr/`, every other name of the old branches becomes `main` (`origin/develop`, badges and links included), and a push guard, a deploy guard or a branch-sync script is deleted with its tests.
- in `.claude/settings.json`, a rule that denies a push to the production branch becomes one that asks before `gh workflow run`, `lifecycle release` and `bin/lifecycle release`.
- an ADR in `docs/adr/` that records the release-PR trigger gets a successor ADR for the release workflow; the accepted one is not edited.

## [0.3.0] — 2026-11-20

- where `AGENTS.md` follows a template other than `agents_template.md` (an ideas home follows `idea_gauntlet.md`), list each template the repository follows, with the file it ports into, under `[templates]` in `.lifecycle.toml`, and drop the sentence in `AGENTS.md` that says which template it follows.

## [0.2.0] — 2026-11-20

- where `.claude/settings.json` allow-lists the kit's read commands, add `Bash(lifecycle upgraded:*)` beside them.
