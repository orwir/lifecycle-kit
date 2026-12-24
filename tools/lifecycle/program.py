"""The one way the kit starts ``git`` and ``gh``: found on PATH, never in the current folder.

Windows looks for a bare name in the current folder before PATH, and that folder can be a
checkout holding a ``git.exe`` of its own. ``bin/lifecycle.cmd`` holds the same for Python.
"""

from __future__ import annotations

import errno
import os
import subprocess
from pathlib import Path


def _on_path(name: str) -> str:
    # Not shutil.which: it looks in the current folder first too, from Python 3.12 on unless
    # the variable lifecycle.cmd sets is there, and Claude Code's hooks do not come by it.
    for folder in os.get_exec_path():
        path = Path(folder, f"{name}.exe")
        # isfile, unlike Path.is_file, reads a folder it may not look into as one without it.
        if path.is_absolute() and os.path.isfile(path):
            return str(path)
    raise FileNotFoundError(errno.ENOENT, "not found on PATH", name)


def run(
    name: str, *args: str, stdin: str | None = None, timeout: float | None = None
) -> subprocess.CompletedProcess:
    """``name`` run with ``args``, its output read as UTF-8, whatever its exit code."""
    return subprocess.run(
        [name, *args],
        executable=_on_path(name) if os.name == "nt" else None,
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=timeout,
    )
