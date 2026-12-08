"""Phase 3: the implementer trial (D2), and what passes between a session and its subagents.

Usage: python phase3.py <sessions.json> <trial_sessions.json> [<murmur checkout>] > phase3.txt

<sessions.json> is wave 1's (murmur's 19 task sessions on 1.x, the control, and the kit's
and kotland's, read for the exchange); <trial_sessions.json> is econ.py's output over
murmur from 2026-12-08. A trial session is a task session that launched a subagent
described "Implement #". The murmur checkout, when given, sizes each task by the commit
its complete step pushed (`lifecycle ci <sha>`): no path is printed.

"Go" opens the implement phase, as econ.py opens it: the maintainer's first message after
the clarify skill started. Everything "from go" counts the main session's calls at or
after it and every subagent launched at or after it.

Prints aggregates only: no log text, no paths; a session by the first eight characters
of its id. Tokens for text are characters / 4, the economy review's rate.
"""

import glob
import json
import os
import re
import statistics as st
import subprocess
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agg  # noqa: E402
import econ  # noqa: E402
import phase2  # noqa: E402
from phase1 import perm_p, phase_bounds  # noqa: E402

P = econ.PRICE
GATE_RE = re.compile(
    r"pytest\s+tests/?\s[^\n]*--cov|lifecycle\s+gate\b|\./gradlew\s+check|pytest tests -q"
)
CI_RE = re.compile(r"lifecycle\s+ci\s+([0-9a-f]{7,40})")
READ_CMD_RE = re.compile(
    r"\b(?:cat|head(?:\s+-n\s*\d+|\s+-c\s*\d+|\s+-\d+)?|tail(?:\s+-n\s*\d+|\s+-\d+)?"
    r"|sed\s+-n\s+(?:'[^']*'|\"[^\"]*\"|\S+))\s+[\"']?((?:[A-Za-z]:)?[\w./\\~-]+\.\w+)"
)
ISSUE_RE = re.compile(r"gh\s+issue\s+view\s+(\d+)")
DIFF_RE = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?(?:diff|show)\b")
EDIT_TOOLS = ("Edit", "Write", "NotebookEdit", "MultiEdit")


def med(xs):
    return st.median(xs) if xs else 0


def norm(p):
    p = p.strip("\"'").replace("\\", "/").lower()
    m = re.search(r"/\.claude/worktrees/[^/]+/(.*)", p)
    if m:
        return m.group(1)
    m = re.search(r"/(method|skills|agents)/([^/]+\.md)$", p)
    if m and "lifecycle" in p:
        return "kit:" + m.group(1) + "/" + m.group(2)
    m = re.match(r"^(?:/[a-z]|[a-z]:)/projects/[^/]+/(.*)", p)
    if m:
        return m.group(1)
    return p[2:] if p.startswith("./") else p


def kind_of_target(t):
    if t.startswith("kit:"):
        return "method"
    if t.startswith("issue#"):
        return "issue"
    if t == "git diff":
        return "diff"
    if "/temp/" in t or "scratchpad" in t or t.startswith("c:/users"):
        return "scratch"
    return "code"


def targets(name, inp):
    if name == "Read" and inp.get("file_path"):
        return [norm(inp["file_path"])]
    if name not in ("Bash", "PowerShell"):
        return []
    cmd = inp.get("command", "")
    out = ["issue#" + n for n in ISSUE_RE.findall(cmd)]
    if DIFF_RE.search(cmd):
        out.append("git diff")
    out += [norm(x) for x in READ_CMD_RE.findall(cmd)]
    return out


def tool_results(records):
    chars, at = {}, {}
    for r in records:
        if r.get("type") != "user":
            continue
        c = r.get("message", {}).get("content")
        if isinstance(c, list):
            for b in c:
                if b.get("type") == "tool_result":
                    chars[b.get("tool_use_id")] = phase2.result_chars(b)
                    at[b.get("tool_use_id")] = econ.ts(r)
    return chars, at


def uses_of(ordered):
    out = []
    for i, m in enumerate(ordered):
        for b in m["content"]:
            if b.get("type") == "tool_use":
                out.append((i, m["t"], b))
    return out


