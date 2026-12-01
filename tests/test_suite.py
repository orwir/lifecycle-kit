import json
import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from lifecycle import cli, suite
from lifecycle.config import load

KIT = Path(__file__).resolve().parents[1]
START = datetime(2026, 1, 1, 12, tzinfo=UTC)
SLEEP = f'"{sys.executable}" -c "import time; time.sleep(0.12)"'


class Repo:
    """A scratch repository on the kit, committed at dates the test sets."""

    def __init__(self, root: Path, settings: str):
        self.root = root
        self.day = 0
        root.mkdir()
        self.git("init", "-q", "-b", "main")
        self.write(".lifecycle.toml", settings)

    def git(self, *args):
        env = {**os.environ, "GIT_AUTHOR_DATE": self.stamp, "GIT_COMMITTER_DATE": self.stamp}
        return subprocess.run(
            ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", *args],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        ).stdout.strip()

    @property
    def stamp(self):
        return (START + timedelta(days=self.day)).isoformat()

    def write(self, path, text):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text(text, encoding="utf-8", newline="\n")

    def lines(self, path, count):
        self.write(path, "".join(f"line {n}\n" for n in range(count)))

    def commit(self, day, message="change"):
        self.day = day
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def check(self, day, timed=False):
        return suite.check(load(self.root), timed=timed, now=START + timedelta(days=day))


SETTINGS = '[suite]\ntests = ["tests"]\nsource = ["src"]\n'


@pytest.fixture
def made(tmp_path):
    """Tests and source at 100 lines each, then a test-suite review of them on day 10."""
    repo = Repo(tmp_path / "repo", SETTINGS)
    repo.lines("tests/test_a.py", 100)
    repo.lines("src/a.py", 100)
    repo.commit(0, "start")
    repo.write("docs/reviews/2026-01-test-suite-review.md", "# Review\n")
    repo.commit(10, "docs: a test suite review")
    return repo


def test_tests_growing_by_a_quarter_faster_than_the_source_fire_growth(made):
    made.lines("tests/test_a.py", 130)
    made.lines("src/a.py", 110)
    made.commit(20)
    report = made.check(21)
    assert (report.tests, report.source, report.then) == (130, 110, (100, 100))
    assert report.due == [f"{suite.DUE} growth: tests +30% since the last review, source +10%"]


@pytest.mark.parametrize(
    ("tests", "source"),
    [(124, 100), (130, 140)],
    ids=["under-a-quarter", "source-grew-faster"],
)
def test_growth_under_a_quarter_or_slower_than_the_source_does_not_fire(made, tests, source):
    made.lines("tests/test_a.py", tests)
    made.lines("src/a.py", source)
    made.commit(20)
    report = made.check(21)
    assert report.then == (100, 100) and report.due == []
    assert report.lines(load(made.root).suite)[-1] == f"{suite.DUE} no"


def test_growth_and_size_decide_on_the_figures_printed(made):
    made.lines("tests/test_a.py", 1246)
    made.lines("src/a.py", 1000)
    made.commit(20)
    made.write("docs/reviews/2026-02-test-suite-review.md", "# Review\n")
    made.commit(21)
    made.lines("tests/test_a.py", 1552)
    made.commit(22)
    report = made.check(23)
    assert report.then == (1246, 1000)
    assert report.due == [f"{suite.DUE} growth: tests +25% since the last review, source +0%"]


def test_a_ratio_that_prints_as_one_and_a_half_is_not_over_it(tmp_path):
    repo = Repo(tmp_path / "repo", SETTINGS)
    repo.lines("tests/test_a.py", 1504)
    repo.lines("src/a.py", 1000)
    repo.commit(0)
    report = repo.check(1)
    assert report.ratio == 1.5 and report.due == []


def test_a_root_created_since_the_review_leaves_growth_unread_and_says_why(tmp_path):
    repo = Repo(tmp_path / "repo", '[suite]\ntests = ["tests"]\nsource = ["src"]\n')
    repo.lines("spec/test_a.py", 100)
    repo.lines("src/a.py", 100)
    repo.write("docs/reviews/2026-01-codebase-review.md", "# Review\n")
    repo.commit(0)
    repo.git("mv", "spec", "tests")
    repo.commit(5, "rename the test root")
    report = repo.check(6)
    assert report.then is None and report.due == []
    unread = f"{suite.UNREAD} growth: tests counted no lines at {report.anchor.commit[:7]}"
    assert report.unread == [unread]
    lines = report.lines(load(repo.root).suite)
    assert lines[-2:] == [unread, f"{suite.DUE} no, of the triggers read"]


def test_the_review_is_anchored_on_its_last_commit_after_its_own_cuts(made):
    made.lines("tests/test_a.py", 60)
    made.commit(12, "test: the review's cuts")
    made.write("docs/reviews/2026-01-test-suite-review.md", "# Review, frozen\n")
    frozen = made.commit(14, "docs: freeze the review")
    made.lines("tests/test_a.py", 80)
    made.commit(20)
    report = made.check(21)
    assert report.anchor.commit == frozen and report.then == (60, 100)
    assert report.due == [f"{suite.DUE} growth: tests +33% since the last review, source +0%"]


def test_the_newest_test_suite_or_code_review_counts_and_other_kinds_do_not(made):
    made.write("docs/reviews/2026-02-codebase-review.md", "# Code review\n")
    code = made.commit(30)
    made.write("docs/reviews/2026-03-ux-review.md", "# UX review\n")
    made.commit(40)
    report = made.check(41)
    assert report.anchor.review == "docs/reviews/2026-02-codebase-review.md"
    assert report.anchor.commit == code


@pytest.mark.parametrize(("tests", "due"), [(151, True), (150, False)])
def test_with_no_review_on_record_size_fires_over_one_and_a_half_times_the_source(
    tmp_path, tests, due
):
    repo = Repo(tmp_path / "repo", SETTINGS)
    repo.lines("tests/test_a.py", tests)
    repo.lines("src/a.py", 100)
    repo.commit(0)
    report = repo.check(1)
    assert report.anchor.review is None and report.then is None
    size = (
        f"{suite.DUE} size: tests {tests / 100:.2f}x the source, no review of the suite on record"
    )
    assert report.due == ([size] if due else [])


@pytest.mark.parametrize(("day", "due"), [(100, True), (99, False)])
def test_cadence_fires_ninety_days_after_the_last_review(made, day, due):
    report = made.check(day)
    assert report.days == day - 10
    cadence = f"{suite.DUE} cadence: {day - 10} days since the last review"
    assert report.due == ([cadence] if due else [])


def test_with_no_review_on_record_cadence_counts_from_the_first_commit(tmp_path):
    repo = Repo(tmp_path / "repo", SETTINGS)
    repo.lines("tests/test_a.py", 10)
    repo.lines("src/a.py", 10)
    repo.commit(0)
    report = repo.check(95)
    assert report.anchor.review is None
    assert report.due == [f"{suite.DUE} cadence: 95 days since the first commit"]
    assert "counting from the first commit" in report.lines(load(repo.root).suite)[3]


def test_releases_count_the_version_tags_since_the_review_alone(tmp_path):
    repo = Repo(tmp_path / "repo", SETTINGS)
    repo.lines("tests/test_a.py", 10)
    repo.lines("src/a.py", 10)
    repo.commit(0)
    repo.git("tag", "v0.1.0")
    repo.write("docs/reviews/2026-01-test-suite-review.md", "# Review\n")
    repo.commit(1)
    for day, tag in ((2, "v0.2.0"), (3, "v0.3.0"), (4, "nightly")):
        repo.lines("src/a.py", 10 + day)
        repo.commit(day)
        repo.git("tag", tag)
    assert repo.check(5).releases == 2


def test_a_suite_over_its_budget_fires_and_its_time_is_printed(tmp_path):
    repo = Repo(tmp_path / "repo", SETTINGS + f"command = '{SLEEP}'\nbudget = 0.1\n")
    repo.lines("tests/test_a.py", 10)
    repo.lines("src/a.py", 10)
    repo.commit(0)
    report = repo.check(1, timed=True)
    assert report.seconds >= 0.12
    assert report.due == [
        f"{suite.DUE} budget: the suite took {report.seconds:.1f} s, over its 0.1 s"
    ]
    assert f"time: {report.seconds:.1f} s, budget 0.1 s" in report.lines(load(repo.root).suite)


def test_a_suite_within_its_budget_or_with_none_fires_nothing(tmp_path):
    repo = Repo(tmp_path / "repo", SETTINGS + f"command = '{SLEEP}'\n")
    repo.lines("tests/test_a.py", 10)
    repo.lines("src/a.py", 10)
    repo.commit(0)
    report = repo.check(1, timed=True)
    assert report.seconds >= 0.12 and report.due == []
    assert f"time: {report.seconds:.1f} s, no budget set" in report.lines(load(repo.root).suite)
    assert repo.check(1).seconds is None


def test_with_no_command_the_time_is_not_measured_and_the_rest_stands(made):
    report = made.check(11, timed=True)
    lines = report.lines(load(made.root).suite)
    assert "time: not measured: no [suite] command" in lines and lines[-1] == f"{suite.DUE} no"


def test_a_failing_suite_command_reports_no_time(tmp_path):
    repo = Repo(tmp_path / "repo", SETTINGS + f'command = \'"{sys.executable}" -c "exit(3)"\'\n')
    repo.lines("tests/test_a.py", 10)
    repo.lines("src/a.py", 10)
    repo.commit(0)
    with pytest.raises(suite.SuiteError) as failed:
        repo.check(1, timed=True)
    assert str(failed.value).startswith(
        "the suite failed (exit 3) and was not timed: make it pass, or correct [suite] command: "
        f'"{sys.executable}" -c "exit(3)"'
    )


def test_an_abbreviated_time_flag_is_a_usage_error(monkeypatch, capsys, made):
    monkeypatch.chdir(made.root)
    with pytest.raises(SystemExit) as usage:
        cli.main(["suite", "--tim"])
    assert usage.value.code == 2 and "unrecognized arguments: --tim" in capsys.readouterr().err


def test_without_suite_settings_it_names_the_keys_to_set(tmp_path):
    repo = Repo(tmp_path / "repo", '[branches]\nintegration = "main"\n')
    repo.lines("tests/test_a.py", 10)
    repo.commit(0)
    with pytest.raises(suite.SuiteError, match=r"no \[suite\] in \.lifecycle\.toml: set tests"):
        repo.check(1)


def test_a_pathspec_that_matches_nothing_at_head_is_named(tmp_path):
    repo = Repo(tmp_path / "repo", '[suite]\ntests = ["tests", "spec"]\nsource = ["src"]\n')
    repo.lines("tests/test_a.py", 10)
    repo.lines("src/a.py", 10)
    repo.commit(0)
    with pytest.raises(suite.SuiteError, match=r"\[suite\] tests: 'spec' matches no tracked"):
        repo.check(1)


def test_lines_are_counted_at_the_commit_not_in_the_working_tree(made):
    made.lines("tests/test_a.py", 500)
    report = made.check(11)
    assert report.tests == 100 and report.due == []


def test_the_cli_prints_the_report_and_its_json(monkeypatch, capsys, made):
    monkeypatch.chdir(made.root)
    assert cli.main(["suite"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "tests: 100 lines (tests)" and out[2] == "ratio: 1.00"
    assert cli.main(["suite", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["review"] == "docs/reviews/2026-01-test-suite-review.md"
    assert (data["then"], data["seconds"]) == ({"tests": 100, "source": 100}, None)


def test_the_cli_exits_1_with_a_lifecycle_line_where_it_cannot_read(monkeypatch, capsys, tmp_path):
    repo = Repo(tmp_path / "repo", "")
    repo.lines("tests/test_a.py", 10)
    repo.commit(0)
    monkeypatch.chdir(repo.root)
    assert cli.main(["suite"]) == 1
    assert capsys.readouterr().err.startswith("lifecycle: no [suite] in .lifecycle.toml")


def test_the_release_skill_runs_the_suite_and_reads_its_markers_and_exit_code():
    skill = (KIT / "skills" / "release" / "SKILL.md").read_text(encoding="utf-8")
    step = next(line for line in skill.splitlines() if "lifecycle suite --time" in line)
    assert f"`{suite.DUE}`" in step and f"`{suite.UNREAD}`" in step and "exit 1" in step
