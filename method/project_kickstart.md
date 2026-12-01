# Project Kickstart Playbook

A language-agnostic, tech-agnostic recipe for standing up a new project that stays organized from day zero through its first few releases. Infrastructure opinions assume **Git + GitHub + Docker**; everything else (language, framework, test runner, package manager) is a drop-in choice.

Everything here is extracted from deployed production projects, not theory. Keep one of your own as the living reference (see *Keep a living reference* at the end).

Upstream of this playbook sits `idea_gauntlet.md` (beside it in the kit): the gauntlet decides *whether* a project gets built, and its filled instance — the idea's folder, moved out of the ideas home: `IDEA.md` at the root, with the evidence it links in `docs/product/` and `design/` — is this playbook's input. This playbook starts once the gauntlet's answer is yes, and hands day-to-day operation to `AGENTS.md` and the issues.

---

## Philosophy

Three principles drive every decision below. When in doubt, return to these.

1. **Single source of truth.** Every fact — version number, deployed SHA, release notes, tracked work, runtime config — lives in exactly one place. Other places *read* it; they never restate it. A version string duplicated across four files is three bugs waiting to happen.
2. **Local mirrors CI.** Every check CI runs on the tree also runs locally before the push: the git hooks run the fast ones, and the gate, which the task workflow runs on the tree before it lands, runs all of them, the full suite among them; where people push to the integration branch by hand, the pre-push hook runs the suite too. CI's secret scan of commits has its local twin in the commit hook's scan of what is staged. "Passes on my machine" stops being a failure mode. If a check only runs in CI, contributors discover failures late and react by retrying, not fixing. CI still reads what no local run can, a clean checkout on a fresh resolve of the dependencies, so its run on each push is read too.
3. **Documentation layered by audience.** A user wants to install the thing. A contributor wants to change the thing. A future-you wants to remember *why*. Each audience gets its own file in its own place. Mixing them produces a README no one finishes reading.

Everything else — branching, release process, CI layout, folder structure — is just these three principles applied to a specific problem.

---

## Day-zero scaffold

Minimum viable directory structure. Names are conventions, not requirements — pick what fits your ecosystem.

```
project/
├── .github/
│   ├── workflows/              # CI, deploy, security scanning
│   ├── ISSUE_TEMPLATE/         # bug.md, task.md, config.yml
│   ├── pull_request_template.md
│   ├── dependabot.yml
│   └── SECURITY.md
├── src/ (or apps/ + packages/ — see *Split transport from logic*)
├── tests/                      # laid out as the testing profile says
├── docs/
│   ├── README.md               # docs index
│   ├── guide.md                # user guide, once it outgrows the front page
│   ├── product/                # vision incl. CUJs; competitors, feasibility; idea.md (frozen origins)
│   ├── architecture/           # the "how" — components, data flow, design decisions
│   ├── guides/                 # task-oriented howtos (deploy, extend, onboard)
│   └── adr/                    # architecture decision records
├── design/                     # design files, from the gauntlet's low-fi picture on, where it drew one (none if headless)
├── scripts/                    # setup, build, backup, one-off utilities
├── .env.example                # every env var the app reads, with comments
├── .gitignore
├── .pre-commit-config.yaml     # or equivalent (husky, lefthook, …)
├── Dockerfile
├── docker-compose.yml
├── README.md                   # front page — what, install, links on
├── CHANGELOG.md                # release history
├── CONTRIBUTING.md             # setting up, releasing, hotfixing
├── LICENSE                     # or a proprietary notice
└── <pkg manifest>              # pyproject.toml, package.json, go.mod, Cargo.toml, …
```

### Day-zero guardrails

Before your first commit lands, wire up a local hook config and a gate that between them run the same checks as CI. The principle (covered in depth in *Pre-commit: local == CI* later in this doc) is that identical commands run at every layer — editor, local git hook, the gate, CI — so a check passing locally means it passes CI, short of what only a clean checkout shows. Two hook stages, distinct loops, and the gate:

- **Commit-stage (fast loop, changed files only):** linter, formatter, trailing-whitespace / config-file (YAML / TOML / JSON) sanity checks, large-file guard, **secret scan** (e.g. gitleaks). Should add no perceivable latency to `git commit`.
- **Push-stage (fast, full tree):** linter and formatter re-run on the **entire source tree** (not just changed files), and the type checker if the project uses one. Where people push to the integration branch by hand, outside the kit's skills, it runs the gate's suite and floor too, so no hand push goes out unread.
- **The gate (CI parity, full tree):** everything CI runs on the tree — the push stage's checks, the **full test suite**, and, where the testing profile keeps a coverage floor (*Record a testing profile*), the **same threshold CI enforces** — as the commands `AGENTS.md` and `.lifecycle.toml` name as the gate. CI's secret scan of commits (*CI/CD recipe*) stays CI's: an uncommitted tree has no commits to scan, and the commit stage scans what is staged. The task workflow runs it before the work round, and again before it lands wherever an edit followed that run, so where the kit's skills make the pushes, the suite runs there and in CI, not a second time in the hook on the tree the gate just read. If the gate skips that threshold, the floor isn't actually enforced — CI catches it minutes later, after the push has already landed.

The exact tools depend on language (lint/format/test-runner names differ across Python, Go, Rust, TypeScript, Swift, etc.), but the *category list above* is constant. Get all of it in place before the first feature commit — retrofitting hooks after dozens of commits means a noisy "fix everything" pass, which discourages the cleanup that's the whole point.

### Split transport from logic

Whatever your language, separate **entry points** from **reusable logic**.

- Entry points (`apps/`, `cmd/`, `bin/`) know about HTTP, chat-platform APIs, CLI args, cron triggers. They're thin wrappers.
- Logic (`packages/`, `lib/`, `internal/`) is pure — no framework imports. You can test it without spinning up the transport, and you can add a new transport without touching the logic.

The smell test: **can you add a second transport — another chat platform, a CLI, an HTTP API — without changing anything in the logic layer?** If yes, the split is right.

### Record a testing profile

How a repository's tests are shaped is its own decision, recorded in an ADR before the first test and named in `AGENTS.md`'s *Tests and quality gates*. No one shape fits every repository, so the profile has three parts, each chosen:

- **Coverage.** The check's shape, one of three:
  - **None:** coverage reported for information, never a gate. It fits where every change runs the work round, whose *Tests* question asks each change for a test that fails without it.
  - **A deletion guard,** kept while tests are deliberately cut, so a module's tests cannot go wholesale unseen, and removed when the cut ends.
  - **A floor per module,** set near each module's measured coverage and re-derived at each review of the suite (`codebase_review.md` § 10.B), where a module's tests must not thin unseen.

  A single fixed floor set well under measured coverage forces no test on any change. Of three repositories measured, one held a 93% floor at 97.66% coverage and another an 80% floor on a module about 20 points above it, and neither floor ever bound; the third held 97% with no floor at all. A repository that kept a fixed floor before its profile records it as one: its number set by hand and moved only by a new ADR. Phase 10 sets it beside measured coverage and names it where it forces no test.

  The ADR holds the shape, the rule that sets a floor's number and where the gate reads it, never the number: that lives once, where the gate reads it, with the measured coverage and the date beside it, and moves only by the rule, or by a new ADR. A change that falls below a floor adds tests, never lowers it.
- **Layout.** By role: journeys through real wiring with fakes only at external I/O, invariant checks, and focused unit tests for pure logic and storage. Or a mirror of the source tree, one test file per source file, which finds a file's tests in one jump but grows suites per file rather than per behaviour. In one repository a mirror's suites each mocked the layers beside them, so nothing tested the joins between them, and two of an independent audit's defects sat at such joins.
- **Harness.** What a test may fake and what always runs real: the database, the filesystem, an external API, the clock. On a desktop or CLI app, *Tests never touch the user's data* is part of it.

No shape is the default yet: the evidence so far favours no floor, with coverage reported for information only.

