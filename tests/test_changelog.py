"""The kit's CHANGELOG held to the style its header states, and UPGRADING.md beside it.

Every release is read, not only the newest, since doctor shows released entries to every
repository; so is the ``## Unreleased`` section a task's entries wait in, since a release
dates it as it stands. ``lifecycle unreleased`` reads a release's head for entries that
would ship while still saying they wait, in any repository's spelling of the heading.
"""

from __future__ import annotations

import json
import os
import re
import stat

import pytest
from conftest import git
from lifecycle import KIT_ROOT, changelog, cli
from lifecycle.changelog import CAP

CHANGELOG = KIT_ROOT / "CHANGELOG.md"
UPGRADING = KIT_ROOT / "UPGRADING.md"
REPOSITORIES = "- Repositories: "


def releases(path) -> dict[str, list[str]]:
    """Each heading line of ``path`` with the lines below it, up to the next."""
    found: dict[str, list[str]] = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            current = line
            found[current] = []
        elif current is not None:
            found[current].append(line)
    return found


def dated(path) -> list[str]:
    """``path``'s headings with the unreleased section left out."""
    return [h for h in releases(path) if h != changelog.UNRELEASED]


def test_every_release_heading_is_dated():
    old = [h for h in dated(CHANGELOG) if not re.match(r"^## \[[\d.]+\] — \d{4}-", h)]

    assert old == []


def unreleased_misplaced(text: str) -> bool:
    """Whether ``## Unreleased`` sits anywhere but first among the headings, or twice."""
    headings = [line for line in text.splitlines() if line.startswith("## ")]
    count = headings.count(changelog.UNRELEASED)
    return count > 1 or (count == 1 and headings[0] != changelog.UNRELEASED)


@pytest.mark.parametrize("path", [CHANGELOG, UPGRADING], ids=["CHANGELOG", "UPGRADING"])
def test_unreleased_sits_first_and_once_or_nowhere(path):
    """A release renames the section as it stands, so one anywhere but first would ship
    entries in a release while still saying they wait."""
    assert not unreleased_misplaced(path.read_text(encoding="utf-8"))


def test_a_second_or_a_stranded_unreleased_is_named():
    release = "## [1.0.0] — 2026-11-23\n"
    unreleased = f"{changelog.UNRELEASED}\n"

    assert not unreleased_misplaced(unreleased + release)
    assert not unreleased_misplaced(release)
    assert unreleased_misplaced(unreleased + release + unreleased)
    assert unreleased_misplaced(release + unreleased)


def test_every_release_is_one_claim_per_entry_within_the_cap():
    found = [
        f"{h}: {v}" for h, body in releases(CHANGELOG).items() for v in changelog.violations(body)
    ]

    assert found == []


def test_a_release_with_repositories_entries_has_its_steps_in_upgrading():
    asking = {
        h
        for h, body in releases(CHANGELOG).items()
        if any(line.startswith(REPOSITORIES) for line in body)
    }

    assert asking and asking == set(releases(UPGRADING))


def test_every_upgrade_step_names_the_file_it_changes():
    steps = [
        line for body in releases(UPGRADING).values() for line in body if line.startswith("- ")
    ]
    named = re.compile(r"`[^`\s]*[./][^`\s]*`")

    assert steps and [step for step in steps if not named.search(step)] == []


def test_every_upgrade_step_sits_on_one_line():
    """The reader takes only ``- `` lines, so a step wrapped onto a second line reaches an
    upgrade cut off."""
    wrapped = [
        line
        for body in releases(UPGRADING).values()
        for line in body
        if line and not line.startswith("- ")
    ]

    assert wrapped == []


def test_a_replaced_spelling_owes_an_upgrading_step():
    """A repository's upgrade cannot learn a spelling the kit replaced: the installed kit's
    skills name only the new command, and its CHANGELOG line need not name the old. The kit
    task that replaces it knows the old one, so AGENTS.md sends that task to a step that
    finds it."""
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in (KIT_ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("| ")
    ]
    found = [row for row in rows if "replaced, renamed or removed" in row[0]]

    assert len(found) == 1, "AGENTS.md § Change → docs has no one row for a replaced spelling"
    change, update = found[0]
    for kind in ("a command", "a flag", "a setting key", "a path", "in place of another"):
        assert kind in change
    for duty in (
        "`UPGRADING.md`",
        "the files it changes",
        "the old spelling",
        "`git grep`",
        "`Repositories:`",
    ):
        assert duty in update


def test_an_entry_outside_every_group_is_named():
    assert changelog.violations(["", "- loose (#1)", "### Added", "- grouped (#2)"]) == [
        "in no group: loose (#1)"
    ]


