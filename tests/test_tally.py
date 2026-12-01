"""A round's tally: every required finding gets one outcome, a defect two returns report counts
once, and disputes on evidence stay apart from disputes on scope. That the lines it writes are
the ones task_review.md shows as worked examples is tests/test_briefs.py's."""

import pytest
from lifecycle import cli, tally


def test_a_required_line_gives_its_ids_and_none_gives_none():
    assert tally.required("Required: 3 (P1, P2, P4)") == ("P1", "P2", "P4")
    assert tally.required("Required: none") == ()


@pytest.mark.parametrize(
    ("line", "why"),
    [
        ("Required: 3 (P1, P2)", "counts 3 but lists 2"),
        ("Required: 2 (P1, P1)", "lists an id twice"),
        ("Verdict: approve", "not a Required: line"),
    ],
)
def test_a_required_line_whose_count_or_ids_do_not_hold_is_refused(line, why):
    with pytest.raises(tally.TallyError, match=why):
        tally.required(line)


def test_the_plan_rounds_mark_counts_folded_and_each_dispute_by_its_kind():
    found = tally.plan_round(
        "Required: 4 (P1, P2, P3, P5)",
        ["P1=folded", "P2=D2:scope", "P3=folded", "P5=D1:evidence"],
        ["D3:evidence"],
    )
    assert tally.mark("2026-12-01", found, split=101, guard="off") == (
        "proposed, plan round 2026-12-01 (no guard): 4 required, 2 folded, "
        "D1 disputed on evidence, D2 disputed on scope; also D3 disputed on evidence; "
        "split off #101"
    )
    assert tally.mark("2026-12-01", tally.plan_round("Required: none", [])) == (
        "proposed, plan round 2026-12-01: nothing required"
    )


@pytest.mark.parametrize(
    ("outcomes", "why"),
    [
        (["P1=folded"], "no outcome for P2"),
        (["P1=folded", "P2=folded", "P9=folded"], "P9 is not among the required ids"),
        (["P1=folded", "P1=folded", "P2=folded"], "P1 is given two outcomes"),
        (["P1=fixed", "P2=folded"], "a plan round's outcome is folded or D<n>:<kind>"),
        (["P1=D1:evidence", "P2=D1:scope"], "D1 is given twice"),
    ],
)
def test_a_plan_round_whose_outcomes_do_not_cover_its_required_ids_is_refused(outcomes, why):
    with pytest.raises(tally.TallyError, match=why):
        tally.plan_round("Required: 2 (P1, P2)", outcomes)


@pytest.mark.parametrize(
    ("status", "reviewed"),
    [
        (
            "proposed, plan round 2026-12-01: 5 required, 5 folded",
            "the reviewer asked for 5 required changes: all are in the plan",
        ),
        (
            "proposed, plan round 2026-12-01 (pasted): 3 required, 1 folded, "
            "D1, D3 disputed on evidence; also D2 disputed on scope; split off #7",
            "the reviewer (pasted) asked for 3 required changes: 1 in the plan, "
            "D1, D3 disputed on evidence; also D2 disputed on scope; split off #7",
        ),
        (
            "proposed, plan round 2026-12-01 (no guard): nothing required",
            "the reviewer (read-only guard off) asked for no required change",
        ),
    ],
)
def test_the_clarify_briefs_reviewed_is_read_off_the_mark(status, reviewed):
    assert tally.clarify_reviewed(tally.read_mark(status)) == f"**Reviewed:** {reviewed}"


def test_a_mark_in_an_older_shape_is_not_read():
    assert tally.read_mark("proposed, plan round 2026-11-10: corrections, 3 findings") is None


def test_the_hand_back_counts_one_defect_two_returns_report_once():
    line = tally.handback_reviewed(
        ["base: Required: 2 (R1, R3)", "model-facing: Required: 1 (R1)"],
        ["base:R1=fixed", "base:R3=D1:evidence", "model-facing:R1=same:base:R1"],
        also=["D2:scope"],
        guards=["model-facing=off"],
    )
    assert line == (
        "**Reviewed:** the base and model-facing (read-only guard off) reviewers asked for "
        "2 required fixes: 1 made, D1 disputed on evidence; also D2 disputed on scope"
    )


def test_the_hand_back_names_a_second_pass_and_what_went_privately():
    line = tally.handback_reviewed(
        ["base: Required: 1 (R1)", "base: Required: 2 (R1, R2)"],
        ["base:R1=fixed", "base:R2=private:advisory GHSA-x"],
        private=["advisory GHSA-y"],
    )
    assert line == (
        "**Reviewed:** the base reviewer asked for 2 required fixes over a second pass: "
        "1 made, 1 reported privately (advisory GHSA-x); "
        "1 other finding reported privately (advisory GHSA-y)"
    )
    assert tally.handback_reviewed(
        ["base: Required: 1 (R1)", "base: Required: none"], ["base:R1=fixed"]
    ).endswith("asked for 1 required fix over a second pass: all made")
    with pytest.raises(tally.TallyError, match="a pass has no third"):
        tally.handback_reviewed(["base: Required: none"] * 3, [])
    assert tally.handback_reviewed(["base: Required: none"], []) == (
        "**Reviewed:** the base reviewer asked for no required fix"
    )
    assert tally.handback_reviewed(["base: Required: 1 (R1)"], ["base:R1=fixed"]).endswith(
        "asked for 1 required fix: all made"
    )


@pytest.mark.parametrize(
    ("outcomes", "why"),
    [
        (["base:R1=fixed"], "no outcome for base:R2"),
        (["base:R1=fixed", "base:R2=same:base:R9"], "names no required id"),
        (["base:R1=same:base:R2", "base:R2=same:base:R1"], "name the finding the outcome is on"),
        (["base:R1=fixed", "base:R2=folded"], "a work round's outcome is fixed"),
        (["base:R1=fixed", "base:R2=fixed", "x:R1=fixed"], "x:R1 is not among"),
    ],
)
def test_a_hand_back_whose_outcomes_do_not_cover_its_required_ids_is_refused(outcomes, why):
    with pytest.raises(tally.TallyError, match=why):
        tally.handback_reviewed(["base: Required: 2 (R1, R2)"], outcomes)


def test_lifecycle_tally_prints_the_line_or_names_what_is_missing(capsys):
    args = ["tally", "--return", "base: Required: 1 (R1)", "--outcome", "base:R1=D1:scope"]
    assert cli.main(args) == 0
    assert capsys.readouterr().out == (
        "**Reviewed:** the base reviewer asked for 1 required fix: D1 disputed on scope\n"
    )
    assert cli.main(["tally", "--return", "base: Required: 1 (R1)"]) == 1
    assert "no outcome for base:R1" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("guard", "why"), [("base", "is no guard"), ("base=gone", "is no guard"), ("x=off", "x is not")]
)
def test_a_guard_that_names_no_lens_or_no_way_is_refused(guard, why):
    with pytest.raises(tally.TallyError, match=why):
        tally.handback_reviewed(["base: Required: none"], [], guards=[guard])
