from lifecycle import doctor, hook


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


def test_session_start_names_a_key_the_kit_no_longer_reads_as_unknown(repo):
    """A tree from before its repository's 1.0 migration is told so before any task."""
    (repo.root / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\n\n[suite]\ntests = ["tests"]\n', encoding="utf-8"
    )
    assert hook.session_start({"cwd": str(repo.root)}) == (
        "lifecycle kit: .lifecycle.toml: unknown key 'suite' in the top level"
    )


def test_session_start_lists_each_finding(monkeypatch, repo):
    found = [
        doctor.Finding(doctor.NOTE, "one", doctor.TIDY),
        doctor.Finding(doctor.NOTE, "two", doctor.REBASE),
    ]
    monkeypatch.setattr(doctor, "check", lambda config: found)
    assert hook.session_start({"cwd": str(repo.root)}) == "lifecycle kit:\n- one\n- two"


def test_session_start_is_quiet_in_the_kits_own_repository(kit_checkout):
    assert hook.session_start({"cwd": str(kit_checkout.root)}) == ""
