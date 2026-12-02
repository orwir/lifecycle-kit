import io
import json
import re
import subprocess
from pathlib import Path

import pytest
from lifecycle import cli, hook


def run(monkeypatch, capsys, argv, stdin="", cwd=None):
    if cwd:
        monkeypatch.chdir(cwd)
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(stdin.encode("utf-8"))))
    code = cli.main(argv)
    out = capsys.readouterr()
    return code, out.out, out.err


def test_outside_the_kit_says_so(monkeypatch, capsys, tmp_path):
    code, _, err = run(monkeypatch, capsys, ["doctor"], cwd=tmp_path)
    assert code == 1 and "not on the kit" in err


def test_doctor_opens_with_the_release_then_each_finding_and_its_details(monkeypatch, capsys, repo):
    from lifecycle import kit_version

    (repo.root / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\n\n[suite]\ntests = ["tests"]\n', encoding="utf-8"
    )
    (repo.root / ".lifecycle.lock").write_text("{}\n", encoding="utf-8")
    code, out, _ = run(monkeypatch, capsys, ["doctor"], cwd=repo.root)
    lines = out.splitlines()
    assert code == 0 and lines[0] == f"on kit {kit_version()}"
    assert lines[1].startswith("note: ") and lines[2:] == ["  - [suite]", "  - .lifecycle.lock"]
    code, out, _ = run(monkeypatch, capsys, ["doctor", "--json"], cwd=repo.root)
    assert code == 0 and json.loads(out)[0]["details"] == ["[suite]", ".lifecycle.lock"]


def test_doctor_on_a_clean_repository_names_the_release_and_nothing_to_do(
    monkeypatch, capsys, repo
):
    from lifecycle import kit_version

    code, out, _ = run(monkeypatch, capsys, ["doctor"], cwd=repo.root)
    assert code == 0 and out == f"on kit {kit_version()}, nothing to do\n"


def test_the_pre_bash_hook_blocks_with_exit_2(monkeypatch, capsys, repo):
    event = {"tool_input": {"command": "git stash"}, "agent_type": hook.REVIEWER}
    event["cwd"] = str(repo.root)
    code, _, err = run(monkeypatch, capsys, ["hook", "pre-bash"], stdin=json.dumps(event))
    assert code == 2 and "BLOCKED for the reviewer" in err


def test_a_broken_guard_blocks_only_the_reviewer(monkeypatch, capsys):
    def broken(event):
        raise RuntimeError("boom")

    monkeypatch.setattr(hook, "pre_bash", broken)
    session = json.dumps({"tool_input": {"command": "ls"}})
    assert run(monkeypatch, capsys, ["hook", "pre-bash"], stdin=session)[0] == 0
    reviewer = json.dumps({"tool_input": {"command": "ls"}, "agent_type": hook.REVIEWER})
    assert run(monkeypatch, capsys, ["hook", "pre-bash"], stdin=reviewer)[0] == 2


def test_the_guards_are_gone(monkeypatch, capsys, repo):
    monkeypatch.chdir(repo.root)
    with pytest.raises(SystemExit) as exited:
        cli.main(["guard", "push"])
    assert exited.value.code == 2 and "invalid choice: 'guard'" in capsys.readouterr().err


def test_config_prints_the_resolved_settings(monkeypatch, capsys, repo):
    code, out, _ = run(monkeypatch, capsys, ["config"], cwd=repo.root)
    assert code == 0 and json.loads(out)["branches"] == {"integration": "main"}


