<!-- Installs to CONTRIBUTING.md at the repo root. Fill every {{token}}, delete
     sections that don't apply. It holds what a person or an agent needs here that
     the lifecycle kit does not hold: setting up, and this repository's release
     specifics, which the kit's release skill reads.
     Everything an assistant applies on every change lives in AGENTS.md. -->

# Contributing — {{PROJECT_NAME}}

How to set this repository up, and what its releases need. Branching, commits, the
quality gates, the task's review rounds and the board are this repository's
operating contract, [AGENTS.md](AGENTS.md); why each rule exists is the lifecycle
kit's
[project_kickstart.md](https://github.com/orwir/lifecycle-kit/blob/main/method/project_kickstart.md).

## Local setup

1. Clone and install dependencies: `{{SETUP_CMD}}` ({{e.g., `uv sync`, `npm install`}}).
2. Install the git hooks: `{{HOOK_INSTALL_COMMAND}}` ({{e.g., `pre-commit install
   --hook-type pre-commit --hook-type pre-push`}}). Non-negotiable — the hooks run
   CI's fast checks before each commit and push, and the suite too where people
   push to the integration branch by hand (*Tests and quality gates* in
   [AGENTS.md](AGENTS.md)). Install each tool the hooks call that the hook
   manager does not install itself: {{TOOLS_THE_HOOKS_CALL}} ({{e.g., `gitleaks`}}).
   A hook that finds one missing says its check did not run.
3. Copy `.env.example` → `.env` and fill the values (the comments in
   `.env.example` say where each one comes from).

## Releasing

Releases run by the lifecycle kit's release skill
([skills/release/SKILL.md](https://github.com/orwir/lifecycle-kit/blob/main/skills/release/SKILL.md)),
in three phases: prepare, a review stop, and ship only on the maintainer's explicit
"proceed", which a prior "do the release" does not reach. The version is
[SemVer](https://semver.org), picked by what landed since the last tag. A fix that
cannot wait for what `{{INTEGRATION_BRANCH}}` holds ships from a `hotfix/<name>`
branch cut from the last release's tag, by the same skill. This repository's
specifics:

- **The version** lives in `{{VERSION_FILE}}`, its single source of truth.
- **Before the bump:** {{WIDENED_CHECK}} ({{e.g., the secret scan, which
  gitleaks-action runs over the whole history under a dispatch: `gitleaks git -v
  --redact` on a fresh clone, at the job's gitleaks version and config}}), since the
  dispatch's CI reads more than a push's. A secret it finds is rotated and its
  finding allowlisted ({{e.g., its fingerprint in `.gitleaksignore`}}), never only
  deleted: the history keeps it. (Drop this item where no job of `ci.yml` reads more
  under the release's dispatch than on a push.)
- **Ship:** the release workflow `{{RELEASE_WORKFLOW}}`, named under `[release]` in
  `.lifecycle.toml`, dispatched on the reviewed commit; it builds, ships, and
  creates the tag and the GitHub Release last. {{Where no workflow ships: the ship
  steps, each command in order, and what refuses them, such as a push `main`
  refuses where it holds a commit the release branch lacks.}}
- **Verify:** `{{VERSION_PROBE}}` ({{e.g., `curl https://…/health`, `--version` of
  the published artifact}}) reports the new version. A release isn't done until
  this passes.
