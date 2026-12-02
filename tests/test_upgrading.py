"""Each step in the kit's UPGRADING.md names the file it changes, so a repository's task
can make it (AGENTS.md § Releases)."""

from __future__ import annotations

import re

from lifecycle import KIT_ROOT

UPGRADING = KIT_ROOT / "UPGRADING.md"


def test_every_upgrade_step_names_the_file_it_changes():
    steps = [
        line
        for line in UPGRADING.read_text(encoding="utf-8").split("\n## ", 1)[1].splitlines()
        if line.startswith("- ")
    ]
    named = re.compile(r"`[^`\s]*[./][^`\s]*`")

    assert steps and [step for step in steps if not named.search(step)] == []
