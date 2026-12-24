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


def test_work_on_origins_default_branch_is_never_kept_or_pushed_there(clone):
    """In a clone with no `origin/HEAD`, as a cloud session's, only origin names it: the
    kit's `main`, which its marketplace serves, took a checkpoint."""
    git(clone.origin, "branch", "main", "next")
    git(clone.origin, "symbolic-ref", "HEAD", "refs/heads/main")
    git(clone.primary, "remote", "set-head", "origin", "--delete")
    git(clone.primary, "switch", "-q", "-c", "main")
    before = git(clone.primary, "rev-parse", "HEAD")
    stage(clone.primary, "work.txt", "mine")
    kept = checkpoint.checkpoint(clone.primary, "next")
    assert kept.refused and kept.lines[0].startswith("on main, which tasks land on: ")
    assert git(clone.primary, "rev-parse", "HEAD") == on_origin(clone, "main") == before


def test_commits_made_by_hand_fold_into_one_that_holds_them_all(clone):
    """The fold is pushed over the commits it replaces: one it dropped would be lost."""
    tree = clone.task("task-1")
    commit(tree, "one")
    commit(tree, "two")
    git(tree, "push", "-q", "origin", "task-1")
    assert not checkpoint.checkpoint(tree, "next").refused
    assert git(tree, "rev-list", "--count", "origin/next..HEAD") == "1"
    assert on_origin(clone, "task-1") == git(tree, "rev-parse", "HEAD")
    assert git(tree, "diff", "--name-only", "origin/next", "HEAD").split() == ["one.txt", "two.txt"]


def hook(tree, script):
    hooks = Path(git(tree, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "hooks"
    path = hooks / "pre-commit"
    path.write_text(f"#!/bin/sh\n{script}\n", encoding="utf-8")
    path.chmod(0o755)


def test_what_a_passing_hook_prints_is_kept(clone):
    """A secret scan that finds no scanner lets the commit through and says so: the line was
    dropped, so a commit nothing scanned read like one that was (#72)."""
    tree = clone.task("task-1")
    hook(tree, "echo 'the scan did not run' >&2")
    for text in ("made", "amended"):
        stage(tree, "work.txt", text)
        assert checkpoint.checkpoint(tree, "next").lines[0] == "the scan did not run"
    commit(tree, "one")
    assert checkpoint.checkpoint(tree, "next").lines[0] == "the scan did not run"


def test_a_fold_a_hook_refuses_puts_the_branch_back(clone):
    """Commits made by hand are folded by a soft reset: one the commit then fails would
    leave the work staged on the base, out of every commit."""
    tree = clone.task("task-1")
    commit(tree, "one")
    two = commit(tree, "two")
    hook(tree, "echo 'the hook says no' >&2\nexit 1")
    kept = checkpoint.checkpoint(tree, "next")
    assert kept.refused
    assert kept.lines == [
        "the fold of 2 commits was refused, the branch put back: the hook says no"
    ]
    assert git(tree, "rev-parse", "HEAD") == two
    assert git(tree, "status", "--porcelain") == ""
