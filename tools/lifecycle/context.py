"""The always-on context: what an agent carries on every task, against the number a
repository keeps for it, so the text can grow only by a diff that raises the number.

Sizes are characters of the working tree, a CRLF counted as one, so the gate measures the
tree it is about to land and a Windows checkout counts what CI counts. A file a pathspec
under ``files`` matches counts whole; one only ``descriptions`` matches counts its front
matter, where a skill's or an agent's description lives, which an assistant lists in every
session.
"""

from __future__ import annotations

import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path


class ContextError(Exception):
    pass


@dataclass(frozen=True)
class Item:
    path: str
    size: int
    #: Whether the file counts whole, or only its front matter.
    whole: bool = True


@dataclass
class Report:
    items: list[Item]
    budget: int | None

    @property
    def total(self) -> int:
        return sum(item.size for item in self.items)

    @property
    def over(self) -> bool:
        return self.budget is None or self.total > self.budget

    def lines(self) -> list[str]:
        width = len(str(max((item.size for item in self.items), default=0)))
        out = [
            f"{item.size:>{width}}  {item.path}" + ("" if item.whole else " (front matter)")
            for item in self.items
        ]
        total = f"total: {self.total} characters"
        if self.budget is None:
            out.append(f"{total}, no budget: set [context] budget to {self.total}")
        elif self.total > self.budget:
            out.append(
                f"{total}, over the budget of {self.budget} by {self.total - self.budget}: "
                "cut the set, or raise [context] budget in the same diff"
            )
        else:
            out.append(f"{total}, budget {self.budget}: {self.budget - self.total} to spare")
        return out


def size(text: str) -> int:
    return len(text.replace("\r\n", "\n"))


def front_matter(text: str) -> str | None:
    """The block between a file's opening ``---`` line and the next, or None."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0].strip() != "---":
        return None
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
    return None if end is None else "\n".join(lines[1:end])


def matched(root: Path, spec: str) -> list[str]:
    """The files under ``spec`` git tracks or would track, as they stand in the tree."""
    listing = ("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", spec)
    result = subprocess.run(
        ["git", "-C", str(root), *listing],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if result.returncode != 0:
        raise ContextError(result.stderr.strip() or f"git ls-files failed on {spec!r}")
    paths = sorted({path for path in result.stdout.split("\0") if path})
    return [path for path in paths if (root / path).is_file()]


def measure(
    root: Path,
    files: Sequence[str],
    descriptions: Sequence[str] = (),
    budget: int | None = None,
) -> Report:
    whole: dict[str, None] = {}
    for spec in files:
        found = matched(root, spec)
        if not found:
            raise ContextError(f"[context] files: {spec!r} matches no file")
        whole.update(dict.fromkeys(found))
    listed: dict[str, None] = {}
    for spec in descriptions:
        found = matched(root, spec)
        if not found:
            raise ContextError(f"[context] descriptions: {spec!r} matches no file")
        listed.update(dict.fromkeys(path for path in found if path not in whole))
    items = [Item(path, size(_read(root, path))) for path in whole]
    for path in listed:
        block = front_matter(_read(root, path))
        if block is None:
            raise ContextError(
                f"[context] descriptions: {path} has no front matter; name only the files "
                "whose front matter the assistant lists"
            )
        items.append(Item(path, size(block), whole=False))
    return Report(items=items, budget=budget)


def _read(root: Path, path: str) -> str:
    return (root / path).read_text(encoding="utf-8", errors="replace")
