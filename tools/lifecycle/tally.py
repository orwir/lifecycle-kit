"""A review round's tally, counted from each return's ``Required:`` line and the developer's
outcome per required finding: the plan round's mark and both briefs' *Reviewed* lines.

The developer decides each outcome — a fix, a dispute and its kind, the private route, or the
same defect another return reports — and this module only counts: every required id gets one
outcome, a defect two returns report counts once, and disputes on evidence stay apart from
disputes on scope. The lines it writes are the grammar of ``task_review.md`` § The plan round,
step 4, and of both briefs' *Reviewed*, which show a worked example of them.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

KINDS = ("evidence", "scope")
GUARDS = {"off": "(read-only guard off)", "pasted": "(pasted)"}
#: How the plan round's mark names a reviewer launched without the guard, or pasted.
MARK_GUARDS = {"off": "(no guard)", "pasted": "(pasted)"}

_REQUIRED = re.compile(r"^Required:\s*(?:(none)|(\d+)\s*\(([^)]*)\))\s*$")
_DISPUTE = re.compile(r"^D(\d+):(evidence|scope)$")
_MARK = re.compile(
    r"^proposed, plan round (?P<date>\d{4}-\d{2}-\d{2})(?: (?P<guard>\(no guard\)|\(pasted\)))?: "
    r"(?:(?P<none>nothing required)|(?P<r>\d+) required, (?P<f>\d+) folded"
    r"(?P<disputed>(?:, (?:D\d+(?:, D\d+)*) disputed on (?:evidence|scope))*))"
    r"(?:; also (?P<also>(?:D\d+(?:, D\d+)*) disputed on (?:evidence|scope)"
    r"(?:, (?:D\d+(?:, D\d+)*) disputed on (?:evidence|scope))*))?"
    r"(?:; split off #(?P<split>\d+))?$"
)
_GROUP = re.compile(r"((?:D\d+)(?:, D\d+)*) disputed on (evidence|scope)")


class TallyError(Exception):
    pass


def required(line: str) -> tuple[str, ...]:
    """The ids a return's ``Required:`` line lists, its count held to them."""
    found = _REQUIRED.match(line.strip())
    if not found:
        raise TallyError(f"not a Required: line: {line.strip()!r}")
    if found.group(1):
        return ()
    ids = tuple(part.strip() for part in found.group(3).split(",") if part.strip())
    if int(found.group(2)) != len(ids):
        raise TallyError(f"{line.strip()!r} counts {found.group(2)} but lists {len(ids)}")
    if len(set(ids)) != len(ids):
        raise TallyError(f"{line.strip()!r} lists an id twice")
    return ids


def dispute(value: str) -> tuple[int, str]:
    """A dispute as ``D<n>:<evidence | scope>``."""
    found = _DISPUTE.match(value.strip())
    if not found:
        raise TallyError(f"{value!r} is no dispute: D<n>:evidence or D<n>:scope")
    return int(found.group(1)), found.group(2)


def _disputes(found: Iterable[tuple[int, str]]) -> str:
    """Disputes in plain words, evidence before scope: ``D1, D3 disputed on evidence``."""
    found = sorted(found)
    groups = []
    for kind in KINDS:
        numbers = [f"D{n}" for n, of in found if of == kind]
        if numbers:
            groups.append(f"{', '.join(numbers)} disputed on {kind}")
    return ", ".join(groups)


def _plural(count: int, word: str, many: str | None = None) -> str:
    return f"{count} {word if count == 1 else many or word + 's'}"


@dataclass
class Round:
    """The outcomes of one round: what the brief's *Reviewed* and the plan's mark carry."""

    required: int = 0
    done: int = 0
    disputed: list[tuple[int, str]] = field(default_factory=list)
    private: list[str] = field(default_factory=list)
    also: list[tuple[int, str]] = field(default_factory=list)


def _also(values: Sequence[str]) -> list[tuple[int, str]]:
    return [dispute(value) for value in values]


def _check_numbers(found: Round) -> None:
    numbers = [n for n, _ in found.disputed + found.also]
    twice = sorted({n for n in numbers if numbers.count(n) > 1})
    if twice:
        raise TallyError(f"D{twice[0]} is given twice: each dispute is one D-row")


