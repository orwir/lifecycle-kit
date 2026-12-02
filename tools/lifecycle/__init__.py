"""The lifecycle kit's mechanics: the one ``lifecycle`` command.

Any agent, a git hook, CI or a person runs it; the assistant plugins only call it.
Standard library only, Python 3.11 or later, so it runs wherever a repository does.
"""

from __future__ import annotations

import json
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parents[2]
METHOD = KIT_ROOT / "method"
_MANIFEST = Path(".claude-plugin") / "plugin.json"


def _manifest(root: Path) -> Path | None:
    """The plugin manifest under ``root``, or None where it has none."""
    return root / _MANIFEST if (root / _MANIFEST).is_file() else None


def _read_manifest(root: Path) -> dict:
    manifest = _manifest(root)
    if manifest is None:
        raise FileNotFoundError(f"no plugin manifest in {root}")
    return json.loads(manifest.read_text(encoding="utf-8"))


def kit_version() -> str:
    """The kit's release, read from the plugin manifest."""
    return _read_manifest(KIT_ROOT)["version"]


def is_kit(root: Path) -> bool:
    """Whether ``root`` is a checkout of the kit itself, whose ``method/`` is the canonical
    method: its manifest names the plugin this kit is, whichever
    copy of the kit is running (a plugin cache or the checkout)."""
    manifest = _manifest(root)
    if not (root / "method").is_dir() or manifest is None:
        return False
    try:
        name = json.loads(manifest.read_text(encoding="utf-8")).get("name")
    except (OSError, ValueError, AttributeError):
        return False
    return name == _read_manifest(KIT_ROOT)["name"]


def release(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))
