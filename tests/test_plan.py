"""`lifecycle plan`: each operation changes only the issue's plan, through one write that holds
an accepted plan to its lines, and a failed write is read back before it is reported."""

import argparse
import json
import re
import subprocess
from pathlib import Path

import pytest
from lifecycle import cli, plan

ROOT = Path(__file__).resolve().parents[1]

HEAD = """## Goal

Make it so.

## Root cause

**Hypothesis:** the cache keeps a stale key

## Context

Why now."""

PLAN = """## Plan

**Status:** {status}

### Behaviour

- WHEN a thing THEN another

### Technical details

- [ ] `[STEP]` gather the evidence
- [ ] `[NEW]` `src/cache.py` — the cache
- [ ] `[MODIFY]` `src/cache_test.py` — its test

### Decisions

- **D1.** (the cache) Keep it? (A) yes · (B) no — recommended A: simpler
- **D2.** (none) Name it? (A) cache · (B) store — recommended B
- Taken: one key per user — the data says so
- Watch: the cache grows unbounded — a node past 1 GB

### Verification

- a test per line

### Departures

none"""

MARKED = "proposed, plan round 2026-12-01: 2 required, 2 folded"


def body(status=MARKED, head=HEAD, plan_text=PLAN):
    return f"{head}\n\n{plan_text.format(status=status)}"


class Issues:
    """GitHub's issues as ``gh`` sees them, for the tests."""

    def __init__(self, bodies, fail_edit=None, land_anyway=False):
        self.bodies = dict(bodies)
        self.edits = 0
        self.fail_edit = fail_edit
        self.land_anyway = land_anyway
        self.titles = {"12": "The cache grows", "7": "Elsewhere"}
        self.closed = set()

    def __call__(self, *args, cwd, timeout=None):
        if args[:2] == ("issue", "edit"):
            sent = Path(args[4]).read_bytes().decode("utf-8")
            if self.fail_edit:
                if self.land_anyway:
                    self.bodies[args[2]] = sent
                raise plan.PlanError(self.fail_edit)
            self.edits += 1
            self.bodies[args[2]] = sent
            return ""
        number, fields = args[2], args[-1]
        if fields == "body":
            return json.dumps({"body": self.bodies[number]})
        if fields == "title":
            return json.dumps({"title": self.titles[number]})
        reason = "NOT_PLANNED" if number in self.closed else None
        return json.dumps({"state": "CLOSED" if reason else "OPEN", "stateReason": reason})


@pytest.fixture
def issues(tmp_path, monkeypatch):
    (tmp_path / ".lifecycle.toml").write_text('[branches]\nintegration = "main"\n', "utf-8")
    monkeypatch.chdir(tmp_path)
    found = Issues({"5": body()})
    monkeypatch.setattr(plan, "gh", found)
    monkeypatch.setattr(plan, "today", lambda: "2026-12-02")
    return found


def run(capsys, *args):
    code = cli.main(["plan", "5", *args])
    out = capsys.readouterr()
    return code, out.out, out.err


def plan_of(issues):
    return issues.bodies["5"].split("## Plan", 1)[1]


def test_write_replaces_the_plan_section_and_keeps_everything_above_it(issues, capsys, tmp_path):
    issues.bodies["5"] = HEAD + "\n\n## Plan\n\n**Status:** proposed | accepted YYYY-MM-DD\n"
    (tmp_path / "plan.md").write_text("### Behaviour\n\n- WHEN x THEN y\n", "utf-8")
    code, out, _ = run(capsys, "write", "plan.md")
    assert code == 0 and "write, written" in out
    assert issues.bodies["5"].startswith(HEAD + "\n\n## Plan\n\n**Status:** proposed\n")
    assert issues.bodies["5"].endswith("- WHEN x THEN y")


def test_write_keeps_the_status_the_issue_holds_whatever_the_file_says(issues, capsys, tmp_path):
    (tmp_path / "plan.md").write_text(PLAN.format(status="accepted 2030-01-01"), "utf-8")
    assert run(capsys, "write", "plan.md")[0] == 0
    assert f"**Status:** {MARKED}" in issues.bodies["5"]


