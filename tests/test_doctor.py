import subprocess

import pytest
from conftest import commit
from lifecycle import doctor
from lifecycle.config import load


def test_a_clean_repository_says_nothing(repo):
    assert doctor.check(repo, installed="9.9.9") == []


def test_what_the_kit_no_longer_reads_is_named_with_its_step(repo):
    """A repository not yet moved onto 1.0 still runs, and is told what to delete."""
    (repo.root / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\n\n[context]\nfiles = ["AGENTS.md"]\n\n'
        '[gate]\ncommands = ["lifecycle context"]\ntargeted = "pytest {tests}"\n',
        encoding="utf-8",
    )
    (repo.root / ".lifecycle.lock").write_text("{}\n", encoding="utf-8")
    (finding,) = doctor.check(load(repo.root), installed="9.9.9")
    assert (finding.level, finding.fix) == (doctor.NOTE, None)
    assert finding.details == ("[context]", "[gate] targeted", ".lifecycle.lock")
    assert "UPGRADING.md" in finding.message


def test_a_lock_alone_is_named(repo):
    (repo.root / ".lifecycle.lock").write_text("{}\n", encoding="utf-8")
    (finding,) = doctor.check(repo, installed="9.9.9")
    assert finding.details == (".lifecycle.lock",)


def test_the_kits_own_repository_notes_nothing_when_current(kit_checkout):
    assert doctor.check(kit_checkout, installed="9.9.9") == []


