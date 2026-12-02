import io
import json
from pathlib import Path

import pytest
from lifecycle import cli, hook
from lifecycle.guides import upgrade

ROOT = Path(__file__).resolve().parents[1]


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


def test_the_reviewer_runs_the_repository_checks(repo):
    (repo.root / ".lifecycle.toml").write_text(
        '[review]\nallow = ["make lint"]\n', encoding="utf-8"
    )
    assert bash("make lint", agent_type=hook.REVIEWER, cwd=str(repo.root)) is None


def test_session_start_is_quiet_outside_the_kit(tmp_path):
    assert hook.session_start({"cwd": str(tmp_path)}) == ""


def test_session_start_names_what_waits(repo):
    assert "lifecycle upgrade" in hook.session_start({"cwd": str(repo.root)})


def test_session_start_is_quiet_when_current(repo, monkeypatch):
    upgrade(repo, adopt=True)
    monkeypatch.setattr(hook.doctor, "kit_version", lambda: "1.2.0")
    assert hook.session_start({"cwd": str(repo.root)}) == ""


def test_session_start_says_nothing_of_a_release_that_asks_nothing(repo, monkeypatch, tmp_path):
    upgrade(repo, adopt=True)
    (tmp_path / "CHANGELOG.md").write_text("## v1.3.0\n\n- a change\n", encoding="utf-8")
    monkeypatch.setattr(hook.doctor, "KIT_ROOT", tmp_path)
    monkeypatch.setattr(hook.doctor, "kit_version", lambda: "1.3.0")
    assert hook.session_start({"cwd": str(repo.root)}) == ""


def test_session_start_lists_what_an_owed_upgrade_brings(repo, monkeypatch, tmp_path):
    upgrade(repo, adopt=True)
    (tmp_path / "CHANGELOG.md").write_text(
        "## v1.3.0\n\n### Removed\n- `lifecycle gone`\n", encoding="utf-8"
    )
    (tmp_path / "UPGRADING.md").write_text("## v1.3.0\n\n- add `x.json`\n", encoding="utf-8")
    monkeypatch.setattr(hook.doctor, "KIT_ROOT", tmp_path)
    monkeypatch.setattr(hook.doctor, "kit_version", lambda: "1.3.0")
    text = hook.session_start({"cwd": str(repo.root)})
    assert "runs the upgrade skill" in text and "\n  - Removed: `lifecycle gone`" in text
    assert "a task whose edits are in the tree lands before the upgrade" in text


def test_session_start_leaves_when_to_each_finding(repo):
    lead, finding = hook.session_start({"cwd": str(repo.root)}).splitlines()[:2]
    assert lead == "lifecycle kit:" and "before the next task" in finding


def test_session_start_is_quiet_in_the_kits_own_repository(kit_checkout):
    assert hook.session_start({"cwd": str(kit_checkout.root)}) == ""


def test_agy_session_start_never_falls_back_to_kit_checkout_cwd(kit_checkout, monkeypatch):
    (kit_checkout.root / ".lifecycle.toml").write_text("bad = [1\n", encoding="utf-8")
    monkeypatch.chdir(kit_checkout.root)
    assert hook.agy_session_start({}) == {}


