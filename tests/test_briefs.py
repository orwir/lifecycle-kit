"""The two briefs in task_review.md, the Clarify brief and the hand-back brief, share a shape:
the status on the first line, *For you* as the last block, no bullet kept only to say
`nothing`, no term of the method the maintainer cannot act on, and one *Taken alone* block —
a row per choice taken alone, per issue filed, per gap no issue could be filed for, and per
`Watch:` line, a risk nothing has met yet that the maintainer files by naming it. A copy that
loses or reorders a row, or puts a line that carries no news back, is caught here.

Every other stop that waits on the maintainer keeps the rules every brief keeps: a
comprehensive review's brief at each stop, which numbers its decisions and its questions apart
and waits only for what reads an open answer; the upgrade's stop before it writes, and the
one line its hand-back gives the steps that did not apply; and an idea agent's hand-back,
which says where the idea stands and what waits on its person."""

import re
from pathlib import Path

import pytest
from lifecycle import check, tally

ROOT = Path(__file__).resolve().parents[1]
TASK_REVIEW = ROOT / "method" / "task_review.md"
MACHINERY = ROOT / "method" / "review_machinery.md"
UPGRADE = ROOT / "skills" / "upgrade" / "SKILL.md"
HANDBACK = ROOT / "skills" / "handback" / "SKILL.md"
CLARIFY = ROOT / "skills" / "clarify" / "SKILL.md"
GAUNTLET = ROOT / "method" / "idea_gauntlet.md"
LEAD = "**Taken alone** (veto by naming one)"
ROWS = ("- <what> — <why>.", "- Filed [", "- Not filed: <", "- Watch: <")
STATUS = "· <<n> decision(s) | ready"
TERMS = ("no shape", "(no guard)", "micro-task")
WATCH = "Watch: <the risk: what breaks, and how it shows> — "


def section(text, name):
    """The text under a `## <name>` heading, to the next one."""
    return text.split(f"\n## {name}\n", 1)[1].split("\n## ", 1)[0]


def template(text, name):
    """The first fenced block under a `## <name>` heading."""
    return section(text, name).split("```\n", 2)[1]


def blocks(block):
    """A brief's blocks, as the blank lines between them part them."""
    return [part for part in block.strip().split("\n\n") if part.strip()]


def rows(block, lead):
    """The rows of a brief's block, from its lead to the next blank line."""
    lines = block.splitlines()
    if lead not in lines:
        return []
    found = []
    for line in lines[lines.index(lead) + 1 :]:
        if not line.strip():
            break
        found.append(line)
    return found


def taken_alone(block):
    """The rows of a brief's *Taken alone* block."""
    return rows(block, LEAD)


def problems(found):
    """What keeps a *Taken alone* block from the rows both briefs share, in their order."""
    if len(found) != len(ROWS):
        return [f"{len(found)} rows, not {len(ROWS)}"]
    return [
        f"row {i + 1} does not open `{lead}`"
        for i, (row, lead) in enumerate(zip(found, ROWS, strict=True))
        if not row.startswith(lead)
    ]


def shape_problems(block, status=STATUS):
    """What keeps a brief's template from the shape every brief shares: the status on its
    first line, *For you* last, no bullet that offers `nothing`, no term of the method."""
    parts = blocks(block)
    found = []
    if status not in parts[0].splitlines()[0]:
        found.append("the first line carries no status")
    if not parts[-1].startswith("**For you:**"):
        found.append("*For you* is not the last block")
    found += [
        f"`{line.split(':')[0]}` offers nothing"
        for line in block.splitlines()
        if line.startswith("- ") and re.search(r"\|\s*nothing>", line)
    ]
    return found + [f"prints `{term}`" for term in TERMS if term in block]


def brief(name):
    return template(TASK_REVIEW.read_text(encoding="utf-8"), name)


@pytest.mark.parametrize("name", ["Clarify brief", "Hand-back brief"])
def test_each_brief_carries_the_same_taken_alone_rows_a_watch_line_among_them(name):
    assert problems(taken_alone(brief(name))) == []


def test_a_brief_that_lost_its_watch_row_or_reordered_its_rows_is_caught():
    lost = f"{LEAD}\n- <what> — <why>.\n- Filed [x]\n- Not filed: <x>\n\n**Reviewed:** x\n"
    assert problems(taken_alone(lost)) == ["3 rows, not 4"]
    swapped = f"{LEAD}\n- <what> — <why>.\n- Filed [x]\n- Watch: <x>\n- Not filed: <x>\n"
    assert problems(taken_alone(swapped)) == [
        "row 3 does not open `- Not filed: <`",
        "row 4 does not open `- Watch: <`",
    ]


