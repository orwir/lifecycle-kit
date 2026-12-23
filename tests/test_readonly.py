import os
import subprocess

import pytest
from lifecycle.readonly import (
    BACKSLASH,
    GLOB,
    KIT_BIN,
    LONGEST,
    OWN_COPY,
    PLAIN,
    PWSH_ARGUMENTS,
    SUBSTITUTION,
    TOO_LONG,
    UNICODE_QUOTE,
    UNKNOWN,
    WRITE_REDIRECT,
    check,
)


@pytest.mark.parametrize(
    "command",
    [
        "git diff --stat HEAD~1",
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
        "grep -rn x --include=*.py ./*.md",
        "find . \\( -name a -o -name b \\)",
        "git log --oneline | sort -k2,2 | uniq -c",
        "git log --format='%h {x}'",
        "git log >/dev/null 2>&1",
        "git log HEAD~1>/dev/null",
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
        ("git -c 'alias.x=!rm' diff", UNKNOWN),
        ("gh issue edit 3 --body x", UNKNOWN),
        ("gh api graphql -f query=x", UNKNOWN),
        ("pytest tests/", UNKNOWN),
        ('python -c \'open("x","w")\'', UNKNOWN),
        ("find . -name x -delete", UNKNOWN),
        ("sed -i s/a/b/ f", UNKNOWN),
        ("uniq in out", UNKNOWN),
        ("GIT_DIR=x git log", UNKNOWN),
        ("find . -name x {-delete,}", PLAIN),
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
        ('git -C "v/\\$x" log', SUBSTITUTION),
        ("diff <(git show a:x) x", PLAIN),
        ("cat <<EOF\nx\nEOF", PLAIN),
        ("git diff; rm x", UNKNOWN),
        ("git log && touch x", UNKNOWN),
        ("git diff \\\n--output=patch.txt", UNKNOWN),
        ("cat a # it's\ntouch x # it's", PLAIN),
        ("cat a # x \\\ntouch x", PLAIN),
        ("cat () (touch x); cat", PLAIN),
        ("sed -n 1p *", GLOB),
        ('sed -n 1p ""*', GLOB),
        ("sort -*", GLOB),
        ("sort ^x", GLOB),
        ("uniq 2&>/dev/null 3&>/dev/null", WRITE_REDIRECT),
        ("uniq 2\\\n>/dev/null 3\\\n>/dev/null", WRITE_REDIRECT),
        ("sed -n 1p -i f", UNKNOWN),
        ("sed -n 1p -e 'w x' f", UNKNOWN),
        ("sort --o=x a", UNKNOWN),
        ("sort.exe /O x a", UNKNOWN),
        ("uniq - x", UNKNOWN),
        ("uniq -- a -x", UNKNOWN),
        ("uniq ./*.txt", UNKNOWN),
        ("rg --hostname-bin=./run foo", UNKNOWN),
        ("rg =--pre=./run foo", PLAIN),
        ("git log =--output=x/y", PLAIN),
        ("git log ''=--output=x/y", PLAIN),
        ("file -C -m magic", UNKNOWN),
        ("printf -v PATH %s script; git log", UNKNOWN),
        ("test -v 'a[$(touch x)]'", UNKNOWN),
        ("GIT_PAGER='touch x' git log", UNKNOWN),
        ("PAGER='touch x' git log", UNKNOWN),
        ("./test x", UNKNOWN),
        ("'LANG=x/run' git log", UNKNOWN),
        ("L\\ANG=x/run git log", UNKNOWN),
        ("find . -delete</dev/null", PLAIN),
        ("sort --output</dev/null x a", PLAIN),
        ("wc -l < AGENTS.md", PLAIN),
        ("git log >&1\r\ngit status", WRITE_REDIRECT),
        ("git log >>&1", WRITE_REDIRECT),
        ("git -C 32>/dev/null log branch x", WRITE_REDIRECT),
        ("git -C a\\ 2>/dev/null log", WRITE_REDIRECT),
        ("git diff\r\ngit status", PLAIN),
        ("cat a\u00a0b", PLAIN),
        ("find . -name x -rm", UNKNOWN),
        ("sort -T . a", UNKNOWN),
        ("grep '--filter=*:./run' x f", UNKNOWN),
        ("grep --pager=./run x f", UNKNOWN),
        ("grep --save-config=x", UNKNOWN),
        ("grep --config=x y f", UNKNOWN),
        ("grep --- x f", UNKNOWN),
        ("git.cmd log 'a&run'", UNKNOWN),
        ("echo " + "a" * LONGEST, TOO_LONG),
    ],
)
def test_writes_and_unknowns_are_refused(command, reason):
    assert check(command) == reason


@pytest.mark.parametrize(
    "command",
    ["grep 'x", "git diff \\\r\n--output=patch.txt", "cat a \\\r\ntouch x"],
)
def test_an_unclosed_quote_or_a_trailing_backslash_is_refused(command):
    assert "quote" in check(command)


