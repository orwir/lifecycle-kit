"""An issue's plan: read from its body, and changed only through one write that never
rewords an accepted line (``task_review.md`` § Developer rules).

The plan is the body's ``## Plan`` section. Each operation changes it in place and leaves
everything above it as it was, save two: ``confirm`` turns *Root cause*'s hypothesis into its
finding, and ``write --body`` writes the whole body, only while the plan is not yet accepted.
On an issue with no plan, from before the plan round, ``tick`` ticks the ticket's own boxes.
The status line is the tool's: a write keeps the one the issue
holds, the round's flags set the mark, and ``accept`` sets the date. Once a plan is accepted,
every write is held to it line by line: a box may be ticked, a section's ``none`` give way,
a ``Watch:`` line or ``Not filed:`` entry give way to its filing, a filed issue's line be
rewritten once that issue is closed as not planned, and lines be added; nothing else moves.

The body is read and written by ``gh``. A write that fails is read back, so the command says
whether it landed, and a body edited in GitHub's web UI keeps its CRLF line endings.
"""

from __future__ import annotations

import datetime
import json
import re
import subprocess
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from . import tally
from .gap import CALL_SECONDS

HEADING = "## Plan"
STATUS = re.compile(r"^\*\*Status:\*\*\s*(.*?)\s*$")
_ACCEPTED = re.compile(r"^accepted (\d{4}-\d{2}-\d{2})\b")
BOX = re.compile(r"^(\s*- \[)([ xX])(\] .*)$")
DROW = re.compile(r"^- \*\*D(\d+)\.\*\*")
_RECOMMENDED = re.compile(r" — recommended ([A-Z])\b:?\s*(.*)$")
_PICKED = re.compile(r" — picked ([A-Z])\b")
_FENCE = re.compile(r"^(```|~~~)")
_REFERENCE = re.compile(r"^(?:([\w.-]+/[\w.-]+))?#(\d+)$")
#: The lead each kind of line opens with under *Decisions*.
LEADS = {
    "taken": "Taken: ",
    "taken-after-go": "Taken after go: ",
    "watch": "Watch: ",
    "not-filed": "Not filed: ",
}
KINDS = (*LEADS, "departure")
#: The template's sections, in order: a section the plan lacks is added at its place.
SECTIONS = ("Behaviour", "Technical details", "Decisions", "Verification", "Departures")


class PlanError(Exception):
    pass


def _fenced(lines: Sequence[str]) -> list[bool]:
    """Whether each line sits inside a fenced block."""
    inside, marks = False, []
    for line in lines:
        if _FENCE.match(line):
            marks.append(True)
            inside = not inside
        else:
            marks.append(inside)
    return marks


@dataclass
class Plan:
    """An issue body cut at its plan: ``head`` above the plan, the plan's ``lines`` (its
    heading first), and ``tail``, any section after it. ``crlf`` is how the body was read."""

    head: list[str]
    lines: list[str]
    tail: list[str]
    crlf: bool

    @property
    def status(self) -> str:
        for line in self.lines:
            found = STATUS.match(line)
            if found:
                return found.group(1)
        return ""

    @property
    def accepted(self) -> str | None:
        found = _ACCEPTED.match(self.status)
        return found.group(1) if found else None

    @property
    def marked(self) -> bool:
        return self.status.startswith("proposed, plan round")

    def body(self, lines: Sequence[str] | None = None, head: Sequence[str] | None = None) -> str:
        """The whole body, with ``lines`` and ``head`` in place of the plan's and the head's."""
        text = "\n".join(
            [*(self.head if head is None else head), *(lines or self.lines), *self.tail]
        )
        return text.replace("\n", "\r\n") if self.crlf else text


def _is_slot(status: str) -> bool:
    """The template's status slot, which a capture carries, or no status: no plan yet."""
    return "|" in status or not re.match(r"(?:proposed|accepted)\b", status)


def _cut(body: str) -> tuple[list[str], list[str], list[str]] | None:
    """``body``'s lines cut at its last ``## Plan`` outside a fence: the head above it, the
    section, and any section after it; None where it has no such heading."""
    lines = body.replace("\r\n", "\n").split("\n")
    fenced = _fenced(lines)
    starts = [i for i, line in enumerate(lines) if line.rstrip() == HEADING and not fenced[i]]
    if not starts:
        return None
    start = starts[-1]
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ") and not fenced[i]),
        len(lines),
    )
    return lines[:start], lines[start:end], lines[end:]


