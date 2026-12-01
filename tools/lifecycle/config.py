"""A repository's ``.lifecycle.toml``: what the kit needs to know about it.

The file is hand-written settings; ``.lifecycle.lock`` beside it is what
``lifecycle upgrade`` writes. An unknown key is an error, so a typo fails loudly
instead of leaving a default in force.
"""

from __future__ import annotations

import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

FILE = ".lifecycle.toml"
#: The lens reviewers beside base, as the method's task_review.md names them.
LENSES = {"person-facing", "model-facing"}
#: The templates a project follows, each with the file it ports into, where the settings
#: name none. A repository that names any lists every template it follows.
DEFAULT_TEMPLATES = {
    "agents_template.md": "AGENTS.md",
    "contributing_template.md": "CONTRIBUTING.md",
    "issue_template_bug.md": ".github/ISSUE_TEMPLATE/bug.md",
    "issue_template_task.md": ".github/ISSUE_TEMPLATE/task.md",
    "pr_template.md": ".github/pull_request_template.md",
}

_SCHEMA: dict[str, set[str]] = {
    "": {
        "branches",
        "board",
        "context",
        "gate",
        "guides",
        "release",
        "review",
        "suite",
        "templates",
    },
    # protected: retired in 0.4.0 with the protected branch, read and ignored until the
    # Repositories: line removes it from each repository.
    "branches": {"integration", "protected"},
    "board": {"owner", "number"},
    "gate": {"commands", "targeted"},
    # path: retired in 0.8.0 with the copy of the method; read only to find a copy from
    # before it, which the next upgrade deletes. A later release stops reading it.
    "guides": {"path"},
    "release": {"workflow"},
    "review": {"allow", "lenses"},
    "suite": {"tests", "source", "command", "budget"},
    "context": {"files", "descriptions", "budget"},
    "lens": {"paths", "read"},
}


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Lens:
    paths: tuple[str, ...] = ()
    read: tuple[str, ...] = ()


@dataclass(frozen=True)
class Suite:
    """The test suite ``lifecycle suite`` measures: its roots and the source's, as git
    pathspecs, and optionally the command that runs it whole and the seconds it may take."""

    tests: tuple[str, ...]
    source: tuple[str, ...]
    command: str | None = None
    budget: float | None = None


@dataclass(frozen=True)
class Context:
    """The always-on context ``lifecycle context`` measures: git pathspecs of the files
    counted whole and of those counted by their front matter, and the characters they may
    hold."""

    files: tuple[str, ...]
    descriptions: tuple[str, ...] = ()
    budget: int | None = None


