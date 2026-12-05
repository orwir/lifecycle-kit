import pytest
from lifecycle.readonly import (
    BACKSLASH,
    COMMENT,
    HEREDOC,
    PARENTHESIS,
    SUBSTITUTION,
    UNICODE_QUOTE,
    UNKNOWN,
    WRITE_REDIRECT,
    check,
)


@pytest.mark.parametrize(
    "command",
    [
        "git -C ../wt diff --stat HEAD~1",
        "git --no-pager log --oneline -5",
        "git show HEAD:path/to/file.py",
        "git worktree list",
        "git stash list",
        "gh issue view 12 --json body -q .body",
        "gh pr diff 7",
        "cat a.py | grep -n foo | head -3",
        "grep -rn 'x$' apps/ 2>/dev/null",
        "find tests -name '*.py'",
        "sed -n 10,40p file.py",
        "ls docs && wc -l AGENTS.md",
        "PYTHONUTF8=1 git log",
        "wc -l < AGENTS.md",
        "git log --format='%h {x}'",
        "git log >/dev/null 2>&1",
        "lifecycle config",
        "lifecycle where",
        "lifecycle doctor --json",
        "sort -r notes.txt",
        "git log --oneline --output-indicator-new=+",
        "git grep --or -e a -e b",
    ],
)
def test_reads_pass(command):
    assert check(command) is None


@pytest.mark.parametrize(
    ("command", "reason"),
    [
        ("git stash", UNKNOWN),
        ("cd /x && ls", UNKNOWN),
        ("lifecycle upgrade", UNKNOWN),
        ("pre-commit run ruff-all --hook-stage pre-push --all-files", UNKNOWN),
        ("git checkout -- a.py", UNKNOWN),
        ("git branch new", UNKNOWN),
        ("git -c alias.x=!rm diff", UNKNOWN),
        ("gh issue edit 3 --body x", UNKNOWN),
        ("gh api graphql -f query=x", UNKNOWN),
        ("pytest tests/", UNKNOWN),
        ('python -c \'open("x","w")\'', UNKNOWN),
        ("find . -name x -delete", UNKNOWN),
        ("sed -i s/a/b/ f", UNKNOWN),
        ("uniq in out", UNKNOWN),
        ("GIT_DIR=x git log", UNKNOWN),
        ("find . -name x {-delete,}", SUBSTITUTION),
        ("git grep -nOless foo", UNKNOWN),
        ("rg --pre ./run foo", UNKNOWN),
        ("rg --pre-glob '*.x' foo", UNKNOWN),
        ("tree -o out.txt", UNKNOWN),
        ("git grep --op=touch x", UNKNOWN),
        ("git diff --outp=patch.txt", UNKNOWN),
        ("sort -ro out in", UNKNOWN),
        ("sort --ou=out in", UNKNOWN),
        ("sort --co=sh in", UNKNOWN),
        ("git log > nul", WRITE_REDIRECT),
        ("git log 2>/dev/null.x", WRITE_REDIRECT),
        ("cat a > b", WRITE_REDIRECT),
        ("git log >> notes", WRITE_REDIRECT),
        ('echo "$(rm -rf x)"', SUBSTITUTION),
        ("echo `id`", SUBSTITUTION),
        ("diff <(git show a:x) x", SUBSTITUTION),
        ("cat <<EOF\nx\nEOF", HEREDOC),
        ("git diff; rm x", UNKNOWN),
        ("git log && touch x", UNKNOWN),
        ("git diff \\\n--output=patch.txt", UNKNOWN),
        ("git diff \\\r\n--output=patch.txt", UNKNOWN),
    ],
)
def test_writes_and_unknowns_are_refused(command, reason):
    assert check(command) == reason


def test_an_unclosed_quote_is_refused():
    assert "quote" in check("grep 'x")


def test_a_continued_line_reads_as_one_command():
    assert check("git log \\\n--oneline -5") is None


@pytest.mark.parametrize(
    "command",
    [
        "git diff\r\ngit status",
        "bin/lifecycle.cmd config",
        "LIFECYCLE.BAT doctor",
        "GIT.EXE diff",
    ],
)
def test_windows_wrappers_allow_safe_reads(command):
    assert check(command) is None


def test_windows_wrapper_writes_are_still_refused():
    assert check("LIFECYCLE.CMD upgrade") == UNKNOWN
    assert check("bin/lifecycle.bat board 1 Done") == UNKNOWN
    assert check("lifecycle where extra") == UNKNOWN
    assert check("lifecycle doctor --other") == UNKNOWN
    assert check("bin/lifecycle.cmd config 'x\" & git stash'", pwsh=True) == UNKNOWN


@pytest.mark.parametrize(
    "command",
    [
        "git log --format='(%h)'",
        "git diff 'a\\b'",
        "git log --grep='#12'",
        "git diff 2>&1",
        "git diff\r\ngit status",
    ],
)
def test_pwsh_mode_allows_safe_reads(command):
    assert check(command, pwsh=True) is None


@pytest.mark.parametrize(
    ("command", "reason"),
    [
        (r"git status \; git stash", BACKSLASH),
        ("git diff 'x' \\; git stash", BACKSLASH),
        ('git diff "\\" ; git stash # "', BACKSLASH),
        ("echo (git stash)", PARENTHESIS),
        ("git diff # '\n; git stash # '", COMMENT),
        ("git diff <# ' #> ; git stash # '", COMMENT),
        ("git diff @'\n'@ ; git stash", HEREDOC),
        ('git diff @"\n"@ ; git stash', HEREDOC),
        ("git diff ' \u2019 ; git stash # '", UNICODE_QUOTE),
        ("git diff \u201c ' \u201d ; git stash # '", UNICODE_QUOTE),
        ("git log 2>/dev/null", WRITE_REDIRECT),
        ("git diff\rgit stash", UNKNOWN),
    ],
)
def test_pwsh_mode_blocks_powershell_bypasses(command, reason):
    assert check(command, pwsh=True) == reason
