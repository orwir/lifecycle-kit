import json

import pytest
from lifecycle import METHOD, board

REPO = {
    "id": "R",
    "nameWithOwner": "o/r",
    "name": "r",
    "owner": {"login": "o"},
    "visibility": "PRIVATE",
    "url": "https://github.com/o/r",
}


def choice(id_, name, color="GRAY", description=""):
    return {"id": id_, "name": name, "color": color, "description": description}


# What `gh project create` leaves: three options, Todo first.
FRESH = [
    choice("t", "Todo", "GREEN", "This item hasn't been started"),
    choice("p", "In Progress", "YELLOW", "This is actively being worked on"),
    choice("d", "Done", "PURPLE", "This has been completed"),
]
FOUR = [
    choice("b", "Backlog"),
    choice("t", "Todo"),
    choice("p", "In Progress"),
    choice("d", "Done"),
]
# The statuses a repository's issues take, spelled as GitHub spells them.
PLANNING = [
    {"id": f"S-{name}", "name": name}
    for name in ("Backlog", "Todo", "In progress", "In review", "Done", "Not planned", "Duplicate")
]


def issue(number, repo="o/r"):
    return f"https://github.com/{repo}/issues/{number}"


def open_issue(number, body=""):
    """An open issue as `gh issue list --json id,url,number,body` gives it."""
    return {
        "id": f"I{number}",
        "url": issue(number),
        "number": number,
        "body": body,
    }


def plan(status):
    """An issue body whose plan's Status line reads ``status``."""
    return (
        f"## Goal\n\nA goal.\n\n## Plan\n\nAdded at Clarify.\n\n**Status:** {status}\n\n"
        "### Behaviour\n"
    )


PLANNED = plan("accepted 2026-11-24")
# A capture made from a template in the web UI: the plan's heading, intro and slot.
CAPTURED = plan("proposed | accepted YYYY-MM-DD")
# A plan quoted in a fenced block is no plan.
FENCED = "## Context\n\n```\n## Plan\n\n**Status:** accepted 2026-01-01\n```\n"


def view(number, name, layout="BOARD_LAYOUT", columns=("Status",)):
    """A view as the board query returns it; ``columns`` names its column field, if any."""
    fields = {"nodes": [{"name": column} for column in columns]}
    return {"number": number, "name": name, "layout": layout, "verticalGroupByFields": fields}


# What `gh project create` leaves, and a board whose views are set up.
FRESH_VIEWS = [view(1, "View 1", "TABLE_LAYOUT", ())]
SET_UP = [view(1, "Table", "TABLE_LAYOUT", ()), view(2, "Board")]
#: The Status field's id as the REST API names fields.
STATUS_ID = 42


def card(
    id_, number, status=None, kind="Issue", repo="o/r", archived=False, reason=None, held="Backlog"
):
    """A card as the board's items query returns it; ``held`` is its issue's status."""
    content = {
        "__typename": kind,
        "number": number,
        "url": issue(number, repo),
        "repository": {"nameWithOwner": repo},
        "stateReason": reason,
        "status": {"name": held} if held else None,
    }
    value = {"name": status} if status else None
    return {"id": id_, "isArchived": archived, "fieldValueByName": value, "content": content}