@dataclass(frozen=True)
class Config:
    root: Path
    integration: str = "main"
    board_owner: str | None = None
    board_number: int | None = None
    gate: tuple[str, ...] = ()
    targeted: str | None = None
    guides: str = "docs/guides"
    #: The workflow ``lifecycle release`` dispatches, by its file name.
    release_workflow: str | None = None
    reviewer_allow: tuple[str, ...] = ()
    lenses: dict[str, Lens] = field(default_factory=dict)
    templates: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_TEMPLATES))
    #: Whether ``templates`` is the repository's own ``[templates]``, not the defaults.
    templates_named: bool = False
    suite: Suite | None = None
    context: Context | None = None

    @property
    def guides_dir(self) -> Path:
        return self.root / self.guides

    def as_dict(self) -> dict:
        return {
            "root": str(self.root),
            "branches": {"integration": self.integration},
            "board": {"owner": self.board_owner, "number": self.board_number},
            "gate": {"commands": list(self.gate), "targeted": self.targeted},
            "guides": {"path": self.guides},
            "release": {"workflow": self.release_workflow},
            "review": {
                "allow": list(self.reviewer_allow),
                "lenses": {
                    name: {"paths": list(lens.paths), "read": list(lens.read)}
                    for name, lens in self.lenses.items()
                },
            },
            "templates": dict(self.templates),
            "suite": None
            if self.suite is None
            else {
                "tests": list(self.suite.tests),
                "source": list(self.suite.source),
                "command": self.suite.command,
                "budget": self.suite.budget,
            },
            "context": None
            if self.context is None
            else {
                "files": list(self.context.files),
                "descriptions": list(self.context.descriptions),
                "budget": self.context.budget,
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


def _check_keys(table: dict, schema: str, where: str) -> None:
    unknown = set(table) - _SCHEMA[schema]
    if unknown:
        raise ConfigError(f"{FILE}: unknown key {sorted(unknown)[0]!r} in {where}")


def _strings(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ConfigError(f"{FILE}: {where} must be a list of strings")
    return tuple(value)


def _templates(value: object) -> dict[str, str]:
    if not isinstance(value, dict):
        raise ConfigError(f"{FILE}: [templates] must be a table")
    if not value:
        raise ConfigError(
            f"{FILE}: [templates] is empty: omit the table to follow the project templates"
        )
    for name, target in value.items():
        if isinstance(target, dict):
            raise ConfigError(
                f"{FILE}: [templates] {name!r} is a table: quote each file name, "
                'as in "idea_gauntlet.md" = "AGENTS.md"'
            )
        if not isinstance(target, str) or not target.strip():
            raise ConfigError(f"{FILE}: [templates] {name!r} must name the file it ports into")
    return dict(value)


def _suite(table: dict) -> Suite:
    roots = {}
    for key in ("tests", "source"):
        if key not in table:
            raise ConfigError(f"{FILE}: [suite] needs {key}, the git pathspecs of its roots")
        roots[key] = _strings(table[key], f"[suite] {key}")
        if not roots[key] or not all(spec.strip() for spec in roots[key]):
            raise ConfigError(f"{FILE}: [suite] {key} names no root")
    command = table.get("command")
    if command is not None and (not isinstance(command, str) or not command.strip()):
        raise ConfigError(f"{FILE}: [suite] command must be the command that runs the suite")
    budget = table.get("budget")
    if budget is not None:
        if isinstance(budget, bool) or not isinstance(budget, int | float) or budget <= 0:
            raise ConfigError(f"{FILE}: [suite] budget must be a positive number of seconds")
        if command is None:
            raise ConfigError(f"{FILE}: [suite] budget needs command, the run it times")
    return Suite(
        tests=roots["tests"],
        source=roots["source"],
        command=command,
        budget=None if budget is None else float(budget),
    )


def _context(table: dict) -> Context:
    if "files" not in table:
        raise ConfigError(f"{FILE}: [context] needs files, the git pathspecs of its files")
    files = _strings(table["files"], "[context] files")
    descriptions = _strings(table.get("descriptions", []), "[context] descriptions")
    if not files or not all(spec.strip() for spec in files + descriptions):
        raise ConfigError(f"{FILE}: [context] names no file, or an empty pathspec")
    budget = table.get("budget")
    whole = isinstance(budget, int) and not isinstance(budget, bool)
    if budget is not None and (not whole or budget <= 0):
        raise ConfigError(f"{FILE}: [context] budget must be a positive whole number of characters")
    return Context(files=files, descriptions=descriptions, budget=budget)


def parse(data: dict, root: Path) -> Config:
    _check_keys(data, "", "the top level")
    for section in ("branches", "board", "context", "gate", "guides", "release", "review", "suite"):
        if section in data:
            if not isinstance(data[section], dict):
                raise ConfigError(f"{FILE}: [{section}] must be a table")
            _check_keys(data[section], section, f"[{section}]")
    branches = data.get("branches", {})
    board = data.get("board", {})
    gate = data.get("gate", {})
    review = data.get("review", {})
    lenses = {}
    for name, table in review.get("lenses", {}).items():
        if name not in LENSES:
            raise ConfigError(f"{FILE}: unknown lens {name!r}; the method's are {sorted(LENSES)}")
        _check_keys(table, "lens", f"[review.lenses.{name}]")
        paths = _strings(table.get("paths", []), f"[review.lenses.{name}] paths")
        if not all(spec.strip() for spec in paths):
            raise ConfigError(f"{FILE}: [review.lenses.{name}] paths holds an empty path")
        lenses[name] = Lens(
            paths=paths,
            read=_strings(table.get("read", []), f"[review.lenses.{name}] read"),
        )
    named = "templates" in data
    templates = _templates(data["templates"]) if named else dict(DEFAULT_TEMPLATES)
    if bool(board.get("owner")) != bool(board.get("number")):
        raise ConfigError(f"{FILE}: [board] needs both owner and number")
    return Config(
        root=root,
        integration=branches.get("integration", "main"),
        board_owner=board.get("owner"),
        board_number=board.get("number"),
        gate=_strings(gate.get("commands", []), "[gate] commands"),
        targeted=gate.get("targeted"),
        guides=data.get("guides", {}).get("path", "docs/guides"),
        release_workflow=data.get("release", {}).get("workflow") or None,
        reviewer_allow=_strings(review.get("allow", []), "[review] allow"),
        lenses=lenses,
        templates=templates,
        templates_named=named,
        suite=_suite(data["suite"]) if "suite" in data else None,
        context=_context(data["context"]) if "context" in data else None,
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
