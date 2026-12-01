"""Whether a shell command only reads: the reviewer's guard.

The reviewer reads a tree the developer is still working in, so a command that
writes a file, moves a ref or takes a lock can corrupt the work under review.
Only what is recognised passes. Refused: anything the shell would rewrite before
running (``$VAR``, ``$(...)``, backticks, ``{a,b}``; a glob is fine), a redirection
anywhere but ``/dev/null`` or another descriptor, and every unknown command. The
reason tells the reviewer how to read the same thing another way.
Modelled on the first adoption's command guard, reduced to the reviewer's rule.
"""

from __future__ import annotations

import re
import shlex
from collections.abc import Sequence

GIT_READ = {
    "blame", "cat-file", "describe", "diff", "for-each-ref", "grep", "log", "ls-files",
    "ls-tree", "merge-base", "name-rev", "range-diff", "rev-list", "rev-parse", "shortlog",
    "show", "status",
}  # fmt: skip
GIT_LISTS = {"worktree": "list", "stash": "list"}
GH_READ = {
    "issue": {"view", "list"},
    "pr": {"view", "diff", "list", "checks"},
    "run": {"view", "list"},
    "repo": {"view"},
}
READERS = {
    "basename", "cat", "cmp", "comm", "cut", "diff", "dirname", "du", "echo", "false", "file",
    "grep", "head", "ls", "nl", "printf", "pwd", "realpath", "rg", "stat", "tail", "test",
    "tr", "tree", "true", "wc", "which",
}  # fmt: skip
ENV_OK = {"PYTHONUTF8", "LC_ALL", "LANG", "NO_COLOR", "PAGER", "GIT_PAGER", "TERM"}
FIND_WRITES = {
    "-exec", "-execdir", "-ok", "-okdir", "-delete", "-fprint", "-fprint0", "-fprintf", "-fls",
}  # fmt: skip
_SAFE_TARGET = re.compile(r">?[ \t]*(/dev/null|&\d)(?=[\s|;&)]|$)")
_SAFE_PWSH_TARGET = re.compile(r"[ \t]*(&\d)(?=[\s|;&)]|$)")
_FD = re.compile(r"(^|\s)\d$")
_SED_PRINT = re.compile(r"^(\d+|\$)(,(\d+|\$))?p$")
_ASSIGNMENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=")
_PWSH_UNICODE_QUOTES = "\u2018\u2019\u201a\u201b\u201c\u201d\u201e"

SUBSTITUTION = (
    "the shell would rewrite this before it runs ($VAR, $(...), backticks, <(...), {a,b}): "
    "write the command out literally, with a literal $ or brace inside single quotes"
)
BACKSLASH = (
    "no backslashes outside single quotes in PowerShell: use forward slashes in paths, "
    "or put a literal backslash inside single quotes"
)
PARENTHESIS = (
    "no unquoted parentheses in PowerShell: write the command out literally, "
    "with a literal ( inside single quotes"
)
UNICODE_QUOTE = "no curly/typographic quotes in PowerShell: use straight ASCII ' or \" quotes"
COMMENT = (
    "no unquoted # or PowerShell block comments (<# ... #>): write the command without "
    "comments, or put a literal # inside quotes"
)
HEREDOC = (
    "no heredocs or PowerShell here-strings (@' / @\"): read a file with your file reader, "
    "or an older version with `git show <rev>:<path>`"
)
WRITE_REDIRECT = "no redirection into a file: the reviewer writes nothing"
UNKNOWN = (
    "the reviewer runs only commands that read: git's read commands (including git grep), "
    "gh issue/pr view, plain readers (cat, head, grep, ls, find without -exec) and the "
    "repository's own checks in .lifecycle.toml [review] allow. Read files with your file "
    "reader or read the same thing another way; a refusal is not a finding"
)
OPTION_AFTER_ALLOWED = (
    "an option after a check .lifecycle.toml [review] allow lists: each entry runs as listed, "
    "with paths after it, never with an added option"
)


def _scan(command: str, *, pwsh: bool = False) -> tuple[list[str], str | None]:
    """Split on unquoted ``|``, ``&&``, ``||``, ``;``, ``&`` and newlines.

    Refuses substitutions and heredocs, and drops the redirections that write
    nothing (``2>/dev/null``, ``2>&1``); any other output redirection is refused.
    In ``pwsh`` mode, also refuses typographic/curly quotes anywhere, backslashes
    outside single quotes, unquoted ``(``, ``#`` (line or ``<# ... #>`` block
    comments), ``@'``/``@"`` here-strings, and ``/dev/null`` redirects, and splits
    on bare ``\\r`` as PowerShell does.
    """
    if pwsh and any(ch in _PWSH_UNICODE_QUOTES for ch in command):
        return [], UNICODE_QUOTE
    separators = "|;&\n\r" if pwsh else "|;&\n"
    segments, current, quote, i = [], "", None, 0
    while i < len(command):
        char = command[i]
        if quote == "'":
            quote = None if char == "'" else quote
        elif char == "\\":
            if pwsh:
                return [], BACKSLASH
            # A backslash-newline is a line continuation: the shell drops both characters.
            joined = next((e for e in ("\n", "\r\n") if command.startswith(e, i + 1)), None)
            current += "" if joined else command[i : i + 2]
            i += 1 + len(joined) if joined else 2
            continue
        elif char in "$`":
            return [], SUBSTITUTION
        elif quote == '"':
            quote = None if char == '"' else quote
        elif char in "'\"":
            quote = char
        elif char == "{":
            return [], SUBSTITUTION
        elif pwsh and char == "(":
            return [], PARENTHESIS
        elif command.startswith("<<", i) or (pwsh and command.startswith(("@'", '@"'), i)):
            return [], HEREDOC
        elif pwsh and char == "#":
            return [], COMMENT
        elif command.startswith(("<(", ">("), i):
            return [], SUBSTITUTION
        elif char == ">" or command.startswith("&>", i):
            pattern = _SAFE_PWSH_TARGET if pwsh else _SAFE_TARGET
            safe = pattern.match(command, i + (2 if char == "&" else 1))
            if not safe:
                return [], WRITE_REDIRECT
            current = _FD.sub(r"\1", current)
            i = safe.end()
            continue
        elif char in separators:
            segments.append(current)
            current = ""
            i += 2 if char in "|&" and command[i + 1 : i + 2] == char else 1
            continue
        current += char
        i += 1
    segments.append(current)
    return [segment.strip() for segment in segments if segment.strip()], None


