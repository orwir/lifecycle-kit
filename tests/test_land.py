"""`lifecycle land` lands a task: with a remote, a push of its commit, then a leased push
deleting the task's branch there only where that branch's work has landed, a deletion
refused leaving the landing standing; with none, the integration branch fast-forwarded to
the task's commit where it is checked out, or nothing changed and the line saying why, a
rebase told from any other refusal."""

import subprocess

import pytest
from conftest import commit, git
from lifecycle import checkpoint, land, merge, tidy


@pytest.fixture
def local(clone):
    """The clone with its remote gone: a repository with no remote, on next."""
    git(clone.primary, "remote", "remove", "origin")
    return clone


def task(local, name):
    path = local.tmp / name
    git(local.primary, "worktree", "add", "-q", "-b", name, str(path), "next")
    return path


def head(cwd, ref="HEAD"):
    return git(cwd, "rev-parse", ref)


def short(cwd, ref):
    return git(cwd, "rev-parse", "--short", ref)


def test_a_worktrees_commit_lands_where_the_primary_checkout_holds_the_branch(local):
    tree = task(local, "task-1")
    made = commit(tree, "work")
    landing = land.land(tree, "next")
    assert landing == land.Landing(
        f"{local.primary.as_posix()}: fast-forwarded next by 1 commit(s) to {short(tree, made)}"
    )
    assert head(local.primary) == made
    assert (local.primary / "work.txt").exists()
    assert git(local.primary, "status", "--porcelain") == ""


def test_edits_the_fast_forward_leaves_alone_stay_in_place(local):
    (local.primary / "shared.txt").write_text("a long-lived local edit", encoding="utf-8")
    tree = task(local, "task-1")
    made = commit(tree, "work")
    landing = land.land(tree, "next")
    assert not landing.refused
    assert landing.line.endswith("its edits left in place: shared.txt")
    assert head(local.primary) == made
    assert (local.primary / "shared.txt").read_text(encoding="utf-8") == "a long-lived local edit"


def test_a_clashing_edit_refuses_and_changes_nothing(local):
    (local.primary / "shared.txt").write_text("mine", encoding="utf-8")
    before = head(local.primary)
    tree = task(local, "task-1")
    made = commit(tree, "shared", "theirs")
    landing = land.land(tree, "next")
    assert landing.refused
    assert landing.line == (
        f"{local.primary.as_posix()}: the fast-forward of next to {short(tree, made)} was "
        "refused, nothing changed: error: Your local changes to the following files would be "
        "overwritten by merge: shared.txt"
    )
    assert head(local.primary) == before
    assert (local.primary / "shared.txt").read_text(encoding="utf-8") == "mine"


def test_a_branch_moved_since_the_task_was_cut_asks_for_a_rebase(local):
    tree, other = task(local, "task-1"), task(local, "task-2")
    commit(tree, "work")
    landed = commit(other, "other")
    assert not land.land(other, "next").refused
    assert land.land(tree, "next") == land.Landing(
        "next has 1 commit(s) HEAD lacks: rebase onto next, run the gate, then land again; "
        "nothing changed",
        refused=True,
    )
    assert head(local.primary) == landed


@pytest.mark.parametrize("since", [False, True], ids=["at-the-tip", "behind-the-tip"])
def test_a_head_on_the_branch_already_has_nothing_to_land(local, since):
    """A task done on the branch itself, or a landing run again after another task
    landed: never sent to rebase."""
    tree = task(local, "task-1")
    made = commit(tree, "work")
    assert not land.land(tree, "next").refused
    if since:
        other = task(local, "task-2")
        commit(other, "other")
        assert not land.land(other, "next").refused
    before = head(local.primary)
    assert land.land(tree, "next") == land.Landing(
        f"next holds HEAD ({short(tree, made)}) already: nothing to land"
    )
    assert head(local.primary) == before


def test_a_branch_checked_out_nowhere_moves_by_fast_forward_alone(local):
    git(local.primary, "switch", "-q", "-c", "mine")
    tree = task(local, "task-1")
    made = commit(tree, "work")
    assert land.land(tree, "next") == land.Landing(
        f"fast-forwarded next by 1 commit(s) to {short(tree, made)}, checked out nowhere"
    )
    assert head(local.primary, "refs/heads/next") == made
    assert git(local.primary, "branch", "--show-current") == "mine"


def test_no_integration_branch_here_refuses_and_names_the_setting(local):
    tree = task(local, "task-1")
    commit(tree, "work")
    assert land.land(tree, "main") == land.Landing(
        "no branch main in this clone to land on: name the integration branch in .lifecycle.toml",
        refused=True,
    )