def test_the_newest_release_is_the_plugins_version():
    manifest = json.loads((KIT_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    newest = dated(CHANGELOG)[0]

    assert changelog.release_of(newest) == manifest["version"]


def test_an_older_kits_heading_is_read_but_named():
    assert changelog.release_of("## v1.2.3") == "1.2.3"
    assert changelog.release_of("## [1.2.3] — 2026-11-21") == "1.2.3"
    assert changelog.release_of("## v1.2.3 — dated") is None


@pytest.mark.parametrize(
    ("entry", "reason"),
    [
        ("- " + "x" * (CAP + 1) + " (#1)", f"{CAP + 1} characters, over the cap of {CAP}"),
        ("- Replies are shorter; progress counts messages (#1)", "welded"),
        ("- Replies are shorter — progress counts messages (#1)", "welded"),
        ("- Replies are shorter - progress counts messages (#1)", "welded"),
    ],
)
def test_each_breach_of_the_style_is_named(entry, reason):
    (found,) = changelog.violations(["### Changed", entry])

    assert reason in found


def test_an_aside_between_two_dashes_is_one_claim():
    entry = "- A tier names routes — a model and its provider — instead of models (#656)"

    assert changelog.violations(["### Changed", entry]) == []


def test_the_cap_counts_the_claim_and_not_its_references():
    assert changelog.violations(["### Fixed", "- " + "x" * CAP + " (#1, #22)"]) == []
    assert changelog.violations(["### Added", "- " + "x" * CAP]) == []


def test_a_group_appears_once_and_only_the_four_are_used():
    section = ["### Added", "- a (#1)", "### Added", "- b (#2)", "### Security", "- c (#3)"]

    assert changelog.violations(section) == [
        "Added: a second block, where one per release collects them",
        "Security: not one of Added, Changed, Fixed, Removed",
    ]


def test_a_kit_issue_is_named_with_the_kits_repository():
    entry = "a fix (#9, #12), after #3, not `a/b#4` or x#5"

    assert (
        changelog.qualify(entry, "o/kit")
        == "a fix (o/kit#9, o/kit#12), after o/kit#3, not `a/b#4` or x#5"
    )


def test_sections_carry_each_entrys_group(tmp_path):
    path = tmp_path / "CHANGELOG.md"
    path.write_text(
        "## [1.3.0] — 2026-11-22\n\n### Added\n- new\n\n### Removed\n- gone\n\n"
        "## v1.2.0\n\n- loose\n\n### Fixed\n- fixed\n\n## [1.1.0] — 2026-11-20\n\n- older\n",
        encoding="utf-8",
    )
    assert changelog.sections(path, "1.0.0", "1.3.0") == [
        ("1.3.0", [("Added", "new"), ("Removed", "gone")]),
        ("1.2.0", [(None, "loose"), ("Fixed", "fixed")]),
        ("1.1.0", [(None, "older")]),
    ]


RELEASE = "## [1.0.0] — 2026-11-23\n\n### Added\n- shipped (#1)\n"


@pytest.mark.parametrize(
    ("text", "heading", "entries"),
    [
        ("## Unreleased\n\n### Added\n- late (#2)\n\n" + RELEASE, "## Unreleased", ["- late (#2)"]),
        ("## [Unreleased]\n- late (#2)\n" + RELEASE, "## [Unreleased]", ["- late (#2)"]),
        (
            "## [unreleased] - ReleaseDate\n* starred\n",
            "## [unreleased] - ReleaseDate",
            ["* starred"],
        ),
        (
            "## Unreleased changes\nA line of prose.\n",
            "## Unreleased changes",
            ["A line of prose."],
        ),
        (RELEASE + "## Unreleased\n- stranded (#3)\n", "## Unreleased", ["- stranded (#3)"]),
    ],
    ids=["kit", "keep-a-changelog", "words-after", "prose", "below-a-release"],
)
def test_an_entry_under_any_unreleased_heading_is_named(text, heading, entries):
    assert changelog.unreleased(text) == [(heading, entries)]


@pytest.mark.parametrize(
    "text",
    ["## [Unreleased]\n\n### Added\n\n" + RELEASE, RELEASE, "## Unreleasedness\n- x\n"],
    ids=["empty-heading", "no-heading", "another-word"],
)
def test_a_heading_with_no_entry_or_none_names_nothing(text):
    assert changelog.unreleased(text) == []


@pytest.fixture
def scratch(tmp_path, monkeypatch):
    """A repository on the kit with no commit, the command run from its root."""
    for key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(key, "t")
    for key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(key, "t@t")
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    (root / ".lifecycle.toml").write_text('[branches]\nintegration = "main"\n', encoding="utf-8")
    monkeypatch.chdir(root)
    return root


def commit(root, files):
    for name, text in files.items():
        if isinstance(text, bytes):
            (root / name).write_bytes(text)
        else:
            (root / name).write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "c")
    return git(root, "rev-parse", "HEAD")


def run(sha, capsys):
    code = cli.main(["unreleased", sha])
    out, err = capsys.readouterr()
    return code, out, err


def test_entries_at_the_commit_are_named_on_stderr_alone_the_verdict_last(scratch, capsys):
    """Lines split across two streams can arrive out of order where they are captured
    together, and the release stop reads the last line."""
    sha = commit(
        scratch,
        {
            "CHANGELOG.md": "## Unreleased\n\n### Fixed\n- Ответ — короче (#2)\n\n" + RELEASE,
            "UPGRADING.md": "## Unreleased\n\n- in `x.toml`, a step (#2)\n",
        },
    )

    code, out, err = run(sha, capsys)

    assert (code, out) == (1, "")
    assert err.splitlines() == [
        "CHANGELOG.md, ## Unreleased:",
        "  - Ответ — короче (#2)",
        "UPGRADING.md, ## Unreleased:",
        "  - in `x.toml`, a step (#2)",
        f"unreleased: 2 lines wait under an unreleased heading at {sha}: "
        "move them into the release's section",
    ]


def test_one_waiting_line_is_named_as_one(scratch, capsys):
    sha = commit(scratch, {"CHANGELOG.md": "## [Unreleased]\n- late (#2)\n" + RELEASE})

    assert run(sha, capsys)[2].splitlines()[-1] == (
        f"unreleased: 1 line waits under an unreleased heading at {sha}: "
        "move it into the release's section"
    )


@pytest.mark.parametrize(
    ("text", "entry"),
    [
        (b"## Unreleased\n- caf\xe9 (#2)\n", "  - caf\N{REPLACEMENT CHARACTER} (#2)"),
        ("\N{BYTE ORDER MARK}## Unreleased\n- late (#2)\n".encode(), "  - late (#2)"),
    ],
    ids=["not-utf-8", "byte-order-mark"],
)
def test_a_changelog_in_another_encoding_is_still_read_whole(scratch, capsys, text, entry):
    """Its headings are ASCII: a byte UTF-8 cannot decode is replaced, never a traceback,
    and a byte-order mark never hides the first heading."""
    sha = commit(scratch, {"CHANGELOG.md": text})

    code, out, err = run(sha, capsys)

    assert (code, out) == (1, "")
    assert entry in err.splitlines()


def test_a_release_under_an_empty_heading_is_clean_on_stdout_alone(scratch, capsys):
    sha = commit(scratch, {"CHANGELOG.md": "## [Unreleased]\n\n" + RELEASE})

    assert run(sha, capsys) == (0, f"unreleased: none at {sha} (read CHANGELOG.md)\n", "")


def test_the_commit_is_read_never_the_tree(scratch, capsys):
    waiting = commit(scratch, {"CHANGELOG.md": "## Unreleased\n- late (#2)\n" + RELEASE})
    clean = commit(scratch, {"CHANGELOG.md": RELEASE})
    (scratch / "CHANGELOG.md").write_text(
        "## Unreleased\n- uncommitted (#3)\n" + RELEASE, encoding="utf-8"
    )

    assert run(clean, capsys)[0] == 0
    code, _, err = run(waiting, capsys)
    assert code == 1 and "  - late (#2)" in err.splitlines()


def test_a_commit_with_neither_file_reads_nothing_and_says_so(scratch, capsys):
    sha = commit(scratch, {"f.txt": "x"})

    assert run(sha, capsys) == (
        0,
        f"unreleased: none at {sha} (no CHANGELOG.md or UPGRADING.md there, nothing read)\n",
        "",
    )


@pytest.mark.parametrize(
    ("missing", "failed"),
    [(":CHANGELOG.md", "cannot read"), ("^{tree}", "cannot list")],
    ids=["its-blob", "the-commits-tree"],
)
def test_a_file_the_commit_holds_that_cannot_be_read_is_unread_never_clean(
    scratch, capsys, missing, failed
):
    """``git show`` fails alike on a missing path and a missing object, and a failed
    ``ls-tree`` lists nothing, as for an absent file: either would pass as clean."""
    sha = commit(scratch, {"CHANGELOG.md": RELEASE})
    gone = git(scratch, "rev-parse", f"{sha}{missing}")
    loose = scratch / ".git" / "objects" / gone[:2] / gone[2:]
    os.chmod(loose, stat.S_IWRITE)
    loose.unlink()

    code, out, err = run(sha, capsys)

    assert (code, out) == (1, "")
    assert err.startswith(f"lifecycle: {failed} CHANGELOG.md at {sha}: ")


def test_a_name_that_is_no_commit_is_unread(scratch, capsys):
    commit(scratch, {"CHANGELOG.md": RELEASE})

    assert run("nope", capsys) == (
        1,
        "",
        "lifecycle: nope is not a commit in this repository\n",
    )


@pytest.mark.parametrize(
    ("path", "start", "end"),
    [
        ("skills/release/SKILL.md", "## Phase 2", "## Phase 3"),
        ("method/contributing_template.md", "## Releasing", "## Hotfixes"),
        ("AGENTS.md", "### Releasing", None),
    ],
)
def test_every_release_checklist_runs_lifecycle_unreleased_at_its_stop(path, start, end):
    """The stop before the ship is where a release's head is read: the kit's, a repository's
    own checklist, and the skill that runs either."""
    text = (KIT_ROOT / path).read_text(encoding="utf-8")
    section = text[text.index(start) : text.index(end) if end else None]

    assert re.search(r"lifecycle unreleased <(?:head|sha)>", section)
