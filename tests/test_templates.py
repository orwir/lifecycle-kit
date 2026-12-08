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


def test_the_landing_gate_names_the_commands_the_complete_skill_lands_with():
    """A repository keys its guards on the gate's commands, so one the complete skill no
    longer runs, one it lands with that the gate leaves out, or a spelling of the kit's
    command left out, lets a landing through unasked."""
    phase = next(line for line in read(AGENTS).splitlines() if line.startswith("- Never commit"))
    gate = phase.split("the commands a landing runs", 1)[1].split(", and catches", 1)[0]
    commands = re.findall(r"`([^`]+)`", gate)
    land = read(SKILLS / "complete" / "SKILL.md")
    assert commands and [command for command in commands if f"`{command}" not in land] == []
    # Step 3's own commands of the kit, but the CI read, which lands nothing.
    step = land.split("3. **Land", 1)[1].split("4. **Close", 1)[0]
    landing = set(re.findall(r"`(lifecycle [a-z]+)", step)) - {"lifecycle ci"}
    assert landing and landing <= set(commands)
    assert "gh pr merge" not in read(AGENTS)
    # gh's exit code misread a merge from a linked worktree (#69): only `lifecycle merge`.
    assert "gh pr merge" not in land and "--delete-branch" not in land
    # The kit's command, read as its own guard reads it (readonly._command_name).
    by_name = "by the command's name, `lifecycle` or `lifecycle.cmd` in any case, whatever path"
    caught = phase.split(", and catches ", 1)[1].split(f" {by_name}", 1)
    assert len(caught) == 2
    kits = [command for command in commands if command.startswith("lifecycle ")]
    assert re.findall(r"`([^`]+)`", caught[0]) == kits


# The issue templates: a slot per fact, and a rule kept once, in task.md, for the templates
# to point at instead of a copy each repository would have to keep in step.


def read(path):
    return path.read_text(encoding="utf-8")


def flat(text):
    """``text`` with its line breaks and runs of spaces as single spaces."""
    return " ".join(text.split())


def body(path):
    """An issue template's text below its front matter, its comment taken out."""
    return re.sub(r"<!--.*?-->", "", read(path).split("\n---\n", 1)[1], flags=re.S)


def section(text, heading):
    """The text under ``heading`` (`## Context`), to the next heading of its level or above."""
    level = len(heading) - len(heading.lstrip("#"))
    start = text.index(f"\n{heading}\n") + len(heading) + 2
    end = re.search(rf"^#{{1,{level}}} ", text[start:], re.M)
    return text[start : start + end.start()] if end else text[start:]


def hint(text):
    """A plan section's guidance: its text before the first slot line."""
    return text.split("\n- ", 1)[0].strip()


#: Each place that sends a choice taken alone after acceptance to the plan.
AFTER_GO = [
    (METHOD / "task.md", "## Doors"),
    (BUG, "### Decisions"),
    (TASK, "### Decisions"),
]


@pytest.mark.parametrize(
    ("path", "heading"), AFTER_GO, ids=[f"{p.parent.name}/{p.name}{h}" for p, h in AFTER_GO]
)
def test_a_choice_after_go_has_its_own_lead_at_every_site(path, heading):
    text = section(read(path), heading)
    assert "Taken after go:" in text


def test_a_plan_opens_with_the_status_board_setup_reads():
    for path in TEMPLATES:
        assert "Added at Clarify" not in read(path)
        assert section(body(path), "## Plan").strip().startswith("**Status:**")
        verification = flat(section(body(path), "### Verification"))
        assert "command to run" not in verification
        assert "commands to run" not in verification


def test_the_plan_keeps_what_lasts_and_implementation_ends_the_issue():
    """Landing deletes `## Implementation` to the body's end, and the issue keeps `## Plan`:
    so the working sections sit in the last section, and the plan holds none of them."""
    for path in TEMPLATES:
        text = body(path)
        assert re.findall(r"^## .+", text, re.M)[-1] == "## Implementation", path.name
        plan, implementation = section(text, "## Plan"), section(text, "## Implementation")
        for heading in ("### Behaviour", "### Decisions", "### Departures"):
            assert f"\n{heading}\n" in plan, (path.name, heading)
        for heading in ("### Simplicity", "### Steps", "### Verification", "### Notes"):
            assert f"\n{heading}\n" in implementation, (path.name, heading)
        assert "- [ ]" not in plan and "**Seams:**" not in plan and "Watch:" not in plan


def test_both_templates_share_their_plan_hints_and_point_at_the_rule():
    bug, task = (hint(section(body(p), "### Steps").split("\n\n", 1)[1]) for p in TEMPLATES)
    assert bug == task
    for heading in ("### Decisions", "### Departures", "### Notes"):
        bug, task = (section(body(p), heading) for p in TEMPLATES)
        assert bug == task, heading
    decisions = flat(hint(section(body(BUG), "### Decisions")))
    assert "[task.md § Doors](" in decisions
    assert "one-way" not in decisions
    assert "hard to undo" not in decisions


def test_no_template_brings_back_a_wording_a_past_task_removed():
    """The bug template's old impact slot and optional sections (9e368b1), and a PR
    Verification of checkboxes every PR ticks, which carry no proof."""
    assert "who or what is affected" not in section(body(BUG), "## Context")
    for path in TEMPLATES:
        assert "delete optional" not in read(path)
    pr = re.sub(r"<!--.*?-->", "", read(METHOD / "pr_template.md"), flags=re.S)
    assert not re.search(r"^\s*- \[[ xX]\]", section(pr, "## Verification"), re.M)
    assert "checklist" not in flat(section(read(KICKSTART), "### PR template"))


def test_a_section_ends_at_the_next_heading_of_its_level_or_above():
    text = "\n## A\n\nfirst\n\n### B\n\nsecond\n\n## C\n\nthird\n"
    assert section(text, "## A") == "\nfirst\n\n### B\n\nsecond\n\n"
    assert section(text, "### B") == "\nsecond\n\n"
    assert section(text, "## C") == "\nthird\n"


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