def plan_round(line: str, outcomes: Sequence[str], also: Sequence[str] = ()) -> Round:
    """The plan round: one return, each required id ``folded`` or ``D<n>:<kind>``."""
    ids = required(line)
    given: dict[str, str] = {}
    for value in outcomes:
        name, sep, outcome = value.partition("=")
        if not sep:
            raise TallyError(f"{value!r} is no outcome: <id>=<folded | D<n>:<kind>>")
        if name not in ids:
            raise TallyError(f"{name} is not among the required ids ({', '.join(ids) or 'none'})")
        if name in given:
            raise TallyError(f"{name} is given two outcomes")
        given[name] = outcome.strip()
    missing = [name for name in ids if name not in given]
    if missing:
        raise TallyError(f"no outcome for {', '.join(missing)}: each required finding needs one")
    found = Round(required=len(ids), also=_also(also))
    for name in ids:
        outcome = given[name]
        if outcome == "folded":
            found.done += 1
        elif outcome.startswith("D"):
            found.disputed.append(dispute(outcome))
        else:
            raise TallyError(f"{name}={outcome}: a plan round's outcome is folded or D<n>:<kind>")
    _check_numbers(found)
    return found


def mark(date: str, found: Round, split: int | None = None, guard: str | None = None) -> str:
    """The plan's status once its round has run, as ``task_review.md`` § The plan round,
    step 4, writes it."""
    text = f"proposed, plan round {date}"
    if guard:
        text += f" {MARK_GUARDS[guard]}"
    if not found.required:
        text += ": nothing required"
    else:
        text += f": {found.required} required, {found.done} folded"
        if found.disputed:
            text += f", {_disputes(found.disputed)}"
    if found.also:
        text += f"; also {_disputes(found.also)}"
    if split:
        text += f"; split off #{split}"
    return text


@dataclass(frozen=True)
class Mark:
    """A plan round's mark, read back."""

    date: str
    guard: str | None
    found: Round
    split: int | None


def read_mark(status: str) -> Mark | None:
    """The mark in a plan's status, or None where it is in an older shape or none."""
    found = _MARK.match(status.strip())
    if not found:
        return None
    guard = {"(no guard)": "off", "(pasted)": "pasted"}.get(found.group("guard") or "")
    disputed, also = _numbers(found.group("disputed")), _numbers(found.group("also"))
    count = 0 if found.group("none") else int(found.group("r"))
    done = 0 if found.group("none") else int(found.group("f"))
    split = int(found.group("split")) if found.group("split") else None
    return Mark(found.group("date"), guard, Round(count, done, disputed, [], also), split)


def _numbers(text: str | None) -> list[tuple[int, str]]:
    """The disputes a mark's words name, back as ``(n, kind)``."""
    return [
        (int(number[1:]), kind)
        for numbers, kind in _GROUP.findall(text or "")
        for number in numbers.split(", ")
    ]


def clarify_reviewed(read: Mark) -> str:
    """The Clarify brief's *Reviewed* line, from the plan round's mark."""
    who = "the reviewer" + (f" {GUARDS[read.guard]}" if read.guard else "")
    found = read.found
    if not found.required:
        text = f"{who} asked for no required change"
    else:
        text = f"{who} asked for {_plural(found.required, 'required change')}: "
        if not found.disputed:
            text += "all are in the plan"
        else:
            parts = [f"{found.done} in the plan"] if found.done else []
            text += ", ".join([*parts, _disputes(found.disputed)])
    if found.also:
        text += f"; also {_disputes(found.also)}"
    if read.split:
        text += f"; split off #{read.split}"
    return f"**Reviewed:** {text}"


