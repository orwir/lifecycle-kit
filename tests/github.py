"""GitHub as the kit reaches it, through the ``gh`` process: the one fake the journeys run
on, so each module's own wrapper (``ship.gh``, ``board.gh``) runs for real. It answers only
the calls it models, every flag and value matched; any other exits 1, as a call GitHub does
not know fails. The repository is a bare ``origin``: a merge writes a commit there, a branch
deleted through the API goes from there."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from urllib.parse import unquote

OWNER, NAME = "o", "r"
SITE = f"https://github.com/{OWNER}/{NAME}"
BOARD = 9
PROJECT, FIELD = "P", "F"
COLUMNS = {"Backlog": "b", "Todo": "t", "In Progress": "p", "Done": "d"}
PUSH_RUNS = (
    "databaseId,workflowName,workflowDatabaseId,status,conclusion,url,headSha,headBranch,event"
)
CHECKS = "name,bucket,link,workflow"
PULL = {"state", "headRefName", "headRefOid", "baseRefName", "isCrossRepository"}
RUN = {"status", "conclusion", "url", "jobs"}
REFS = "repos/{owner}/{repo}/git/refs/heads/"
ON_BOARD = (str(BOARD), "--owner", OWNER, "--format", "json")
MOVED = "Refuse a head the review did not read"


class Failed(Exception):
    """A call GitHub answers with an error: gh exits 1 with this on stderr."""


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


class GitHub:
    """One repository on GitHub: its workflow runs, pull requests, issues and one board."""

    def __init__(self, origin: Path, run=subprocess.run):
        self.origin, self._run = origin, run
        self.runs: list[dict] = []
        self.pulls: dict[int, dict] = {}
        self.checks: dict[int, list[dict]] = {}
        self.issues: set[int] = set()
        self.cards: dict[int, dict] = {}  # issue -> {"id", "column"}
        self.order: list[str] = []  # the board's item ids, top first
        self.refused: dict[tuple[str, ...], str] = {}

    # --- What a journey sets up --------------------------------------------------------

    def ci(self, commit: str, branch: str, failed: str | None = None) -> dict:
        """A push's run of the ``ci`` workflow, completed: failed at ``failed``'s step, if
        one is named, in a ``test`` job."""
        steps = [{"name": "Set up job", "conclusion": "success"}]
        if failed:
            steps.append({"name": failed, "conclusion": "failure"})
        job = {"name": "test", "conclusion": "failure" if failed else "success", "steps": steps}
        return self._add(commit, branch, "push", "ci", "failure" if failed else "success", [job])

    def pull_request(self, number: int, branch: str, base: str, buckets=("pass",)) -> None:
        """An open pull request from ``branch`` at origin's tip, with a check per bucket."""
        head = git(self.origin, "rev-parse", f"refs/heads/{branch}")
        self.pulls[number] = {
            "state": "OPEN",
            "headRefName": branch,
            "headRefOid": head,
            "baseRefName": base,
            "isCrossRepository": False,
        }
        self.checks[number] = [
            {"name": f"test{n}", "bucket": bucket, "link": f"{SITE}/checks/{n}", "workflow": "ci"}
            for n, bucket in enumerate(buckets, 1)
        ]

    def refuse(self, *argv: str, message: str = "HTTP 502: Bad Gateway") -> None:
        """Calls starting with ``argv`` fail with ``message``."""
        self.refused[argv] = message

    def column(self, name: str) -> list[int]:
        """The issues whose cards are in ``name``, top first."""
        by_id = {card["id"]: issue for issue, card in self.cards.items()}
        return [by_id[item] for item in self.order if self.cards[by_id[item]]["column"] == name]

    # --- The process ---------------------------------------------------------------------

    def __call__(self, args, *rest, **kwargs):
        """``subprocess.run``: ``gh`` answered here, every other command run for real."""
        if not (isinstance(args, list | tuple) and args and args[0] == "gh"):
            return self._run(args, *rest, **kwargs)
        argv = tuple(args[1:])
        try:
            for prefix, message in self.refused.items():
                if argv[: len(prefix)] == prefix:
                    raise Failed(message)
            out = self._answer(list(argv), kwargs.get("input"))
        except Failed as error:
            return subprocess.CompletedProcess(args, 1, "", f"{error}\n")
        return subprocess.CompletedProcess(args, 0, out, "")

    def _answer(self, argv: list[str], stdin: str | None) -> str:
        match argv:
            case ["run", "list", "--commit", sha, "--event", "push", "--branch", branch, *rest] if (
                rest == ["--limit", "50", "--json", PUSH_RUNS]
            ):
                found = [
                    r
                    for r in self.runs
                    if (r["headSha"], r["headBranch"], r["event"]) == (sha, branch, "push")
                ]
                return json.dumps([{key: r[key] for key in PUSH_RUNS.split(",")} for r in found])
            case ["run", "list", "--limit", "50", "--json", fields] if fields == PUSH_RUNS:
                newest = reversed(self.runs)
                return json.dumps([{key: r[key] for key in fields.split(",")} for r in newest])
            case ["run", "list", "--workflow", file, "--branch", branch, *rest] if rest == [
                "--event",
                "workflow_dispatch",
                "--limit",
                "20",
                "--json",
                "databaseId",
            ]:
                found = [r for r in self.runs if (r["file"], r["headBranch"]) == (file, branch)]
                return json.dumps(
                    [
                        {"databaseId": r["databaseId"]}
                        for r in found
                        if r["event"] == "workflow_dispatch"
                    ]
                )
            case ["run", "view", number, "--json", fields] if set(fields.split(",")) <= RUN:
                run = self._find_run(number)
                return json.dumps({key: run[key] for key in fields.split(",")})
            case ["workflow", "run", workflow, "--ref", branch, "-f", field] if field.startswith(
                "commit="
            ):
                return self._dispatch(workflow, branch, field.removeprefix("commit="))
            case ["pr", "view", number, "--json", fields] if set(fields.split(",")) <= PULL:
                pull = self._pull(number)
                return json.dumps({key: pull[key] for key in fields.split(",")})
            case ["pr", "checks", number, "--json", fields] if fields == CHECKS:
                checks = self.checks.get(int(number)) or []
                if not checks:
                    branch = self._pull(number)["headRefName"]
                    raise Failed(f"no checks reported on the '{branch}' branch")
                return json.dumps(checks)
            case ["pr", "merge", number, "--squash", "--match-head-commit", head]:
                pull = self._pull(number)
                if head != pull["headRefOid"]:
                    raise Failed(
                        "GraphQL: Head branch was modified. Review and try the merge again."
                    )
                return self._merge(pull)
            case ["api", path, "-X", "DELETE"] if path.startswith(REFS):
                return self._delete(unquote(path.removeprefix(REFS)))
            case ["issue", "view", number, "--json", "url", "-q", ".url"]:
                if int(number) not in self.issues:
                    raise Failed(
                        f"GraphQL: Could not resolve to an issue with the number of {number}."
                    )
                return f"{SITE}/issues/{number}\n"
            case ["project", "view", board, *rest] if [board, *rest] == [*ON_BOARD]:
                return json.dumps({"id": PROJECT, "number": BOARD})
            case ["project", "field-list", board, *rest] if [board, *rest] == [*ON_BOARD]:
                options = [{"id": id_, "name": name} for name, id_ in COLUMNS.items()]
                return json.dumps({"fields": [{"id": FIELD, "name": "Status", "options": options}]})
            case ["project", "item-add", board, "--url", url, *rest] if [board, *rest] == [
                *ON_BOARD
            ]:
                return json.dumps({"id": self._card(self._issue(url))["id"]})
            case ["project", "item-edit", "--id", item, "--project-id", project, *rest] if (
                project == PROJECT
                and rest[:3] == ["--field-id", FIELD, "--single-select-option-id"]
                and len(rest) == 4
                and rest[3] in COLUMNS.values()
            ):
                column = next(name for name, id_ in COLUMNS.items() if id_ == rest[3])
                card = next(card for card in self.cards.values() if card["id"] == item)
                card["column"] = column
                return json.dumps({"id": item})
            case ["api", "graphql", "--input", "-"]:
                if not stdin:
                    raise Failed("graphql: no body on stdin")
                return json.dumps({"data": self._graphql(json.loads(stdin))})
        raise Failed(f"unknown command: gh {' '.join(argv)}")

    # --- Runs ----------------------------------------------------------------------------

    def _add(self, sha, branch, event, workflow, conclusion, jobs, file="ci.yml") -> dict:
        number = len(self.runs) + 1
        run = {
            "databaseId": number,
            "workflowName": workflow,
            "workflowDatabaseId": 100 + len(workflow),
            "status": "completed",
            "conclusion": conclusion,
            "url": f"{SITE}/actions/runs/{number}",
            "jobs": jobs,
            "headSha": sha,
            "headBranch": branch,
            "event": event,
            "file": file,
        }
        self.runs.append(run)
        return run

    def _find_run(self, number: str) -> dict:
        for run in self.runs:
            if str(run["databaseId"]) == number:
                return run
        raise Failed(f"could not find any workflow run with ID {number}")

    def _dispatch(self, workflow: str, branch: str, commit: str) -> str:
        """The release workflow, as the kickstart's recipe runs it: it refuses a commit that
        is not its branch's head."""
        ref = f"refs/heads/{branch}"
        if not git(self.origin, "for-each-ref", ref):
            raise Failed(f"HTTP 422: No ref found for: {branch}")
        head = git(self.origin, "rev-parse", ref)
        steps = [{"name": "Set up job", "conclusion": "success"}]
        moved = head != commit
        steps.append({"name": MOVED, "conclusion": "failure" if moved else "success"})
        job = {"name": "release", "conclusion": "failure" if moved else "success", "steps": steps}
        conclusion = "failure" if moved else "success"
        run = self._add(commit, branch, "workflow_dispatch", "release", conclusion, [job], workflow)
        return run["url"] + "\n"

    # --- Pull requests -------------------------------------------------------------------

    def _pull(self, number: str) -> dict:
        if int(number) not in self.pulls:
            raise Failed(
                f"GraphQL: Could not resolve to a PullRequest with the number of {number}."
            )
        return self.pulls[int(number)]

    def _merge(self, pull: dict) -> str:
        """A squash merge: one commit on the base, holding the head's tree."""
        if pull["state"] != "OPEN":
            raise Failed(f"Pull request is not open ({pull['state'].lower()})")
        base = f"refs/heads/{pull['baseRefName']}"
        parent = git(self.origin, "rev-parse", base)
        tree = git(self.origin, "rev-parse", f"{pull['headRefOid']}^{{tree}}")
        squashed = git(self.origin, "commit-tree", tree, "-p", parent, "-m", "squashed")
        git(self.origin, "update-ref", base, squashed)
        pull["state"] = "MERGED"
        return ""

    def _delete(self, branch: str) -> str:
        ref = f"refs/heads/{branch}"
        if not git(self.origin, "for-each-ref", ref):
            raise Failed("gh: Reference does not exist (HTTP 422)")
        git(self.origin, "update-ref", "-d", ref)
        return ""

    # --- The board -----------------------------------------------------------------------

    def _issue(self, url: str) -> int:
        number = int(url.rsplit("/", 1)[1])
        if url != f"{SITE}/issues/{number}" or number not in self.issues:
            raise Failed(f"Could not resolve to an issue or pull request: {url}")
        return number

    def _card(self, issue: int) -> dict:
        if issue not in self.cards:
            self.cards[issue] = {"id": f"ITEM-{issue}", "column": None}
            self.order.append(f"ITEM-{issue}")
        return self.cards[issue]

    def _graphql(self, sent: dict) -> dict:
        query, values = sent["query"], sent["variables"]
        if "updateProjectV2ItemPosition" in query and values["p"] == PROJECT:
            item, after = values["i"], values["a"]
            self.order.remove(item)
            self.order.insert(0 if after is None else self.order.index(after) + 1, item)
            return {}
        if "resource(url:" in query:
            card = self.cards.get(self._issue(values["u"]))
            nodes = [] if card is None else [{
                "id": card["id"],
                "isArchived": False,
                "project": {"id": PROJECT},
                "fieldValueByName": {"name": card["column"]} if card["column"] else None,
            }]  # fmt: skip
            return {"resource": {"projectItems": {"nodes": nodes}}}
        raise Failed("graphql: a query this fake does not model")
