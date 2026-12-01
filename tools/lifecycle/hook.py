"""Agent hook entry points: a JSON event on stdin, a verdict back.

Claude Code hooks use ``pre_bash`` / ``session_start`` / ``stop`` (``tool_input.command``,
``agent_type``, ``cwd``, ``last_assistant_message``; exit 2 on block, which a stop turns into
the turn going on, plain stdout on session start). Antigravity hooks use
``agy_pre_command`` / ``agy_session_start`` (``toolCall.args.CommandLine``, ``cwd``,
``workspacePaths``; JSON on stdout with exit 0, since non-zero fails open in Antigravity).
Claude's guard filters by ``agent_type``; Antigravity's attaches only to the reviewer agent.
"""

from __future__ import annotations

import re
from pathlib import Path

from . import check, doctor, readonly
from .config import ConfigError, find_root, load

# The plugin-scoped name Claude Code gives a plugin subagent's events, as its docs say;
# a live session showed it on 2026-11-21, when the guard refused a reviewer's command.
REVIEWER = "lifecycle:reviewer"
#: The same name found in an event that cannot be parsed, so the guard still fails closed.
REVIEWER_EVENT = re.compile(rb'"agent_type"\s*:\s*"lifecycle:reviewer"')


def pre_bash(event: dict) -> str | None:
    """Why the command is blocked, or None to let it run."""
    if event.get("agent_type") != REVIEWER:
        return None
    command = event.get("tool_input", {}).get("command", "")
    try:
        config = load(Path(event.get("cwd") or "."))
    except ConfigError as error:
        return f"BLOCKED for the reviewer: {error}"
    reason = readonly.check(command, config.reviewer_allow if config else ())
    return f"BLOCKED for the reviewer: {reason}" if reason else None


def _format_findings(findings: list[doctor.Finding], header: str = "lifecycle kit:") -> str:
    lines = []
    for finding in findings:
        lines.append(f"- {finding.message}")
        lines.extend(f"  - {detail}" for detail in finding.details)
    return f"{header}\n" + "\n".join(lines)


def session_start(event: dict) -> str:
    """What the session should know before its first task, or nothing."""
    try:
        config = load(Path(event.get("cwd") or "."))
    except ConfigError as error:
        return f"lifecycle kit: {error}"
    if config is None:
        return ""
    findings = doctor.check(config)
    return _format_findings(findings) if findings else ""


def stop(event: dict) -> str | None:
    """What a turn that ends on a broken task brief is sent back with, or None: the brief as
    printed, checked once a turn, since a turn the hook already sent back passes."""
    if event.get("stop_hook_active"):
        return None
    problems = check.brief(event.get("last_assistant_message") or "")
    if not problems:
        return None
    listed = "\n".join(f"- {problem}" for problem in problems)
    return (
        f"The task brief breaks its shape (task_review.md § Brief rules):\n{listed}\n"
        "Print the brief again, fixed, as the whole message: nothing before its first line, "
        "nothing after *For you*."
    )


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
    raw_cwd = event.get("cwd")
    if raw_cwd is not None and not isinstance(raw_cwd, str):
        return _deny("invalid cwd in hook event")
    tool_cwd = args.get("Cwd")
    if tool_cwd is not None and not isinstance(tool_cwd, str):
        return _deny("invalid toolCall.args.Cwd in hook event")
    workspaces = event.get("workspacePaths")
    single_ws = (
        workspaces[0]
        if isinstance(workspaces, list)
        and len(workspaces) == 1
        and isinstance(workspaces[0], str)
        and workspaces[0]
        else None
    )
    base_dir = (raw_cwd or None) or single_ws
    target: Path | None = None
    if tool_cwd:
        candidate = Path(tool_cwd)
        if candidate.is_absolute():
            target = candidate
        elif base_dir:
            target = Path(base_dir) / candidate
    elif base_dir:
        target = Path(base_dir)
    # Never fall back to Path("."): Antigravity runs plugin hooks inside the plugin folder.
    allow: tuple[str, ...] = ()
    if target is not None:
        try:
            config = load(target)
        except ConfigError as error:
            return _deny(str(error))
        allow = config.reviewer_allow if config else ()
    reason = readonly.check(command, allow, pwsh=True)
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