class FakeGh:
    """`gh` as setup and move call it, answering from a board held in memory."""

    def __init__(
        self,
        options,
        items=(),
        issues=(),
        workflows=(),
        linked=("o/r",),
        public=False,
        fail=None,
        archived=None,
        views=SET_UP,
        kind="User",
        planning=PLANNING,
        held=None,
    ):
        """``archived`` maps an issue's number to the Status its archived card holds, and
        ``held`` to the status an issue holds as its card is added (default Backlog)."""
        self.options, self.items, self.issues = options, list(items), list(issues)
        self.archived, self.planning, self.held = archived or {}, planning, held or {}
        self.workflows, self.linked, self.public, self.fail = workflows, linked, public, fail
        self.views, self.kind = list(views), kind
        self.calls = []

    def __call__(self, *args, stdin=None):
        sent = json.loads(stdin) if stdin else None
        self.calls.append((args, sent))
        query = (sent or {}).get("query", "")
        if self.fail and (self.fail in args or self.fail in query):
            raise board.BoardError(f"gh {' '.join(args[:2])} failed: boom")
        if args[:2] == ("project", "create"):
            return json.dumps({"number": 7, "url": "https://github.com/users/o/projects/7"})
        if args[:2] == ("issue", "list"):
            return json.dumps(self.issues)
        if args[0] == "api" and args[1].endswith("/views"):
            number = len(self.views) + 1
            self.views.append(view(number, sent["name"]))
            url = f"https://github.com/users/o/projects/{args[1].split('/')[3]}/views/{number}"
            return json.dumps({"number": number, "name": sent["name"], "html_url": url})
        if "addProjectV2ItemById" in query:
            number = int(sent["variables"]["c"].removeprefix("I"))
            had = self.archived.get(number)
            held = self.held.get(number, "Backlog")
            item = {
                "id": f"ADDED-{number}",
                "fieldValueByName": {"name": had} if had else None,
                "content": {"status": {"name": held} if held else None},
            }
            return json.dumps({"data": {"addProjectV2ItemById": {"item": item}}})
        if "planningStatuses" in query:
            listed = {"planningStatuses": {"nodes": self.planning}}
            return json.dumps({"data": {"repository": listed}})
        if "items(first:100" in query:
            start = int(sent["variables"]["after"] or 0)
            more = start + 100 < len(self.items)
            page = {
                "pageInfo": {"hasNextPage": more, "endCursor": str(start + 100)},
                "nodes": self.items[start : start + 100],
            }
            return json.dumps({"data": {"repositoryOwner": {"projectV2": {"items": page}}}})
        if "repositoryOwner" in query:
            project = {
                "id": "P",
                "url": f"https://github.com/users/o/projects/{sent['variables']['n']}",
                "public": self.public,
                "field": {"id": "F", "databaseId": STATUS_ID, "options": self.options},
                "repositories": {"nodes": [{"nameWithOwner": name} for name in self.linked]},
                "workflows": {"nodes": list(self.workflows)},
                "views": {"nodes": list(self.views)},
            }
            owner = {"__typename": self.kind, "projectV2": project}
            return json.dumps({"data": {"repositoryOwner": owner}})
        if "updateProjectV2Field(" in query:
            options = [
                {"id": sent_option.get("id") or "new-" + sent_option["name"], **sent_option}
                for sent_option in sent["variables"]["o"]
            ]
            reply = {"updateProjectV2Field": {"projectV2Field": {"options": options}}}
            return json.dumps({"data": reply})
        return json.dumps({"data": {}})

    def mutations(self, needle):
        return [sent for _, sent in self.calls if sent and needle in sent.get("query", "")]

    def set_statuses(self):
        """Each issue's status set, as (issue id, status id)."""
        sets = self.mutations("setIssueStatus")
        return [(sent["variables"]["i"], sent["variables"]["s"]) for sent in sets]

    def commands(self, *head):
        return [args for args, _ in self.calls if args[: len(head)] == head]

    def made_views(self):
        """Each REST call that makes a view, with the body it sent."""
        return [(args, sent) for args, sent in self.calls if args[1].endswith("/views")]


def run_setup(monkeypatch, fake, owner="o", number=9):
    monkeypatch.setattr(board, "gh", fake)
    lines = []
    return board.setup(REPO, owner, number, lines.append), lines


def board_card(id_, status, project="P", archived=False):
    """One of an issue's cards as its `projectItems` list it."""
    value = {"name": status} if status else None
    return {
        "id": id_,
        "isArchived": archived,
        "project": {"id": project},
        "fieldValueByName": value,
    }


