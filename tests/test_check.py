"""The brief check: a task brief, found anywhere in a message, held to the leads of its
template in task_review.md and to the brief rules a tool can read — each break named, and a
brief in today's shape passing."""

import pytest
from lifecycle import check, cli

CLARIFY = """**Plan [#7](https://github.com/o/r/issues/7)** · a cache for the feed · 1 decision

Today the feed reads the database each time. After this, it reads a cache.

**What we plan**
- You see: the feed opens faster.
- Under it: a cache in front of the query; 3 files

**Scenarios to check**
- WHEN the cache is cold THEN the feed reads the database once

**D1.** (the cache) Should the cache expire after an hour?
- A: An hour. Fresh enough.
- B: A day. Fewer reads.
- Recommended: A. The feed changes hourly.

**Taken alone** (veto by naming one)
- One key per user — the data says so.

**Reviewed:** the reviewer asked for 2 required changes: all are in the plan

**For you:** answer D1, then say "go"."""

HANDBACK = """**Hand-back [#7](https://github.com/o/r/issues/7)** · a cache for the feed · ready

The feed reads a cache before the database.

**What changed**
- You see: the feed opens faster.
- Under it: as planned
- Size: 3 files, +80 -4 lines

**Verified:** gate green · 2 tests fail without the change (a worktree of the base)

**Reviewed:** the base reviewer asked for 1 required fix: all made

**For you:** nothing to answer; say "lgtm" to land it."""


@pytest.mark.parametrize("text", [CLARIFY, HANDBACK])
def test_a_brief_in_todays_shape_passes(text):
    assert check.brief(text) == []


def test_a_message_with_no_brief_is_not_checked():
    assert check.brief("Done: the tests pass.\n\n**For you:** nothing.") is None


@pytest.mark.parametrize(
    ("broken", "problem"),
    [
        ("Here is the plan.\n\n" + CLARIFY, "text before the brief's first line"),
        (CLARIFY.replace("· 1 decision", "· a plan"), "the first line ends in no status"),
        (CLARIFY.replace("· 1 decision", "· ready"), "counts no decision(s), and the brief asks 1"),
        (CLARIFY.replace("expire after an hour?", "expire after an hour"), "question mark"),
        (CLARIFY.replace("- B: A day. Fewer reads.\n", ""), "D1 offers 1 option(s)"),
        (CLARIFY.replace("- Recommended: A.", "- Recommended: C."), "an option it does not offer"),
        (CLARIFY.replace("**D1.**", "**D2.**").replace("D1,", "D2,"), "not from D1 on"),
        (CLARIFY.replace("answer D1, then say", "say"), "*For you* names no D-row"),
        (CLARIFY.replace("all are in the plan", "R1 is in the plan"), "names a finding id: R1"),
        (CLARIFY.replace("**What we plan**", "## What we plan"), "holds a heading"),
        (CLARIFY.replace("- You see: the feed", "| a | b |\n- You see: the feed"), "a table"),
        (
            HANDBACK.replace("- Size:", "- Removed: nothing\n- Size:"),
            "`- Removed` has nothing in it",
        ),
        (CLARIFY.replace("\n\n**Scenarios", "\n**Scenarios"), "no blank line before"),
        (
            CLARIFY.replace("**Reviewed:** the reviewer asked", "**Spent:** $3\n\n**Reviewed:** x"),
            "a lead its template lacks: **Spent:**",
        ),
    ],
)
def test_each_break_of_a_briefs_shape_is_named(broken, problem):
    found = check.brief(broken)
    assert found and any(problem in line for line in found), found


ASKED = {
    "Clarify": CLARIFY.replace('answer D1, then say "go".', 'answer D1, then start with "go"?'),
    "Hand-back": HANDBACK.replace(
        'nothing to answer; say "lgtm" to land it.', 'nothing to answer. Land it with "lgtm"?'
    ),
}


@pytest.mark.parametrize(
    ("text", "source"), zip(ASKED.values(), (CLARIFY, HANDBACK), strict=True), ids=list(ASKED)
)
def test_a_for_you_that_asks_its_go_ahead_as_the_question_passes(text, source):
    assert text != source and text.endswith('"?')
    assert check.brief(text) == []


def test_a_lone_question_after_for_you_is_named_with_its_fix_and_other_text_without():
    (asked,) = check.brief(CLARIFY + '\n\nStart implementing: "go"?')
    assert asked.startswith("*For you* is not the last block")
    assert asked.endswith("put *For you*'s go-ahead as that question, and drop the line after it")
    for after in ("\n\nThanks.", "\n\nOne more thing.\n\nReady?", "\n\nReady?\nOr not?"):
        (other,) = check.brief(CLARIFY + after)
        assert other.startswith("*For you* is not the last block") and "go-ahead" not in other


def test_a_lead_out_of_its_templates_order_is_named_once_and_for_you_apart():
    swapped = CLARIFY.replace(
        "**Taken alone** (veto by naming one)\n- One key per user — the data says so.\n\n", ""
    ).replace(
        "**What we plan**", "**Taken alone** (veto by naming one)\n- x — y.\n\n**What we plan**"
    )
    assert check.brief(swapped) == [
        "**What we plan** stands out of its template's order",
        "**Scenarios to check** stands out of its template's order",
        "**D1.** stands out of its template's order",
    ]


def test_an_indented_paragraph_after_a_blank_line_stays_in_its_bullet():
    nested = CLARIFY.replace(
        "- You see: the feed opens faster.", "- You see: the feed opens faster.\n\n  It also"
    )
    assert check.brief(nested) == []


def test_lifecycle_check_reads_a_file_or_says_it_holds_no_brief(tmp_path, capsys):
    (tmp_path / "ok.md").write_text(CLARIFY, encoding="utf-8")
    (tmp_path / "late.md").write_text(CLARIFY + "\n\nReady?", encoding="utf-8")
    (tmp_path / "none.md").write_text("no brief here", encoding="utf-8")
    assert cli.main(["check", str(tmp_path / "ok.md")]) == 0
    assert capsys.readouterr().out == "the brief keeps its shape\n"
    assert cli.main(["check", str(tmp_path / "late.md")]) == 1
    assert "*For you* is not the last block" in capsys.readouterr().out
    assert cli.main(["check", str(tmp_path / "none.md")]) == 1
    assert "no task brief" in capsys.readouterr().err


@pytest.mark.parametrize("line", ["**Plan:** read the config · edit the parser", "**Planned** · x"])
def test_a_bold_plan_line_that_is_no_briefs_first_is_not_checked(line):
    assert check.brief(f"{line}\n\nDone.") is None


def test_a_percentile_or_a_two_digit_name_is_no_finding_id():
    assert check.brief(CLARIFY.replace("opens faster.", "opens faster, P95 under 200 ms.")) == []


def test_lifecycle_check_reads_a_bom_file_and_refuses_one_it_cannot_read(tmp_path, capsys):
    (tmp_path / "bom.md").write_bytes(b"\xef\xbb\xbf" + CLARIFY.encode("utf-8"))
    assert cli.main(["check", str(tmp_path / "bom.md")]) == 0
    capsys.readouterr()
    assert cli.main(["check", str(tmp_path / "gone.md")]) == 1
    assert "gone.md cannot be read" in capsys.readouterr().err
