---
name: release
description: Run a release in three phases — Prepare, the Review stop for "proceed", Ship — by the kit's steps and the repository's own release specifics, never shipping a red or unread commit
argument-hint: "[version, when the maintainer names one]"
---

Version: $ARGUMENTS — empty means you pick it (where nothing substitutes `$ARGUMENTS`, the version the maintainer named, if any).

It starts only when the maintainer asks for a release in their own message, which covers Prepare and nothing past it; "ship it" alone is no such request: ask.

1. **Before anything.** `lifecycle config` (`lifecycle` is on PATH where the kit's plugin is enabled, else `bin/lifecycle` or `bin/lifecycle.cmd` on Windows in a checkout of the kit) names the integration branch, the gate (`gate.commands`, else `AGENTS.md` § Commands' lint and tests) and the release workflow (`release.workflow`).
   - **The release section** holds the repository's specifics: the version's home, the checks it runs and where, the ship steps where no workflow ships, and the verification. It is the section `AGENTS.md` names; failing that, the `CONTRIBUTING.md` section whose heading starts "Releasing"; failing both, stop and tell the maintainer the repository names none. Where it also lists steps this skill holds, this skill's order and stops govern.
   - **The release branch** is the integration branch, or, for a fix that cannot wait for what it holds, `hotfix/<name>` cut from the last release's tag, the fix landed there by the task workflow. Where that tag is older than the release workflow, the workflow file comes over from the integration branch first: a dispatch runs the file of the branch it names.

## Prepare

Reversible; nothing here needs a go-ahead but a paid check. Each stop here, and step 1's, takes step 6's shape, `held: <what holds it>`, its *For you* asking for the D-rows' answers or the maintainer's own step, never for "proceed", which only step 6's stop asks for.

2. **The version:** `git fetch --tags origin`, then, unless the maintainer named one, semver over what landed since the last tag (`git describe --tags --abbrev=0`): breaking → major, additive → minor, fixes only → patch. A hotfix takes the patch after its tag.
3. **The checks** the release section names, each where it places it, all before the stop. A paid check (a live eval, a paid probe) runs only on its own go-ahead: name its price and its free twin's result, then wait. One that does not read clean stops for the maintainer.
4. **The release commit:** the version bumped as the release section names it, and the unreleased section of `CHANGELOG.md` renamed to the dated release, `UPGRADING.md`'s too where the repository holds one; those files committed by name; the gate on that commit, a red one stopping for the maintainer with nothing pushed; then the release branch pushed.
5. **CI on the pushed head:** `lifecycle ci <head> --ref <release branch>`, in the background where a long command may run. By its last line and exit code:
   - 0, `passed` or `no CI`: on;
   - 1 with `failed`: stop for the maintainer with the line. No "proceed" ships that commit: it is fixed on the release branch through the task workflow, or its run re-run where the failure was not the commit's (`gh run rerun <id> --failed`), and read again;
   - 3, `missing`: stop for the maintainer; on their word the stop follows, naming the reading as missing, and only an explicit "proceed" given at that stop ships it;
   - 5, `superseded`: *The branch moved*, below;
   - anything else (4 `running`, a `lifecycle:` line, no last line): unread, never red or green: read it again by the same command.

## Review: stop