def test_write_with_the_rounds_flags_writes_the_mark_in_the_same_edit(issues, capsys, tmp_path):
    issues.bodies["5"] = body(status="proposed")
    (tmp_path / "plan.md").write_text(PLAN.format(status="proposed"), "utf-8")
    code, _, _ = run(
        capsys, "write", "plan.md", "--required", "Required: 2 (P1, P2)",
        "--outcome", "P1=folded", "--outcome", "P2=D3:scope", "--guard", "off",
    )  # fmt: skip
    assert code == 0 and issues.edits == 1
    assert (
        "**Status:** proposed, plan round 2026-12-02 (no guard): 2 required, 1 folded, "
        "D3 disputed on scope\n" in issues.bodies["5"]
    )


def test_a_round_whose_outcomes_leave_a_required_id_bare_writes_nothing(issues, capsys, tmp_path):
    (tmp_path / "plan.md").write_text(PLAN.format(status="proposed"), "utf-8")
    code, _, err = run(capsys, "write", "plan.md", "--required", "Required: 2 (P1, P2)")
    assert code == 1 and "no outcome for P1, P2" in err and issues.edits == 0


def test_write_body_writes_the_whole_body_before_acceptance_only(issues, capsys, tmp_path):
    new_head = HEAD.replace("**Hypothesis:** the cache keeps a stale key", "**Hypothesis:** x")
    (tmp_path / "body.md").write_text(body(status="proposed", head=new_head), "utf-8")
    assert run(capsys, "write", "body.md", "--body")[0] == 0
    assert "**Hypothesis:** x" in issues.bodies["5"]
    assert f"**Status:** {MARKED}" in issues.bodies["5"]
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    code, _, err = run(capsys, "write", "body.md", "--body")
    assert code == 1 and "write its section, not the whole body" in err


def test_show_prints_the_state_and_the_clarify_briefs_reviewed(issues, capsys):
    code, out, _ = run(capsys)
    assert code == 0
    assert "**Reviewed:** the reviewer asked for 2 required changes: all are in the plan" in out
    assert "boxes: 0 ticked, 3 open" in out and "open decisions: 2" in out
    issues.bodies["5"] = body(status="proposed, plan round 2026-11-01: corrections, 4 findings")
    assert "mark could not be read" in run(capsys)[1]


@pytest.mark.parametrize(
    "status",
    [
        "proposed, plan round 2026-11-01: corrections, 4 findings",
        "proposed, plan round 2026-11-22: 2 required, 1 folded, D1 disputed",
    ],
    ids=["before 0.14.0", "0.14.0, a dispute with no kind"],
)
def test_an_unreadable_mark_is_shown_with_how_to_read_each_older_shape(issues, capsys, status):
    """The rule for reading an older mark lives in the line that meets one, not in the text
    every task reads."""
    issues.bodies["5"] = body(status=status)
    line = next(line for line in run(capsys)[1].splitlines() if "could not be read" in line)
    assert "before 0.14.0" in line and "the folded and the disputed together" in line
    assert "a split verdict names the issue split off" in line
    assert "names no kind is rendered as it stands" in line


def test_answer_then_accept_picks_the_rest_at_go_and_dates_the_plan(issues, capsys):
    assert run(capsys, "answer", "D2", "A", "the", "shorter", "word")[0] == 0
    assert run(capsys, "accept")[0] == 0
    text = plan_of(issues)
    assert "**Status:** accepted 2026-12-02" in text
    assert "(B) no — picked A at go: simpler" in text
    assert "(B) store — picked A: the shorter word" in text


def test_answer_names_an_option_the_row_has_and_waits_for_acceptance(issues, capsys):
    assert "D1 has no option (C)" in run(capsys, "answer", "D1", "C", "x")[2]
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    assert "an answer now is a departure" in run(capsys, "answer", "D1", "B", "x")[2]


def test_accept_refuses_a_plan_whose_round_has_not_run(issues, capsys):
    issues.bodies["5"] = body(status="proposed")
    code, _, err = run(capsys, "accept")
    assert code == 1 and "the plan round has not run" in err and issues.edits == 0


def test_tick_ticks_each_named_box_and_names_one_ticked_already(issues, capsys):
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    assert run(capsys, "tick", "src/cache.py")[0] == 0
    code, out, _ = run(capsys, "tick", "src/cache.py", "gather")
    assert code == 0 and "ticked already: - [x] `[NEW]` `src/cache.py`" in out
    assert plan_of(issues).count("- [x]") == 2


@pytest.mark.parametrize(("words", "why"), [("nothing", "no box names"), ("cache", "names 2")])
def test_tick_refuses_words_that_name_no_box_or_several(issues, capsys, words, why):
    code, _, err = run(capsys, "tick", words)
    assert code == 1 and why in err and issues.edits == 0


