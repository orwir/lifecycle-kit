"""Whether a shell command only reads: the reviewer's guard.

The reviewer reads a tree the developer is still working in, so a command that
writes a file, moves a ref or takes a lock can corrupt the work under review.
Only what is recognised passes. Outside quotes that is a short list of characters, so
nothing the shell would rewrite, split or feed (``$VAR``, ``(``, ``#``, ``<``, ``{a,b}``)
gets through; a glob passes where it cannot expand to an option, and a redirection only to
``/dev/null`` or another descriptor. The reason tells the reviewer how to read the same
thing another way.
Modelled on the first adoption's command guard, reduced to the reviewer's rule.
"""

from __future__ import annotations

import os
import re
import shlex
import string
from pathlib import Path

#: The kit's own commands: the one path the reviewer may run a program by.
KIT_BIN = Path(__file__).resolve().parents[2] / "bin"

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
    "basename", "cat", "cmp", "comm", "cut", "diff", "dirname", "du", "echo", "false",
    "grep", "head", "ls", "nl", "pwd", "realpath", "rg", "stat", "tail", "tr", "true",
    "wc", "which",
}  # fmt: skip
FIND_WRITES = {
    "-exec", "-execdir", "-ok", "-okdir", "-delete", "-rm", "-fprint", "-fprint0", "-fprintf",
    "-fls",
}  # fmt: skip
#: ugrep's, which some builds of the assistant run as ``grep``: it writes a file, or runs a
#: program that the option or a config file in the tree names.
GREP_WRITES = ("--filter", "--pager", "--save-config", "--config", "---")
#: What a command may hold outside quotes, beside its quotes, separators and redirections.
_PLAIN = frozenset(string.ascii_letters + string.digits + "_-./:=~^+%,*?[] \t")
#: Longer than any command a reviewer needs, short enough to read well inside the hook's time.
LONGEST = 5000
_SAFE_TARGET = re.compile(r"(?:>&\d|&?>>?[ \t]*/dev/null)(?=[ \t\n|;&]|$)")
_SAFE_PWSH_TARGET = re.compile(r">&\d(?=[ \t\r\n|;&]|$)")
_PWSH_UNICODE_QUOTES = frozenset("\u2018\u2019\u201a\u201b\u201c\u201d\u201e\u201f")
#: A number of its own before a redirection. One digit straight before a plain ``>`` is a
#: descriptor in every shell; the shells disagree on any other, so the command is refused.
_FD = re.compile(r"(?:^|(\\?)[ \t])(\d+)$")
_SED_PRINT = re.compile(r"^(\d+|\$)(,(\d+|\$))?p$")
#: The commands known in any case and by a Windows suffix. A batch file reads its arguments
#: again, so only the kit's own, which takes none of the reviewer's, is known as one.
_WRAPPED = re.compile(r"(git|gh|lifecycle)(?:\.exe)?|(lifecycle)\.(?:cmd|bat)", re.IGNORECASE)
_KIT_PATH = re.compile(r"[/\\]lifecycle(?:\.\w+)?$", re.IGNORECASE)
#: What stands before a glob that could expand to an option: nothing, or a dash and no ``=``.
_OPENS_OPTION = re.compile(r"""(?:^|\s)['"\\]*(?:-[^\s=]*)?$""")
#: What stands before a character that opens a word, empty quotes before it included.
_OPENS_WORD = re.compile(r"""(?:^|\s)['"]*$""")
#: The variables a command may set for itself, matched before the quotes are read: a quoted
#: ``LANG=x/run`` is a program.
_ASSIGNMENTS = re.compile(r"^(?:(?:PYTHONUTF8|LC_ALL|LANG|NO_COLOR|TERM)=[\w.-]*[ \t]+)+")

