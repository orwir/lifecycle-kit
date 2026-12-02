"""The reviewer's packets and returns, and the findings they read.

The two reviewer returns in task_review.md, the plan return and the return packet, are two
copies of one format: the required count where a verdict stood, then each finding as a block
whose evidence is marked `seen` or `inferred`. A copy that drifts back to a verdict or a table
row, or loses a line of the block, is caught here. So is a packet whose template the reviewer
agents do not dispatch on, a claim-check return whose verdicts and what each does part ways,
and a comprehensive review's findings table that loses its evidence or its checklist's columns."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TASK_REVIEW = ROOT / "method" / "task_review.md"
MACHINERY = ROOT / "method" / "review_machinery.md"
REVIEWERS = [
    ROOT / "agents" / "reviewer.md",
    ROOT / "antigravity" / "agents" / "lifecycle-reviewer.md",
]
HEADER = re.compile(r"^[A-Z]\d+ · <severity> · <[^>]+>$")
BLOCK = ("Claim: <", "Evidence: <seen | inferred> — <", "Action: <")
FENCE = "```"


def section_of(text, heading):
    """A section's lines, from its heading at any level to the next heading outside a fence
    at that level or above."""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if re.fullmatch(rf"#+ {re.escape(heading)}", line)]
    assert starts, f"no section headed {heading!r}"
    level = lines[starts[0]].index(" ")
    found, fenced = [], False
    for line in lines[starts[0] + 1 :]:
        if line.startswith(FENCE):
            fenced = not fenced
        elif not fenced and re.match(rf"#{{1,{level}}} ", line):
            break
        found.append(line)
    return found


def fences(lines):
    """The fenced blocks among a section's lines, each as its lines."""
    blocks, current = [], None
    for line in lines:
        if line.startswith(FENCE):
            if current is None:
                current = []
            else:
                blocks.append(current)
                current = None
        elif current is not None:
            current.append(line)
    return blocks


def opening(agent):
    """An agent definition's text after its front matter, up to its first section."""
    text = agent.read_text(encoding="utf-8")
    return text.split("\n---\n", 1)[1].split("\n## ", 1)[0]


def problems(block):
    """What keeps a return template from the required line and the finding block."""
    lines = block.splitlines()
    found = []
    if not lines or not lines[0].startswith("Required: "):
        found.append("the first line is not `Required:`")
    if any(line.startswith("Verdict:") for line in lines):
        found.append("a verdict")
    if any(line.startswith("|") for line in lines):
        found.append("a table row")
    headers = [i for i, line in enumerate(lines) if HEADER.match(line)]
    if not headers:
        found.append("no finding header")
    for i in headers:
        following = lines[i + 1 : i + 1 + len(BLOCK)]
        if len(following) < len(BLOCK) or not all(
            line.startswith(lead) for line, lead in zip(following, BLOCK, strict=True)
        ):
            found.append(f"the block under line {i + 1} lacks claim, evidence and action")
    return found


@pytest.mark.parametrize("section", ["Plan return", "Return packet"])
def test_each_return_opens_with_the_required_count_and_holds_findings_as_blocks(section):
    form = fences(section_of(TASK_REVIEW.read_text(encoding="utf-8"), section))[0]
    assert problems("\n".join(form)) == []


def test_a_verdict_a_table_row_or_a_block_missing_its_evidence_is_caught():
    old = (
        "Verdict: approve | corrections\n\nFindings:\n| id | location | severity |\n"
        "| R1 | <path:line> | Real bug |\n"
    )
    assert problems(old) == [
        "the first line is not `Required:`",
        "a verdict",
        "a table row",
        "no finding header",
    ]
    unmarked = (
        "Required: none\n\nR1 · <severity> · <path:line>\nClaim: <x>\nEvidence: <x>\nAction: <x>\n"
    )
    assert problems(unmarked) == ["the block under line 3 lacks claim, evidence and action"]


def test_the_findings_table_carries_evidence_and_the_checklist_names_its_columns():
    text = MACHINERY.read_text(encoding="utf-8")
    form = fences(section_of(text, "Per-phase format"))[0]
    header = next(line for line in form if line.startswith("| # |"))
    columns = [cell.strip() for cell in header.strip("|").split("|")]
    checklist = "\n".join(section_of(text, "Conventions checklist"))
    named = re.search(r"Findings are table rows \(([^)]+)\)", checklist).group(1)
    assert "Evidence" in columns
    assert [cell.strip() for cell in named.split("/")] == columns


