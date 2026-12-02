"""A repository's ``.lifecycle.toml``: what the kit needs to know about it.

The file is hand-written settings. An unknown key is an error, so a typo fails loudly
instead of leaving a default in force. A key an older kit read is read past instead, so a
repository not yet moved onto the release that dropped it still runs, and ``doctor`` names
it with the ``UPGRADING.md`` step that deletes it.
"""

from __future__ import annotations

import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

FILE = ".lifecycle.toml"

_SCHEMA: dict[str, set[str]] = {
    "": {"branches", "board", "gate", "release", "review"},
    "branches": {"integration"},
    "board": {"owner", "number"},
    "gate": {"commands"},
    "release": {"workflow"},
    "review": {"lenses"},
    "lens": {"paths", "read"},
}
#: The keys 1.0 dropped, by the table they sit in ("" for the top level): read past, and
#: listed in ``Config.dropped`` for ``doctor``.
DROPPED: dict[str, set[str]] = {
    "": {"context", "guides", "suite", "templates"},
    "branches": {"protected"},
    "gate": {"targeted"},
    "review": {"allow"},
}
#: The lens reviewers beside base, as the method's task.md names them.
LENSES = {"person-facing", "model-facing"}


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Lens:
    """A lens reviewer's settings: the git pathspecs whose change calls it, and what it reads."""

    paths: tuple[str, ...] = ()
    read: tuple[str, ...] = ()


@dataclass(frozen=True)
class Config:
    root: Path
    integration: str = "main"
    board_owner: str | None = None
    board_number: int | None = None
    gate: tuple[str, ...] = ()
    #: The workflow ``lifecycle release`` dispatches, by its file name.
    release_workflow: str | None = None
    #: The lens reviewers a diff may call beside base, by name.
    lenses: dict[str, Lens] = field(default_factory=dict)
    #: The dropped keys the file still holds, as ``[table]`` or ``[table] key``.
    dropped: tuple[str, ...] = ()

    def as_dict(self) -> dict:
        return {
            "root": str(self.root),
            "branches": {"integration": self.integration},
            "board": {"owner": self.board_owner, "number": self.board_number},
            "gate": {"commands": list(self.gate)},
            "release": {"workflow": self.release_workflow},
            "review": {
                "lenses": {
                    name: {"paths": list(lens.paths), "read": list(lens.read)}
                    for name, lens in self.lenses.items()
                }
            },
        }


def find_root(start: Path | None = None) -> Path | None:
    """The nearest directory holding ``.lifecycle.toml``, else the git top level."""
    here = (start or Path.cwd()).resolve()
    for directory in (here, *here.parents):
        if (directory / FILE).is_file():
            return directory
    result = subprocess.run(
        ["git", "-C", str(here), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    return Path(result.stdout.strip()) if result.returncode == 0 else None


def _check_keys(table: dict, schema: str, where: str) -> list[str]:
    """The dropped keys ``table`` holds, named as ``doctor`` names them; an unknown one fails."""
    dropped = DROPPED.get(schema, set())
    unknown = set(table) - _SCHEMA[schema] - dropped
    if unknown:
        raise ConfigError(f"{FILE}: unknown key {sorted(unknown)[0]!r} in {where}")
    held = sorted(dropped.intersection(table))
    return [f"[{key}]" for key in held] if not schema else [f"[{schema}] {key}" for key in held]


def _strings(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ConfigError(f"{FILE}: {where} must be a list of strings")
    return tuple(value)


def parse(data: dict, root: Path) -> Config:
    dropped = _check_keys(data, "", "the top level")
    for section in ("branches", "board", "gate", "release", "review"):
        if section in data:
            if not isinstance(data[section], dict):
                raise ConfigError(f"{FILE}: [{section}] must be a table")
            dropped += _check_keys(data[section], section, f"[{section}]")
    branches = data.get("branches", {})
    board = data.get("board", {})
    gate = data.get("gate", {})
    lenses = {}
    review_lenses = data.get("review", {}).get("lenses", {})
    if not isinstance(review_lenses, dict):
        raise ConfigError(f"{FILE}: [review.lenses] must be a table")
    for name, table in review_lenses.items():
        if name not in LENSES:
            raise ConfigError(f"{FILE}: unknown lens {name!r}; the method's are {sorted(LENSES)}")
        if not isinstance(table, dict):
            raise ConfigError(f"{FILE}: [review.lenses.{name}] must be a table")
        _check_keys(table, "lens", f"[review.lenses.{name}]")
        paths = _strings(table.get("paths", []), f"[review.lenses.{name}] paths")
        if not all(spec.strip() for spec in paths):
            raise ConfigError(f"{FILE}: [review.lenses.{name}] paths holds an empty path")
        lenses[name] = Lens(
            paths=paths,
            read=_strings(table.get("read", []), f"[review.lenses.{name}] read"),
        )
    if bool(board.get("owner")) != bool(board.get("number")):
        raise ConfigError(f"{FILE}: [board] needs both owner and number")
    return Config(
        root=root,
        integration=branches.get("integration", "main"),
        board_owner=board.get("owner"),
        board_number=board.get("number"),
        gate=_strings(gate.get("commands", []), "[gate] commands"),
        release_workflow=data.get("release", {}).get("workflow") or None,
        lenses=lenses,
        dropped=tuple(dropped),
    )


def load(start: Path | None = None) -> Config | None:
    """The repository's settings, or None when it has no ``.lifecycle.toml``."""
    root = find_root(start)
    if root is None or not (root / FILE).is_file():
        return None
    try:
        data = tomllib.loads((root / FILE).read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"{FILE}: {error}") from error
    return parse(data, root)
