import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
METHOD = ROOT / "method"
AGENTS = METHOD / "agents_template.md"
BUG = METHOD / "issue_template_bug.md"
TASK = METHOD / "issue_template_task.md"
TEMPLATES = (BUG, TASK)
TASK_REVIEW = METHOD / "task_review.md"
SKILLS = ROOT / "skills"
TOKEN = re.compile(r"\{\{([^{}]+?)\}\}")


def named(text):
    """The tokens a repository fills by name: not a choice (`a | b`) or an example (`e.g., …`)."""
    return {t for t in TOKEN.findall(text) if "|" not in t and not t.startswith("e.g.")}


def missing(template):
    """The named tokens of a template's body that its *Placeholder reference* has no row for."""
    body = template.split("````\n")[1]
    reference = template.split("## Placeholder reference")[1].split("\n---\n")[0]
    cells = [line.split("|")[1] for line in reference.splitlines() if line.startswith("|")]
    return named(body) - {t for cell in cells for t in named(cell)}


def test_every_named_token_in_the_agents_template_has_a_reference_row():
    assert missing(AGENTS.read_text(encoding="utf-8")) == set()


def test_a_token_with_no_row_is_found_and_choices_and_examples_need_none():
    template = (
        "````\nRun `{{TEST_CMD}}` and `{{NEW_CMD}}`, {{a | b}}, in {{e.g., `src/`}}.\n````\n"
        "## Placeholder reference\n\n| Token | Example |\n|---|---|\n"
        "| `{{TEST_CMD}}` | `pytest` |\n\n---\n"
    )
    assert missing(template) == {"NEW_CMD"}


KICKSTART = METHOD / "project_kickstart.md"


def test_the_testing_profile_has_the_same_parts_in_the_template_and_the_kickstart():
    """A repository fills the template's slots from the kickstart's description of each
    part, so a part named in one and not the other leaves a slot with nothing to pick from."""
    gates = section(read(AGENTS).split("````\n")[1], "## Tests and quality gates")
    profile = gates.split("**The testing profile**", 1)[1].split("\n- ", 1)[0]
    slots = re.findall(r"^\s+\* \*\*(\w+):\*\*", profile, re.M)
    described = section(read(KICKSTART), "### Record a testing profile")
    parts = re.findall(r"^- \*\*(\w+)\.\*\*", described, re.M)
    assert slots and slots == parts


def test_the_agents_template_gives_no_floor_number_and_no_mirror_as_every_repositorys_shape():
    """Two fixed floors never bound and a 1:1 mirror grew suites per file, not per behaviour."""
    template = read(AGENTS)
    gates = section(template.split("````\n")[1], "## Tests and quality gates")
    assert "%" not in gates
    assert "COVERAGE_FLOOR" not in template
    assert "1:1" not in template
    assert "### Mirror `tests/` on `src/`" not in read(KICKSTART)


def test_the_complete_gate_names_the_commands_the_complete_skill_lands_with():
    """A repository keys its guards on the gate's commands, so one the complete skill no
    longer runs, or a spelling of the kit's command left out, lets a landing through
    unasked."""
    phase = next(line for line in read(AGENTS).splitlines() if line.startswith("3. **Complete"))
    gate = phase.split("The same gate holds ", 1)[1].split(":", 1)[0]
    commands = re.findall(r"`([^`]+)`", gate)
    land = section(read(SKILLS / "complete" / "SKILL.md"), "## 4. Land")
    assert commands and [command for command in commands if f"`{command}" not in land] == []
    assert "gh pr merge" not in read(AGENTS)
    # The kit's command, read as its own guard reads it (readonly._command_name).
    by_name = "by the command's name, `lifecycle` or `lifecycle.cmd` in any case, whatever path"
    for command in commands:
        if command.startswith("lifecycle "):
            assert f"catches `{command}` {by_name}" in phase


# The issue templates: a slot per fact, and a rule kept once, in task_review.md, for the
# templates to point at instead of a copy that costs every repository an upgrade to change.


def read(path):
    return path.read_text(encoding="utf-8")


def flat(text):
    """``text`` with its line breaks and runs of spaces as single spaces."""
    return " ".join(text.split())


def body(path):
    """An issue template's text below its front matter, its comment taken out."""
    return re.sub(r"<!--.*?-->", "", read(path).split("\n---\n", 1)[1], flags=re.S)