def resumes_of(records, ordered, first_user):
    """Each time the subagent was sent a message after it first stopped: the gap since its
    last call, and what the first call after it wrote to the cache."""
    t0 = ordered[0]["t"]
    times = []
    for r in records:
        if r.get("type") != "user" or r is first_user:
            continue
        origin = (r.get("origin") or {}).get("kind")
        if r.get("isMeta") and origin != "coordinator":
            continue
        c = r.get("message", {}).get("content")
        if isinstance(c, list) and any(b.get("type") == "tool_result" for b in c):
            continue
        t = econ.ts(r)
        if t and t > t0 and "".join(econ.texts(r)).strip():
            times.append((t, len("".join(econ.texts(r)))))
    out = []
    nexts = [t for t, _ in times[1:]] + [None]
    for (t, chars), nxt in zip(times, nexts):
        before = [m for m in ordered if m["t"] < t]
        after = [m for m in ordered if m["t"] >= t]
        upto = [m for m in after if nxt is None or m["t"] < nxt]
        if not before or not after:
            continue
        u = after[0]["usage"]
        sc = phase2.split_cost(u)
        w = sc["w5m_tok"] + sc["w1h_tok"]
        out.append(
            {
                "gap": (after[0]["t"] - before[-1]["t"]).total_seconds(),
                "ctx": econ.context_of(u),
                "write_tok": w,
                "excess": sc["w5m"] + sc["w1h"] - phase2.money(w, P["read"]),
                "msg_chars": chars,
                "calls": len(upto),
                "t": t,
            }
        )
    return out


def subagent(p, main_reads_before):
    meta = {}
    if os.path.exists(p[:-6] + ".meta.json"):
        with open(p[:-6] + ".meta.json", encoding="utf-8") as f:
            meta = json.load(f)
    msgs, records = econ.read_log(p)
    if not msgs:
        return None
    ordered = sorted(msgs.values(), key=lambda m: m["t"])
    first_user = next((r for r in records if r.get("type") == "user"), None)
    first_text = "\n".join(econ.texts(first_user)) if first_user else ""
    desc = meta.get("description", "")
    kind = econ.subagent_kind(first_text.lstrip())
    if kind == "other" and meta.get("agentType") == "lifecycle:reviewer":
        d = desc.lower()
        lens = next((x for x in ("person-facing", "model-facing") if x in d), "base")
        kind = ("plan" if "plan" in d else "work:" + lens) + "(file)"
    if desc.startswith("Implement #"):
        kind = "implementer"
    rchars, _ = tool_results(records)
    uses = uses_of(ordered)
    n = len(ordered)
    # what the harness loads before the packet: attachments by type, instruction files by name
    attach, instr = defaultdict(int), {}
    for r in records:
        if r.get("type") != "attachment":
            continue
        at = r.get("attachment") or {}
        attach[at.get("type", "?")] += len(json.dumps(at))
        for x in at.get("files") or []:
            if isinstance(x, dict):
                instr[os.path.basename(str(x.get("path", "")).replace("\\", "/"))] = len(
                    json.dumps(x)
                )
    agents_reread = any(
        "agents.md" in targets(b.get("name"), b.get("input") or {})
        or (
            b.get("name") == "Read"
            and str((b.get("input") or {}).get("file_path", "")).lower().endswith("agents.md")
        )
        for _, _, b in uses
    )
    reads = defaultdict(lambda: [0, 0.0])  # by target kind: chars, carried $
    reread = [0, 0.0]
    edits_at = None
    gate = 0
    for i, t, b in uses:
        name, inp = b.get("name"), b.get("input") or {}
        if name in EDIT_TOOLS and edits_at is None:
            edits_at = i
        if name in ("Bash", "PowerShell") and GATE_RE.search(inp.get("command", "")):
            gate += 1
        tg = targets(name, inp)
        ch = rchars.get(b.get("id"), 0)
        if not tg or not ch:
            continue
        # written once to the 5-minute cache, read by every later call of the subagent
        carried = phase2.money(ch / 4, P["w5m"]) + phase2.money(ch / 4 * (n - i - 1), P["read"])
        for x in tg:
            reads[kind_of_target(x)][0] += ch / len(tg)
            reads[kind_of_target(x)][1] += carried / len(tg)
            if x in main_reads_before and kind_of_target(x) != "scratch":
                reread[0] += ch / len(tg)
                reread[1] += carried / len(tg)
    handbacks = [
        (b.get("input") or {}).get("message", "")
        for m in ordered
        for b in m["content"]
        if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"
    ]
    hb_times = [
        m["t"]
        for m in ordered
        for b in m["content"]
        if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"
    ]
    last_text = "\n".join(
        b.get("text", "") for m in ordered[-3:] for b in m["content"] if b.get("type") == "text"
    )
    orient = ordered[: edits_at + 1] if edits_at is not None else []
    # the calls from its first resume past 5 minutes on: what the main session would make
    # instead, were the work round's fixes made there
    resumes = resumes_of(records, ordered, first_user)
    late_t = next((r["t"] for r in resumes if r["gap"] > 300), None)
    post = [m for m in ordered if late_t and m["t"] >= late_t]
    return {
        "id": os.path.basename(p)[6:-6],
        "kind": kind,
        "type": meta.get("agentType", "?"),
        "start": ordered[0]["t"],
        "cost": sum(econ.cost(m["usage"]) for m in ordered),
        "calls": n,
        "base_ctx": econ.context_of(ordered[0]["usage"]),
        "peak_ctx": max(econ.context_of(m["usage"]) for m in ordered),
        "packet_chars": len(first_text),
        "reads": {k: tuple(v) for k, v in reads.items()},
        "reread": tuple(reread),
        "orient_calls": len(orient),
        "orient_cost": sum(econ.cost(m["usage"]) for m in orient),
        "gate": gate,
        "returns": [len(h) for h in handbacks] or [len(last_text)],
        "return_times": hb_times or [ordered[-1]["t"]],
        "req_first": econ.required_count(handbacks[0]) if handbacks else None,
        "resumes": resumes,
        "pre_calls": len(ordered) - len(post),
        "post_calls": len(post),
        "post_cost": sum(econ.cost(m["usage"]) for m in post),
        "post_out": sum(phase2.split_cost(m["usage"])["out"] for m in post),
        "attach": dict(attach),
        "instr": instr,
        "agents_reread": agents_reread,
        "tools": len(meta_tools(p)),
    }


