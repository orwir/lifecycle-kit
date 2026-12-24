"""The project board: cards put in a column in the order given; a board set up in one pass.

Projects v2 has no created-date sort, so a column's order is the raw position the
API last set: a move places its first card at the column's top, or right after the
card it names, and each next card after the one before it. A card is added first
when its issue is not on the board yet, so the same command files a new issue into
Backlog, and brought back where it was archived. Todo takes a move like any column,
but moving a card there, and its place, are the maintainer's triage call, since
Todo's order is the plan: an assistant moves one there on that call alone.

The four columns bear the names of GitHub's issue statuses, so a board whose "Sync with
issue status" is on keeps each issue's status in step with its card's column, both
ways, matching a column to a status by name, case and spaces aside. A card moved into
Done closes its issue as completed, and one moved out of it reopens the issue, while a
card already in Done that takes Done again changes nothing. So setup writes Done onto no
card of an issue closed as not planned or as duplicate, and such a close is left to the
Item closed workflow, which puts its card in Done with the reason kept; a move to Done
still writes it where asked.

A move reads everything before its first write, so a number that names no issue, or
a card to follow that sits outside the column, writes nothing. A write that fails
partway is not rolled back: each sets a value or a place, so a run again with the
same arguments makes the same order.

A host may refuse GraphQL, as a cloud session's does, and every call above goes by it. A
move there sets the issue's status by REST instead, and the sync moves the card. Nothing
there places a card, adds a missing one or brings an archived one back, so ``--after`` is
refused. Done is not written on a closed issue, since it could turn one closed as not
planned into completed.

Setup writes the Status options in one call that replaces the whole list: an option sent
without its id is a new option, and every card that held the old one loses its Status, which
also empties each built-in workflow that set it. So every existing option goes back with its
id. No API creates or turns on a workflow or the sync, or reads a workflow's value or
whether the sync is on, so setup names the ones to make or confirm in the web UI.

Setup gives an open issue's card the column its plan says: In Progress once the plan
has a status, since the clarify skill moves the card there before it writes one, and
Backlog otherwise; a closed issue's card takes Done, save one closed as not planned or
as duplicate, which it leaves with no Status. A card that already holds a Status was
someone's call and keeps it, save one archived in Done whose issue is open again, which
takes that issue's column; one left in Backlog under a plan with a status is collected
for the maintainer to move. Turning the sync on moves nothing already on the board, so
setup then gives each of the repository's open issues whose card sits in Backlog, Todo
or In Progress that column's status, where its own differs.

`gh project create` leaves a board one table view, "View 1", so the four columns show
nowhere: setup makes a board-layout view where none takes its columns from Status. Only
the REST API makes a view, and it states no default column field, while a board may hold
another single-select field, so setup names Status by its id. No API renames a view, so
setup names renaming "View 1" to Table for the web UI.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from . import ship

_FENCE = re.compile(r"^(```|~~~)")
_STATUS = re.compile(r"^\*\*Status:\*\*\s*(.*?)\s*$")

FIELD = "Status"
#: The Status options setup writes, each a column a move takes.
STATUSES = ("Backlog", "Todo", "In Progress", "Done")
COLORS = {"Backlog": "GRAY", "Todo": "BLUE", "In Progress": "YELLOW", "Done": "GREEN"}
#: The columns an open issue's card sits in, each the name of the status it gives the issue.
OPEN = STATUSES[:-1]
#: The close reasons Done would turn into completed.
UNDONE = ("NOT_PLANNED", "DUPLICATE")
#: The project setting that keeps issue and card in step, which no API reads or turns on.
SYNC = "Sync with issue status"
#: What a host that refuses GraphQL answers, in the message gh repeats.
NO_GRAPHQL = "GraphQL is not available"
#: The built-in workflows a board keeps on, each with the value or filter it holds.
WORKFLOWS = (
    ("Item closed", "Status: Done"),
    ("Item added to project", "Status: Backlog"),
    ("Auto-add to project", "is:issue is:open"),
    ("Auto-archive items", "is:closed updated:<@today-14d"),
)
#: What turning Auto-archive on does, said where setup names it, since leaving it off is
#: the maintainer's call.
ARCHIVES = (
    "recommended; it also archives the closed cards already past it, "
    "which the board's Archived items page restores"
)
#: The board-layout view setup makes; a fresh board's table view, and the name it should take.
VIEW, FRESH_VIEW, TABLE = "Board", "View 1", "Table"
#: Past a project's cap of 50,000 items, so no list of open issues is cut short.
LIMIT = "50001"
_PLANNED = "its plan has a status"

_UNARCHIVE = "unarchiveProjectV2Item(input:{projectId:$p,itemId:$i}){clientMutationId}"
# A null afterId puts the card at the top.
_PLACE = (
    f"mutation($p:ID!,$i:ID!,$a:ID){{{_UNARCHIVE} "
    "updateProjectV2ItemPosition(input:{projectId:$p,itemId:$i,afterId:$a}){clientMutationId}}"
)
# An issue's cards on every board, archived ones included, which the argument's default lists.
_CARDS = """query($u:URI!){resource(url:$u){... on Issue{projectItems(first:100){nodes{
id isArchived project{id}
fieldValueByName(name:"Status"){... on ProjectV2ItemFieldSingleSelectValue{name}}}}}}}"""
_PROJECT = """query($o:String!,$n:Int!){repositoryOwner(login:$o){__typename
... on ProjectV2Owner{projectV2(number:$n){id url public
field(name:"Status"){... on ProjectV2SingleSelectField{id databaseId
options{id name color description}}}
repositories(first:100){nodes{nameWithOwner}}
workflows(first:50){nodes{name enabled}}
views(first:100){nodes{number name layout
verticalGroupByFields(first:1){nodes{... on ProjectV2FieldCommon{name}}}}}}}}}"""
# An archived card drops out of this list once its archive settles; one that still shows
# carries its flag, which `gh project item-list` does not give.
_ITEMS = """query($o:String!,$n:Int!,$after:String){repositoryOwner(login:$o){
... on ProjectV2Owner{projectV2(number:$n){items(first:100,after:$after){
pageInfo{hasNextPage endCursor}
nodes{id isArchived
fieldValueByName(name:"Status"){... on ProjectV2ItemFieldSingleSelectValue{name}}
content{__typename
... on Issue{number url repository{nameWithOwner} stateReason status{name}}
... on PullRequest{number url repository{nameWithOwner}}}}}}}}}"""
_OPTIONS = """mutation($f:ID!,$o:[ProjectV2SingleSelectFieldOptionInput!]!){
updateProjectV2Field(input:{fieldId:$f,singleSelectOptions:$o}){
projectV2Field{... on ProjectV2SingleSelectField{options{id name}}}}}"""
_LINK = """mutation($p:ID!,$r:ID!){
linkProjectV2ToRepository(input:{projectId:$p,repositoryId:$r}){clientMutationId}}"""
_VALUE = """updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,
value:{singleSelectOptionId:$v}}){clientMutationId}"""
_SET = f"mutation($p:ID!,$i:ID!,$f:ID!,$v:String!){{{_VALUE}}}"
# Adding an issue whose card is archived brings that card back, with its Status kept.
_ADD = """mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$c}){
item{id fieldValueByName(name:"Status"){... on ProjectV2ItemFieldSingleSelectValue{name}}
content{... on Issue{status{name}}}}}}"""
# The statuses an issue in the repository can take; none where it has no issue statuses.
_PLANNING = """query($o:String!,$n:String!){repository(owner:$o,name:$n){
planningStatuses(first:20){nodes{id name}}}}"""
_STATUS_SET = """mutation($i:ID!,$s:ID!){
setIssueStatus(input:{issueId:$i,statusId:$s}){clientMutationId}}"""


class BoardError(Exception):
    pass


def gh(*args: str, stdin: str | None = None) -> str:
    try:
        return ship.gh(*args, stdin=stdin)
    except ship.ReleaseError as error:
        raise BoardError(str(error)) from error


def graphql(step: str, query: str, **variables: object) -> dict:
    """``query``'s data; a failure names ``step``, since every call is `gh api graphql`."""
    body = json.dumps({"query": query, "variables": variables})
    try:
        return json.loads(gh("api", "graphql", "--input", "-", stdin=body))["data"]
    except BoardError as error:
        raise BoardError(f"{step}: {error}") from error