def parse(body: str) -> Plan | None:
    """The plan in ``body``, or None where it has no ``## Plan`` with a status."""
    cut = _cut(body)
    if cut is None:
        return None
    plan = Plan(*cut, crlf="\r\n" in body)
    return None if _is_slot(plan.status) else plan


def planned(body: str | None) -> bool:
    """Whether ``body`` holds a plan with a status: the issue is past Clarify."""
    return parse(body or "") is not None


def _sections(lines: Sequence[str]) -> dict[str, tuple[int, int]]:
    """Each ``### `` section of a plan: the index of its heading and of its end."""
    fenced = _fenced(lines)
    heads = [
        (i, line[4:].strip())
        for i, line in enumerate(lines)
        if line.startswith("### ") and not fenced[i]
    ]
    found = {}
    for k, (i, name) in enumerate(heads):
        found[name] = (i, heads[k + 1][0] if k + 1 < len(heads) else len(lines))
    return found


def _with_status(lines: list[str], status: str) -> list[str]:
    """``lines`` with their status line reading ``status``, added under the heading where
    they hold none."""
    out, done = [], False
    for line in lines:
        if not done and STATUS.match(line):
            out.append(f"**Status:** {status}")
            done = True
        else:
            out.append(line)
    if not done:
        out[1:1] = ["", f"**Status:** {status}"]
    return out


def _plan_lines(text: str) -> list[str]:
    """A plan section from a file: its ``## Plan`` heading first, added where it has none."""
    lines = text.replace("\r\n", "\n").strip("\n").split("\n")
    if lines[0].rstrip() != HEADING:
        lines = [HEADING, "", *lines]
    fenced = _fenced(lines)
    stray = next(
        (line for i, line in enumerate(lines) if i and line.startswith("## ") and not fenced[i]),
        None,
    )
    if stray:
        raise PlanError(
            f"the file holds {stray.strip()!r} beside the plan: a plan section holds no `## ` "
            "heading but its own, and a whole body goes by `write --body`, before acceptance"
        )
    return lines


def _entry_end(lines: Sequence[str], at: int) -> int:
    """Where the entry at ``at`` ends: its body is every blank or indented line after it up
    to the next unindented one, the blank lines before that left out."""
    end = at + 1
    for k in range(at + 1, len(lines)):
        if lines[k].strip() and not lines[k].startswith((" ", "\t", ">")):
            break
        if lines[k].strip():
            end = k + 1
    return end


# --- the accepted-plan check ---------------------------------------------------------------


def _ticked(old: str, new: str) -> bool:
    before, after = BOX.match(old), BOX.match(new)
    return bool(
        before and after and before.group(2) == " " and after.group(2) in "xX"
        and before.group(1) == after.group(1) and before.group(3) == after.group(3)
    )  # fmt: skip


def _reference(line: str) -> str | None:
    found = re.match(r"^- (?:Watch, named|Filed): (\S+)", line)
    return found.group(1) if found else None


def reworded(
    old: Sequence[str], new: Sequence[str], closed: Callable[[str], bool] = lambda _: False
) -> str | None:
    """The first line of the accepted plan ``old`` that ``new`` rewords or drops, or None.

    ``new`` holds every line of ``old`` in order, but for what § Developer rules allows: a
    box ticked; a line reading ``none`` that gives way; a ``Watch:`` line or ``Not filed:``
    entry, with the body below it, for each filing ``new`` adds of its kind (``Watch, named:``
    or ``Filed:``), one apiece; a filing's line whose issue ``closed`` says is closed as not
    planned. Lines may be added anywhere. The status line stands as it is."""
    filings = [line for line in new if _reference(line) and line not in old]
    spare = {
        "- Watch: ": sum(line.startswith("- Watch, named:") for line in filings),
        "- Not filed: ": sum(line.startswith("- Filed:") for line in filings),
    }
    j = skip_to = 0
    for i, line in enumerate(old):
        if i < skip_to or not line.strip():
            continue
        match = next(
            (k for k in range(j, len(new)) if new[k] == line or _ticked(line, new[k])), None
        )
        if match is not None:
            j = match + 1
            continue
        if line.strip() == "none":
            continue
        lead = next(  # each new filing gives way to one line of its kind
            (lead for lead in spare if line.startswith(lead)), None
        )
        if lead and spare[lead]:
            spare[lead] -= 1
            skip_to = _entry_end(old, i)
            continue
        reference = _reference(line)
        if reference and closed(reference):
            continue
        return line
    return None


