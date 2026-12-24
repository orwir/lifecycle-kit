"""The kit starts git, gh and Python from PATH, never from the folder it runs in: on Windows
a checkout under review could hold programs by those names, and one that ran would leave no
sign."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest
from lifecycle import program

ROOT = Path(__file__).resolve().parents[1]
#: A folder no system can look into, its name being too long.
UNREADABLE = os.path.abspath("x" * 300)
#: Whether cmd skips the current folder, set or not.
SKIPS = "NoDefaultCurrentDirectoryInExePath"


def test_a_program_is_found_on_path_and_not_in_the_current_folder(tmp_path, monkeypatch):
    here, there = tmp_path / "here", tmp_path / "there"
    for folder in (here, there):
        folder.mkdir()
        (folder / "git.exe").touch()
    (here / "gh.exe").touch()
    monkeypatch.chdir(here)
    monkeypatch.setenv("PATH", os.pathsep.join(["", ".", UNREADABLE, str(there)]))
    assert program._on_path("git") == str(there / "git.exe")
    with pytest.raises(FileNotFoundError, match="not found on PATH: 'gh'"):
        program._on_path("gh")


@pytest.mark.skipif(os.name != "nt", reason="only Windows looks in the current folder first")
def test_a_git_in_the_current_folder_never_runs(tmp_path, monkeypatch):
    system = Path(os.environ["SYSTEMROOT"], "System32")
    shutil.copy(system / "whoami.exe", tmp_path / "git.exe")
    monkeypatch.delenv(SKIPS, raising=False)
    monkeypatch.chdir(tmp_path)
    assert program.run("git", "--version").stdout.startswith("git version")


@pytest.mark.skipif(os.name != "nt", reason="the launcher for cmd and PowerShell")
def test_the_windows_launcher_runs_no_program_of_the_current_folder(tmp_path, monkeypatch):
    for name in ("where", "python", "py"):
        (tmp_path / f"{name}.bat").write_text("@echo planted\r\n", encoding="utf-8")
    monkeypatch.delenv(SKIPS, raising=False)
    launcher = ROOT / "bin" / "lifecycle.cmd"
    done = subprocess.run(
        [str(launcher), "where"], cwd=tmp_path, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr
    assert "planted" not in done.stdout and Path(done.stdout.strip()) == ROOT
