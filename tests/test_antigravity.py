"""Antigravity plugin adapter invariants: manifest parity, hooks, reviewer agent and launchers."""

from __future__ import annotations

import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

import lifecycle
import pytest

ROOT = lifecycle.KIT_ROOT
ALLOWED_MANIFEST_KEYS = {
    "$schema",
    "name",
    "displayName",
    "display_name",
    "description",
    "version",
    "disabled",
    "logo",
    "suggestedPrompts",
    "suggested_prompts",
    "skills",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
WRITE_TOOLS = {
    "edit_file",
    "write_file",
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
    "Edit",
    "Write",
    "MultiEdit",
}


def _frontmatter(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path} missing YAML frontmatter"
    _, header, body = text.split("---\n", 2)
    return header, body


def test_antigravity_manifest_matches_schema_and_claude_manifest():
    claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    agy = json.loads((ROOT / ".antigravity-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert set(agy) <= ALLOWED_MANIFEST_KEYS
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", agy["name"])
    assert agy["disabled"] is False
    for key in ("name", "version", "repository", "license"):
        assert agy[key] == claude[key]
    prompts = agy.get("suggestedPrompts", [])
    assert 1 <= len(prompts) <= 3 and all(isinstance(p, str) and p.strip() for p in prompts)


def test_root_hooks_and_reviewer_hooks_match_antigravity_contract():
    root_hooks = json.loads((ROOT / "hooks.json").read_text(encoding="utf-8"))
    assert "hooks" not in root_hooks
    session_handlers = root_hooks["lifecycle"]["SessionStart"]
    assert isinstance(session_handlers, list) and len(session_handlers) == 1
    assert session_handlers[0]["command"] == '"./bin/lifecycle" hook agy-session-start'
    assert "PLUGIN_ROOT" not in session_handlers[0]["command"]

    reviewer_hooks = json.loads((ROOT / "hooks-reviewer.json").read_text(encoding="utf-8"))
    assert "hooks" not in reviewer_hooks
    groups = reviewer_hooks["lifecycle-reviewer-readonly"]["PreToolUse"]
    assert isinstance(groups, list) and len(groups) == 1
    assert groups[0]["matcher"] == "run_command"
    handlers = groups[0]["hooks"]
    assert len(handlers) == 1
    assert handlers[0]["command"] == '"./bin/lifecycle" hook agy-pre-command'
    assert "PLUGIN_ROOT" not in handlers[0]["command"]


def test_agents_json_and_antigravity_reviewer_frontmatter_and_body():
    agents_manifest = json.loads((ROOT / "agents.json").read_text(encoding="utf-8"))
    assert "reviewer" in agents_manifest.get("exclude", [])
    paths = [entry["path"] for entry in agents_manifest.get("entries", [])]
    assert "antigravity/agents" in paths

    reviewer_path = ROOT / "antigravity" / "agents" / "lifecycle-reviewer.md"
    header, body = _frontmatter(reviewer_path)
    assert re.search(r"^name:\s*lifecycle-reviewer\s*$", header, re.M)
    assert re.search(r"^subagent:\s*true\s*$", header, re.M)
    assert re.search(r"^mainAgent:\s*false\s*$", header, re.M)
    assert re.search(r"^model:\s*inherit\s*$", header, re.M)

    tools_block = header.split("tools:", 1)[1].split("hooks:", 1)[0]
    tools = re.findall(r"^\s+-\s+([A-Za-z0-9_.-]+)\s*$", tools_block, re.M)
    assert "read_file" in tools and "run_command" in tools
    assert not WRITE_TOOLS.intersection(tools)

    hook_refs = re.findall(r"^\s+-\s+(\S+)\s*$", header.split("hooks:", 1)[1], re.M)
    assert hook_refs == ["../../hooks-reviewer.json"]
    resolved_hook = (reviewer_path.parent / hook_refs[0]).resolve()
    assert resolved_hook == (ROOT / "hooks-reviewer.json").resolve()

    _, claude_body = _frontmatter(ROOT / "agents" / "reviewer.md")
    headings = lambda text: re.findall(r"^##\s+.+$", text, re.M)  # noqa: E731
    assert headings(body) == headings(claude_body)


def test_each_reviewer_definition_maps_a_level_or_says_it_inherits():
    """task_review.md § Terms *Launch*: each assistant's adapter maps a reviewer's level, and
    one whose assistant has no control says so, its reviewers inheriting the session's."""
    claude, _ = _frontmatter(ROOT / "agents" / "reviewer.md")
    assert re.findall(r"^effort:\s*(\S+)\s*$", claude, re.M) == ["xhigh"]
    agy, _ = _frontmatter(ROOT / "antigravity" / "agents" / "lifecycle-reviewer.md")
    assert not re.search(r"^effort:", agy, re.M)
    assert "inherit" in " ".join(re.findall(r"^#\s*(.*)$", agy, re.M))


def test_all_skills_meet_antigravity_frontmatter_and_size_limits():
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    assert len(skills) >= 7
    for skill in skills:
        raw = skill.read_bytes()
        assert len(raw) <= 24_000, f"{skill} exceeds 24 KB limit"
        header, _ = _frontmatter(skill)
        assert re.search(rf"^name:\s*{re.escape(skill.parent.name)}\s*$", header, re.M)
        assert re.search(r"^description:\s*\S", header, re.M)


def test_manifest_fallback_covers_antigravity_root_object_repo_and_missing(tmp_path, monkeypatch):
    agy_root = tmp_path / "agy"
    (agy_root / "method").mkdir(parents=True)
    (agy_root / ".antigravity-plugin").mkdir()
    (agy_root / ".antigravity-plugin" / "plugin.json").write_text(
        json.dumps(
            {
                "name": "lifecycle",
                "version": "2.3.4",
                "repository": "https://github.com/orwir/lifecycle-kit",
            }
        ),
        encoding="utf-8",
    )
    assert lifecycle.is_kit(agy_root)
    monkeypatch.setattr(lifecycle, "KIT_ROOT", agy_root)
    assert lifecycle.kit_version() == "2.3.4"
    assert lifecycle.kit_repository() == "orwir/lifecycle-kit"

    # Root plugin.json fallback with object-shaped repository.
    root_only = tmp_path / "root_only"
    (root_only / "method").mkdir(parents=True)
    (root_only / "plugin.json").write_text(
        json.dumps(
            {
                "name": "lifecycle",
                "version": "3.4.5",
                "repository": {
                    "type": "git",
                    "url": "https://github.com/orwir/lifecycle-kit.git",
                },
            }
        ),
        encoding="utf-8",
    )
    assert lifecycle.is_kit(root_only)
    monkeypatch.setattr(lifecycle, "KIT_ROOT", root_only)
    assert lifecycle.kit_version() == "3.4.5"
    assert lifecycle.kit_repository() == "orwir/lifecycle-kit"

    # Missing manifest returns False for is_kit and raises FileNotFoundError on reads.
    empty = tmp_path / "empty"
    (empty / "method").mkdir(parents=True)
    assert lifecycle.is_kit(empty) is False
    monkeypatch.setattr(lifecycle, "KIT_ROOT", empty)
    with pytest.raises(FileNotFoundError):
        lifecycle.kit_version()
    with pytest.raises(FileNotFoundError):
        lifecycle.kit_repository()


def test_bin_launcher_preserves_special_arguments_and_shim_exit_code(tmp_path):
    """Arguments with %VAR% / ^ (Windows) or $VAR / ^ (POSIX) arrive unmodified and shims
    preserve their exit code without cmd.exe double-parsing %*."""
    if os.name == "nt":
        # Invoke lifecycle.cmd from a batch caller so literal "%OS%" and "a^b x" reach %*
        # without an outer `cmd /c` pre-expanding %OS%; `call` on lines 7/15 would run a second
        # parse pass that expands %OS% -> Windows_NT and doubles ^ -> ^^.
        launcher = ROOT / "bin" / "lifecycle.cmd"
        caller = tmp_path / "caller.cmd"
        caller.write_text(f'@"{launcher}" config "%%OS%%" "a^b x"\r\n', encoding="utf-8")

        real = subprocess.run(
            [str(caller)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert real.returncode == 2
        assert "%OS%" in real.stderr and "a^b x" in real.stderr
        assert "a^^b" not in real.stderr

        # A .cmd python shim passes the version probe via `call` and tail-calls with its exit code.
        stub_dir = tmp_path / "shim"
        stub_dir.mkdir()
        (stub_dir / "python.cmd").write_text(
            "@echo off\r\n"
            'if "%~1"=="-c" exit /b 0\r\n'
            f'"{sys.executable}" -c "import sys; print(repr(sys.argv[1:])); sys.exit(42)" %*\r\n',
            encoding="utf-8",
        )
        env = dict(os.environ)
        env["PATH"] = f"{stub_dir};{env.get('PATH', '')}"
        shimmed = subprocess.run(
            [str(caller)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            check=False,
        )
        assert shimmed.returncode == 42
        assert "'%OS%'" in shimmed.stdout and "'a^b x'" in shimmed.stdout
    else:
        real = subprocess.run(
            [str(ROOT / "bin" / "lifecycle"), "config", "$HOME", "a^b"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert real.returncode == 2
        assert "$HOME" in real.stderr and "a^b" in real.stderr

        stub_dir = tmp_path / "shim"
        stub_dir.mkdir()
        shim = stub_dir / "python3"
        shim.write_text(
            f'#!/bin/sh\nif [ "$1" = "-c" ]; then exit 0; fi\n'
            f'exec "{sys.executable}" -c "import sys; print(repr(sys.argv[1:])); sys.exit(42)" '
            f'"$@"\n',
            encoding="utf-8",
        )
        shim.chmod(shim.stat().st_mode | stat.S_IXUSR)
        env = dict(os.environ)
        env["PATH"] = f"{stub_dir}:{env.get('PATH', '')}"
        shimmed = subprocess.run(
            [str(ROOT / "bin" / "lifecycle"), "config", "$HOME", "a^b"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            check=False,
        )
        assert shimmed.returncode == 42
        assert "'$HOME'" in shimmed.stdout and "'a^b'" in shimmed.stdout


def test_bin_launcher_fails_closed_without_python(tmp_path):
    """Shadow python interpreters with stubs that fail the 3.11+ check so the missing-Python
    branch runs deterministically on both Windows and POSIX without mutating PATH globally."""
    stub_dir = tmp_path / "stubs"
    stub_dir.mkdir()
    env = dict(os.environ)
    if os.name == "nt":
        for name in ("python.cmd", "py.cmd"):
            (stub_dir / name).write_text("@exit /b 1\r\n", encoding="utf-8")
        env["PATH"] = f"{stub_dir};{env.get('PATH', '')}"
        base_cmd = ["cmd", "/c", str(ROOT / "bin" / "lifecycle.cmd")]
    else:
        for name in ("python3", "python"):
            stub = stub_dir / name
            stub.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            stub.chmod(stub.stat().st_mode | stat.S_IXUSR)
        env["PATH"] = f"{stub_dir}:{env.get('PATH', '')}"
        base_cmd = [str(ROOT / "bin" / "lifecycle")]

    def call(*args: str, stdin: str = "") -> subprocess.CompletedProcess:
        return subprocess.run(
            [*base_cmd, *args],
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            check=False,
        )

    pre = call("hook", "agy-pre-command", stdin='{"toolCall":{"args":{"CommandLine":"git diff"}}}')
    assert pre.returncode == 0
    assert json.loads(pre.stdout)["decision"] == "deny"
    assert "Python 3.11" in pre.stderr

    start = call("hook", "agy-session-start", stdin="{}")
    assert start.returncode == 0 and json.loads(start.stdout) == {}
    assert "Python 3.11" in start.stderr

    claude = call("hook", "pre-bash", stdin='{"agent_type": "lifecycle:reviewer"}')
    assert claude.returncode == 2

    ver = call("version")
    assert ver.returncode == 127 and "Python 3.11" in ver.stderr
