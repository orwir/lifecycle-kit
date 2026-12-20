"""The journeys: the ``lifecycle`` calls the skills make, in their order, through
``cli.main`` on a real clone with a bare origin. GitHub alone is fake, at the ``gh`` process
(``tests/github.py``), and the clock's waits are 0. Each journey reads the exit code and the
stream of each line, as a skill does, and was shown to fail on a defect planted at each join
it crosses."""

import io
import json

import pytest
from conftest import commit, git
from github import SITE, GitHub
from lifecycle import ci, cli, kit_version, ship

SETTINGS = (
    '[branches]\nintegration = "next"\n\n'
    '[board]\nowner = "o"\nnumber = 9\n\n'
    '[release]\nworkflow = "release.yml"\n\n'
    '[review.lenses.model-facing]\npaths = ["skills/"]\nread = ["AGENTS.md"]\n'
)
FILES = {
    ".lifecycle.toml": SETTINGS,
    ".github/workflows/ci.yml": (
        "on:\n  push:\n    branches: [next, 'hotfix/**']\n  pull_request:\n    branches: [next]\n"
    ),
}


@pytest.fixture
def github(clone_of, monkeypatch):
    """A clone of a repository on the kit, and its GitHub, which answers every ``gh``."""
    clone = clone_of(FILES)
    fake = GitHub(clone.origin)
    monkeypatch.setattr("subprocess.run", fake)
    for module, name in ((ci, "POLL_SECONDS"), (ci, "FIND_SECONDS"), (ship, "POLL_SECONDS")):
        monkeypatch.setattr(module, name, 0)
    fake.clone = clone
    return fake


@pytest.fixture
def lifecycle(monkeypatch, capsys):
    """``lifecycle <argv>`` run in ``where``: its exit code, stdout and stderr."""

    def run(where, *argv, stdin=""):
        monkeypatch.chdir(where)
        monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(stdin.encode("utf-8"))))
        code = cli.main(list(argv))
        out = capsys.readouterr()
        return code, out.out, out.err

    return run


def posix(path):
    return path.resolve().as_posix()


def short(tree):
    return git(tree, "rev-parse", "--short", "HEAD")