def option(fields: list[dict], column: str) -> tuple[str, str]:
    """The Status field's id and the id of ``column``'s option in it."""
    for found in fields:
        if found.get("name") == FIELD:
            for choice in found.get("options", []):
                if choice["name"] == column:
                    return found["id"], choice["id"]
            raise BoardError(
                f"the board's {FIELD} field has no {column!r} option: lifecycle board setup adds it"
            )
    raise BoardError(f"the board has no {FIELD} field")


def _url(issue: int) -> str:
    try:
        return gh("issue", "view", str(issue), "--json", "url", "-q", ".url").strip()
    except BoardError as error:
        raise BoardError(f"reading #{issue}: {error}") from error


def _card(issue: int, column: str, project_id: str) -> str:
    """The id of ``issue``'s card on the board, refused unless it sits in ``column``."""
    data = graphql(f"reading #{issue}'s card", _CARDS, u=_url(issue))
    cards = ((data.get("resource") or {}).get("projectItems") or {}).get("nodes", [])
    for card in cards:
        if card["project"]["id"] != project_id:
            continue
        where = (card.get("fieldValueByName") or {}).get("name")
        if card["isArchived"]:
            raise BoardError(f"--after {issue}: its card is archived, not in {column}")
        if where != column:
            raise BoardError(
                f"--after {issue}: its card is in {where or 'no column'}, not {column}"
            )
        return card["id"]
    raise BoardError(f"--after {issue}: #{issue} has no card on the board")