class MoveGh:
    """`gh` as a move calls it, on board P whose Status options are the four."""

    def __init__(self, cards=None, missing=(), fail=None, options=FOUR):
        """``cards`` maps an issue's number to its cards; ``missing`` names no issue."""
        self.cards, self.missing, self.fail, self.options = cards or {}, set(missing), fail, options
        self.calls = []

    def __call__(self, *args, stdin=None):
        sent = json.loads(stdin) if stdin else None
        self.calls.append((args, sent))
        query = (sent or {}).get("query", "")
        if self.fail and (self.fail in args or self.fail in query):
            raise board.BoardError(f"gh {' '.join(args[:2])} failed: boom")
        if args[:2] == ("issue", "view"):
            if int(args[2]) in self.missing:
                raise board.BoardError("gh issue view failed: no issue")
            return issue(int(args[2])) + "\n"
        if args[:2] == ("project", "item-add"):
            return json.dumps({"id": "ITEM-" + args[args.index("--url") + 1].rsplit("/", 1)[1]})
        if args[:2] == ("project", "view"):
            return json.dumps({"id": "P"})
        if args[:2] == ("project", "field-list"):
            return json.dumps({"fields": [{"name": "Status", "id": "F", "options": self.options}]})
        if "resource(url:" in query:
            number = int(sent["variables"]["u"].rsplit("/", 1)[1])
            nodes = self.cards.get(number, [])
            return json.dumps({"data": {"resource": {"projectItems": {"nodes": nodes}}}})
        return json.dumps({"data": {}})

    def writes(self):
        """Every call that changes the board: a card added, a Status set, a place."""
        return [
            args
            for args, sent in self.calls
            if args[:2] in (("project", "item-add"), ("project", "item-edit"))
            or (sent and sent["query"].startswith("mutation"))
        ]

    def places(self):
        """Each card placed, with the card it was placed after (None for the top)."""
        return [
            (sent["variables"]["i"], sent["variables"]["a"])
            for _, sent in self.calls
            if sent and "updateProjectV2ItemPosition" in sent["query"]
        ]


def run_move(monkeypatch, fake, issues, column, after=None):
    monkeypatch.setattr(board, "gh", fake)
    lines = []
    return board.move(issues, column, "o", 9, after, lines.append), lines


def test_one_card_goes_to_the_top_brought_back_from_the_archive(monkeypatch):
    fake = MoveGh()
    items, lines = run_move(monkeypatch, fake, [4], "Done")
    assert items == ["ITEM-4"] and fake.places() == [("ITEM-4", None)]
    (edit,) = [args for args, _ in fake.calls if args[:2] == ("project", "item-edit")]
    assert edit[-2:] == ("--single-select-option-id", "d")
    (placed,) = [sent for _, sent in fake.calls if sent]
    assert "unarchiveProjectV2Item" in placed["query"]
    assert lines == ["#4: Done, top of the column (ITEM-4)"]


def test_after_places_the_first_card_right_after_the_one_named(monkeypatch):
    # #4 has a card on another board too, listed first: only this board's counts.
    fake = MoveGh(cards={4: [board_card("Q4", "Backlog", project="Q"), board_card("C4", "Todo")]})
    _, lines = run_move(monkeypatch, fake, [12, 7], "Todo", after=4)
    assert fake.places() == [("ITEM-12", "C4"), ("ITEM-7", "ITEM-12")]
    assert lines == ["#12: Todo, after #4 (ITEM-12)", "#7: Todo, after #12 (ITEM-7)"]


@pytest.mark.parametrize(
    ("cards", "says"),
    [
        ([board_card("C4", "Backlog")], "--after 4: its card is in Backlog, not Todo"),
        ([board_card("C4", None)], "--after 4: its card is in no column, not Todo"),
        (
            [board_card("C4", "Todo", archived=True)],
            "--after 4: its card is archived, not in Todo",
        ),
        ([], "--after 4: #4 has no card on the board"),
    ],
    ids=["another column", "no column", "archived", "no card"],
)
def test_a_card_to_follow_outside_the_column_writes_nothing(monkeypatch, cards, says):
    fake = MoveGh(cards={4: cards})
    with pytest.raises(board.BoardError) as refused:
        run_move(monkeypatch, fake, [12, 7], "Todo", after=4)
    assert str(refused.value) == says and fake.writes() == []


def test_a_number_naming_no_issue_writes_nothing(monkeypatch):
    fake = MoveGh(missing={8})
    with pytest.raises(board.BoardError) as refused:
        run_move(monkeypatch, fake, [12, 8, 9], "Todo")
    assert str(refused.value) == "reading #8: gh issue view failed: no issue"
    assert fake.writes() == []