def comment(path):
    return flat(re.search(r"<!--(.*?)-->", read(path), re.S).group(1))


def section(text, heading):
    """The text under ``heading`` (`## Context`), to the next heading of its level or above."""
    level = len(heading) - len(heading.lstrip("#"))
    start = text.index(f"\n{heading}\n") + len(heading) + 2
    end = re.search(rf"^#{{1,{level}}} ", text[start:], re.M)
    return text[start : start + end.start()] if end else text[start:]


def hint(text):
    """A plan section's guidance: its text before the first slot line."""
    return text.split("\n- ", 1)[0].strip()


def test_a_bug_capture_opens_context_with_its_impact():
    context = section(body(BUG), "## Context").strip()
    impact = "**Impact:** <who is affected>, <how often>; <blocks | hinders | annoys>"
    assert context.splitlines()[0] == impact
    assert "who or what is affected" not in context


def test_a_bug_capture_has_related_before_root_cause():
    heads = re.findall(r"^## (.+)$", body(BUG), re.M)
    assert heads == [
        "Goal",
        "Context",
        "Reproduction",
        "Expected vs actual",
        "Related",
        "Root cause",
        "Plan",
    ]
    for path in TEMPLATES:
        assert section(body(path), "## Related").strip().endswith("| none")


def test_only_root_cause_may_be_left_out_of_a_capture():
    for path in TEMPLATES:
        assert "delete optional" not in read(path)
        assert "filled or reading `none`" in comment(path)
    assert "Root cause, the one section a capture may leave out" in comment(BUG)


def test_root_cause_opens_with_its_status_and_the_body_keeps_one_status_line():
    cause = section(body(BUG), "## Root cause").strip().splitlines()[0]
    assert cause == (
        "**Hypothesis:** <the evidence that would confirm it> | "
        "**Confirmed YYYY-MM-DD:** <the evidence, as coordinates>"
    )
    assert body(BUG).count("**Status:**") == 1
    clarify = flat(read(SKILLS / "clarify" / "SKILL.md"))
    assert "*Root cause* opens with its status" in clarify
    assert "`**Hypothesis:**` with the evidence that would" in clarify
    # The lead moves once the plan's evidence lands, so a closed issue reads true.
    assert "When that box lands, the lead becomes `**Confirmed <YYYY-MM-DD>:**`" in clarify
    # A session that picks the task up cold moves it where it ticks the box.
    review = flat(read(SKILLS / "review" / "SKILL.md"))
    assert "`lifecycle plan <issue> confirm <what it found>`" in review
    assert "the clarify skill's § 1 step 2" in review


def test_a_reporter_is_told_how_to_fill_a_slot_and_what_waits_for_clarify():
    for path in TEMPLATES:
        assert "Replace each `<…>` with your own words, and of `a | b` keep one" in comment(path)
        plan = section(read(path), "## Plan")
        assert plan.strip().startswith("<!-- Written at Clarify")
    cause = section(read(BUG), "## Root cause")
    assert cause.strip().startswith("<!-- Left out at capture unless already known")


def test_a_departure_opens_with_what_it_amends():
    for path in TEMPLATES:
        assert "- <the section or box it amends>: <what changed> — <why>" in section(
            body(path), "### Departures"
        )
    rules = flat(section(read(TASK_REVIEW), "## Developer rules"))
    assert "no sentence of the accepted plan is reworded" in rules
    assert "a departure, which opens with the section or box it amends" in rules
    # Which writes are made in place is `lifecycle plan`'s to hold (tests/test_plan.py), but
    # the rules name the one the Watch bullet asks for, which the tool allows.
    assert "`lifecycle plan` makes every change to a plan" in rules
    assert "rewritten once its issue is closed as not planned" in rules


#: Each place that sends a choice taken alone after acceptance to the plan.
AFTER_GO = [
    (TASK_REVIEW, "## Terms"),
    (TASK_REVIEW, "## The work round"),
    (TASK_REVIEW, "## Return packet"),
    (TASK_REVIEW, "## Developer rules"),
    (SKILLS / "review" / "SKILL.md", "## 3. Act on the returns"),
    (SKILLS / "clarify" / "SKILL.md", '## 6. On "go"'),
    (AGENTS, "## When in doubt"),
    (BUG, "### Decisions"),
    (TASK, "### Decisions"),
]


