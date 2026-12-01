"""The always-on context's budget: the check every repository's gate runs, and the kit's
own set held by the same function."""

from pathlib import Path

import pytest
from conftest import git
from lifecycle import cli, context
from lifecycle.config import ConfigError, load

ROOT = Path(__file__).resolve().parents[1]

#: What an agent carries on every kit task: the four task skills, the guide they and the
#: reviewer read, the reviewer, the kit's own contract, and every skill's and agent's
#: front matter. Here, not in .lifecycle.toml, until the installed kit reads [context] (#87).
KIT_FILES = (
    "AGENTS.md",
    "method/task_review.md",
    "agents/reviewer.md",
    "skills/clarify/SKILL.md",
    "skills/review/SKILL.md",
    "skills/handback/SKILL.md",
    "skills/complete/SKILL.md",
)
KIT_DESCRIPTIONS = ("skills/*/SKILL.md", "agents/*.md")
#: Raised only by the diff that grows the set past it, which the work round then asks about.
KIT_BUDGET = 103222


def test_the_kits_always_on_set_is_within_its_budget():
    report = context.measure(ROOT, KIT_FILES, KIT_DESCRIPTIONS, KIT_BUDGET)
    # The kit's [context] budget is KIT_BUDGET above, for now.
    assert not report.over, "\n".join(report.lines())


@pytest.fixture
def tree(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / "AGENTS.md").write_text("a" * 100, encoding="utf-8")
    rules = tmp_path / "rules"
    rules.mkdir()
    (rules / "one.md").write_text("b" * 20, encoding="utf-8")
    skill = tmp_path / "skills" / "x"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: x\n---\n" + "c" * 500, encoding="utf-8")
    git(tmp_path, "add", ".")
    return tmp_path


def settings(root, table):
    (root / ".lifecycle.toml").write_text(table, encoding="utf-8")


def run(monkeypatch, capsys, root):
    monkeypatch.chdir(root)
    code = cli.main(["context"])
    out = capsys.readouterr()
    return code, out.out, out.err


def test_files_count_whole_and_descriptions_their_front_matter(tree):
    report = context.measure(tree, ["AGENTS.md", "rules/"], ["skills/"], 200)
    assert [(item.path, item.size, item.whole) for item in report.items] == [
        ("AGENTS.md", 100, True),
        ("rules/one.md", 20, True),
        ("skills/x/SKILL.md", len("name: x"), False),
    ]


def test_a_file_both_name_counts_once_whole(tree):
    report = context.measure(tree, ["skills/"], ["skills/"], 1000)
    assert [(item.path, item.whole) for item in report.items] == [("skills/x/SKILL.md", True)]


def test_over_the_budget_exits_1_naming_the_total_budget_excess_and_each_file(
    tree, monkeypatch, capsys
):
    settings(tree, '[context]\nfiles = ["AGENTS.md", "rules/"]\nbudget = 110\n')
    code, out, _ = run(monkeypatch, capsys, tree)
    assert code == 1
    assert "100  AGENTS.md" in out and " 20  rules/one.md" in out
    assert "total: 120 characters, over the budget of 110 by 10" in out
    assert "raise [context] budget in the same diff" in out


def test_at_or_under_the_budget_exits_0_with_the_room_left(tree, monkeypatch, capsys):
    settings(tree, '[context]\nfiles = ["AGENTS.md", "rules/"]\nbudget = 120\n')
    code, out, _ = run(monkeypatch, capsys, tree)
    assert code == 0 and out.rstrip().endswith("total: 120 characters, budget 120: 0 to spare")


def test_no_table_exits_1_saying_what_to_add(tree, monkeypatch, capsys):
    settings(tree, '[branches]\nintegration = "main"\n')
    code, _, err = run(monkeypatch, capsys, tree)
    assert code == 1 and "no [context] in .lifecycle.toml: name files" in err


def test_no_budget_exits_1_printing_the_total_to_set(tree, monkeypatch, capsys):
    settings(tree, '[context]\nfiles = ["AGENTS.md"]\n')
    code, out, _ = run(monkeypatch, capsys, tree)
    assert code == 1 and "no budget: set [context] budget to 100" in out


def test_a_pathspec_matching_nothing_exits_1_naming_it(tree, monkeypatch, capsys):
    settings(tree, '[context]\nfiles = ["AGENTS.md", "CLAUDE.md"]\nbudget = 1000\n')
    code, _, err = run(monkeypatch, capsys, tree)
    assert code == 1 and "[context] files: 'CLAUDE.md' matches no file" in err


def test_a_description_file_with_no_front_matter_exits_1_naming_it(tree, monkeypatch, capsys):
    settings(tree, '[context]\nfiles = ["AGENTS.md"]\ndescriptions = ["rules/"]\nbudget = 1000\n')
    code, _, err = run(monkeypatch, capsys, tree)
    assert code == 1 and "[context] descriptions: rules/one.md has no front matter" in err


def test_an_untracked_new_file_counts_and_an_ignored_one_does_not(tree):
    (tree / "rules" / "two.md").write_text("d" * 7, encoding="utf-8")
    (tree / ".gitignore").write_text("rules/local.md\n", encoding="utf-8")
    (tree / "rules" / "local.md").write_text("e" * 9, encoding="utf-8")
    report = context.measure(tree, ["rules/"])
    assert [(item.path, item.size) for item in report.items] == [
        ("rules/one.md", 20),
        ("rules/two.md", 7),
    ]


def test_a_tracked_file_deleted_from_the_tree_is_left_out(tree):
    (tree / "rules" / "two.md").write_text("d" * 7, encoding="utf-8")
    git(tree, "add", ".")
    (tree / "rules" / "one.md").unlink()
    report = context.measure(tree, ["rules/"])
    assert [item.path for item in report.items] == ["rules/two.md"]
    (tree / "rules" / "two.md").unlink()
    with pytest.raises(context.ContextError, match="'rules/' matches no file"):
        context.measure(tree, ["rules/"])


def test_a_crlf_checkout_counts_as_lf(tree):
    (tree / "rules" / "one.md").write_bytes(b"line\r\nline\r\n")
    crlf = context.measure(tree, ["rules/"]).total
    (tree / "rules" / "one.md").write_bytes(b"line\nline\n")
    assert crlf == context.measure(tree, ["rules/"]).total == 10


@pytest.mark.parametrize(
    ("table", "message"),
    [
        ("[context]\nbudget = 10\n", "needs files"),
        ("[context]\nfiles = []\n", "names no file"),
        ('[context]\nfiles = ["a"]\nbudget = 1.5\n', "positive whole number"),
        ('[context]\nfiles = ["a"]\nbudget = true\n', "positive whole number"),
        ('[context]\nfiles = ["a"]\nsize = 3\n', "unknown key 'size'"),
    ],
)
def test_a_malformed_table_is_refused(tmp_path, table, message):
    settings(tmp_path, table)
    with pytest.raises(ConfigError, match=message):
        load(tmp_path)
