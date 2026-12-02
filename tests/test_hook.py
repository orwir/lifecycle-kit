from lifecycle import hook


def bash(command, **event):
    return hook.pre_bash({"tool_input": {"command": command}, **event})


def test_a_sessions_here_string_passes_the_kits_hook():
    assert bash("git commit -m @'\nsubject\n'@") is None


def test_a_sessions_cd_prefix_passes_the_kits_hook():
    assert bash("cd /d/projects/x && git status") is None


def test_the_main_session_may_write():
    assert bash("pytest tests/ && git stash") is None


def test_the_reviewer_may_only_read(repo):
    cwd = str(repo.root)
    assert bash("git diff", agent_type=hook.REVIEWER, cwd=cwd) is None
    assert "BLOCKED for the reviewer" in bash("git stash", agent_type=hook.REVIEWER, cwd=cwd)


def test_an_allow_list_the_kit_dropped_lets_the_reviewer_run_nothing_more(repo):
    (repo.root / ".lifecycle.toml").write_text(
        '[review]\nallow = ["make lint"]\n', encoding="utf-8"
    )
    blocked = bash("make lint", agent_type=hook.REVIEWER, cwd=str(repo.root))
    assert "BLOCKED for the reviewer" in blocked


def test_session_start_is_quiet_outside_the_kit(tmp_path):
    assert hook.session_start({"cwd": str(tmp_path)}) == ""


def test_session_start_is_quiet_when_current(repo):
    assert hook.session_start({"cwd": str(repo.root)}) == ""


def test_session_start_names_what_the_kit_no_longer_reads(repo):
    (repo.root / ".lifecycle.lock").write_text("{}\n", encoding="utf-8")
    lead, finding, detail = hook.session_start({"cwd": str(repo.root)}).splitlines()
    assert lead == "lifecycle kit:" and finding.startswith("- this repository holds what")
    assert detail == "  - .lifecycle.lock"


def test_session_start_is_quiet_in_the_kits_own_repository(kit_checkout):
    assert hook.session_start({"cwd": str(kit_checkout.root)}) == ""
