"""`lifecycle checkpoint` keeps a task's work as one commit on its branch, pushed to origin:
never over a checkpoint another session pushed, and never leaving the work out of every
commit where a hook refuses a fold."""

from pathlib import Path

from conftest import commit, git
from lifecycle import checkpoint, merge, tidy


def stage(tree, name, text):
    (tree / name).write_text(text, encoding="utf-8")
    git(tree, "add", name)


def on_origin(clone, branch):
    return git(clone.origin, "rev-parse", f"refs/heads/{branch}")


def test_an_origin_commit_the_branch_never_held_refuses_and_changes_nothing(clone):
    tree = clone.task("task-1")
    stage(tree, "work.txt", "mine")
    assert not checkpoint.checkpoint(tree, "next").refused
    other = clone.tmp / "other"
    git(clone.tmp, "clone", "-q", "-b", "task-1", str(clone.origin), str(other))
    theirs = commit(other, "theirs")
    git(other, "push", "-q", "origin", "task-1")
    before = git(tree, "rev-parse", "HEAD")
    stage(tree, "work.txt", "mine, again")
    kept = checkpoint.checkpoint(tree, "next")
    assert kept == checkpoint.Checkpoint(
        [
            f"origin's task-1 is at {theirs[:8]}, a commit this branch never held: another "
            "session's checkpoint; nothing changed, a stop for the maintainer"
        ],
        refused=True,
    )
    assert git(tree, "rev-parse", "HEAD") == before
    assert on_origin(clone, "task-1") == theirs
    assert git(tree, "diff", "--cached", "--name-only") == "work.txt"


def test_a_checkpoint_pushed_between_the_read_and_the_push_refuses_the_push(clone, monkeypatch):
    """The lease holds the window the read leaves open."""
    tree = clone.task("task-1")
    stage(tree, "work.txt", "mine")
    assert not checkpoint.checkpoint(tree, "next").refused
    read = merge._on_origin
    theirs = []

    def then_theirs(root, branch):
        there = read(root, branch)
        made = tidy._git(root, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "theirs")
        tidy._run(root, "push", "-q", "origin", f"{made}:refs/heads/{branch}")
        theirs.append(made)
        return there

    monkeypatch.setattr(merge, "_on_origin", then_theirs)
    stage(tree, "work.txt", "mine, again")
    kept = checkpoint.checkpoint(tree, "next")
    assert kept.refused
    assert kept.lines[-1] == (
        "origin's task-1 moved since it was read: another session's checkpoint; nothing "
        "pushed, the work kept in this checkout alone, a stop for the maintainer"
    )
    assert on_origin(clone, "task-1") == theirs[0]


def test_work_on_the_integration_branch_is_never_kept_or_pushed_there(clone):
    """The refusal is all that keeps a checkpoint, run with no go-ahead, from landing."""
    before = git(clone.primary, "rev-parse", "HEAD")
    stage(clone.primary, "work.txt", "mine")
    kept = checkpoint.checkpoint(clone.primary, "next")
    assert kept == checkpoint.Checkpoint(
        [
            "on next, which tasks land on: a task's work goes on its own branch (task.md § "
            "The flow); nothing changed"
        ],
        refused=True,
    )
    assert git(clone.primary, "rev-parse", "HEAD") == before
    assert on_origin(clone, "next") == before


def test_a_fold_a_hook_refuses_puts_the_branch_back(clone):
    """Commits made by hand are folded by a soft reset: one the commit then fails would
    leave the work staged on the base, out of every commit."""
    tree = clone.task("task-1")
    commit(tree, "one")
    two = commit(tree, "two")
    hooks = Path(git(tree, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "hooks"
    hook = hooks / "pre-commit"
    hook.write_text("#!/bin/sh\necho 'the hook says no' >&2\nexit 1\n", encoding="utf-8")
    hook.chmod(0o755)
    kept = checkpoint.checkpoint(tree, "next")
    assert kept.refused
    assert kept.lines == [
        "the fold of 2 commits was refused, the branch put back: the hook says no"
    ]
    assert git(tree, "rev-parse", "HEAD") == two
    assert git(tree, "status", "--porcelain") == ""