### Tests never touch the user's data

On a desktop or CLI app, the developer's machine is also a user's: their settings, secrets and install sit next to the code. Make isolation structural, not careful. One place names the data folder, with an environment variable to point it elsewhere; nothing the test framework can start (an app object, a startup window) opens the real one on its own; tests and harnesses get temp folders, and a run of the app itself sets the variable. A check that installs the app refuses where the app is already installed, since installers register per user, not per folder.

---

## Source-of-truth files

Every new project should have these on day zero. Each one has a single job; resist the urge to merge them.

| File                                                             | Purpose                                                                                                                                              | Single source of truth for  |
| ---------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------- |
| `README.md`                                                      | Front page for anyone landing on the repo: what the project is, how to install it, where to find more; how to use it, until that outgrows a minute's read. | Project identity            |
| `CHANGELOG.md`                                                   | What changed between releases, grouped Added/Changed/Fixed/Removed.                                                                                  | Release history             |
| `CONTRIBUTING.md`                                                | Setting the repository up, the release checklist and hotfixes; branching and commits are `AGENTS.md`'s.                                              | Setup and releasing         |
| `LICENSE`                                                        | Legal terms of use. MIT/Apache-2.0/BSD for OSS, or an "All rights reserved" notice for closed-source.                                                | Legal                       |
| `.env.example`                                                   | Every environment variable the app reads, grouped Required/Optional, with inline comments on where to obtain each value. Never commit a real `.env`. | Runtime configuration shape |
| `.gitignore`                                                     | What never enters git: secrets, build artifacts, venvs, caches, IDE config.                                                                          | Repo hygiene                |
| Package manifest (`pyproject.toml`, `package.json`, `go.mod`, …) | Dependencies, tooling config, linter/formatter rules, **the version number**.                                                                        | Build, deps, version        |
| `Dockerfile`                                                     | How to build a runnable container image.                                                                                                             | Build recipe                |
| `docker-compose.yml`                                             | How the container runs in context (volumes, network, sidecars, resource limits).                                                                     | Runtime topology            |
| `.pre-commit-config.yaml`                                        | Local git hooks: the fast checks CI runs, and the suite too where people push to the integration branch by hand.                                     | Local hooks                 |

### The version number lives in exactly one file

Pick one file as the version source of truth. Every other place (CHANGELOG, Docker image tags, `/health` endpoint, release workflow) reads from it. Examples:

- Python: `packages/core/__init__.py` → `__version__ = "1.2.3"`
- Node: `package.json` → `"version": "1.2.3"`
- Go: a `const Version = "1.2.3"` in a dedicated `internal/version` package, or a `-ldflags` injected value at build time
- Rust: `Cargo.toml` → `version = "1.2.3"`

Your CI reads from it. Your runtime `/health` endpoint reads from it. When you bump the version, you bump *one file*, not four.

### CHANGELOG style: one claim per entry, user-visible only

`CHANGELOG.md` is for humans scanning what changed between versions, not a commit log or a release-notes draft. Keep it scannable or it becomes noise nobody reads.

- **One claim per entry, at most 120 characters before the `(#N)`.** "One line" is a format rule and constrains nothing, so give it a number. A semicolon or dash welding a second claim means two entries sharing the issue ref, not a longer one — split, never trim until it fits. If it needs a paragraph, the paragraph belongs in the linked issue/PR, not the CHANGELOG.
- **Derive the cap from your own history rather than adopting 120.** Measure entry length excluding the trailing `(#N)`, and split the corpus on whether an entry welds a second clause. In the project this was derived from, 80% of 686 shipped entries carried no `;` or dash and sat at a median of 104 characters; the welded fifth ran 30-45 longer, and every entry that read as "too long" was in it. The cap is a detector for the welding — set it just above where your single-claim population already lives.
- **User/operator-visible only.** New command, new env var, changed default, observable behaviour, user-visible fix — yes. Internal refactors, renames, new log fields nobody consumes — no. The diff and the commit log already cover those.
- **Reference the issue/PR** (`- Fix X (#42)`). Details, rationale, and migration prose live there.
- **Group under Added / Changed / Fixed / Removed once per version.** Collapse adjacent `### Changed` blocks — one per section per release.
- **No rationale prose.** "In production this lands at…" and "we did this because…" belong in the commit message, PR description, or deployment guide.

The payoff: the `[Unreleased]` section stays short enough that a maintainer can read it in ten seconds when cutting a release, and release notes on GitHub are something users actually skim. Expect the entry count to rise when you adopt the cap — splitting welded entries trades fewer, denser lines for more lines that each scan, which is the whole point.

### Expose a version probe

For long-running services, expose `GET /health` that returns JSON including the running version. This turns "did my deploy actually land?" from a guess into a single `curl`. One of the cheapest, highest-leverage habits you can adopt.

```
{ "status": "ok", "version": "1.2.3", "uptime_seconds": 12847 }
```

For non-service projects, the equivalent is a `--version` flag (CLI), an About dialog (desktop), or a settings screen entry (mobile) — same idea, different surface. Whatever your shipping unit is, give the user a way to ask "what version is this?" and have it read from the single source of truth.

---

## Branching model

One long-lived branch, `main`, and two events kept apart: a task **lands** on `main`, and nothing deploys; a **release** is a version-bump commit on `main`, reviewed, then shipped by the release workflow, which creates the tag `v<version>`. Short-lived branches come off `main` and go back into it.