UNICODE_QUOTE = "no typographic quotes: write the command with straight ASCII quotes (' or \")"
BACKSLASH = (
    "no backslashes outside single quotes in PowerShell mode: use forward slashes in paths, "
    "or put a literal \\ inside single quotes"
)
PLAIN = (
    "only plain words outside quotes: put # ( { < @ and the like, a word that opens with =, "
    "and , [ ] in PowerShell mode, inside single quotes, name a file as an argument instead of "
    "feeding it with < or a heredoc, and leave comments out"
)
TOO_LONG = "the command is too long to check: split it, or read the file with your file reader"
GLOB = (
    "no glob (* ? [ ^) that opens a word or completes an option's name, since a file's name "
    "can be an option: write ./*.md for *.md, or quote the word"
)
PWSH_ARGUMENTS = (
    "in PowerShell mode no --%, and a quoted argument only as a whole word or after =, with no "
    "double quote in it, no backslash at its end and no text straight after it: PowerShell can "
    "pass other words than you wrote"
)
SUBSTITUTION = (
    "the shell would rewrite this before it runs ($VAR, $(...), backticks): write the command "
    "out literally, with a literal $ inside single quotes"
)
OWN_COPY = (
    "`lifecycle` runs by its name, or by the path of the guard's own copy: "
    f"{KIT_BIN.as_posix()}/lifecycle (lifecycle.cmd on Windows)"
)
WRITE_REDIRECT = (
    "no redirection but a plain one to /dev/null or another stream (2>/dev/null, 2>&1): the "
    "reviewer writes nothing"
)
UNKNOWN = (
    "the reviewer runs only commands that read: git's read commands (including git grep), "
    "gh issue/pr view, and plain readers (cat, head, grep, ls, find without -exec). "
    "Read files with your file reader or read the same thing another way; a refusal is "
    "not a finding"
)


def _scan(command: str, *, pwsh: bool = False) -> tuple[list[str], str | None]:
    """Split on unquoted ``|``, ``&&``, ``||``, ``;``, ``&`` and newlines.

    Outside quotes only ``_PLAIN`` passes, a glob only where it cannot expand to an
    option, and a redirection only where it writes nothing (``2>/dev/null``, ``2>&1``),
    which is dropped. In ``pwsh`` mode, also refuses typographic/curly quotes and ``--%``
    anywhere, a quoted argument PowerShell could split (a double quote in it, a backslash
    ending it, text straight before or after it), ``,[]``, backslashes outside single quotes and
    ``/dev/null`` redirects, and splits on bare ``\\r`` as PowerShell does.
    """
    if len(command) > LONGEST:
        return [], TOO_LONG
    if pwsh and any(ch in _PWSH_UNICODE_QUOTES for ch in command):
        return [], UNICODE_QUOTE
    if pwsh and "--%" in command:
        return [], PWSH_ARGUMENTS
    separators = "|;&\n\r" if pwsh else "|;&\n"
    segments, current, quote, i = [], "", None, 0
    while i < len(command):
        char = command[i]
        if quote and char == quote:
            if pwsh and command[i + 1 : i + 2].strip(separators + " \t"):
                return [], PWSH_ARGUMENTS
            quote = None
        elif quote == "'":
            if pwsh and command.startswith(('"', "\\'"), i):
                return [], PWSH_ARGUMENTS
        elif char == "\\":
            if pwsh:
                return [], BACKSLASH
            # A backslash-newline is a line continuation: the shell drops both characters.
            pair = command[i : i + 2]
            if quote and pair[1:] in ("$", "`"):  # shlex keeps this backslash, the shell does not
                return [], SUBSTITUTION
            current += "" if pair == "\\\n" else pair
            i += 2
            continue
        elif char in "$`":
            return [], SUBSTITUTION
        elif quote == '"':
            pass
        elif char in "'\"":
            if pwsh and not re.search(r"(?:^|[\s=])$", current[-1:]):
                return [], PWSH_ARGUMENTS
            quote = char
        elif char in "*?[^" and _OPENS_OPTION.search(current):
            return [], GLOB
        elif char == "=" and _OPENS_WORD.search(current):  # zsh makes =name the program's path
            return [], PLAIN
        elif char == ">" or command.startswith("&>", i):
            safe = (_SAFE_PWSH_TARGET if pwsh else _SAFE_TARGET).match(command, i)
            number = _FD.search(current)
            if number and (number[1] or command[i - 1 : i + 1] != number[2] + ">"):
                safe = None
            if not safe or (pwsh and not number):
                return [], WRITE_REDIRECT
            if number:
                current = current[: number.start(2)]
            i = safe.end()
            continue
        elif char in separators:
            segments.append(current)
            current = ""
            i += 2 if char in "|&" and command[i + 1 : i + 2] == char else 1
            continue
        elif char not in _PLAIN or (pwsh and char in ",[]"):
            return [], PLAIN
        current += char
        i += 1
    segments.append(current)
    return [segment.strip() for segment in segments if segment.strip()], None