def test_dash_c_runs_in_another_directory(monkeypatch, capsys, repo, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert cli.main(["-C", str(repo.root), "config"]) == 0
    assert json.loads(capsys.readouterr().out)["root"] == str(repo.root)


def test_a_reviewer_event_in_any_language_is_read(monkeypatch, capsys, repo):
    event = {"tool_input": {"command": "git stash  # сяэАН"}, "agent_type": hook.REVIEWER}
    event["cwd"] = str(repo.root)
    payload = json.dumps(event, ensure_ascii=False)
    code, _, err = run(monkeypatch, capsys, ["hook", "pre-bash"], stdin=payload)
    assert code == 2 and "BLOCKED for the reviewer" in err


def test_an_unreadable_reviewer_event_still_blocks(monkeypatch, capsys):
    payload = '{"agent_type": "lifecycle:reviewer", "tool_input": {'
    code, _, err = run(monkeypatch, capsys, ["hook", "pre-bash"], stdin=payload)
    assert code == 2 and "guard failed" in err


def test_where_names_the_folder_holding_the_reviewer(monkeypatch, capsys, tmp_path):
    """The install check runs it before the repository has a .lifecycle.toml."""
    code, out, _ = run(monkeypatch, capsys, ["where"], cwd=tmp_path)
    assert code == 0 and (Path(out.strip()) / "agents" / "reviewer.md").is_file()


REMOVED = (
    ["upgraded"],
    ["guides", "check"],
    ["guides", "push", "-F", "x"],
    ["check"],
    ["version"],
    ["method", "task.md"],
    ["context"],
    ["upgrade"],
    ["unreleased", "HEAD"],
    ["lenses"],
    ["gap", "--title", "t", "--body-file", "b"],
    ["plan", "1"],
    ["tally", "--return", "base: Required: none"],
    ["home", "--check"],
    ["suite"],
    ["hook", "agy-pre-command"],
    ["hook", "agy-session-start"],
)


@pytest.mark.parametrize("argv", REMOVED, ids=[" ".join(argv[:2]) for argv in REMOVED])
def test_the_removed_subcommands_are_usage_errors(monkeypatch, capsys, repo, argv):
    """A gate, hook or doc still running one fails at once, naming it."""
    monkeypatch.chdir(repo.root)
    with pytest.raises(SystemExit) as exited:
        cli.main(argv)
    assert exited.value.code == 2 and "invalid choice" in capsys.readouterr().err


def test_output_is_utf8_whatever_the_console_page(tmp_path):
    import os
    import subprocess
    import sys

    folder = tmp_path / "проект"
    folder.mkdir()
    (folder / ".lifecycle.toml").write_text("", encoding="utf-8")
    tools = Path(__file__).resolve().parents[1] / "tools" / "lifecycle"
    result = subprocess.run(
        [sys.executable, str(tools), "-C", str(folder), "config"],
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        check=False,
    )
    assert result.returncode == 0 and "проект" in result.stdout.decode("utf-8")


def test_doctor_and_session_start_ask_no_remote(monkeypatch, capsys, repo):
    started = []
    real = subprocess.Popen

    class Recorded(real):
        def __init__(self, args, *rest, **kwargs):
            started.append(args if isinstance(args, str) else " ".join(map(str, args)))
            super().__init__(args, *rest, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", Recorded)
    assert run(monkeypatch, capsys, ["doctor"], cwd=repo.root)[0] == 0
    hook.session_start({"cwd": str(repo.root)})
    assert [command for command in started if "ls-remote" in command] == []


SETUP_REPO = {
    "id": "R",
    "nameWithOwner": "o/r",
    "name": "r",
    "owner": {"login": "o"},
    "visibility": "PUBLIC",
    "url": "https://github.com/o/r",
}


def fake_setup(monkeypatch, public=False, parked=(), rename=None):
    from lifecycle import board

    seen = {}
    monkeypatch.setattr(board, "gh", lambda *args, stdin=None: json.dumps(SETUP_REPO))

    def setup(repo, owner, number, report):
        seen.update(owner=owner, number=number)
        report("cards to write: 1")
        done = board.Setup(owner or "o", number or 7, "https://github.com/users/o/projects/7")
        done.workflows, done.public = ['turn on "Item closed" with Status: Done'], public
        done.parked, done.rename = list(parked), rename
        return done

    monkeypatch.setattr(board, "setup", setup)
    return seen


def test_board_setup_runs_with_no_settings_file(monkeypatch, capsys, tmp_path):
    seen = fake_setup(monkeypatch)
    code, out, _ = run(monkeypatch, capsys, ["board", "setup"], cwd=tmp_path)
    assert code == 0 and seen == {"owner": None, "number": None}
    assert out.splitlines()[0] == "cards to write: 1"
    assert '  [board]\n  owner = "o"\n  number = 7\n' in out
    assert "/projects/7/workflows" in out and '  turn on "Item closed" with Status: Done' in out
    assert "gh project edit 7 --owner o --visibility PUBLIC" in out


def test_board_setup_runs_where_the_settings_name_no_board(monkeypatch, capsys, repo):
    fake_setup(monkeypatch, public=True)
    code, out, _ = run(monkeypatch, capsys, ["board", "setup", "--number", "4"], cwd=repo.root)
    assert code == 0 and "number = 4" in out and "--visibility" not in out


def test_board_setup_fixes_the_board_the_settings_name(monkeypatch, capsys, repo):
    (repo.root / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\n\n[board]\nowner = "team"\nnumber = 9\n',
        encoding="utf-8",
    )
    seen = fake_setup(monkeypatch)
    code, out, _ = run(monkeypatch, capsys, ["board", "setup"], cwd=repo.root)
    assert code == 0 and seen == {"owner": "team", "number": 9} and "[board]" not in out


PARKED = "left in Backlog though its plan has a status: 2 card(s); the maintainer's call to move"


def test_board_setup_lists_the_cards_it_left_in_backlog_under_a_plan(monkeypatch, capsys, repo):
    (repo.root / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\n\n[board]\nowner = "team"\nnumber = 9\n',
        encoding="utf-8",
    )
    fake_setup(monkeypatch, parked=[12, 3])
    code, out, _ = run(monkeypatch, capsys, ["board", "setup"], cwd=repo.root)
    assert code == 0 and f"{PARKED} each one under way:\n" in out
    assert '  lifecycle board 3 "In Progress"\n  lifecycle board 12 "In Progress"\n' in out


def test_the_moves_for_another_board_wait_for_its_board_lines(monkeypatch, capsys, repo):
    (repo.root / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\n\n[board]\nowner = "team"\nnumber = 9\n',
        encoding="utf-8",
    )
    fake_setup(monkeypatch, parked=[12, 3])
    code, out, _ = run(monkeypatch, capsys, ["board", "setup", "--number", "4"], cwd=repo.root)
    tail = f"{PARKED} each one under way, once .lifecycle.toml names this board:\n"
    assert code == 0 and out.index("number = 4") < out.index(tail)


def test_board_setup_with_nothing_left_in_backlog_lists_nothing(monkeypatch, capsys, tmp_path):
    fake_setup(monkeypatch)
    code, out, _ = run(monkeypatch, capsys, ["board", "setup"], cwd=tmp_path)
    assert code == 0 and "left in Backlog" not in out and "rename" not in out


def test_board_setup_names_the_rename_of_a_fresh_table_view(monkeypatch, capsys, tmp_path):
    fake_setup(monkeypatch, rename="https://github.com/users/o/projects/7/views/1")
    code, out, _ = run(monkeypatch, capsys, ["board", "setup"], cwd=tmp_path)
    assert (
        code == 0
        and (
            'in the web UI, https://github.com/users/o/projects/7/views/1: rename "View 1" to '
            '"Table" (no API renames a view)\n'
        )
        in out
    )


def fake_move(monkeypatch, capsys, repo):
    """`board.move` recording its call, and the output printed by the time each card is."""
    from lifecycle import board

    (repo.root / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\n\n[board]\nowner = "o"\nnumber = 9\n', encoding="utf-8"
    )
    moved, printed = [], []

    def move(issues, column, owner, number, after, report):
        moved.append((list(issues), column, owner, number, after))
        for issue in issues:
            report(f"#{issue}: {column}, placed (ITEM-{issue})")
            printed.append(capsys.readouterr().out)
        return [f"ITEM-{issue}" for issue in issues]

    monkeypatch.setattr(board, "move", move)
    return moved, printed


def test_board_moves_a_card_by_its_number(monkeypatch, capsys, repo):
    moved, printed = fake_move(monkeypatch, capsys, repo)
    code, _, _ = run(monkeypatch, capsys, ["board", "4", "In Progress"], cwd=repo.root)
    assert code == 0 and moved == [([4], "In Progress", "o", 9, None)]
    assert printed == ["#4: In Progress, placed (ITEM-4)\n"]


def test_board_moves_cards_in_order_each_line_printed_as_its_card_is_placed(
    monkeypatch, capsys, repo
):
    moved, printed = fake_move(monkeypatch, capsys, repo)
    argv = ["board", "12", "7", "9", "Ready", "--after", "4"]
    code, _, _ = run(monkeypatch, capsys, argv, cwd=repo.root)
    assert code == 0 and moved == [([12, 7, 9], "Ready", "o", 9, 4)]
    assert printed == [f"#{n}: Ready, placed (ITEM-{n})\n" for n in (12, 7, 9)]


def test_board_help_gives_both_shapes_and_ready_s_rule(capsys):
    with pytest.raises(SystemExit):
        cli.main(["board", "-h"])
    out = " ".join(capsys.readouterr().out.split())
    assert out.startswith(
        "usage: lifecycle board N... COLUMN [--after M] lifecycle board setup [--number NUMBER]"
    )
    assert "(Ready only on the maintainer's triage call)" in out
    assert '(Backlog, Ready, "In Progress", Done)' in out


@pytest.mark.parametrize(
    ("argv", "says"),
    [
        (["board", "setup", "Done"], "takes no column"),
        (["board", "setup", "--after", "4"], "--after is a move's"),
        (["board", "4"], "#4 needs a column"),
        (["board", "12", "7"], "#7 needs a column"),
        (["board", "Ready"], "Ready needs the issues' numbers"),
        (["board", "4", "Redy"], "'Redy' is not a column"),
        (
            ["board", "12", "In", "Progress"],
            "'Progress' is not a column: Backlog, Ready, \"In Progress\", Done",
        ),
        (["board", "four", "Done"], "not an issue number or setup"),
        (["board", "12", "x", "Ready"], "'x' is not an issue number"),
        (["board", "12", "7", "12", "Ready"], "#12 is listed twice"),
        (["board", "12", "7", "Ready", "--after", "7"], "--after 7 is a card this move places"),
        (["board", "4", "Done", "--number", "3"], "--number is setup's"),
    ],
)
def test_a_board_call_out_of_shape_is_a_usage_error(monkeypatch, capsys, repo, argv, says):
    monkeypatch.chdir(repo.root)
    with pytest.raises(SystemExit) as exited:
        cli.main(argv)
    assert exited.value.code == 2 and says in capsys.readouterr().err


KIT = Path(__file__).resolve().parents[1]


def _choices(parser, dest):
    """The names a parser's subparsers action named ``dest`` takes."""
    action = next(a for a in parser._actions if getattr(a, "dest", None) == dest)
    return action.choices


def test_each_subcommand_the_task_core_names_is_one_the_parser_takes():
    """A subcommand cut from the tools while a skill still runs it breaks every task."""
    commands = _choices(cli.parser(), "command")
    core = [KIT / "method" / "task.md", *sorted((KIT / "skills").glob("*/SKILL.md"))]
    named = {
        (path.relative_to(KIT).as_posix(), word)
        for path in core
        for word in re.findall(r"`lifecycle ([a-z]+)\b", path.read_text(encoding="utf-8"))
    }
    assert named and [hit for hit in sorted(named) if hit[1] not in commands] == []


def test_each_hook_the_plugin_wires_is_an_event_lifecycle_hook_takes():
    """A wired hook whose event the command no longer takes fails at every firing."""
    events = _choices(_choices(cli.parser(), "command")["hook"], "event")
    wired = json.loads((KIT / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
    commands = [h["command"] for groups in wired.values() for g in groups for h in g["hooks"]]
    assert commands and [c for c in commands if c.rsplit(" hook ", 1)[1] not in events] == []
