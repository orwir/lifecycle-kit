"""The test suite against its source since the last review of it, and whether a test-suite
review is due: the numbers behind ``codebase_review.md`` § When to use's triggers.

Lines are counted at a commit, never in the working tree, so the same commit always gives
the same numbers. The last review of the suite is the newest test-suite or code review in
``docs/reviews/``, anchored on the last commit that changed its document: its freeze, after
the review's own cuts landed.
"""

from __future__ import annotations

import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime

from .config import Config, Suite

#: The marker each fired trigger's line starts with; the release skill reads it.
DUE = "due:"
#: The marker of a trigger that could not be computed, which the release names as unread.
UNREAD = "unread:"
# The thresholds are hypotheses from one repository's three baselines and the kit's one
# review, to be re-derived as reviews record more (method/codebase_review.md 10.A).
#: Growth: the test lines grew by this many percent since the last review, faster than the
#: source.
GROWTH = 25
#: Size, with no review on record: the test lines over this multiple of the source's.
SIZE = 1.5
#: Cadence: days since the last review, or since the first commit where none is on record.
CADENCE_DAYS = 90
REVIEWS = "docs/reviews"
_REVIEW = re.compile(r"-(test-suite|codebase)-review\.md$")
_RELEASE_TAGS = "v[0-9]*"


class SuiteError(Exception):
    pass


@dataclass(frozen=True)
class Anchor:
    """Where the count of days and releases starts: a review's document or the first commit."""

    commit: str
    date: datetime
    review: str | None = None


@dataclass
class Report:
    tests: int
    source: int
    anchor: Anchor
    days: int
    releases: int
    then: tuple[int, int] | None = None
    seconds: float | None = None
    budget: float | None = None
    timed: bool = False
    unread: list[str] = field(default_factory=list)
    due: list[str] = field(default_factory=list)

    @property
    def ratio(self) -> float:
        """Rounded as printed, so the size trigger decides on the figure the reader sees."""
        return round(self.tests / self.source, 2)

    def lines(self, suite: Suite) -> list[str]:
        out = [
            f"tests: {self.tests} lines ({' '.join(suite.tests)})",
            f"source: {self.source} lines ({' '.join(suite.source)})",
            f"ratio: {self.ratio:.2f}",
        ]
        short, day = self.anchor.commit[:7], self.anchor.date.date().isoformat()
        if self.anchor.review:
            out.append(f"last review: {self.anchor.review} at {short} ({day})")
        else:
            out.append(f"last review: none in {REVIEWS}; counting from the first commit {short}")
        since = f"{self.days} day(s), {self.releases} release(s)"
        if self.then:
            tests, source = _growth(self.tests, self.then[0]), _growth(self.source, self.then[1])
            out.append(f"since then: tests {tests:+d}%, source {source:+d}%, {since}")
        else:
            out.append(f"since then: {since}")
        if self.timed:
            out.append(_time_line(self.seconds, self.budget))
        out.extend(self.unread)
        read = ", of the triggers read" if self.unread else ""
        out.extend(self.due or [f"{DUE} no{read}"])
        return out

    def as_dict(self) -> dict:
        return {
            "tests": self.tests,
            "source": self.source,
            "ratio": self.ratio,
            "review": self.anchor.review,
            "since": {"commit": self.anchor.commit, "date": self.anchor.date.isoformat()},
            "then": None if self.then is None else {"tests": self.then[0], "source": self.then[1]},
            "days": self.days,
            "releases": self.releases,
            "seconds": self.seconds,
            "budget": self.budget,
            "unread": [line.removeprefix(UNREAD).strip() for line in self.unread],
            "due": [line.removeprefix(DUE).strip() for line in self.due],
        }


def _time_line(seconds: float | None, budget: float | None) -> str:
    if seconds is None:
        return "time: not measured: no [suite] command"
    if budget is None:
        return f"time: {seconds:.1f} s, no budget set"
    return f"time: {seconds:.1f} s, budget {budget:g} s"


def _growth(now: int, then: int) -> int:
    """Whole percents, as printed, so the growth trigger decides on the figure shown."""
    return round((now / then - 1) * 100)


