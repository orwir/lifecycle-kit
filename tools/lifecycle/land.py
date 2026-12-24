"""Land a task: fast-forward ``origin``'s integration branch to HEAD, the task's one commit,
never a checkpoint still carrying its placeholder message.

A push moves the integration branch to HEAD; then, where HEAD holds every commit of the
task's branch there, or its patch, as after a rebase, a second push deletes that branch,
leased on the commit it was read at. The landing never waits on the deletion: a host may
refuse deleting a branch by a push, and a checkpoint another session pushed since the read
refuses it by the lease, so either leaves the branch, named, and the landing stands; the
repository's push hook runs on each push. Where the branch holds a commit whose patch HEAD
does not, the landing goes alone and the line names the branch left; the branch origin names
as its default is no task's, and stays.

Nothing moves where the clone has no remote, or knows no integration branch, here or on
origin, so a name the settings get wrong never makes a new branch there; or where a commit to
land is a checkpoint. Origin's integration branch at a commit HEAD lacks refuses, and the
task rebases onto it, runs the gate and lands again; a HEAD the remote branch holds already,
as last fetched, has nothing to land.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import checkpoint, merge, tidy

#: How git's porcelain output marks a ref the push refused because the remote moved on.
MOVED_ON = ("(fetch first)", "(non-fast-forward)")


@dataclass(frozen=True)
class Landing:
    line: str
    #: Nothing moved and the task waits: the command exits 1.
    refused: bool = False
    #: What became of the task's branch on origin, where the landing read one: deleted after
    #: it, or left and why.
    branch: str | None = None


def land(root: Path, integration: str) -> Landing:
    """Fast-forward origin's ``integration`` to the HEAD of the checkout at ``root``."""
    head = tidy._git(root, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    if head is None:
        return Landing("no commit at HEAD: nothing to land", refused=True)
    if tidy._run(root, "remote", "get-url", "origin").returncode != 0:
        return Landing(
            "no remote to land on: add one by `git remote add origin <url>`, then land again; "
            "nothing changed",
            refused=True,
        )
    if tidy._landing(root, integration) is None:
        return Landing(
            f"no branch {integration} here, or on origin as last fetched: name the integration "
            "branch in .lifecycle.toml, or `git fetch origin`, then land again; nothing changed",
            refused=True,
        )
    upstream = tidy._upstream(integration)
    known = tidy._git(root, "rev-parse", "--verify", "--quiet", f"{upstream}^{{commit}}")
    if known and tidy._ancestor(root, head, upstream):
        short = tidy._git(root, "rev-parse", "--short", head) or head
        return Landing(f"origin's {integration} holds HEAD ({short}) already: nothing to land")
    subjects = tidy._git(root, "log", "--format=%s", f"{upstream}..{head}" if known else head)
    if subjects is None:
        return Landing("the commits to land could not be read; nothing changed", refused=True)
    if checkpoint.WIP in subjects.splitlines():
        return Landing(
            f'a commit to land is a checkpoint, "{checkpoint.WIP}": `lifecycle checkpoint -F '
            "<file>` keeps the work as one commit with the landing's message; nothing changed",
            refused=True,
        )
    return _push(root, integration, head)


def _holds(root: Path, head: str, there: str) -> bool:
    """``head`` holds every commit of ``there``, or its patch. One this clone never fetched
    counts as not held, and so does a merge, which has no patch."""
    commits = tidy._git(root, "rev-list", f"{head}..{there}")
    return commits is not None and all(tidy._on(root, one, head) for one in commits.split())


def _task_branch(root: Path, integration: str) -> str | None:
    """The branch HEAD is on, where it is a task's: not the integration or default branch."""
    branch = tidy._git(root, "symbolic-ref", "--quiet", "--short", "HEAD")
    return None if branch in (None, integration, tidy._default(root)) else branch


def _push(root: Path, integration: str, head: str) -> Landing:
    """Push HEAD to origin's ``integration``, then delete the task's branch there where all
    it holds has landed by this push."""
    short = tidy._git(root, "rev-parse", "--short", head) or head
    branch = _task_branch(root, integration)
    there, said = None, None
    if branch is not None:
        there, unread, default = merge._on_origin(root, branch)
        if unread:
            said = f"branch {branch} on origin could not be read, so it is left: {unread}"
        elif branch == default:
            there = None
        elif there is not None and not _holds(root, head, there):
            said = (
                f"branch {branch} on origin is at {there[:8]}, with a commit whose patch HEAD "
                "does not hold: left"
            )
            there = None
    target = f"refs/heads/{integration}"
    pushed = tidy._run(root, "push", "--porcelain", "origin", f"{head}:{target}")
    if pushed.returncode != 0:
        why = tidy._rejected(pushed.stdout).get(target, "")
        if any(reason in why for reason in MOVED_ON):
            return Landing(
                f"origin's {integration} has a commit HEAD lacks: `git fetch origin`, rebase onto "
                f"origin/{integration}, run the gate, then land again; nothing changed",
                refused=True,
            )
        return Landing(
            f"the push of {short} to origin's {integration} was refused, nothing changed: "
            f"{tidy._refusal(pushed)}",
            refused=True,
        )
    if there is not None:
        said = _delete(root, branch, there)
    return Landing(f"pushed {short} to origin's {integration}", branch=said)


def _delete(root: Path, branch: str, there: str) -> str:
    """Delete the task's branch on origin, leased on ``there``, the commit it was read at:
    the line saying what became of it, the landing standing whatever it says."""
    deleted = tidy._run(
        root,
        "push",
        "--porcelain",
        f"--force-with-lease=refs/heads/{branch}:{there}",
        "origin",
        f":refs/heads/{branch}",
    )
    if deleted.returncode == 0:
        return f"branch {branch} on origin: deleted after the landing"
    why = tidy._refusal(deleted)
    if tidy.STALE in why:
        return (
            f"branch {branch} on origin moved since it was read, at {there[:8]}: another "
            "session's checkpoint, whose work the landing lacks: left"
        )
    return f"branch {branch} on origin: left, its deletion refused: {why}"