class RestGh:
    """`gh` on a host that refuses GraphQL: issue 4 closed, 6 open and taking no status."""

    def __init__(self):
        self.written = []

    def __call__(self, *args, stdin=None):
        if args[0] != "api" or args[1] == "graphql":
            raise board.BoardError("gh failed: HTTP 403: GitHub GraphQL is not available here")
        number = int(args[1].removeprefix("repos/{owner}/{repo}/issues/"))
        if number == 8:
            raise board.BoardError("gh api failed: Not Found (HTTP 404)")
        found = {"state": "closed" if number == 4 else "open", "status": {"name": "Backlog"}}
        if args[2:]:
            assert args[2:5] == ("-X", "PATCH", "-f")
            self.written.append((number, args[5]))
            if number != 6:
                found["status"] = {"name": args[5].removeprefix("status=")}
        return json.dumps(found)


def test_where_graphql_is_refused_a_move_sets_the_issues_status(monkeypatch):
    """No card moved from a cloud session. A status left unset is silent, and Done written on an
    issue closed as not planned would make it completed."""
    fake = RestGh()
    items, lines = run_move(monkeypatch, fake, [12, 7], "In Progress")
    assert items == [] and [line.split(";")[0] for line in lines] == [
        "#12: status In progress",
        "#7: status In progress",
    ]
    assert fake.written == [(12, "status=In progress"), (7, "status=In progress")]
    fake.written.clear()
    run_move(monkeypatch, fake, [4], "Done")
    with pytest.raises(board.BoardError, match="Not Found"):
        run_move(monkeypatch, fake, [12, 8, 9], "Todo")
    assert fake.written == []
    with pytest.raises(board.BoardError, match="moving #6 to Todo: GitHub left its status at"):
        run_move(monkeypatch, fake, [6], "Todo")


def test_a_board_with_no_such_column_writes_nothing(monkeypatch):
    fake = MoveGh(options=[choice("b", "Backlog"), choice("d", "Done")])
    with pytest.raises(board.BoardError, match="no 'Todo' option"):
        run_move(monkeypatch, fake, [12], "Todo")
    assert fake.writes() == []


#: What a failed move ends with: the run that finishes the order.
AGAIN = "; the cards before it are placed, and the same command again makes the whole order"


@pytest.mark.parametrize(
    ("fail", "says"),
    [
        ("ITEM-7", f"moving #7 to Todo: gh project item-edit failed: boom{AGAIN}"),
    ],
)
def test_a_failure_partway_keeps_the_cards_before_it_and_a_run_again_makes_the_order(
    monkeypatch, fail, says
):
    fake = MoveGh(fail=fail)
    lines = []
    monkeypatch.setattr(board, "gh", fake)
    with pytest.raises(board.BoardError) as failed:
        board.move([12, 7, 9], "Todo", "o", 9, None, lines.append)
    assert str(failed.value) == says
    assert fake.places() == [("ITEM-12", None)] and lines == [
        "#12: Todo, top of the column (ITEM-12)"
    ]
    fake.fail, fake.calls = None, []
    run_move(monkeypatch, fake, [12, 7, 9], "Todo")
    assert fake.places() == [("ITEM-12", None), ("ITEM-7", "ITEM-12"), ("ITEM-9", "ITEM-7")]


def test_a_failed_place_names_its_card_and_step(monkeypatch):
    fake = MoveGh(fail="updateProjectV2ItemPosition")
    with pytest.raises(board.BoardError) as failed:
        run_move(monkeypatch, fake, [12], "Todo")
    assert str(failed.value) == (
        f"moving #12 to Todo: placing the card: gh api graphql failed: boom{AGAIN}"
    )


def test_a_fresh_board_keeps_every_id_and_takes_the_four_in_order(monkeypatch):
    fake = FakeGh(FRESH)
    done, lines = run_setup(monkeypatch, fake, owner=None, number=None)
    assert fake.commands("project", "create")[0][-4:] == ("--title", "r", "--format", "json")
    assert lines[0].startswith("created board o/7: ") and "--number 7" in lines[0]
    (sent,) = fake.mutations("updateProjectV2Field(")
    backlog = {"name": "Backlog", "color": "GRAY", "description": ""}
    assert sent["variables"]["o"] == [backlog, *FRESH]
    assert done.number == 7
    assert done.options == ["Backlog (added)"]