def _native(path: str) -> str:
    """``path`` as Windows writes it, where Git Bash wrote D:/x as /d/x. It is read before any
    join, which turns its slashes."""
    return re.sub(r"^/([A-Za-z])(?=/|$)", r"\1:/", path) if os.name == "nt" else path


def _locate(path: str, cwd: str | None) -> Path | None:
    """Where ``path`` leads from ``cwd``, or None where the event did not say."""
    full = Path(_native(cwd or ""), path)
    return full.resolve() if full.is_absolute() else None


def _bare(folder: Path) -> bool:
    """Git started in ``folder`` finds a bare repository before a ``.git``: the tree can hold
    one as plain files, with a config that names programs for git to run."""
    for place in (folder, *folder.parents):
        if (place / ".git").exists():
            return False
        if os.path.lexists(place / "HEAD"):  # git takes a link that leads nowhere too
            return True
    return False


def _git(args: list[str], cwd: str | None) -> bool:
    path = ""
    while args and args[0].startswith("-"):
        flag = args.pop(0)
        # A value the shell would drop or expand is not the folder git gets.
        if flag == "-C" and args and args[0] and not set("*?[^~") & set(args[0]):
            path = str(Path(path, _native(args.pop(0))))
        elif flag not in {"--no-pager", "-P", "--no-optional-locks"}:
            return False
    folder = _locate(path, cwd)
    if (path or folder) and not (folder and folder.is_dir()):
        return False
    if folder and _bare(folder):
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
    if not name.startswith("--") or len(name) < 3:
        return False
    return any(option == name or option.startswith(name) for option in options)


def _gh(args: list[str]) -> bool:
    return len(args) >= 2 and args[1] in GH_READ.get(args[0], set())


def _reader(name: str, args: list[str]) -> bool:
    if name == "grep":
        return not any(arg.startswith(GREP_WRITES) for arg in args)
    if name == "lifecycle":
        return args in (["config"], ["where"], ["doctor"], ["doctor", "--json"])
    if name == "find":
        return not FIND_WRITES.intersection(args)
    if name == "sed":
        if len(args) < 2 or args[0] != "-n" or not _SED_PRINT.match(args[1]):
            return False
        return not any(arg.startswith("-") for arg in args[2:])
    if name == "sort":
        return not any(
            _short_flag(arg, "o")
            or _short_flag(arg, "T")
            or _long_flag(arg, "--output", "--compress-program", "--temporary-directory")
            for arg in args
        )
    if name == "rg":
        return not any(arg.startswith(("--pre", "--hostname-bin")) for arg in args)
    if name == "uniq":  # its second operand is a file it writes
        return all(re.fullmatch(r"--?\w[\w=-]*", arg) for arg in args)
    return name in READERS


def _command_name(word: str, cwd: str | None) -> str:
    """The command ``word`` runs: ``git``, ``gh`` and ``lifecycle`` by any case or Windows
    suffix, the kit's by the path of the guard's own copy too, and every other word as
    written, so a repository's script is never read as the command it is named after. The
    path is compared as text: one followed through a link or a glob can run another file."""
    path = word.removesuffix(".cmd")
    if path == f"{KIT_BIN.as_posix()}/lifecycle" or (
        path == "bin/lifecycle" and _locate("", cwd) == KIT_BIN.parent
    ):
        return "lifecycle"
    wrapped = _WRAPPED.fullmatch(word)
    return (wrapped.group(1) or wrapped.group(2)).lower() if wrapped else word


def check(command: str, *, pwsh: bool = False, cwd: str | None = None) -> str | None:
    """None when every part of ``command``, run in ``cwd``, only reads; otherwise why it is
    refused."""
    segments, reason = _scan(command, pwsh=pwsh)
    if reason:
        return reason
    for segment in segments:
        if not pwsh:  # PowerShell reads an assignment there as the command's name
            segment = _ASSIGNMENTS.sub("", segment)
        try:
            words = shlex.split(segment)
        except ValueError:
            return "an unclosed quote or a trailing backslash: write the command out again"
        name, args = _command_name(words[0], cwd), words[1:]
        ok = (
            _git(args, cwd) if name == "git" else _gh(args) if name == "gh" else _reader(name, args)
        )
        if not ok:
            return OWN_COPY if _KIT_PATH.search(name) else UNKNOWN
    return None
