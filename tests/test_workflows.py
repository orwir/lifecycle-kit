"""The kit's workflows that write to a repository, their scripts run on a scratch origin.
`release.yml` moves `main`, which only goes forward and which every repository on the kit
updates from: it ships the reviewed commit and nothing else. `branches.yml` deletes branches:
only those whose every commit has landed."""

import json
import os
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest
from conftest import git

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def scripts(workflow):
    """Each of its steps' `run` block, in order."""
    text = (WORKFLOWS / workflow).read_text(encoding="utf-8")
    blocks = re.findall(r"^ +run: \|\n((?: {10}.*\n|\n)+)", text, re.M)
    return [textwrap.dedent(block) for block in blocks]


@pytest.mark.skipif(os.name == "nt", reason="the workflow runs on Linux, by its own bash")
@pytest.mark.skipif(shutil.which("jq") is None, reason="the workflow reads the version by jq")
def test_only_the_reviewed_commit_moves_main_and_makes_its_tag(clone_of, tmp_path):
    clone = clone_of()
    tree = clone.primary

    def made(name, version, changelog):
        (tree / ".claude-plugin").mkdir(exist_ok=True)
        (tree / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}))
        (tree / "CHANGELOG.md").write_text(changelog)
        (tree / "work.txt").write_text(name)
        git(tree, "add", "-A")
        git(tree, "commit", "-q", "-m", name)
        return git(tree, "rev-parse", "HEAD")

    last = made("the last release", "1.0.0", "## [1.0.0]\n")
    git(tree, "tag", "v1.0.0")
    git(tree, "push", "-q", "origin", "HEAD:main", "HEAD:next", "v1.0.0")
    unbumped = made("a task, its changelog line forgotten", "1.0.0", "## [1.0.0]\n")
    reviewed = made("the release commit", "1.1.0", "## [1.1.0]\n")
    later = made("a task landed since", "1.1.0", "## Unreleased\n\n## [1.1.0]\n")
    git(tree, "push", "-q", "origin", "HEAD:next")
    git(tree, "switch", "-q", "-c", "task", reviewed)
    unlanded = made("a task's branch", "1.2.0", "## [1.2.0]\n")
    git(tree, "push", "-q", "origin", "task")
    git(tree, "switch", "-q", "-c", "hotfix/a", last)
    behind = made("a hotfix main has passed", "1.0.1", "## [1.0.1]\n")
    git(tree, "push", "-q", "origin", "hotfix/a")

    checkout = tmp_path / "checkout"
    git(tmp_path, "clone", "-q", "-b", "main", str(clone.origin), str(checkout))

    def ship(commit):
        """The job on ``commit``: whether every step passed, and origin's `main` and tags."""
        steps = scripts("release.yml")
        assert len(steps) == 2
        passed = all(
            subprocess.run(
                ["bash", "-e", "-c", step],
                cwd=checkout,
                env={**os.environ, "COMMIT": commit},
                capture_output=True,
            ).returncode
            == 0
            for step in steps
        )
        refs = git(
            clone.origin,
            "for-each-ref",
            "--format=%(refname:short) %(objectname)",
            "refs/heads/main",
            "refs/tags",
        )
        return passed, dict(line.split() for line in refs.splitlines())

    before = {"main": last, "v1.0.0": last}
    for wrong in ("next", reviewed[:12], unlanded, later, unbumped):
        assert ship(wrong) == (False, before), wrong
    after = {"main": reviewed, "v1.0.0": last, "v1.1.0": reviewed}
    assert ship(reviewed) == (True, after)
    assert ship(reviewed) == (True, after)
    assert ship(behind) == (False, after)


@pytest.mark.skipif(os.name == "nt", reason="the workflow runs on Linux, by its own bash")
def test_only_a_branch_whose_every_commit_landed_is_deleted(clone_of, tmp_path):
    clone = clone_of()
    tree = clone.primary

    def branch(name, commits=0):
        git(tree, "switch", "-q", "-C", name, "origin/next")
        for n in range(commits):
            git(tree, "commit", "-q", "--allow-empty", "-m", f"{name} {n}")
        git(tree, "push", "-q", "-f", "origin", name)

    kept = ("feat/2-ahead", "staging", "trunk/default", "fix/3-moved")
    for name in ("feat/1-landed", "fix/a/b", *kept):
        branch(name, commits=name == "feat/2-ahead")
    checkout = tmp_path / "checkout"
    git(tmp_path, "clone", "-q", "-b", "next", str(clone.origin), str(checkout))
    branch("fix/3-moved", commits=1)  # another session's checkpoint, since the run's read

    def run(onto):
        (step,) = scripts("branches.yml")
        env = {**os.environ, "ONTO": onto, "DEFAULT": "trunk/default"}
        done = subprocess.run(
            ["bash", "-e", "-c", step], cwd=checkout, env=env, capture_output=True, text=True
        )
        listed = git(clone.origin, "for-each-ref", "--format=%(refname:short)", "refs/heads")
        return done, set(listed.split())

    before = {"next", "feat/1-landed", "fix/a/b", *kept}
    unread, left = run("absent")
    assert unread.returncode != 0 and before <= left
    done, after = run("next")
    assert done.returncode == 0, done.stderr
    assert left - after == {"feat/1-landed", "fix/a/b"}
    assert "::warning::fix/3-moved: left" in done.stdout