6. **Show** the stop in this shape, which keeps the rules under the template in `task.md` § The brief (in `method/` of the folder `lifecycle where` prints, as is `review_machinery.md`), the readings of these steps standing in for the plan and packets, and "proceed" its go-ahead. Before it, read `CHANGELOG.md` at the head (`git show <head>:CHANGELOG.md`), and `UPGRADING.md` where the repository holds one: an entry still under an unreleased heading would ship saying it waits. Then wait for an explicit "proceed"; a prior "do the release" never reaches past this stop.

   ```
   **Release v<version>** · <major | minor | patch>, <n> commits since v<last> · <ready | <n> decision(s) | held: <what holds it>>

   <what ships, or what holds it and whether that blocks the release, in two plain sentences>

   **Compare:** https://github.com/<owner>/<repo>/compare/v<last>...<the head's full SHA>

   - Checks: <the gate, each check the release section names and CI green on <short SHA>, CI's run linked | each reading that is not, CI's among them, and each line a hook printed at the release commit or its push saying a check did not run, one bullet each>
   - Risk: <what shipping does that a revert does not undo, and to whom>; undo: <the rollback the release section or the repository's deploy or rollback doc names, a revert release only for what a revert undoes | no undo known, and what a revert leaves behind>
   - Reviews due: <each comprehensive review due by `review_machinery.md` § When a review is due>

   **D1.** <each open call, such as a version not settled or a known defect shipped anyway, as `task.md` § The brief sets a D-row>

   **For you:** <answer D1[–D<n>], then> say "proceed" to ship <the head's short SHA> | <what only the maintainer can do before it ships>.
   ```

   *Risk* is always shown at this stop. The version, the count and the compare link wait until they are known: step 2 picks the version, and a first release has no last tag.
7. **Corrections,** then stop again:
   - an entry left unreleased, or the version or the changelog wrong: one more commit on top, moving such entries into the release's section and deleting each line that is no entry (a placeholder, a comment), the version picked again, never a second release commit; then step 4's gate and push, and steps 5 and 6, on the new head;
   - a finding in the code that holds the release, a red CI reading among them: fixed or reverted on the release branch through the task workflow, then steps 5 and 6 on the new head;
   - **The branch moved** — `lifecycle ci` read `superseded`, or `lifecycle release` refused the head as moved: bring the release branch onto its remote head as the release section says, `git pull` only where the branch tracks its remote, and check the version and the changelog against the new head. Where they need it, one more commit on top fixes them, then step 4's gate and push; then steps 5 and 6 on the new head. A task landing during the stop is no move by itself where the repository ships the reviewed commit rather than the branch's head.

## Ship, on "proceed" only

"proceed" authorizes the whole phase for the head step 6's last stop showed, never one with a red, running or unread CI reading. Its report takes step 6's shape, `shipped` once step 9's verification passes, else `held: <the step>`, and says nothing the stop said: the tag, the commit and the verification; a bullet only for a step that did not go as routine, with its run's link; and under *For you* what is left to the maintainer, the rollback among its options where the release may have shipped in whole or in part.

8. **Ship:** where `release.workflow` names one, `lifecycle release <head> --ref <release branch>`, which dispatches it on the reviewed commit and watches the run, in the background where a long command may run; otherwise the ship steps the release section names. `lifecycle release`'s outcome:
   - 0, `shipped`: on;
   - 3, moved: *The branch moved*;
   - 1: refused or failed at the step its line names, or nothing dispatched: report it with the run's link; a run that failed after its deploy started may have shipped in part, and the rollback is the maintainer's call;
   - 4, `in flight`, or no last line: the run may still ship; report it, and dispatch nothing again until it has ended.

   Anything but shipped ends the phase.
9. **Verify** by the release section's verification: a release is not done until it passes.
10. **A hotfix branch lands:** merged into the integration branch with `git merge --no-ff`, never squashed, so the tag stays in its history; a conflict only in `CHANGELOG.md` keeps both sections, the integration branch's unreleased one above, and any other stops for the maintainer. The gate on the merge commit: a red one holds the push and what follows for the maintainer, the merge unpushed. On green, the push, `lifecycle ci <merge commit> --ref <integration branch>` (red is the maintainer's next task), and the hotfix branch deleted, remote and local: one `origin` no longer has counts as deleted, and a remote deletion refused leaves the branch, named in the report, and the step goes on. Then the fix's task closes by the complete skill's steps 4 and 5 (`skills/complete/SKILL.md` in the folder `lifecycle where` prints): its `[STEP]` boxes left for *Complete*, the issue, its `## Implementation`, the card. A stop in this step leaves the release shipped: the report's bullet names the step it held at, and its *For you* the way on.