def test_add_appends_to_its_section_and_the_sections_none_gives_way(issues, capsys):
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    assert run(capsys, "add", "departure", "Technical details: one file more — the test")[0] == 0
    assert run(capsys, "add", "taken-after-go", "kept the name — shorter")[0] == 0
    text = plan_of(issues)
    assert text.endswith("### Departures\n\n- Technical details: one file more — the test")
    assert "- Watch: the cache grows unbounded — a node past 1 GB\n- Taken after go: kept" in text


@pytest.mark.parametrize(
    ("status", "kind", "why"),
    [
        ("accepted 2026-12-01", "taken", "a choice now is taken-after-go"),
        (MARKED, "taken-after-go", "use taken"),
        (MARKED, "departure", "a change to the plan itself"),
    ],
)
def test_add_refuses_a_lead_that_does_not_fit_the_plans_status(issues, capsys, status, kind, why):
    issues.bodies["5"] = body(status=status)
    code, _, err = run(capsys, "add", kind, "x")
    assert code == 1 and why in err


def test_add_puts_a_missing_section_at_its_template_place(issues, capsys):
    without = PLAN.replace("### Departures\n\nnone", "").rstrip()
    issues.bodies["5"] = body(status="accepted 2026-12-01", plan_text=without)
    assert run(capsys, "add", "departure", "x — y")[0] == 0
    assert plan_of(issues).endswith("- a test per line\n\n### Departures\n\n- x — y")


def test_a_not_filed_entry_keeps_its_body_below_it_until_filed(issues, capsys, tmp_path):
    (tmp_path / "gap.md").write_text("What the guide says.\n\nThe gap.\n", "utf-8")
    assert run(capsys, "add", "not-filed", "A gap — offline", "--body-file", "gap.md")[0] == 0
    assert "- Not filed: A gap — offline\n  What the guide says.\n\n  The gap." in plan_of(issues)


def test_filed_replaces_a_watch_line_and_a_not_filed_entry_with_its_body(issues, capsys, tmp_path):
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    (tmp_path / "gap.md").write_text("Line one.\nLine two.\n", "utf-8")
    assert run(capsys, "add", "not-filed", "A gap — offline", "--body-file", "gap.md")[0] == 0
    assert run(capsys, "filed", "#12", "grows unbounded")[0] == 0
    assert run(capsys, "filed", "owner/kit#7", "A gap")[0] == 0
    text = plan_of(issues)
    assert "- Watch, named: #12 The cache grows\n" in text
    assert text.endswith("- Filed: owner/kit#7 Elsewhere\n\n### Verification\n\n- a test per line"
                         "\n\n### Departures\n\nnone")  # fmt: skip
    assert "Line one." not in text


def test_confirm_turns_the_root_causes_hypothesis_into_its_finding(issues, capsys):
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    assert run(capsys, "confirm", "the key outlives its user")[0] == 0
    assert "**Confirmed 2026-12-02:** the key outlives its user" in issues.bodies["5"]
    assert "no **Hypothesis:** lead" in run(capsys, "confirm", "again")[2]


def test_an_accepted_plan_written_whole_may_add_and_tick_but_never_reword(issues, capsys, tmp_path):
    accepted = PLAN.format(status="accepted 2026-12-01")
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    grown = accepted.replace("- [ ] `[STEP]`", "- [x] `[STEP]`") + "\n- added — why"
    (tmp_path / "plan.md").write_text(grown, "utf-8")
    assert run(capsys, "write", "plan.md")[0] == 0
    reworded = grown.replace("one key per user", "a key per user")
    (tmp_path / "plan.md").write_text(reworded, "utf-8")
    code, _, err = run(capsys, "write", "plan.md")
    assert code == 1 and "rewords or drops its line: - Taken: one key per user" in err


def test_an_accepted_status_line_stands(issues, capsys, tmp_path):
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    (tmp_path / "plan.md").write_text(PLAN.format(status="proposed"), "utf-8")
    code, _, err = run(
        capsys, "write", "plan.md", "--required", "Required: none"
    )  # the round's flags would set a mark in place of the acceptance
    assert code == 1 and "its status stands" in err and issues.edits == 0