@pytest.mark.parametrize(
    ("path", "heading"), AFTER_GO, ids=[f"{p.parent.name}/{p.name}{h}" for p, h in AFTER_GO]
)
def test_a_choice_after_go_has_its_own_lead_at_every_site(path, heading):
    """A site names the lead, or `lifecycle plan`'s kind that writes it (tests/test_plan.py)."""
    text = section(read(path), heading)
    assert "Taken after go:" in text or "add taken-after-go" in text


def test_the_work_round_writes_no_plain_taken_line_and_go_need_not_be_said():
    for path, heading in [
        (TASK_REVIEW, "## The work round"),
        (SKILLS / "review" / "SKILL.md", "## 3. Act on the returns"),
    ]:
        assert "as a `Taken:` line" not in section(read(path), heading)
    rules = flat(section(read(TASK_REVIEW), "## Developer rules"))
    assert '`Taken after go: <what> — <why>` once the plan is accepted, with a "go" or' in rules
    known = "`Taken:` line naming the answer, `Taken after go:` once the plan is accepted"
    assert known in rules


#: Each place that carries the plan's choices taken alone on, to a reviewer or the commit; the
#: review skill renders the hand-off packet by its template.
CARRIERS = [
    (TASK_REVIEW, "## Hand-off packet"),
    (SKILLS / "complete" / "SKILL.md", "## 3. Commit"),
]


@pytest.mark.parametrize(
    ("path", "heading"), CARRIERS, ids=[f"{p.parent.name}/{p.name}" for p, _ in CARRIERS]
)
def test_each_reader_carries_both_leads_on(path, heading):
    assert "`Taken:` and `Taken after go:` lines" in section(read(path), heading)


def test_the_hand_back_reads_the_choices_after_go():
    handback = flat(read(SKILLS / "handback" / "SKILL.md"))
    assert "the plan's `Taken after go:` lines" in handback
    assert "the plan's `Taken:` lines written since its acceptance" not in handback
    # A plan accepted before the lead existed falls back to today's reading.
    assert "in a plan with none, accepted before that lead, the `Taken:` lines" in handback
    # What the brief leaves out stays in the plan, whichever lead it carries.
    rules = flat(section(read(TASK_REVIEW), "## Brief rules"))
    assert "A minor one stays in the plan, unmentioned in the brief" in rules
    assert "stay in the plan's `Taken:` lines" not in handback + rules


def test_a_step_with_no_file_has_its_marker_through_to_complete():
    for path in TEMPLATES:
        details = section(body(path), "### Technical details")
        assert "`[STEP]` for a step with no file" in flat(details)
        assert "- [ ] `[STEP]`" in details
    assert "<path | the step> — landed | at Complete |" in read(TASK_REVIEW)
    assert "`at Complete` for a `[STEP]` box" in read(SKILLS / "review" / "SKILL.md")
    assert "each `[STEP]` box the reconciliation left `at Complete`" in flat(
        read(SKILLS / "handback" / "SKILL.md")
    )
    complete = flat(section(read(SKILLS / "complete" / "SKILL.md"), "## 5. Close the issue"))
    assert "Each `[STEP]` box the plan holds open for *Complete*" in complete
    # A step that fails leaves the task open, as a red push does.
    assert "A step that fails holds the task, its box left open: `gh issue reopen" in complete
    # And the hold has its way back, as a red push does.
    assert "Once the step has run, on the maintainer's go-ahead, its box is ticked" in complete
    # A hotfix lands by the release, which runs the step once the branch has landed.
    ship = flat(
        section(read(SKILLS / "release" / "SKILL.md"), '## Phase 3 — Ship, on "proceed" only')
    )
    assert "Each `[STEP]` box the fix's plan holds open for *Complete* runs now" in ship
    hotfix = flat(read(SKILLS / "complete" / "SKILL.md"))
    assert "the release skill runs each step at *Complete* by § 5 step 3" in hotfix


def test_a_d_row_names_its_part_in_its_slot():
    for path in TEMPLATES:
        assert "- **D1.** (<part> | none) <question>" in section(body(path), "### Decisions")
    assert "in its slot, `(<part> | none)`" in read(SKILLS / "clarify" / "SKILL.md")
    assert re.search(r"^- \*\*Parts a decision can touch:\*\* \S", read(ROOT / "AGENTS.md"), re.M)