def test_a_task_lands_on_the_integration_branch(github, lifecycle):
    """The task's checkpoints, the review skill's coordinates, then the complete skill's
    landing commit, its landing once rebased, and tidy."""
    clone = github.clone
    github.issues.add(12)
    branch = "feat/12-new-skill"
    tree = clone.task(branch)
    forked = git(tree, "rev-parse", "HEAD")
    (tree / "skills").mkdir()
    (tree / "skills" / "new.md").write_text("a skill\n", encoding="utf-8")
    git(tree, "add", "skills/new.md")
    code, out, err = lifecycle(tree, "checkpoint")
    assert (code, err) == (0, "")
    assert out == f"committed {short(tree)} on {branch}\npushed to origin's {branch}\n"
    (tree / "skills" / "new.md").write_text("a skill, as reviewed\n", encoding="utf-8")
    git(tree, "add", "skills/new.md")
    code, out, err = lifecycle(tree, "checkpoint")
    assert (code, out, err) == (
        0,
        f"amended {short(tree)} on {branch}\npushed to origin's {branch}\n",
        "",
    )
    assert git(clone.origin, "rev-parse", f"refs/heads/{branch}") == git(tree, "rev-parse", "HEAD")

    assert lifecycle(tree, "base") == (0, f"{forked}\n", "")
    assert lifecycle(tree, "lenses", forked) == (0, "base\nmodel-facing: skills/new.md\n", "")

    message = clone.tmp / "message.txt"
    message.write_text("feat: add a skill\n\nCloses #12\n", encoding="utf-8")
    code, out, err = lifecycle(tree, "checkpoint", "-F", str(message))
    assert (code, err) == (0, "")
    assert git(tree, "log", "--format=%s", f"{forked}..HEAD") == "feat: add a skill"

    clone.elsewhere("other")
    code, out, err = lifecycle(tree, "land")
    assert (code, err) == (1, "")
    assert out.startswith("origin's next has a commit HEAD lacks: `git fetch origin`, rebase")
    git(tree, "fetch", "-q", "origin")
    git(tree, "rebase", "-q", "origin/next")
    pushed = git(tree, "rev-parse", "HEAD")
    code, out, err = lifecycle(tree, "land")
    assert (code, err) == (0, "")
    assert out == (
        f"pushed {short(tree)} to origin's next\n"
        f"branch {branch} on origin: deleted after the landing\n"
    )
    assert git(clone.origin, "rev-parse", "refs/heads/next") == pushed
    assert git(clone.origin, "branch", "--list", branch) == ""

    github.ci(pushed, "next")
    code, out, err = lifecycle(tree, "ci", pushed[:8], "--ref", "next")
    assert (code, err) == (0, "")
    assert out.splitlines()[-1] == f"ci: passed on {pushed[:8]} (next): ci {SITE}/actions/runs/1"

    assert lifecycle(tree, "board", "12", "Done") == (
        0,
        "#12: Done, top of the column (ITEM-12)\n",
        "",
    )
    assert github.column("Done") == [12]

    code, out, err = lifecycle(clone.primary, "tidy")
    lines = out.splitlines()
    assert (code, err) == (0, "")
    assert lines[0] == (
        f"primary checkout {posix(clone.primary)}: fast-forwarded next by 2 commit(s) to "
        f"{git(clone.primary, 'rev-parse', '--short', 'HEAD')}"
    )
    assert git(clone.primary, "rev-parse", "HEAD") == pushed
    assert lines[1:] == [
        f"landed {posix(tree)}, branch {branch}",
        "1 other landed worktree(s): on the maintainer's word, `lifecycle tidy --remove` "
        "removes them",
    ]

    code, _, err = lifecycle(clone.primary, "tidy", "--remove")
    assert (code, err) == (0, "")
    assert not tree.exists() and git(clone.primary, "branch", "--list", branch) == ""


def test_a_task_lands_with_no_remote(clone_of, lifecycle):
    """The complete skill's landing in a clone with no remote: `land` from the task's
    worktree, tidy there keeping it, then tidy from the primary checkout removing it."""
    clone = clone_of()
    git(clone.primary, "remote", "remove", "origin")
    tree = clone.tmp / "task-1"
    git(clone.primary, "worktree", "add", "-q", "-b", "task-1", str(tree), "next")
    made = commit(tree, "work")
    short = git(tree, "rev-parse", "--short", made)

    assert lifecycle(tree, "land") == (
        0,
        f"{posix(clone.primary)}: fast-forwarded next by 1 commit(s) to {short}\n",
        "",
    )
    assert git(clone.primary, "rev-parse", "next") == made
    again = f"next holds HEAD ({short}) already: nothing to land\n"
    assert lifecycle(tree, "land") == (0, again, "")

    code, out, err = lifecycle(tree, "tidy")
    assert (code, err) == (0, "")
    assert out.splitlines() == [
        f"primary checkout {posix(clone.primary)}: no origin/next in this clone, nothing to "
        "follow: what landed is judged against the local next",
        f"kept {posix(tree)}: the checkout this runs in",
        "no other landed worktree or branch to remove",
    ]
    code, out, err = lifecycle(clone.primary, "tidy")
    assert (code, err) == (0, "")
    assert out.splitlines()[1:] == [
        f"landed {posix(tree)}, branch task-1",
        "1 other landed worktree(s): on the maintainer's word, `lifecycle tidy --remove` "
        "removes them",
    ]
    code, _, err = lifecycle(clone.primary, "tidy", "--remove")
    assert (code, err) == (0, "")
    assert not tree.exists() and git(clone.primary, "branch", "--list", "task-1") == ""
    assert lifecycle(clone.primary, "doctor") == (0, f"on kit {kit_version()}, nothing to do\n", "")


