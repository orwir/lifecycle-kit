# lifecycle-kit — Codebase Review

Parent issue: #133
Goal: does the kit's code still hold what its docs claim, and what can go?
Scope: at `next` `5d0a5f8` (v3.0.0): `tools/`, `bin/`, the hooks and both adapters, `tests/`, CI, the settings, and the claims `README.md`, `AGENTS.md`, `docs/guide.md`, the skills and `method/` make about them. Out: whether the method's and the skills' text is good guidance (`llm_review.md`'s question), and the repositories on the kit.
Phases skipped deliberately: 6 (database), since the kit stores nothing of its own.
Run by: the leading session, every phase, with one fresh reviewer agent (Claude) checking each wave's claims (D1 A, D2 A, 2026-12-23).

**How to use this file**

- Phases run in the waves the kind's guide names; fixes land in phase order, so later
  phases can assume earlier ones landed.
- Each task starts with a 1–2 line **Why** and a **Scope** list.
- Each task is a prompt, not a design: its first deliverable is a short analysis
  (findings + suggested changes); it is implemented only once the maintainer authorizes.
- Broken state between tasks is fine; fix at checkpoints (end of phase or of session).
- Frozen at close-out, 2026-12-23; the parent issue carries what follows.

## Conclusion

**Mostly yes: the code holds what its docs claim.** The review found 26 things: one real bug, seven cases of drift, four drift-prone spots, six cleanups, five minor ones and three decisions, all three now taken (*Per-phase yield*). Four could lose work or publish it unasked: P4 #3 and P7 #1, #2 and #4. No case is on record for the first two; the other two were not searched for.

**Where it does not hold is mostly what a push or a deletion rests on.** On the kit's own `main`, `checkpoint` commits and pushes in a clone that does not know its default branch: the real bug, P7 #1. `land` deletes a branch on its last commit's patch alone, lands a checkpoint that sits below HEAD, and creates an integration branch origin lacks (P7 #2 to #4). In all four, an answer that is missing or read in part passes as a yes, and all four came with one commit, `843a3d3`, three days before this review (*Task-time yield*). `lifecycle ci` makes the same slip away from any push: it says "passed" where one of two expected workflows never ran (P8 #3).

**What can go is small.** About 350 lines, tests included, more than half of them `land`'s way to land with no remote, which goes by D9 (*Simplification ledger*). Landing by a pull request, about 710 lines, stays (D8).

**The suite catches most of what was planted.** Of seven planted faults five failed a test. The two that failed none are a broken fold in `checkpoint` (P10 #5) and a pull request's pending check read as done, a risk `8abf41f` named and accepted.

**In a cloud session part of the kit does not work.** GitHub's GraphQL is refused there, and with it the `gh issue` calls the skills name (P8 #2); and where git lacks `--relative-paths`, as here, the gate can't pass (P10 #1).

**Left out as not verified, with what would settle each:**

- That `board`, `merge`, `gh issue edit` and `gh issue close` are refused in a cloud session as the reads are (P8 #2): a run of each there.
- That a reviewer has no need of `merge-base` (P1 #2): the first review that misses it.
- The suite and `bin/lifecycle.cmd` on Windows, beyond what CI runs: a Windows machine.
- `agy plugin validate`: a machine with Antigravity.
- A live board and a live release: the next task and the next release run from a machine.
- What failed inside past sessions: their logs, on the maintainer's machines.
- Six external links that refused the request: a signed-in browser.
- Phase 5's results: on the parent issue, once its fixes ship.

## Where the request's premise fails

None. The request, "Do a codebase review of lifecycle-kit", assumed nothing about what it would find.

## Questions for the maintainer

**Q1.** Does any repository on the kit besides the kit, murmur, my-devices and ideas (kotland, say) land by a pull request, have no remote, or have a board that still shows a Ready column? Waits on it: `ready-rename`, and D8's recommendation.

Answered 2026-12-23: no. All work the same way; the Ready column is gone for good, and every board should use GitHub's standard columns; repositories with no remote exist, none on the kit, and the maintainer expects each to get a remote in time. It frees `ready-rename` and raises D9.

---

## Phases

| Phase | Topic | Wave |
|---|---|---|
| 0 | Baseline and reads | — |
| 1 | Documentation truth-up | 1 |
| 2 | Repository, comment and docstring hygiene | 1 |
| 3 | Architecture: 3.X the map; then 3.W, 3.Y, 3.Z (no ADRs here: read against `CHANGELOG.md` and the commits instead) | 1; then 2 |
| 4 | Configuration: `.lifecycle.toml`, the plugin manifests | 1 |
| 5 | Security. 5.4 and 5.6 n/a: no web surface, no tenants | 1 |
| 6 | Database: skipped | — |
| 7 | Landing and cleanup: `base`, `checkpoint`, `land`, `merge`, `tidy` | 2 |
| 8 | The GitHub surface: `ci`, `ship`, `board` | 2 |
| 9 | Errors and what a failure tells its reader | 2 |
| 10 | Tests | 1 |
| 11 | Operations: CI, the pre-push hook, the launchers, the release | 2 |
| 12 | Close-out | — |

## Phase 0 — Baseline and reads

### 0.1 Baseline

Linux, Python 3.13.18, git 2.43.0, 2026-12-23, at `5d0a5f8`.

| Metric | Baseline (2026-12-23) |
|---|---|
| Lint issues (`ruff` 0.14.1, CI's pin) | 0 |
| Tests | 473: 472 passed, 1 failed (see below) |
| Coverage, statements | 97% (2,000, 54 missed); lowest `checkpoint.py`, 86% |
| Wall time, four workers | 11 s |
| Source lines, `tools/` | 3,593 |
| Test lines, `tests/` | 5,736 (1.60 × source) |
| Method lines, `method/` | 4,245 |
| Runtime dependencies | 0 |
| `claude plugin validate .` | passed |
| CI on `next` and `main` at `5d0a5f8` | success |
| Open issues | 22 |

- The failure: `test_tidy.py::test_a_detached_worktree_whose_folder_is_gone_goes_by_its_entry[relative]`. seen — `git worktree add --relative-paths` exits 129, and `git worktree add -h` lists no such option in this git. CI's git has it. Taken up in Phase 10.
- Not run: `agy plugin validate`, as `agy` is not installed here; the suite on Windows, which CI reads.

### 0.2 Reads

- **Last code review:** none on record; this is the first. The one short review of the kind is `2026-11-test-suite-review.md`, at `c2bb978`. Its follow-up, #104, was closed as not planned by the 1.0 cut, without running.
- **Its yield:** Phase 10 alone, no bug found in the suite. No comprehensive review has read the rest of the code.
- **Test-suite triggers** (`codebase_review.md` § When to use): not fired. Test lines went from 7,090 to 5,736 since that review. Since v1.0.0 they grew 30% (from 4,425), the source 23% (from 2,928).
- **Its rows, as #104 left them:**
  - `suite-runtime-windows`: answered by #99.
  - `brief-return-checks-into-34`: moot; `tests/` holds no `test_briefs.py` or `test_returns.py`.
  - `kit-coverage-floor`: Open, carried into this register.
  - `prose-pins-on-contact`: Open, carried; Phase 10 counts what the 1.0 cut left.
  - `suite-env-own-probe`, `snapshot-asserts-to-behaviour`: action items, read again in Phase 10.
- **Other kinds:** no IA, LLM, UX or design review on record. The economy and orchestration reviews and the economy study have no open row; #118 keeps the study's two leftovers, neither in this scope.
- **`Watch:` lines this scope meets,** each checked by its phase: a pull request's pending check read as done (`8abf41f`); a push with no timeout (`843a3d3`); a rebased branch judged by its tip's patch alone (`2524087`); the session start's 15 s timeout (`8d0e2db`); a sentence pin accepted as a test (`c4c8f27`), whose trigger is a second review meeting the class.
- **Open issues in scope,** cited and not found again: #15 (landing by approval in a shared repository, read only at close-out), #72 (Dependabot, CodeQL, secret scanning), #101 (CI's Python), #102 (guards by a command's spelling), #114 (`lifecycle ci` and GitHub's index), #126 and #51 (comment rules), #127 (local == CI), #132 (a release without a terminal).

### 0.3 Where to read deep

- **Hotspots since v1.0.0:** `cli.py` 7 changes, `tidy.py` 5, `land.py` and `hook.py` 3 each. Over all history: `cli.py` 39, `doctor.py` 15, `hook.py` 12.
- **Bug issues:** 17, all closed. Two of the three since 1.0 are landings: #122, #130.
- **So:** Phases 5 and 7 read whole files; Phases 8 and 9 follow the failure paths.

#### Claim check (Phase 0)
- Baseline counts, growth since v1.0.0, hotspots: true · stand.
- What #104 left: unverifiable to the checker, which could not open the issue · settled by reading it: closed 2026-12-02 as not planned, its closing comment naming the 1.0 cut · stands.

### Leads for the phases

Noticed while reading `tools/` whole for this phase. None is a finding: each is inferred and unchecked until its phase takes it.

- **3:** seven modules each wrap `git` in a subprocess call of their own, and two wrap `gh`; `land`, `checkpoint`, `merge` and `doctor` call `tidy`'s private functions, so `tidy` doubles as the git library. Settled: P3 #3, P8 #1.
- **3:** `config.find_root` falls back to the git top level, where by its own walk no `.lifecycle.toml` can be. Settled: P4 #2.
- **4:** `config.parse` checks the types of lists and tables, not of `integration`, `owner`, `number` or `workflow`. Settled: P4 #3.
- **7:** `land` reads the placeholder message on HEAD alone, not on the commits below it. Settled: P7 #3.
- **7:** `land` deletes the task's branch on origin by its tip's patch alone, whatever sits below the tip. Settled: P7 #2.
- **8:** `lifecycle ci --pr` is refused in a cloud session, where GitHub's GraphQL is off (seen: HTTP 403); `merge` and `board` read by it too. Settled: P8 #2.
- **9:** with `gh` not on PATH, or a `-C` folder that does not exist, the command ends in a Python traceback (seen, both). Settled: P9 #1.
- **10:** the one failing test needs a newer git than this container's, and fails where it could skip with a reason. Settled: P10 #1.

## Phase 1 — Documentation truth-up

Read: `README.md`, `AGENTS.md`, `docs/guide.md`, `.github/SECURITY.md` and both reviewer definitions whole; `UPGRADING.md`, `CHANGELOG.md`, the skills and `method/` by sweep.

#### Checks run (Phase 1)
- Commands and flags the docs and skills name, against `--help`: clean. Each of the 28 distinct spellings the sweep found names a subcommand and flags the parser takes.
- The guide's two lists of subcommands, against the parser: finding → #1
- Settings keys in `docs/guide.md` § Settings, against `config.py`: clean, the same seven keys.
- Environment variables: clean. `tools/` and `bin/` read none; the Claude hooks use `${CLAUDE_PLUGIN_ROOT}`, which the host supplies.
- Version string: clean. `3.0.0` is in the two plugin manifests alone, held equal by `test_antigravity.py`, beside the dated `UPGRADING.md` heading.
- `CHANGELOG.md` against the tags: clean, 41 sections and the same 41 tags.
- ADR status: n/a, the kit keeps none.
- Links inside the repository: clean. Of 123, 17 don't resolve here and none is a live defect: 14 sit in the frozen 2026-11 review, 2 in a template that is copied elsewhere, 1 is the machinery's own example.
- External links: 45 of 51 answered 200 and none 404. Unrun for 6, which answered 403 or 429: two GitHub pages that want a login, gitleaks' repository, which this session may not read, and three pages on two sites that refused the request.
- Section references: clean, held by `test_section_refs.py`.
- Docstrings that claim callers or behaviour, all sixteen files of `tools/lifecycle/` read whole: clean.
- The two reviewer definitions, compared line by line: finding → #2
- 1.B orientation: clean. Each live doc says what it covers and for whom before its first `##`.
- 1.B paragraph density: counted in the snapshot. Whether the method's and the skills' text should be shorter is `llm_review.md`'s question, out of scope here.
- 1.B lists held twice: finding → #1. The adapter's file list (`AGENTS.md`, `docs/guide.md`, `SECURITY.md`) and the gate's commands (`AGENTS.md`, `.lifecycle.toml`) are in step.
- 1.B retired names: clean. "Ready" is left in history and `UPGRADING.md` alone.

#### Snapshot (Phase 1)

Lines over 700 characters, tables, the changelog and the reviews excluded:

| File | Lines | Longest |
|---|---|---|
| `UPGRADING.md` | 14 | 1,456 |
| `method/task.md` | 8 | 1,255 |
| `method/project_kickstart.md` | 6 | 1,475 |
| `method/codebase_review.md` | 3 | 888 |
| `docs/guide.md`, `README.md`, `method/review_machinery.md` | 2 each | 934, 842, 1,347 |
| three skills, one reviewer definition, three more files in `method/` | 1 each | 1,309 |

#### Findings (Phase 1)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | The guide's layer table lists the subcommands and leaves out `checkpoint`, which its own § Staying current describes. The commit that added `checkpoint` edited this file and missed the row. The row also has no `where`. | [`docs/guide.md:109`](../guide.md#L109) | seen — the row reads "settings, doctor, board, base, lenses, ci, merge, land, release, tidy, hooks"; `lifecycle --help` lists `checkpoint`; `843a3d3` added it and changed `docs/guide.md` | **Drift** |
| 2 | The two reviewer definitions list different git reads: `merge-base` is in the Antigravity copy alone. The core's rewrite dropped it from both, and the adapter, made again three days later, brought it back; neither commit says why. The test that compares the two reads their headings and packet names, not this list. | [`antigravity/agents/lifecycle-reviewer.md:35`](../../antigravity/agents/lifecycle-reviewer.md#L35), [`agents/reviewer.md:23`](../../agents/reviewer.md#L23) | seen — `diff` of the two files; `git show` of `7f26d90` and `87aec43`. That a reviewer has no need of it: inferred, as the base comes from `lifecycle base` and [`test_base.py:131`](../../tests/test_base.py#L131) bans the word from the skills and the method | **Drift** |

#### Action items (Phase 1)
- [x] **`guide-subcommands-once` [FILED → #134]** — One list of subcommands in the guide. Addresses #1. In the layer table, "the `lifecycle` command, whose `--help` lists its subcommands" takes the names' place; *Staying current* goes on describing the ten a task or a release meets.
- [x] **`reviewer-copies-in-step` [FILED → #134]** — Drop `merge-base` from the Antigravity definition's list. Addresses #2.

#### Claim check (Phase 1)
- #1, `reviewer-copies-in-step`: true · stand.
- #2: partly true, its history wrong · corrected.
- Density: partly true, bytes counted as characters · recounted. The changelog against the tags: true.
- Settings keys and environment: partly true, the hooks' one variable left out · corrected.
- `guide-subcommands-once`: partly true, *Staying current* names ten of the thirteen · the fix points at `--help` instead.

What can go: the guide's second list of subcommands.

## Phase 2 — Repository, comment and docstring hygiene

#### Checks run (Phase 2)
- Comments that restate the code: clean; every comment in `tools/` read, the tests' only counted.
- Historical references: clean. No issue number in `tools/`; one date, on when an outside tool's contract was confirmed.
- Stale claims, comments and docstrings against the code: clean.
- Docstrings longer than their function: clean, none in `tools/`.
- `TODO`, `FIXME`, `XXX`, `HACK`: clean, none.
- Oversized comments: clean, measured in the snapshot. The kit's `AGENTS.md` holds no comment budget; #51 and #126 hold that question, and the lengths show no need for one today.
- Module headers with rationale: clean. The five longest (`board`, `tidy`, `land`, `merge`, `checkpoint`) state what the command promises and which outside behaviour forces it; the kit keeps no ADRs to move them to.
- Names nothing in the tools uses (`vulture`, then each hit and `board.Setup`'s fields by `git grep`): finding → #1
- Tracked build output, caches and strays: clean.

#### Snapshot (Phase 2)

| Measure | `tools/` | `tests/` |
|---|---|---|
| Prose share (comments and docstrings ÷ non-blank lines) | 16% | 6% |

| Kind, over both | Count | Within | Longest |
|---|---|---|---|
| Own-line comment blocks | 58 | 2 lines: 98% | 3 |
| `#:` doc comments | 52 | 1 line: 87% | 2 |
| Function and class docstrings | 218 | 4 lines: 98% | 9 |
| Module headers | 27 | 15 lines: 85% | 48 (`board.py`) |

#### Findings (Phase 2)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | Five names could go: `ci.runs_on` is called by tests alone and wraps `expecting`; `Setup.created`, `.linked` and `.written` are set and read by tests alone; `board.COLUMNS`, which `cli` reads twice, is a second name for `STATUSES`. | [`ci.py:219`](../../tools/lifecycle/ci.py#L219), [`board.py:64`](../../tools/lifecycle/board.py#L64), [`board.py:305`](../../tools/lifecycle/board.py#L305) | seen — `git grep -nw` for each; with `runs_on` gone and its four asserts on `expecting`, `test_ci.py` and `test_ci_wait.py` pass (63) | **Cleanup** |

#### Action items (Phase 2)
- [x] **`unused-names` [FILED → #134]** — Delete the five names. `cli.py:241` and `:258` read `STATUSES`; the tests read `expecting` and the report's lines. Addresses #1.

#### Claim check (Phase 2)
- #1: partly true, `COLUMNS` being read in `cli` · corrected. `unused-names`: partly true, that edit left out · added.
- Issue numbers, markers, longest headers: true · stand.

What can go: five names, about 15 lines with their tests' edits.

## Phase 3 — Architecture: 3.X, the concept map

The map alone; 3.W, 3.Y and 3.Z read it in wave 2. There is no architecture doc: the code was read whole.

#### Checks run (Phase 3.X)
- Concept map: written, below.
- 3.W, 3.Y, 3.Z: run in wave 2, below.

#### Snapshot (Phase 3.X)

**Subsystems**

| Module | Purpose |
|---|---|
| [`cli.py`](../../tools/lifecycle/cli.py#L402) | The one entry: parses, dispatches 13 subcommands, prints, turns six error types into exit 1 |
| [`config.py`](../../tools/lifecycle/config.py#L136) | `.lifecycle.toml` into a frozen `Config`; an unknown key is an error |
| [`base.py`](../../tools/lifecycle/base.py#L37), [`lenses.py`](../../tools/lifecycle/lenses.py#L57) | What a work round measures from, and which reviewers its diff calls |
| [`checkpoint.py`](../../tools/lifecycle/checkpoint.py#L81), [`land.py`](../../tools/lifecycle/land.py#L52), [`merge.py`](../../tools/lifecycle/merge.py#L143) | A task's work kept as one pushed commit, then landed by push or by pull request |
| [`tidy.py`](../../tools/lifecycle/tidy.py#L584) | What a landing leaves behind: the primary checkout, worktrees, branches |
| [`doctor.py`](../../tools/lifecycle/doctor.py#L141) | Offline notes before a task, each naming its fix |
| [`ci.py`](../../tools/lifecycle/ci.py#L322), [`ship.py`](../../tools/lifecycle/ship.py#L148) | Wait on CI; dispatch a release and watch it |
| [`board.py`](../../tools/lifecycle/board.py#L205) | The GitHub project board: moves and setup |
| [`hook.py`](../../tools/lifecycle/hook.py#L41) with `readonly.py` | Agent hook events in, answers out |

**Layers.** `bin/lifecycle` or `bin/lifecycle.cmd` → `cli.main` → one module per subcommand → `git` or `gh` as a process. No module but `cli` prints, save progress lines in [`ci.py:240`](../../tools/lifecycle/ci.py#L240) and [`ship.py:158`](../../tools/lifecycle/ship.py#L158). The adapters (`hooks/`, `hooks.json`, `hooks-reviewer.json`, `agents.json`, the manifests) hold wiring alone.

**Configuration.** Seven keys in `.lifecycle.toml`; no environment variable but the host's `${CLAUDE_PLUGIN_ROOT}` in the Claude hooks. State: none of the kit's own; it reads git's refs, reflogs and worktree entries, and GitHub.

**Data flow of a task.** `checkpoint` at each turn's end (reads origin's copy, commits or amends, pushes leased) → `base` → `lenses` → `checkpoint -F` with the landing's message → `land` (pushes HEAD to the integration branch, then deletes the task's branch, leased) → `ci` → `board <N> Done` → `tidy`. `test_journeys.py` walks it.

**Load-bearing names**

| Name | Where | Used by |
|---|---|---|
| `Config`, `load` | [`config.py:42`](../../tools/lifecycle/config.py#L42), [`:136`](../../tools/lifecycle/config.py#L136) | `cli`, `doctor`, `hook`, `lenses` |
| `tidy._run`, `tidy._git` | [`tidy.py:104`](../../tools/lifecycle/tidy.py#L104), [`:114`](../../tools/lifecycle/tidy.py#L114) | `tidy`, `checkpoint`, `land` |
| `tidy._why`, `tidy._refusal` | [`tidy.py:124`](../../tools/lifecycle/tidy.py#L124), [`:154`](../../tools/lifecycle/tidy.py#L154) | `checkpoint`, `land`; `tidy` and `merge` the first |
| `tidy.worktrees` | [`tidy.py:166`](../../tools/lifecycle/tidy.py#L166) | `tidy`, `land`, `merge` |
| `tidy._made`, `tidy._on`, `tidy._off` | [`tidy.py:332`](../../tools/lifecycle/tidy.py#L332), [`:367`](../../tools/lifecycle/tidy.py#L367), [`:375`](../../tools/lifecycle/tidy.py#L375) | The test of "landed", by reflog and patch; `land` the second |
| `merge._on_origin` | [`merge.py:70`](../../tools/lifecycle/merge.py#L70) | `merge`, `checkpoint`, `land` |
| `ship.gh`, `ship.read` | [`ship.py:46`](../../tools/lifecycle/ship.py#L46), [`:64`](../../tools/lifecycle/ship.py#L64) | `ship`, `merge`; `ci` the second |
| `board.gh`, `graphql` | [`board.py:144`](../../tools/lifecycle/board.py#L144), [`:158`](../../tools/lifecycle/board.py#L158) | `board`, `cli` the first |

**Leads for wave 2,** each unchecked until its phase took it, all settled there:

- **3.Y:** seven modules start `git` themselves (`base`, `cli`, `config`, `doctor`, `lenses`, `merge`, `tidy`), two start `gh`. `checkpoint` and `land` call `tidy`'s and `merge`'s private functions on 46 lines, so `tidy` is the git library in all but name.
- **3.Y:** `land._on` has the body of `tidy._ancestor`, while `tidy._on` asks another question; `land._push` calls both `_on`s eight lines apart. `doctor._same` and `tidy._same` ask one question two ways.
- **3.Y:** `land` and `tidy.fast_forward` each fast-forward a checked-out branch and word its edits, a refusal and the result alike.
- **7:** `checkpoint._keep` ignores the result of its first `git reset --soft` ([`checkpoint.py:71`](../../tools/lifecycle/checkpoint.py#L71)), then commits and says "folded".
- **8:** `board.gh` has no timeout and no retry; `ship.gh` has the first and `ship.read` both.

#### Claim check (Phase 3.X)
- The map: partly true, the data flow's order and the hooks' variable wrong · corrected.
- Load-bearing names: partly true, three user lists wrong · corrected.
- The five leads: true, as far as the source shows them · stand.

What can go: nothing yet; the first two leads are where wave 2 looks.

### 3.W, 3.Y and 3.Z — what the map rests on

#### Checks run (Phase 3.W, 3.Y, 3.Z)
- 3.W, each load-bearing name against the commit that brought it: in the snapshot; finding → #1, #2, #4, #5
- 3.Y, `git` started in seven modules: finding → #3. One shared module was weighed and not taken, below.
- 3.Y, `gh` started in two: finding → Phase 8 #1
- 3.Y, `land` and `tidy.fast_forward`: clean, one moves the branch a task lands on, the other follows origin's; about 12 lines alike.
- 3.Y, `test_ci.py` beside `test_ci_wait.py`, `hooks.json` beside `hooks/hooks.json`: clean, two surfaces each.
- 3.Z: n/a for ADRs, the kit keeps none. Instead 26 names the changelog or the commits retired, by `git grep` outside history: clean. Two are left, as a refused or an unknown example in a test.

#### Snapshot (Phase 3.W)

| Name | Why it is shaped so | Does the reason hold? |
|---|---|---|
| `Config`, `load` | One settings file, a typo an error (`e072dde`) | yes |
| `tidy.worktrees`, `_made`, `_on`, `_off` | A landed branch is told by its reflog, since a reset may have dropped a commit, and by its patches, since a rebase rewrites them (`44e36ab`, `822eb9a`, `2524087`) | yes; `land` borrows `_on` for another question, Phase 7 #2 |
| `merge._on_origin` | Origin's branch is read just before it is deleted (`249284f`), and now before each leased push (`843a3d3`) | yes |
| `ship.gh`, `ship.read` | A read is retried, a dispatch never (`fba47d8`) | yes |
| `board.gh` | The first `gh` runner (`e072dde`), older than `ship.gh` and its time limit | in part, Phase 8 #1 |
| `land` with no remote | The maintainer's local-only repositories (`91b632f`, #121, #122) | no: none was on the kit then (#122), and none is now (Q1), #5 |
| `merge`, `ci --pr` | The feature-branch flow a repository could choose (`249284f`, `18b7500`), as murmur did | not yet in any repository read; kept for shared ones, #1 |
| `board setup`'s Ready rename | Boards made by a kit before 2.0 (`5288e11`) | no: no board has the column (Q1), #2 |
| `doctor --json`, `Finding.level` | The skills and templates read them (`3a40726`) | no, #4 |

#### Findings (Phase 3.W, 3.Y, 3.Z)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | Landing by a pull request has no user among the four repositories read. murmur used it until 2026-12-06 and has pushed since; the kit and my-devices push; ideas has no pull request. `843a3d3` kept it as a choice, and the kickstart offers it to a repository with more than one contributor. It costs about 210 lines of code and 500 of tests. | [`merge.py:143`](../../tools/lifecycle/merge.py#L143), [`ci.py:371`](../../tools/lifecycle/ci.py#L371) | seen — each repository's `AGENTS.md` and pull requests, read 2026-12-23; murmur's upgrade commit of 2026-12-21: "as all 70 commits since the kit 2.0 upgrade did". Repositories not read: none lands so (Q1) | **Decision pending** |
| 2 | `board setup` still renames an older board's Ready column. murmur's upgrade says its board moved; `5288e11` planned the kit's own for the same day. | [`board.py:284`](../../tools/lifecycle/board.py#L284) | seen — both commits' messages. The boards themselves, these and others: the maintainer's answer to Q1 | **Drift** |
| 3 | Two helpers are second copies: `land._on` has the body of `tidy._ancestor`, and shares its name with `tidy._on`, which asks something else; `doctor._same` is `tidy._same` without its first test. | [`land.py:48`](../../tools/lifecycle/land.py#L48), [`tidy.py:363`](../../tools/lifecycle/tidy.py#L363), [`doctor.py:134`](../../tools/lifecycle/doctor.py#L134), [`tidy.py:191`](../../tools/lifecycle/tidy.py#L191) | seen — read side by side; `land._push` calls both `_on`s eight lines apart | **Cleanup** |
| 4 | Nothing reads `doctor --json` or a finding's `level` any more: the skills and templates that did dropped them by `bdd6c79`, and every finding is a note. | [`cli.py:294`](../../tools/lifecycle/cli.py#L294), [`doctor.py:35`](../../tools/lifecycle/doctor.py#L35) | seen — `git grep` finds the flag in the parser, one list of commands and the tests; murmur's settings allow `lifecycle doctor` and name no flag | **Cleanup** |
| 5 | `land` has a second way to land, for a clone with no remote, that no repository on the kit needs. It came for local-only repositories expected on the kit; those that exist are not on it, and the maintainer expects each to get a remote in time. | [`land.py:66`](../../tools/lifecycle/land.py#L66) | seen — Q1's answer; #122: "none is on the kit today"; with the path a one-line refusal in a scratch worktree, `land.py` goes from 173 lines to 124 and only the path's own tests fail | **Decision pending** |

#### Action items (Phase 3.W, 3.Y, 3.Z)
- [x] **`pull-request-landing` [NOT TAKEN]** — Does the kit still land by a pull request? (D8) Addresses #1. Decided (B), 2026-12-23: the maintainer plans repositories with other people. #15 has held that plan since 2026-11-21, and this review, which recommended (A) at first, missed it. Two gaps to close before the first of them go to a child, #135: the review skill takes a pull request only where its branch is checked out and its issue holds an accepted plan, so one from outside the kit's flow stops there; and a cloud session refuses the kit's own route, `gh pr create` and `lifecycle merge` (P8 #2), leaving the session to find GitHub's REST one.
  - **(A) Remove it** until a repository needs it: `lifecycle merge`, `ci --pr`, their tests, and what offers them in the skills, the guide, the templates and the kickstart. It owes a step in `UPGRADING.md`, since 3.0.0 has repositories name `lifecycle merge` in their gates, and so a major release.
  - **(B) Keep it,** for the first repository with a second contributor.
  - **Recommended: (B),** was (A) until the maintainer named that plan.
- [x] **`no-remote-landing` [FILED → #134]** — Does `land` still land with no remote? (D9) Addresses #5. Decided (A), 2026-12-23.
  - **(A) Remove it:** `land` refuses there in one line that says to add a remote. With it go its clauses in the complete skill, `task.md`, the guide, the command's help and the docstrings of `land` and `tidy`, and its tests; `base`, `checkpoint` and `tidy` keep their few lines for such a clone. No step in `UPGRADING.md`, as every repository on the kit has a remote.
  - **(B) Keep it,** for a local-only repository put on the kit before it has a remote.
  - **Recommended: (A).** `91b632f` built it because a task there stayed on its branch while every report said nothing was wrong. The refusal answers that, and Q1 names no repository that would meet it.
- [x] **`ready-rename` [FILED → #134]** — Delete the rename with its constants, words and test; with them go `_sent`'s `name` argument and the "(was …)" line. `UPGRADING.md`'s 2.0.0 step says to rename the column by hand before its `lifecycle board setup`, which would else add an empty Todo. Addresses #2. Q1 clears it: no board has the column.
- [x] **`doctor-json` [FILED → #134]** — Delete the flag, `level` and `as_dict`. Addresses #4.
- [x] **`second-copies` [FILED → #134]** — `land` calls `tidy._ancestor`, `doctor` calls `tidy._same`. Addresses #3.
- [x] **`one-git-module` [NOT TAKEN]** — One module for every `git` call would touch eight files, and no failure came from their being apart. The first task that needs one time limit on every push has its case (`843a3d3`'s `Watch:`).

#### Claim check (Phase 3.W, 3.Y, 3.Z)
- #1: partly true, its size too low · recounted. What the other repositories do: unverifiable to the checker, which reads this one alone · settled by reading them through GitHub's API · stands.
- #2, #3, `second-copies`, `one-git-module`, the retired names: true · stand.
- The 3.W table: partly true, five reasons or commits wrong and one name left out · corrected; the name is #4.
- `pull-request-landing`, `ready-rename`: partly true, their edits and the release they owe left out · added.

What can go: `land` with no remote, about 220 lines with its tests; `doctor --json`; the Ready rename; two helpers.

## Phase 4 — Configuration

#### Checks run (Phase 4)
- Dead keys: clean. Each of the seven has a reader: `integration`, `owner`, `number`, `workflow` and `paths` in `tools/`, `commands` in the skills and `task.md`, `read` in `task.md` alone.
- One-position switches: clean, no feature gate exists.
- Defaults stated twice: clean. `main` is the default in `config.py` alone.
- The two plugin manifests: clean. The six fields they share are identical; a test holds four of them, all but `description` and `author`.
- Validation at the boundary, twelve malformed files tried: finding → #1, #3
- Code no setting reaches: finding → #2

#### Findings (Phase 4)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | A `.lifecycle.toml` not saved as UTF-8 ends each command that loads it in a Python traceback, Claude's session-start hook among them, where a syntax error or an unknown key gets one line naming the file. No repository is known to have met it. | [`config.py:143`](../../tools/lifecycle/config.py#L143) | seen — `lifecycle config` and `lifecycle hook session-start` on a file opening with bytes `FF FE`: `UnicodeDecodeError`, exit 1 | **Minor** |
| 2 | `find_root`'s fallback to git's top level has nothing right to find: `load` looks for the file there, and the walk before it has already found none. What it does change is unwanted: with no `git` on PATH a folder outside the kit gets a traceback, not a plain line, and one Antigravity session note's header may name its folder. | [`config.py:75`](../../tools/lifecycle/config.py#L75), [`config.py:139`](../../tools/lifecycle/config.py#L139), [`hook.py:128`](../../tools/lifecycle/hook.py#L128) | seen — with the fallback gone the suite passes as before (472, the known failure aside); with `git` off PATH, `FileNotFoundError`. Run at close-out: with `GIT_WORK_TREE` exported, `lifecycle config` in a repository with no settings of its own reads another folder's | **Cleanup** |
| 3 | A wrong type in `integration`, `owner`, `number` or `workflow` passes `doctor`. For an integration branch named as a number and left unquoted (`integration = 2.0`) the result is silent and costly: the checks that protect the branch compare text with a number and miss, so `checkpoint` commits on it and a plain `tidy` deletes the local branch. No repository is known to have held one. | [`config.py:125`](../../tools/lifecycle/config.py#L125), [`checkpoint.py:87`](../../tools/lifecycle/checkpoint.py#L87), [`tidy.py:465`](../../tools/lifecycle/tidy.py#L465) | seen — in a scratch repository, `checkpoint` on `2.0`: "committed f7ba568 on 2.0"; `tidy` from another branch: "branch 2.0: deleted"; with `"2.0"` quoted, the first refuses and the second keeps it. `workflow = ["a.yml"]`: `release HEAD` raises `TypeError` | **Drift-prone** |

#### Action items (Phase 4)
- [x] **`settings-errors` [FILED → #134]** — `except ValueError` in place of `except tomllib.TOMLDecodeError`, which covers both; and the four plain keys checked for their type as the lists are, a wrong one an error naming the key. One test: an unquoted number is refused. Addresses #1, #3. The check is additive, since a branch deletion rests on it.
- [x] **`find-root-fallback` [FILED → #134]** — Delete the fallback; `find_root` returns None. Addresses #2.

#### Claim check (Phase 4)
- #1: partly true, "every command" and "every other broken file" too wide · corrected, and split: the types are now #3.
- #2: partly true, two more effects · corrected; the one with no `git` run and seen.
- Readers of the keys: partly true · corrected. `find-root-fallback`: true · stands.
- The first fix, which left the types unchecked as "loud at first use": partly true · the checker's case run, confirmed and made #3, the fix rewritten.

What can go: the fallback, eight lines and a `subprocess` import.

## Phase 5 — Security

#### Checks run (Phase 5)
- Every sub-check of the phase was walked but 5.4 and 5.6, n/a. What each found is held back until the fixes of the private route ship, and goes on the parent issue then. Two lines are held elsewhere in the open:
- Dependabot, CodeQL, secret scanning: open as #72, not found again here.
- 5.2, CI's unpinned tools: register row `ci-validator-unpinned`.

#### Findings (Phase 5)

None recorded here.

#### Action items (Phase 5)
- [x] **[REPORTED PRIVATELY]**

#### Claim check (Phase 5)
- `ci-validator-unpinned`: partly true, `pytest`'s choice being another commit's · corrected.
- The rest is held with the phase's results.

What can go: nothing.

## Phase 7 — Landing and cleanup

`base`, `checkpoint`, `land`, `merge` and `tidy`, read whole and run on scratch repositories with a bare origin.

#### Checks run (Phase 7)
- What enters and who validates: finding → #1, #3, #4
- What each push and deletion on origin rests on: finding → #1, #2. Each forced push and `land`'s deletion are leased; `merge`'s deletion can't be, as its docstring says. A push to the integration branch only fast-forwards.
- Refusals that say "nothing changed": clean but in two rare cases. A push cut off after the server took it reads as refused, and the next run finishes it; a commit hook that rewrites files and refuses leaves them rewritten.
- `checkpoint._keep`'s two unread `git reset` calls (3.X's lead): clean. A ref lock that stops a reset stops the commit too; a hook that refused the first reset alone got "folded" over one commit too many, nothing lost.
- What `tidy` deletes, by its reflog and patch tests: clean, but where the default branch is unknown: #1, and a clone with no remote, which `91b632f`'s `Watch:` holds.
- Time limits: `ls-remote` has one, no push has; `843a3d3`'s `Watch:` holds it, its trigger not met.
- Cost per command: in the snapshot.
- `Watch:` lines met: `2524087` (a rebased branch judged by its tip) and `8d0e2db` (the session start's 15 s): neither trigger met here. #2 is the first one's twin in `land`. Those of `91b632f` and `249284f`: not met either.

#### Snapshot (Phase 7)

One run each on Linux, a repository of a few commits.

| Command | `git` processes | Time |
|---|---|---|
| `base` | 4 | 0.13 s |
| `checkpoint` | 16 | 0.29 s |
| `land` | 12 | 0.19 s |
| session start, nothing to do | 13 | 0.16 s |
| session start, 20 unlanded branches | 113 | 0.48 s |
| session start, 20 landed branches | 273 | 1.06 s |
| session start, 40 landed branches | 533 | 1.87 s |

The branches were bare, so these are the floor: each landed one costs 13 processes once, 15 with a task's commit on it and 17 where that was rebased; each unlanded one 5 at every start.

#### Findings (Phase 7)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | `checkpoint` refuses to commit on the default branch, but learns which that is from `origin/HEAD` alone. In a clone without it, on the kit's own `main`, it commits and pushes to origin's `main`, the branch the marketplace serves. It reaches only a repository whose default branch is not its integration branch: the kit, of the four read. There, a session start also deletes the local `main`, which is harmless; a landing run from `main` asks origin to delete it, which origin refused; and `doctor` can't say the installed kit is old. | [`checkpoint.py:87`](../../tools/lifecycle/checkpoint.py#L87), [`tidy.py:411`](../../tools/lifecycle/tidy.py#L411) | seen — in a scratch clone after `git remote set-head origin -d`: "committed 72143a1 on main", "pushed to origin's main"; with `origin/HEAD` known, refused. All four clones in this cloud container lack it. That it has happened on a real branch: no sign, origin's `main` is at v3.0.0 | **Real bug** |
| 2 | `land` deletes the task's branch on origin when the patch of its last commit has landed, whatever lies below. Another session's commit there goes with it. The kit makes one commit a task, so it takes commits made by hand, and fetched here. | [`land.py:131`](../../tools/lifecycle/land.py#L131) | seen — origin's branch at "other session's work" and "feat: m", HEAD holding the second alone: "branch t on origin: deleted after the landing" | **Drift-prone** |
| 3 | `land` says it never lands a checkpoint still carrying its placeholder message, and reads HEAD's message alone. One below HEAD lands. | [`land.py:58`](../../tools/lifecycle/land.py#L58) | seen — "wip: checkpoint" under "feat: v" pushed to `next` | **Drift** |
| 4 | With a remote, `land` creates the integration branch where origin has none, so a repository on `master` with no `[branches]` gets a new `main`. With no remote it refuses and names the setting. `checkpoint` refuses first in the complete skill's order. | [`land.py:135`](../../tools/lifecycle/land.py#L135), [`land.py:68`](../../tools/lifecycle/land.py#L68) | seen — "pushed 3008ce2 to origin's main" beside `master` | **Drift-prone** |

#### Action items (Phase 7)
- [x] **`default-branch-asked` [FILED → #134]** — `checkpoint` already asks origin for its branch before it writes; the same call, `git ls-remote --symref origin HEAD refs/heads/<branch>`, names the default branch too, and `checkpoint` and `land` go by it. One test: on `main` in a clone without `origin/HEAD`, `checkpoint` refuses. Addresses #1. Tried in `checkpoint`: it refuses on `main` and goes on as before on a task's branch; the one test that fails puts its own function in the changed one's place. The session start stays offline, and its deletion of the local `main` stays.
- [x] **`land-reads-what-it-lands` [FILED → #134]** — On both paths `land` refuses where neither origin's nor the local integration branch is in the clone (one path, now D9 took A), and where any commit it would land is still named "wip: checkpoint"; it deletes origin's branch only where each commit there has landed, a merge commit counting as not. One test each. Addresses #2, #3, #4. Tried: each case above refuses or keeps the branch; a rebased task, a detached HEAD and a first landing on an empty origin still land; the tests pass, the known failure aside. They earn their place as writes to origin that would go wrong silently.

#### Claim check (Phase 7)
- #1 to #4: true · stand. One more effect of #1 · added.
- Processes per branch: partly true, the floor only · corrected.
- The clean lines: partly true, `merge`'s deletion, the hook that rewrites files and the clone with no remote left out · corrected.
- `Watch:` lines: true · two more named.
- `default-branch-asked`: partly true, the first command failing where the default branch isn't fetched, and a simpler one there · rewritten and tried.
- `land-reads-what-it-lands`: partly true, it refused a first landing on an empty origin, left the path with no remote open and let a merge commit through · rewritten and tried.

What can go: nothing here beyond Phase 3's.

## Phase 8 — The GitHub surface

`ci`, `ship` and `board`, read whole; GitHub's answers read from the source and the tests' fakes, as this session may not write to GitHub or reach its GraphQL.

#### Checks run (Phase 8)
- Every outside call has a time limit, a bounded retry and is safe to repeat: finding → #1. `ship.read` tries three times; the dispatch and the merge never repeat; a board's move run again makes the same order, and a setup that made a board prints the command that resumes it.
- What an unread answer is taken for: finding → #3. A release whose dispatch got no answer watches the one new run on its branch, which could be another's only where two are dispatched at once.
- `lifecycle ci` just after a push: open as #114, not found again here.
- What works where the host refuses GraphQL: finding → #2
- Calls per command: a board move makes 2 and 4 more per issue; `ci` one a read, every 15 s; `ship` one a read, every 15 s.
- The seam a test holds: clean, `gh` is faked in one place per module.
- A live board, a live release: unrun, no access.

#### Findings (Phase 8)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | `board` starts `gh` by a runner of its own, with no time limit, where `ship.gh` stops after 60 s. A call GitHub never answers holds the command for good. None is on record. | [`board.py:144`](../../tools/lifecycle/board.py#L144), [`ship.py:46`](../../tools/lifecycle/ship.py#L46) | seen — read side by side; no `timeout` in `board.py` | **Minor** |
| 2 | In a Claude Code cloud session GitHub's GraphQL is refused, and with it `lifecycle board`, `merge` and `ci --pr`, and each `gh issue` and `gh pr` call the skills and `task.md` name. An issue has a REST route, which the developer finds and the kit's reviewer may not run, so it can't read the ticket there; a project board has none, so a card stays where it was. #131, on cloud sessions, does not name this. | [`skills/clarify/SKILL.md:12`](../../skills/clarify/SKILL.md#L12), [`skills/complete/SKILL.md:19`](../../skills/complete/SKILL.md#L19), [`method/task.md:64`](../../method/task.md#L64) | seen — here, 2026-12-23: `gh issue view`, `gh issue list`, `gh pr view` and `lifecycle ci --pr 1` answer HTTP 403, "GraphQL is not available"; the REST path of a project is refused too. `board`, `merge`, `gh issue edit` and `close`: inferred, not run, as each writes | **Drift** |
| 3 | `lifecycle ci` promises that nothing unread is reported as passed, yet where two workflows run on a push and one starts, it says `passed` and never names the other. The kit has one workflow on a push; no repository is known to have met it. | [`ci.py:349`](../../tools/lifecycle/ci.py#L349), [`ci.py:7`](../../tools/lifecycle/ci.py#L7) | seen — two workflows on `push`, one run faked: exit 0, "passed on abcdef12 (main): a" | **Drift** |

#### Action items (Phase 8)
- [x] **`one-gh` [FILED → #134]** — `board.gh` calls `ship.gh`, which takes the input text, and raises its failure as a `BoardError`. Addresses #1.
- [x] **`cloud-steps` [FILED → #134]** — One sentence in `task.md`: where the host refuses GraphQL, an issue is read and written by `gh api repos/{owner}/{repo}/issues/<N>`, its text goes to the reviewer inside the packet, and a board move left undone is named in the report. Addresses #2.
- [x] **`ci-names-what-never-ran` [FILED → #134]** — Where fewer workflows ran than were expected, `lifecycle ci` ends `missing`, naming what passed and what is expected; the complete skill goes on from that on a push already. With #114, in the same function. Addresses #3.

#### Claim check (Phase 8)
- #1, `one-gh`: true · stand. `gh project create` cut off may have made its board, so its message says to look first.
- #2: partly true, three commands and the reviewer's side left out · corrected. That #131 lacks it: unverifiable to the checker · settled by reading it · stands.
- The clean lines: partly true, two counter-examples · one is now #3, the other named.
- `cloud-steps`: unverifiable, and a comment on another issue closes nothing · rewritten as a sentence of the kit's.

What can go: `board`'s own `gh` runner.

## Phase 9 — Errors, and what a failure tells its reader

#### Checks run (Phase 9)
- Bare or broad `except`: clean. Of 36 handlers, 4 catch `Exception`, all in the hook events, where a reply is owed whatever failed.
- Error classes nothing raises: clean, all eight are raised. They share no root; `main` lists the six that reach it.
- Failures that end in a traceback, 18 commands run with `gh`, `git`, the folder or the repository missing: finding → #1
- Exit codes against the help and the skills: clean for `ci`, `release`, `land` and `checkpoint`.
- What each refusal tells its reader: clean but one. `checkpoint` in a folder that is no repository says "a detached HEAD".
- Logs, `/health`: n/a.

#### Findings (Phase 9)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | A missing `gh`, a missing `git` or a `-C` folder that does not exist ends in a Python traceback, where the kit's own refusals get one line. | [`cli.py:410`](../../tools/lifecycle/cli.py#L410), [`cli.py:432`](../../tools/lifecycle/cli.py#L432) | seen — 6 commands without `gh`, a session start without `git`, one bad `-C`: `FileNotFoundError` each | **Minor** |

#### Action items (Phase 9)
- [x] **`missing-tool-line` [FILED → #134]** — `main` moves its `os.chdir` inside the `try` and catches `OSError` with the rest, its line adding that `git` and `gh` must be on PATH, since Windows' own words name no file. Addresses #1. Tried without that addition: one line each, and the suite passes as before.
- [x] **`not-a-repository-line` [NOT TAKEN]** — `checkpoint`'s wrong words outside a repository: it changes nothing, and in such a folder the `git switch` that starts a task fails first.

#### Claim check (Phase 9)
- #1: partly true, "every other failure" too wide · corrected.
- The handlers and the error classes: true · stand.
- `missing-tool-line`: partly true, no name on Windows · added. `not-a-repository-line`: partly true, its ground wrong · corrected.

What can go: nothing.

## Phase 10 — Tests

#### Checks run (Phase 10)
- 10.A scale: in the snapshot. Three starting heuristics are passed (lines per source line, fan-out, one file over 800 lines). The last review judged the same shape dense by design where a command removes, merges or ships, and nothing read here says otherwise.
- 10.B low coverage: the lowest is `checkpoint.py` at 80% with branches; the lines it misses are refusals and reports a break would show, but one: finding → #5
- 10.B the floor: register row `kit-coverage-floor`.
- 10.C layered duplication: clean. The retry tests of `ship` and `ci` look alike and are not: each fails alone when its own module stops retrying.
- 10.C mock-heavy fixtures: clean, no `MagicMock`. `gh` is faked at its process, git is real.
- 10.C sentence pins: finding → #2
- 10.C trivial assertions, snapshots: finding → #3
- 10.D skips: clean, none. 10.D smoke-only tests: clean, every test asserts or expects a raise.
- 10.D a test that cannot pass on every machine: finding → #1
- 10.D slowest: clean. The slowest is 3 s, a suite run inside a suite; the rest are under 1 s and spend it in git.
- 10.E mirror: n/a, the kit records no mirror layout.
- 10.F history: each file's commits read. Of seven red CI runs, five failed in the suite, one in a probe branch and one in the plugin validator. What failed inside sessions: unrun, no session log is in this container.
- 10.G plants, each on a scratch worktree: in the snapshot.
- `Watch:` lines met: `8abf41f`'s pending check read as done still fails no test, and its trigger, a change to `ci --pr`'s wait, has not fired. `c4c8f27`'s sentence pin has: finding → #2. Phase 5's are held with its results.

#### Snapshot (Phase 10)

| Measure | 2026-11-30 | Now |
|---|---|---|
| Tests collected | 697 | 473 |
| Test functions | 447 (fan-out 36%) | 297 (fan-out 37%) |
| Test lines | 7,090 | 5,736 |
| Test lines per source line | 1.66 | 1.60 |
| Largest file | `test_tidy.py`, 956 lines | `test_tidy.py`, 1,023 lines |
| Wall time, four workers, Linux | — | 11–13 s |
| Coverage | 97% | 97% |

| Planted | What failed |
|---|---|
| `ship.read` never retries | `test_a_passing_failure_of_a_read_is_retried`, in `test_ship.py` and in `test_ci_wait.py` |
| `ci` reads its runs without the retry | the second of those alone |
| `checkpoint` folds without its `git reset --soft` | nothing |
| A launcher's name misspelt in both Antigravity hook files | the test comparing the command strings, and the one that runs them |
| The session-start hook sent to the wrong event | the same two |
| The test `test_suite_environment.py` names, renamed | that file's one test |
| `ci --pr` reads a pending check as done | nothing |

#### Findings (Phase 10)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | One case builds its worktree with `git worktree add --relative-paths`, an option git 2.43 lacks. On such a machine the gate can never pass, so no kit task can land from it; this cloud container is one. | [`test_tidy.py:523`](../../tests/test_tidy.py#L523) | seen — exit 129 here, git 2.43.0, 472 others pass; CI's git has it | **Drift** |
| 2 | One whole test, most of another and lines in two more hold guides and templates free of phrases a past task removed, which no tool or skill keys on. `d7801ca` kept such negatives on purpose; a day later `3cb8f9d` gave the method the rule they fail, that a test goes when "it pins wording nothing keys on". | [`test_templates.py:224`](../../tests/test_templates.py#L224), [`:173`](../../tests/test_templates.py#L173); lines [`140`](../../tests/test_templates.py#L140), [`142–144`](../../tests/test_templates.py#L142), [`169–170`](../../tests/test_templates.py#L169) | seen — each asserts a phrase's absence; `git grep` finds no reader in `skills/` or `tools/`; both commits' messages | **Decision pending** |
| 3 | The word-for-word comparison of two hook commands repeats the next test, which runs them. | [`test_antigravity.py:78`](../../tests/test_antigravity.py#L78), [`:91`](../../tests/test_antigravity.py#L91) | seen — two plants fail both. One machine runs only its own half of the `\|\|`; CI runs both systems | **Cleanup** |
| 4 | `test_suite_environment.py` still runs a test of `test_doctor.py` by its name, so renaming that one breaks this one, as it did on 2026-11-23. Carried from the last review's `suite-env-own-probe`. | [`test_suite_environment.py:20`](../../tests/test_suite_environment.py#L20) | seen — the plant above | **Minor** |
| 5 | No test holds a fold's success, where `checkpoint` turns commits made by hand into one and pushes it over them. Broken, it still says "folded". It works today. | [`checkpoint.py:69`](../../tools/lifecycle/checkpoint.py#L69), [`test_checkpoint.py:85`](../../tests/test_checkpoint.py#L85) | seen — the plant above fails nothing; two commits by hand fold into one holding both files | **Drift-prone** |

#### Action items (Phase 10)
- [x] **`relative-worktree-case` [FILED → #134]** — The case is skipped, with its reason, where `git worktree add -h` names no `--relative-paths`. Addresses #1. Additive, since the behaviour it holds exists only on a git with the option.
- [x] **`prose-pins-on-contact` [FILED → #134]** — What happens to the pins that are left. Addresses #2.
  - **(A) Keep** them, as `d7801ca` chose.
  - **(C) Convert on contact,** as recommended last time. Nothing is left to convert: each asserts a phrase's absence.
  - **(D) Delete now:** the test at `:224`, the one at `:173` but for its check that the PR template holds no checkboxes, which #83 measured, and the listed lines; about 40 lines. The floor-and-mirror test at `:57` stays, since #84 measured what it holds off.
  - **Recommended: (D).** The rule that came after `d7801ca` answers its reason.
- [x] **`hook-command-strings` [FILED → #134]** — Delete the two string comparisons. Addresses #3.
- [x] **`fold-tested` [FILED → #134]** — One test: two commits by hand fold into one that holds both files, on origin too. Addresses #5. It earns its place as work kept by a rewrite that would break silently.
- [x] **`suite-env-own-probe` [NOT TAKEN]** — A rename breaks it loudly and is one word to repair, while a probe of its own would lose what it tests, `conftest.py`.

#### Claim check (Phase 10)
- #1 and `relative-worktree-case`: true · stand.
- #2: partly true: one of the two tests is older than said, one check in it is of structure, and a third test is of the kind · corrected. `prose-pins-on-contact`: partly true, `d7801ca`'s choice unnamed · named and answered.
- #3: partly true: the retry test holds something of its own · planted, confirmed, taken out of the finding and its fix.
- #4: partly true, the line · corrected. `suite-env-own-probe`: partly true, the fix would lose its subject · not taken.
- 10.B on `checkpoint.py`: partly true, the fold being no refusal · planted, now #5.
- Counts: partly true, two cells left empty · filled. `Watch:` lines: partly true, one not reported · added.

What can go: one test, most of another and the pinned lines, about 40 lines; two string comparisons.

## Phase 11 — Operations

CI, the pre-push hook, the launchers and the release.

#### Checks run (Phase 11)
- CI against the gate: clean. Both run the suite, the two ruff checks and the plugin validation; CI adds the scripts' executable bit. #127 and #101 are open on the edges, not found again here.
- ruff's version: clean. CI pins 0.14.1 and the gate runs whichever is on PATH; no red run on record is lint's.
- The runner's own warnings: finding → #1
- CI's time: clean, about 2 minutes a run, the Windows jobs 91 and 109 s. A release's push runs `main` on the commit `next` ran, 4 of the last 24 runs; free on a public repository.
- The pre-push hook: clean, lint alone, as `AGENTS.md` says; it runs at each checkpoint too, in under a second.
- The launchers: clean on Linux, `bin/lifecycle` adding about 20 ms to a start of 0.1 s. `bin/lifecycle.cmd`: unrun, no Windows here; CI runs it.
- The release, `AGENTS.md` against v3.0.0: clean. `main`, `next` and the tag are at one commit, whose CI passed on both branches. A release without a terminal is open as #132.
- Branches left on origin: finding → #2
- Docker, backups, compose: n/a.

#### Findings (Phase 11)
| # | Finding | Location | Evidence | Severity |
|---|---|---|---|---|
| 1 | CI's two actions are of majors built for Node 20, which GitHub has retired; its runners force them onto Node 24, with a warning in every job. The kickstart's release recipe, which repositories copy, pins the same checkout. | [`ci.yml:20`](../../.github/workflows/ci.yml#L20), [`project_kickstart.md:267`](../../method/project_kickstart.md#L267), [`:304`](../../method/project_kickstart.md#L304) | seen — six warnings on the run of 2026-12-21; [GitHub's notice](https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/), read 2026-12-23, dates Node 20's removal 2026-09-23 | **Cleanup** |
| 2 | Four landed task branches are still on origin: `docs/125…`, `docs/128…`, `feat/129…`, `fix/130…`. The cloud host refuses their deletion, and nothing the kit runs deletes them later. `0882357` named this as a risk, its trigger the first list the maintainer finds long. | origin | seen — `git cherry origin/next` finds no commit of theirs missing | **Minor** |

#### Action items (Phase 11)
- [x] **`actions-node-24` [FILED → #134]** — Both actions move to a major that runs on Node 24, in `ci.yml` with #101, which edits the same file, and in the kickstart's recipe, its two Docker actions read at the same time. The recipe owes a step in `UPGRADING.md`, so a major release. Addresses #1.
- [x] **`landed-branches` [LEFT IN #133]** — The maintainer deletes the four from a machine, by one `git push origin --delete`. Addresses #2. No code: a tool for it waits for the trigger `0882357` names.

#### Claim check (Phase 11)
- #1, #2, `landed-branches`, the clean lines: true · stand. The removal date: unverifiable to the checker · settled by GitHub's notice.
- `actions-node-24`: partly true, the kickstart's recipe left out · added.

What can go: four branches on origin.

## Phase 12 — Close-out

### 12.1 Self-enforcing rules

No check is added on its own. The rules this review leaned on that a check can hold have one or get one with a fix: `test_antigravity.py` holds the version equal in the two manifests, the one place it stands, and `settings-errors`, `default-branch-asked`, `land-reads-what-it-lands` and `fold-tested` each name their tests. The rest of the standard set, layers and import bans, has no failure on record here.

### 12.2 Final scan

Same container and commands as the baseline, 2026-12-23. No fix has landed yet, so the code is still at `5d0a5f8`.

| Metric | Baseline | Final | Δ |
|---|---|---|---|
| Lint issues | 0 | 0 | — |
| Tests | 472 passed, 1 failed | 472 passed, 1 failed | — |
| Coverage, statements | 97% (2,000, 54 missed) | 97% (2,000, 54 missed) | — |
| Wall time, four workers | 11 s | 14 s | +3 s: coverage measured in the same run, beside three other scans |
| Source lines | 3,593 | 3,593 | — |
| Test lines | 5,736 | 5,736 | — |
| Runtime dependencies | 0 | 0 | — |
| Leaks (`gitleaks`, every ref) | 0 | 0 | — |
| Open issues | 22 | 25 | +3: #133, this review, and its children #134 and #135 |

### 12.3 Docs and changelog

Nothing to sweep: no commit landed during the review but this document's.

### Simplification ledger

Lines are counted by reading, tests included.

| Slug | What it removes | Lines | State |
|---|---|---|---|
| `pull-request-landing` | `lifecycle merge`, `ci --pr`, their tests | 710 | kept, D8 (B) |
| `no-remote-landing` | `land`'s second way to land | 220 | #134, D9 (A) |
| `prose-pins-on-contact` | tests that hold old phrases out of guides | 40 | #134 |
| `ready-rename` | the rename of an older board's column | 30 | #134 |
| `unused-names` | five names | 15 | #134 |
| `doctor-json` | a flag and a field nothing reads | 15 | #134 |
| `find-root-fallback` | a lookup that finds nothing, or the wrong folder | 9 | #134 |
| `second-copies` | two helpers written twice | 8 | #134 |
| `hook-command-strings` | two comparisons a run repeats | 6 | #134 |
| `one-gh` | `board`'s own `gh` runner | 6 | #134 |
| **All but the first** | | **349** | |

Beside them, no lines of code: the guide's second list of subcommands, a word in one reviewer definition and four landed branches on origin. One collapse was weighed and not taken: `one-git-module`.

### What follows

- **#134:** the 20 items marked `[FILED → #134]`, as one task with its own plan round and hand-back (D4).
- **#135:** what landing by a pull request lacks before the first shared repository (D8).
- **#133's checklist:** the four landed branches on origin, and Phase 5's results once its fixes ship.

### Per-phase yield

Claims were checked by a fresh reviewer agent of the session's own family, Claude. A corrected claim was partly true, or its fix was rewritten.

| Phase | Findings | Unrun | Claims checked | Corrected | Struck | Left unverifiable |
|---|---|---|---|---|---|---|
| 0 | — | `agy plugin validate`; the suite on Windows | 4 | 0 | 0 | 0 |
| 1 | 2 Drift | 6 external links | 6 | 4 | 0 | 0 |
| 2 | 1 Cleanup | — | 3 | 2 | 0 | 0 |
| 3 | 2 Decision pending, 1 Drift, 2 Cleanup | — | 12 | 6 | 0 | 0 |
| 4 | 1 Drift-prone, 1 Cleanup, 1 Minor | — | 5 | 4 | 0 | 0 |
| 5 | none recorded here | — | 3 | 1 | 0 | 0 |
| 7 | 1 Real bug, 1 Drift, 2 Drift-prone | — | 9 | 4 | 0 | 0 |
| 8 | 2 Drift, 1 Minor | a live board, a live release | 5 | 3 | 0 | 0 |
| 9 | 1 Minor | — | 4 | 3 | 0 | 0 |
| 10 | 1 Decision pending, 1 Drift, 1 Drift-prone, 1 Cleanup, 1 Minor | failures inside sessions | 11 | 9 | 0 | 0 |
| 11 | 1 Cleanup, 1 Minor | `bin/lifecycle.cmd` | 5 | 1 | 0 | 0 |
| **All** | **26** | | **67** | **37** | **0** | **0** |

The claim check paid: no finding fell, but it led to four of them (P3 #4, P4 #3, P8 #3 and P10 #5), and it caught fixes that would have failed, `land-reads-what-it-lands` refusing a first landing among them. Phase 3's fifth finding came after its wave and was checked with the conclusion.

### Task-time yield

| Question | Findings it covers | Counted |
|---|---|---|
| Trust boundary, Personal data | none | 0 |
| Bounds | P4 #3, a setting's type unchecked | 0: it came with the kit's first commit, `e072dde`, which has no work round on record |
| External calls | P8 #1, no time limit on `board`'s calls | 1: the work rounds of #53 (`19364f3`) and #120 (`5288e11`) read changes that added such calls, and neither issue names it |

- **One change brought six of the 26:** `843a3d3`, 2026-12-20, whose work round ran (#129's plan marks what it changed): P1 #1, P7 #1 to #4 and P10 #5. The kit's first commit brought the next most, five: P4 #1 to #3, P8 #1 and P9 #1.
- **A class none of the four questions covers:** a push or a deletion that goes ahead where the read behind it is missing or partial (P7 #1 to #4). The plan round does ask what an absence means (`task.md`, *Defaults and state*); what #129's plan round answered is not on record. This is the kind's first review, so it adds no question; a second that meets the class does.

#### Claim check (close-out)
- The counts, the ledger's total, the planted faults, the cloud-session paragraph, `no-remote-landing`'s size in `land.py`, 12.1: true · stand.
- The conclusion: partly true. Its list of what could lose work held one that could not and missed one; its second lead was too wide; its last list was short · corrected. A seventh fault was planted: nothing failed.
- The request's words: unverifiable to the checker · settled by the maintainer's own message · stands.
- `no-remote-landing`, `pull-request-landing`, `ready-rename`, P4 #2's new sentence: partly true: `91b632f`'s reason, how much the review skill refuses, the rename's order and a condition left out · corrected.
- The ledger: partly true, three sizes off · recounted. The yield: partly true, Phase 1's block reading as seven claims · its return holds six; stands. What the check led to: four findings, not three · corrected.
- The task-time yield: partly true, the question being older than said, and P4 #3 not of the class · read again in #53 and #120, corrected.

## Decision register

| Slug | Question | Options → recommended | Origin | Status | Recorded at |
|---|---|---|---|---|---|
| `kit-coverage-floor` | Does the kit take a coverage floor? (D6) | (A) none, accepted risk · (B) floor near measured · (C) mirror check → **A** | `2026-11-test-suite-review.md` P10 #3, #104 | Accepted risk, decided 2026-12-23 (A) — revisit when a bug ships in lines no test ran | this row |
| `prose-pins-on-contact` | What happens to tests that pin guide sentences verbatim? (D5) | (A) keep · (B) rewrite now · (C) convert on contact · (D) delete → **D**, was C | `2026-11-test-suite-review.md` P10 #1, #7, #104; now P10 #2 | Decided 2026-12-23 (D) | #134 |
| `wave-1-fixes` | When do wave 1's fixes land? (D4) | (A) with wave 2's, as one hand-back · (B) now, as a hand-back of their own → **A** | Action items of P1, P2, P4, P10 | Decided 2026-12-23 (A) | #134 |
| `pull-request-landing` | Does the kit still land by a pull request? (D8) | (A) remove it until a repository needs it · (B) keep it → **B**, was A | P3 #1 | Decided 2026-12-23 (B) | this row; what it lacks, #135 |
| `no-remote-landing` | Does `land` still land with no remote? (D9) | (A) remove it, a one-line refusal in its place · (B) keep it → **A** | P3 #5 | Decided 2026-12-23 (A) | #134 |
| `ci-validator-unpinned` | Does CI's plugin validator stay unpinned, `pytest` with it? | (A) unpinned · (B) pinned → **A** | P5, checks 5.2 | Accepted risk — revisit when a CI job holds a secret or a write permission (the trigger is this review's) | `8cf02f1`, the validator; `c59c3e9`, `pytest` |