@pytest.mark.parametrize("name", ["Clarify brief", "Hand-back brief"])
def test_each_brief_opens_with_its_status_ends_with_for_you_and_carries_no_empty_line(name):
    assert shape_problems(brief(name)) == []


def test_a_brief_with_its_ask_up_top_an_empty_bullet_or_a_method_term_is_caught():
    old = (
        "**Plan [#1](u)** · x\n\n<goal>\n\n**For you:** say go.\n\n**What we plan**\n"
        "- You see: <what | nothing>\n- Under it: <how>\n\n**Reviewed:** skipped, no shape\n"
    )
    assert shape_problems(old) == [
        "the first line carries no status",
        "*For you* is not the last block",
        "`- You see` offers nothing",
        "prints `no shape`",
    ]


def test_the_clarify_brief_says_today_against_after_and_the_plans_file_count():
    assert rows(brief("Clarify brief"), "**What we plan**")[1].endswith("; <n> file(s)")
    assert blocks(brief("Clarify brief"))[1] == (
        "Today <what is so now>. After this, <what will be so>."
    )


def test_every_tracked_plan_waits_for_go_after_its_round():
    clarify = brief("Clarify brief")
    assert clarify.splitlines()[0].endswith("· <<n> decision(s) | ready>")
    assert "skipped" not in clarify and "going ahead" not in clarify
    choices = blocks(clarify)[-1].removeprefix("**For you:** <").split(" | ")
    assert len(choices) == 2 and all('say "go"' in choice for choice in choices)
    text = TASK_REVIEW.read_text(encoding="utf-8")
    section = text.split("## When it runs\n", 1)[1].split("\n## ", 1)[0]
    table = "\n".join(line for line in section.splitlines() if line.startswith("|"))
    rows = [row.strip("| ").split(" | ") for row in table.splitlines()[2:]]
    tracked = [row for row in rows if row[0].startswith("tracked")]
    assert tracked and not any("skipped" in row[1] for row in tracked)
    assert any(row[0].startswith("untracked micro-task") for row in rows)
    assert any(row[0] == "untracked" for row in rows)


def test_the_hand_back_says_what_changed_its_size_and_a_landing_risk():
    changed = rows(brief("Hand-back brief"), "**What changed**")
    assert [row.split(":")[0] for row in changed] == [
        "- You see",
        "- Under it",
        "- Removed",
        "- Size",
        "- Risk",
    ]
    assert changed[1].startswith("- Under it: <as planned | the departures from the accepted plan")
    assert changed[4] == ("- Risk: <what landing does that a revert does not undo>; undo: <how>")


def test_a_green_gate_says_only_how_many_tests_fail_without_the_change():
    verified = next(
        line for line in brief("Hand-back brief").splitlines() if line.startswith("**Verified:**")
    )
    assert verified.startswith("**Verified:** gate green · <<n> test(s) fail without the change")
    assert not re.search(r"passed|coverage|lint", verified)


@pytest.mark.parametrize("name", ["Clarify brief", "Hand-back brief"])
def test_a_watch_row_names_the_risk_as_the_plans_watch_line_does(name):
    assert taken_alone(brief(name))[3].startswith(f"- {WATCH}")
    rules = section(TASK_REVIEW.read_text(encoding="utf-8"), "Developer rules")
    assert f"`{WATCH}<its trigger>`" in rules


def reviewed_example(name):
    """The *Reviewed* example a brief's template shows: the line after `prints it:`."""
    found = re.search(r"\*\*Reviewed:\*\* <as `lifecycle [^`]+` prints it: ([^>]+)>", brief(name))
    assert found, f"the {name} shows no *Reviewed* example"
    return f"**Reviewed:** {found.group(1)}"


def test_the_mark_and_both_reviewed_lines_shown_are_what_the_tools_print():
    """The round's mark and both *Reviewed* lines are worked examples of one round, so neither
    drifts from the grammar `lifecycle` holds for them."""
    rules = section(TASK_REVIEW.read_text(encoding="utf-8"), "The plan round")
    mark = re.search(r"`(proposed, plan round [^`]+)`", rules).group(1)
    found = tally.plan_round(
        "Required: 3 (P1, P2, P3)", ["P1=folded", "P2=folded", "P3=D1:evidence"], ["D2:scope"]
    )
    assert mark == tally.mark("2026-12-01", found)
    assert reviewed_example("Clarify brief") == tally.clarify_reviewed(tally.read_mark(mark))
    assert reviewed_example("Hand-back brief") == tally.handback_reviewed(
        ["base: Required: 2 (R1, R2)", "model-facing: Required: 2 (R1, R2)"],
        ["base:R1=fixed", "base:R2=D1:evidence", "model-facing:R1=fixed",
         "model-facing:R2=same:base:R1"],
        also=["D2:scope"],
    )  # fmt: skip