def _by_status(
    issues: Sequence[int], column: str, after: int | None, report: Callable[[str], None]
) -> list[str]:
    """``column`` as each issue's status, by REST: the move where the host refuses GraphQL.
    No item id comes back, since only GraphQL reads a card."""
    if after is not None:
        raise BoardError(
            f"--after {after}: this host refuses GraphQL, which alone places a card; "
            "nothing changed"
        )

    def call(issue: int, *args: str) -> dict:
        return json.loads(gh("api", f"repos/{{owner}}/{{repo}}/issues/{issue}", *args))

    try:
        closed = {issue: call(issue)["state"] == "closed" for issue in issues}
    except BoardError as error:
        raise BoardError(f"reading the issues: {error}; nothing changed") from error
    status = column.capitalize()  # GitHub's own spelling: "In progress"
    for issue in issues:
        if column == "Done" and closed[issue]:
            report(
                f"#{issue}: closed already, no status written; its card is in Done where the "
                "board's Item closed workflow was on at the close"
            )
            continue
        try:
            got = (call(issue, "-X", "PATCH", "-f", f"status={status}").get("status") or {}).get(
                "name"
            )
        except BoardError as error:
            raise BoardError(
                f"moving #{issue} to {column}: {error}; the issues before it are set"
            ) from error
        if _key(got) != _key(status):
            raise BoardError(
                f"moving #{issue} to {column}: GitHub left its status at {got or 'none'}; "
                "the issues before it are set"
            )
        report(
            f'#{issue}: status {status}; a card the board shows follows where its "{SYNC}" '
            "is on, its place in the column not set"
        )
    return []


def move(
    issues: Sequence[int],
    column: str,
    owner: str,
    number: int,
    after: int | None = None,
    report: Callable[[str], None] = print,
) -> list[str]:
    """Put ``issues`` in ``column`` in their order, at its top or after ``after``'s card.

    Each card is added to the board if needed and reported once placed; the item ids.
    Where the host refuses GraphQL, each issue takes the column as its status instead.
    """
    board = ("--owner", owner, "--format", "json")
    try:
        urls = [_url(issue) for issue in issues]
    except BoardError as error:
        if NO_GRAPHQL not in str(error):
            raise
        return _by_status(issues, column, after, report)
    project_id = json.loads(gh("project", "view", str(number), *board))["id"]
    fields = json.loads(gh("project", "field-list", str(number), *board))["fields"]
    field_id, option_id = option(fields, column)
    previous = None if after is None else _card(after, column, project_id)
    place, items = "top of the column" if after is None else f"after #{after}", []
    for issue, url in zip(issues, urls, strict=True):
        try:
            item = json.loads(gh("project", "item-add", str(number), "--url", url, *board))["id"]
            gh(
                "project", "item-edit", "--id", item, "--project-id", project_id,
                "--field-id", field_id, "--single-select-option-id", option_id,
            )  # fmt: skip
            graphql("placing the card", _PLACE, p=project_id, i=item, a=previous)
        except BoardError as error:
            # A run for the cards left alone would put them above the ones placed: the same
            # command again is what finishes the order.
            raise BoardError(
                f"moving #{issue} to {column}: {error}; the cards before it are placed, "
                "and the same command again makes the whole order"
            ) from error
        report(f"#{issue}: {column}, {place} ({item})")
        previous, place = item, f"after #{issue}"
        items.append(item)
    return items