def _git(root, *args: str, ok: tuple[int, ...] = (0,)) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode not in ok:
        raise SuiteError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def lines_at(root, commit: str, specs: tuple[str, ...]) -> int:
    """The lines of text in the files ``specs`` match at ``commit``; binary files count none."""
    out = _git(root, "grep", "-I", "-c", "-e", "", commit, "--", *specs, ok=(0, 1))
    return sum(int(line.rsplit(":", 1)[1]) for line in out.splitlines() if line)


def _date(text: str) -> datetime:
    return datetime.fromisoformat(text.strip())


def last_review(root) -> Anchor | None:
    """The newest test-suite or code review on record, at the last commit that changed it."""
    names = _git(root, "ls-tree", "--name-only", "HEAD", f"{REVIEWS}/", ok=(0, 128)).split()
    found = []
    for path in (name for name in names if _REVIEW.search(name)):
        commit, date = _git(root, "log", "-1", "--format=%H %cI", "HEAD", "--", path).split()
        found.append(Anchor(commit=commit, date=_date(date), review=path))
    return max(found, key=lambda anchor: anchor.date, default=None)


def first_commit(root) -> Anchor:
    roots = _git(root, "log", "--max-parents=0", "--format=%H %cI", "HEAD").splitlines()
    commit, date = min((line.split() for line in roots), key=lambda pair: _date(pair[1]))
    return Anchor(commit=commit, date=_date(date))


def releases_since(root, commit: str) -> int:
    tags = _git(root, "tag", "--list", _RELEASE_TAGS, "--merged", "HEAD", "--no-merged", commit)
    return len(tags.split())


def time_suite(command: str, root) -> float:
    """Run the whole suite once and say how long it took; a failing run times nothing."""
    print(f"suite: running {command}", file=sys.stderr, flush=True)
    start = time.perf_counter()
    result = subprocess.run(
        command,
        shell=True,
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    seconds = time.perf_counter() - start
    if result.returncode != 0:
        tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-20:])
        raise SuiteError(
            f"the suite failed (exit {result.returncode}) and was not timed: make it pass, "
            f"or correct [suite] command: {command}" + (f"\n{tail}" if tail else "")
        )
    return seconds


def check(config: Config, timed: bool = False, now: datetime | None = None) -> Report:
    suite = config.suite
    if suite is None:
        raise SuiteError(
            "no [suite] in .lifecycle.toml: set tests and source, git pathspecs of the test "
            "and source roots"
        )
    root = config.root
    counts = {}
    for key, specs in (("tests", suite.tests), ("source", suite.source)):
        for spec in specs:
            if lines_at(root, "HEAD", (spec,)) == 0:
                raise SuiteError(f"[suite] {key}: {spec!r} matches no tracked text at HEAD")
        counts[key] = lines_at(root, "HEAD", specs)
    review = last_review(root)
    anchor = review or first_commit(root)
    now = now or datetime.now(UTC)
    report = Report(
        tests=counts["tests"],
        source=counts["source"],
        anchor=anchor,
        days=(now - anchor.date).days,
        releases=releases_since(root, anchor.commit),
        budget=suite.budget,
        timed=timed,
    )
    if review:
        then = (
            lines_at(root, review.commit, suite.tests),
            lines_at(root, review.commit, suite.source),
        )
        empty = [key for key, count in zip(("tests", "source"), then, strict=True) if not count]
        if empty:
            report.unread.append(
                f"{UNREAD} growth: {' and '.join(empty)} counted no lines at {review.commit[:7]}"
            )
        else:
            report.then = then
            tests, source = _growth(report.tests, then[0]), _growth(report.source, then[1])
            if tests >= GROWTH and tests > source:
                report.due.append(
                    f"{DUE} growth: tests {tests:+d}% since the last review, source {source:+d}%"
                )
    elif report.ratio > SIZE:
        report.due.append(
            f"{DUE} size: tests {report.ratio:.2f}x the source, no review of the suite on record"
        )
    if report.days >= CADENCE_DAYS:
        since = "the last review" if review else "the first commit"
        report.due.append(f"{DUE} cadence: {report.days} days since {since}")
    if timed and suite.command:
        report.seconds = time_suite(suite.command, root)
        if suite.budget is not None and report.seconds > suite.budget:
            report.due.append(
                f"{DUE} budget: the suite took {report.seconds:.1f} s, over its {suite.budget:g} s"
            )
    return report