def git(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


def kit_clone(config, monkeypatch, integration="main"):
    """``config``'s kit checkout as a clone: one commit, on ``integration``, which is also
    the release ``origin/HEAD`` serves; the config reloaded with that integration branch."""
    for key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(key, "t")
    for key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(key, "t@t")
    root = config.root
    (root / ".lifecycle.toml").write_text(
        f'[branches]\nintegration = "{integration}"\n', encoding="utf-8"
    )
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "release 9.9.9")
    git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(root, "update-ref", f"refs/remotes/origin/{integration}", "HEAD")
    git(root, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    return load(root)


def land(config, branch, message="a task"):
    """One more commit on ``origin/<branch>``, made off the side so HEAD stays put."""
    root = config.root
    tree = subprocess.run(
        ["git", "-C", str(root), "write-tree"], check=True, capture_output=True, text=True
    ).stdout.strip()
    parent = f"refs/remotes/origin/{branch}"
    commit = subprocess.run(
        ["git", "-C", str(root), "commit-tree", tree, "-p", parent, "-m", message],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    git(root, "update-ref", parent, commit)


def test_a_method_folder_without_the_kits_manifest_is_any_repository(kit_checkout, monkeypatch):
    kit = kit_clone(kit_checkout, monkeypatch)
    assert [f.fix for f in doctor.check(kit, installed="9.9.8")] == [doctor.UPDATE_KIT]
    manifest = kit.root / ".claude-plugin" / "plugin.json"
    for body in ('{"name": "another-plugin"}', "{not json", "[]"):
        manifest.write_text(body, encoding="utf-8")
        assert doctor.check(kit, installed="9.9.8") == []
    manifest.unlink()
    assert doctor.check(kit, installed="9.9.8") == []


def test_the_kit_notes_an_installed_kit_older_than_the_served_release(kit_checkout, monkeypatch):
    kit = kit_clone(kit_checkout, monkeypatch)
    (finding,) = doctor.check(kit, installed="9.9.8")
    assert (finding.level, finding.fix) == (doctor.NOTE, doctor.UPDATE_KIT)
    assert "latest release is 9.9.9" in finding.message and "9.9.8" in finding.message
    assert "the rounds run on 9.9.8's skills until it is updated" in finding.message
    assert doctor.check(kit, installed="9.9.9") == []


def test_an_unshipped_bump_or_a_local_tag_is_not_the_served_release(kit_checkout, monkeypatch):
    kit = kit_clone(kit_checkout, monkeypatch, integration="next")
    manifest = kit.root / ".claude-plugin" / "plugin.json"
    manifest.write_text('{"name": "lifecycle", "version": "10.0.0"}\n', encoding="utf-8")
    git(kit.root, "commit", "-q", "-am", "chore(release): v10.0.0")
    git(kit.root, "update-ref", "refs/remotes/origin/next", "HEAD")
    git(kit.root, "tag", "v10.0.0")
    assert doctor.check(kit, installed="9.9.9") == []


def test_the_kit_notes_nothing_with_no_origin_head(kit_checkout, monkeypatch):
    kit = kit_clone(kit_checkout, monkeypatch)
    git(kit.root, "symbolic-ref", "--delete", "refs/remotes/origin/HEAD")
    assert doctor.check(kit, installed="9.9.8") == []


def test_the_kit_notes_a_fresh_branch_behind_its_integration_branch(kit_checkout, monkeypatch):
    kit = kit_clone(kit_checkout, monkeypatch, integration="next")
    assert doctor.check(kit, installed="9.9.9") == []
    land(kit, "next")
    land(kit, "next")
    (finding,) = doctor.check(kit, installed="9.9.9")
    assert (finding.level, finding.fix) == (doctor.NOTE, doctor.REBASE)
    assert "2 commit(s) behind origin/next" in finding.message
    assert "`git rebase origin/next`" in finding.message and "AGENTS.md again" in finding.message


def test_a_branch_with_a_commit_of_its_own_is_not_noted(kit_checkout, monkeypatch):
    kit = kit_clone(kit_checkout, monkeypatch, integration="next")
    land(kit, "next")
    (kit.root / "work.txt").write_text("a task under way\n", encoding="utf-8")
    git(kit.root, "add", "work.txt")
    git(kit.root, "commit", "-q", "-m", "wip")
    assert doctor.check(kit, installed="9.9.9") == []


def test_a_tree_holding_a_tasks_edits_is_not_noted(kit_checkout, monkeypatch):
    """A task's edits stay uncommitted until Complete, and git refuses a rebase over them:
    the task started on the integration branch, and its push rebases."""
    kit = kit_clone(kit_checkout, monkeypatch, integration="next")
    land(kit, "next")
    (kit.root / "method" / "task.md").write_text("# edited\n", encoding="utf-8")
    assert doctor.check(kit, installed="9.9.9") == []
    git(kit.root, "checkout", "--", "method/task.md")
    (kit.root / "new.md").write_text("a new file\n", encoding="utf-8")
    assert doctor.check(kit, installed="9.9.9") == []


def test_a_hotfix_branch_is_not_sent_to_the_integration_branch(kit_checkout, monkeypatch):
    """A hotfix is cut from the last release to ship without what has landed since."""
    kit = kit_clone(kit_checkout, monkeypatch, integration="next")
    land(kit, "next")
    git(kit.root, "switch", "-q", "-c", "hotfix/urgent")
    assert doctor.check(kit, installed="9.9.9") == []


KIT_FILES = {
    "method/task.md": "# Task, canonical\n",
    ".claude-plugin/plugin.json": '{"name": "lifecycle", "version": "9.9.9"}\n',
}


def tidy_notes(root):
    return [f for f in doctor.check(load(root), installed="9.9.9") if f.fix == doctor.TIDY]


@pytest.mark.parametrize("files", [KIT_FILES, None], ids=["kit", "repository"])
def test_a_primary_checkout_behind_origin_is_noted_from_a_linked_worktree(clone_of, files):
    """A push from a worktree moves the remote-tracking branch every checkout shares,
    and leaves the primary checkout's own branch behind it."""
    clone = clone_of(files)
    tree = clone.task("task-1")
    assert tidy_notes(tree) == []
    clone.land(tree)
    (finding,) = tidy_notes(tree)
    assert finding.level == doctor.NOTE
    assert finding.message.startswith(
        f"the primary checkout ({clone.primary.as_posix()}) has next 1 commit(s) behind "
        "origin/next: `lifecycle tidy` fast-forwards it;"
    )
    assert "a session there reads its older AGENTS.md" in finding.message


def test_a_repositorys_primary_checkout_notes_itself(clone_of):
    clone = clone_of()
    clone.land(clone.task("task-1"))
    (finding,) = tidy_notes(clone.primary)
    assert "1 commit(s) behind origin/next" in finding.message


def test_the_kits_primary_checkout_gets_one_note_beside_its_rebase_note(clone_of):
    clone = clone_of(KIT_FILES)
    clone.land(clone.task("task-1"))
    fixes = [f.fix for f in doctor.check(load(clone.primary), installed="9.9.9")]
    assert fixes == [doctor.REBASE]


@pytest.mark.parametrize("state", ["level", "diverged", "no-origin"])
def test_a_primary_checkout_that_cannot_fast_forward_is_not_noted(clone_of, state):
    clone = clone_of()
    tree = clone.task("task-1")
    if state != "level":
        clone.land(tree)
    if state == "diverged":
        commit(clone.primary, "own")
    if state == "no-origin":
        git(clone.primary, "update-ref", "-d", "refs/remotes/origin/next")
    assert tidy_notes(tree) == [] and tidy_notes(clone.primary) == []