def test_an_extra_option_goes_back_after_done_with_its_id(monkeypatch):
    fake = FakeGh([choice("b", "Backlog"), choice("x", "In Review", "PINK"), choice("d", "Done")])
    done, lines = run_setup(monkeypatch, fake)
    assert lines == ["Status: Todo (added), In Progress (added); kept after Done: In Review"]
    (sent,) = fake.mutations("updateProjectV2Field(")
    assert [(o.get("id"), o["name"]) for o in sent["variables"]["o"]] == [
        ("b", "Backlog"),
        (None, "Todo"),
        (None, "In Progress"),
        ("d", "Done"),
        ("x", "In Review"),
    ]
    assert done.extras == ["In Review"]


def test_a_board_holding_the_four_and_another_gets_no_field_write_and_names_it(monkeypatch):
    fake = FakeGh([FOUR[0], choice("x", "In Review"), *FOUR[1:]])
    done, lines = run_setup(monkeypatch, fake)
    assert not fake.mutations("updateProjectV2Field(") and done.extras == ["In Review"]
    assert lines == ["Status keeps options beyond the four, where they are: In Review"]


def test_a_board_set_up_already_is_written_to_nowhere(monkeypatch):
    items = [card("A", 1, "Todo", held="Todo"), card("B", 2, "Done", held="Done")]
    fake = FakeGh(FOUR, items=items, issues=[open_issue(1)])
    done, lines = run_setup(monkeypatch, fake)
    mutations = [sent for _, sent in fake.calls if sent and sent["query"].startswith("mutation")]
    assert mutations == [] and not fake.commands("project", "item-add")
    assert (done.options, lines) == ([], [])
    assert not fake.made_views() and done.view is None and done.rename is None


def test_an_unlinked_repository_is_linked(monkeypatch):
    fake = FakeGh(FOUR, linked=())
    _, lines = run_setup(monkeypatch, fake)
    (sent,) = fake.mutations("linkProjectV2ToRepository")
    assert sent["variables"] == {"p": "P", "r": "R"}
    assert lines == ["linked to o/r"]


def test_each_card_takes_the_column_its_issue_state_gives(monkeypatch):
    items = [
        card("A", 1),  # open, no Status
        card("B", 2),  # closed, no Status
        card("C", 6, kind="PullRequest"),
        card("D", 7, repo="o/other"),
        card("E", 3, "Todo", held="Todo"),
        card("K", 9, archived=True),  # closed, archived and still listed: left there
    ]
    issues = [
        open_issue(1),
        open_issue(3),
        open_issue(4),  # no card yet
        open_issue(8),  # reopened: its card was archived in Done
        open_issue(11),  # its card was archived by hand from Todo
    ]
    fake = FakeGh(
        FOUR, items=items, issues=issues, archived={8: "Done", 11: "Todo"}, held={11: "Todo"}
    )
    done, lines = run_setup(monkeypatch, fake)
    added = [sent["variables"]["c"] for sent in fake.mutations("addProjectV2ItemById")]
    assert added == ["I4", "I8", "I11"]
    sets = [(sent["variables"]["i"], sent["variables"]["v"]) for sent in fake.mutations("Value(")]
    assert sets == [("ADDED-4", "b"), ("ADDED-8", "b"), ("A", "b"), ("B", "d")]
    assert lines == [
        "cards to write: 5",
        "#4: Backlog, added",
        "#8: Backlog, brought back from the archive",
        "#11: Todo, brought back from the archive",
        "#1: Backlog",
        "#2: Done",
    ]
    assert done.left == 2


@pytest.mark.parametrize(
    "body",
    [
        PLANNED,
        plan("proposed"),
        plan("proposed, plan round 2026-11-24: 3 required, 3 folded"),
        PLANNED.replace("\n", "\r\r\n"),
        FENCED + "\n" + PLANNED,
        "## Plan\n\nAdded at Clarify.\n\n" + PLANNED,
    ],
)
def test_a_plan_with_a_status_is_read_whatever_follows_it_and_whatever_the_line_ends(body):
    assert board.planned(body)


@pytest.mark.parametrize(
    "body",
    [
        None,
        "## Context\n\n**Status:** accepted 2026-11-24\n\n## Plan\n\nAdded at Clarify.\n",
        "## Plan\n\nAdded at Clarify.\n\n## Notes\n\n**Status:** accepted 2026-11-24\n",
        "## Plan when picked up\n\n**Status:** accepted 2026-11-24\n",
        FENCED,
    ],
)
def test_no_plan_a_template_s_slot_or_a_status_outside_the_plan_is_no_plan(body):
    assert not board.planned(body)