def meta_tools(p):
    pf = p[:-6] + ".prefix.json"
    if not os.path.exists(pf):
        return []
    with open(pf, encoding="utf-8") as f:
        return (json.load(f).get("state") or {}).get("toolNames") or []


def size_of(checkout, sha):
    if not checkout or not sha:
        return None
    try:
        out = subprocess.run(
            ["git", "-C", checkout, "show", "--shortstat", "--format=", sha],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (subprocess.CalledProcessError, OSError):
        return None
    nums = [int(x) for x in re.findall(r"(\d+) (?:insertion|deletion)", out)]
    files = re.search(r"(\d+) files? changed", out)
    return {"lines": sum(nums), "files": int(files.group(1)) if files else 0}


def session(row, path, checkout):
    msgs, records, ordered, uses, res_chars, res_err, compacts, later = phase2.main_session(path)
    bounds = phase_bounds(records)
    go = next((t for t, ph in bounds if ph == "implement"), None)
    review_at = next((t for t, ph in bounds if ph == "review"), None)
    humans = sorted(econ.ts(r) for r in records if econ.is_human(r) and econ.ts(r))
    ctimes = sorted(t for t, _, _ in compacts if t)
    # what the main session read before each time: normalized targets with their time
    main_reads = []
    sha = None
    for i, b in uses:
        name, inp = b.get("name"), b.get("input") or {}
        for x in targets(name, inp):
            main_reads.append((ordered[i]["t"], x))
        m = CI_RE.search(inp.get("command", "") if name in ("Bash", "PowerShell") else "")
        if m:
            sha = m.group(1)
    folder = os.path.join(os.path.splitext(path)[0], "subagents")
    subs = []
    for p in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
        # the start time is needed first: read the subagent's first timestamp cheaply
        with open(p, encoding="utf-8") as f:
            first = next((json.loads(x) for x in f if '"timestamp"' in x), None)
        t0 = econ.ts(first) if first else None
        before = {x for t, x in main_reads if t0 and t < t0}
        s = subagent(p, before)
        if s:
            subs.append(s)
    a = {"id": row["session"][:8], "repo": row["repo"], "cost": row["cost"], "subs": subs}
    a["size"] = size_of(checkout, sha) if row["repo"] == "murmur" else None
    a["machine"] = row["machine_min"]
    first_view = next(
        (
            ISSUE_RE.search((b.get("input") or {}).get("command", ""))
            for _, b in uses
            if b.get("name") in ("Bash", "PowerShell")
            and ISSUE_RE.search((b.get("input") or {}).get("command", ""))
        ),
        None,
    )
    a["issue"] = int(first_view.group(1)) if first_view else None
    if go is None:
        return a
    # machine minutes from go, as econ.py counts them: every gap between events except
    # those that end in the maintainer's message
    hs = set(humans)
    evs = sorted(t for t in (econ.ts(r) for r in records) if t and t >= go)
    a["machine_go"] = (
        sum(max(0.0, (t - p).total_seconds()) for p, t in zip(evs, evs[1:]) if t not in hs) / 60
    )
    after = [m for m in ordered if m["t"] >= go]
    ctx = [econ.context_of(m["usage"]) for m in after]
    late = [s for s in subs if s["start"] >= go]
    impl = [s for s in late if s["kind"] == "implementer"]
    revs = [s for s in late if s["kind"] != "other" and s["kind"] != "implementer"]
    oth = [s for s in late if s["kind"] == "other"]
    main_edits = sum(
        1
        for i, b in uses
        if ordered[i]["t"] >= go
        and b.get("name") in EDIT_TOOLS
        and kind_of_target(norm((b.get("input") or {}).get("file_path", ""))) == "code"
    )
    gate_main = sum(
        1
        for i, b in uses
        if ordered[i]["t"] >= go
        and b.get("name") in ("Bash", "PowerShell")
        and GATE_RE.search((b.get("input") or {}).get("command", ""))
    )
    sends = defaultdict(int)
    for i, b in uses:
        if ordered[i]["t"] >= go and b.get("name") == "SendMessage":
            to = (b.get("input") or {}).get("to", "")
            k = next((s["kind"] for s in subs if s["id"] == to), "?")
            sends["implementer" if k == "implementer" else "reviewer" if k != "?" else "?"] += 1
    # the main session's check of the implementer's return: from its first return to the
    # review skill, the tool output it read and the calls it made
    check = None
    if impl and review_at:
        rt = impl[0]["return_times"][0]
        cu = [(i, b) for i, b in uses if rt <= ordered[i]["t"] < review_at]
        check = {
            "calls": sum(1 for m in ordered if rt <= m["t"] < review_at),
            "chars": sum(res_chars.get(b.get("id"), 0) for _, b in cu),
        }
    # each return's text, carried by the main session's later calls until compaction
    for s in subs:
        carried = 0.0
        for rt, ch in zip(s["return_times"], s["returns"]):
            nxt = next((c for c in ctimes if c > rt), None)
            n_later = sum(1 for m in ordered if m["t"] > rt and (nxt is None or m["t"] < nxt))
            carried += phase2.carried_cost(ch / 4, n_later)
        s["return_carried"] = carried
    a.update(
        go=go,
        clarify=sum(econ.cost(m["usage"]) for m in ordered if m["t"] < go)
        + sum(s["cost"] for s in subs if s["start"] < go),
        main_go=sum(econ.cost(m["usage"]) for m in after),
        impl_go=sum(s["cost"] for s in impl),
        rev_go=sum(s["cost"] for s in revs),
        oth_go=sum(s["cost"] for s in oth),
        calls_go=len(after),
        mean_go=st.mean(ctx) if ctx else 0,
        peak_go=max(ctx) if ctx else 0,
        compact_go=sum(1 for c in ctimes if c >= go),
        compact_all=len(ctimes),
        humans_go=sum(1 for h in humans if h >= go),
        main_edits=main_edits,
        gate_main=gate_main,
        sends=dict(sends),
        check=check,
        work=[s for s in revs if s["kind"].startswith("work")],
        impl=impl,
    )
    a["cost_go"] = a["main_go"] + a["impl_go"] + a["rev_go"] + a["oth_go"]
    return a


def money(x):
    return f"${x:.2f}"


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        wave1 = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        later = json.load(f)
    checkout = sys.argv[3] if len(sys.argv) > 3 else None
    w = print

    sel1 = [
        r
        for r in wave1
        if r["repo"] in phase2.REPOS
        and r["start"] > agg.MOVED[r["repo"]]
        and agg.is_task(r)
        and agg.on_1x(r)
    ]
    seen = {r["session"] for r in sel1}
    trial_rows = []
    for r in later:
        if r["session"] in seen or r["repo"] != "murmur" or not agg.is_task(r):
            continue
        path = phase2.find_log(r["session"])
        if not path:
            continue
        metas = glob.glob(os.path.join(os.path.splitext(path)[0], "subagents", "*.meta.json"))
        descs = []
        for mp in metas:
            with open(mp, encoding="utf-8") as f:
                descs.append(json.load(f).get("description", ""))
        if any(d.startswith("Implement #") for d in descs):
            trial_rows.append(r)

    S = {"control": [], "trial": [], "kit": [], "kotland": []}
    for r in sel1:
        path = phase2.find_log(r["session"])
        if not path:
            w(f"missing log {r['session'][:8]}")
            continue
        key = "control" if r["repo"] == "murmur" else r["repo"]
        S[key].append(session(r, path, checkout))
    for r in trial_rows:
        S["trial"].append(session(r, phase2.find_log(r["session"]), checkout))

    C, T = S["control"], S["trial"]
    w("== Phase 3. The implementer trial: murmur, kit 1.2.0")
    w(f"control: wave 1's murmur task sessions on 1.x, n={len(C)}; trial: n={len(T)}")
    w("")
    w("== 1. Each trial session")
    w(
        "id | size (lines, files) | total | clarify | from go: main / implementer / reviewers / other | main calls | mean ctx | compactions (from go / all) | maintainer msgs from go | main code edits from go | sends: implementer / reviewer | gate runs: main / implementer"
    )
    for a in T:
        sz = a["size"] or {}
        im = a["impl"][0] if a["impl"] else {}
        w(
            f"{a['id']} | {sz.get('lines', '-')}, {sz.get('files', '-')} | {money(a['cost'])} | {money(a['clarify'])} | "
            f"{money(a['main_go'])} / {money(a['impl_go'])} / {money(a['rev_go'])} / {money(a['oth_go'])} | "
            f"{a['calls_go']} | {a['mean_go'] / 1000:.0f}K | {a['compact_go']} / {a['compact_all']} | {a['humans_go']} | "
            f"{a['main_edits']} | {a['sends'].get('implementer', 0)} / {a['sends'].get('reviewer', 0)} | "
            f"{a['gate_main']} / {im.get('gate', '-')}"
        )
    w("")
    w(
        "== 2. Trial against the control, medians (p: two-sided permutation on the medians, 20,000 shuffles)"
    )

    def row(label, f, fmt=money):
        # a measure a session lacks (a task with no pushed commit has no size) leaves it out
        c = [v for v in (f(a) for a in C if "go" in a) if v is not None]
        t = [v for v in (f(a) for a in T if "go" in a) if v is not None]
        p = perm_p(list(c), list(t)) if c and t else float("nan")
        delta = (med(t) - med(c)) / med(c) * 100 if med(c) else float("nan")
        w(
            f"{label} | {fmt(med(c))} (n={len(c)}) | {fmt(med(t))} (n={len(t)}) | {delta:+.0f}% | p {p:.2f}"
        )

    w("measure | control | trial | change | p")
    row("task size, lines changed", lambda a: (a["size"] or {}).get("lines"), lambda x: f"{x:.0f}")
    row("session cost", lambda a: a["cost"])
    row("clarify (before go), with its plan round", lambda a: a["clarify"])
    row("from go: all", lambda a: a["cost_go"])
    row(
        "from go, against the same task's clarify (x)",
        lambda a: a["cost_go"] / a["clarify"],
        lambda x: f"{x:.2f}",
    )
    row("from go: main session", lambda a: a["main_go"])
    row("from go: implementer", lambda a: a["impl_go"])
    row("from go: reviewers", lambda a: a["rev_go"])
    row("from go: main calls", lambda a: a["calls_go"], lambda x: f"{x:.0f}")
    row(
        "from go: main mean context (K tokens)", lambda a: a["mean_go"] / 1000, lambda x: f"{x:.0f}"
    )
    row(
        "from go: main peak context (K tokens)", lambda a: a["peak_go"] / 1000, lambda x: f"{x:.0f}"
    )
    row("from go: compactions", lambda a: a["compact_go"], lambda x: f"{x:.1f}")
    row("maintainer's messages from go", lambda a: a["humans_go"], lambda x: f"{x:.0f}")
    row("work launches", lambda a: len(a["work"]), lambda x: f"{x:.1f}")
    row("main-session gate runs from go", lambda a: a["gate_main"], lambda x: f"{x:.1f}")
    row("machine minutes, whole session", lambda a: a["machine"], lambda x: f"{x:.0f}")
    row("machine minutes from go", lambda a: a["machine_go"], lambda x: f"{x:.0f}")
    w(
        "issues: control "
        + ", ".join(f"#{a['issue']}" for a in C)
        + "; trial "
        + ", ".join(f"#{a['issue']}" for a in T)
    )
    w(
        "control sessions with no pushed commit found: "
        + ", ".join(a["id"] for a in C if not a["size"])
    )
    w(
        "sessions compacted from go: control "
        f"{sum(1 for a in C if a.get('compact_go'))} of {len(C)}, trial {sum(1 for a in T if a.get('compact_go'))} of {len(T)}"
    )
    w(
        "sessions compacted at all: control "
        f"{sum(1 for a in C if a.get('compact_all'))} of {len(C)}, trial {sum(1 for a in T if a.get('compact_all'))} of {len(T)}"
    )
    w("")
    w("Per lines changed (a size-normalized cost from go), median $ per 100 lines:")
    per100 = {
        k: [
            a["cost_go"] / a["size"]["lines"] * 100
            for a in xs
            if a.get("size") and a["size"]["lines"]
        ]
        for k, xs in (("control", C), ("trial", T))
    }
    for k, v in per100.items():
        w(f"  {k}: {money(med(v))} (n={len(v)})")
    w(f"  p {perm_p(list(per100['control']), list(per100['trial'])):.2f}")
    w("")
    w("== 3. Work reviewers' required findings at the first return")
    for k, xs in (("control", C), ("trial", T)):
        by = defaultdict(list)
        for a in xs:
            for s in a.get("work", []):
                if s["req_first"] is not None:
                    by[s["kind"].replace("(file)", "")].append(s["req_first"])
        w(
            f"{k}: "
            + "; ".join(
                f"{kk} n={len(v)}, {st.mean(v):.2f} a launch, {sum(1 for x in v if x == 0)} none"
                for kk, v in sorted(by.items())
            )
        )
    w("")
    w("== 4. The implementer (trial)")
    w(
        "id | base ctx | peak ctx | calls | cost | calls to its first edit, $ | packet chars | return chars | resumes: gap s, ctx, written tokens, excess $ | the main session's check: calls, chars read"
    )
    for a in T:
        for s in a["impl"]:
            rs = "; ".join(
                f"{r['gap']:.0f}s, {r['ctx'] / 1000:.0f}K, {r['write_tok'] / 1000:.0f}K, {money(r['excess'])}"
                for r in s["resumes"]
            )
            ck = a["check"] or {}
            w(
                f"{a['id']} | {s['base_ctx'] / 1000:.1f}K | {s['peak_ctx'] / 1000:.0f}K | {s['calls']} | {money(s['cost'])} | "
                f"{s['orient_calls']}, {money(s['orient_cost'])} | {s['packet_chars']} | {s['returns']} | {rs or 'none'} | "
                f"{ck.get('calls', '-')}, {ck.get('chars', '-')}"
            )
    w("")
    rev_base = med(
        [s["base_ctx"] for a in T for s in a["subs"] if s["type"] == "lifecycle:reviewer"]
    )
    w(
        f"An implementer from the reviewer's base ({rev_base / 1000:.1f}K, the trial's reviewers' median), each session:"
    )
    w(
        "  what the extra base costs: written once, read by each later call, written again at each resume past 5 minutes"
    )
    for a in T:
        for s in a["impl"]:
            x = s["base_ctx"] - rev_base
            late_resumes = sum(1 for r in s["resumes"] if r["gap"] > 300)
            est = phase2.money(x, P["w5m"]) * (1 + late_resumes) + phase2.money(
                x * (s["calls"] - 1 - late_resumes), P["read"]
            )
            w(
                f"  {a['id']}: {x / 1000:.1f}K extra over {s['calls']} calls, {late_resumes} late resumes: {money(est)}"
            )
            s["extra_base"] = est
    w("")
    w("The trial with both changes, estimated: the implementer from the reviewer's base until its")
    w("first resume past 5 minutes, and every call from that resume on made by the main session")
    w("instead, at its mean context from go, with the same output:")
    adj = []
    for a in T:
        cut = moved = 0.0
        for s in a["impl"]:
            x = s["base_ctx"] - rev_base
            cut += phase2.money(x, P["w5m"]) + phase2.money(x * (s["pre_calls"] - 1), P["read"])
            cut += s["post_cost"]
            moved += phase2.money(a["mean_go"] * s["post_calls"], P["read"]) + s["post_out"]
        v = a["cost_go"] - cut + moved
        adj.append((v, v / a["clarify"], cut - moved))
        w(
            f"  {a['id']}: from go {money(a['cost_go'])} -> {money(v)} (cut {money(cut)}, added in the main session {money(moved)}); "
            f"{v / a['clarify']:.2f}x its clarify"
        )
    w(
        f"  median {money(med([x for x, _, _ in adj]))}, {med([y for _, y, _ in adj]):.2f}x its clarify; "
        f"net saving against the trial as run {money(min(z for *_, z in adj))}-{money(max(z for *_, z in adj))}, median {money(med([z for *_, z in adj]))}"
    )
    w("")
    w(
        "== 5. What passes between a session and its subagents (1.x task sessions: kit, kotland, murmur control and trial)"
    )
    allsess = [a for k in S for a in S[k]]
    groups = defaultdict(list)
    for a in allsess:
        for s in a["subs"]:
            k = s["kind"].replace("(file)", "").replace("(pasted)", "")
            k = "work:lens" if k in ("work:model-facing", "work:person-facing") else k
            groups[k].append(s)
    w(
        "kind | launches | base ctx med | packet chars med | calls med | cost med | reads, chars med: method / issue / diff / code | reads carried $ med (all) | re-read of what the main session had read, chars med, carried $ med | returns: chars med, carried in main $ med | resumes, written tokens med, excess $ sum"
    )
    for k in ("plan", "work:base", "work:lens", "implementer", "other"):
        xs = groups.get(k, [])
        if not xs:
            continue
        rd = lambda c: med([s["reads"].get(c, (0, 0))[0] for s in xs])  # noqa: E731
        allres = [r for s in xs for r in s["resumes"]]
        w(
            f"{k} | {len(xs)} | {med([s['base_ctx'] for s in xs]) / 1000:.1f}K | {med([s['packet_chars'] for s in xs]):.0f} | "
            f"{med([s['calls'] for s in xs]):.0f} | {money(med([s['cost'] for s in xs]))} | "
            f"{rd('method'):.0f} / {rd('issue'):.0f} / {rd('diff'):.0f} / {rd('code'):.0f} | "
            f"{money(med([sum(v[1] for v in s['reads'].values()) for s in xs]))} | "
            f"{med([s['reread'][0] for s in xs]):.0f}, {money(med([s['reread'][1] for s in xs]))} | "
            f"{med([sum(s['returns']) for s in xs]):.0f}, {money(med([s.get('return_carried', 0) for s in xs]))} | "
            f"{len(allres)}, {med([r['write_tok'] for r in allres]) / 1000:.0f}K, {money(sum(r['excess'] for r in allres))}"
        )
    w("")
    w(
        "Base context by agent type (the system prompt, tool definitions and the packet), median K tokens:"
    )
    bt = defaultdict(list)
    for a in allsess:
        for s in a["subs"]:
            bt[s["type"]].append(s["base_ctx"] - s["packet_chars"] / 4)
    for k, v in sorted(bt.items()):
        w(f"  {k}: n={len(v)}, {med(v) / 1000:.1f}K without the packet")
    w(
        "What the harness loads before the packet, by agent type: tools (median), attachments' chars (median over launches that have one, and in how many)"
    )
    by_type = defaultdict(list)
    for a in allsess:
        for s in a["subs"]:
            by_type[s["type"]].append(s)
    for k, xs in sorted(by_type.items()):
        kinds = sorted({t for s in xs for t in s["attach"]})
        parts = []
        for t in kinds:
            v = [s["attach"][t] for s in xs if t in s["attach"]]
            parts.append(f"{t} {med(v):.0f} ({len(v)})")
        w(f"  {k}: tools {med([s['tools'] for s in xs]):.0f}; " + "; ".join(parts))
    w("Instruction files every launch carries (median chars, launches):")
    files = defaultdict(list)
    for a in allsess:
        for s in a["subs"]:
            for f, c in s["instr"].items():
                files[(a["repo"], f)].append(c)
    for (repo, f), v in sorted(files.items()):
        w(f"  {repo} {f}: {med(v):.0f}, {len(v)}")

    def carried_by(s, chars):
        # text in a subagent's base: written once, read by each later call, written
        # again at each resume past 5 minutes
        late = sum(1 for r in s["resumes"] if r["gap"] > 300)
        tok = chars / 4
        return phase2.money(tok, P["w5m"]) * (1 + late) + phase2.money(
            tok * (s["calls"] - 1 - late), P["read"]
        )

    w("What a session's subagents pay to carry it, median $ a task session:")
    for key in ("control", "trial", "kit", "kotland"):
        mcp = [
            sum(
                carried_by(s, s["attach"].get("mcp_instructions_delta", 0))
                for s in a["subs"]
                if s["type"] == "lifecycle:reviewer"
            )
            for a in S[key]
        ]
        mem = [
            sum(carried_by(s, s["instr"].get("MEMORY.md", 0)) for s in a["subs"]) for a in S[key]
        ]
        w(
            f"  {key}: the MCP servers' instructions in reviewers {money(med(mcp))}; MEMORY.md in every subagent {money(med(mem))}"
        )
    rv = [s for a in allsess for s in a["subs"] if s["type"] == "lifecycle:reviewer"]
    w(
        f"Reviewer launches that read AGENTS.md again, which their instructions already hold: {sum(1 for s in rv if s['agents_reread'])} of {len(rv)}"
    )
    w("")
    w(
        "Reads every launch makes of the same sources, per session (median over sessions with a work round):"
    )
    for key in ("control", "trial", "kit", "kotland"):
        per = []
        for a in S[key]:
            subs = [s for s in a["subs"] if s["kind"] != "other"]
            if not subs:
                continue
            per.append(
                (
                    sum(s["reads"].get("method", (0, 0))[0] for s in subs),
                    sum(s["reads"].get("method", (0, 0))[1] for s in subs),
                    sum(s["reads"].get("diff", (0, 0))[0] for s in subs),
                    sum(s["reads"].get("issue", (0, 0))[0] for s in subs),
                    sum(
                        s["reads"].get("issue", (0, 0))[1] + s["reads"].get("diff", (0, 0))[1]
                        for s in subs
                    ),
                    len(subs),
                )
            )
        if per:
            w(
                f"  {key}: subagents {med([p[5] for p in per]):.0f}; the method {med([p[0] for p in per]):.0f} chars, {money(med([p[1] for p in per]))}; "
                f"the diff {med([p[2] for p in per]):.0f} chars; the issue {med([p[3] for p in per]):.0f} chars; issue and diff carried {money(med([p[4] for p in per]))}"
            )
    w("")
    w("Resumes (a message sent to a subagent after it returned), by gap:")
    allres = [(s["kind"], r) for a in allsess for s in a["subs"] for r in s["resumes"]]
    for lo, hi in ((0, 300), (300, 3600), (3600, 10**9)):
        for who in ("implementer", "reviewers"):
            xs = [
                r
                for k, r in allres
                if lo <= r["gap"] < hi
                and ((k == "implementer") == (who == "implementer"))
                and k != "other"
            ]
            w(
                f"  {lo}-{hi if hi < 10**9 else 'inf'}s, {who}: {len(xs)}, written {sum(r['write_tok'] for r in xs) / 1000:.0f}K tokens, "
                f"excess {money(sum(r['excess'] for r in xs))}, context med {med([r['ctx'] for r in xs]) / 1000:.0f}K"
            )
    w(f"  sessions read: {len(allsess)}")
    w("")
    w("Gate runs from go, trial: main session and implementer, each session:")
    for a in T:
        w(f"  {a['id']}: main {a['gate_main']}, implementer {sum(s['gate'] for s in a['impl'])}")


if __name__ == "__main__":
    main()