def test_agy_session_start_injects_findings_and_is_quiet_when_clean(repo, tmp_path, monkeypatch):
    assert hook.agy_session_start({"cwd": str(tmp_path)}) == {}
    reply = hook.agy_session_start({"cwd": str(repo.root)})
    message = reply["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert message.startswith("lifecycle kit:\n") and "lifecycle upgrade" in message
    upgrade(repo, adopt=True)
    monkeypatch.setattr(hook.doctor, "kit_version", lambda: "1.2.0")
    assert hook.agy_session_start({"cwd": str(repo.root)}) == {}


def test_agy_session_start_checks_cwd_and_multi_workspace_paths_isolating_errors(repo, tmp_path):
    broken = tmp_path / "broken"
    broken.mkdir()
    (broken / ".lifecycle.toml").write_text("unknown_key = 1\n", encoding="utf-8")
    second = tmp_path / "second"
    second.mkdir()
    (second / ".lifecycle.toml").write_text('[branches]\nintegration = "main"\n', encoding="utf-8")
    subdir = repo.root / "docs"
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
    upgrade(repo, adopt=True)
    monkeypatch.setattr(hook.doctor, "kit_version", lambda: "1.2.0")
    second = tmp_path / "second"
    second.mkdir()
    (second / ".lifecycle.toml").write_text('[branches]\nintegration = "main"\n', encoding="utf-8")
    plain = tmp_path / "plain"
    plain.mkdir()

    # Two kit roots mounted, only sibling has findings: root must be prefixed.
    reply_multi = hook.agy_session_start(
        {"cwd": str(repo.root), "workspacePaths": [str(repo.root), str(second)]}
    )
    msg_multi = reply_multi["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert msg_multi.startswith(f"lifecycle kit ({second.resolve().as_posix()}):\n")

    # cwd is outside the kit while workspacePaths mounts one kit root: root must be prefixed.
    reply_sibling = hook.agy_session_start({"cwd": str(plain), "workspacePaths": [str(second)]})
    msg_sibling = reply_sibling["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert msg_sibling.startswith(f"lifecycle kit ({second.resolve().as_posix()}):\n")

    # Single workspace where cwd is inside the same root: keep header bare.
    subdir = second / "docs"
    subdir.mkdir()
    reply_single = hook.agy_session_start({"cwd": str(subdir), "workspacePaths": [str(second)]})
    msg_single = reply_single["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert msg_single.startswith("lifecycle kit:\n")

    # Non-dict JSON payloads return empty without failing.
    for bad in ([], "text", None):
        assert hook.agy_session_start(bad) == {}


def agy_cmd(command, **event):
    args = {"CommandLine": command}
    if "tool_cwd" in event:
        args["Cwd"] = event.pop("tool_cwd")
    return hook.agy_pre_command({"toolCall": {"name": "run_command", "args": args}, **event})


def test_agy_pre_command_allows_reads_and_blocks_writes_and_pwsh_bypasses(repo):
    (repo.root / ".lifecycle.toml").write_text(
        '[review]\nallow = ["make lint"]\n', encoding="utf-8"
    )
    cwd = str(repo.root)
    assert agy_cmd("git diff", cwd=cwd) == {"decision": "allow"}
    assert agy_cmd("make lint", cwd=cwd) == {"decision": "allow"}
    assert agy_cmd("bin/lifecycle.cmd config", cwd=cwd) == {"decision": "allow"}
    assert agy_cmd("LIFECYCLE.BAT version", cwd=cwd) == {"decision": "allow"}
    assert agy_cmd("git log --format='(%h)'", cwd=cwd) == {"decision": "allow"}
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
    ):
        verdict = agy_cmd(bad, cwd=cwd)
        assert verdict["decision"] == "deny" and "BLOCKED for the reviewer" in verdict["reason"]


def test_agy_pre_command_fails_closed_on_invalid_payloads(repo):
    cwd = str(repo.root)
    for bad_event in (
        [],
        "text",
        None,
        {},
        {"toolCall": {"args": {}}},
        {"toolCall": {"args": {"CommandLine": 42}}, "cwd": cwd},
        {"toolCall": {"args": {"CommandLine": "git diff"}}, "cwd": 123},
        {"toolCall": {"args": {"CommandLine": "git diff", "Cwd": 123}}, "cwd": cwd},
    ):
        verdict = hook.agy_pre_command(bad_event)
        assert verdict["decision"] == "deny" and "BLOCKED for the reviewer" in verdict["reason"]
    (repo.root / ".lifecycle.toml").write_text("bad = [1\n", encoding="utf-8")
    verdict = agy_cmd("git diff", cwd=cwd)
    assert verdict["decision"] == "deny" and "BLOCKED for the reviewer" in verdict["reason"]


def test_agy_pre_command_resolves_cwd_without_falling_back_to_kit_checkout(
    kit_checkout, repo, tmp_path, monkeypatch
):
    (kit_checkout.root / ".lifecycle.toml").write_text(
        '[review]\nallow = ["make lint"]\n', encoding="utf-8"
    )
    (repo.root / ".lifecycle.toml").write_text(
        '[review]\nallow = ["make check"]\n', encoding="utf-8"
    )
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / ".lifecycle.toml").write_text('[review]\nallow = ["make subcheck"]\n', encoding="utf-8")
    monkeypatch.chdir(kit_checkout.root)
    assert agy_cmd("make lint")["decision"] == "deny"
    assert (
        agy_cmd("make lint", workspacePaths=[str(repo.root), str(kit_checkout.root)])["decision"]
        == "deny"
    )
    assert agy_cmd("make lint", tool_cwd=".")["decision"] == "deny"
    assert agy_cmd("make check", workspacePaths=[str(repo.root)]) == {"decision": "allow"}
    # Absolute toolCall.args.Cwd overrides event cwd.
    allowed = agy_cmd("make check", cwd=str(kit_checkout.root), tool_cwd=str(repo.root))
    assert allowed == {"decision": "allow"}
    denied = agy_cmd("make lint", cwd=str(kit_checkout.root), tool_cwd=str(repo.root))
    assert denied["decision"] == "deny"
    # Relative toolCall.args.Cwd resolves against event cwd.
    assert agy_cmd("make subcheck", cwd=str(tmp_path), tool_cwd="sub") == {"decision": "allow"}


BROKEN_BRIEF = (
    "**Hand-back [#7](u)** · a cache · ready\n\nGoal.\n\n**For you:** say lgtm.\n\nLand it?"
)


def test_a_turn_that_ends_on_a_broken_brief_is_sent_back_with_its_breaks():
    reason = hook.stop({"last_assistant_message": BROKEN_BRIEF})
    assert reason and "*For you* is not the last block" in reason
    assert "put *For you*'s go-ahead as that question, and drop the line after it" in reason
    assert "Print the brief again, fixed" in reason


@pytest.mark.parametrize(
    "event",
    [
        {"last_assistant_message": BROKEN_BRIEF, "stop_hook_active": True},
        {"last_assistant_message": "Done: the tests pass."},
        {"last_assistant_message": BROKEN_BRIEF.removesuffix("\n\nLand it?")},
        {},
    ],
    ids=["sent back once already", "no brief", "a brief that holds", "no message"],
)
def test_a_turn_sent_back_once_another_message_or_a_brief_that_holds_passes(event):
    assert hook.stop(event) is None


def test_the_stop_hook_exits_2_with_the_breaks_and_0_when_it_cannot_read(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(
        json.dumps({"last_assistant_message": BROKEN_BRIEF}).encode("utf-8")
    )))  # fmt: skip
    assert cli.main(["hook", "stop"]) == 2
    assert "*For you* is not the last block" in capsys.readouterr().err
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(b"not json")))
    assert cli.main(["hook", "stop"]) == 0


def test_the_plugin_wires_the_stop_hook():
    wired = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    (entry,) = wired["hooks"]["Stop"]
    assert entry["hooks"][0]["command"].endswith("hook stop")
