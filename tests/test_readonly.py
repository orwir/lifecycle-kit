import pytest
from lifecycle.readonly import HEREDOC, SUBSTITUTION, UNKNOWN, WRITE_REDIRECT, check


@pytest.mark.parametrize(
    "command",
    [
        "git diff",
        "git -C ../wt diff --stat HEAD~1",
        "git --no-pager log --oneline -5",
        "git show HEAD:path/to/file.py",
        "git worktree list",
        "git stash list",
        "gh issue view 12 --json body -q .body",
        "gh pr diff 7",
        "cat a.py | grep -n foo | head -3",
        "grep -rn 'x$' apps/ 2>/dev/null",
        "git log 2>&1 | tail -5",
        "find tests -name '*.py'",
        "sed -n 10,40p file.py",
        "ls docs && wc -l AGENTS.md",
        "PYTHONUTF8=1 git log",
        "echo 'cost: $5'",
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
        ("lifecycle upgraded", UNKNOWN),
        ("lifecycle guides check", UNKNOWN),
        ("lifecycle upgrade", UNKNOWN),
        ("lifecycle version", UNKNOWN),
        ("lifecycle suite", UNKNOWN),
        ('lifecycle method task.md "The flow"', UNKNOWN),
        ("pre-commit run ruff-all --hook-stage pre-push --all-files", UNKNOWN),
        ("lifecycle suite --time", UNKNOWN),
        ("lifecycle suite --tim", UNKNOWN),
        ("lifecycle suite --json --t", UNKNOWN),
        ("lifecycle guides push -F message.txt", UNKNOWN),
        ("git checkout -- a.py", UNKNOWN),
        ("git -c alias.x=!rm diff", UNKNOWN),
        ("git diff --output=patch.txt", UNKNOWN),
        ("git branch new", UNKNOWN),
        ("gh issue edit 3 --body x", UNKNOWN),
        ("gh api graphql -f query=x", UNKNOWN),
        ("pytest tests/", UNKNOWN),
        ('python -c \'open("x","w")\'', UNKNOWN),
        ("pre-commit run --all-files", UNKNOWN),
        ("find . -name x -delete", UNKNOWN),
        ("sed -i s/a/b/ f", UNKNOWN),
        ("sort -o out in", UNKNOWN),
        ("uniq in out", UNKNOWN),
        ("GIT_DIR=x git log", UNKNOWN),
        ("find . -name x {-delete,}", SUBSTITUTION),
        ("git diff {--output=p,}", SUBSTITUTION),
        ("sort {-o,out} in", SUBSTITUTION),
        ("git grep -O vim foo", UNKNOWN),
        ("git grep -nOless foo", UNKNOWN),
        ("git grep --open-files-in-pager=vim foo", UNKNOWN),
        ("rg --pre ./run foo", UNKNOWN),
        ("rg --pre-glob '*.x' foo", UNKNOWN),
        ("tree -o out.txt", UNKNOWN),
        ("git grep --op=touch x", UNKNOWN),
        ("git grep --open=touch x", UNKNOWN),
        ("git diff --outp=patch.txt", UNKNOWN),
        ("sort -ro out in", UNKNOWN),
        ("sort --ou=out in", UNKNOWN),
        ("sort --compress-program=sh in", UNKNOWN),
        ("sort --co=sh in", UNKNOWN),
        ("git log > nul", WRITE_REDIRECT),
        ("git log 2>/dev/null.x", WRITE_REDIRECT),
        ("git log >&1out", WRITE_REDIRECT),
        ("cat a > b", WRITE_REDIRECT),
        ("cat a>b", WRITE_REDIRECT),
        ("git log >> notes", WRITE_REDIRECT),
        ("cat $HOME/x", SUBSTITUTION),
        ('echo "$(rm -rf x)"', SUBSTITUTION),
        ("echo `id`", SUBSTITUTION),
        ("diff <(git show a:x) x", SUBSTITUTION),
        ("cat <<EOF\nx\nEOF", HEREDOC),
        ("git diff; rm x", UNKNOWN),
        ("git log && touch x", UNKNOWN),
        ("git diff \\\n--output=patch.txt", UNKNOWN),
        ("git diff \\\r\n--output=patch.txt", UNKNOWN),
        ("pre-commit run ruff-all --hook-stage pre-push --all-files && rm x", UNKNOWN),
    ],
)
def test_writes_and_unknowns_are_refused(command, reason):
    assert check(command) == reason


def test_an_unclosed_quote_is_refused():
    assert "quote" in check("grep 'x")


def test_a_continued_line_reads_as_one_command():
    assert check("git log \\\n--oneline -5") is None


def test_a_refusal_names_the_file_reader():
    assert "file reader" in UNKNOWN and "git grep" in UNKNOWN


@pytest.mark.parametrize(
    "command",
    [
        "git log --format='(%h)'",
        r"git grep 'a\b' tools/",
        "git diff tools/lifecycle/hook.py",
        "git log 2>&1 | tail -5",
        "git diff\r\ngit status",
        "git log --grep='foo#bar'",
        'git log --grep="foo#bar"',
        "bin/lifecycle.cmd config",
        "lifecycle.cmd where",
        "LIFECYCLE.BAT doctor",
        "GIT.EXE diff",
    ],
)
def test_windows_wrappers_allow_safe_reads(command):
    assert check(command) is None


def test_windows_wrapper_writes_are_still_refused():
    assert check("LIFECYCLE.CMD upgrade") == UNKNOWN
    assert check("bin/lifecycle.bat board 1 Done") == UNKNOWN
