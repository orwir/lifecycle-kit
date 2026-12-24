"""The kit's own release workflow moves `main`, which only goes forward and which every
repository on the kit updates from: its scripts, run on a scratch origin, ship the reviewed
commit and nothing else."""

import json
import os
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest
from conftest import git

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"


def scripts():
    """Each step's `run` block, in order."""
    blocks = re.findall(
        r"^ +run: \|\n((?: {10}.*\n|\n)+)", WORKFLOW.read_text(encoding="utf-8"), re.M
    )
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
        steps = scripts()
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