def test_no_template_sentence_reads_as_plan_content():
    for path in TEMPLATES:
        assert "Added at Clarify" not in read(path)
        assert section(body(path), "## Plan").strip().startswith("**Status:**")
        verification = flat(section(body(path), "### Verification"))
        assert "command to run" not in verification
        assert "commands to run" not in verification
        assert "a command only beyond the gate the repository's `AGENTS.md` holds" in verification


def test_both_templates_share_their_plan_hints_and_point_at_the_rule():
    bug, task = (hint(section(body(p), "### Technical details")) for p in TEMPLATES)
    assert bug == task
    for heading in ("### Decisions", "### Departures"):
        bug, task = (section(body(p), heading) for p in TEMPLATES)
        assert bug == task, heading
    decisions = flat(hint(section(body(BUG), "### Decisions")))
    assert "[task_review.md § Terms](" in decisions
    assert "[task_review.md § Developer rules](" in decisions
    assert "one-way" not in decisions
    assert "hard to undo" not in decisions


def test_a_plan_after_acceptance_is_pointed_at_the_developer_rules():
    issues = flat(section(read(AGENTS), "## Issues and pull requests"))
    assert "changes after acceptance only through its *Departures*" not in issues
    assert "§ Developer rules says" in issues
    assert "record it under the plan's *Departures*" not in read(AGENTS)
    clarify = flat(section(read(SKILLS / "clarify" / "SKILL.md"), '## 6. On "go"'))
    assert "the plan changes only as § Developer rules says" in clarify


def test_a_section_ends_at_the_next_heading_of_its_level_or_above():
    text = "\n## A\n\nfirst\n\n### B\n\nsecond\n\n## C\n\nthird\n"
    assert section(text, "## A") == "\nfirst\n\n### B\n\nsecond\n\n"
    assert section(text, "### B") == "\nsecond\n\n"
    assert section(text, "## C") == "\nthird\n"


# The PR template: its Verification asks for the proof a line each, since a checkbox every
# PR ticks carries none.

PR = METHOD / "pr_template.md"


def test_the_pr_template_asks_for_the_proof_and_ticks_no_box():
    verification = section(re.sub(r"<!--.*?-->", "", read(PR), flags=re.S), "## Verification")
    assert not re.search(r"^\s*- \[[ xX]\]", verification, re.M)
    assert re.findall(r"^- ([A-Z][a-z ]+):", verification, re.M) == ["Gate", "Live", "Not run"]
    gate = "<the tests that fail without the change | no test fails without it: why>"
    assert gate in verification


def test_the_pr_template_says_to_leave_out_a_line_that_does_not_apply():
    assert "Replace each `<…>` with your own words" in comment(PR)
    assert "leave out a line that does not apply" in comment(PR)


PLAN_QUESTIONS = ["Scale", "Seams", "Defaults", "State", "Changes", "Decisions", "Reuse"]
PACKET_FIELDS = ["Plan review", "Ticket", "Read first", "Rests on", "Taken alone", "Open"]


def test_the_plans_writer_asks_the_plan_questions_before_the_round():
    guide = read(TASK_REVIEW)
    plan_round = section(guide, "## The plan round")
    step = flat(plan_round)
    first = step.split("2. **Hand off.**", 1)[0]
    assert re.search(r"writes the issue's \*Plan\*.*asks it the plan questions \(\*Plan", first)
    assert "no record of the asking" in first
    # A plan the skill picks up already written is asked too, before its round.
    assert re.search(r"found `proposed` with no round's mark,? is asked the same before", first)
    skill = read(SKILLS / "clarify" / "SKILL.md")
    before = flat(section(skill, "## 0. Before anything"))
    assert '"Plan questions"' in before
    write = flat(section(skill, "## 1. Write the plan into the issue — gather, don't recall"))
    # Both ways into a plan, a cold one and a new one, send the writer to step 1's asking.
    assert re.search(r"`proposed`, unmarked: [^;]*\(§ The plan round, step 1\)", write)
    assert re.search(r"ask it the plan questions, as § The plan round, step 1", write)
    # One home: the questions are listed under § Plan questions alone.
    listed = section(guide, "## Plan questions")
    leads = re.findall(r"^\d\. \*\*(\w+)\*\*", listed, re.M)
    assert leads == PLAN_QUESTIONS
    for lead in leads:
        assert f"**{lead}**" not in plan_round
        assert f"**{lead}**" not in skill
    # The reviewer reads the plan, not the writer's answers: the packet keeps its lines.
    packet = section(guide, "## Plan packet").split("```\n", 2)[1]
    fields = [line.split(":", 1)[0] for line in packet.splitlines()]
    assert fields == PACKET_FIELDS