@pytest.mark.parametrize("name", ["issue_template_task.md", "issue_template_bug.md"])
def test_a_capture_made_from_either_template_is_no_plan(name):
    text = (METHOD / name).read_text(encoding="utf-8")
    assert "\n## Plan\n" in text and "\n**Status:** " in text
    assert not board.planned(text) and not board.planned(text.replace("\n", "\r\n"))


def test_an_issue_past_clarify_takes_in_progress_wherever_setup_writes_its_card(monkeypatch):
    items = [card("A", 1), card("B", 2)]  # no Status: 1 planned, 2 closed
    issues = [
        open_issue(1, body=PLANNED),
        open_issue(3, body=PLANNED.replace("\n", "\r\n")),  # no card yet
        open_issue(4, body=CAPTURED),  # no card yet
        open_issue(8, body=PLANNED),  # reopened: its card was archived in Done
    ]
    fake = FakeGh(FOUR, items=items, issues=issues, archived={8: "Done"})
    _, lines = run_setup(monkeypatch, fake)
    sets = [(sent["variables"]["i"], sent["variables"]["v"]) for sent in fake.mutations("Value(")]
    assert sets == [("ADDED-3", "p"), ("ADDED-4", "b"), ("ADDED-8", "p"), ("A", "p"), ("B", "d")]
    assert lines == [
        "cards to write: 5",
        "#3: In Progress, added (its plan has a status)",
        "#4: Backlog, added",
        "#8: In Progress, brought back from the archive (its plan has a status)",
        "#1: In Progress (its plan has a status)",
        "#2: Done",
        # Written while the sync may be off, each issue still says Backlog: setup moves it.
        "issue statuses to set: 3",
        "#1: issue status In progress (was Backlog)",
        "#3: issue status In progress (was Backlog)",
        "#8: issue status In progress (was Backlog)",
    ]
    assert fake.set_statuses() == [(f"I{n}", "S-In progress") for n in (1, 3, 8)]


def test_a_card_held_in_backlog_under_a_plan_is_collected_and_left_there(monkeypatch):
    items = [card("A", 1, "Backlog"), card("C", 3, "Todo", held="Todo"), card("D", 4, "Backlog")]
    issues = [
        open_issue(1, body=PLANNED),
        open_issue(3, body=PLANNED),
        open_issue(4, body=CAPTURED),
        open_issue(5, body=PLANNED),  # its card was archived from Backlog
    ]
    fake = FakeGh(FOUR, items=items, issues=issues, archived={5: "Backlog"})
    done, lines = run_setup(monkeypatch, fake)
    assert fake.mutations("Value(") == []
    # The header counts the lines below it: a card left in Backlog is collected, not written.
    assert lines == ["cards to write: 1", "#5: Backlog, brought back from the archive"]
    assert done.parked == [1, 5]


def test_a_card_closed_as_not_planned_or_duplicate_is_left_with_no_status(monkeypatch):
    # Done written onto such a card closes its issue as completed where the sync is on.
    items = [
        card("B", 2, reason="NOT_PLANNED", held="Not planned"),
        card("C", 3, reason="DUPLICATE", held="Duplicate"),
        card("D", 4, reason="COMPLETED", held="Done"),
    ]
    fake = FakeGh(FOUR, items=items)
    done, lines = run_setup(monkeypatch, fake)
    sets = [(sent["variables"]["i"], sent["variables"]["v"]) for sent in fake.mutations("Value(")]
    assert sets == [("D", "d")] and lines == ["cards to write: 1", "#4: Done"]
    assert done.undone == [2, 3] and fake.set_statuses() == []


def test_each_open_issue_takes_its_card_s_open_column_as_its_status(monkeypatch):
    items = [
        card("A", 1, "Todo"),  # its issue says Backlog
        card("B", 2, "In Progress", held=None),
        card("C", 3, "In Progress", held="In progress"),  # matches as the sync matches
        card("D", 4, "Done"),  # open, in Done: a status there would close it
        card("E", 5, "Todo", repo="o/other"),  # another repository's
        card("F", 6, "Todo", held="Done"),  # closed
    ]
    issues = [open_issue(n) for n in (1, 2, 3, 4)]
    fake = FakeGh(FOUR, items=items, issues=issues)
    _, lines = run_setup(monkeypatch, fake)
    assert fake.set_statuses() == [("I1", "S-Todo"), ("I2", "S-In progress")]
    assert lines == [
        "issue statuses to set: 2",
        "#1: issue status Todo (was Backlog)",
        "#2: issue status In progress (was none)",
    ]


