"""Agent hook entry points: a JSON event on stdin, a verdict back.

Claude Code hooks use ``pre_bash`` and ``session_start`` (``tool_input.command``,
``agent_type``, ``cwd``, ``source``; exit 2 to block, plain stdout on session start).
Antigravity hooks use ``agy_pre_command`` and ``agy_session_start``
(``toolCall.args.CommandLine``, ``cwd``, ``workspacePaths``; JSON on stdout with exit 0,
since non-zero fails open in Antigravity).
Claude's guard filters by ``agent_type``; Antigravity's attaches only to the reviewer agent.
"""

from __future__ import annotations

import re
from pathlib import Path

from . import doctor, readonly, tidy
from .config import ConfigError, find_root, load

#: The ``source`` of Claude Code's SessionStart event for a new session, as its hooks
#: reference names it, beside ``resume``, ``clear``, ``compact`` and ``fork``.
STARTUP = "startup"
# The plugin-scoped name Claude Code gives a plugin subagent's events, as its docs say;
# a live session showed it on 2026-11-21, when the guard refused a reviewer's command.
REVIEWER = "lifecycle:reviewer"
#: The same name found in an event that cannot be parsed, so the guard still fails closed.
REVIEWER_EVENT = re.compile(rb'"agent_type"\s*:\s*"lifecycle:reviewer"')


def pre_bash(event: dict) -> str | None:
    """Why the command is blocked, or None to let it run."""
    if event.get("agent_type") != REVIEWER:
        return None
    reason = readonly.check(event.get("tool_input", {}).get("command", ""), cwd=event.get("cwd"))
    return f"BLOCKED for the reviewer: {reason}" if reason else None


def _format_findings(findings: list[doctor.Finding], header: str = "lifecycle kit:") -> str:
    return f"{header}\n" + "\n".join(f"- {finding.message}" for finding in findings)


def session_start(event: dict) -> str:
    """What the session should know before its first task, or nothing. A fresh session
    runs tidy's pass first, so a fast-forward it made leaves doctor nothing to note; a
    resume, a clear or a compaction runs doctor alone."""
    try:
        config = load(Path(event.get("cwd") or "."))
    except ConfigError as error:
        return f"lifecycle kit: {error}"
    if config is None:
        return ""
    lines = []
    if event.get("source") == STARTUP:
        try:
            lines += [f"tidy: {line}" for line in tidy.start(config.root, config.integration).lines]
        except Exception as error:  # the pass never costs the session doctor's findings
            lines.append(f"tidy: the session start's pass failed: {error}")
    lines += [finding.message for finding in doctor.check(config)]
    return "lifecycle kit:\n" + "\n".join(f"- {line}" for line in lines) if lines else ""


def _deny(reason: str) -> dict:
    return {"decision": "deny", "reason": f"BLOCKED for the reviewer: {reason}"}


def agy_pre_command(event: dict) -> dict:
    """Antigravity PreToolUse verdict for the reviewer's ``run_command`` hook."""
    if not isinstance(event, dict):
        return _deny("invalid hook event payload")
    tool_call = event.get("toolCall")
    args = tool_call.get("args") if isinstance(tool_call, dict) else None
    command = args.get("CommandLine") if isinstance(args, dict) else None
    if not isinstance(command, str):
        return _deny("missing or invalid toolCall.args.CommandLine")
    # The call's own folder, where it names one, is where its command starts.
    cwd = str(Path(event.get("cwd") or "", args.get("Cwd") or ""))
    reason = readonly.check(command, pwsh=True, cwd=cwd)
    return _deny(reason) if reason else {"decision": "allow"}


def _agy_candidates(event: dict) -> list[str]:
    paths: list[str] = []
    cwd = event.get("cwd")
    if isinstance(cwd, str) and cwd:
        paths.append(cwd)
    workspaces = event.get("workspacePaths")
    if isinstance(workspaces, list):
        paths.extend(path for path in workspaces if isinstance(path, str) and path)
    return paths


def agy_session_start(event: dict) -> dict:
    """Antigravity SessionStart response: inject doctor findings across mounted roots."""
    if not isinstance(event, dict):
        return {}
    raw_cwd = event.get("cwd")
    has_cwd = isinstance(raw_cwd, str) and bool(raw_cwd)
    cwd_root: Path | None = None
    if has_cwd:
        found_cwd = find_root(Path(raw_cwd))
        cwd_root = found_cwd.resolve() if found_cwd is not None else None
    workspaces = event.get("workspacePaths")
    distinct_workspaces = {
        Path(path).resolve()
        for path in (workspaces if isinstance(workspaces, list) else ())
        if isinstance(path, str) and path
    }
    seen: set[Path] = set()
    entries: list[tuple[Path, str | list[doctor.Finding]]] = []
    # Never fall back to Path("."): Antigravity runs plugin hooks inside the plugin folder.
    for raw in _agy_candidates(event):
        root = find_root(Path(raw))
        if root is None:
            continue
        resolved = root.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        try:
            config = load(resolved)
        except ConfigError as error:
            entries.append((resolved, str(error)))
            continue
        if config is None:
            continue
        findings = doctor.check(config)
        if findings:
            entries.append((config.root, findings))
    if not entries:
        return {}
    show_root = (
        len(entries) > 1
        or len(seen) > 1
        or len(distinct_workspaces) > 1
        or (has_cwd and entries[0][0] != cwd_root)
    )
    blocks = []
    for root, item in entries:
        prefix = f"lifecycle kit ({root.as_posix()})" if show_root else "lifecycle kit"
        if isinstance(item, str):
            blocks.append(f"{prefix}: {item}")
        else:
            blocks.append(_format_findings(item, header=f"{prefix}:"))
    return {"injectSteps": [{"systemMessage": {"systemMessage": "\n\n".join(blocks)}}]}