def test_the_kickstart_names_the_pr_verification_by_its_proof():
    described = flat(section(read(METHOD / "project_kickstart.md"), "### PR template"))
    assert "checklist" not in described
    assert "Verification (what ran, what was checked by hand, what was not run)" in described


# What CI runs, one pattern per command, whatever pins ruff: the gate runs each too (#45).
CI_CHECKS = (
    r"ruff\S* check tools tests",
    r"ruff\S* format --check tools tests",
    r"pytest .*-n auto",  # the suite on one worker per core (#99)
    r"plugin validate",
)


def test_the_kits_gate_runs_what_ci_runs_and_its_push_hook_runs_no_suite():
    """The hook's suite read the tree the gate had just passed, so it found nothing new."""
    settings = tomllib.loads(read(ROOT / ".lifecycle.toml"))
    gate = settings["gate"]["commands"]
    ci = read(ROOT / ".github" / "workflows" / "ci.yml")
    for check in CI_CHECKS:
        assert re.search(check, ci), check
        assert [command for command in gate if re.search(check, command)], check
    # Release prep times the suite as the gate runs it.
    assert settings["suite"]["command"] in gate
    hook = read(ROOT / ".githooks" / "pre-push").splitlines()
    assert [line for line in hook if "pytest" in line and not line.startswith("#")] == []


# Claims that the push hook runs the suite or the gate, or that a gate comes from the hooks.
HOOK_OWNS_THE_SUITE = (
    "the pre-push hook runs the gate",
    "are the push hook's",
    "the pre-push stage is the local ci gate",
    "the gate its git hooks or ci run",
    "fail the *push*",
    "the hook is the mechanical gate",
    "`.pre-commit-config.yaml` for the local gate",
)


def test_no_kit_text_has_the_push_hook_own_the_suite_or_set_the_gate():
    """Where the skills make the pushes, the suite is the gate's and CI's, never the hook's."""
    texts = [*METHOD.glob("*.md"), *SKILLS.glob("*/SKILL.md"), ROOT / "docs" / "guide.md"]
    found = [
        (path.name, claim)
        for path in texts
        for claim in HOOK_OWNS_THE_SUITE
        if claim in flat(read(path)).lower()
    ]
    assert found == []


def test_the_complete_skill_runs_the_gate_on_a_rebased_tree_before_each_push_again():
    """With no suite in the hook, a rebased tree is read by no one before its push."""
    land = flat(section(read(SKILLS / "complete" / "SKILL.md"), "## 4. Land"))
    refused = land.split("A push refused because the branch moved", 1)[1].split(" Then ", 1)[0]
    gate = refused.index("the gate")
    assert refused.index("rebase") < gate < refused.index("push", gate)
    # And on every refusal, not only the first.
    assert re.search(r"\b(each|every|any) (further )?refusal\b", refused)


def test_the_complete_skill_runs_the_gate_again_after_a_hook_fix_before_the_push():
    """A commit hook's fix is an edit no gate read, and the push hook may run no suite."""
    commit = section(read(SKILLS / "complete" / "SKILL.md"), "## 3. Commit")
    fix = flat(next(step for step in commit.split("\n") if "failing hook" in step))
    assert "the gate" in fix


def test_the_release_skill_runs_the_gate_on_each_commit_before_its_push():
    """The release commit, a commit on top and a hotfix's merge went out read by the hook."""
    skill = read(SKILLS / "release" / "SKILL.md")
    lines = skill.splitlines()
    prepare = next(line for line in lines if "**The checklist's prepare steps:**" in line)
    moved = next(line for line in lines if line.startswith("- *The branch moved*"))
    hotfix = skill.split("3. **A hotfix branch lands.**", 1)[1].split("4. **", 1)[0]
    for site in (prepare, moved, hotfix):
        lowered = flat(site).lower()
        assert "the gate" in lowered and lowered.index("the gate") < lowered.index("push")


def test_the_always_on_budget_is_asked_at_the_work_round_and_held_in_every_repository():
    work = section(read(TASK_REVIEW), "## Work questions")
    simplicity = next(line for line in work.splitlines() if line.startswith("7. **Simplicity**"))
    assert "`[context] budget`" in simplicity
    template = read(AGENTS).split("````\n")[1]
    assert "`lifecycle context`" in template and "`[context]`" in template