def test_a_filed_line_is_rewritten_only_once_its_issue_is_closed_as_not_planned(
    issues, capsys, tmp_path
):
    filed = PLAN.replace("- Watch: the cache grows unbounded — a node past 1 GB",
                         "- Watch, named: #12 The cache grows")  # fmt: skip
    issues.bodies["5"] = body(status="accepted 2026-12-01", plan_text=filed)
    back = filed.format(status="accepted 2026-12-01").replace(
        "- Watch, named: #12 The cache grows", "- Watch: the cache grows — a node past 1 GB"
    )
    (tmp_path / "plan.md").write_text(back, "utf-8")
    assert run(capsys, "write", "plan.md")[0] == 1
    issues.closed.add("12")
    assert run(capsys, "write", "plan.md")[0] == 0


def test_a_crlf_body_is_matched_and_written_back_with_its_endings(issues, capsys):
    issues.bodies["5"] = body(status="accepted 2026-12-01").replace("\n", "\r\n")
    assert run(capsys, "tick", "gather")[0] == 0
    sent = issues.bodies["5"]
    assert "- [x] `[STEP]` gather the evidence\r\n" in sent and "\n" not in sent.replace("\r\n", "")


def test_a_failed_edit_is_read_back_and_reported_by_what_landed(issues, capsys):
    issues.fail_edit = "HTTP 502"
    code, _, err = run(capsys, "tick", "gather")
    assert code == 1 and "nothing written: HTTP 502" in err
    issues.land_anyway = True
    code, out, _ = run(capsys, "tick", "src/cache.py")
    assert code == 0 and "the body reads as sent" in out


@pytest.mark.parametrize(
    "args", [("accept",), ("add", "taken", "x"), ("filed", "#12", "x"), ("tick", "step")]
)
def test_an_issue_with_only_the_templates_slot_has_no_plan_to_change(issues, capsys, args):
    issues.bodies["5"] = HEAD + "\n\n## Plan\n\n**Status:** proposed | accepted YYYY-MM-DD\n"
    code, _, err = run(capsys, *args)
    assert code == 1 and "no plan to change" in err and "write <file>` writes one" in err
    assert "no plan to change" in run(capsys)[2]


def test_tick_on_an_issue_from_before_the_plan_round_ticks_the_tickets_box(issues, capsys):
    issues.bodies["5"] = "## Technical details\n\n- [ ] `src/a.py` — a\n- [ ] `src/b.py` — b"
    assert run(capsys, "tick", "src/b.py")[0] == 0
    assert issues.bodies["5"].endswith("- [ ] `src/a.py` — a\n- [x] `src/b.py` — b")


def test_filing_a_not_filed_entry_takes_its_whole_body_on_an_accepted_plan(
    issues, capsys, tmp_path
):
    issues.bodies["5"] = body(status="accepted 2026-12-01")
    (tmp_path / "gap.md").write_text("Says.\n\nMet.\n\nThe gap.\n", "utf-8")
    assert run(capsys, "add", "not-filed", "A gap — offline", "--body-file", "gap.md")[0] == 0
    assert run(capsys, "filed", "#12", "A gap")[0] == 0
    text = plan_of(issues)
    assert "- Filed: #12 The cache grows\n\n### Verification" in text
    assert "Met." not in text and "The gap." not in text


def test_one_filing_gives_way_to_one_watch_line_and_no_other(issues, capsys, tmp_path):
    two = PLAN.replace(
        "- Watch: the cache", "- Watch: the log fills — a full disk\n- Watch: the cache"
    )
    issues.bodies["5"] = body(status="accepted 2026-12-01", plan_text=two)
    accepted = two.format(status="accepted 2026-12-01")
    both = accepted.replace(
        "- Watch: the log fills — a full disk", "- Watch, named: #12 x"
    ).replace("the cache grows unbounded", "the cache grows")
    (tmp_path / "plan.md").write_text(both, "utf-8")
    code, _, err = run(capsys, "write", "plan.md")
    assert code == 1 and "drops its line: - Watch: the cache grows unbounded" in err
    assert "lifecycle plan 5 add departure" in err


@pytest.mark.parametrize("status", [MARKED, "accepted 2026-12-01"])
def test_a_whole_body_written_as_the_plan_section_is_refused(issues, capsys, tmp_path, status):
    issues.bodies["5"] = body(status=status)
    (tmp_path / "body.md").write_text(body(status=status), "utf-8")
    code, _, err = run(capsys, "write", "body.md")
    assert code == 1 and "'## Goal' beside the plan" in err and "write --body" in err
    assert issues.edits == 0