def planned(body: str | None) -> bool:
    """Whether an issue's ``body`` holds a plan with a status: the issue is past Clarify. A
    capture made from a template, which carries the heading and its slot, is no plan. The
    plan is the last ``## Plan`` outside a fenced block, up to the next ``## `` heading."""
    lines = (body or "").replace("\r\n", "\n").split("\n")
    fenced, inside = [], False
    for line in lines:
        fence = bool(_FENCE.match(line))
        fenced.append(fence or inside)
        inside ^= fence
    starts = [i for i, line in enumerate(lines) if line.rstrip() == "## Plan" and not fenced[i]]
    if not starts:
        return False
    section = []
    for i in range(starts[-1] + 1, len(lines)):
        if lines[i].startswith("## ") and not fenced[i]:
            break
        section.append(lines[i])
    status = next((found.group(1) for found in map(_STATUS.match, section) if found), "")
    return "|" not in status and re.match(r"(?:proposed|accepted)\b", status) is not None


def _sent(choice: dict) -> dict:
    return {
        "id": choice["id"],
        "name": choice["name"],
        "color": choice["color"],
        "description": choice.get("description") or "",
    }


def statuses(existing: list[dict]) -> tuple[list[dict] | None, list[str]]:
    """The option list to write, or None where all four are there; the options kept beyond them.

    The four come first, in the board's order, each with its id where it has one. Every
    other option goes back after Done, as it is.
    """
    by_name = {choice["name"]: choice for choice in existing}
    kept = {by_name[name]["id"] for name in STATUSES if name in by_name}
    extras = [choice for choice in existing if choice["id"] not in kept]
    if all(name in by_name for name in STATUSES):
        return None, [choice["name"] for choice in extras]
    written = [
        _sent(by_name[name])
        if name in by_name
        else {"name": name, "color": COLORS[name], "description": ""}
        for name in STATUSES
    ]
    return written + [_sent(choice) for choice in extras], [choice["name"] for choice in extras]


@dataclass
class Setup:
    owner: str
    number: int
    url: str
    options: list[str] = field(default_factory=list)
    extras: list[str] = field(default_factory=list)
    left: int = 0
    workflows: list[str] = field(default_factory=list)
    public: bool = True
    #: Issues whose card setup left in Backlog though their plan has a status.
    parked: list[int] = field(default_factory=list)
    #: Closed issues whose card setup left with no Status, since Done would close them as
    #: completed: closed as not planned or as duplicate.
    undone: list[int] = field(default_factory=list)
    #: The link of the board-layout view setup made, where it made one.
    view: str | None = None
    #: The link of a "View 1" table view to rename to Table in the web UI.
    rename: str | None = None


def setup(
    repo: dict,
    owner: str | None,
    number: int | None,
    report: Callable[[str], None] = print,
) -> Setup:
    """Create the board where ``number`` is None, then make it hold; what it did.

    ``repo`` is ``gh repo view``'s JSON: id, nameWithOwner, name, owner, visibility.
    Each step reads before it writes, so a run again after a stop resumes.
    """
    owner = owner or repo["owner"]["login"]
    created = number is None
    if number is None:
        titled = ("--owner", owner, "--title", repo["name"])
        try:
            made = json.loads(gh("project", "create", *titled, "--format", "json"))
        except BoardError as error:
            raise BoardError(
                f"{error} (cut off, it may have made the board all the same: look for it among "
                f"{owner}'s projects first, and name it by --number)"
            ) from error
        number = int(made["number"])
        report(
            f"created board {owner}/{number}: {made['url']} "
            f"(a run that stops: lifecycle board setup --number {number})"
        )
    try:
        done = _hold(repo, owner, number, report)
    except BoardError as error:
        if created:
            raise BoardError(
                f"{error} (board {owner}/{number} is created: "
                f"run lifecycle board setup --number {number} again)"
            ) from error
        raise
    return done


def make_view(owner: str, number: int, organization: bool, status: int) -> str:
    """Make a board-layout view whose columns are the field whose id is ``status``; its link."""
    path = f"{'orgs' if organization else 'users'}/{owner}/projectsV2/{number}/views"
    body = json.dumps({"name": VIEW, "layout": "board", "vertical_group_by": [status]})
    # The path goes first, so a failure names it.
    return json.loads(gh("api", path, "--method", "POST", "--input", "-", stdin=body))["html_url"]


