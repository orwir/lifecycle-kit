"""The reviewers a work round's diff calls for: the base reviewer, which reads every diff,
and each lens one of whose ``review.lenses`` paths the diff touches.

A lens's paths are git pathspecs. The diff is the one the reviewers read, from the base to
the tree: committed on the branch or not, a rename counted on both sides, and a new file
git does not track yet but would. A lens with no paths never launches. A path git refuses
fails the run, naming the lens: read as untouched, it would silently drop the lens.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from .config import Config

BASE = "base"


class LensesError(Exception):
    """No base to read the diff from, or a lens path git refuses."""


@dataclass(frozen=True)
class Called:
    """A reviewer to launch, and the changed paths that called its lens (none for base)."""

    lens: str
    paths: tuple[str, ...] = ()


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _touched(root: Path, base: str, spec: str) -> list[str]:
    """The paths under ``spec`` the diff from ``base`` changes, and the untracked new ones."""
    found: list[str] = []
    for args in (
        ("diff", "--name-only", "--no-renames", "-z", base, "--", spec),
        ("ls-files", "--others", "--exclude-standard", "-z", "--", spec),
    ):
        result = _git(root, *args)
        if result.returncode != 0:
            raise LensesError(result.stderr.strip() or f"git {args[0]} failed")
        found += [path for path in result.stdout.split("\0") if path]
    return found


def lenses(config: Config, base: str) -> list[Called]:
    """``base`` first, then each lens the diff from ``base`` touches, by name."""
    if _git(config.root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}").returncode:
        raise LensesError(f"{base!r} is not a commit: name the base `lifecycle base` prints")
    called = [Called(BASE)]
    for name in sorted(config.lenses):
        paths: list[str] = []
        for spec in config.lenses[name].paths:
            try:
                touched = _touched(config.root, base, spec)
            except LensesError as error:
                raise LensesError(
                    f"[review.lenses.{name}] paths: git refuses {spec!r} ({error}); "
                    "fix or remove the path in .lifecycle.toml: until then no work round "
                    "launches its reviewers"
                ) from error
            paths += [path for path in touched if path not in paths]
        if paths:
            called.append(Called(name, tuple(sorted(paths))))
    return called