def _words(segment: str) -> tuple[list[str], str | None]:
    kept = shlex.split(segment, posix=True)
    while kept and (match := _ASSIGNMENT.match(kept[0])):
        if match.group(1) not in ENV_OK:
            return [], UNKNOWN
        kept.pop(0)
    return kept, None


def _git(args: list[str]) -> bool:
    while args and args[0].startswith("-"):
        flag = args.pop(0)
        if flag == "-C" and args:
            args.pop(0)
        elif flag not in {"--no-pager", "-P", "--no-optional-locks"}:
            return False
    if not args:
        return False
    sub, rest = args[0], args[1:]
    if any(_long_flag(arg, "--output", "--ext-diff") for arg in rest):
        return False
    if sub == "grep" and any(
        _short_flag(arg, "O") or _long_flag(arg, "--open-files-in-pager") for arg in rest
    ):
        return False
    if sub in GIT_LISTS:
        return rest[:1] == [GIT_LISTS[sub]]
    return sub in GIT_READ


def _short_flag(arg: str, flag: str) -> bool:
    """``arg`` is a cluster of short options holding ``flag`` (``-ro`` holds ``o``)."""
    return arg.startswith("-") and not arg.startswith("--") and flag in arg


def _long_flag(arg: str, *options: str) -> bool:
    """``arg`` names one of ``options`` in full or by the prefix getopt and git accept."""
    name = arg.split("=", 1)[0]
    if not name.startswith("--") or len(name) < 4:
        return False
    return any(option == name or option.startswith(name) for option in options)


def _gh(args: list[str]) -> bool:
    return len(args) >= 2 and args[1] in GH_READ.get(args[0], set())


def _reader(name: str, args: list[str]) -> bool:
    if name == "lifecycle":
        if args[:1] == ["suite"]:
            # --time, in any spelling argparse takes, runs the test suite, which writes.
            return all(arg == "--json" for arg in args[1:])
        return args[:1] in (["config"], ["doctor"], ["method"], ["version"], ["where"])
    if name == "find":
        return not FIND_WRITES.intersection(args)
    if name == "sed":
        return len(args) >= 2 and args[0] == "-n" and bool(_SED_PRINT.match(args[1]))
    if name == "sort":
        return not any(
            _short_flag(arg, "o") or _long_flag(arg, "--output", "--compress-program")
            for arg in args
        )
    if name == "rg":
        return not any(arg.startswith("--pre") for arg in args)
    if name == "tree":
        return not any(_short_flag(arg, "o") or _long_flag(arg, "--output") for arg in args)
    if name == "uniq":
        return len([arg for arg in args if not arg.startswith("-")]) <= 1
    return name in READERS


def _allowed_extra(segment: str, allow: Sequence[str]) -> bool | str:
    """True for an allow entry word for word, then positional arguments only; the reason
    when only an option after an entry stands in the way, since an option (``--fix``,
    ``--output-file``) can make a read-only check write. Entry and command are compared
    as the words the shell will pass, unquoted and unescaped."""
    try:
        words = shlex.split(segment, posix=True)
    except ValueError:
        return False
    refused = False
    for entry in allow:
        try:
            listed = shlex.split(entry, posix=True)
        except ValueError:
            continue
        if not listed or words[: len(listed)] != listed:
            continue
        if not any(word.startswith("-") for word in words[len(listed) :]):
            return True
        refused = True
    return OPTION_AFTER_ALLOWED if refused else False


def _command_name(word: str) -> str:
    """Lowercase command basename with Windows executable/wrapper suffixes stripped."""
    name = word.replace("\\", "/").rsplit("/", 1)[-1].lower()
    for suffix in (".exe", ".cmd", ".bat"):
        if name.endswith(suffix):
            return name[: -len(suffix)]
    return name


def check(command: str, allow: Sequence[str] = (), *, pwsh: bool = False) -> str | None:
    """None when every part of ``command`` only reads; otherwise why it is refused."""
    segments, reason = _scan(command, pwsh=pwsh)
    if reason:
        return reason
    for segment in segments:
        allowed = _allowed_extra(segment, allow)
        if allowed is True:
            continue
        try:
            words, reason = _words(segment)
        except ValueError:
            return "an unclosed quote: write the command out again"
        if reason:
            return reason
        if not words:
            continue
        name = _command_name(words[0])
        ok = (
            _git(words[1:])
            if name == "git"
            else _gh(words[1:])
            if name == "gh"
            else _reader(name, words[1:])
        )
        if not ok:
            return allowed or UNKNOWN
    return None
