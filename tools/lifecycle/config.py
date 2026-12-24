"""A repository's ``.lifecycle.toml``: what the kit needs to know about it.

The file is hand-written settings. An unknown key is an error, so a typo fails loudly
instead of leaving a default in force.
"""

from __future__ import annotations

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
    """The nearest directory holding ``.lifecycle.toml``, from ``start`` up."""
    here = (start or Path.cwd()).resolve()
    for directory in (here, *here.parents):
        if (directory / FILE).is_file():
            return directory
    return None


def _check_keys(table: dict, schema: str, where: str) -> None:
    unknown = set(table) - _SCHEMA[schema]
    if unknown:
        raise ConfigError(f"{FILE}: unknown key {sorted(unknown)[0]!r} in {where}")


def _strings(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ConfigError(f"{FILE}: {where} must be a list of strings")
    return tuple(value)


def _text(value: object, where: str) -> str | None:
    """``value`` where it is text or absent: a branch written as a number, ``2.0``, would
    equal no branch's name, and every check that protects the branch would miss it."""
    if value is not None and not isinstance(value, str):
        raise ConfigError(f"{FILE}: {where} must be text in quotes, not {value!r}")
    return value


def parse(data: dict, root: Path) -> Config:
    _check_keys(data, "", "the top level")
    for section in ("branches", "board", "gate", "release", "review"):
        if section in data:
            if not isinstance(data[section], dict):
                raise ConfigError(f"{FILE}: [{section}] must be a table")
            _check_keys(data[section], section, f"[{section}]")
    branches = data.get("branches", {})
    board = data.get("board", {})
    gate = data.get("gate", {})
    release = data.get("release", {})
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
        integration=_text(branches.get("integration", "main"), "[branches] integration"),
        board_owner=_text(board.get("owner"), "[board] owner"),
        board_number=board.get("number"),
        gate=_strings(gate.get("commands", []), "[gate] commands"),
        release_workflow=_text(release.get("workflow"), "[release] workflow") or None,
        lenses=lenses,
    )


def load(start: Path | None = None) -> Config | None:
    """The repository's settings, or None when it has no ``.lifecycle.toml``."""
    root = find_root(start)
    if root is None:
        return None
    try:
        data = tomllib.loads((root / FILE).read_text(encoding="utf-8"))
    except ValueError as error:  # a syntax error, or bytes that are not UTF-8
        raise ConfigError(f"{FILE}: {error}") from error
    return parse(data, root)
