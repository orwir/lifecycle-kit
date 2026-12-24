"""Keep a task's work as one commit on the task's own branch, pushed to ``origin``: the
checkpoint a session takes at the end of each turn, so the work outlives the checkout, and,
given the landing's message, the commit the task lands as.

The commit is made the first time and amended after, which tidy's reading of a branch
already counts by its last amend, rebased or not; more than one commit since the base, made
by hand, is folded by a soft reset and one commit, put back where a hook refuses it. Only
what is staged goes in: the developer stages the task's files by name, so a file that is
not the task's stays out.

An amend rewrites the branch, so the push is leased on the commit origin's copy was read
at, and that commit must be one this branch's reflog holds: one this checkout made, or the
one a cold pickup switched to. Origin's copy at any other commit is another session's
checkpoint, and nothing changes. A clone with no remote keeps the commit and pushes nothing.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from . import base, merge, tidy

#: The message of a checkpoint the landing has not named yet: it never lands.
WIP = "wip: checkpoint"
#: What keeping the work came to: a commit to push, nothing to keep, or a refusal.
Kept = Literal["kept", "nothing", "refused"]


@dataclass(frozen=True)
class Checkpoint:
    lines: list[str]
    #: Nothing was kept or pushed past the line that says why: the command exits 1.
    refused: bool = False


def _short(root: Path, commit: str) -> str:
    return tidy._git(root, "rev-parse", "--short", commit) or commit[:8]


def _held(root: Path, branch: str, commit: str) -> bool | None:
    """Whether ``branch``'s reflog holds ``commit``; None where it could not be read."""
    log = tidy._git(root, "reflog", "show", "--format=%H", f"refs/heads/{branch}", "--")
    return None if log is None else commit in log.split()


def _refused(lines: list[str], line: str) -> Checkpoint:
    return Checkpoint([*lines, line], refused=True)


def _keep(root: Path, branch: str, fork: str, message: Path | None) -> tuple[Kept, list[str]]:
    """Make one commit since ``fork`` hold what is staged, with ``message`` where given:
    what it came to, and the lines saying what was done. What a hook that let the commit
    through printed comes first: that a check did not run is said nowhere else."""
    said = ["-F", str(message)] if message else []
    made = tidy._count(root, f"{fork}..HEAD")
    staged = tidy._run(root, "diff", "--cached", "--quiet").returncode != 0
    if made == 0 and not staged:
        line = "nothing staged and no commit since the base: nothing to keep"
        return ("refused" if message else "nothing"), [line]
    if made == 1 and not staged and not message:
        return "kept", [f"nothing staged: the commit on {branch} stays as it is"]
    if made <= 1:
        amend = ["--amend", *(said or ["--no-edit"])] if made else (said or ["-m", WIP])
        done = tidy._run(root, "commit", "-q", *amend)
        if done.returncode != 0:
            return "refused", [f"the commit was refused, nothing changed: {tidy._why(done)}"]
        how = "amended" if made else "committed"
    else:
        before = tidy._git(root, "rev-parse", "HEAD")
        tidy._run(root, "reset", "-q", "--soft", fork)
        done = tidy._run(root, "commit", "-q", *(said or ["-m", WIP]))
        if done.returncode != 0:
            tidy._run(root, "reset", "-q", "--soft", before)
            why = tidy._why(done)
            return "refused", [
                f"the fold of {made} commits was refused, the branch put back: {why}"
            ]
        how = f"folded {made} commits into"
    head = _short(root, tidy._git(root, "rev-parse", "HEAD"))
    return "kept", [*done.stderr.splitlines(), f"{how} {head} on {branch}"]


def checkpoint(root: Path, integration: str, message: Path | None = None) -> Checkpoint:
    """Keep the staged work as the task branch's one commit, with ``message`` where given,
    and push it to origin's copy of the branch."""
    branch = tidy._git(root, "symbolic-ref", "--quiet", "--short", "HEAD")
    if branch is None:
        return _refused([], "a detached HEAD: switch to the task's branch first; nothing changed")
    landed_on = (
        f"on {branch}, which tasks land on: a task's work goes on its own branch "
        "(task.md § The flow); nothing changed"
    )
    if branch in (integration, tidy._default(root)):
        return _refused([], landed_on)
    admin = tidy._git(root, "rev-parse", "--absolute-git-dir")
    under_way = tidy._under_way(Path(admin)) if admin else None
    if under_way:
        return _refused([], f"{under_way} in progress: finish it first; nothing changed")
    remote = tidy._run(root, "remote", "get-url", "origin").returncode == 0
    there = None
    if remote:
        there, unread, default = merge._on_origin(root, branch)
        if unread:
            return _refused([], f"origin's {branch} could not be read, nothing changed: {unread}")
        if branch == default:
            return _refused([], landed_on)
        if there is not None and not _held(root, branch, there):
            return _refused(
                [],
                f"origin's {branch} is at {there[:8]}, a commit this branch never held: another "
                "session's checkpoint; nothing changed, a stop for the maintainer",
            )
    kept, lines = _keep(root, branch, base.base(root, integration), message)
    head = tidy._git(root, "rev-parse", "HEAD")
    if kept != "kept" or head is None:
        return Checkpoint(lines, refused=kept == "refused")
    if not remote:
        return Checkpoint([*lines, "no remote: nothing pushed"])
    if there == head:
        return Checkpoint([*lines, f"origin's {branch} holds it already"])
    pushed = tidy._run(
        root,
        "push",
        "--porcelain",
        "--set-upstream",
        f"--force-with-lease=refs/heads/{branch}:{there or ''}",
        "origin",
        f"refs/heads/{branch}:refs/heads/{branch}",
    )
    if pushed.returncode != 0:
        why = tidy._refusal(pushed)
        if tidy.STALE in why:
            return _refused(
                lines,
                f"origin's {branch} moved since it was read: another session's checkpoint; "
                "nothing pushed, the work kept in this checkout alone, a stop for the maintainer",
            )
        return _refused(
            lines,
            f"the push to origin's {branch} was refused, the work kept in this checkout alone: "
            f"{why}",
        )
    return Checkpoint([*lines, f"pushed to origin's {branch}"])