def test_a_repository_with_no_issue_statuses_gets_none_set(monkeypatch):
    fake = FakeGh(FOUR, items=[card("A", 1, "Todo")], issues=[open_issue(1)], planning=[])
    _, lines = run_setup(monkeypatch, fake)
    assert fake.set_statuses() == []
    assert lines == ["o/r has no issue statuses: no issue's status set"]


def test_a_column_with_no_status_of_its_name_is_named_and_the_rest_go_on(monkeypatch):
    planning = [status for status in PLANNING if status["name"] != "Todo"]
    items = [card("A", 1, "Todo"), card("B", 2, "In Progress")]
    issues = [open_issue(1), open_issue(2)]
    fake = FakeGh(FOUR, items=items, issues=issues, planning=planning)
    done, lines = run_setup(monkeypatch, fake)
    assert fake.set_statuses() == [("I2", "S-In progress")]
    assert lines == [
        "issue statuses to set: 2",
        "#1: no issue status named Todo, left at Backlog",
        "#2: issue status In progress (was Backlog)",
    ]
    assert done.workflows[0] == 'turn on "Sync with issue status", or confirm it is on'


def test_the_board_and_the_issues_are_each_read_once_whatever_their_size(monkeypatch):
    items = [card(f"I{n}", n, "Done") for n in range(1, 885)]
    issues = [open_issue(n) for n in range(781, 885)]
    fake = FakeGh(FOUR, items=items, issues=issues)
    run_setup(monkeypatch, fake)
    pages = fake.mutations("items(first:100")
    assert [sent["variables"]["after"] for sent in pages] == [None, *map(str, range(100, 900, 100))]
    (listed,) = fake.commands("issue", "list")
    assert listed[listed.index("--limit") + 1] == board.LIMIT and len(fake.calls) == 11
    assert "body" in listed[listed.index("--json") + 1].split(",")


def test_each_workflow_is_turned_on_or_confirmed_with_its_value(monkeypatch):
    workflows = [
        {"name": "Item closed", "enabled": False},
        {"name": "Auto-add to project", "enabled": True},
    ]
    done, _ = run_setup(monkeypatch, FakeGh(FOUR, workflows=workflows))
    assert done.workflows == [
        'turn on "Sync with issue status", or confirm it is on',
        'turn on "Item closed" with Status: Done',
        'turn on "Item added to project" with Status: Backlog',
        'confirm "Auto-add to project" is set to repository o/r and filter is:issue is:open',
        'turn on "Auto-archive items" with is:closed updated:<@today-14d, recommended; it also '
        "archives the closed cards already past it, which the board's Archived items page "
        "restores",
    ]


MADE = "made the Board view, its columns the Status options: https://github.com/users/o/projects"


def test_a_created_board_gets_a_board_view_on_status_after_its_cards(monkeypatch):
    fake = FakeGh(FRESH, issues=[open_issue(1)], views=FRESH_VIEWS)
    done, lines = run_setup(monkeypatch, fake, owner=None, number=None)
    ((args, sent),) = fake.made_views()
    assert args == ("api", "users/o/projectsV2/7/views", "--method", "POST", "--input", "-")
    assert sent == {"name": "Board", "layout": "board", "vertical_group_by": [STATUS_ID]}
    last_card = max(
        i for i, (_, s) in enumerate(fake.calls) if s and "Value(" in s.get("query", "")
    )
    assert fake.calls.index((args, sent)) > last_card
    assert lines[-2:] == ["#1: Backlog, added", f"{MADE}/7/views/2"]
    assert done.view == "https://github.com/users/o/projects/7/views/2"


def test_a_fresh_view_1_is_named_to_rename(monkeypatch):
    done, _ = run_setup(monkeypatch, FakeGh(FOUR, views=FRESH_VIEWS))
    assert done.rename == "https://github.com/users/o/projects/9/views/1"


