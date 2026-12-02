"""A task brief, as printed, held to its template in the kit's ``task_review.md`` and to the
rules of § Brief rules a tool can read.

A brief is found by a line that opens like its first, ``**Plan [#…`` or ``**Hand-back``,
anywhere in a message, and its template is the one its kind names. The leads and their order
are read from that template, so the shape keeps one home; the rest is what § Brief rules says
of every brief: nothing before its first line, a status that counts its D-rows, each D-row a
question with its options and one of them recommended, *For you* last, no finding id, no
heading, table or fence, and no bullet that offers only ``none`` or ``nothing``.
"""

from __future__ import annotations

import re

from . import guides


class CheckError(Exception):
    pass


KINDS = {"Plan": "Clarify brief", "Hand-back": "Hand-back brief"}
#: A template's first line opens ``**Plan [#``, ``**Hand-back [#`` or ``**Hand-back**``.
_FIRST = re.compile(r"^\*\*(Plan(?= \[#)|Hand-back(?= \[#|\*\*))[^\n]* · [^\n]*$", re.M)
_LEAD = re.compile(r"^\*\*([^*]+?)\*\*")
_STATUS = re.compile(r" · (?:(\d+) decisions?|ready)\s*$")
_DROW = re.compile(r"^\*\*D(\d+)\.\*\*\s*(.*)$")
_OPTION = re.compile(r"^- ([A-Z]):")
_RECOMMENDED = re.compile(r"^- Recommended: ([A-Z])\b")
#: A return's ids run P1 or R1 up, one digit in every round seen; two (a P95 latency) pass.
_FINDING = re.compile(r"\b[PR][1-9]\b")
_EMPTY = re.compile(r"^- ([^:\n]+):\s*(?:none|nothing)\.?\s*$", re.I | re.M)


def _name(lead: str) -> str:
    """A lead's name as the template and a brief share it: ``D1.`` is ``D``."""
    name = lead.strip().rstrip(":.").strip()
    return "D" if re.fullmatch(r"D\d+", name) else name


def _blocks(text: str) -> list[list[str]]:
    """The blocks blank lines part, an indented line after a blank one still its bullet's."""
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.strip() and not current and blocks and line[0].isspace():
            current = blocks.pop()
            current.append(line.rstrip())
        elif line.strip():
            current.append(line.rstrip())
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    return blocks


def leads(kind: str) -> list[str]:
    """The leads of a brief's template, in order: each block's bold lead but the first line's."""
    section = guides.sections("task_review.md", [kind])
    fence = section.split("```\n", 2)[1]
    found = []
    for block in _blocks(fence)[1:]:
        lead = _LEAD.match(block[0])
        if lead and _name(lead.group(1)) not in found:
            found.append(_name(lead.group(1)))
    return found


def find(message: str) -> tuple[int, str] | None:
    """Where a task brief starts in ``message``, and the template its kind names."""
    first = _FIRST.search(message)
    return (first.start(), KINDS[first.group(1)]) if first else None


def brief(message: str) -> list[str] | None:
    """Each way the brief in ``message`` breaks its shape, or None where it holds no brief."""
    found = find(message)
    if found is None:
        return None
    start, kind = found
    problems = []
    if message[:start].strip():
        problems.append("text before the brief's first line: " + _quote(message[:start]))
    text = message[start:]
    blocks = _blocks(text)
    first = blocks[0][0]
    status = _STATUS.search(first)
    rows = [block for block in blocks if _DROW.match(block[0])]
    if not status:
        problems.append("the first line ends in no status: `<n> decision(s)` or `ready`")
    elif int(status.group(1) or 0) != len(rows):
        problems.append(
            f"the first line's status counts {status.group(1) or 'no'} decision(s), "
            f"and the brief asks {len(rows)}"
        )
    problems += _order(kind, blocks)
    problems += _rows(rows)
    problems += _rules(text, rows)
    return problems


def _quote(text: str) -> str:
    text = " ".join(text.split())
    return f"`{text[:60]}{'…' if len(text) > 60 else ''}`"


def _order(kind: str, blocks: list[list[str]]) -> list[str]:
    template = leads(kind)
    problems, last = [], -1
    names = []
    for index, block in enumerate(blocks[1:], start=1):
        for later in block[1:]:
            inner = _LEAD.match(later)
            if inner and _name(inner.group(1)) in template:
                problems.append(f"no blank line before **{inner.group(1)}**")
        lead = _LEAD.match(block[0])
        if not lead:
            if index > 1 and "For you" not in names:
                problems.append(f"a block with no lead: {_quote(' '.join(block))}")
            names.append(None)
            continue
        name = _name(lead.group(1))
        names.append(name)
        if name not in template:
            problems.append(f"a lead its template lacks: **{lead.group(1)}**")
            continue
        if name == "For you":  # where it stands is the check below
            continue
        at = template.index(name)
        if at < last:
            problems.append(f"**{lead.group(1)}** stands out of its template's order")
        last = max(last, at)
    if "For you" not in names:
        problems.append("no *For you* block")
    elif names[-1] != "For you":
        after = blocks[names.index("For you") + 2 :]
        problem = "*For you* is not the last block: " + _quote(
            " ".join(" ".join(block) for block in after)
        )
        if len(after) == 1 and len(after[0]) == 1 and after[0][0].endswith("?"):
            problem += ": put *For you*'s go-ahead as that question, and drop the line after it"
        problems.append(problem)
    return problems


def _rows(rows: list[list[str]]) -> list[str]:
    problems = []
    heads = [_DROW.match(row[0]) for row in rows]
    numbers = [int(head.group(1)) for head in heads if head]
    if numbers != list(range(1, len(numbers) + 1)):
        problems.append(f"the D-rows run {', '.join(f'D{n}' for n in numbers)}, not from D1 on")
    for number, head, row in zip(numbers, heads, rows, strict=True):
        question = head.group(2) if head else ""
        if not question.rstrip().endswith("?"):
            problems.append(f"D{number}'s question does not end in a question mark")
        options = [m.group(1) for line in row[1:] if (m := _OPTION.match(line))]
        if len(options) < 2:
            problems.append(f"D{number} offers {len(options)} option(s), not two or more")
        picked = _RECOMMENDED.match(row[-1]) if len(row) > 1 else None
        if not picked:
            problems.append(f"D{number}'s last bullet recommends no option")
        elif picked.group(1) not in options:
            problems.append(f"D{number} recommends {picked.group(1)}, an option it does not offer")
    return problems


def _rules(text: str, rows: list[list[str]]) -> list[str]:
    problems = []
    lines = text.splitlines()
    ids = sorted(set(_FINDING.findall(text)))
    if ids:
        problems.append(f"names a finding id: {', '.join(ids)}")
    if any(re.match(r"#{1,6} ", line) for line in lines):
        problems.append("holds a heading")
    if any(line.lstrip().startswith("|") for line in lines):
        problems.append("holds a table")
    if any(line.lstrip().startswith(("```", "~~~")) for line in lines):
        problems.append("holds a fenced block")
    problems += [
        f"`- {lead}` has nothing in it: leave the bullet out" for lead in _EMPTY.findall(text)
    ]
    if rows:
        for_you = next((b for b in _blocks(text) if b[0].startswith("**For you:**")), None)
        if for_you and "D1" not in " ".join(for_you):
            problems.append("*For you* names no D-row to answer")
    return problems