def test_a_continued_line_reads_as_one_command():
    assert check("git log \\\n--oneline -5") is None


def test_git_never_runs_in_a_bare_repository(tmp_path):
    """Its plain files, a config among them, can sit in the tree under review."""
    (tmp_path / "wt" / "docs").mkdir(parents=True)
    (tmp_path / "wt" / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
    bare = tmp_path / "wt" / "vendor" / "x.git"
    subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
    if os.name != "nt":  # a link needs a privilege there
        (tmp_path / "wt" / "linked.git").mkdir()
        (tmp_path / "wt" / "linked.git" / "HEAD").symlink_to("refs/heads/none")
    tree = str(tmp_path / "wt")
    for command in (
        "git log",
        "git -C docs log",
        f"git -C '{tree}' log",
        "git -C ../wt -C docs log",
    ):
        assert check(command, cwd=tree) is None, command
    for command in (
        "git -C vendor/x.git log",
        "git -C vendor -C x.git log",
        f"git -C '{bare / 'refs'}' log",
        "git -C gone log",
        "git -C linked.git log",
        "git -C ~/x.git log",
        "git -C d* log",
        "git -C '' log stash",
    ):
        assert check(command, cwd=tree) == UNKNOWN, command
    assert check("git log", cwd=str(bare)) == UNKNOWN
    assert check("git log", cwd=str(tmp_path / "gone")) == UNKNOWN  # so git starts elsewhere
    assert check("git -C docs log") == UNKNOWN  # nothing says from where


@pytest.mark.skipif(os.name != "nt", reason="a path as Git Bash writes it on Windows")
def test_git_bash_drive_paths_are_read(tmp_path):
    (tmp_path / ".git").mkdir()
    drive, rest = tmp_path.as_posix().split(":", 1)
    assert check(f"git -C '/{drive.lower()}{rest}' log") is None


def test_the_kits_command_runs_by_its_own_path_alone(tmp_path):
    assert check("bin/lifecycle config", cwd=str(KIT_BIN.parent)) is None
    assert check(f"'{KIT_BIN.as_posix()}/lifecycle.cmd' where") is None
    assert check("bin/lifecycle config", cwd=str(tmp_path)) == OWN_COPY
    assert check("bin/lifecycle config") == OWN_COPY  # nothing says from where
    if os.name != "nt":  # a link needs a privilege there
        (tmp_path / "sh").symlink_to(KIT_BIN / "lifecycle")
        (tmp_path / "b").symlink_to(KIT_BIN)
        assert check("sh config", cwd=str(tmp_path)) == UNKNOWN
        assert check("b/lifecycle config", cwd=str(tmp_path)) == OWN_COPY


@pytest.mark.parametrize(
    "command", ["lifecycle.cmd config", "LIFECYCLE.BAT doctor", "GIT.EXE diff"]
)
def test_windows_wrappers_allow_safe_reads(command):
    assert check(command) is None


def test_windows_wrapper_writes_are_still_refused():
    assert check("LIFECYCLE.CMD upgrade") == UNKNOWN
    assert check("lifecycle.bat board 1 Done") == UNKNOWN
    assert check("lifecycle where extra") == UNKNOWN
    assert check("lifecycle doctor --other") == UNKNOWN
    assert check("lifecycle.cmd config 'x\" & git stash'", pwsh=True) == PWSH_ARGUMENTS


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
        ("echo (git stash)", PLAIN),
        ("git diff # '\n; git stash # '", PLAIN),
        ("git diff <# ' #> ; git stash # '", PLAIN),
        ("git diff @'\n'@ ; git stash", PLAIN),
        ('git diff @"\n"@ ; git stash', PLAIN),
        ("git diff ' \u2019 ; git stash # '", UNICODE_QUOTE),
        ("git diff \u201c ' \u201d ; git stash # '", UNICODE_QUOTE),
        ("git log 2>/dev/null", WRITE_REDIRECT),
        ("git log a2>&1", WRITE_REDIRECT),
        ("git diff\rgit stash", UNKNOWN),
        ("git diff --% '\ngit stash # '", PWSH_ARGUMENTS),
        ("git log 'a\" --output=x \"b'", PWSH_ARGUMENTS),
        ('git log "a"" --output=x ""b"', PWSH_ARGUMENTS),
        ("git log 'a b\\' 'c --output=x d'", PWSH_ARGUMENTS),
        ("git log 'a'--output=x", PWSH_ARGUMENTS),
        ("git log HEAD\v--output=x", PLAIN),
        ("echo '--output=x' -ov a; git log @a", PLAIN),
        ("git log HEAD,--output=x", PLAIN),
        ("git log ]--output=x", PLAIN),
        ("find .'-delete'", PWSH_ARGUMENTS),
        ("uniq -c.in -d.out", UNKNOWN),
        ("LANG=x/run git log", UNKNOWN),
        ("LANG=x git log", UNKNOWN),
    ],
)
def test_pwsh_mode_blocks_powershell_bypasses(command, reason):
    assert check(command, pwsh=True) == reason