def test_a_rebase_holding_the_branch_refuses_and_changes_nothing(local):
    """A checkout mid-rebase lists as detached, so none is named as holding the branch:
    git's fetch refuses it, and the line quotes git."""
    commit(local.primary, "before")
    tree = task(local, "task-1")
    made = commit(tree, "work")
    before = head(local.primary, "refs/heads/next")
    rebase = ["git", "-C", str(local.primary), "rebase", "-x", "false", "HEAD~1"]
    assert subprocess.run(rebase, capture_output=True, check=False).returncode != 0
    landing = land.land(tree, "next")
    assert landing.refused
    assert landing.line.startswith(
        f"the fast-forward of next to {short(tree, made)} was refused, nothing changed: "
        "fatal: refusing to fetch into branch 'refs/heads/next'"
    )
    assert head(local.primary, "refs/heads/next") == before


def test_a_head_with_no_commit_has_nothing_to_land(local):
    tree = task(local, "task-1")
    git(tree, "switch", "-q", "--orphan", "empty")
    assert land.land(tree, "next") == land.Landing(
        "no commit at HEAD: nothing to land", refused=True
    )


def test_a_checkpoint_never_given_the_landings_message_does_not_land(clone):
    """Its placeholder message would stay on the integration branch for good."""
    tree = clone.task("task-1")
    (tree / "work.txt").write_text("mine", encoding="utf-8")
    git(tree, "add", "work.txt")
    assert not checkpoint.checkpoint(tree, "next").refused
    before = git(clone.origin, "rev-parse", "refs/heads/next")
    assert land.land(tree, "next") == land.Landing(
        'HEAD is a checkpoint, "wip: checkpoint": give it the landing\'s message by '
        "`lifecycle checkpoint -F <file>` first; nothing changed",
        refused=True,
    )
    assert git(clone.origin, "rev-parse", "refs/heads/next") == before


def test_a_task_branch_on_origin_at_a_patch_head_lacks_stays_and_the_landing_goes_on(clone):
    """A wrong deletion would lose pushed work: the branch goes only with its own commit."""
    tree = clone.task("task-1")
    other = clone.tmp / "other"
    git(clone.tmp, "clone", "-q", str(clone.origin), str(other))
    git(other, "switch", "-q", "-c", "task-1")
    theirs = commit(other, "theirs")
    git(other, "push", "-q", "origin", "task-1")
    mine = commit(tree, "mine")
    assert land.land(tree, "next") == land.Landing(
        f"pushed {short(tree, mine)} to origin's next",
        branch=f"branch task-1 on origin is at {theirs[:8]}, a patch HEAD does not hold: left",
    )
    assert git(clone.origin, "rev-parse", "refs/heads/next") == mine
    assert git(clone.origin, "rev-parse", "refs/heads/task-1") == theirs


def test_a_task_branch_the_host_will_not_delete_stays_and_the_landing_stands(clone):
    """A host refusing a branch's deletion by a push refused the whole landing (#130)."""
    git(clone.origin, "config", "receive.denyDeletes", "true")
    tree = clone.task("task-1")
    mine = commit(tree, "mine")
    git(tree, "push", "-q", "origin", "task-1")
    assert land.land(tree, "next") == land.Landing(
        f"pushed {short(tree, mine)} to origin's next",
        branch="branch task-1 on origin: left, its deletion refused: [remote rejected] "
        "(deletion prohibited)",
    )
    assert git(clone.origin, "rev-parse", "refs/heads/next") == mine
    assert git(clone.origin, "rev-parse", "refs/heads/task-1") == mine


def test_a_task_branch_moved_between_the_read_and_the_deletion_stays_and_the_landing_stands(
    clone, monkeypatch
):
    """The lease holds the window the read leaves open: another session's checkpoint,
    pushed in it, is never deleted."""
    tree = clone.task("task-1")
    mine = commit(tree, "mine")
    git(tree, "push", "-q", "origin", "task-1")
    before = git(clone.origin, "rev-parse", "refs/heads/next")
    read = merge._on_origin

    def then_theirs(root, branch):
        there = read(root, branch)
        made = tidy._git(root, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "theirs")
        tidy._run(root, "push", "-q", "origin", f"{made}:refs/heads/{branch}")
        return there

    monkeypatch.setattr(merge, "_on_origin", then_theirs)
    landing = land.land(tree, "next")
    assert landing == land.Landing(
        f"pushed {short(tree, mine)} to origin's next",
        branch=f"branch task-1 on origin moved since it was read, at {mine[:8]}: another "
        "session's checkpoint, whose work the landing lacks: left",
    )
    assert git(clone.origin, "rev-parse", "refs/heads/next") == mine
    assert git(clone.origin, "rev-parse", "refs/heads/task-1") not in (before, mine)
