# lifecycle-kit — Test Suite Review

Parent issue: none yet. The brief was read-only, so no issue was filed; one is filed on the maintainer's go-ahead and this line names it.
Goal: say of each test what it asserts, what it protects against, and whether it earns its keep, judged by what its history shows it guards.
Scope: `tests/` at `next` `c2bb978` (23 test files and `conftest.py`), against `tools/lifecycle/`, `skills/`, `method/` and the adapters. Out: the correctness of the code itself (no bug hunt), and whether an agent follows a skill well (only an eval could say).
Phases skipped deliberately: every phase of `codebase_review.md` but Phase 10 (tests) and a short close-out. A test-suite review is Phase 10 run alone, a deliberately short review recorded as one.

**How to use this file**

- One phase, Phase 10. Findings are numbered `P10 #n`; action items carry slugs.
- Each action item is a prompt, not a design: nothing here is implemented until the maintainer authorizes it.
- `#N` is an issue of `orwir/lifecycle-kit`. Paths are relative to this file's place in `docs/reviews/`.
- Frozen once the maintainer has read it; the parent issue carries what follows.

---

## Conclusion

**Most of it stays.** 697 tests in 7,090 lines guard a 4,283-line command whose subcommands push, merge, delete branches, remove worktrees, write to the maintainer's GitHub board and guard the reviewer. Of those lines, 86% are behaviour tests: they run real git in scratch repositories, fake `gh` only at the wrapper the tools call, and inject failures by wrapping the real runner instead of replacing it. None is skipped, none lacks an assertion, and no commit ever added tests alone to raise coverage. 43 tests came in with a `fix:` commit, so each names a bug that happened.

**Where the suite earns its keep, on evidence.** Real defects caught after the test was written, from git history, CI and 240 kit session transcripts:

- The cross-OS CI matrix caught the only two production bugs found by tests: a Windows hang (`3cf63b8`, #6) and a Linux rollback crash (`42d2469`). Both were invisible to the Windows-only local gate. The Linux one hid for two releases because the test itself was wrong there.
- The class checks over the kit's own text caught five defects as they were made:
  - `test_section_refs`: section references in a new skill that pointed at no heading (2026-11-22);
  - `test_changelog`: three changelog entries over the length cap;
  - `test_changelog`: an upgrade step that named no file.
- One contract test exists because a cross-file drift reached repositories: the AGENTS template named a landing command the complete skill no longer ran (#74, `c2bb978`).

**What looks ridiculous, and what it actually does.** The suspicious part is about 75 tests (~1,000 lines, 0.3 s) that read the kit's own guides and skills. Every one traces to a numbered issue with measured evidence (#77, #78, #33, #83, #17), so none is "no issue behind it". They split three ways:

- **Class checks and cross-file contracts:** keep. Examples: every `§` reference resolves, both brief templates carry the same rows, every site that writes or reads `Taken after go:` names it.
- **Sentence pins:** the weak part. They assert a guidance sentence word for word, and no tool or reader parses that sentence. A mutation probe (P10 #1) shows how they behave:
  - they catch the deletion of the sentence they pin;
  - they fail just as hard on a rewording that keeps the meaning;
  - they cover whatever the last task touched: the method's own *Tests* question, the rule behind this whole suite, can be deleted with zero failures.
  - #34's data shows where that leaves them: a rule present in the brief template was still broken by 32 of 49 rendered briefs. Enforcement belongs on the rendered output.

**The biggest cuts are small, and that is a finding too.**

| | Tests | Lines | Runtime |
|---|---|---|---|
| Delete (P10 #1, #6) | 9 | ~55 | ~0 |
| Convert to the contract they stand for (P10 #1, #6, #7) | 17 | ~150 fewer | ~0 |
| Whole guide-reading cluster, for scale | ~75 | ~1,000 (14%) | 0.3 s (0.3%) |

Deleting even all 75 changes the suite's cost by nothing measurable. The cost is Windows git process spawns in the tests that matter most:

| Where | Suite run |
|---|---|
| Local pre-push hook, Windows, serial | 99 s |
| CI, Windows | 3–4 min |
| CI, Linux | 11–15 s |
| `test_tidy` + `test_merge` | 72% of CPU time |

**Coverage.** The kit has no coverage gate, and never had one. Measured here once, it stands at 97% of statements. That number comes from the *fails without the change* rule and the work round's *Tests* question alone. The floor's documented job, failing when a module's tests are deleted, never arose here: four test files were deleted, each together with the feature it tested. The kit tells every repository to keep a floor while keeping none itself; #51 already questions floors that never bind.

**Decisions waiting on the maintainer** (the *Decision register*, with recommendations):

1. Sentence pins: convert each on contact, not in a rewrite now (`prose-pins-on-contact`).
2. The brief and return shape tests fold into #34's check on rendered output (`brief-return-checks-into-34`).
3. The kit stays without a coverage floor, as an accepted risk with a trigger (`kit-coverage-floor`).
4. Windows runtime is accepted, and the suite running twice per landing goes to #45 (`suite-runtime-windows`).

---

## Phase 0 — Baseline and reads

| Metric | Value | How |
|---|---|---|
| Tests collected / functions | 697 / 447 (fan-out +250, 36%: `test_readonly` +109, `test_ci_wait` +42) | `pytest --collect-only`, `grep def test_` |
| Test lines / tool lines | 7,090 (incl. 146 `conftest.py`) / 4,283 → 1.66× | `wc -l` |
| Tool tests only / tool lines | ~6,080 / 4,283 → ~1.4× | less the files that read only the kit's text |
| Serial wall, this machine (Windows, Python 3.13) | 98.7 s | `pytest --durations=30` |
| CI, latest `next` run | ubuntu 11.5 s / 15.3 s; windows 184 s / 228 s | `gh run view --log` |
| Statement coverage (no gate exists) | 97% (2,415 statements, 69 missed); every module ≥94% but `__main__.py` (0%, reached only by subprocess) | one run with `pytest-cov` from another venv |
| History | 154 commits, 2026-11-20 → 2026-11-30 (the kit's restart `e072dde` onward) | `git log` |
| CI runs on record | 40 since 2026-11-22: 35 green, 5 red, all 5 the same Linux test | `gh run list` |

**Reads.**

- **Earlier reviews:** the kit has no earlier review and no `docs/reviews/`, so there are no leftovers or register rows to absorb.
- **`Watch:` lines landed** (`git log --grep Watch:`): two concern untested prose links, the board view names in `project_kickstart.md` (`5ba760e`) and the links to `.github/SECURITY.md` (`56a153b`). Neither trigger has fired: the view constants and that file are unchanged since.
- **Open issues this review meets:**
  - #34: a `lifecycle` check of rendered briefs and returns;
  - #45: the suite runs twice per direct push, and nobody reads the push's CI;
  - #51: floors that never bind.

**Evidence sources.**

- **History:** the commit that added each live test, by name (`git log -p`), its type and its issue.
- **Churn:** per file, the commits that touched it, with the tools, skills or method beside it, and assertions added against removed.
- **Transcripts:** 240 kit session transcripts (`~/.claude/projects/D--projects-lifecycle-kit*`, subagents included), searched for `FAILED` lines of tests that existed before the session began, then read in context.
- **CI logs:** the five red runs.
- **Mutation probe:** eight one-line edits to a scratch copy of the tree, against every test that reads the kit's text (P10 #1).

---

## Phase 10 — Test suite health

### 10.A Scale and runtime

Per-file snapshot, the evidence behind every verdict below. *Commits* counts the commits that touched the file; none touched tests alone. *Caught* is a defect a pre-existing test found after it was written, outside a redesign that rewrote it on purpose.

| File | Lines | Tests (fn) | CPU s | Commits | From `fix:` | Guards | Caught since written | Verdict |
|---|---|---|---|---|---|---|---|---|
| `test_tidy.py` | 956 | 73 (56) | 64.0 | 3 | 0 | `lifecycle tidy`'s keep-rules: nothing with unlanded work, edits, a lock, a process or a mid-rebase state is removed; races between listing and removal | — | **Keep**; 3 skill-text tests convert (P10 #1) |
| `test_home.py` | 776 | 47 (37) | 10.7 | 4 | 13 | ideas-home setup and its rollback on every failure; refusals naming the path | Linux rollback crash once the test's own hook got its exec bit (`42d2469`) | **Keep** |
| `test_board.py` | 686 | 57 (36) | <0.1 | 5 | 5 | board setup keeps Status option ids; cards placed in the order given; one read of board and issues | — | **Keep** |
| `test_merge.py` | 453 | 25 (24) | 21.0 | 1 | 0 | `lifecycle merge` lands by the PR's state, never gh's exit code; never deletes a branch with work on it | — | **Keep** |
| `test_cli.py` | 448 | 47 (36) | 0.5 | 16 | 5 | argument plumbing, exit codes the hooks rely on (2 blocks), UTF-8 output, removed subcommands as usage errors | — | **Keep** |
| `test_doctor.py` | 446 | 42 (39) | 8.1 | 12 | 2 | what a repository owes on a new release; what reaches repositories from the changelog | — | **Keep**; one constant test goes (P10 #6) |
| `test_ci_wait.py` | 388 | 72 (30) | 0.4 | 1 | 0 | reading CI: superseded, cancelled, missing, unsettled runs; a read that keeps failing is unread, not red | — | **Keep** |
| `test_templates.py` | 355 | 33 (23) | <0.1 | 5 | 1 | the installed templates' slots and the markers skills write and read | the gate↔skill contract exists because #74 reached repositories | **Trim**: 5 delete, 9 convert, 9 keep (P10 #1) |
| `test_antigravity.py` | 297 | 7 (7) | 0.8 | 1 | 0 | manifest version parity, reviewer copies in step, skills under 24 KB, launchers fail closed without Python | — | **Keep**; one snapshot converts (P10 #6) |
| `test_gap.py` | 275 | 18 (16) | 0.1 | 1 | 0 | a gap is filed where its finder can write, and never reported unfiled | — | **Keep** |
| `test_hook.py` | 231 | 19 (19) | 0.4 | 8 | 1 | the reviewer may only read; the main session is never blocked; session start says only what waits | — | **Keep** |
| `test_ship.py` | 229 | 27 (26) | 0.3 | 2 | 1 | a release dispatches on the reviewed commit; a lost or cancelled run is never "shipped" | — | **Keep** |
| `test_guides.py` | 214 | 19 (19) | 0.1 | 7 | 2 | adopt deletes only the kit's own text; templates ported by diff; a dry run writes nothing | — | **Keep** |
| `test_readonly.py` | 207 | 121 (12) | <0.1 | 7 | 0 | the reviewer's read-only guard, as an allow/deny table incl. PowerShell bypasses | — | **Keep** (fan-out is the guard's truth table) |
| `test_changelog.py` | 184 | 20 (16) | <0.1 | 4 | 1 | the changelog and upgrade steps `doctor` shows every repository: dated, one claim per entry, the cap, each step naming its file | 3 over-cap entries, 1 step with no file | **Keep** |
| `test_briefs.py` | 176 | 14 (11) | <0.1 | 2 | 0 | both briefs keep one shape; Watch rows match the rule | — | **Keep**, 2 delete, 2 convert; folds into #34 (P10 #2) |
| `test_section_refs.py` | 168 | 12 (6) | 0.1 | 2 | 0 | every `<file>.md § <heading>` resolves | dangling refs in a new skill (2026-11-22) | **Keep** |
| `test_base.py` | 168 | 12 (11) | 5.8 | 1 | 11 | the work round's base is where the branch forked, by `lifecycle base`; no skill runs `merge-base` itself | — | **Keep** |
| `test_config.py` | 104 | 20 (17) | <0.1 | 3 | 0 | settings typos fail loudly; defaults; templates table shape | — | **Keep** |
| `test_gauntlet.py` | 67 | 4 (4) | <0.1 | 1 | 0 | game readings continue items, exits and gates rather than adding items | — | **Trim** (P10 #7) |
| `test_returns.py` | 63 | 3 (2) | <0.1 | 1 | 0 | both reviewer return templates keep the block shape, no verdict, no table | — | **Keep**; folds into #34 (P10 #2) |
| `test_suite_environment.py` | 35 | 1 (1) | 5.3 | 3 | 1 | a suite run inside a git hook leaves that repository alone (`8a4aaf8`, #5: the real repo was left bare) | broke once on a renamed test id, not on its subject | **Keep**, rewrite its probe (P10 #5) |
| `test_ci.py` | 18 | 4 (2) | <0.1 | 2 | 0 | the kit's `ci.yml` runs where `.lifecycle.toml` says tasks land and releases ship | — | **Keep** |

Runtime: `test_tidy` and `test_merge` are 72% of CPU. A third of `test_tidy`'s time is fixture setup: each test builds a bare origin, a clone and worktrees with about ten git spawns. The single slowest test is `test_suite_environment` (4–5 s), which runs a nested pytest.

### 10.B Coverage reality check

- **Low tail:** none; every module is at 94% or more. `__main__.py` reads 0% only because the launcher tests reach it through a subprocess.
- **High tail:** the 100% modules (`base`, `changelog`, `gap`, `__init__`) were spot-checked. Their last covered lines are refusal and failure paths, asserted with the reason printed (for example `test_a_filing_that_fails_in_transit_is_not_reported_unfiled`), not getters.
- **No gate.** The kit has never had a coverage tool in its gate or CI: no `--cov` or `fail_under` in any commit since the restart. 97% is a by-product of the AGENTS rule "every new behaviour gets a test in `tests/` that fails without it" and the work round's *Tests* question.
- **The floor's documented job never arose.** Four test files were deleted (`test_guides_push.py` `22312d2`; `test_bounded.py`, `test_latest.py` `cf8ff2d`; `test_guard.py` `fba47d8`), each in the commit that removed its feature.

### 10.C Redundancy and bloat

- **Layered duplication: none that matters.**
  - `test_cli` asserts what the module tests do not: argv plumbing, exit codes and the printed lines agents read. Its board-setup tests fake `board.setup` and check only the output.
  - `test_hook`, `test_readonly` and the launcher tests in `test_antigravity` each guard a different layer of the reviewer guard: the event, the command table, the shell launcher.
- **One overlap:** `test_doctor::test_every_release_heading_in_the_kit_changelog_and_upgrading_is_read` and `test_changelog::test_every_release_heading_is_dated` both read the kit's headings. The doctor one also reads `UPGRADING.md`, the changelog one also checks the date. Too small to merge: *Acceptable*.
- **Mocks.** 103 `monkeypatch.setattr` calls:
  - 20 point `doctor.KIT_ROOT` at a scratch kit;
  - `gh` is replaced at its wrapper (`board.gh`, `ship.gh`, the `subprocess.run` that `gap` and `merge` call);
  - `test_tidy`'s patches of `_run`, `_loose`, `_branches` and `probe` wrap the real function to inject one failure or one race (for example `_failing_remove(tidy._run, partway=True)`), so the code under test still runs.
  - The board fake is a stateful in-memory board keyed on GraphQL operation names, GitHub's contract rather than the tool's.
  - No test mocks away what it claims to test.
- **Trivial or tautological assertions:**
  - [`test_doctor_messages_name_antigravity_beside_claude`](../../tests/test_doctor.py#L444) asserts that two module constants contain the words they were written with (P10 #6);
  - [`test_root_hooks_and_reviewer_hooks_match_antigravity_contract`](../../tests/test_antigravity.py#L67) asserts `hooks.json`'s command strings verbatim, a copy of the file, and never runs them (P10 #6);
  - [`test_gauntlet.py`'s `ITEMS`](../../tests/test_gauntlet.py#L10) hard-codes each phase's item count, so any new item for every idea fails it too (P10 #7).
- **Fan-out.** 36% against a heuristic of ~20%, almost all `test_readonly`'s 121 command cases. That is the truth table of a fail-closed guard, where every row is a command a reviewer might run: *Acceptable*.
- **Wording pins on tool output.** Tool tests assert whole printed messages (`test_tidy` 126 sentence-long literals, `test_merge` 59). Agents act on that output, which names the next command to run, so the message is the interface. Its churn tracked deliberate redesigns: `test_doctor` −44, `test_cli` −23, `test_guides` −25 assertions at the 0.8.0 move. *Acceptable*.

### 10.D Quality and rule signals

- **Hygiene:** skip, xfail and skipif: none. Assertion-free tests: none. `print()`: none outside a subprocess payload.
- **AGENTS rule** "Every new behaviour gets a test in `tests/` that fails without it": every test commit rode with a tools, skills or method change. The one `test:` commit (`e652866`) added a new check, not coverage.
- **Vacuous passes are a seen class.**
  - `42d2469`: the home rollback test wrote its hook without the exec bit, so on Linux git skipped the hook and the test passed without failing a commit, for two releases.
  - `3cf63b8`: the interrupt test passed on the base.
  - The *fails without the change* check runs on the developer's OS only, so the CI matrix is the only reader of the other OS, and its red went unread for two releases (#45's second gap).
- **A test coupled to another test's name.** [`test_suite_environment.py:20`](../../tests/test_suite_environment.py#L20) runs `test_doctor.py::test_the_kit_notes_an_installed_kit_older_than_the_served_release` by id. When start-54 renamed that test, this one failed with "not found" (transcript `3368c2a6`, 2026-11-23) and was edited in the same task (P10 #5).

### 10.E Mirror discipline

- Every `tools/lifecycle/*.py` module has its test file:
  - `ci.py` is tested by `test_ci_wait.py` and `test_ci.py`;
  - `__init__.py` through `test_antigravity` and `test_doctor`;
  - `__main__.py` (9 lines) through the launcher tests.
- The test files with no module test the method or the adapters by design: `test_templates`, `test_briefs`, `test_returns`, `test_gauntlet`, `test_section_refs`, `test_antigravity` and `test_suite_environment` (which tests `conftest.py`).
- Clean.

### 10.F What the tests have caught

From 240 session transcripts, the failures of tests that existed before the session began fall into four groups:

1. **Deliberate redesigns** rewrote the tests of the behaviour they changed:
   - the 0.8.0 move, 35 tests: "36 tests depend on the copy; rewriting them" (session `0e784c9c`);
   - the removal of guide pushes, 26 tests (session `d3a8436a`).
   - This is the cost of behaviour tests when the behaviour changes on purpose.
2. **Fails-without runs on a base tree:** an old test edited by the task fails on the base, as it should. Examples: `test_board::test_a_board_set_up_already_is_written_to_nowhere` in #68's session, and `test_tidy::test_a_detached_worktree_stays` in #73's.
3. **Real catches.** All are class checks, contracts or the OS matrix; none is a sentence pin.
   - `test_section_refs`: four dangling references in `skills/capture/SKILL.md` as it was written (session `ec9b85f0`, 2026-11-22).
   - `test_changelog::test_every_release_is_one_claim_per_entry_within_the_cap`: entries of 122 characters against the cap of 120, three times (`d3a8436a` 2026-11-21, `f9a69619` 2026-11-23, `30072df4` 2026-11-23).
   - The upgrade-step check, then named `test_every_repositories_line_names_the_file_it_changes`: a step that named no file (`632033cb`, 2026-11-21).
   - CI on Linux, `test_home::test_a_failed_commit_keeps_nothing_and_says_what_next`: five red runs, then `42d2469` (the test was fixed, then the bug).
   - CI on Windows, the hang test (`test_latest.py`, since deleted with its feature): red since v0.2.0, then `3cf63b8`.
4. **Coupling:** `test_suite_environment` on a renamed test id (10.D).

The tests that read guide sentences (`test_templates`, `test_briefs`, `test_returns`, `test_gauntlet`) never failed in a later session. They also had no assertion churn: `test_templates` +86 / −0 assertions, `test_briefs` +22 / −1. They have cost nothing to keep so far, and caught nothing.

### 10.G The guide-reading tests, one by one

**The mutation probe.** One-line edits to a scratch copy of `c2bb978`, run against every test that reads the kit's text (100 tests):

| # | Edit | Kind | Tests that failed |
|---|---|---|---|
| M1 | drop "never from gh's exit code" from the complete skill's merge step | meaningful: the #69 class | 1: `test_tidy::test_complete_merges_by_the_prs_state…` |
| M2 | "never from gh's exit code" → "not from gh's exit code" | same meaning | the same 1 |
| M3 | the AGENTS template's gate names `gh pr merge` again | meaningful: the #74 class | 1: `test_templates::test_the_complete_gate_names…` |
| M4 | the hand-back's *Verified* line gains "passed, coverage" | meaningful: the prior #77 removed | 1: `test_briefs::test_a_green_gate_says_only…` |
| M5 | "Replace each `<…>` with" → "Fill each `<…>` with" in the bug template | same meaning | 1: `test_templates::test_a_reporter_is_told…` |
| M6 | rename `## Developer rules` | meaningful | 7: `test_section_refs` ×2; 5 prose test cases whose `section()` lookup raises on the missing heading |
| M7 | the work round's *Tests* question (`task_review.md`, numbered 4) loses its text | meaningful: the rule behind every test | **0** |
| M8 | a skill line cites `task_review.md § Reviewer etiquette` | meaningful | 1: `test_section_refs::test_every_section_reference…` |

**What the probe shows.**

- **Class checks** (M6, M8) catch a defect wherever it appears, in text no one has written yet.
- **Contract and anti-prior pins** (M3, M4) catch the regression their issue measured.
- **Verbatim sentence pins** (M1, M2, M5) cannot tell a regression from a rewording. Whoever rewords the sentence on purpose also updates the pin in the same commit, so the pin guards only against an edit made for another reason that drops the sentence. In 10 days that has not happened once.
- **Coverage of the rules is arbitrary:** a sentence is pinned if the last task that touched it pinned it, and M7 shows the method's central testing rule is not.

**Verdicts.** Keep = a class check, a cross-file contract (a marker, lead or command that a tool, skill or ported repository keys on), two copies held in step, or an anti-prior negative whose issue measured that prior. Convert = keep that contract and drop the verbatim clauses around it. Delete = only wording that no tool or reader keys on, or an old-wording tombstone with no recurrence on record.

| Test | Asserts | Protects against | Verdict |
|---|---|---|---|
| [`test_templates::test_every_named_token…`](../../tests/test_templates.py#L30) + its control | every `{{TOKEN}}` in the AGENTS template has a reference row | a ported template with a placeholder no one can fill (#29) | Keep |
| [`…::test_the_complete_gate_names…`](../../tests/test_templates.py#L43) | the gate's commands are the complete skill's landing commands; the guard sentence per `lifecycle` command | #74, seen; M3 | Keep (the guard sentence was the maintainer's call: "Taken after go") |
| `…::test_a_bug_capture_opens_context_with_its_impact` | Context's first line is the `**Impact:**` slot; old wording absent | a capture without impact (#78) | Convert: keep the slot, drop the tombstone |
| `…::test_a_bug_capture_has_related_before_root_cause` | the bug template's section order | skills and readers navigate by these headings | Keep |
| `…::test_only_root_cause_may_be_left_out_of_a_capture` | three phrases in the HTML comment | a reworded comment | **Delete** |
| `…::test_root_cause_opens_with_its_status…` | the `**Hypothesis:**` / `**Confirmed` lead; three clauses in clarify and review | the lead that review moves at landing | Convert: the lead and that both skills name it |
| [`…::test_a_reporter_is_told_how_to_fill_a_slot…`](../../tests/test_templates.py#L141) | comment wording | a reworded comment (M5) | **Delete** |
| `…::test_a_departure_opens_with_what_it_amends` | the slot; five sentences of § Developer rules | the slot is read cold by later sessions | Convert: keep the slot in both templates |
| [`…::test_a_choice_after_go_has_its_own_lead_at_every_site`](../../tests/test_templates.py#L181) (×9) | each writer or reader of `Taken after go:` names it | a site dropping the lead, so a choice after go is lost | Keep |
| `…::test_the_work_round_writes_no_plain_taken_line…` | no "as a `Taken:` line"; two rule sentences | the old lead coming back | Convert: keep the negative on the old lead |
| `…::test_each_reader_carries_both_leads_on` (×3) | packet, review skill and commit carry both leads | the same as the ×9 test | Keep |
| `…::test_the_hand_back_reads_the_choices_after_go` | handback names the lead; 4 clauses and tombstones | handback reading the old lead | Convert: handback names `Taken after go:` |
| [`…::test_a_step_with_no_file_has_its_marker_through_to_complete`](../../tests/test_templates.py#L223) | `[STEP]` / `at Complete` through 6 files, as 10 verbatim clauses | a `[STEP]` box lost between review, handback, complete and release | Convert: one marker → files table |
| `…::test_a_d_row_names_its_part_in_its_slot` | slot, clarify names it, AGENTS.md has the *Parts* line | the clarify skill reading a slot that is not there | Keep |
| [`…::test_no_template_sentence_reads_as_plan_content`](../../tests/test_templates.py#L255) | Plan opens with `**Status:**`; three tombstones | `board.py` parses the plan's status | Convert: keep `**Status:**` first |
| `…::test_both_templates_share_their_plan_hints…` | bug and task plan hints identical; links to the rules; two tombstones | two copies drifting | Convert: keep parity and links |
| `…::test_a_plan_after_acceptance_is_pointed_at_the_developer_rules` | three tombstones and a sentence | old wording coming back | **Delete** |
| `…::test_a_section_ends_at_the_next_heading…` | the `section()` helper | the helper itself | Keep while the helper stays |
| `…::test_the_pr_template_asks_for_the_proof_and_ticks_no_box` | no checkboxes; leads Gate, Live, Not run | rubber-stamped boxes (#83 measured) | Keep |
| [`…::test_the_pr_template_says_to_leave_out_a_line…`](../../tests/test_templates.py#L308) | comment wording | a reworded comment | **Delete** |
| [`…::test_the_plans_writer_asks_the_plan_questions…`](../../tests/test_templates.py#L317) | the questions listed once, under § Reviewer rules; packet fields; 6 clauses | the questions copied into a second home; the packet losing a field | Convert: keep one-home and the fields |
| [`…::test_the_kickstart_names_the_pr_verification…`](../../tests/test_templates.py#L352) | a description sentence; no "checklist" | a reworded description | **Delete** |
| [`test_briefs::test_each_brief_carries_the_same_taken_alone_rows…`](../../tests/test_briefs.py#L87) (×2) + control | both briefs' rows, Watch among them | two copies drifting (#42, #62–#64) | Keep |
| `…::test_each_brief_opens_with_its_status…` (×2) + control | status first, *For you* last, no empty bullet, no method term | the priors #32 and #77 measured | Keep |
| [`…::test_the_clarify_brief_says_today_against_after…`](../../tests/test_briefs.py#L119) | one slot sentence verbatim | a reworded slot | **Delete** (or into #34) |
| `…::test_a_skipped_review_names_every_shape…` | the brief's skip line matches the four shapes | two lists drifting | Keep |
| [`…::test_going_ahead_waits_for_no_go…`](../../tests/test_briefs.py#L134) | two phrases verbatim | a reworded line | **Delete** (or into #34) |
| `…::test_the_hand_back_says_what_changed…` | the row names; the Risk line verbatim | a row dropped | Convert: keep the row names |
| [`…::test_a_green_gate_says_only…`](../../tests/test_briefs.py#L156) | *Verified* carries the fails-without count, not passed, coverage or lint | the prior #77 measured; M4 | Keep |
| `…::test_a_watch_row_names_the_risk…` (×2) | brief row = § Developer rules' `Watch:` form | two copies drifting | Keep |
| [`…::test_no_word_count_caps_a_brief…`](../../tests/test_briefs.py#L171) | no "N words" cap; three question sentences | a word cap returning (#77 dropped it) | Convert: keep the negative |
| `test_returns` (3) | both return templates: `Required:` first, blocks, no verdict, no table | the prior #33 measured (`corrections` in 162 of 170) | Keep |
| `test_section_refs` (12) | every `§` reference resolves | renamed or invented headings; seen | Keep |
| [`test_gauntlet::test_a_game_reading_adds_no_item`](../../tests/test_gauntlet.py#L33) | item counts per phase; `[game]` lines continue a line | game items added (#17's decision) | Convert: drop `ITEMS`, keep "no `[game]` item, each continues one" |
| `test_gauntlet::test_type_names_game_beside_the_build` | the Type line verbatim | a reworded line; nothing parses it | **Delete** |
| `test_gauntlet::test_each_exit_and_gate_reads_for_a_game` | a `[game]` reading at each of the 3 turns | the readings removed | Keep (structure, not wording) |
| `test_gauntlet::test_the_rules_read_for_a_game` | `[game]` in rules 3–5; the five kill reasons verbatim | the readings removed; a reworded reason | Convert: keep the `[game]` readings, drop the reason list |
| [`test_tidy` skill tests](../../tests/test_tidy.py#L904) (3) | the complete, clarify and review skills run merge, tidy, CI in order; `--remove` on the maintainer's word; ~20 verbatim clauses | a skill trusting gh's exit code (#69) or removing worktrees unasked; M1 and M2 | Convert: commands and order, no `--delete-branch` or `gh pr merge`, `--remove` beside "maintainer" |
| [`test_base::test_the_work_round_reads_its_base_only…`](../../tests/test_base.py#L155) | no `merge-base` in any skill or guide; review uses `lifecycle base` | #55, seen: a stale local branch as the base | Keep |
| `test_home::test_the_capture_skill_asks_for_another_folder…` | the skill names `home.REFUSED`'s line | #61: the skill branching on output the tool no longer prints | Keep |
| `test_gap::test_no_text_sends_a_gap_to_the_kit_by_name` | no text tells a reader to file on the kit by name | a class rule over all prose | Keep |
| `test_ship::…recipe_names_each_refusal_step…`, `test_board::…kickstart_names_each_workflow…` | recipe and guide name what the tool reads or sets | doc and tool drifting | Keep |

#### Checks run (Phase 10)

- 10.A scale and runtime snapshot: finding → #4
- 10.B coverage, low and high tails: clean; no gate → #3
- 10.C layered duplication: clean
- 10.C mock-heavy fixtures: clean
- 10.C trivial or tautological assertions: finding → #6, #7
- 10.C parametrize fan-out: clean (Acceptable, `test_readonly`)
- 10.C golden or snapshot tests: finding → #6
- 10.D skip and xfail debt: clean
- 10.D assertion-free tests: clean
- 10.D project rules (fails without, no test-only commits): clean
- 10.D slowest tests: finding → #4, #5
- 10.E mirror discipline: clean
- History, what each test guards: finding → #1, #2; Acceptable #8, #9
- Mutation probe of the guide-reading tests: finding → #1
- Coverage measured with a tool the kit does not depend on (`pytest-cov` from another venv): ran, one run only

#### Findings (Phase 10)

| # | Finding | Location | Severity |
|---|---|---|---|
| 1 | 24 tests (8 to delete, 16 to convert in 10.G) pin guidance sentences verbatim that no tool or reader parses. In the probe they fail on a meaning-preserving rewording exactly as on a regression (M1/M2, M5), and they cover rules by accident of the last task: deleting the work round's *Tests* question fails nothing (M7). They have caught nothing and cost no churn in 10 days. | [`tests/test_templates.py`](../../tests/test_templates.py), [`tests/test_briefs.py`](../../tests/test_briefs.py), [`tests/test_tidy.py:904`](../../tests/test_tidy.py#L904), [`tests/test_gauntlet.py`](../../tests/test_gauntlet.py) | **Decision pending** |
| 2 | The brief and return shape tests check the templates, the input. #34 measured that a rule present in the template was broken by 32 of 49 rendered briefs, and the maintainer already decided a `lifecycle` check of rendered briefs and returns (2026-11-22). Both cannot stay as separate truths. | [`tests/test_briefs.py`](../../tests/test_briefs.py), [`tests/test_returns.py`](../../tests/test_returns.py), #34 | **Decision pending** |
| 3 | No coverage gate; 97% measured once. The floor's documented job (catching deleted tests) never arose: four test files were deleted, each with its feature. The kit prescribes a floor to every repository ([`method/agents_template.md:112`](../../method/agents_template.md#L112)) and keeps none. | `.githooks/pre-push`, `.github/workflows/ci.yml` | **Decision pending** |
| 4 | Windows cost: 99 s serial locally and 3–4 min in CI, against 11–15 s on Linux. `test_tidy` and `test_merge` take 72% of CPU, a third of `test_tidy`'s time is fixture setup, and the gate runs the suite again at push (#45). | [`tests/conftest.py`](../../tests/conftest.py) `Clone`, [`.githooks/pre-push`](../../.githooks/pre-push) | **Decision pending** |
| 5 | `test_suite_environment` runs another file's test by its id; a rename broke it once (2026-11-23, session `3368c2a6`). | [`tests/test_suite_environment.py:20`](../../tests/test_suite_environment.py#L20) | **Minor** |
| 6 | Three assertions copy what they test: a hooks.json command string verbatim (never run), and module constants asserted to contain their own words. | [`tests/test_antigravity.py:67`](../../tests/test_antigravity.py#L67), [`tests/test_doctor.py:444`](../../tests/test_doctor.py#L444) | **Minor** |
| 7 | `ITEMS` hard-codes each gauntlet phase's item count: a new item for every idea fails it as a game item would. | [`tests/test_gauntlet.py:10`](../../tests/test_gauntlet.py#L10) | **Minor** |
| 8 | The tool tests are behavioural at the right boundary: real git, `gh` faked at its wrapper, failures injected around the real runner, no skips, none assertion-free, 43 from fixes, never written for coverage. Where a command removes, merges or ships, the suite is dense by design (`tidy` 1.7×, `merge` 2.6× its source). | `tests/test_*.py` | **Acceptable** |
| 9 | The class checks over the kit's own text are the best value per line: five seen catches in 10 days for ~350 lines and 0.1 s. | [`tests/test_section_refs.py:120`](../../tests/test_section_refs.py#L120), [`tests/test_changelog.py:70`](../../tests/test_changelog.py#L70), [`:88`](../../tests/test_changelog.py#L88) | **Acceptable** |

#### Action items (Phase 10)

- [ ] **`prose-pins-on-contact`** — How the sentence pins go. Addresses #1, #7.
  - **(A) Keep them all.** Zero cost so far, and some catch a real regression (M1, M3, M4).
  - **(B) Rewrite now** (~1 session). Delete the 8 tests marked *Delete* in 10.G. Convert the 16 marked *Convert* into the contracts they stand for:
    - a marker → files table for `Taken after go:`, `[STEP]` / `at Complete`, `**Hypothesis:**` / `**Confirmed`;
    - command and order checks for the complete skill;
    - the negatives on the measured priors.
    - About 200 lines go, and runtime is unchanged.
  - **(C) Convert on contact.**
    - Delete only the 8 *Delete* tests now.
    - A pin that later fails on a meaning-preserving rewording is converted in that task to the contract it stands for, or deleted, and never re-pinned to the new words.
    - A new test that reads the kit's text checks a contract (a token a tool, skill or repository keys on; two copies held in step; a class rule over every file), not a sentence's wording.
    - The rule is one line in `AGENTS.md` § Rules, beside "Every new behaviour gets a test".
  - **(D) Delete every test that reads guide prose**, keeping only the class checks. This loses the #74 contract and the anti-prior negatives the probe shows working.
  - **Recommended: (C).** (B) pays now for a false alarm that has not happened once in 10 days. (D) throws away M3's and M4's real protection. (C) pays only where the friction shows up, and stops new pins.
- [ ] **`brief-return-checks-into-34`** — Where brief and return shape lives. Addresses #2.
  - **(A) Fold into #34.** When #34's check lands, `test_briefs` and `test_returns` become that checker's tests, run over each template's worked example, and their template-text assertions go.
  - **(B) Keep both:** template tests and the output check.
  - **Recommended: (A).** One home per rule, checked where #34 measured it breaking. Until #34 lands, the tests stay as they are, trimmed by `prose-pins-on-contact`.
- [ ] **`kit-coverage-floor`** — A floor for the kit. Addresses #3.
  - **(A) No floor, as an accepted risk.** Revisit when a test file is deleted while the module it tests stays, or when a release's measured coverage falls below 90%.
  - **(B) A floor near measured coverage (95%)** in the gate and CI. It needs `pytest-cov` beside `pytest` in the hook and CI.
  - **(C) A mirror check instead:** a stdlib test that every `tools/lifecycle/*.py` module has a test file importing it. That is the floor's documented job, with no dependency.
  - **Recommended: (A).** The trigger has never fired, and by the kit's own bar an unseen risk is a `Watch:` line, not a build. This row is also evidence for #51 and for the kit's testing guidance, whose change is the kit's own task.
- [ ] **`suite-runtime-windows`** — What the Windows cost buys. Addresses #4.
  - **(A) Accept it,** and carry the double run per landing into #45, which already holds it.
  - **(B) Cheaper fixtures:** a session-scoped origin and clone template, copied per test, instead of about ten git spawns.
  - **(C) `pytest-xdist` in the local gate:** 32 s at `-n 4` here, with coverage on.
  - **Recommended: (A).** The cost sits in the tests worth most (tidy, merge), CI's Windows legs block nothing, and #45 decides whether the full suite belongs in the push hook at all. Revisit if the local gate passes 2 minutes.
- [ ] **`suite-env-own-probe`** — `test_suite_environment` writes and runs a probe test of its own in `tmp_path` instead of a named test in `test_doctor.py`. Addresses #5.
- [ ] **`snapshot-asserts-to-behaviour`** — Addresses #6.
  - Run each hook command named in `hooks.json` and `hooks-reviewer.json` through `bin/lifecycle` and assert it dispatches, in place of the verbatim string.
  - Delete `test_doctor_messages_name_antigravity_beside_claude`.

What can go: 9 tests (~55 lines) at once, about 150 more lines as pins convert on contact, and two snapshot assertions. Nothing measurable in runtime: the suite's cost is in the tests worth most.

---

## Close-out

**Delta table:** none. The review was read-only and no fix landed.

**Simplification ledger.**

| Slug | What it removes | State |
|---|---|---|
| `prose-pins-on-contact` | 9 tests now; ~150 lines of verbatim clauses as they fail on rewording | Open |
| `brief-return-checks-into-34` | `test_briefs` and `test_returns`' template-text checks, once #34 checks rendered output | Open, blocked on #34 |
| `snapshot-asserts-to-behaviour` | a copied config string and a self-referential constant test | Open |
| `suite-env-own-probe` | a coupling to another file's test name | Open |

**Per-phase yield.** Phase 10: 2 Decision pending on the suite's shape, 2 Decision pending on cost and coverage, 3 Minor, 2 Acceptable. Unrun: none. Coverage was measured once with a tool from outside the kit.

**Task-time yield.** The class behind P10 #1 came in through feature tasks, and their work round passed it. `task_review.md`'s *Tests* question asks for "a test that fails without it", and a sentence pin fails without its sentence, so the question cannot tell a pin from a contract. This review is the first to meet the class, so it does not yet earn a question of its own (*Updating a guide*).

Watch: a work round accepts a sentence pin as a test that fails without the change, since the *Tests* question cannot tell wording from a contract. Trigger: a pin fails on a meaning-preserving rewording and is re-pinned in the same task, or a second review meets the class.

## Decision register

| Slug | Question | Options → recommended | Origin | Status | Recorded at |
|---|---|---|---|---|---|
| `prose-pins-on-contact` | What happens to tests that pin guide sentences verbatim? | (A) keep · (B) rewrite now · (C) convert on contact · (D) delete → **C** | P10 #1, #7 | Open | — |
| `brief-return-checks-into-34` | Do brief and return shapes live in template tests, #34's output check, or both? | (A) fold into #34 · (B) both → **A** | P10 #2 | Open | — |
| `kit-coverage-floor` | Does the kit take a coverage floor? | (A) none, accepted risk · (B) floor near measured · (C) mirror check → **A** | P10 #3 | Open | — |
| `suite-runtime-windows` | Is the Windows suite cost worth cutting? | (A) accept, double run to #45 · (B) shared fixture · (C) xdist → **A** | P10 #4 | Open | — |