def test_a_refused_landing_exits_1_and_changes_nothing(clone_of, lifecycle):
    clone = clone_of()
    git(clone.primary, "remote", "remove", "origin")
    tree = clone.tmp / "task-1"
    git(clone.primary, "worktree", "add", "-q", "-b", "task-1", str(tree), "next")
    commit(tree, "work")
    before = commit(clone.primary, "landed-since")
    assert lifecycle(tree, "land") == (
        1,
        "next has 1 commit(s) HEAD lacks: rebase onto next, run the gate, then land again; "
        "nothing changed\n",
        "",
    )
    assert git(clone.primary, "rev-parse", "next") == before


def test_a_red_push_read_by_hand_names_its_failed_step(github, lifecycle):
    clone = github.clone
    pushed = clone.land(clone.task("task-3"))
    github.ci(pushed, "next", failed="Run pytest")
    code, out, err = lifecycle(clone.primary, "ci", pushed[:8])
    assert code == ci.FAILED
    assert out == f"ci: waiting on 1 run(s) on {pushed[:8]} (next)\n"
    assert err == (
        f"ci: failed on {pushed[:8]} (next): ci ended failure at test > Run pytest: "
        f"{SITE}/actions/runs/1\n"
    )


def test_triage_places_the_cards_in_order_and_a_failure_partway_is_run_again(github, lifecycle):
    """The maintainer's call: cards after #4, each line out as its card is placed."""
    clone = github.clone
    github.issues.update({4, 7, 12})
    assert lifecycle(clone.primary, "board", "4", "Todo")[0] == 0
    github.refuse("project", "item-add", "9", "--url", f"{SITE}/issues/7")
    code, out, err = lifecycle(clone.primary, "board", "12", "7", "Todo", "--after", "4")
    assert code == 1
    assert out == "#12: Todo, after #4 (ITEM-12)\n"
    assert err == (
        "lifecycle: moving #7 to Todo: gh project item-add failed: HTTP 502: Bad Gateway; "
        "the cards before it are placed, and the same command again makes the whole order\n"
    )
    github.refused.clear()
    code, out, _ = lifecycle(clone.primary, "board", "12", "7", "Todo", "--after", "4")
    assert code == 0
    assert out == "#12: Todo, after #4 (ITEM-12)\n#7: Todo, after #12 (ITEM-7)\n"
    assert github.column("Todo") == [4, 12, 7]


def test_a_pull_request_lands_by_squash_and_tidy_follows_it(github, lifecycle):
    clone = github.clone
    tree = clone.task("feat")
    commit(tree, "feat-work")
    git(tree, "push", "-q", "-u", "origin", "feat")
    github.pull_request(7, "feat", "next")

    code, out, err = lifecycle(tree, "ci", "--pr", "7")
    assert (code, err) == (0, "")
    assert out.splitlines() == [
        "ci: waiting on 1 check(s) on PR #7",
        "ci: passed on PR #7: 1 check(s)",
    ]

    code, out, err = lifecycle(tree, "merge", "7")
    lines = out.splitlines()
    assert (code, err) == (0, "")
    assert lines[:2] == ["PR #7 merged by squash into next", "branch feat on origin: deleted"]
    assert "left with its worktree" in lines[-1]
    assert git(clone.origin, "for-each-ref", "refs/heads/feat") == ""

    squashed = git(clone.origin, "rev-parse", "refs/heads/next")
    code, out, _ = lifecycle(clone.primary, "tidy")
    assert code == 0 and git(clone.primary, "rev-parse", "HEAD") == squashed
    assert f"kept {posix(tree)}: its HEAD not on next (not landed, or squash-merged)" in out