# --- GitHub ------------------------------------------------------------------------------


def gh(*args: str, cwd: Path, timeout: float | None = CALL_SECONDS) -> str:
    """``gh``'s output, or a ``PlanError`` saying why it gave none."""
    command = " ".join(args[:2])
    try:
        result = subprocess.run(
            ["gh", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            cwd=cwd,
            timeout=timeout,
        )
    except FileNotFoundError as error:
        raise PlanError("gh is not installed") from error
    except subprocess.TimeoutExpired as error:
        raise PlanError(f"gh {command} gave no answer in {timeout} s") from error
    if result.returncode != 0:
        raise PlanError(f"gh {command} failed: {result.stderr.strip()}")
    return result.stdout


def read(issue: int, cwd: Path) -> str:
    return json.loads(gh("issue", "view", str(issue), "--json", "body", cwd=cwd))["body"]


def title(reference: str, cwd: Path) -> str:
    found = _REFERENCE.match(reference)
    if not found:
        raise PlanError(f"{reference!r} is no issue reference: #<M> or <owner>/<name>#<M>")
    repo = ["--repo", found.group(1)] if found.group(1) else []
    printed = gh("issue", "view", found.group(2), *repo, "--json", "title", cwd=cwd)
    return json.loads(printed)["title"]


def closed_not_planned(reference: str, cwd: Path) -> bool:
    found = _REFERENCE.match(reference)
    if not found:
        return False
    repo = ["--repo", found.group(1)] if found.group(1) else []
    printed = gh("issue", "view", found.group(2), *repo, "--json", "state,stateReason", cwd=cwd)
    state = json.loads(printed)
    return state.get("state") == "CLOSED" and state.get("stateReason") == "NOT_PLANNED"


def edit(issue: int, body: str, cwd: Path) -> str:
    """Write ``body`` to the issue; where the edit fails, read it back to say whether it
    landed."""
    with tempfile.TemporaryDirectory() as scratch:
        path = Path(scratch) / "body.md"
        path.write_bytes(body.encode("utf-8"))
        try:
            gh("issue", "edit", str(issue), "--body-file", str(path), cwd=cwd, timeout=None)
        except PlanError as error:
            try:
                landed = read(issue, cwd) == body
            except PlanError as unread:
                raise PlanError(
                    f"{error}; reading the issue back failed too ({unread}): read #{issue} "
                    "before writing again"
                ) from error
            if not landed:
                raise PlanError(f"nothing written: {error}") from error
            return "written, though gh reported a failure: the body reads as sent"
    return "written"


# --- the operations ------------------------------------------------------------------------


def today() -> str:
    return datetime.date.today().isoformat()


def need(plan: Plan | None) -> Plan:
    if plan is None:
        raise PlanError(
            "no plan to change: the issue has no ## Plan with a status; "
            "`lifecycle plan <N> write <file>` writes one"
        )
    return plan


def write(
    plan: Plan | None,
    body: str,
    text: str,
    whole: bool = False,
    status: str | None = None,
) -> str:
    """The body with ``text`` as its plan section, or as the whole body where ``whole``,
    the plan's status the issue's own, or ``status`` where it is given."""
    if whole:
        if plan and plan.accepted:
            raise PlanError(
                f"the plan was accepted {plan.accepted}: write its section, not the whole body"
            )
        new = parse(text)
        if new is None:
            raise PlanError("the file holds no ## Plan with a status line")
        keep = status or (plan.status if plan else "proposed")
        crlf = plan.crlf if plan else "\r\n" in body
        return Plan(new.head, _with_status(new.lines, keep), new.tail, crlf).body()
    lines = _plan_lines(text)
    if plan is None:
        cut = _cut(body)
        head, tail = (cut[0], cut[2]) if cut else (body.replace("\r\n", "\n").split("\n"), [])
        while head and not head[-1].strip():
            head.pop()
        fresh = Plan([*head, ""], [], tail, "\r\n" in body)
        return fresh.body(_with_status(lines, status or "proposed"))
    return plan.body(_with_status(lines, status or plan.status))


def answer(plan: Plan | None, row: int, letter: str, why: str) -> list[str]:
    plan = need(plan)
    if plan.accepted:
        raise PlanError(
            f"the plan was accepted {plan.accepted}: an answer now is a departure "
            "(lifecycle plan <N> add departure)"
        )
    lines = list(plan.lines)
    for i, line in enumerate(lines):
        found = DROW.match(line)
        if found and int(found.group(1)) == row:
            if f"({letter})" not in line:
                raise PlanError(f"D{row} has no option ({letter})")
            cut = re.search(r" — (?:recommended|picked) [A-Z]\b", line)
            if not cut:
                raise PlanError(f"D{row} holds no `— recommended <letter>` to answer")
            lines[i] = f"{line[: cut.start()]} — picked {letter}: {why.strip()}"
            return lines
    raise PlanError(f"the plan has no D{row}")


def accept(plan: Plan | None, date: str) -> list[str]:
    plan = need(plan)
    if plan.accepted:
        raise PlanError(f"the plan was accepted {plan.accepted} already")
    if not plan.marked:
        raise PlanError("the plan round has not run: its status carries no round's mark")
    lines = []
    for line in plan.lines:
        found = _RECOMMENDED.search(line) if DROW.match(line) else None
        if found:
            reason = f": {found.group(2)}" if found.group(2) else ""
            line = f"{line[: found.start()]} — picked {found.group(1)} at go{reason}"
        lines.append(line)
    return _with_status(lines, f"accepted {date}")


def tick(plan: Plan | None, body: str, names: Sequence[str]) -> tuple[str, list[str]]:
    """The body with each box ``names`` names ticked, and what was ticked already: the plan's
    boxes, or on an issue with no plan, from before the plan round, the ticket's own."""
    if plan is None:
        if _cut(body) is not None:  # a capture's template plan: its boxes are the slot's
            need(plan)
        plan = Plan([], body.replace("\r\n", "\n").split("\n"), [], "\r\n" in body)
    lines = list(plan.lines)
    boxes = [i for i, line in enumerate(lines) if BOX.match(line)]
    already = []
    for name in names:
        found = [i for i in boxes if name.casefold() in lines[i].casefold()]
        if not found:
            raise PlanError(f"no box names {name!r}")
        if len(found) > 1:
            listed = "; ".join(lines[i].strip() for i in found)
            raise PlanError(f"{name!r} names {len(found)} boxes: {listed}")
        box = BOX.match(lines[found[0]])
        assert box is not None
        if box.group(2) != " ":
            already.append(lines[found[0]].strip())
            continue
        lines[found[0]] = f"{box.group(1)}x{box.group(3)}"
    return plan.body(lines), already


def _append(lines: list[str], section: str, new: Sequence[str]) -> list[str]:
    """``lines`` with ``new`` at the end of ``section``, whose ``none`` gives way; a
    section the plan lacks is added at the template's place."""
    lines = list(lines)
    found = _sections(lines)
    if section not in found:
        later = [
            found[name][0] for name in SECTIONS[SECTIONS.index(section) + 1 :] if name in found
        ]
        at = min(later) if later else len(lines)
        while at > 0 and not lines[at - 1].strip():
            at -= 1
        lines[at:at] = ["", f"### {section}"]
        found = _sections(lines)
    start, end = found[section]
    part = lines[start:end]
    trailing = 0
    while len(part) > 1 and not part[-1].strip():
        part.pop()
        trailing += 1
    content = [line for line in part[1:] if line.strip()]
    if all(line.strip() == "none" for line in content):
        part, content = part[:1], []
    lines[start:end] = [*part, *([] if content else [""]), *new, *[""] * trailing]
    return lines


def add(plan: Plan | None, kind: str, text: str, body: str = "") -> list[str]:
    plan = need(plan)
    if kind not in KINDS:
        raise PlanError(f"{kind!r} is no kind: {', '.join(KINDS)}")
    if kind == "taken" and plan.accepted:
        raise PlanError(f"the plan was accepted {plan.accepted}: a choice now is taken-after-go")
    if kind in ("taken-after-go", "departure") and not plan.accepted:
        fits = "taken" if kind == "taken-after-go" else "a change to the plan itself (write)"
        raise PlanError(f"the plan is not accepted yet: {kind} has no place; use {fits}")
    text = " ".join(text.split())
    if kind == "departure":
        return _append(plan.lines, "Departures", [f"- {text}"])
    new = [f"- {LEADS[kind]}{text}"]
    if body.strip():
        new += ["  " + line if line.strip() else "" for line in body.strip("\n").split("\n")]
    return _append(plan.lines, "Decisions", new)


def filed(plan: Plan | None, reference: str, words: str, named: str) -> list[str]:
    """The plan with the ``Watch:`` line or ``Not filed:`` entry ``words`` names replaced by
    its filing, titled ``named``."""
    plan = need(plan)
    lines = list(plan.lines)
    found = [
        i
        for i, line in enumerate(lines)
        if line.startswith(("- Watch: ", "- Not filed: ")) and words.casefold() in line.casefold()
    ]
    if not found:
        raise PlanError(f"no Watch: line or Not filed: entry names {words!r}")
    if len(found) > 1:
        raise PlanError(f"{words!r} names {len(found)} lines: name one")
    i = found[0]
    if lines[i].startswith("- Watch: "):
        lines[i] = f"- Watch, named: {reference} {named}"
        return lines
    lines[i : _entry_end(lines, i)] = [f"- Filed: {reference} {named}"]
    return lines


def confirm(plan: Plan | None, found: str, date: str) -> list[str]:
    """The head with *Root cause*'s ``**Hypothesis:**`` lead confirmed."""
    plan = need(plan)
    head, inside = list(plan.head), False
    for i, line in enumerate(head):
        if line.startswith("## "):
            inside = line.rstrip() == "## Root cause"
        elif inside and line.startswith("**Hypothesis:**"):
            head[i] = f"**Confirmed {date}:** {' '.join(found.split())}"
            return head
    raise PlanError("the issue's Root cause holds no **Hypothesis:** lead to confirm")


# --- what a session reads ------------------------------------------------------------------


def state(plan: Plan) -> dict:
    """The plan's state as a session continuing it reads it."""
    boxes = [BOX.match(line) for line in plan.lines]
    rows = [line for line in plan.lines if DROW.match(line)]
    mark = tally.read_mark(plan.status) if plan.marked else None
    return {
        "status": plan.status,
        "accepted": plan.accepted,
        "reviewed": tally.clarify_reviewed(mark) if mark else None,
        "open_boxes": [found.string.strip() for found in boxes if found and found.group(2) == " "],
        "ticked_boxes": sum(1 for found in boxes if found and found.group(2) != " "),
        "open_decisions": [row.strip() for row in rows if _RECOMMENDED.search(row)],
    }


def lines(found: dict) -> list[str]:
    out = [f"status: {found['status']}"]
    if found["reviewed"]:
        out.append(found["reviewed"])
    elif found["status"].startswith("proposed, plan round"):
        out.append(
            "the round's mark could not be read: render *Reviewed* from it by hand. One from "
            "before 0.14.0 carries a verdict and a count of findings: its required count is the "
            "folded and the disputed together, and a split verdict names the issue split off. "
            "One from 0.14.0 whose D… disputed names no kind is rendered as it stands."
        )
    out.append(f"boxes: {found['ticked_boxes']} ticked, {len(found['open_boxes'])} open")
    out += [f"  {box}" for box in found["open_boxes"]]
    if found["open_decisions"]:
        out.append(f"open decisions: {len(found['open_decisions'])}")
        out += [f"  {row}" for row in found["open_decisions"]]
    return out


# --- the one write -------------------------------------------------------------------------


def change(
    issue: int,
    cwd: Path,
    make: Callable[[Plan | None, str], str],
) -> str:
    """Read the issue, make the new body, hold an accepted plan to its lines, and write it."""
    body = read(issue, cwd)
    plan = parse(body)
    new = make(plan, body)
    if plan and plan.accepted:
        after = parse(new)
        if after is None:
            raise PlanError(f"nothing written: the change drops the plan accepted {plan.accepted}")
        if after.status != plan.status:
            raise PlanError(
                f"nothing written: the plan was accepted {plan.accepted}, and its status stands"
            )
        line = reworded(plan.lines, after.lines, lambda ref: closed_not_planned(ref, cwd))
        if line is not None:
            raise PlanError(
                f"nothing written: the plan was accepted {plan.accepted}, and this rewords or "
                f"drops its line: {line.strip()}; an accepted plan changes by `lifecycle plan "
                f"{issue} add departure`, by another `add`, a `tick` or a `filed`"
            )
    if new.replace("\r\n", "\n") == body.replace("\r\n", "\n"):
        return "nothing to change"
    return edit(issue, new, cwd)