PACKETS = [
    (TASK_REVIEW, "Plan packet"),
    (TASK_REVIEW, "Hand-off packet"),
    (MACHINERY, "Claim check"),
]


@pytest.mark.parametrize(("guide", "heading"), PACKETS, ids=[h for _, h in PACKETS])
def test_every_packet_the_reviewer_takes_opens_a_template_in_the_method(guide, heading):
    first = fences(section_of(guide.read_text(encoding="utf-8"), heading))[0][0]
    label = first.split(":", 1)[0] + ":"
    for agent in REVIEWERS:
        assert f"`{label}`" in opening(agent), f"{agent.name} does not dispatch on {label}"


def test_the_claim_check_return_gives_each_claim_one_of_four_verdicts():
    check = section_of(MACHINERY.read_text(encoding="utf-8"), "Claim check")
    returned = fences(check)[1]
    verdicts = [line.split(" · ")[1] for line in returned]
    acted = [m.group(1) for line in check if (m := re.match(r"- \*\*([a-z ]+):\*\*", line))]
    assert verdicts == acted == ["true", "partly true", "false", "unverifiable"]
    assert all(" — " in line for line in returned if " · true · " not in line)


REVIEW_SKILL = ROOT / "skills" / "review" / "SKILL.md"
#: Claude Code's effort levels, lowest first.
LEVELS = ["low", "medium", "high", "xhigh", "max"]


def joined(lines):
    return " ".join(line.strip() for line in lines if line.strip())


def items(lines):
    """A section's numbered list items, each a line that opens with its number."""
    return [line for line in lines if re.match(r"\d+\. \*\*", line)]


def test_each_reviewer_runs_at_its_roles_level_at_every_launch():
    """Claude Code's reviewer definition holds the plan reviewer's level; the review skill's
    launch names it and the work reviewer's, one level below, and no other, and each way of
    launching runs at that level."""
    header = (ROOT / "agents" / "reviewer.md").read_text(encoding="utf-8").split("\n---\n")[0]
    (plan,) = re.findall(r"^effort:\s*(\S+)\s*$", header, re.M)
    work = LEVELS[LEVELS.index(plan) - 1]
    launch = section_of(REVIEW_SKILL.read_text(encoding="utf-8"), "2. Launch the reviewers")
    whole = joined(launch)
    assert f'effort: "{plan}"' in whole and f'`"{work}"` for a work reviewer' in whole
    named = set(re.findall(r'effort: "([a-z]+)"', whole))
    assert named == {plan}, "a launch names a level that is no role's"
    agent, fallback, pasted = items(launch)
    for item in (agent, fallback):
        assert "its level" in item, item[:40]
    # A pasted session's request names the level to open it at, or that its own applies.
    assert "The request names its level" in pasted and "the session's own level" in pasted
    assert "`CLAUDE_CODE_EFFORT_LEVEL`" in whole
    assert "`antigravity/agents/lifecycle-reviewer.md` says" in whole


def test_every_lens_reference_is_named_where_each_lens_reviewer_reads():
    """A lens reviewer with no `review.lenses.<lens>.read` entry looks for the references
    § Lens reviewers names, which both reviewer definitions have it print."""
    lenses = joined(section_of(TASK_REVIEW.read_text(encoding="utf-8"), "Lens reviewers"))
    for reference in (
        "the intent doc's IA section",
        "the design-language reference",
        "the string catalogs",
        "the prompt documentation",
    ):
        assert reference in lenses, reference


def test_a_claim_check_names_the_plan_reviewers_level_on_either_host():
    who = next(
        line
        for line in section_of(MACHINERY.read_text(encoding="utf-8"), "Claim check")
        if line.startswith("**Who.**")
    )
    assert who.count("the plan reviewer's") == 2, "the launch and the other host's one line"


def test_the_lenses_are_read_by_lifecycle_lenses_in_the_work_round_launch_alone():
    skill = REVIEW_SKILL.read_text(encoding="utf-8")
    assert "where a path's lens is unclear" not in skill
    packet = joined(section_of(skill, "1. Render the hand-off packet — gather, don't recall"))
    assert "lifecycle lenses" not in packet
    launch = section_of(skill, "2. Launch the reviewers")
    (paragraph,) = [line for line in launch if "`lifecycle lenses <base>`" in line]
    assert "work round" in paragraph, "the plan round and a claim check launch by § 2 too"
    assert "`lifecycle lenses`" in joined(
        section_of(TASK_REVIEW.read_text(encoding="utf-8"), "Lens reviewers")
    )