def _lens_outcomes(
    returns: Sequence[str], outcomes: Sequence[str]
) -> tuple[list[str], dict[tuple[str, str], str]]:
    """Each lens, in the order given, and each required ``(lens, id)``'s outcome. A lens
    given twice made a second pass: its second return's ids count with its first's, an id
    both list once."""
    lenses: list[str] = []
    ids: list[tuple[str, str]] = []
    for value in returns:
        lens, sep, line = value.partition(":")
        lens = lens.strip()
        if not sep or not lens:
            raise TallyError(f"{value!r} is no return: <lens>: <its Required: line>")
        if lenses.count(lens) == 2:
            raise TallyError(f"the {lens} lens is given three returns: a pass has no third")
        lenses.append(lens)
        ids += [(lens, name) for name in required(line) if (lens, name) not in ids]
    given: dict[tuple[str, str], str] = {}
    for value in outcomes:
        key, sep, outcome = value.partition("=")
        lens, _, name = key.partition(":")
        if not sep or not name:
            raise TallyError(f"{value!r} is no outcome: <lens>:<id>=<outcome>")
        if (lens, name) not in ids:
            raise TallyError(f"{lens}:{name} is not among the required ids the returns list")
        if (lens, name) in given:
            raise TallyError(f"{lens}:{name} is given two outcomes")
        given[(lens, name)] = outcome.strip()
    missing = [f"{lens}:{name}" for lens, name in ids if (lens, name) not in given]
    if missing:
        raise TallyError(f"no outcome for {', '.join(missing)}: each required finding needs one")
    return lenses, given


def _work_round(given: dict[tuple[str, str], str], also: Sequence[str]) -> Round:
    """The work round: each required ``<lens>:<id>`` ``fixed``, ``D<n>:<kind>``,
    ``private:<channel and link>``, or ``same:<lens>:<id>``, the same defect another return
    reports, which counts once, under that one."""
    found = Round(also=_also(also))
    for (lens, name), outcome in given.items():
        if outcome.startswith("same:"):
            other = tuple(outcome.removeprefix("same:").split(":", 1))
            if len(other) != 2 or other not in given:
                raise TallyError(f"{lens}:{name}={outcome} names no required id the returns list")
            if given[other].startswith("same:") or other == (lens, name):
                raise TallyError(f"{lens}:{name}={outcome}: name the finding the outcome is on")
            continue
        found.required += 1
        if outcome == "fixed":
            found.done += 1
        elif outcome.startswith("private:") and outcome.removeprefix("private:").strip():
            found.private.append(outcome.removeprefix("private:").strip())
        elif outcome.startswith("D"):
            found.disputed.append(dispute(outcome))
        else:
            raise TallyError(
                f"{lens}:{name}={outcome}: a work round's outcome is fixed, D<n>:<kind>, "
                "private:<channel and link> or same:<lens>:<id>"
            )
    _check_numbers(found)
    return found


def _who(lenses: Sequence[str], guards: dict[str, str]) -> str:
    named = [lens + (f" {GUARDS[guards[lens]]}" if lens in guards else "") for lens in lenses]
    if len(named) == 1:
        return f"the {named[0]} reviewer"
    return f"the {', '.join(named[:-1])} and {named[-1]} reviewers"


def handback_reviewed(
    returns: Sequence[str],
    outcomes: Sequence[str],
    also: Sequence[str] = (),
    private: Sequence[str] = (),
    guards: Sequence[str] = (),
) -> str:
    """The hand-back brief's *Reviewed* line; a lens given two returns made a second pass."""
    given_lenses, given = _lens_outcomes(returns, outcomes)
    lenses = list(dict.fromkeys(given_lenses))
    second_pass = len(lenses) < len(given_lenses)
    marked: dict[str, str] = {}
    for value in guards:
        lens, sep, how = value.partition("=")
        if not sep or how not in GUARDS:
            raise TallyError(f"{value!r} is no guard: <lens>=off or <lens>=pasted")
        if lens not in lenses:
            raise TallyError(f"{lens} is not a lens the returns name")
        marked[lens] = how
    found = _work_round(given, also)
    who = _who(lenses, marked)
    if not found.required:
        text = f"{who} asked for no required fix"
    else:
        text = f"{who} asked for {_plural(found.required, 'required fix', 'required fixes')}"
        if second_pass:
            text += " over a second pass"
        if found.done == found.required:
            text += ": all made"
        else:
            parts = [f"{found.done} made"] if found.done else []
            if found.disputed:
                parts.append(_disputes(found.disputed))
            if found.private:
                sent = ", ".join(found.private)
                parts.append(f"{len(found.private)} reported privately ({sent})")
            text += ": " + ", ".join(parts)
    if found.also:
        text += f"; also {_disputes(found.also)}"
    others = [value.strip() for value in private if value.strip()]
    if others:
        count = _plural(len(others), "other finding")
        text += f"; {count} reported privately ({', '.join(others)})"
    return f"**Reviewed:** {text}"
