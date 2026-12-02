"""What a repository needs before its next task, cheap enough for every session start.

The method is served live from the installed kit, so a release reaches every repository at
once and asks nothing of one unless it breaks what the repository holds or fixes a recipe
the repository copied, which its ``UPGRADING.md`` step says. Each finding names its fix.
Every check is offline: nothing here asks the kit's remote.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from . import is_kit, kit_version
from . import release as _release
from . import tidy as _tidy
from .config import Config

NOTE = "note"
UPDATE_KIT = "update-kit"
REBASE = "rebase"
TIDY = "tidy"
UPDATE_COMMAND = (
    "`claude plugin marketplace update lifecycle-kit` and "
    "`claude plugin update lifecycle@lifecycle-kit`, then `/reload-plugins` in a running session"
)
#: What a repository's upgrade wrote before 1.0, which nothing reads now.
LOCK = ".lifecycle.lock"


@dataclass(frozen=True)
class Finding:
    level: str
    message: str
    #: The remedy: UPDATE_KIT, REBASE or TIDY, or None when it is the repository's to make.
    fix: str | None = None
    details: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict:
        return {
            "level": self.level,
            "message": self.message,
            "fix": self.fix,
            "details": list(self.details),
        }


def _leftovers(config: Config) -> list[Finding]:
    """The settings keys and the lock 1.0 dropped, which the config reads past: a repository
    not yet moved onto 1.0 still runs, and is told what to delete."""
    held = [*config.dropped, *([LOCK] if (config.root / LOCK).is_file() else [])]
    if not held:
        return []
    return [
        Finding(
            NOTE,
            "this repository holds what the kit no longer reads: its own task deletes them, "
            "by the step in the kit's UPGRADING.md (in the folder `lifecycle where` prints)",
            None,
            tuple(held),
        )
    ]


#: The branch the marketplace serves: the kit's default branch, which only a release moves.
SERVED = "origin/HEAD"


def _kit(config: Config, installed: str) -> list[Finding]:
    """The kit's own repository is the method's home. Its rounds run on the installed
    plugin, though, and its tasks on the integration branch."""
    return [*_served(config, installed), *_behind(config)]


def _served(config: Config, installed: str) -> list[Finding]:
    """Older than the release the marketplace serves, the rounds run skills that release
    replaced. Tasks land on the integration branch and a release fast-forwards the default
    branch, so the manifest there is the release: a bump still on the integration branch,
    or a tag a refused push left behind, is not one."""
    released = _git(config, "show", f"{SERVED}:.claude-plugin/plugin.json")
    try:
        version = str(json.loads(released)["version"]) if released else None
        behind = bool(version) and _release(installed) < _release(version)
    except (ValueError, KeyError, TypeError):
        return []
    if not behind:
        return []
    return [
        Finding(
            NOTE,
            f"the kit's latest release is {version} and the installed kit is "
            f"{installed}: the rounds run on {installed}'s skills until it is updated "
            f"({UPDATE_COMMAND})",
            UPDATE_KIT,
        )
    ]


#: A branch cut from the last release's tag to ship without what has landed since.
HOTFIX = "hotfix/"


def _behind(config: Config) -> list[Finding]:
    """A session's worktree is cut from the default branch, the last release, so until it
    takes what has landed since, a task would read code without it. A branch with a
    commit of its own, or a tree holding edits, is a task under way, which started on
    the integration branch and whose push rebases; a hotfix branch stays off it."""
    landed = f"origin/{config.integration}"
    missing = _count(config, f"HEAD..{landed}")
    if not missing or _count(config, f"{landed}..HEAD") != 0:
        return []
    branch = (_git(config, "rev-parse", "--abbrev-ref", "HEAD") or "").strip()
    if branch.startswith(HOTFIX) or _git(config, "status", "--porcelain") != "":
        return []
    return [
        Finding(
            NOTE,
            f"this branch is {missing} commit(s) behind {landed}, where the kit's tasks land: "
            f"before a task reads the code, `git fetch origin` and `git rebase {landed}`, "
            "then read AGENTS.md again",
            REBASE,
        )
    ]


def _count(config: Config, revisions: str) -> int | None:
    counted = _git(config, "rev-list", "--count", revisions)
    return int(counted) if counted and counted.strip().isdigit() else None


def _primary(config: Config, found: list[Finding]) -> list[Finding]:
    """A task that lands from a linked worktree moves ``origin``'s integration branch, which
    every checkout of the clone reads, and leaves the primary checkout's behind it: a
    session there reads its older AGENTS.md, and a worktree whose hooks point there runs its
    older hooks. Where this checkout is the primary one and the rebase note already sends it
    forward, one note is enough."""
    lag = _tidy.lag(config.root, config.integration)
    if lag.state != "behind":
        return []
    rebase = any(finding.fix == REBASE for finding in found)
    if rebase and lag.path is not None and _same(lag.path, config.root):
        return []
    return [
        Finding(
            NOTE,
            f"the primary checkout ({lag.path.as_posix()}) has {config.integration} "
            f"{lag.behind} commit(s) behind origin/{config.integration}: `lifecycle tidy` "
            "fast-forwards it; until then a session there reads its older AGENTS.md, and "
            "worktrees whose hooks point there run its older hooks",
            TIDY,
        )
    ]


def _same(one: Path, other: Path) -> bool:
    try:
        return one.samefile(other)
    except OSError:
        return False


def check(config: Config, installed: str | None = None) -> list[Finding]:
    installed = installed or kit_version()
    found = [*_leftovers(config), *(_kit(config, installed) if is_kit(config.root) else [])]
    return [*found, *_primary(config, found)]


def _git(config: Config, *args: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(config.root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return result.stdout if result.returncode == 0 else None