@pytest.mark.parametrize("name", ["Clarify brief", "Hand-back brief"])
def test_the_brief_check_reads_the_leads_each_template_shows_in_its_order(name):
    shown = [
        re.match(r"\*\*([^*]+?)\*\*", part).group(1).rstrip(":.")
        for part in blocks(brief(name))[1:]
        if part.startswith("**")
    ]
    shown = ["D" if re.fullmatch(r"D\d+", lead) else lead for lead in dict.fromkeys(shown)]
    assert check.leads(name) == list(dict.fromkeys(shown))


def test_no_word_count_caps_a_brief_and_two_questions_shape_it():
    rules = section(TASK_REVIEW.read_text(encoding="utf-8"), "Brief rules")
    assert not re.search(r"\b\d+ words\b", rules)
    assert "can the maintainer tell from the brief alone what the change is about" in rules
    assert "make an informed decision?" in rules
    assert "something that decision needs and the maintainer does not already know?" in rules


def test_a_question_the_message_ends_on_is_for_yous_go_ahead_where_each_brief_is_written():
    rules = section(TASK_REVIEW.read_text(encoding="utf-8"), "Brief rules")
    (rule,) = [line for line in rules.splitlines() if line.startswith("- ***For you* is the last")]
    assert all(part in rule for part in ("must end on a question", "last sentence", "go-ahead"))
    for skill in (HANDBACK, CLARIFY, UPGRADE):
        text = skill.read_text(encoding="utf-8").lower()
        assert "must end on a question, that question is *for you*'s go-ahead" in text, skill


REVIEW_STATUS = (
    "· <<n> decision(s)[, <m> question(s)] | <m> question(s) | nothing to answer>, "
    "<waiting | going on | closed>"
)
STOPS = "<Phase 0 | Wave <k> | Paused at Phase <n> | Close-out>"


def subsection(text, name):
    """The text under a `### <name>` heading, to the next heading of any level."""
    return re.split(r"\n#{2,3} ", text.split(f"\n### {name}\n", 1)[1], maxsplit=1)[0]


def review_stop():
    return subsection(MACHINERY.read_text(encoding="utf-8"), "The brief at each stop")


def review_brief():
    return review_stop().split("```\n", 2)[1]


def ask_problems(block):
    """What keeps a review's brief from asking what the maintainer must answer: each
    question names what waits on it, *For you* names the questions beside the decisions,
    and *Next* names the agents, the time box and what is held back."""
    lines = block.splitlines()
    found = []
    if not any(line.startswith("**Q") and "Waits on it:" in line for line in lines):
        found.append("no question names what waits on it")
    if "the Q-rows" not in blocks(block)[-1]:
        found.append("*For you* names no question")
    nxt = next((line for line in lines if line.startswith("**Next:**")), "")
    for part in ("agents", "about <time>", "held until"):
        if part not in nxt:
            found.append(f"*Next* names no `{part}`")
    return found


def test_a_reviews_brief_opens_with_its_status_ends_with_for_you_and_carries_no_empty_line():
    assert shape_problems(review_brief(), REVIEW_STATUS) == []
    assert STOPS in blocks(review_brief())[0].splitlines()[0]


def test_a_reviews_brief_names_its_questions_what_waits_on_them_and_the_next_wave():
    assert ask_problems(review_brief()) == []


def test_a_reviews_brief_has_a_form_for_each_stop_and_shows_phase_0_nothing_unchecked():
    brief = review_brief()
    nxt = next(line for line in brief.splitlines() if line.startswith("**Next:**"))
    assert 'once you say "proceed"' in nxt
    assert "nothing waits on them" in blocks(brief)[-1]
    assert "each answer is recorded on the parent issue" in blocks(brief)[-1]
    rules = review_stop().split("```\n", 2)[2]
    assert "Phase 0's brief has no *Found* and no count" in rules
    assert "its number written beside it" in rules
    assert "the fixes a wave asks to land now" in rules
    assert "A phase that reads what a fix changes waits for that fix" in rules
    machinery = MACHINERY.read_text(encoding="utf-8")
    assert "the lead asks the maintainer in Phase 0's brief" in machinery


