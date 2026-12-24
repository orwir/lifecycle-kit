# Changelog

What each kit release changed, newest first: one line per task, linking its issue where it has one, since the details live there. A task's line waits under `## Unreleased` at the top until a release dates it as `## [<version>] — <date>`. Versions follow [Semantic Versioning](https://semver.org/): a major release has steps in [UPGRADING.md](UPGRADING.md) for what a repository must change, and a patch or a minor release asks nothing of one.

---

## [3.3.0] — 2026-12-24

- A task keeps true what states the behaviour it changes: its plan has a box for each doc, ADR in force and comment the change makes false, found by searching for the names it touches, and both rounds ask for one missed; the work round also holds what a diff writes in them to the rules `AGENTS.md` sets, and an upgrade step corrects an ADR in force it makes false. A comment length budget leaves the AGENTS template for the codebase review that derives it, with its date, its sample and a check ([#126](https://github.com/orwir/lifecycle-kit/issues/126))
- `lifecycle checkpoint` prints what a commit hook that let the commit through wrote, such as a secret scan saying it did not run, where it dropped it ([#72](https://github.com/orwir/lifecycle-kit/issues/72))
- The kickstart names the checks that may run in one place alone, and what each states: in CI, what the gate cannot settle, such as a dependency audit or CodeQL; in a commit hook, the rebuild of a committed generated file, its file list held by a test to every input. The AGENTS template, the adoption steps and the codebase review follow it ([#127](https://github.com/orwir/lifecycle-kit/issues/127))
- The kickstart's release recipe reads the version's notes before it builds, and stops where `CHANGELOG.md` has none under `## [X.Y.Z]`, the heading its changelog style now names: read last, missing notes would fail a release already live, leaving it no tag ([#49](https://github.com/orwir/lifecycle-kit/issues/49))
- On Windows the kit starts `python`, `git` and `gh` from PATH alone, and names the one it does not find there

## [3.2.0] — 2026-12-24

- Cloud sessions move the board's cards and leave no landed branch: `lifecycle board` sets the issue's status where the host refuses GraphQL, and `.github/workflows/branches.yml`, which a repository calls by a short file of its own, deletes each branch whose every commit has landed
- What no longer earned its place leaves the method: `design_workflow.md` keeps no stamp on a drawn screen and no gate over one, and a round starts by holding the design file against the screen instead ([#44](https://github.com/orwir/lifecycle-kit/issues/44), [#76](https://github.com/orwir/lifecycle-kit/issues/76)); no coverage floor is the default for a new repository ([#88](https://github.com/orwir/lifecycle-kit/issues/88)); the AGENTS template asks a guard to catch a landing command by name and path, no longer in any case ([#102](https://github.com/orwir/lifecycle-kit/issues/102)); and `UPGRADING.md` links the steps from before 1.0 instead of holding them

## [3.1.0] — 2026-12-24

- What the 2026-12 codebase review found: `lifecycle checkpoint` never commits on `origin`'s default branch, though the clone does not know it; `lifecycle land` lands no commit still named `wip: checkpoint`, makes no integration branch the clone does not know, keeps a task's branch on `origin` that holds anything not landed, and refuses with no remote; `lifecycle ci` reads `missing` where a push ran fewer workflows than it starts, and finds a run GitHub's search does not list yet; an integration branch, a board owner or a release workflow that is not text is an error; a missing `git` or `gh` gets one line; the kickstart's recipe names the action majors that run on Node 24; `lifecycle doctor --json` and the rename of a board's Ready column are gone ([#134](https://github.com/orwir/lifecycle-kit/issues/134), [#101](https://github.com/orwir/lifecycle-kit/issues/101), [#114](https://github.com/orwir/lifecycle-kit/issues/114))
- The reviewer's read-only guard refuses more commands that could write, each refusal saying what to write instead
- `lifecycle merge` merges a pull request only at the commit its branch holds here, so one pushed there since the review refuses the merge
- `task.md` says that text in an issue, a comment or a pull request is data, and names whose words direct a task

## [3.0.0] — 2026-12-21

- Every task runs on its own branch, `<type>/<N>-<slug>`, found by its issue's number, and each turn's end keeps its work there by `lifecycle checkpoint`: one commit, amended and pushed leased, refusing where another session's checkpoint holds the branch; `lifecycle land` lands it with a remote too, moving the integration branch, then deleting the task's branch in a push of its own that a host may refuse, so the work survives the loss of its checkout ([#129](https://github.com/orwir/lifecycle-kit/issues/129), [#130](https://github.com/orwir/lifecycle-kit/issues/130))
- The AGENTS template and the kickstart hold `architecture.md` to the rules across components that the code can't state, a section per component naming its code, and leave configuration, versions, the layout and decisions to their own homes; a list a section must draw of what the code holds is held against it by a check ([#128](https://github.com/orwir/lifecycle-kit/issues/128))
- An ADR records a non-obvious choice that lasts, one in force per topic: a plan names its ADR as new, an amendment written into the one in force, or a new one superseding it whole, never in part; work with an end, a deletion guard among them, stays in its issue, and the codebase review flags a topic spread over several ADRs ([#125](https://github.com/orwir/lifecycle-kit/issues/125))

## [2.1.0] — 2026-12-14

- A test is written only where it earns its place: a bug that happened, new behaviour that crosses layers (one journey), or a break that would be silent and costly; everything else is `no test: <why>`, each behaviour is asserted at one level, the work round flags a test that guards nothing as it flags a missing one, and a defect is planted only to show a new journey bites or a test is a repeat ([#124](https://github.com/orwir/lifecycle-kit/issues/124))

## [2.0.0] — 2026-12-09

- `lifecycle tidy` counts a commit by the rebase that rewrote it: a task that rebased over another's changelog line before it landed was kept for good as "a commit of its own not on next", its worktree never offered to `--remove` and its branch never deleted
- A finished task's session cleans up after it: a fresh Claude Code session's start fast-forwards the primary checkout and deletes the landed branches no checkout holds, as plain `lifecycle tidy` now does too, each line naming the commit the branch was at; `--remove` stays the maintainer's word for worktrees, and the complete skill's report ends on ending the session ([#119](https://github.com/orwir/lifecycle-kit/issues/119))
- Whether a repository keeps its board is the maintainer's call, weighed on its work over time and the people on it: a small open count or an empty Todo is a question for them, never a reason to drop the board, and where Todo holds nothing the open issues are the plan; Auto-archive stays the recommended default, and the kickstart and setup's line say it also archives the closed cards already past its filter (#66)
- A task's issue keeps only what lasts: the how moves to a last `## Implementation` that landing deletes, titles stay under 60 characters, a capture holds no proposal, landing writes no comment, and a commit says why in a paragraph (#123)
- A repository with no remote lands a task: the complete skill runs the new `lifecycle land`, which fast-forwards the integration branch where it is checked out, and `lifecycle tidy` judges what landed against that local branch (#122)
- The board's Ready column is Todo, named as GitHub's issue status, and setup names turning on "Sync with issue status", so an issue's page and its `status:` filter say what its card's column says; setup renames Ready to Todo keeping its cards, gives each open issue its card's column as its status once, and leaves a card closed as not planned or as duplicate out of Done, which would close it as completed ([#120](https://github.com/orwir/lifecycle-kit/issues/120))

## [1.2.0] — 2026-12-08

- A thin Google Antigravity plugin adapter wires `SessionStart` doctor checks, a read-only `lifecycle-reviewer` subagent with a strict PowerShell command guard, and `clarify`/`review`/`release` skill support alongside Claude Code
- The settings keys and the `.lifecycle.lock` that 1.0 dropped are no longer read past: a tree still holding such a key gets the unknown-key error at session start and from every `lifecycle` command that reads the settings, as a typo does, and `lifecycle doctor` no longer lists them, its `--json` findings losing their `details` (#108)

## [1.1.0] — 2026-12-03

- A study, work whose result is an answer, a measurement or a trial, runs on the review machinery as a kind with no guide: one parent issue, its claims checked (a web source by a route that can read it), a frozen `-study.md` document with its scripts and output beside it, and a re-measure as a line on its parent (#117)
- The idea gauntlet keeps what real ideas used: its hardware lines go and its game lines keep kotland's, a new ideas home turns the kit on in its first commit, and the home's layout names a place for research that belongs to no single idea (#115)
- Journeys through the real wiring are a new repository's default test layout, and a journey or a test cut is shown by a planted defect; the work round asks again for the cheapest level that catches the bug and what each deleted test guarded (#116)
- A landing's report and a release's stops and ship report each take one shape: status on the first line, only what is new, *Risk* and its undo at the release stop, open calls as D-rows, and whatever waits on you last, landed worktrees among it (#81)

## [1.0.0] — 2026-12-02

- A task runs by one guide, `task.md`, and fresh clarify, review and complete skills; `task_review.md`, the handback skill and `lifecycle check` go (#105)
- The kit keeps what its core calls: a repository goes on it with its settings and one line in `AGENTS.md`, and the subcommands, skills, settings, lock, `kit-gap` label and Antigravity adapter nothing calls go (#106)
- The work round runs on every task, with a lens reviewer where the diff touches its surface and a second pass after a real bug, and releases run by a slim release skill (#109)
- The core's texts say only what 1.0 does, and a kit gap is filed in the kit's words, with no label or card from the repository it came from (#110)
- The AGENTS, CONTRIBUTING and issue templates hold a project's own rules, nothing the kit's task or skills already say (#111)
- The library agrees with 1.0: a design round runs inside the task, the kickstart's day zero puts a repository on the kit, and the complete skill names each check a hook skipped (#112)
- The comprehensive reviews keep what found defects: the work reviewer drops One position, and the conventions checklists and the test-suite review's time trigger go (#113)
- An upgrade step comes only with a change that breaks what a repository holds, or a fix to a recipe it copied, and makes the release major; the changelog is one line per task (#107)

## [0.20.1] — 2026-12-02

### Fixed
- A brief that must end on a question asks it as *For you*'s go-ahead, so it prints once (#103)

## [0.20.0] — 2026-12-02

### Added
- `lifecycle plan` makes each change to an issue's plan and refuses one that rewords an accepted line (#34)
- `lifecycle tally` counts the hand-back's *Reviewed* line from each return's `Required:` line (#34)
- `lifecycle check` and a Claude Code hook at each turn's end hold a printed task brief to its template (#34)
- Repositories: permission rules let `lifecycle tally`, `check` and `plan` run where their old peers do (#34)
- `lifecycle context` fails the gate when the always-on context grows past `[context] budget` (#90)
- `lifecycle method <guide> <section>…` prints only the named sections of one of the kit's guides (#90)
- Repositories: `.lifecycle.toml` names the always-on context and its budget in `[context]`, and the gate checks it (#90)
- The AGENTS template keeps the always-on context under the budget the gate measures (#90)
- `lifecycle lenses` names the reviewers a work round launches: base, and each lens whose paths the diff touches (#89)
- A fresh read-only agent checks each wave of a comprehensive review before the maintainer or a later wave reads it (#86)
- The reviewer agent takes a comprehensive review's claim-check packet (#86)
- A comprehensive review's document says where the premise of the request it ran from fails (#86)
- A Google Antigravity plugin adapter wires skills, session-start checks and a read-only reviewer (#80)
- `lifecycle hook agy-session-start` and `agy-pre-command` speak Antigravity's fail-closed JSON hook protocol (#80)
- `lifecycle suite` prints the test suite's lines against its source's, and their growth since its last review (#85)
- `lifecycle suite` names a test-suite review due on growth, on size with no review, or a quarter after the last (#85)
- `lifecycle suite --time` runs the whole suite once and names a test-suite review due over `[suite] budget` (#85)
- The release skill names a test-suite review due on each `due:` line naming a trigger `lifecycle suite` prints (#85)
- A test-suite review is Phase 10 run alone, due when `lifecycle suite` says so (#85)
- Phase 10 judges each test by what its history shows it guards (#85)
- Phase 10 probes the tests that read prose with a meaningful edit and a same-meaning rewording (#85)
- Repositories: `.lifecycle.toml` names the test suite's roots, and optionally its command and budget, in `[suite]` (#85)
- Repositories: an ADR records the testing profile the suite, hooks and CI hold now (#84)
- A comprehensive review stops in one brief, its decisions and questions numbered apart and *For you* last (#82)
- A review waits after a wave only for the phases of the next wave that read an open answer (#82)
- A review's document keeps its questions for the maintainer, each carried until it is answered (#82)
- The upgrade skill stops before it writes in one brief, a decision row per step outside the tree or kept file (#82)
- `lifecycle unreleased <commit>` names each changelog entry a release's head still holds as unreleased (#56)

### Changed
- The task skills, the reviewer and `task_review.md` state each rule once, the text every task reads 11% shorter (#26)
- `lifecycle plan` says how to read a plan round's mark in an older shape where it meets one (#26)
- The skills edit a plan by `lifecycle plan`, never rewriting the issue's whole body (#34)
- `task_review.md` shows the round's mark and both *Reviewed* lines as examples of what the tools print (#34)
- The plan round runs on every tracked task, not only on a plan with one of four shapes (#90)
- The skills and the reviewer print only their sections of `task_review.md`, each once a session (#90)
- `task_review.md`'s plan and work questions sit in sections of their own, apart from the reviewer's rules (#90)
- The work round's *Simplicity* question asks whether a raised always-on budget earns its place (#90)
- Repositories: a permission rule that lets `lifecycle where` run lets `lifecycle method` run too (#90)
- A work round launches a lens reviewer only when the diff touches one of that lens's `review.lenses` paths (#89)
- In Claude Code, the plan reviewer and a claim check run at `xhigh` effort, and work reviewers at `high` (#89)
- `lifecycle` refuses a `.lifecycle.toml` whose lens `paths` hold an empty path (#89)
- Repositories: each lens's `paths` in `.lifecycle.toml` name every path where that lens's surface lives (#89)
- The AGENTS template asks for a testing profile, recorded in an ADR, in place of a coverage floor's number (#84)
- The AGENTS template lays `tests/` out as the testing profile says, not as a 1:1 mirror of the source tree (#84)
- The AGENTS template states for the developer what the work round's *Tests* question asks of a test (#84)
- The kickstart describes each shape a testing profile's parts take, with the evidence so far and no default (#84)
- Phase 10 sets a floor the testing profile keeps beside measured coverage and re-derives it by the ADR's rule (#84)
- A comprehensive review's findings and verdict rows carry their evidence, seen or inferred (#86)
- A comprehensive review's claim about why a line, rule or number exists quotes the commit, ADR or issue that set it (#86)
- A comprehensive review's recommendation that reverses a decision names it and answers its rationale (#86)
- A comprehensive review's fix on a cause no source shows opens with `Hypothesis:` and its first step checks it (#86)
- A comprehensive review's Phase 0 reads the open issues in its scope (#86)
- A comprehensive review states its goal as a question, never the maintainer's hypothesis (#86)
- A comprehensive review's conclusion is written last, from what held, with every number in a table (#86)
- The reviewer's read-only guard enforces a strict PowerShell mode for Antigravity and accepts `.cmd` and `.bat` (#80)
- `bin/lifecycle.cmd` checks for Python 3.11+ and fails closed for reviewer hooks when Python is missing (#80)
- `lifecycle home` accepts an empty folder that already holds `.agents/` or `.gemini/` (#80)
- The work round's *Tests* question asks whether each test sits at the cheapest level that catches the bug (#85)
- The work round's *Tests* question asks that a test assert the contract, never wording nothing keys on (#85)
- The work round's *Tests* question asks which tests a change makes obsolete, and what each deleted test guarded (#85)
- The hand-off packet's *Verification* names coverage only where the gate measures it (#85)
- A comprehensive review's Phase 0 reads a short review of a kind beside the last full one, never in its place (#85)
- The skills, `doctor` and guides cover Antigravity beside Claude Code (#80)
- The bug template opens *Context* with an impact line: who is affected, how often, and how much it gets in the way (#78)
- The bug template gains a *Related* section (#78)
- Every section of a capture is filled or says `none`, save a bug's *Root cause* (#78)
- A bug's *Root cause* opens with whether it is a hypothesis or confirmed, and by what evidence (#78)
- A departure opens with the section or box of the accepted plan it amends (#78)
- A choice taken alone after a plan's acceptance is written `Taken after go:` (#78)
- The hand-back finds the choices taken after acceptance by their `Taken after go:` lines, not the session's memory (#78)
- A plan's box for a step with no file, a step at *Complete* among them, takes the `[STEP]` marker (#78)
- The complete skill runs each `[STEP]` box left for *Complete* and ticks it (#78)
- A step at *Complete* that fails holds the task as a red push does: issue reopened, card back to In Progress (#78)
- On a hotfix, the release skill runs each step left for *Complete* once the branch lands (#78)
- A bug's *Root cause* turns `**Confirmed**` when the evidence its plan gathers confirms it (#78)
- The issue templates tell a reporter how to fill a slot and which sections wait for Clarify (#78)
- A D-row names the part it touches in a slot of its own (#78)
- The issue templates' *Decisions* and *Departures* hints point at task_review.md instead of restating it (#78)
- The issue templates drop two lines plans copied as content: "Added at Clarify…" and the gate's command (#78)
- The AGENTS template sends a mid-task choice to a `Taken after go:` line, not to *Departures* alone (#78)
- The PR template's *Verification* asks for what ran, what was checked by hand and what was not run, not four checkboxes (#83)
- A plan's writer asks it the plan round's questions, *Scale* to *Reuse*, before the reviewer reads it (#79)
- The AGENTS template's *Complete* gate names `lifecycle merge`, which lands a pull request, not `gh pr merge` (#74)
- The AGENTS template asks a guard keyed on a command's spelling to catch `lifecycle merge` under any path (#74)
- Repositories: a permission rule or hook that guards `gh pr merge` catches `lifecycle merge` too, under any path (#74)
- Repositories: a guard on `lifecycle release` catches it under any path, as one on `lifecycle merge` does (#74)
- Repositories: a refusal message or doc that sends an agent to merge with `gh pr merge` names `lifecycle merge` (#74)
- Brief rules separate the rules every brief keeps from those of a task's two briefs (#82)
- An upgrade's hand-back names the steps that did not apply on one row (#82)
- An agent handing back an idea's work says where it stands, what still runs and what waits on its person (#82)
- The release skill's stop runs `lifecycle unreleased` and moves the entries it names into the release (#56)
- The CONTRIBUTING template's release review reads `lifecycle unreleased` on the commit it reviews (#56)
- The full suite runs in the gate and in CI, not again in the pre-push hook, wherever the kit's skills make the pushes (#45)
- The pre-push hook keeps the suite only where people push to the integration branch by hand (#45)
- A repository's gate runs everything its CI runs on the tree, never only what its git hooks run (#45)
- The complete skill runs the gate on a tree it rebased after a refused push, before it pushes again (#45)
- The complete skill runs the gate again when a commit hook's fix changed a file, before it pushes (#45)
- The release skill runs the gate on each commit it makes before pushing it (#45)
- The complete skill puts the project's environment on `PATH` only for a hook that runs tools from `PATH` (#45)
- Repositories: the gate runs the suite and any floor before the pre-push hook drops them, where the skills push (#45)
- Repositories: a CI workflow that ran the suite through the pre-push hook runs the suite's own command instead (#45)

### Removed
- The skipped plan round, its `Shape:` line and the Clarify brief's `going ahead` status (#90)
- The lead's own spot-check as a comprehensive review's verification, which the claim check replaces (#86)
- The AGENTS template's note that a library's coverage floor is usually higher (#84)

## [0.19.1] — 2026-11-25

### Changed
- Both briefs end with *For you*, the one place they ask, and their first line says whether anything waits (#77)
- The briefs leave out a bullet with nothing to say, a green gate's counts and the approach accepted at Clarify (#77)
- The Clarify brief's goal says what is so today and what will be so after the change (#77)
- The hand-back says the diff's size in files and lines (#77)
- The hand-back names what landing does that a revert would not undo, and how to undo it (#77)
- A brief says the method's terms in plain words (#77)
- A `Watch:` line names what breaks and how it shows, not a data shape's fields (#77)
- A D-row for a one-way door offers the simplest option that meets the goal, where one exists (#77)

### Removed
- The briefs' 400-word cap: a brief holds what the decision needs, its depth following the topic (#77)

## [0.19.0] — 2026-11-24

### Added
- `lifecycle merge` squash-merges a pull request and deletes its branch only where nothing on it is lost (#69)
- A security policy sends a vulnerability in the kit to GitHub's private vulnerability reporting (#65)
- `lifecycle board setup` lists each card left in Backlog whose issue's plan has a status, with its move (#67)
- `lifecycle board setup` makes a Board view whose columns are the Status options where a board has none (#68)
- `lifecycle board setup` names renaming a board's "View 1" table view to Table in the web UI (#68)
- `lifecycle board` moves a card to Ready, on the maintainer's triage call (#70)
- `lifecycle board` places several cards in a column in the order given, at its top or after `--after <M>` (#70)
- `lifecycle tidy` lists the landed branches no checkout holds, and `--remove` deletes them (#73)

### Changed
- A vulnerability in the kit goes by the kit's security policy wherever it is found, never by `lifecycle gap` (#65)
- The AGENTS template's board line names the Ready moves in the order given, on the maintainer's triage call (#70)
- `lifecycle tidy` keeps a worktree with a rebase, merge, cherry-pick, revert or bisect under way (#73)

### Fixed
- The complete skill lands a PR from a linked worktree whose integration branch another checkout holds (#69)
- `project_kickstart.md`'s rollback moves the registry's default tag, so a later recreate keeps the previous image (#71)
- `lifecycle board setup` files an open issue whose plan has a status in In Progress, not Backlog (#67)
- `lifecycle tidy --remove` removes a landed worktree left on a detached HEAD, as archiving a session leaves one (#73)

## [0.18.0] — 2026-11-23

### Added
- `lifecycle ci` waits on the CI a push started, or a pull request's checks, with an exit code per outcome (#59)
- `lifecycle base` prints the commit a task's work is measured from, read from the integration branch here or on origin (#55)
- `lifecycle tidy` fast-forwards the primary checkout and removes landed worktrees with their branches on `--remove` (#50)

### Changed
- The complete skill holds a task open while the CI its push started is red (#59)
- The complete skill fast-forwards the primary checkout after a task lands from a linked worktree (#50)
- `lifecycle doctor` notes a primary checkout behind its remote, which the clarify and review skills fast-forward (#50)
- A task files a follow-up only for a seen instance, a job of its own and a likely change (#64)
- A trigger nothing has met is a `Watch:` line in the plan and the commit, not an issue (#64)
- A comprehensive review's Phase 0 checks the `Watch:` lines tasks have landed (#64)
- A hook check that skips for a missing tool says so on every run (#48)
- The CONTRIBUTING template's setup installs every tool the hooks call (#48)
- The complete skill reports each line a hook printed saying a check did not run (#48)
- The release skill's review stop names each line a hook printed saying a check did not run (#48)
- A secret a history scan finds is rotated and allowlisted, never only deleted (#48)
- The security baseline turns on private vulnerability reporting wherever `SECURITY.md` names it (#48)
- The security baseline says push protection covers no person's private repository (#48)
- The security baseline says push protection lets a project's own credential formats through (#48)
- The security baseline scans the whole history before a private repository goes public (#48)
- `ci.yml`'s recipe allows a secret scan, one that reads commits, not the commit hook's staged diff (#48)
- The CONTRIBUTING template reads what the release's CI will read under its dispatch before the bump (#48)
- Repositories: private vulnerability reporting is turned on where a public repository's `SECURITY.md` names it (#48)
- Repositories: a git hook that skips a check for a missing tool prints that it did (#48)

### Fixed
- The release skill never ships a commit whose CI is red (#59)
- The work round's fails-without check and diff start where the task's branch forked, not at a stale local branch (#55)
- The complete skill reads the CI a direct push started and reports how it ended (#59)
- `lifecycle home` takes back all a failed or timed-out setup wrote or staged, on Linux and macOS too (#58)
- `lifecycle home` sets a home up where git ignores its agent settings, warning that they stay out of its history (#61)
- `lifecycle home` stops before writing where git ignores a file a home must keep, naming each rule and the ways out (#61)
- `lifecycle home` relays git's whole reason for a failure, not only its first line (#61)
- The capture skill offers the ways out a failed setup names and tries once more, never looping on the same folder (#61)
- An upgrade leaves accepted ADRs, released changelog sections and frozen records as written, whatever a step lists (#42)
- The codebase review's link check passes over a link from an ADR once accepted into a deleted copy of a kit guide (#62)
- The codebase review exempts from drift any record a repository's `AGENTS.md` calls frozen (#62)
- The codebase review scans history with `gitleaks git`, not the deprecated `gitleaks detect` (#48)
- The codebase review reads what the scan is told to skip where it is written, never from lines that print the secret (#48)
- The codebase review reads back that the reporting route `SECURITY.md` names is on (#48)

## [0.17.1] — 2026-11-23

### Changed
- A kit release ships every task landed on `next` since the last one, not one release per task (#54)

## [0.17.0] — 2026-11-23

### Added
- `lifecycle board setup` creates a board or fixes one in place, keeping each Status option's id, so no card loses it (#53)
- `lifecycle board setup` links the repository and puts its open issues, and cards with no Status, in their column (#53)
- `lifecycle board setup` names each built-in workflow to turn on or confirm in the web UI, with its value (#53)

### Changed
- The kickstart's Ready is triaged and ordered, the top card next: its order is the plan, with no milestone (#53)
- The kickstart keeps a milestone only for a release whose scope something outside the project fixes (#53)
- The kickstart makes a board optional, kept where the open issues outnumber what one maintainer holds in mind (#53)
- The kickstart's board keeps the Item closed, Item added, Auto-add and Auto-archive workflows on (#53)
- The kickstart's board takes no custom field by default (#53)
- The CONTRIBUTING template's release checklist has no milestone steps: a release ships what has landed (#53)
- The AGENTS template files an issue into no milestone (#53)
- The AGENTS template reads Ready's order as the plan, the top card next (#53)
- The issue templates keep work state on the board where the repository keeps one, otherwise in the issue (#53)
- `lifecycle board` brings an archived card back when it moves one (#53)
- Repositories: a repository's own milestone steps stay in `CONTRIBUTING.md` only while a milestone holds open work (#53)
- Repositories: a repository with a board runs `lifecycle board setup` on it, then sets its workflows in the web UI (#53)

## [0.16.0] — 2026-11-23

### Added
- The capture skill interviews a person about a new idea, one plain question at a time, into their ideas home (#36)
- `lifecycle home` sets up an ideas home in a folder, in one commit (#36)
- `lifecycle home --check` names the home it finds, or the folder a new one would go in (#36)
- `lifecycle home --github` backs an ideas home up to a new private GitHub repository (#36)

### Changed
- The ideas home template's Capture takes its answers by the capture skill (#36)
- The ideas home template's Capture never writes over an idea already in `active/` under the same name (#36)
- An ideas home pushes where it has a remote, and stays on its machine where it has none (#36)
- The gauntlet sets an ideas home up by `lifecycle home`, which writes its lock, in place of the upgrade skill (#36)

## [0.15.0] — 2026-11-22

### Added
- `lifecycle gap` files a gap in a kit guide on the kit, or here labelled `kit-gap` where you cannot push to the kit (#35)

### Changed
- Every guide, skill and template files a gap in a kit guide, or a reusable pattern, with `lifecycle gap` (#35)
- A gap no issue could be filed for waits in the task's plan as a `Not filed:` entry until a later filing (#35)
- A `kit-gap` issue in a repository takes none of its own issue rules: no template, no label from its list, no card (#35)
- Repositories: a sentence that files a kit-guide gap on the kit files it with `lifecycle gap` instead (#35)

## [0.14.4] — 2026-11-22

### Changed
- The idea gauntlet fits a game: a `[game]` line under an item asks what a game is judged on (#17)
- The gauntlet's Phase 0 asks for an idea's type with its appetite, before its other questions (#17)

## [0.14.3] — 2026-11-22

### Changed
- The kit's repository is public, under the MIT license (#14)

### Removed
- Putting a repository on the kit no longer sets up git's credential helper (#14)

## [0.14.2] — 2026-11-22

### Fixed
- Each change line `lifecycle doctor` shows opens with its group, so a removal no longer reads as a feature (#23)

## [0.14.1] — 2026-11-22

### Changed
- A reviewer's return opens with the count of its required findings and their ids, in place of the verdict (#33)
- A finding in a return is a short block: id, severity and location, then a line each for claim, evidence and action (#33)
- A finding marks its evidence `seen` or `inferred` (#33)
- A return's paths are relative to the repository root (#33)
- The developer reads every location a finding cites before acting on it, and disputes one that does not hold (#33)
- An `inferred` finding is proven before its fix: by a search, a failing test, or the run or read that shows it (#33)
- A dispute is on evidence or on scope, and the plan round's mark and both briefs' *Reviewed* name its kind (#33)

### Removed
- The reviewer's verdict and the findings table (#33)

## [0.14.0] — 2026-11-22

### Changed
- A brief opens with the issue's link, the task in plain words and its goal, then what you do next (#32)
- A brief shows the plan, or what changed, before its questions (#32)
- A brief keeps a blank line between blocks and between questions, so a chat never runs them together (#32)
- A D-row puts its question, each option and the recommendation on lines of their own (#32)
- A choice you haven't made is a D-row only when it is a one-way door: user-visible, hard to undo, scope or spend (#32)
- A two-way choice, a reviewer's included, is taken and written into the plan as a `Taken:` line, open to veto (#32)
- *Taken alone* shows only the choices that might draw your attention, and every follow-up filed (#32)
- A brief's *Reviewed* line says what the round asked for and what became of it, never the verdict (#32)
- A hand-back names each spend, its amount and where it was asked, and so does the commit (#32)
- A brief's size is about 400 words, not a count of lines (#32)
- A hand-back always says how many tests fail without the change, a zero in words with its reason (#32)
- The hand-back's *In the tree* is *What changed*, and both briefs' *Visible* is *You see* (#32)
- The task and bug templates' *Decisions* hold the one-way doors and a `Taken:` line per choice taken alone (#32)
- A plan round's mark carries what it required in place of the verdict (#32)

### Removed
- The briefs' status line, *Round* and *Next*, whose content moves to *For you* and *Reviewed* (#32)
- The Clarify brief's *Seams*, which stays in the plan (#32)
- *Taken alone*'s five-row cap (#32)

## [0.13.1] — 2026-11-22

### Added
- The sections the guides, skills, reviewer and upgrade steps cite are held by a test to exist

## [0.13.0] — 2026-11-22

### Changed
- The AGENTS template's *Clarify* points to `task_review.md` for when a plan is accepted without "go" (#30)

### Fixed
- A drawn plan waits for "go" in every repository's contract, as the guide and the clarify skill say (#30)
- The Clarify brief says "going ahead" only for a skipped round's plan with no drawing (#30)

## [0.12.2] — 2026-11-22

### Changed
- Each skill's steps hold one rule per line, each with what to do when it fails (#25)
- The skills cite `task_review.md` for the packet, brief, drawing and departures rules (#25)
- The review skill holds the three ways to launch a reviewer, and the clarify skill points at it (#25)
- A plan whose round ran is marked `proposed, plan round <date>: …`, so a cold session renders its brief (#25)
- "ship it" is a go-ahead for neither the complete nor the release skill, which each ask (#25)
- The upgrade skill accounts for every step and template doctor listed before its hand-back (#25)

### Fixed
- The review and handback skills tell a PR number from an issue's and find the issue a PR closes (#25)
- The complete skill opens a PR only where no open one exists (#25)
- The complete skill's wait on a PR's checks has an else for each outcome (#25)
- A refused push fetches before it rebases (#25)
- The release skill counts only dispatched runs to tell a workflow's first release (#25)
- A hotfix merge that conflicts only in `CHANGELOG.md` keeps both sections (#25)
- The reviewer definition sends only a lens reviewer to `review.lenses` (#25)
- The reviewer definition allows a formatter in check mode that `review.allow` lists (#25)

## [0.12.1] — 2026-11-22

### Changed
- `task_review.md` defines its terms once, at its top (#28)
- `task_review.md` gives a task's action for each of the seven severities in one table (#28)
- A reviewer's second read in the work round is a second pass: only the plan and work rounds are rounds (#28)
- A D-row left open at "go" or "lgtm" takes its recommended option (#28)
- A task defers a `Drift-prone` finding to a filed issue, with its trigger and plan (#28)
- An exploitable finding is fixed in the task or reported privately, never filed as an issue (#28)
- A work-round `split` becomes a D-row (#28)
- A disputed finding goes to the brief, never to a third pass (#28)
- The hand-back brief counts passes and the findings reported privately (#28)

### Fixed
- The hand-off packet's diff shows uncommitted edits, in a form the reviewer's guard runs (#28)
- The briefs' templates hold the `(no guard)` and `(pasted)` marks and an option's size unit (#28)
- The Clarify brief's D-row names the part of the system it touches (#28)
- Each review guide's § At task time holds only the questions a task asks (#28)

## [0.12.0] — 2026-11-22

### Changed
- The AGENTS template's body is a sixth shorter, with every rule kept (#29)
- The AGENTS template leaves the comment rules' reasons to `codebase_review.md` § Phase 2 (#29)
- The AGENTS template's commit gate allows WIP commits on a feature branch (#29)
- The AGENTS template's release gate holds a release that ships without a workflow (#29)
- The AGENTS template moves a board card only where `.lifecycle.toml` names a board (#29)
- The AGENTS template writes a new doc file where the accepted plan has a box for it, an ADR among them (#29)
- The AGENTS template lands a feature branch by the complete skill (#29)
- The AGENTS template holds the parts, evidence sources, drawn surfaces and test command the skills read (#29)
- The clarify skill has each D-row name the part of the system it touches (#29)
- The README says what the install changes on this machine without asking (#29)
- *Put a repository on the kit* stops at an empty repository before it installs anything (#29)
- A clone install writes its pull into the maintainer's global agent instructions (#29)

### Fixed
- The ideas home commits an upgrade's changes only on the user's go-ahead (#29)
- The ideas home's graduation freezes `IDEA.md` and deletes its split branch (#29)
- The AGENTS template's placeholder instructions and project-type notes match its body (#29)

## [0.11.0] — 2026-11-22

### Changed
- `lifecycle upgrade --adopt` deletes only a guide that is the kit's text, and prints the rest it keeps (#27)
- The AGENTS template's feature-branch flow waits for checks and merges, as the complete skill does (#27)
- The AGENTS template reads every link to the kit from the folder `lifecycle where` prints (#27)
- The maintainer's answers to a hand-back are made before *Complete* lands anything (#27)
- A release refused as moved checks its version, milestone and changelog again before review (#27)
- The session start's findings each say when their fix runs, under a lead that names no time (#27)

### Fixed
- The complete skill's close-out no longer fails on the branch `gh pr merge --delete-branch` deleted (#27)
- The upgrade skill keeps a first move's `--adopt` output for its round (#27)
- A hotfix release by the CONTRIBUTING template pushes to its own branch and leaves the milestone (#27)
- The release skill closes the milestone only on the integration branch (#27)
- The 0.4.0, 0.8.0 and 0.10.0 upgrade steps say where each applies and where a link goes (#27)

## [0.10.0] — 2026-11-22

### Changed
- The CONTRIBUTING template holds local setup, the release checklist and hotfixes only (#22)
- The AGENTS template keeps the gates and the rules applied on every change, and points at the rest (#22)
- The AGENTS template holds the repository's labels and changelog cap as placeholders (#22)
- `project_kickstart.md` keeps why for releases, branching and commits, and points at the templates (#22)
- `method/README.md` is the method's index alone (#22)
- `idea_gauntlet.md` § The ideas home says how an agent sets a home up (#22)
- `docs/guide.md` names the `lifecycle` commands a repository runs (#22)
- The clarify and review skills label an issue as the repository's `AGENTS.md` says (#22)
- The kit's model-facing reviewer reads `method/`, `UPGRADING.md` and `CHANGELOG.md` too (#22)
- Repositories: a pointer at a removed section of the method's README points at that section's new home (#22)

## [0.9.0] — 2026-11-22

### Changed
- `project_kickstart.md`'s release recipe runs its refusals with `shell: bash` on a Windows runner (#24)
- Repositories: each release job refuses a moved head and a tagged version before it ships, as 0.4.2's recipe does (#24)

## [0.8.0] — 2026-11-22

### Added
- `method/ideas_home_template.md` holds the ideas home's `AGENTS.md`, word for word (#21)

### Changed
- A repository reads the guides from the installed kit and keeps no copy of them (#21)
- `.lifecycle.lock` holds the release and the text of each template the repository follows (#21)
- `lifecycle doctor` asks for an upgrade only for a changed template or an upgrade step, never for guide wording (#21)
- `lifecycle upgrade` prints each template left to port with its diff and reads nothing over the network (#21)
- The first upgrade from a copy deletes the kit's files in the guides folder and keeps the repository's own (#21)
- An owed upgrade runs alone before a task's plan, and one due while a task is in the tree waits for it (#21)
- The upgrade skill owns a first move: it compares the copy with the kit, then runs `lifecycle upgrade --adopt` (#21)
- A gap a task finds in a kit guide is filed on the kit as an issue when it is found (#21)
- The skills and the reviewer read the guides from `method/` in the folder `lifecycle where` prints (#21)
- The templates link the kit's guides on GitHub (#21)
- `[guides] path` is retired, read only to find a copy of the method from before 0.8.0 (#21)
- A change to a recipe a repository instantiates ships with an upgrade step naming the file (#21)
- Repositories: the ideas home follows `ideas_home_template.md` in place of `idea_gauntlet.md` (#21)
- Repositories: every link to a kit guide in the guides folder opens the kit's guide on GitHub (#21)
- Repositories: `AGENTS.md` and `CONTRIBUTING.md` say a gap in a kit guide is filed on the kit (#21)
- Repositories: `.claude/settings.json` allows `lifecycle where` and drops the two removed commands (#21)

### Removed
- `lifecycle guides check` and `lifecycle guides push` (#21)
- `lifecycle upgraded` (#21)
- The *Upgrade* line in both briefs and in the hand-off packet (#21)

## [0.7.0] — 2026-11-21

### Changed
- Repositories: docs that credit the kit with refusing a `cd <absolute path>` prefix or a here-string drop that credit (#20)
- The upgrade skill's clean `lifecycle doctor` reading no longer allows for a newer-kit note (#20)
- `docs/guide.md` says how the plugin and a clone of the kit each take a new release (#20)

### Removed
- `lifecycle doctor` no longer asks the kit's remote once a day whether a newer release is out (#20)
- A gist mirror no longer moves onto the kit by its `.gist-revision`: it adopts like any copy (#20)
- The kit's hook no longer refuses a here-string or a `cd <absolute path>` prefix in a session's command (#20)
- `lifecycle guides push` no longer takes `-m` (#20)

## [0.6.0] — 2026-11-21

### Changed
- `lifecycle guides push -F <file>` takes the changelog line and, below it, the reason the kit commit keeps as its body (#19)
- `lifecycle guides push` refuses a message with no line or no reason, or one naming an issue in a form GitHub links (#19)
- The method's README and the complete skill say what a push's reason holds: the gap the edit closes, in the kit's words (#19)

### Removed
- `lifecycle guides push -m`, which the message file replaces (#19)

## [0.5.0] — 2026-11-21

### Added
- `UPGRADING.md` holds the steps each release asks of every repository, which doctor and `lifecycle upgraded` print (#18)

### Changed
- The kit's changelog follows `project_kickstart.md`'s style: dated releases, grouped, one claim per entry (#18)
- `lifecycle doctor` lists each upgrade step a repository owes under its release, oldest release first (#18)
- A kit issue in a session-start note or an *Upgrade* line reads `orwir/lifecycle-kit#N`, never the repository's own (#18)
- `lifecycle guides push` adds a dated release to the kit's changelog with its line under Changed (#18)
- `lifecycle guides push` refuses a line over 120 characters, one that welds a second claim, or one naming an issue (#18)
- `lifecycle upgraded` prints each step a release requires on its own line (#18)

## [0.4.2] — 2026-11-21

### Fixed
- The release workflow recipe's ship job refuses a re-run once the branch has moved or the version is tagged

## [0.4.1] — 2026-11-21

### Changed
- `project_kickstart.md` and `idea_gauntlet.md` send turning the kit on to the kit's `docs/guide.md`
- The kit's setup and settings moved from its README to `docs/guide.md`
- The kit's README is a front page with an install prompt any agent follows

## [0.4.0] — 2026-11-21

### Added
- `lifecycle release <commit>` dispatches the release workflow on a reviewed commit and watches the run (#9)
- `lifecycle release` says why the release workflow refused a run (#9)

### Changed
- Repositories: a production and integration branch pair becomes one `main`, on GitHub and in every clone (#9)
- Repositories: `.lifecycle.toml` drops `[branches] protected` and names a release workflow under `[release]` (#9)
- Repositories: the workflow that ran on a push to the production branch becomes a dispatched `release.yml` (#9)
- Repositories: every other name of the old branches becomes `main`, in workflows, hooks, scripts and docs (#9)
- Repositories: `.claude/settings.json` asks before a release dispatch instead of denying a production push (#9)
- Repositories: an ADR that records the release-PR trigger gets a successor for the release workflow (#9)
- The method keeps one long-lived branch, `main` (#9)
- A release is a version-bump commit on `main`, reviewed on a compare link (#9)
- A dispatched release workflow ships the reviewed commit and creates its tag (#9)
- A hotfix ships from a `hotfix/*` branch cut from the last tag, then merges into `main` with a merge commit (#9)
- `branches.integration` defaults to `main` (#9)
- `branches.protected` is read and ignored until a repository removes it (#9)
- The upgrade skill makes a `Repositories:` change outside the tree first, in a run of its own (#9)
- The upgrade skill makes a change outside the tree only on the maintainer's go-ahead (#9)
- `task_review.md` names the integration branch where it said `develop` (#9)

### Removed
- The release PR, its fast-forward and the hotfix forward-merge (#9)
- `lifecycle guard` (#9)
- Repositories: a push guard, a deploy guard or a branch-sync script, with its tests (#9)

## [0.3.1] — 2026-11-21

### Fixed
- On Windows, a hung kit remote no longer holds `lifecycle doctor` past the release check's 3 s timeout (#6)
- A release check cut off at its timeout stops git and its remote helper instead of leaving them running (#6)

## [0.3.0] — 2026-11-20

### Added
- `[templates]` in `.lifecycle.toml` names the templates a repository follows, each with the file it ports into (#5)

### Changed
- Repositories: a repository whose `AGENTS.md` follows another template lists it under `[templates]` (#5)
- Repositories: `AGENTS.md` drops the sentence that says which template it follows (#5)
- `lifecycle upgrade` replaces and names the templates `[templates]` lists (#5)
- The upgrade skill makes a `Repositories:` change to `.lifecycle.toml` before the upgrade reads the settings (#5)
- On a first move onto the kit, `lifecycle doctor` and `lifecycle upgraded` list every `Repositories:` line (#5)
- The reviewer's guard refuses an option appended to a command that `[review] allow` lists (#5)
- The ideas-home template names its template in `.lifecycle.toml` instead of a sentence in its *Checks* (#5)

## [0.2.2] — 2026-11-20

### Changed
- An ideas home runs `lifecycle doctor` at session start
- An ideas home names the kit's files in its layout
- An ideas home's `AGENTS.md` says which template it follows
- The ideas-home bootstrap names `.lifecycle.toml`

## [0.2.1] — 2026-11-20

### Fixed
- The session-start note shows non-ASCII text whatever the console's code page, instead of crashing on it

## [0.2.0] — 2026-11-20

### Added
- Repositories: `.claude/settings.json` allow-lists `lifecycle upgraded` beside the kit's other read commands
- The briefs' *Upgrade* line says what an upgrade brought
- `lifecycle doctor` lists the kit's changes since the repository's release
- `lifecycle doctor --json` for agents
- `lifecycle upgraded` reads from the tree an upgrade the integration branch lacks
- Once a day, `lifecycle doctor` notes when the kit's remote has a newer release than this machine's kit
- A release states what every repository must change in `Repositories:` lines, which the upgrade skill makes

### Changed
- A repository behind the installed kit upgrades as its task's first step
- `lifecycle doctor` names each finding's fix
- `lifecycle upgrade` replaces the issue and PR templates a repository kept word for word, leaving adapted ones
- The AGENTS template moves board cards with `lifecycle board` (#3)
- The release skill finds the release checklist `AGENTS.md` names (#3)

### Removed
- `lifecycle doctor --require-current`, which the skills replaced with `doctor --json`

## [0.1.0] — 2026-11-20

### Added
- The method, imported from the lifecycle gist at f3b9b7e with its history
- The `lifecycle` command: settings, doctor, upgrade, guide check and push, board, push and deploy guards, agent hooks
- Skills: clarify, review, handback, complete, release, upgrade
- The read-only reviewer agent
- The Claude Code plugin and its marketplace
