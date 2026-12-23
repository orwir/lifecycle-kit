import pytest
from conftest import git
from lifecycle import doctor, hook, tidy
from lifecycle.readonly import KIT_BIN


def bash(command, **event):
    return hook.pre_bash({"tool_input": {"command": command}, **event})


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


@pytest.mark.parametrize("source", ["resume", "clear", "compact", None])
def test_only_a_fresh_session_start_deletes_the_landed_branches(clone, source):
    git(clone.primary, "fetch", "-q", "origin")
    git(clone.primary, "branch", "idle", "origin/next")
    short = git(clone.primary, "rev-parse", "--short", "idle")
    cwd = str(clone.primary)
    later = {"cwd": cwd, "source": source} if source else {"cwd": cwd}
    assert hook.session_start(later) == ""
    assert "idle" in git(clone.primary, "branch", "--list", "idle")
    assert hook.session_start({"cwd": cwd, "source": "startup"}) == (
        f"lifecycle kit:\n- tidy: branch idle: deleted, checked out nowhere (was {short})"
    )
    assert git(clone.primary, "branch", "--list", "idle") == ""


def test_a_fresh_session_start_says_the_pass_before_doctor_and_outlives_its_failure(
    monkeypatch, clone
):
    startup = {"cwd": str(clone.primary), "source": "startup"}
    found = [doctor.Finding(doctor.NOTE, "one", doctor.REBASE)]
    monkeypatch.setattr(doctor, "check", lambda config: found)
    monkeypatch.setattr(tidy, "start", lambda root, integration: tidy.Report(("did",)))
    assert hook.session_start(startup) == "lifecycle kit:\n- tidy: did\n- one"

    def fail(root, integration):
        raise OSError("disk gone")

    monkeypatch.setattr(tidy, "start", fail)
    assert hook.session_start(startup) == (
        "lifecycle kit:\n- tidy: the session start's pass failed: disk gone\n- one"
    )


def test_agy_session_start_never_falls_back_to_kit_checkout_cwd(kit_checkout, monkeypatch):
    (kit_checkout.root / ".lifecycle.toml").write_text("bad = [1\n", encoding="utf-8")
    monkeypatch.chdir(kit_checkout.root)
    assert hook.agy_session_start({}) == {}


def test_agy_session_start_injects_findings_and_is_quiet_when_clean(repo, tmp_path, monkeypatch):
    assert hook.agy_session_start({"cwd": str(tmp_path)}) == {}
    found = [doctor.Finding(doctor.NOTE, "one", doctor.TIDY)]
    monkeypatch.setattr(doctor, "check", lambda config: found)
    reply = hook.agy_session_start({"cwd": str(repo.root)})
    assert reply == {"injectSteps": [{"systemMessage": {"systemMessage": "lifecycle kit:\n- one"}}]}
    monkeypatch.setattr(doctor, "check", lambda config: [])
    assert hook.agy_session_start({"cwd": str(repo.root)}) == {}