@pytest.mark.parametrize(
    ("args", "why"),
    [
        (("filed", "#12", "nothing like it"), "no Watch: line or Not filed: entry names"),
        (("filed", "#12", "— "), "names 2 lines: name one"),
        (("filed", "12", "grows"), "is no issue reference"),
        (("answer", "D9", "A", "x"), "the plan has no D9"),
        (("answer", "first", "A", "x"), "is no D-row"),
        (("write", "missing.md"), "missing.md cannot be read"),
        (("write", "body.md", "--body"), "the file holds no ## Plan with a status line"),
        (("write", "utf16.md"), "utf16.md is not UTF-8 text"),
        (("write", "plan.md", "--outcome", "P1=folded"), "the round's flags need --required"),
    ],
)
def test_each_refusal_names_what_it_lacks(issues, capsys, tmp_path, args, why):
    (tmp_path / "body.md").write_text(HEAD, "utf-8")
    (tmp_path / "utf16.md").write_bytes("## Plan".encode("utf-16"))
    (tmp_path / "plan.md").write_text(PLAN.format(status="proposed"), "utf-8")
    two_watches = PLAN.replace("- Watch: the cache", "- Watch: the log — x\n- Watch: the cache")
    issues.bodies["5"] = body(plan_text=two_watches)
    code, _, err = run(capsys, *args)
    assert code == 1 and why in err and issues.edits == 0


def test_the_state_prints_as_json(issues, capsys):
    code, out, _ = run(capsys, "--json")
    state = json.loads(out)
    assert code == 0 and state["status"] == MARKED and len(state["open_boxes"]) == 3
    assert state["reviewed"].startswith("**Reviewed:** the reviewer asked for 2")


def test_a_plan_heading_inside_a_fence_is_not_the_plan():
    fenced = "## Context\n\n```\n## Plan\n\n**Status:** accepted 2026-01-01\n```\n"
    assert plan.parse(fenced) is None
    assert plan.parse(fenced + "\n" + PLAN.format(status=MARKED)).status == MARKED


def test_a_read_with_no_answer_fails_with_nothing_written(tmp_path, monkeypatch, capsys):
    (tmp_path / ".lifecycle.toml").write_text('[branches]\nintegration = "main"\n', "utf-8")
    monkeypatch.chdir(tmp_path)
    calls = []

    def silent(command, **kwargs):
        calls.append(command)
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(plan.subprocess, "run", silent)
    code, _, err = run(capsys, "tick", "x")
    assert code == 1 and f"gave no answer in {plan.CALL_SECONDS} s" in err
    assert all("edit" not in command for command in calls)


def _subcommands(parser):
    found = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
    return found[0].choices if found else {}


def _flags(*parsers):
    return {flag for p in parsers for action in p._actions for flag in action.option_strings}


def test_every_plan_and_tally_call_a_skill_names_is_one_the_parser_takes():
    """A renamed operation, kind or flag fails here, not in every round's agent: each span on
    a skill's line that names `lifecycle plan` or `lifecycle tally`, whether it opens with the
    command, an operation (`add watch`) or a flag, and each that opens with the command or
    an operation on the line before one."""
    commands = _subcommands(cli.parser())
    operations = _subcommands(commands["plan"])
    every = _flags(commands["plan"], commands["tally"], *operations.values()) | {"--help"}
    named = re.compile(r"`lifecycle (?:plan|tally)\b")
    checked = 0
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        for at, line in enumerate(lines):
            here = bool(named.search(line))
            if not here and not named.search(" ".join(lines[at + 1 : at + 2])):
                continue
            for span in re.findall(r"`([^`]+)`", line):
                words = span.split()
                where = f"{path.parent.name}: `{span}`"
                if words[:2] == ["lifecycle", "tally"]:
                    flags = _flags(commands["tally"])
                elif words[:2] == ["lifecycle", "plan"] or words[0] in operations:
                    op = words[3:4] if words[0] == "lifecycle" else words[:1]
                    op = [w for w in op if not w.startswith(("<", "-"))]
                    flags = _flags(commands["plan"])
                    if op:
                        assert op[0] in operations, where
                        flags |= _flags(operations[op[0]])
                        rest = words[words.index(op[0]) + 1 :]
                        if op[0] == "add" and rest and not rest[0].startswith(("<", "-")):
                            assert rest[0] in plan.KINDS, where
                elif words[0].startswith("--") and here:
                    flags = every
                else:
                    continue
                checked += 1
                given = {w.split("=")[0] for w in words if w.startswith("--")}
                assert given <= flags | {"--help"}, f"{where} names {given - flags}"
    assert checked >= 20
