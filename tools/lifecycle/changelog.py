"""The kit's changelog style.

Each entry is one claim of at most ``CAP`` characters before its ``(#N)``, and a release
groups its entries once each under Added, Changed, Fixed and Removed, below a
``## [<version>] — <date>`` heading (``method/project_kickstart.md`` § CHANGELOG style).
``UPGRADING.md`` takes the same headings. A task's entries wait under ``## Unreleased`` at
the top until a release dates them.

A lone dash or a semicolon is how a second claim gets welded on, while a pair of dashes
encloses an aside, so an odd count of spaced dashes is the signal.
"""

from __future__ import annotations

import re

CAP = 120
GROUPS = ("Added", "Changed", "Fixed", "Removed")
#: The section a task's entries wait in, first in the file, until a release dates it.
UNRELEASED = "## Unreleased"

#: The release heading, and the bare ``## v<version>`` older releases were written with.
HEADING = re.compile(
    r"^## (?:\[(?P<dated>\d+\.\d+\.\d+)\] — \d{4}-\d{2}-\d{2}|v(?P<bare>\d+\.\d+\.\d+))\s*$"
)
_REF = re.compile(r"\s*\(#\d+(?:, #\d+)*\)$")
_DASH = re.compile(r"\s[-\N{EN DASH}\N{EM DASH}]\s")


def release_of(line: str) -> str | None:
    """The release a heading line opens, or None for any other line."""
    found = HEADING.match(line)
    return (found.group("dated") or found.group("bare")) if found else None


def entry_violations(entry: str) -> list[str]:
    """What breaks the style in one entry, given without its leading ``- ``."""
    ref = _REF.search(entry)
    claim = entry[: ref.start()] if ref else entry
    found = []
    if len(claim) > CAP:
        found.append(f"{len(claim)} characters, over the cap of {CAP}")
    if ";" in claim or len(_DASH.findall(claim)) % 2:
        found.append("a second claim welded on by a semicolon or a dash")
    return found


def violations(section: list[str]) -> list[str]:
    """What breaks the style in one release's lines, its heading left out."""
    found: list[str] = []
    seen: list[str] = []
    for line in section:
        if line.startswith("### "):
            group = line[4:].strip()
            if group not in GROUPS:
                found.append(f"{group}: not one of {', '.join(GROUPS)}")
            elif group in seen:
                found.append(f"{group}: a second block, where one per release collects them")
            seen.append(group)
        elif line.startswith("- "):
            if not seen:
                found.append(f"in no group: {line[2:]}")
            found.extend(f"{why}: {line[2:]}" for why in entry_violations(line[2:]))
    return found
