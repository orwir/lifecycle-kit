"""Land a task: fast-forward the integration branch to HEAD, the task's one commit, never
a checkpoint still carrying its placeholder message.

With a remote, a push moves ``origin``'s integration branch to HEAD; then, where the task's
branch there was read at HEAD or at a commit HEAD is the rebase of, the task's checkpoint
landed, a second push deletes it, leased on that commit. The landing never waits on the
deletion: a host may refuse deleting a branch by a push, and a checkpoint another session
pushed since the read refuses it by the lease, so either leaves the branch, named, and the
landing stands; the repository's push hook runs on each push. Where the branch is at a
commit whose patch HEAD does not hold, the landing goes alone and the line names the branch
left. Origin's integration branch at a commit HEAD lacks refuses, and the task rebases onto
it, runs the gate and lands again; a HEAD the remote branch holds already, as last fetched,
has nothing to land.

With no remote, the branch moves where it is checked out: git refuses to push or fetch into
a branch a checkout holds, so it moves there by ``merge --ff-only``, as tidy fast-forwards
the primary checkout: an edit there the commit does not touch stays in place, and one it
touches refuses the merge, changing nothing. A branch no checkout has out moves by a fetch
from the clone itself, which git keeps to a fast-forward and refuses where a rebase in a
checkout holds the branch, that checkout listing as detached.

Nothing moves where the branch has a commit HEAD lacks: the task rebases onto it, runs the
gate and lands again, as after a push refused for the same reason. A HEAD already on the
branch has nothing to land, so a landing run again is never sent to rebase.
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


def _on(root: Path, commit: str, ref: str) -> bool:
    return tidy._run(root, "merge-base", "--is-ancestor", commit, ref).returncode == 0


def land(root: Path, integration: str) -> Landing:
    """Fast-forward ``integration`` to the HEAD of the checkout at ``root``: on origin where
    the clone has a remote, else here."""
    head = tidy._git(root, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    if head is None:
        return Landing("no commit at HEAD: nothing to land", refused=True)
    if tidy._git(root, "log", "-1", "--format=%s", head) == checkpoint.WIP:
        return Landing(
            f'HEAD is a checkpoint, "{checkpoint.WIP}": give it the landing\'s message by '
            "`lifecycle checkpoint -F <file>` first; nothing changed",
            refused=True,
        )
    if tidy._run(root, "remote", "get-url", "origin").returncode == 0:
        return _push(root, integration, head)
    ref = f"refs/heads/{integration}"
    if tidy._tip(root, integration) is None:
        return Landing(
            f"no branch {integration} in this clone to land on: name the integration branch "
            "in .lifecycle.toml",
            refused=True,
        )
    short = tidy._git(root, "rev-parse", "--short", head) or head
    if _on(root, head, ref):
        return Landing(f"{integration} holds HEAD ({short}) already: nothing to land")
    if not _on(root, ref, head):
        lacks = tidy._count(root, f"{head}..{ref}")
        return Landing(
            f"{integration} has {lacks} commit(s) HEAD lacks: rebase onto {integration}, run "
            "the gate, then land again; nothing changed",
            refused=True,
        )
    ahead = tidy._count(root, f"{ref}..{head}")
    holder = next((tree for tree in tidy.worktrees(root) if tree.branch == integration), None)
    if holder is None:
        fetched = tidy._run(root, "fetch", "--quiet", ".", f"{head}:{ref}")
        if fetched.returncode != 0:
            return Landing(
                f"the fast-forward of {integration} to {short} was refused, nothing changed: "
                f"{tidy._why(fetched)}",
                refused=True,
            )
        return Landing(
            f"fast-forwarded {integration} by {ahead} commit(s) to {short}, checked out nowhere"
        )
    at = holder.path.as_posix()
    edits = tidy._edits(holder.path)
    merged = tidy._run(holder.path, "merge", "--ff-only", "--quiet", head)
    if merged.returncode != 0:
        return Landing(
            f"{at}: the fast-forward of {integration} to {short} was refused, nothing changed: "
            f"{tidy._why(merged)}",
            refused=True,
        )
    line = f"{at}: fast-forwarded {integration} by {ahead} commit(s) to {short}"
    if edits:
        line += f", its edits left in place: {tidy._names(edits)}"
    return Landing(line)


def _task_branch(root: Path, integration: str) -> str | None:
    """The branch HEAD is on, where it is a task's: not the integration or default branch."""
    branch = tidy._git(root, "symbolic-ref", "--quiet", "--short", "HEAD")
    return None if branch in (None, integration, tidy._default(root)) else branch


def _push(root: Path, integration: str, head: str) -> Landing:
    """Push HEAD to origin's ``integration``, then delete the task's branch there where its
    commit has landed by this push."""
    short = tidy._git(root, "rev-parse", "--short", head) or head
    upstream = f"refs/remotes/origin/{integration}"
    known = tidy._git(root, "rev-parse", "--verify", "--quiet", f"{upstream}^{{commit}}")
    if known and _on(root, head, upstream):
        return Landing(f"origin's {integration} holds HEAD ({short}) already: nothing to land")
    branch = _task_branch(root, integration)
    there, said = None, None
    if branch is not None:
        there, unread = merge._on_origin(root, branch)
        if unread:
            said = f"branch {branch} on origin could not be read, so it is left: {unread}"
        elif there is not None and not tidy._on(root, there, head):
            said = f"branch {branch} on origin is at {there[:8]}, a patch HEAD does not hold: left"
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