@pytest.mark.parametrize(
    "views",
    [
        [
            view(1, "View 1", "TABLE_LAYOUT", ()),
            view(2, "Table", "TABLE_LAYOUT", ()),
            view(3, "Board"),
        ],
        [view(1, "View 1", columns=("Status",))],  # a board view, though it kept the name
    ],
)
def test_a_board_with_a_table_view_names_no_rename(monkeypatch, views):
    done, _ = run_setup(monkeypatch, FakeGh(FOUR, views=views))
    assert done.rename is None


@pytest.mark.parametrize("columns", [("Effort",), ()], ids=["another field", "no column field"])
def test_a_board_view_on_another_field_or_none_does_not_count(monkeypatch, columns):
    fake = FakeGh(
        FOUR, views=[view(1, "Table", "TABLE_LAYOUT", ()), view(2, "Mine", columns=columns)]
    )
    done, _ = run_setup(monkeypatch, fake)
    ((_, sent),) = fake.made_views()
    assert sent["name"] == "Board" and done.view.endswith("/views/3")
    # A run again finds the view it made, on Status, and makes none.
    run_setup(monkeypatch, fake)
    assert len(fake.made_views()) == 1


def test_an_organization_s_board_takes_the_organization_path(monkeypatch):
    fake = FakeGh(FOUR, views=[], kind="Organization")
    run_setup(monkeypatch, fake)
    ((args, _),) = fake.made_views()
    assert args[1] == "orgs/o/projectsV2/9/views"


def test_a_failed_view_names_its_path_and_the_view_by_hand_after_the_cards(monkeypatch):
    fake = FakeGh(
        FRESH, issues=[open_issue(1)], views=FRESH_VIEWS, fail="users/o/projectsV2/7/views"
    )
    monkeypatch.setattr(board, "gh", fake)
    lines = []
    with pytest.raises(board.BoardError) as failed:
        board.setup(REPO, None, None, lines.append)
    assert str(failed.value) == (
        "making the Board view: gh api users/o/projectsV2/7/views failed: boom; "
        "make one by hand at https://github.com/users/o/projects/7, a board layout whose "
        "columns are Status, then run setup again "
        "(board o/7 is created: run lifecycle board setup --number 7 again)"
    )
    assert lines[-1] == "#1: Backlog, added"


def test_the_kickstart_names_each_workflow_setup_prints_with_its_value():
    guide = (METHOD / "project_kickstart.md").read_text(encoding="utf-8")
    assert f"**{board.SYNC}**" in guide
    for name, value in board.WORKFLOWS:
        named = (
            f"{name} → {value.removeprefix('Status: ')}" if value.startswith("Status: ") else name
        )
        assert named in guide and (value.startswith("Status: ") or f"`{value}`" in guide)


def test_a_failure_after_the_create_names_the_board_and_the_run_again(monkeypatch):
    with pytest.raises(board.BoardError) as failed:
        run_setup(monkeypatch, FakeGh(FRESH, fail="list"), owner=None, number=None)
    message = str(failed.value)
    assert "gh issue list failed: boom" in message
    assert "board o/7 is created: run lifecycle board setup --number 7 again" in message


def test_a_failure_on_a_named_board_creates_nothing_to_name(monkeypatch):
    with pytest.raises(board.BoardError) as failed:
        run_setup(monkeypatch, FakeGh(FOUR, fail="list"))
    assert "is created" not in str(failed.value)


def test_a_failed_graphql_step_is_named_after_what_it_already_wrote(monkeypatch):
    monkeypatch.setattr(board, "gh", FakeGh(FRESH, linked=(), fail="linkProjectV2"))
    lines = []
    with pytest.raises(board.BoardError) as failed:
        board.setup(REPO, "o", 9, lines.append)
    assert str(failed.value) == "linking the repository: gh api graphql failed: boom"
    assert lines == ["Status: Backlog (added)"]


def test_a_board_the_login_cannot_read_is_named(monkeypatch):
    def gh(*args, stdin=None):
        return json.dumps({"data": {"repositoryOwner": {"projectV2": None}}})

    monkeypatch.setattr(board, "gh", gh)
    with pytest.raises(board.BoardError, match="no board o/9"):
        board.setup(REPO, "o", 9, lambda line: None)