def _shows_columns(view: dict) -> bool:
    """Whether ``view`` is a board whose columns are the Status options."""
    fields = view["verticalGroupByFields"]["nodes"]
    return view["layout"] == "BOARD_LAYOUT" and any(node.get("name") == FIELD for node in fields)


def _items(owner: str, number: int) -> list[dict]:
    """The board's cards, a page of 100 at a time."""
    found: list[dict] = []
    after = None
    while True:
        data = graphql("reading the board's cards", _ITEMS, o=owner, n=number, after=after)
        page = data["repositoryOwner"]["projectV2"]["items"]
        for node in page["nodes"]:
            content = node.get("content") or {}
            found.append(
                {
                    "id": node["id"],
                    "archived": node["isArchived"],
                    "status": (node.get("fieldValueByName") or {}).get("name"),
                    "type": content.get("__typename"),
                    "url": content.get("url"),
                    "number": content.get("number"),
                    "repository": (content.get("repository") or {}).get("nameWithOwner"),
                    "reason": content.get("stateReason"),
                    "issue_status": (content.get("status") or {}).get("name"),
                }
            )
        if not page["pageInfo"]["hasNextPage"]:
            return found
        after = page["pageInfo"]["endCursor"]


def _key(name: str | None) -> str:
    """A column's or a status's name as the sync matches them: case and spaces aside."""
    return "".join((name or "").split()).lower()


def _align(
    repo: dict,
    issues: list[dict],
    columns: dict[str, str],
    held: dict[str, str | None],
    report: Callable[[str], None],
) -> None:
    """Give each open issue whose card sits in an open column that column's status.

    ``columns`` maps an issue's link to its card's column once setup's writes are done,
    and ``held`` to the status the issue held when its card was read.
    """
    behind = [
        (issue, columns[issue["url"]])
        for issue in issues
        if columns.get(issue["url"]) in OPEN
        and _key(columns[issue["url"]]) != _key(held.get(issue["url"]))
    ]
    if not behind:
        return
    owner, name = repo["owner"]["login"], repo["name"]
    data = graphql("reading the issue statuses", _PLANNING, o=owner, n=name)
    nodes = ((data.get("repository") or {}).get("planningStatuses") or {}).get("nodes") or []
    named = {_key(node["name"]): node for node in nodes}
    if not named:
        report(f"{repo['nameWithOwner']} has no issue statuses: no issue's status set")
        return
    report(f"issue statuses to set: {len(behind)}")
    for issue, column in behind:
        status, was = named.get(_key(column)), held.get(issue["url"]) or "none"
        if not status:
            report(f"#{issue['number']}: no issue status named {column}, left at {was}")
            continue
        step = f"setting #{issue['number']}'s status"
        graphql(step, _STATUS_SET, i=issue["id"], s=status["id"])
        report(f"#{issue['number']}: issue status {status['name']} (was {was})")