- **`main`** — the default branch on GitHub, where every task lands, and the record of every release: its tags are what shipped, and after `git fetch --tags` (the release workflow makes the tags on GitHub), `git log $(git describe --tags --abbrev=0)..main` is what has not. **The same lint + test gate as CI runs locally before any push lands** — the gate the task workflow runs, or the pre-push hook where people push to the integration branch by hand — so it is safe to commit directly here; CI re-runs on every push to `main` and on PRs as a backstop.
- **feature branches** — optional, branched from `main`, named by the AGENTS template's prefixes. Used only when the change warrants them (see below).
- **hotfix branches** — `hotfix/<name>`, cut from the last release's tag when a production fix cannot wait for what `main` holds (*Release process*).
- **Commit messages** — [Conventional Commits](https://www.conventionalcommits.org/), whose conventions the AGENTS template states: squash-merge titles inherit their quality from them.

### Pick the flow that matches the situation

Your default flow depends on team size and the nature of the work. For a **solo developer (especially one working through AI assistants)**, most work should land on `main` directly — the PR ceremony is pure overhead when there's nobody else to review and the same gate as CI already runs locally before each push: lint, the tests and any coverage floor. For a **team or open-source project**, feature branches become the default because the PR *is* the review surface.

Either way, feature branches remain the right call for specific kinds of work, and automating them brings the cost down to near zero.

### Solo + AI-assisted flow

For everyday work — small features, fixes, docs, chores — commit directly to `main`:

```
git checkout main
git pull
# ... work, commit ...
git push
```

The gate runs the identical lint, format-check, and test commands (with any coverage floor the testing profile keeps) that CI runs, on the tree before it is pushed: the kit's skills run it before the work round, before they land, and again on a tree rebased when a push is refused. So every push the skills make has already cleared the CI gate locally, and the pre-push hook keeps the fast checks rather than running the suite a second time on the tree the gate just read; where people push to the integration branch by hand, the hook runs the suite too. CI itself re-runs on the push, and the kit's complete skill waits on that run and holds the task when it fails: CI alone reads a clean checkout on a fresh resolve, which catches the dependency breaks every local run passes. A push ships nothing: a release goes out only through the release workflow, dispatched on a reviewed commit (*Release process*). Broken commits on `main` are a fix-forward or `git revert` problem, not a crisis — nothing is deployed.

The gate is the mechanical check; the read is the two review rounds of `task_review.md` (beside this playbook in the kit), by reviewers with no author context, so what a gate cannot check is read before the maintainer reads anything.

### Feature-branch flow (escape hatch for riskier work)

Use a branch when the change is:

- **Multi-commit** and should land atomically on `main`
- **Risky or invasive** (schema migrations, auth, payments, cross-cutting refactors)
- **Spanning multiple sessions** — save progress on a branch without polluting `main`
- Something you want to **review as a diff** before merging
- Something that benefits from a **PR description as a mini-changelog**

When those apply, automate the flow end to end: AI assistants can drive it whole, in about thirty seconds per feature. The kit's complete skill runs it: the PR, the merge once every check passed, and the merged branch deleted on both ends, since a branch listed by `git branch` is either active work or it shouldn't exist.

### Team / open-source flow

Once you have more than one contributor, invert the defaults: **feature branches become the default** and direct commits to `main` stop. The PR is the review surface; you don't want two people stomping on each other in a shared branch. Route all normal work through branches so the PR-triggered CI run is the single gate of record; contributors who can't be trusted to keep pre-push hooks installed should not be direct-committing to `main` anyway.

### Why not deploy every merge?

GitHub flow — every merge to `main` deploys — is excellent once you have:

- A test suite you trust to catch regressions immediately.
- Feature flag infrastructure.
- Observability to catch production issues fast.

Until then, a release as an event of its own costs one dispatch and buys a batch reviewed as a whole, a paid check before shipping, and a deploy nobody starts by accident. A second long-lived branch that deploys on merge buys the same separation at a price: a release PR, a fast-forward back after every release, a forward-merge after every hotfix, and guards for a branch that a private repository on the free plan cannot protect.

---

## Release process

Codify release as a numbered checklist in `CONTRIBUTING.md`. Not "the maintainer knows how" — a literal numbered list anyone on the team could execute.

Use [Semantic Versioning](https://semver.org): `MAJOR.MINOR.PATCH`, picked by what landed since the last tag.

The checklist itself, the hotfix variant included, is the CONTRIBUTING template's § Releasing and § Hotfixes, which a repository fills in for its own build and deploy. Why it runs that way:

- **Plan by Ready's order, ship what has landed.** On a board, triage moves an issue from `Backlog` to `Ready`, in order, and the top card is next; without one, the open issues are the plan (*Project board*). A release ships whatever has landed since the last one, with no list of its own to keep. Where a release's scope is fixed outside the project, a milestone holds it (*GitHub tracking setup*, *Milestones*).
- **The release is a reviewed commit.** The version bump and the dated CHANGELOG land on `main` like any other commit, and the review reads the compare link from the last tag to that commit. A correction lands on `main`, and the review reads the new head, its CHANGELOG entries moved into the release's section by one more commit, so none ships still saying it waits (`lifecycle unreleased <sha>` names them).
- **A dispatch ships, and only the reviewed commit,** so nothing ships that the review did not read, and a failed release leaves no tag (*CI/CD recipe*, `release.yml`).
- **What the dispatch's CI will read is read before the bump.** `release.yml` calls `ci.yml` under the dispatch's event, so a job keyed to the event can read more there than on a push: gitleaks-action reads a push's commits, and the whole history under a dispatch. The checklist runs that job's check at the dispatch's reach, with the version and config the job uses, before the bump, and what it finds lands before the review: a secret is rotated and allowlisted (*Secret rotation*). Found at the dispatch instead, its fix moves the branch past the reviewed commit.
- **An assistant stops before the dispatch.** It is irreversible and deploys to production, so an AI agent drafts, pushes the release commit, surfaces the compare link, and waits for explicit approval; a prior "do the release" does not reach it. The AGENTS template states it as a gate.
- **A hotfix ships from its own branch.** Cut from the last release's tag while `main` holds unreleased work, it is released from the branch, then merged into `main` with a merge commit, never squashed, so the tag stays in `main`'s history and the next release's compare starts after it. With nothing unreleased on `main`, a fix is an ordinary task and an ordinary patch release.

---

## CI/CD recipe

Three workflows. Each has one job.

### 1. `ci.yml` — run on every PR and on `main`

Triggered by `pull_request` plus `push` to `main`. Feature-branch pushes already fire the PR-triggered run (no duplicates); the `main` push trigger is the backstop for the direct-commit flow — without it nothing independently re-checks `main` until the release, and a machine with stale or missing hooks goes unnoticed for weeks.

```
name: CI
on:
  pull_request:
  push:
    branches: [main]
  workflow_call:     # lets release.yml reuse this
concurrency:         # by ref: a push's run and a PR's run never cancel each other
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

Jobs: install deps, lint, format check, type check (if applicable), tests with any coverage floor the testing profile keeps, and a secret scan where the repository runs one in CI. Nothing else belongs here.

A secret scan in CI reads commits — the push's, the pull request's, or all history — never the commit hook's scan of the staged diff run through the hook manager, which finds nothing staged in a CI checkout. A scan of the push's commits may leave unread those of a push whose run a later push cancelled: only a full-history scan is sure to read them, the release's (*Release process*) or the code review's.

### 2. `release.yml` — run on a dispatch, on the reviewed commit

Triggered by `workflow_dispatch` alone, with the commit the release review read as its input: no push, tag or merge ships anything. Before it builds, it refuses a ref other than `main` or a hotfix branch, a head other than the reviewed commit, and a version tagged already; then it reuses `ci.yml` via `workflow_call`, builds, ships, and creates the tag last, so a failed release leaves no tag. The refusal steps keep the names below: `lifecycle release` reads them to say why a release was refused. On a Windows runner each refusal step sets `shell: bash`: the default pwsh cannot run them, so they would fail on every run, and `lifecycle release` would read that as a moved branch. `ship` reads the live branch head and tags again before it builds: a re-run keeps its first dispatch's head and inputs, and re-running only the failed jobs skips `refuse`, so without that second read a re-run of an old failed run would deploy over a newer release. One release runs at a time, never cancelled: a second dispatch waits for the first, then meets its tag.

```
name: Release
on:
  workflow_dispatch:
    inputs:
      commit:
        description: The commit the release review read, as a full SHA
        required: true
concurrency:         # one at a time, never cancelled: a second dispatch waits, then meets the tag
  group: release
  cancel-in-progress: false
jobs:
  refuse:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    outputs:
      version: ${{ steps.version.outputs.version }}
    steps:
      - uses: actions/checkout@v4
      - name: Refuse a ref other than the integration or a hotfix branch
        run: |
          case "$GITHUB_REF" in
            refs/heads/main | refs/heads/hotfix/*) ;;
            *) echo "::error::$GITHUB_REF is not main or a hotfix branch"; exit 1 ;;
          esac
      - name: Refuse a head the review did not read
        env:
          REVIEWED: ${{ inputs.commit }}
        run: |
          if [ "$GITHUB_SHA" != "$REVIEWED" ]; then
            echo "::error::the branch moved since the review: its head is $GITHUB_SHA"; exit 1
          fi
      - name: Read version
        id: version
        run: echo "version=$(<command to extract version>)" >> "$GITHUB_OUTPUT"
      - name: Refuse a version released already
        env:
          VERSION: ${{ steps.version.outputs.version }}
        run: |   # exit 2 is "no such tag"; anything else, a failed read included, refuses
          git ls-remote --exit-code --tags origin "refs/tags/v$VERSION" > /dev/null && found=0 || found=$?
          if [ "$found" -ne 2 ]; then
            echo "::error::v$VERSION is tagged already, or the tags could not be read"; exit 1
          fi
  ci:
    needs: refuse
    uses: ./.github/workflows/ci.yml
  ship:
    needs: [refuse, ci]
    runs-on: ubuntu-latest
    permissions:
      contents: write
      packages: write
    env:
      VERSION: ${{ needs.refuse.outputs.version }}
    steps:
      - uses: actions/checkout@v4
      - name: Refuse a head the review did not read
        env:
          REVIEWED: ${{ inputs.commit }}
        run: |
          LIVE=$(git ls-remote --exit-code origin "$GITHUB_REF" | cut -f1) || { echo "::error::$GITHUB_REF could not be read"; exit 1; }
          if [ "$LIVE" != "$REVIEWED" ]; then
            echo "::error::the branch moved since the review: its head is $LIVE"; exit 1
          fi
      - name: Refuse a version released already
        run: |   # exit 2 is "no such tag"; anything else, a failed read included, refuses
          git ls-remote --exit-code --tags origin "refs/tags/v$VERSION" > /dev/null && found=0 || found=$?
          if [ "$found" -ne 2 ]; then
            echo "::error::v$VERSION is tagged already, or the tags could not be read"; exit 1
          fi
      - name: Login to registry
        uses: docker/login-action@v3
        with: { registry: ghcr.io, username: ${{ github.actor }}, password: ${{ secrets.GITHUB_TOKEN }} }
      - name: Build and push
        uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: |
            ghcr.io/<owner>/<repo>:latest
            ghcr.io/<owner>/<repo>:${{ github.sha }}
            ghcr.io/<owner>/<repo>:v${{ env.VERSION }}
      - name: Deploy
        # SSH into VPS, `docker compose pull && up -d`, wait for healthy, verify /health version
      - name: Tag and publish the release
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh release create "v$VERSION" --target "$GITHUB_SHA" --title "v$VERSION" --notes-file <the version's CHANGELOG section>
```

For an artifact released through GitHub Releases — a desktop installer under an auto-updater, a package a registry takes from the release — publishing is the ship: build, smoke-install from the build, then publish with the tag in one step, so a failed smoke check leaves nothing tagged or published.

Three image tags on every deploy: `latest`, the git SHA, and `v<version>`. SHA tags give you exact-commit rollback; version tags give you human-readable rollback. Document the actual rollback procedure in the deploy guide and run it once before you need it: put the previous image back, or release a revert as a patch.

**A rollback lasts until the next release, not one command.** Every later command that recreates the container — a restart that reloads `.env`, a restore, a key rotation — recreates it from the tag the compose file names, so a tag given on one command line (`IMAGE_TAG=<sha> docker compose up -d`) is silently undone by the next of them. Move the default tag in the registry instead, from wherever the registry can be written (`docker buildx imagetools create -t <image>:latest <image>:<sha>`), then run the deploy's own `docker compose pull && up -d` and its version check: every later pull and recreate, on this host or a rebuilt one, gets the previous image, and the next release's push moves the tag on with nothing to clear. An operator who can only pull retags it on the host instead (`docker pull <image>:<sha> && docker tag <image>:<sha> <image>:latest`, then `docker compose up -d` and the same version check). That holds only until something pulls the tag, which brings the rolled-back release back: a bare `docker compose pull`, `up --pull always`, a rebuilt host, or `pull_policy: always` on the app's service, which pulls it back at the retag's own `up`. Until the next release, a sidecar is pulled by its service name. The rehearsal rolls back, recreates the container as a restore would (`docker compose up -d --force-recreate`) and checks that `/health` reports the previous version, then rolls forward the same way and checks that it reports the current one.

**Smoke check is not optional.** After `docker compose up -d`, the workflow should:

1. Poll the container's health status until `healthy` or timeout.
2. Call `/health` and assert the reported version matches the expected version.
3. Fail the workflow (and the deploy) if either check fails.

A deploy that silently half-landed is worse than a deploy that obviously failed.

### 3. `codeql.yml` — security scanning (public repos only)

CodeQL catches the "I accidentally introduced a SQL injection" class of bugs without you thinking about it. It's free for public repos; on private repos it requires the paid GitHub Code Security add-on (the former GHAS), sold only on organization Team/Enterprise plans. **On private personal repos it's not available** — the workflow will run but SARIF upload fails. Skip this file on private personal projects; add it the day the repo goes public or moves to an org with Code Security.

---

## Pre-commit: local == CI

Pre-commit hooks are wasted potential if they run different commands than CI. Make them identical: each check the hooks share with CI runs CI's own command, and the gate runs everything CI runs on the tree. The commit stage's hygiene checks (whitespace, config files, large files) and its scan of the staged diff are its own, outside that rule, and CI's scan of commits (*CI/CD recipe*) is CI's, outside the gate.

Two stages:

| Stage                          | What runs                                                                                                                                                                  | Why                                                                                                                 |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `pre-commit` (on `git commit`) | Fast things: lint, format, trailing whitespace, YAML check, large-file check, **secret scanning**.                                                                         | Keeps the commit loop snappy. Catches obvious problems before they enter history.                                   |
| `pre-push` (on `git push`)     | Whole-tree things: lint, format check, type check; the **full test suite, with any coverage floor CI enforces**, only where people push to the integration branch by hand. | Where the kit's skills push, the gate ran the suite on this tree just before, and CI reads the pushed commit after. |

**The suite runs once locally per tree.** The gate runs it before the push and CI after; a hook that runs it again on the tree the gate just read adds a full run to every push and finds nothing. Keep it in the pre-push hook only where people push to the integration branch by hand, outside the kit's skills: there the hook is the only local run before the push.

**Keep the gate fast.** Every landing pays its wall time. Run the suite across worker processes (pytest-xdist, Jest's workers), in CI too with the worker count sized to its runner, and hunt the costs every test pays: a template engine or schema rebuilt per test, a live network call a mock missed.

**Clear git's environment where the suite starts.** A git hook exports the variables that let the commands in it find the repository, `GIT_DIR` among them, and from a linked worktree that path is absolute. A test that makes a scratch repository then runs `git init` on the real one, which comes out bare, and every checkout fails far from the cause. Before any test runs, clear what `git rev-parse --local-env-vars` lists, as githooks(5) advises for a hook that runs git elsewhere.

**Pin each tool once.** A hook manager that pins its own tool version — pre-commit's `rev:`, a lockfile under husky/lefthook — is a second pin beside whatever CI installs. Two pins drift on the next bump, and the failure reads as a broken CI rather than version skew: the commit hook reformats a file one way, CI's `--check` rejects it. A test asserting that the two agree does not survive Dependabot, which bumps each ecosystem in its own PR: every release of the tool arrives as two PRs that each fail the assertion.

**Let CI run the hooks.** CI calls the hook manager's own hooks — `pre-commit run <hook-id> --all-files` — and leaves the tool out of its own install, so the hook's pin is the only one and a bump lands as one PR (`pre-commit` is a Dependabot ecosystem). Keep `--all-files` in local runs too: without it, pre-commit stashes unstaged edits and checks only what is staged. A hook that reads only the staged diff, the secret scan's among them, finds nothing in CI: there the scan runs by a step of its own (*CI/CD recipe*), whose pin of the scanner is a second one beside the hook's, so a bump moves both.

**Secret scanning** (e.g. [gitleaks](https://github.com/gitleaks/gitleaks)) on `pre-commit` is the cheapest credential-leak prevention you can buy. Your `.env` is gitignored, but accidents happen — a secret pasted into a doc example, a config file with a real token committed because you forgot `.gitignore`. A 200ms hook catches all of them, on the machines where it runs.

**A check that skips says so.** A hook that runs a tool only where the machine has it — `if command -v gitleaks` — prints, on every run where the tool is missing, a line naming it and saying its check did not run: a scan that skipped in silence reads exactly like one that ran clean. A hook manager that hides a passing hook's output is set to show that hook's (pre-commit: `verbose: true`). Local setup installs every tool the hooks call that the hook manager does not install itself (`CONTRIBUTING.md` § Local setup), and where an assistant makes the commit, its report carries the line.

---

## User-facing surface foundation

Applies to any surface a human drives — web, desktop GUI, terminal UI — and even a plain CLI, which still has a design language: command/flag naming, output modes, color and symbol scheme, error + exit-code shape. Skip only for a truly headless service. The principle is surface-agnostic:

**Set the foundation before you build screen 2.** Conventions cascade; screens don't. Deciding the tokens and the canonical patterns up front costs an afternoon and propagates for free; retrofitting consistency across a dozen screens later costs a dozen times more.

In order:

1. **Pick the framework + a component/widget vocabulary** so you inherit accessible, themeable primitives instead of hand-rolling them (record the choice in an ADR). Web → a CSS/component library; desktop → a widget toolkit (Qt, Tauri, …); TUI → Textual / Bubble Tea / ratatui; CLI → an arg parser + an output/formatting helper.
2. **Set the tokens once, centrally**, so a change cascades. What "tokens" are depends on the surface:
   - *Web / desktop / TUI:* two font families at most (one UI, one mono for ids/numerics), semantic color tokens only (no raw hex), light + dark from day one, one spacing rhythm — in a theme/config file.
   - *Plain CLI:* consistent verb/flag naming, a small fixed set of output modes (human · `--json` · `--quiet`), one color-and-symbol scheme, a uniform error + exit-code convention.
3. **Don't build a design system.** At a handful of screens and one maintainer, a token package / Storybook / style crate costs more than it returns. Treat your stylesheet (or output helpers) as the de-facto system and write a one-page **design-language reference**: the component/output inventory, how each kind of data is rendered (ids, timestamps, money, counts), and the one canonical pattern per job (destructive confirm, empty state, pagination/scrolling, status indicator). Revisit only when the screen count doubles or a second surface appears.
4. **Enforce it in the agent contract, not just the doc.** Add a rule to `AGENTS.md` that *any* UI edit conforms to the reference — reuse what ships, don't introduce a parallel variant. A doc is advisory to a model; a first-read MUST-rule holds the line. The only hard guarantee is a lint, usually over-engineering at this size.
5. **Design every change to what a screen shows on a canvas** the assistant draws in the same session as the code (any canvas it can draw on and publish from; richest for web and desktop, thinner for TUI/CLI). The maintainer approves the drawing before code, and the build treats it as a strong draft, not a spec (reconcile invented data/backend assumptions, reuse your shipped primitives over its near-duplicates, drop embellishments).
   - A line of copy is drawn too: a look agreed in words can still look wrong, so the drawing is approved with the change's plan. A change that leaves the look alone goes straight to the code.
   - Where the canvas keeps a file per screen, **pair them in one table** — a row per shipped screen naming its design file and the sources that decide what it draws — and hold it with a test: every screen has a row, and no two rows claim the same screen. It costs a line at screen 2, and it is what stops a change to one screen becoming a second design file for it (`design_workflow.md` § *Round*).
   - **Arrange the canvas by surface from the first round** — a page per screen with its states grouped by the region they change, one for the foundations, one for the round that's open — and keep its notes to what a reader would otherwise get wrong. History stays in the canvas's versions and the tracker, so the layout never grows a row per round (`design_workflow.md` § *Round*).

The design language has a lifecycle, not just a document. Keep `design_workflow.md` (the *how* — found the foundation before screen 2, codify every design round back into it, evolve it on a trigger) alongside `docs/guides/design_language.md` (the *what* — the resolved tokens, components, and patterns). The same shape applies to a Textual/ratatui TUI or a Qt/Tauri desktop app.

Once shipped, the surface gets audited periodically against this foundation by three complementary passes: `ia_review.md` settles the structure (which screens and messages exist, what each shows, where each fact lives), `ux_review.md` walks the journeys for friction and bloat, and `design_review.md` — the runnable pass `design_workflow.md` triggers — establishes or evolves the visual system itself when the surface has outgrown the foundation set here.

---

## Documentation layers

Each document answers a different question. If two docs are answering the same question, merge them. If one doc is answering three questions, split it.

| Layer            | File(s)                  | Answers                                                                                 |
| ---------------- | ------------------------ | --------------------------------------------------------------------------------------- |
| **Entry**        | `README.md`              | "What is this? How do I install it?" — and "How do I use it?" until the user guide splits off |
| **User guide**   | `docs/guide.md`          | "How do I use it?" — every task, setting and error path, in the order of the user journeys |
| **Contribution** | `CONTRIBUTING.md`        | "How do I set it up and release it?" — setup, the release checklist, hotfixes          |
| **History**      | `CHANGELOG.md`           | "What changed between versions?"                                                        |
| **Vision**       | `docs/product/vision.md` | "What problem does this solve? Who is it for? What does success look like?" — owns the CUJ inventory |
| **Research**     | `docs/product/competitors.md`, `docs/product/feasibility.md` | "What exists already, and how do we compare?" · "What did we learn about building it?" — started in the gauntlet; the comparison stays living, the feasibility record feeds ADRs and architecture |
| **Architecture** | `docs/architecture/architecture.md` | "How does the system work?" — components, data flow, how configuration is wired. One file until it outgrows itself |
| **Guides**       | `docs/guides/*.md`       | "How do I do X?" — deploy, add a provider, extend a capability                          |
| **Decisions**    | `docs/adr/NNNN-title.md` | "Why did we do it this way?" — one ADR per significant choice, numbered, status-tracked |

### `vision.md` is seeded, not written

It is started in the gauntlet — the problem and the CUJs in Phase 1, the scope and the IA in Phase 2, the bet (appetite, cost ceiling, kill criteria) in Phase 4 — so graduation copies nothing into it, and `IDEA.md` freezes beside it as `docs/product/idea.md`, the never-edited origins artifact. The first UX review builds its **CUJ inventory** on those CUJs (`ux_review.md` § CUJs); a project that skipped the gauntlet creates them there. One living file owns product intent end-to-end; the frozen one remembers where it came from. Don't add a separate requirements doc — that's `roadmap.md` with a different name; tracked work lives in issues, scope history lives in the CHANGELOG and the tags.

### ADRs deserve a special note

[Architecture Decision Records](https://adr.github.io/) are the single highest-leverage documentation habit. One file per significant decision, structured as:

```
# NNNN. Title

## Status
Proposed / Accepted / Superseded by NNNN / Deprecated

## Context
The forces at play. What constraint, pain point, or requirement triggered this?

## Decision
What did we actually decide?

## Consequences
What does this make easier? What does it make harder? What did we give up?
```

Write one when you make a non-obvious technical choice. Future-you (and any new contributor) will thank you. Suggested first ADRs to write: storage choice, deployment platform choice, auth model.

### `docs/README.md` as navigation hub

A short index file in `docs/` that tables the other docs with a one-line "what's in it" summary. Keeps the layering explicit — anyone landing in `docs/` can orient in ten seconds.

### The front page stays short

The forge renders `README.md` as the repository's front page, and a visitor decides there what this is, whether it fits, and how to get it. Keep it to a minute's read: a one-line pitch; a demo (a screenshot, GIF or short video where the product has a surface, a minimal example where it's a library); what it does, in a few bullets; install, in a few steps; links onward. While the whole user doc fits that minute, it can live in the README. Once it doesn't, everything past install moves to `docs/guide.md`, ordered by the user journeys, and the front page links to it. A demo is a doc too: a visible change to what it shows means capturing it again.

### Translations come as twins

When users read more than one language, translate the user-facing layers, the front page and the user guide, as twins beside the original: `README.ru.md`, `docs/guide.pt-BR.md`. Contributor, architecture and decision docs stay in the working language. Each page links its other languages on its first line, because the forge shows `README.md` to everyone. A change to one page updates every twin in the same commit, and a twin names controls by the product's own localized labels, so a reader finds on screen what the page says. A docs site (Pages, MkDocs, Docusaurus) can wait until a guide outgrows one file per language or needs search; its i18n folders keep the same rule.

### Doc maintenance is part of Definition of Done

Documentation drift is the single most common way a well-organized project turns into an unreadable one. The cure is a rule, not discipline: **every code change that makes an existing doc wrong updates that doc in the same commit.** Deferred doc updates rot; a doc that lies is worse than a doc that's missing.

Write the mapping down where it's read on every change: `AGENTS.md`. The template (`agents_template.md`) ships the standard **change → required doc** table pre-filled — that copy is the operative one; extend it there, not here. The shape, compressed: new env var → `.env.example` + the user doc (the README, or the guide once split, with its twins); new component or changed data flow → `docs/architecture/architecture.md`; non-obvious decision → new ADR; any user-visible change → `CHANGELOG.md`; a process change → `AGENTS.md`, or `CONTRIBUTING.md` for setup and releasing, and a pattern reusable across projects is filed with `lifecycle gap`.

What to verify before a task is called done is the AGENTS template's Definition of Done, item 5; a reusable *pattern* is filed with `lifecycle gap` by `task_review.md` § Developer rules, so future projects inherit it.

### AI agent instructions

If you use AI assistants to write code (Claude Code, Antigravity, Codex, Cursor, Gemini CLI, Copilot), codify the rules once in a file assistants will read. `AGENTS.md` has become the cross-vendor standard, and Claude Code reads it natively too (v2.1.277+):

| Tool                                                          | File it reads                                  |
| ------------------------------------------------------------- | ---------------------------------------------- |
| Claude Code / Antigravity / OpenAI Codex / Cursor / Windsurf / Gemini CLI / Copilot / most newer tools | `AGENTS.md` (cross-vendor standard) |
| Aider                                                         | `CONVENTIONS.md` (passed via `--read`)         |

**Pattern:** put the canonical rules in `AGENTS.md` at the repo root, and nothing beside it. Claude Code reads `AGENTS.md` only while no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` sits in the working directory or above it — any one of them switches it to `CLAUDE.md` only — so don't add one. Claude-only additions go in `.claude/rules/`, which loads alongside `AGENTS.md`. Antigravity reads `AGENTS.md` and `GEMINI.md` cumulatively, so keep canonical rules in `AGENTS.md` alone rather than duplicating them into `GEMINI.md`. A session that can't read `AGENTS.md` directly (an older Claude Code, or its built-in AGENTS.md plugin turned off) needs a one-line `CLAUDE.md` containing `@AGENTS.md`. Tool support shifts quarterly — when adopting a new assistant, check its current docs for which file it reads.

**What belongs in the rules file** (keep it under ~200 lines — longer files get ignored by humans and models alike):

- Branching model and commit conventions
- Code layout rule (transport vs logic split; what can import what)
- Testing expectation (the testing profile's ADR: coverage, layout, harness; what a test is written for)
- Versioning rule (where the version string lives; don't duplicate)
- Documentation sync rule (change → required doc mapping; the Definition of Done)
- Security rules (secrets, non-root containers, least-privilege workflows)
- A "What NOT to do" section for the most common violations
- Pointers to `CONTRIBUTING.md` and this playbook for detail

**What to leave out:** long prose, justifications, history. The rules file is an operating contract; the rationale lives in this playbook and the ADRs.

**Starting point:** `agents_template.md` (beside this playbook in the kit) is a copy-and-fill skeleton with the cross-project essence of these rules pre-filled. Drop it in as your new repo's `AGENTS.md`, replace the `{{placeholders}}`, prune the project-type-specific lines, and you have a working operating contract in ten minutes.

**The lifecycle kit carries the mechanics.** The method these guides describe ships with its machinery as the lifecycle kit (`orwir/lifecycle-kit`): the guides are served from the installed kit, never copied; the `lifecycle` command brings a repository's templates and settings up to a new release, moves board cards into a column in the order given, at its top or after a card already there, ships a reviewed commit through the release workflow and watches the run, files a gap in a guide where its finder can write, and says what a repository needs before its next task; the kit's skills run the review rounds, the close-out and the release for any agent that loads Agent Skills. A new project turns it on at day zero:

- `.lifecycle.toml` at the root names its integration branch, its board where it keeps one, the gate's commands (everything CI runs on the tree: lint, format, any type check, the suite and any coverage floor, never the hooks' subset), release workflow, its test suite's roots and review lenses — the structured values the skills read. Everything else they need stays in `AGENTS.md`.
- The kit's upgrade skill makes the first move: it compares any guide named like one of the kit's, runs `lifecycle upgrade --adopt` (which deletes each copy that is the kit's text, keeps the rest for the comparison, and writes `.lifecycle.lock`, the release and the text of each template the repository follows), ports the templates and makes every upgrade step up to the installed release.
- The agent's adapter: for Claude Code, the kit's marketplace and plugin turned on in the committed `.claude/settings.json`; for Antigravity, the global plugin in `~/.gemini/config/plugins/lifecycle`, by the kit's `docs/guide.md` (*Put a repository on the kit*).

---

## GitHub tracking setup

Issues are the single source of truth for *tracked work*, ordered on a project board where the repository keeps one (*Project board*). The `roadmap.md` file in your repo is a lie within a week. The issue list isn't.

### Label taxonomy

Three axes, orthogonal. Every issue gets one `type/…`, one `priority/…` (priority may be omitted for backlog-aged items), and one `area/…` when one fits — create the area label first if it's new.

| Axis          | Labels                                                                 | Purpose                   |
| ------------- | ----------------------------------------------------------------------- | ------------------------- |
| **type/**     | `type/feature`, `type/bug`, `type/refactor`, `type/docs`, `type/infra` | What kind of work?        |
| **area/**     | `area/api`, `area/db`, `area/ui`, `area/deploy`, … (invent as needed)  | Which part of the system? |
| **priority/** | `priority/tier-1`, `priority/tier-2`, `priority/tier-3`                | How urgent?               |

Avoid `good-first-issue`, `help-wanted`, `wontfix` noise until you have contributors who need them.

### Milestones

None by default. The plan is Ready's order where the repository keeps a board, and its open issues where it keeps none (*Project board*); a release ships what has landed, and the record of what shipped where is the CHANGELOG, whose entries cite their issues, and the tags. A milestone kept beside the board is a second plan, and the two drift apart: scope gets moved out of it at every release.

A milestone earns its place where something outside the project fixes a release's scope, and the maintainer chooses one: a store submission, an event's demo, a v0.1 whose date someone else set. It then adds two steps to the release checklist in `CONTRIBUTING.md`, each for a release a milestone names and no other: before the bump, confirm it is clean (`gh issue list --milestone v<X.Y> --state open` returns nothing; close or move out the rest), and after the ship, close it; the dispatch step's recheck of a moved branch checks that milestone again. A hotfix skips both, since the milestone holds the unreleased work, and the checklist's § Hotfixes says so beside them.

### Project board

A board earns its cost where the open issues outnumber what the maintainer holds in mind, or more than one person works on the repository. Otherwise leave it out, and `[board]` in `.lifecycle.toml` with it: the open issues are the plan, and nothing in the kit needs a board. A board whose Ready stays empty mirrors issue state and earns nothing.

Use GitHub Projects v2 with a Status field, standardized at four columns: `Backlog → Ready → In Progress → Done`. Backlog = captured, not triaged; Ready = triaged and ordered, the top card next, so its order is the plan; In Progress = actively worked; Done = closed, landed or not planned. Review state lives on the PR itself, not the board — a separate `In Review` column just goes stale. No custom fields by default: a field nobody sets is noise on every card.

`lifecycle board setup` makes a board in one pass, or fixes one in place: it writes the four Status options, keeping each existing option's id, links the repository and adds its open issues, and makes a view named Board whose columns are the four where no board-layout view takes its columns from Status, since a new board holds only a table view, "View 1". It then names each built-in workflow to turn on or to confirm in the web UI, since no API creates or turns on a workflow, or reads its value, and the renaming of "View 1" to Table, since no API renames a view. An open issue goes in Backlog, or in In Progress once its plan has a status (*Issue templates*), since the status is written after the card moves there: a board set up mid-task shows the work under way. A card that already holds a Status keeps it, save one archived in Done whose issue is open again, which takes that issue's column; one left in Backlog under a plan with a status is listed with the move to make, the maintainer's call. Keep these on:

- **Item closed → Done**, so an issue closed outside a task (as not planned, by a hotfix's `Closes #N`) leaves Backlog too.
- **Item added to project → Backlog**, and **Auto-add to project** with `is:issue is:open -label:kit-gap`, so no card sits in "No Status", which hides it from board views. Auto-add is not retroactive: setup adds the open issues once.
- **Auto-archive items** with `is:closed updated:<@today-14d`, so Done holds two weeks of closed work. `lifecycle board` brings an archived card back when it moves one.

Status options replaced without their ids, in the UI or through the API, clear every card's Status and empty each workflow that set one; setup never does that. A public repository's board goes public once it has been triaged.

If you're working with an AI coding assistant, give it explicit ownership of the transitions it's well-positioned to make: **Backlog** when it creates an issue on your behalf, **In Progress** as the first step when it picks one up (before any code reading or planning), **Done**, at the top, as part of the same close-out batch that closes the issue. Moving `Backlog → Ready`, and the order within Ready, stay the maintainer's triage call; on that explicit call the assistant makes the moves with `lifecycle board <N>... Ready`, which places the cards in the order given at the top of Ready, or right after a card already there with `--after <M>`, and never card after card at the top, which reverses the order. Codify this in your `AGENTS.md` so the rule survives across sessions. The board lies if the assistant writes code while the issue still says Backlog.

### Issue templates

Two markdown templates in `.github/ISSUE_TEMPLATE/`:

- **`bug.md`** — at capture: Goal, Context opening with the bug's impact, Reproduction, Expected vs actual, Related, and Root cause once known. At *Clarify*: the root cause confirmed or kept a hypothesis, and the Plan.
- **`task.md`** — at capture: Goal, Context, Related. At *Clarify*: the Plan — Status, Behaviour (scenarios, what changes or goes, the seams), Technical details (a checkbox per file path or step, its marker carrying the change type and the checkbox the progress), Decisions, Verification, Departures.

An issue is captured without a plan: one written at capture is stale by the time the work starts, and was written without the code in front of it. The plan is written when the issue is picked up and stays in the issue, so the task survives the end of any one session, and the work round reads the tree against what the maintainer accepted.

Markdown templates (rather than YAML issue forms) preserve the freeform prose + file-path markers that make issues actually readable. Forms over-constrain technical details. Canonical copies ship with this doc set (`issue_template_bug.md`, `issue_template_task.md`) — install those rather than retyping the section lists.

Add `config.yml` next to them so the two templates are the only entry path:

```
blank_issues_enabled: false
```

### PR template

`.github/pull_request_template.md` with sections: Summary, Related issue, Changes, Verification (what ran, what was checked by hand, what was not run), Notes for reviewer. One-paragraph template, not a wall of text. Canonical copy: `pr_template.md` in this doc set.

### Day-zero bootstrap commands

```
# Labels
gh label create "type/feature"   --color 0e8a16 --description "New capability"
gh label create "type/bug"       --color b60205 --description "Defect or regression"
gh label create "type/refactor"  --color fbca04 --description "Code reshape, no behavior change"
gh label create "type/docs"      --color 0075ca --description "Documentation only"
gh label create "type/infra"     --color c5def5 --description "Build, CI, deploy, tooling"
gh label create "priority/tier-1" --color b60205 --description "High priority quick win"
gh label create "priority/tier-2" --color e99695 --description "Medium priority feature"
gh label create "priority/tier-3" --color c2e0c6 --description "Strategic / research"

# Project board, where it earns its cost (*Project board*): creates one, or fixes the one
# --number names, with its Board view, then prints the [board] lines and what to set in the web UI
lifecycle board setup
```

---

## Deployment pattern

This section is shaped for a **long-running server-side service** (bot, API, web app). If you're shipping a desktop app, mobile app, CLI tool, or library, the principle is the same — *a dispatch of the release workflow on the reviewed commit produces a fully automated, smoke-checked release artifact* — but the artifact changes:

- **Desktop:** signed installer/`.dmg`/`.AppImage` uploaded as a GitHub Release asset by the release workflow.
- **Mobile:** signed `.ipa`/`.aab` uploaded to TestFlight / Play Console internal track via Fastlane or equivalent.
- **CLI / library:** package published to the relevant registry (PyPI, npm, crates.io, Homebrew tap) by the release workflow.

Whatever the artifact, the rules below still apply: tag with the version, smoke-check the output, fail loud, never deploy what didn't pass CI. Skip the Docker/VPS specifics that don't apply to your project.

The target for a service: **release dispatched → container built → deployed to VPS → smoke-checked → tagged.** Under 5 minutes, fully automated.

### Building blocks

- **Container registry** — GHCR is free and integrates with GitHub Actions (`${{ secrets.GITHUB_TOKEN }}`). No separate account.
- **Runtime host** — any VPS (Hetzner, DigitalOcean, Vultr, Linode). Ubuntu LTS, Docker + Compose installed.
- **Reverse proxy** — [Caddy](https://caddyserver.com) as a compose sidecar handles TLS automatically via Let's Encrypt. One line of config (`your-domain.com { reverse_proxy app:8080 }`).
- **Secrets** — live in `.env` on the VPS, loaded via `env_file:` in compose. Never in git, never in the image, never in workflow logs.
- **Volumes** — persistent data (SQLite DB, uploaded files) in a named volume mounted into the container. Survives `docker compose up -d --remove-orphans`.

### Dockerfile essentials

- **Start from a pinned base.** `python:3.13-slim-bookworm` is better than `python:3.13-slim` (OS version pinned). A full digest pin (`@sha256:…`) is best but needs a bot to keep it fresh.
- **Hold the image's runtime to CI's.** The base image, CI's setup step and the linter's target version each name the runtime's minor version in their own file, so a test asserts they agree. The image is the only one a bump bot moves — Dependabot's docker updates change the base tag alone, and a CI that builds no image stays green — so without the test the runtime that ships stops being the one CI tests. Unlike a tool pinned twice (see *Pin each tool once*), the assertion fails only the PR that would split them, and that PR is the reminder to move all three in one change.
- **Layer-cache dependencies first.** Copy the manifest + lockfile, install deps, *then* copy source. Changing a source file doesn't reinstall deps.
- **Build from a committed lockfile.** The manifest declares intent; the lockfile pins reality. Without one, every image build resolves dependencies differently — the single-source-of-truth principle, applied to deps.
- **Run as non-root.** `RUN useradd --create-home app && USER app`. Defense in depth against container escapes.
- **Declare a `HEALTHCHECK`.** Docker and the release workflow both use it.
- **One process per container.** Use a separate service for each long-running process.

### docker-compose essentials

- **`restart: unless-stopped`** — survives reboots without restart loops.
- **`mem_limit` and `cpus`.** Prevents a runaway process from taking down the host.
- **`healthcheck:`** at the compose level, used by `depends_on: condition: service_healthy` for sidecars.
- **Named volumes**, not bind mounts, for data. Easier to back up, doesn't depend on host paths.

### Secret rotation

Document in `docs/guides/deployment.md`: for each secret (API keys, tokens, encryption keys), how to rotate it end-to-end. When you're being paged at 2am you do not want to improvise.

A secret a scan finds in the history is rotated and its finding allowlisted (gitleaks: its fingerprint in `.gitleaksignore`), never only deleted: the history keeps it, and the next full-history scan finds it again.

### Backups

- Anything you can't regenerate — the SQLite volume, uploaded files — gets an automated, scheduled, **off-host** backup: a cron job shipping `sqlite3 .backup` output or volume tarballs to object storage or another machine. The VPS dying must not be a data event.
- **Test the restore once.** An untested backup is a hope, not a backup. Document the restore steps in `docs/guides/deployment.md`, next to rotation.
- Put a dead-man switch on the backup cron (a healthchecks.io-style success ping). Silent backup failure is the default failure mode.

### Uptime — you are the pager

Solo projects have no on-call rotation; nothing notices a dead service except an annoyed user. Point a free external uptime monitor (UptimeRobot, healthchecks.io, Better Stack, …) at `/health` the day the service first deploys, with alerts going somewhere you actually look. Costs five minutes and pairs with the version probe — the same endpoint serves both.

---

## Security baseline

The minimum every project should have on day zero:

1. **`SECURITY.md`** — how to report a vulnerability, expected response time, what's in scope. Even for solo projects. [GitHub Security Advisories](https://docs.github.com/en/code-security/security-advisories) provide a private disclosure channel for free, through private vulnerability reporting, which is off until it is turned on: wherever `SECURITY.md` sends reporters to it, turn it on (`gh api -X PUT repos/<owner>/<repo>/private-vulnerability-reporting`) and read it back (`gh api repos/<owner>/<repo>/private-vulnerability-reporting` prints `"enabled":true`). A private repository has no such setting, and the read returns 404.
2. **Dependabot** (`.github/dependabot.yml`) — weekly PRs for dependency updates, grouped by ecosystem (pip/npm, actions, docker, pre-commit). Silent security updates become loud when a PR lands in your inbox. Don't omit the hook manager — its pins are the ones with no other bump path.
3. **CodeQL** (`.github/workflows/codeql.yml`) — scheduled + PR-triggered static analysis. Catches SQL injection, path traversal, hardcoded credentials, unsafe deserialization. Zero-config for most languages. **Public repos and Code Security–enabled orgs only**; not available on private personal repos (see section on `codeql.yml` above).
4. **Secret scanning** — pre-commit gitleaks hook (local), loud where it cannot run (*Pre-commit: local == CI*), and GitHub's built-in push protection (server). Push protection runs on pushes to public repositories, and to an organization's private ones with GitHub Secret Protection, never to a person's private one. It blocks the secret formats GitHub knows, providers' tokens above all; a project's own credential — a server password, a key in the app's own format — passes it, since only an organization's repositories can add a custom pattern. So on a public repository the commit hook is the one layer that stops such a secret before it is public, whatever branch the work is pushed to; a CI scan finds it after the push, and a secret found there is rotated and allowlisted (*Secret rotation*).
5. **Non-root containers** — already covered above.
6. **Least-privilege workflow permissions** — every job's `permissions:` block should enumerate only what it needs. Default is `read: all`, which is often too much.

**The day a private repository goes public,** its whole history goes public with it. Scan that history first (`gitleaks git -v --redact`) and rotate and allowlist whatever it finds (*Secret rotation*); then turn on private vulnerability reporting where `SECURITY.md` names it, and add `codeql.yml`. Push protection reaches the repository from then on.

---

## Day-zero checklist

Copy-pasteable, in order.

```
# 1. Initialize on main (or cd into the existing idea folder and init in place)
mkdir -p my-project && cd my-project
git init -b main

# 2. Create the scaffold (adjust for your language)
mkdir -p .github/{workflows,ISSUE_TEMPLATE} src tests docs/{product,architecture,guides,adr} scripts

# 3. Source-of-truth files
touch README.md CHANGELOG.md CONTRIBUTING.md LICENSE .env.example .gitignore
touch Dockerfile docker-compose.yml .pre-commit-config.yaml
touch .github/SECURITY.md .github/pull_request_template.md .github/dependabot.yml
touch .github/ISSUE_TEMPLATE/{bug.md,task.md,config.yml}
touch .github/workflows/{ci.yml,release.yml}
# Add codeql.yml only if the repo is public or the org has Code Security
touch docs/README.md
touch docs/adr/0001-testing-profile.md   # the testing profile, before the gate and hooks that run it

# 4. First commit — nothing can be pushed before this exists
git add .
git commit -m "chore: initial scaffold"

# 5. Create the remote and push main, which becomes the default branch
gh repo create <owner>/<repo> --private --source=. --push --description "..."

# 6. Labels (see commands above)
# 7. Project board, where it earns its cost: lifecycle board setup (see commands above)

# 8. Keep main from force pushes and deletion where the plan allows branch protection
#    (a public repo, or a paid plan). A private repo on the free plan gets HTTP 403 and
#    needs nothing in its place for shipping: no push ships, only the release workflow.
# JSON body — nested fields don't work with -F
gh api -X PUT repos/<owner>/<repo>/branches/main/protection --input - <<'JSON'
{
  "required_status_checks": null,
  "required_pull_request_reviews": null,
  "enforce_admins": false,
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON

# 9. Design foundation — before screen 2, for any human-driven surface (see the kit's design_workflow.md)
#   pick the component vocabulary (record in an ADR) · set tokens once, centrally (fonts, semantic
#   colors, spacing, radius, elevation, motion) · write docs/guides/design_language.md · add the
#   "every UI edit conforms to the reference" rule to AGENTS.md · pair each screen with its
#   design file in one table, held by a test · arrange the canvas by surface, with a page for
#   the open round
```

After this checklist you have a repo that is wired end-to-end: CI runs on PRs and on `main`, a release ships only through its workflow, docs have a home, issues have templates, contributions have a process, secrets are scanned, and the design foundation is set before the second screen.

---

## Grow as you go

Don't add these on day zero. Add them when the project earns them.

| When to add                          | Thing                                         | Why wait                                                                         |
| ------------------------------------ | --------------------------------------------- | --------------------------------------------------------------------------------- |
| When a second contributor joins      | `CODEOWNERS`                                  | Solo = pointless                                                                 |
| When you merge >10 PRs/week          | `release-drafter` auto-changelog              | Manual CHANGELOG is fine at low volume and keeps you thinking about what changed |
| When you run >1 environment          | GitHub Environments with protection rules     | Single-env deploys don't need approval gates                                     |
| When you accept outside PRs          | `CODE_OF_CONDUCT.md`                          | Solo projects don't need it; OSS projects do                                     |
| When you have >3 services in compose | Kubernetes / Nomad / Swarm                    | Docker Compose handles 1-5 services fine                                         |
| When deploys exceed 5 min            | Build caching (BuildKit mounts, ccache, etc.) | Premature optimization                                                           |
| When you hit a real perf problem     | Benchmarks, flamegraphs, APM                  | Same                                                                             |
| When you get paged                   | Runbooks, on-call rotation, alerting          | Same                                                                             |

---

## What to skip (and why)

Things that look like best practice but are overkill for small/solo projects. If someone tells you "you need this," ask what problem it solves — and whether you actually have that problem.

- **Monorepo tooling (Nx, Turborepo, Bazel)** — unless you genuinely have multiple deployed services sharing code, a plain repo with `apps/` + `packages/` is simpler. The tooling tax isn't worth it until it is.
- **Microservices** — start with a monolith. You can always split later. You rarely un-split.
- **Event sourcing, CQRS, hexagonal architecture** — patterns for specific problems. Apply when the problem shows up, not before.
- **Custom auth** — use a provider (Auth0, Clerk, Supabase Auth, whatever your platform offers). Auth bugs are not the bugs you want to debug.
- **Kubernetes for a side project** — Docker Compose on one VPS handles real traffic up to hundreds of concurrent users. The complexity of k8s is never "free."
- **Generated SDKs from OpenAPI** — useful if you have external API consumers. If the only caller is your own frontend, hand-writing a thin client is often simpler.
- **Feature flag services (LaunchDarkly, etc.)** — a boolean in config does the job until you need user-targeted rollouts.

---

## Keep a living reference

A playbook stays honest only while it points at something running. Keep at least one deployed project that implements this playbook end-to-end, and when kickstarting a new repo, crib from it directly: `AGENTS.md` for the branching and commit rules, `CONTRIBUTING.md` for the release text, `.github/workflows/` for CI and deploy, `.pre-commit-config.yaml` for the local hooks, `.lifecycle.toml`'s `[gate]` for the gate, the issue and PR templates, and `docs/` for the layering. When a newer project improves on the reference, it becomes the new reference — and the improvement gets folded back into this playbook so every future project inherits it.
