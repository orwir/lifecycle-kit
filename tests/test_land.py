"""`lifecycle land` lands a task: a push of its commit, then a leased push deleting the
task's branch on origin only where all that branch holds has landed, a deletion refused
leaving the landing standing; or nothing changed, and the line saying why."""

import pytest
from conftest import commit, git
from lifecycle import checkpoint, land, merge, tidy


def short(cwd, ref):
    return git(cwd, "rev-parse", "--short", ref)


def test_a_head_with_no_commit_has_nothing_to_land(clone):
    tree = clone.task("task-1")
    git(tree, "switch", "-q", "--orphan", "empty")
    assert land.land(tree, "next") == land.Landing(
        "no commit at HEAD: nothing to land", refused=True
    )


@pytest.mark.parametrize("above", [False, True], ids=["at-head", "below-head"])
def test_a_checkpoint_never_given_the_landings_message_does_not_land(clone, above):
    """Its placeholder message would stay on the integration branch for good."""
    tree = clone.task("task-1")
    (tree / "work.txt").write_text("mine", encoding="utf-8")
    git(tree, "add", "work.txt")
    assert not checkpoint.checkpoint(tree, "next").refused
    if above:
        commit(tree, "by hand")
    before = git(clone.origin, "rev-parse", "refs/heads/next")
    assert land.land(tree, "next") == land.Landing(
        'a commit to land is a checkpoint, "wip: checkpoint": `lifecycle checkpoint -F <file>` '
        "keeps the work as one commit with the landing's message; nothing changed",
        refused=True,
    )
    assert git(clone.origin, "rev-parse", "refs/heads/next") == before


def test_an_integration_branch_nowhere_refuses_and_makes_none_on_origin(clone):
    """The default name, `main`, in a repository on another branch: a push would create it."""
    tree = clone.task("task-1")
    commit(tree, "mine")
    assert land.land(tree, "main") == land.Landing(
        "no branch main here, or on origin as last fetched: name the integration branch in "
        ".lifecycle.toml, or `git fetch origin`, then land again; nothing changed",
        refused=True,
    )
    assert git(clone.origin, "branch", "--list", "main") == ""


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
        branch=f"branch task-1 on origin is at {theirs[:8]}, with a commit whose patch HEAD "
        "does not hold: left",
    )
    assert git(clone.origin, "rev-parse", "refs/heads/next") == mine
    assert git(clone.origin, "rev-parse", "refs/heads/task-1") == theirs


def test_a_task_branch_with_another_commit_under_the_landed_one_stays(clone):
    """The tip's patch has landed, and another session's commit below it has not."""
    tree = clone.task("task-1")
    commit(tree, "theirs")
    tip = commit(tree, "mine")
    git(tree, "push", "-q", "origin", "task-1")
    git(tree, "reset", "-q", "--hard", "origin/next")
    git(tree, "cherry-pick", tip)
    landing = land.land(tree, "next")
    assert not landing.refused and landing.branch.endswith("does not hold: left")
    assert git(clone.origin, "rev-parse", "refs/heads/task-1") == tip


def test_a_task_branch_holding_a_merge_stays_though_both_its_sides_landed(clone):
    """A rebase drops the merge with what it changed itself, and each side lands by patch."""
    tree = clone.task("task-1")
    commit(tree, "mine")
    git(tree, "switch", "-q", "-c", "side", "origin/next")
    commit(tree, "side")
    git(tree, "switch", "-q", "task-1")
    git(tree, "merge", "-q", "--no-ff", "--no-commit", "side")
    merged = commit(tree, "only-in-the-merge")
    git(tree, "push", "-q", "origin", "task-1")
    clone.land(clone.task("task-2"))
    git(tree, "fetch", "-q", "origin")
    git(tree, "rebase", "-q", "origin/next")
    landing = land.land(tree, "next")
    assert not landing.refused and "with a commit whose patch HEAD does not hold" in landing.branch
    assert git(clone.origin, "rev-parse", "refs/heads/task-1") == merged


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