def _hold(repo: dict, owner: str, number: int, report: Callable[[str], None]) -> Setup:
    found = graphql("reading the board", _PROJECT, o=owner, n=number)["repositoryOwner"] or {}
    project = found.get("projectV2")
    if not project:
        raise BoardError(f"no board {owner}/{number}, or the gh login cannot read it")
    status = project.get("field")
    if not status:
        raise BoardError(f"board {owner}/{number} has no {FIELD} field")
    done = Setup(owner, number, project["url"], public=project["public"])

    written, done.extras = statuses(status["options"])
    choices = status["options"]
    if written is not None:
        reply = graphql("writing the Status options", _OPTIONS, f=status["id"], o=written)
        choices = reply["updateProjectV2Field"]["projectV2Field"]["options"]
        done.options = [f"{choice['name']} (added)" for choice in written if "id" not in choice]
        kept = f"; kept after Done: {', '.join(done.extras)}" if done.extras else ""
        report(f"Status: {', '.join(done.options)}{kept}")
    elif done.extras:
        report(f"Status keeps options beyond the four, where they are: {', '.join(done.extras)}")
    ids = {choice["name"]: choice["id"] for choice in choices}

    linked = {node["nameWithOwner"] for node in project["repositories"]["nodes"]}
    if repo["nameWithOwner"] not in linked:
        graphql("linking the repository", _LINK, p=project["id"], r=repo["id"])
        report(f"linked to {repo['nameWithOwner']}")

    items = [item for item in _items(owner, number) if not item["archived"]]
    issues = json.loads(
        gh(
            "issue", "list", "--repo", repo["nameWithOwner"], "--state", "open",
            "--limit", LIMIT, "--json", "id,url,number,body",
        )
    )  # fmt: skip
    open_urls = {i["url"] for i in issues}
    under_way = {i["url"] for i in issues if planned(i.get("body"))}
    on_board = {item["url"] for item in items}
    # Each card's column once the writes below are done, and its issue's status as read.
    columns = {item["url"]: item["status"] for item in items if item["status"]}
    held = {item["url"]: item["issue_status"] for item in items}

    def column(url: str) -> str:
        """The column an issue with no Status takes; In Progress says why on its line."""
        if url not in open_urls:
            return "Done"
        return "In Progress" if url in under_way else "Backlog"

    def why(target: str) -> str:
        return f" ({_PLANNED})" if target == "In Progress" else ""

    # An open issue with no card listed is added: a card archived after its close comes
    # back in the column its plan gives, a card archived from another column where it was.
    missing = [i for i in issues if i["url"] not in on_board]
    unset: list[dict] = []  # this repository's issues' cards with no Status
    for item in items:
        ours = item["type"] == "Issue" and item["repository"] == repo["nameWithOwner"]
        if item["status"]:
            if item["status"] == "Backlog" and item["url"] in under_way:
                done.parked.append(item["number"])
            continue
        if not ours:
            done.left += 1
        elif item["url"] not in open_urls and item["reason"] in UNDONE:
            done.undone.append(item["number"])
        else:
            unset.append(item)

    if missing or unset:
        report(f"cards to write: {len(missing) + len(unset)}")
    for issue in missing:
        step = f"adding #{issue['number']}"
        added = graphql(step, _ADD, p=project["id"], c=issue["id"])["addProjectV2ItemById"]["item"]
        had = (added.get("fieldValueByName") or {}).get("name")
        held[issue["url"]] = ((added.get("content") or {}).get("status") or {}).get("name")
        if had and had != "Done":
            if had == "Backlog" and issue["url"] in under_way:
                done.parked.append(issue["number"])
            columns[issue["url"]] = had
            report(f"#{issue['number']}: {had}, brought back from the archive")
            continue
        target = columns[issue["url"]] = column(issue["url"])
        step = f"putting #{issue['number']} in {target}"
        graphql(step, _SET, p=project["id"], i=added["id"], f=status["id"], v=ids[target])
        verb = "brought back from the archive" if had else "added"
        report(f"#{issue['number']}: {target}, {verb}{why(target)}")
    for item in unset:
        target = columns[item["url"]] = column(item["url"])
        step = f"putting #{item['number']} in {target}"
        graphql(step, _SET, p=project["id"], i=item["id"], f=status["id"], v=ids[target])
        report(f"#{item['number']}: {target}{why(target)}")
    _align(repo, issues, columns, held, report)

    # Last of the writes, so a failure here leaves the rest done and a run again makes only it.
    views = project["views"]["nodes"]
    if not any(_shows_columns(view) for view in views):
        organization = found.get("__typename") == "Organization"
        try:
            done.view = make_view(owner, number, organization, status["databaseId"])
        except BoardError as error:
            raise BoardError(
                f"making the {VIEW} view: {error}; make one by hand at {project['url']}, "
                f"a board layout whose columns are {FIELD}, then run setup again"
            ) from error
        report(f"made the {VIEW} view, its columns the {FIELD} options: {done.view}")
    fresh = [v for v in views if v["name"] == FRESH_VIEW and v["layout"] == "TABLE_LAYOUT"]
    if fresh and all(view["name"] != TABLE for view in views):
        done.rename = f"{project['url']}/views/{fresh[0]['number']}"

    enabled = {node["name"]: node["enabled"] for node in project["workflows"]["nodes"]}
    done.workflows.append(f'turn on "{SYNC}", or confirm it is on')
    for name, value in WORKFLOWS:
        if name == "Auto-add to project":
            value = f"repository {repo['nameWithOwner']} and filter {value}"
        verb = f'confirm "{name}" is set to' if enabled.get(name) else f'turn on "{name}" with'
        note = f", {ARCHIVES}" if name == "Auto-archive items" else ""
        done.workflows.append(f"{verb} {value}{note}")
    return done