def test_agy_session_start_checks_cwd_and_multi_workspace_paths_isolating_errors(
    repo, tmp_path, monkeypatch
):
    broken = tmp_path / "broken"
    broken.mkdir()
    (broken / ".lifecycle.toml").write_text("unknown_key = 1\n", encoding="utf-8")
    second = tmp_path / "second"
    second.mkdir()
    (second / ".lifecycle.toml").write_text('[branches]\nintegration = "main"\n', encoding="utf-8")
    subdir = repo.root / "docs"
    subdir.mkdir()
    monkeypatch.setattr(
        doctor,
        "check",
        lambda config: [doctor.Finding(doctor.NOTE, f"note for {config.root.name}", doctor.TIDY)],
    )
    event = {
        "cwd": str(repo.root),
        "workspacePaths": [str(subdir), str(broken), str(second), str(tmp_path / "plain")],
    }
    reply = hook.agy_session_start(event)
    message = reply["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert f"lifecycle kit ({repo.root.resolve().as_posix()}):" in message
    assert f"lifecycle kit ({broken.resolve().as_posix()}):" in message and "unknown key" in message
    assert f"lifecycle kit ({second.resolve().as_posix()}):" in message
    assert message.count(repo.root.resolve().as_posix()) == 1


def test_agy_session_start_prefixes_single_finding_when_multi_workspace_or_outside_cwd(
    repo, tmp_path, monkeypatch
):
    second = tmp_path / "second"
    second.mkdir()
    (second / ".lifecycle.toml").write_text('[branches]\nintegration = "main"\n', encoding="utf-8")
    plain = tmp_path / "plain"
    plain.mkdir()
    monkeypatch.setattr(
        doctor,
        "check",
        lambda config: (
            [doctor.Finding(doctor.NOTE, "needs tidy", doctor.TIDY)]
            if config.root == second.resolve()
            else []
        ),
    )

    reply_multi = hook.agy_session_start(
        {"cwd": str(repo.root), "workspacePaths": [str(repo.root), str(second)]}
    )
    msg_multi = reply_multi["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert msg_multi.startswith(f"lifecycle kit ({second.resolve().as_posix()}):\n")

    reply_sibling = hook.agy_session_start({"cwd": str(plain), "workspacePaths": [str(second)]})
    msg_sibling = reply_sibling["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert msg_sibling.startswith(f"lifecycle kit ({second.resolve().as_posix()}):\n")

    subdir = second / "docs"
    subdir.mkdir()
    reply_single = hook.agy_session_start({"cwd": str(subdir), "workspacePaths": [str(second)]})
    msg_single = reply_single["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert msg_single.startswith("lifecycle kit:\n")

    for bad in ([], "text", None):
        assert hook.agy_session_start(bad) == {}


def agy_cmd(command):
    return hook.agy_pre_command(
        {"toolCall": {"name": "run_command", "args": {"CommandLine": command}}}
    )


def test_agy_pre_command_allows_reads_and_blocks_writes_and_pwsh_bypasses(repo, monkeypatch):
    monkeypatch.chdir(repo.root)
    (repo.root / ".lifecycle.toml").write_text("bad = [1\n", encoding="utf-8")
    assert agy_cmd("git diff") == {"decision": "allow"}
    assert agy_cmd(f"{KIT_BIN.as_posix()}/lifecycle.cmd config") == {"decision": "allow"}
    assert agy_cmd("LIFECYCLE.BAT doctor") == {"decision": "allow"}
    assert agy_cmd("git log --format='(%h)'") == {"decision": "allow"}
    assert agy_cmd("git diff\r\ngit status") == {"decision": "allow"}
    for bad in (
        "git stash",
        r"git status \; git stash",
        "echo (git stash)",
        "git log 2>/dev/null",
        "git diff <# ' #> ; git stash # '",
        "git diff @'\n' \"\n'@ ; git stash # \"",
        'git diff @"\n" \'\n"@ ; git stash # \'',
        "git diff\rgit stash",
        "git diff ' \u2019 ; git stash # '",
        "git diff \u201c ' \u201d ; git stash # '",
        "git diff # '\n; git stash # '",
        "git diff a'b'# ; git stash",
        'git diff a"b"# ; git stash',
        "git diff a,# '\nb ; git stash # '",
        "bin/lifecycle.cmd config",  # the event does not say whose bin/ this is
        "lifecycle.cmd config 'x\" & git stash'",
    ):
        verdict = agy_cmd(bad)
        assert verdict["decision"] == "deny" and "BLOCKED for the reviewer" in verdict["reason"]


def test_agy_pre_command_reads_the_folder_the_call_names(repo):
    bare = repo.root / "x.git"
    git(repo.root, "init", "-q", "--bare", str(bare))
    call = {"args": {"CommandLine": "git diff", "Cwd": str(bare)}}
    event = {"toolCall": call, "cwd": str(repo.root)}
    assert hook.agy_pre_command(event)["decision"] == "deny"
    call["args"]["Cwd"] = "x.git"
    assert hook.agy_pre_command(event)["decision"] == "deny"
    call["args"]["Cwd"] = str(repo.root)
    assert hook.agy_pre_command(event) == {"decision": "allow"}


def test_agy_pre_command_fails_closed_on_invalid_payloads():
    for bad_event in (
        [],
        "text",
        None,
        {},
        {"toolCall": {"args": {}}},
        {"toolCall": {"args": {"CommandLine": 42}}},
    ):
        verdict = hook.agy_pre_command(bad_event)
        assert verdict["decision"] == "deny" and "BLOCKED for the reviewer" in verdict["reason"]
