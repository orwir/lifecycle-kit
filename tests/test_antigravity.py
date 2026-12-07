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
from lifecycle import cli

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
    hook_parser = next(
        a for a in cli.parser()._actions if getattr(a, "dest", None) == "command"
    ).choices["hook"]
    events = next(a for a in hook_parser._actions if getattr(a, "dest", None) == "event").choices

    root_hooks = json.loads((ROOT / "hooks.json").read_text(encoding="utf-8"))
    assert "hooks" not in root_hooks
    session_handlers = root_hooks["lifecycle"]["SessionStart"]
    assert isinstance(session_handlers, list) and len(session_handlers) == 1
    assert session_handlers[0]["command"] == (
        '"./bin/lifecycle" hook agy-session-start || bin\\lifecycle.cmd hook agy-session-start'
    )
    assert "PLUGIN_ROOT" not in session_handlers[0]["command"]
    assert session_handlers[0]["command"].rsplit(" hook ", 1)[1] in events

    reviewer_hooks = json.loads((ROOT / "hooks-reviewer.json").read_text(encoding="utf-8"))
    assert "hooks" not in reviewer_hooks
    groups = reviewer_hooks["lifecycle-reviewer-readonly"]["PreToolUse"]
    assert isinstance(groups, list) and len(groups) == 1
    assert groups[0]["matcher"] == "run_command"
    handlers = groups[0]["hooks"]
    assert len(handlers) == 1
    assert handlers[0]["command"] == (
        '"./bin/lifecycle" hook agy-pre-command || bin\\lifecycle.cmd hook agy-pre-command'
    )
    assert "PLUGIN_ROOT" not in handlers[0]["command"]
    assert handlers[0]["command"].rsplit(" hook ", 1)[1] in events


def test_hook_commands_execute_through_the_platform_shell():
    """Run the exact hook command strings via cmd /c on Windows and sh -c on POSIX."""
    session_cmd = json.loads((ROOT / "hooks.json").read_text(encoding="utf-8"))["lifecycle"][
        "SessionStart"
    ][0]["command"]
    pre_cmd = json.loads((ROOT / "hooks-reviewer.json").read_text(encoding="utf-8"))[
        "lifecycle-reviewer-readonly"
    ]["PreToolUse"][0]["hooks"][0]["command"]

    def run_shell(command: str, payload: dict) -> subprocess.CompletedProcess:
        if os.name == "nt":
            return subprocess.run(
                ["cmd", "/c", command],
                cwd=ROOT,
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
        return subprocess.run(
            ["sh", "-c", command],
            cwd=ROOT,
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    session = run_shell(session_cmd, {})
    assert session.returncode == 0 and json.loads(session.stdout) == {}

    allow = run_shell(pre_cmd, {"toolCall": {"args": {"CommandLine": "git diff"}}})
    assert allow.returncode == 0 and json.loads(allow.stdout) == {"decision": "allow"}

    deny = run_shell(pre_cmd, {"toolCall": {"args": {"CommandLine": "git stash"}}})
    assert deny.returncode == 0 and json.loads(deny.stdout)["decision"] == "deny"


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
    assert re.search(r"^inheritMcp:\s*false\s*$", header, re.M)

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
    for packet in ("Plan review:", "Review request:", "Claim check:"):
        assert packet in body


def test_all_skills_meet_antigravity_frontmatter_and_size_limits():
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    assert len(skills) >= 4
    for skill in skills:
        raw = skill.read_bytes()
        assert len(raw) <= 24_000, f"{skill} exceeds 24 KB limit"
        header, _ = _frontmatter(skill)
        assert re.search(rf"^name:\s*{re.escape(skill.parent.name)}\s*$", header, re.M)
        assert re.search(r"^description:\s*\S", header, re.M)


def test_manifest_fallback_covers_antigravity_root_and_missing(tmp_path, monkeypatch):
    agy_root = tmp_path / "agy"
    (agy_root / "method").mkdir(parents=True)
    (agy_root / ".antigravity-plugin").mkdir()
    (agy_root / ".antigravity-plugin" / "plugin.json").write_text(
        json.dumps({"name": "lifecycle", "version": "2.3.4"}),
        encoding="utf-8",
    )
    assert lifecycle.is_kit(agy_root)
    monkeypatch.setattr(lifecycle, "KIT_ROOT", agy_root)
    assert lifecycle.kit_version() == "2.3.4"

    root_only = tmp_path / "root_only"
    (root_only / "method").mkdir(parents=True)
    (root_only / "plugin.json").write_text(
        json.dumps({"name": "lifecycle", "version": "3.4.5"}),
        encoding="utf-8",
    )
    assert lifecycle.is_kit(root_only)
    monkeypatch.setattr(lifecycle, "KIT_ROOT", root_only)
    assert lifecycle.kit_version() == "3.4.5"

    empty = tmp_path / "empty"
    (empty / "method").mkdir(parents=True)
    assert lifecycle.is_kit(empty) is False
    monkeypatch.setattr(lifecycle, "KIT_ROOT", empty)
    with pytest.raises(FileNotFoundError):
        lifecycle.kit_version()


def test_bin_launcher_preserves_special_arguments_and_shim_exit_code(tmp_path):
    """Arguments with %VAR% / ^ (Windows) or $VAR / ^ (POSIX) arrive unmodified and shims
    preserve their exit code without cmd.exe double-parsing %*."""
    if os.name == "nt":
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

    doc = call("doctor")
    assert doc.returncode == 127 and "Python 3.11" in doc.stderr