def test_a_review_brief_that_asks_only_its_decisions_is_caught():
    old = (
        "**IA review [#1](u)** · Wave 2 · 2 decisions\n\n**D1.** x?\n- A: x\n\n"
        "**Facts I need**\n1. Is Stripe configured?\n\n**Next:** wave 3\n\n"
        "**For you:** answer D1 and D2, then say proceed.\n"
    )
    assert ask_problems(old) == [
        "no question names what waits on it",
        "*For you* names no question",
        "*Next* names no `agents`",
        "*Next* names no `about <time>`",
        "*Next* names no `held until`",
    ]


def test_a_review_waits_only_for_what_reads_an_open_answer_and_drops_no_question():
    rules = review_stop().split("```\n", 2)[2]
    leads = re.findall(r"^- \*\*([^*]+?)\*\*", rules, re.M)
    assert leads[:5] == [
        "When it waits.",
        "Numbered across the review.",
        '"proceed"',
        "A Q-row",
        "At close-out",
    ]
    assert "each phase of the next wave that reads none launches" in rules
    assert "rides to every later brief under the number it was first asked with" in rules
    assert '"all recommended" included' in rules
    assert "*Questions for the maintainer*" in rules
    text = MACHINERY.read_text(encoding="utf-8")
    assert "\n## Questions for the maintainer\n" in text.split("## Surface tags")[0]


def test_every_brief_keeps_the_shared_rules_and_a_task_its_own():
    rules = section(TASK_REVIEW.read_text(encoding="utf-8"), "Brief rules")
    shared, own = rules.split("A task's two briefs keep these too:", 1)
    assert "`review_machinery.md` § The brief at each stop" in shared
    assert "the kit's upgrade skill" in shared
    for lead in ("Chat markdown", "Readable alone", "*For you* is the last block", "The go-ahead"):
        assert f"\n- **{lead}" in shared, lead
    for lead in ("The status and the goal", "*Taken alone*", "*Reviewed*"):
        assert f"\n- **{lead}" in own, lead
    assert "task_review.md` § Brief rules' rules for every brief" in review_stop()
    assert "the rules every brief keeps (`task_review.md` § Brief rules)" in UPGRADE.read_text(
        encoding="utf-8"
    )


def upgrade_stop():
    return UPGRADE.read_text(encoding="utf-8").split("**The stop before writing.**", 1)[1]


def test_the_upgrade_stops_before_writing_in_a_brief():
    stop = upgrade_stop()
    assert "`**Upgrade <old> → <new>** · stopped before writing · <n> decision(s)`" in stop
    for row in ("a D-row per outside-tree step", "per kept guide", "per copied file"):
        assert row in stop, row
    assert "differences are each said in plain words in its D-row" in stop
    assert stop.strip().splitlines()[-1].startswith("- *For you* last")
    assert '"go" its go-ahead' in stop and "so the commit body records it" in stop
    steps = UPGRADE.read_text(encoding="utf-8").split("**The stop before writing.**", 1)[0]
    assert steps.count("the stop before writing") == 3
    assert "A declined one stops the upgrade with nothing written" in steps
    assert "`lifecycle upgrade --dry-run` runs before either: it writes nothing" in steps


def test_an_upgrades_steps_that_did_not_apply_share_one_row():
    upgrade = UPGRADE.read_text(encoding="utf-8")
    assert "*Under it* names each template ported and each step made" in upgrade
    assert "one row naming the steps that did not apply here" in upgrade
    assert "where the round is skipped, beside its name in that row" in upgrade
    rules = section(TASK_REVIEW.read_text(encoding="utf-8"), "Brief rules")
    assert "save an upgrade's steps that did not apply, which share one row" in rules
    # The handback skill renders *Taken alone* by those rules, and keeps no copy.
    handback = " ".join(HANDBACK.read_text("utf-8").split())
    assert "**Taken alone,** by § Brief rules" in handback


def test_a_brief_rendered_again_asks_no_answered_d_row():
    """The handback skill prints no § The work round, so it states step 5's rule itself."""
    handback = " ".join(HANDBACK.read_text("utf-8").split())
    assert "none the maintainer already answered at this hand-back" in handback
    assert "a made answer or veto showing only in *What changed*" in handback


def test_an_idea_agent_says_where_the_idea_stands_and_what_waits_on_you():
    rules = GAUNTLET.read_text(encoding="utf-8").split("## The rules", 1)[1].split("\n## ")[0]
    rule10 = " ".join(re.split(r"^\d+\. ", rules, flags=re.M)[10].split())
    for part in (
        "opens with where the idea stands",
        "its phase",
        "whether the work is saved",
        "what is still running, or that nothing is",
        "It ends with *For you*",
        "or that nothing waits on you",
    ):
        assert part in rule10, part
