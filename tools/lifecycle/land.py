"""Land a task in a clone with no remote: fast-forward the integration branch to HEAD, the
commit the complete skill made, where a push to ``origin`` would land it elsewhere.

git refuses to push or fetch into a branch a checkout holds, so the branch moves where it is
checked out, by ``merge --ff-only``, as tidy fast-forwards the primary checkout: an edit
there the commit does not touch stays in place, and one it touches refuses the merge,
changing nothing. A branch no checkout has out moves by a fetch from the clone itself, which
git keeps to a fast-forward and refuses where a rebase in a checkout holds the branch, that
checkout listing as detached.

Nothing moves where the branch has a commit HEAD lacks: the task rebases onto it, runs the
gate and lands again, as after a push refused for the same reason. A HEAD already on the
branch has nothing to land, so a landing run again is never sent to rebase.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import tidy


@dataclass(frozen=True)
class Landing:
    line: str
    #: Nothing moved and the task waits: the command exits 1.
    refused: bool = False


def _on(root: Path, commit: str, ref: str) -> bool:
    return tidy._run(root, "merge-base", "--is-ancestor", commit, ref).returncode == 0


def land(root: Path, integration: str) -> Landing:
    """Fast-forward ``integration`` to the HEAD of the checkout at ``root``."""
    head = tidy._git(root, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    if head is None:
        return Landing("no commit at HEAD: nothing to land", refused=True)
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