def test_a_pull_request_with_a_failed_or_no_check_is_not_green(github, lifecycle):
    """Its checks are read against the workflows that run on a pull request into its base."""
    clone = github.clone
    tree = clone.task("feat")
    commit(tree, "feat-work")
    git(tree, "push", "-q", "-u", "origin", "feat")
    github.pull_request(7, "feat", "next", buckets=("pass", "fail"))
    code, _, err = lifecycle(tree, "ci", "--pr", "7")
    assert code == ci.FAILED
    assert err == f"ci: failed on PR #7: ci / test2 (fail): {SITE}/checks/2\n"
    github.pull_request(8, "feat", "next", buckets=())
    code, _, err = lifecycle(tree, "ci", "--pr", "8")
    assert code == ci.MISSING
    assert err.startswith("ci: missing: no check appeared on PR #8 after 5 reads")


def test_a_release_ships_the_reviewed_commit_and_refuses_a_head_moved_since(github, lifecycle):
    clone = github.clone
    head = clone.land(clone.task("task-1"))
    code, out, err = lifecycle(clone.primary, "release", head[:8])
    assert (code, err) == (0, "")
    assert out.splitlines() == [
        f"release: dispatched release.yml on next for {head[:8]}, run 1",
        f"release: shipped {head[:8]} from next: {SITE}/actions/runs/1",
    ]

    clone.land(clone.task("task-2"))
    code, out, err = lifecycle(clone.primary, "release", head[:8])
    assert code == ship.MOVED_SINCE_REVIEW
    assert err.startswith(
        f"release: refused: next moved since the review, so its head is not {head[:8]}. "
    )


def test_a_hotfix_is_read_and_ships_from_its_own_branch(github, lifecycle):
    """The complete skill reads the hotfix branch's CI; the release ships from it."""
    clone = github.clone
    tree = clone.task("hotfix-x")
    git(tree, "switch", "-q", "-c", "hotfix/x")
    fixed = commit(tree, "the-fix")
    git(tree, "push", "-q", "origin", "hotfix/x")
    github.ci(fixed, "hotfix/x")
    code, out, _ = lifecycle(tree, "ci", fixed[:8], "--ref", "hotfix/x")
    assert code == 0
    assert out.splitlines()[-1] == f"ci: passed on {fixed[:8]} (hotfix/x): ci {SITE}/actions/runs/1"
    code, out, _ = lifecycle(tree, "release", fixed, "--ref", "hotfix/x")
    assert code == 0
    assert (
        out.splitlines()[-1] == f"release: shipped {fixed[:8]} from hotfix/x: {SITE}/actions/runs/2"
    )


def test_a_session_started_behind_names_tidy_and_is_quiet_once_it_ran(github, lifecycle):
    clone = github.clone
    tree = clone.task("task-5")
    clone.land(clone.task("task-4"))
    event = json.dumps({"cwd": str(tree)})
    code, out, _ = lifecycle(tree, "hook", "session-start", stdin=event)
    assert code == 0
    assert out.startswith(
        f"lifecycle kit:\n- the primary checkout ({posix(clone.primary)}) has next 1 commit(s) "
        "behind origin/next: `lifecycle tidy` fast-forwards it"
    )
    assert lifecycle(tree, "tidy")[0] == 0
    assert lifecycle(tree, "hook", "session-start", stdin=event) == (0, "", "")


def test_a_fresh_session_start_fast_forwards_and_is_quiet_once_level(github, lifecycle):
    clone = github.clone
    tree = clone.task("task-5")
    clone.land(clone.task("task-4"))
    event = json.dumps({"cwd": str(tree), "source": "startup"})
    code, out, err = lifecycle(tree, "hook", "session-start", stdin=event)
    assert (code, err) == (0, "")
    short = git(clone.primary, "rev-parse", "--short", "origin/next")
    assert out == (
        f"lifecycle kit:\n- tidy: primary checkout {posix(clone.primary)}: fast-forwarded next "
        f"by 1 commit(s) to {short}\n"
    )
    assert git(clone.primary, "rev-parse", "HEAD") == git(clone.primary, "rev-parse", "origin/next")
    assert lifecycle(tree, "hook", "session-start", stdin=event) == (0, "", "")
