"""Phase 2: where a 1.x task's cost goes, and what could cost less.

Usage: python phase2.py <sessions.json> > phase2.txt

Selects the sessions Phase 0 selects (agg.is_task, agg.on_1x, started after
agg.MOVED) in the kit, murmur and kotland, finds each log under
~/.claude/projects by its session id, and prints aggregates only: no log text,
no folder names. Tokens for text are characters / 4, the economy review's rate.
"""

import glob
import json
import os
import re
import statistics as st
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agg  # noqa: E402
import econ  # noqa: E402

PROJECTS = econ.PROJECTS
P = econ.PRICE
REPOS = ("kit", "murmur", "kotland")

VIEW_RE = re.compile(r"gh\s+issue\s+view\b[^\n;&|]*")
EDIT_RE = re.compile(r"gh\s+issue\s+edit\b[^\n;&|]*--body-file[ =]+(\"[^\"]+\"|'[^']+'|\S+)")
BODYCREATE_RE = re.compile(r"gh\s+issue\s+create\b[^\n;&|]*--body-file")


def view_returns_body(seg):
    if "--web" in seg or "-w " in seg:
        return False
    m = re.search(r"--json[ =]+(\S+)", seg)
    if not m:
        return True  # plain view prints the body
    return "body" in m.group(1).split(",")


def result_chars(block):
    c = block.get("content")
    if isinstance(c, str):
        return len(c)
    return sum(len(b.get("text", "")) for b in c or [] if isinstance(b, dict))


def med(xs):
    return st.median(xs) if xs else 0


def money(tokens, rate):
    return tokens * rate / 1e6


def split_cost(u):
    cc = u.get("cache_creation") or {}
    w1h = cc.get("ephemeral_1h_input_tokens")
    w5m = cc.get("ephemeral_5m_input_tokens")
    if w1h is None and w5m is None:
        w5m, w1h = u.get("cache_creation_input_tokens", 0), 0
    return {
        "in": money(u.get("input_tokens", 0), P["in"]),
        "out": money(u.get("output_tokens", 0), P["out"]),
        "w5m": money(w5m or 0, P["w5m"]),
        "w1h": money(w1h or 0, P["w1h"]),
        "read": money(u.get("cache_read_input_tokens", 0), P["read"]),
        "w5m_tok": w5m or 0,
        "w1h_tok": w1h or 0,
    }


def find_log(session):
    hits = glob.glob(os.path.join(PROJECTS, "*", session + ".jsonl"))
    return hits[0] if len(hits) == 1 else None


def main_session(path):
    msgs, records = econ.read_log(path)
    ordered = sorted(msgs.values(), key=lambda m: m["t"])
    # tool_use id -> index of its message; tool_result chars by id
    use_at, uses = {}, []
    for i, m in enumerate(ordered):
        for b in m["content"]:
            if b.get("type") == "tool_use" and b.get("id") not in use_at:
                use_at[b["id"]] = i
                uses.append((i, b))
    res_chars, res_err = {}, {}
    compacts = []
    for r in records:
        if r.get("type") == "system" and r.get("subtype") == "compact_boundary":
            cm = r.get("compactMetadata") or {}
            compacts.append((econ.ts(r), cm.get("preTokens"), cm.get("trigger")))
        if r.get("type") == "user":
            c = r.get("message", {}).get("content")
            if isinstance(c, list):
                for b in c:
                    if b.get("type") == "tool_result":
                        res_chars[b.get("tool_use_id")] = result_chars(b)
                        res_err[b.get("tool_use_id")] = bool(b.get("is_error"))
    # later calls a tool's output is carried by: until the next compaction or the end
    ctimes = sorted(t for t, _, _ in compacts if t)

    def later_calls(i):
        t = ordered[i]["t"]
        nxt = next((c for c in ctimes if c > t), None)
        return sum(1 for m in ordered[i + 1 :] if nxt is None or m["t"] < nxt)

    return msgs, records, ordered, uses, res_chars, res_err, compacts, later_calls


def carried_cost(tokens, n_later):
    # written once to the 1-hour cache, then read by each later call
    return money(tokens, P["w1h"]) + money(tokens * n_later, P["read"])


def subagent_rows(path):
    folder = os.path.join(os.path.splitext(path)[0], "subagents")
    out = []
    for p in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
        meta = {}
        mp = p[:-6] + ".meta.json"
        if os.path.exists(mp):
            with open(mp, encoding="utf-8") as f:
                meta = json.load(f)
        msgs, records = econ.read_log(p)
        if not msgs:
            continue
        first_user = next((r for r in records if r.get("type") == "user"), None)
        first_text = "\n".join(econ.texts(first_user)) if first_user else ""
        ordered = sorted(msgs.values(), key=lambda m: m["t"])
        # a second pass: a user record with text, not a tool result, after the first reply
        t0 = ordered[0]["t"]
        resumes = []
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
                resumes.append(t)
        second = None
        if resumes:
            tr = min(resumes)
            before = [m for m in ordered if m["t"] < tr]
            after = [m for m in ordered if m["t"] >= tr]
            if before and after:
                u = after[0]["usage"]
                sc = split_cost(u)
                gap = (after[0]["t"] - before[-1]["t"]).total_seconds()
                wtok = sc["w5m_tok"] + sc["w1h_tok"]
                second = {
                    "gap_s": gap,
                    "write_tok": wtok,
                    "read_tok": u.get("cache_read_input_tokens", 0),
                    "excess": sc["w5m"] + sc["w1h"] - money(wtok, P["read"]),
                    "cost": sum(econ.cost(m["usage"]) for m in after),
                    "calls": len(after),
                }
        last_text = "\n".join(
            b.get("text", "")
            for m in ordered[-3:]
            for b in m["content"]
            if b.get("type") == "text"
        )
        # 1.x reviewers return by the SubagentHandback tool, not as text
        handbacks = [
            (b.get("input") or {}).get("message", "")
            for m in ordered
            for b in m["content"]
            if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"
        ]
        req_first = econ.required_count(handbacks[0]) if handbacks else None
        req_last = econ.required_count(handbacks[-1]) if handbacks else None
        tot = defaultdict(float)
        for m in ordered:
            for k, v in split_cost(m["usage"]).items():
                tot[k] += v
        kind = econ.subagent_kind(first_text.lstrip())
        if kind == "other" and meta.get("agentType") == "lifecycle:reviewer":
            d = meta.get("description", "").lower()
            lens = next((x for x in ("person-facing", "model-facing") if x in d), "base")
            kind = ("plan" if "plan" in d else "work:" + lens) + "(file)"
        out.append(
            {
                "kind": kind,
                "req_first": req_first,
                "req_last": req_last,
                "handbacks": len(handbacks),
                "type": meta.get("agentType", "?"),
                "desc": meta.get("description", ""),
                "first": first_text[:400],
                "cost": sum(econ.cost(m["usage"]) for m in ordered),
                "calls": len(ordered),
                "base_ctx": econ.context_of(ordered[0]["usage"]),
                "effort": next((m["effort"] for m in ordered if m["effort"]), None),
                "required": econ.required_count(last_text),
                "econ_kind": econ.subagent_kind(first_text.lstrip()),
                "second": second,
                "split": dict(tot),
                "start": ordered[0]["t"],
                "tool_use_id": meta.get("toolUseId"),
            }
        )
    return out


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        rows = json.load(f)
    sel = [
        r
        for r in rows
        if r["repo"] in REPOS
        and r["start"] > agg.MOVED[r["repo"]]
        and agg.is_task(r)
        and agg.on_1x(r)
    ]
    per = defaultdict(list)
    for r in sel:
        path = find_log(r["session"])
        if not path:
            print(f"missing log {r['session'][:8]}")
            continue
        per[r["repo"]].append((r, path))

    sub_all = []  # (repo, subagent row)
    sess = []  # per-session aggregates
    other_desc = []
    fallback_why = []
    for repo in REPOS:
        for r, path in per[repo]:
            msgs, records, ordered, uses, res_chars, res_err, compacts, later = main_session(
                path
            )
            a = {"repo": repo, "id": r["session"][:8], "cost": r["cost"]}
            # --- #123: whole-body writes and reads
            writes, reads, creates = [], [], 0
            write_paths = {}  # basename -> (route, chars, msg index)
            for i, b in uses:
                inp = b.get("input") or {}
                name = b.get("name")
                if name in ("Write",) and inp.get("file_path"):
                    write_paths[os.path.basename(inp["file_path"])] = (
                        "Write",
                        len(inp.get("content", "")),
                        i,
                    )
                elif name == "Edit" and inp.get("file_path"):
                    write_paths[os.path.basename(inp["file_path"])] = (
                        "Edit",
                        len(inp.get("new_string", "")),
                        i,
                    )
                if name not in ("Bash", "PowerShell"):
                    continue
                cmd = inp.get("command", "")
                creates += len(BODYCREATE_RE.findall(cmd))
                for m in EDIT_RE.finditer(cmd):
                    target = os.path.basename(m.group(1).strip("\"'"))
                    route, chars, wi = write_paths.get(target, ("script", None, i))
                    if "<<" in cmd and target in cmd.split("gh issue edit")[0]:
                        pre = cmd.split("gh issue edit")[0]
                        patch = re.search(r"python|\.replace\(|re\.sub|\bsed\b|\bawk\b", pre)
                        route = "heredoc patch" if patch else "heredoc text"
                        chars, wi = len(pre), i
                    writes.append(
                        {
                            "route": route,
                            "chars": chars,
                            "out_tok": ordered[wi]["usage"].get("output_tokens", 0),
                            "carried": carried_cost(chars / 4, later(wi)) if chars else 0.0,
                            "later": later(wi),
                        }
                    )
                body_views = [s for s in VIEW_RE.findall(cmd) if view_returns_body(s)]
                if body_views:
                    ch = res_chars.get(b.get("id"), 0)
                    redirected = ch < 200
                    tail = cmd[cmd.find(body_views[0]) + len(body_views[0]) :][:3]
                    piped = tail.lstrip().startswith("|")
                    reads.append(
                        {
                            "chars": ch,
                            "redirected": redirected,
                            "piped": piped,
                            "carried": carried_cost(ch / 4, later(i)),
                            "later": later(i),
                        }
                    )
            a["writes"], a["reads"], a["creates"] = writes, reads, creates
            # calls that exist for the issue body: a call holding a body read or write
            issue_calls = set()
            for i, b in uses:
                cmd = (b.get("input") or {}).get("command", "")
                if b.get("name") in ("Bash", "PowerShell") and (
                    EDIT_RE.search(cmd) or any(view_returns_body(s) for s in VIEW_RE.findall(cmd))
                ):
                    issue_calls.add(i)
            # the call after each one reads the whole context again
            a["issue_calls"] = len(issue_calls)
            a["issue_calls_read"] = sum(
                money(econ.context_of(ordered[i + 1]["usage"]), P["read"])
                for i in issue_calls
                if i + 1 < len(ordered)
            )
            # phases, as econ.session_row opens them
            skills, humans = [], []
            for r2 in records:
                t2 = econ.ts(r2)
                if not t2:
                    continue
                if r2.get("type") == "assistant":
                    for b in r2.get("message", {}).get("content") or []:
                        if b.get("type") == "tool_use" and b.get("name") == "Skill":
                            s2 = econ.skill_name((b.get("input") or {}).get("skill", ""))
                            if s2.startswith("lifecycle:"):
                                skills.append((t2, s2))
                elif r2.get("type") == "user":
                    for x in econ.texts(r2):
                        for s2 in map(econ.skill_name, econ.SKILL_RE.findall(x)):
                            if s2.startswith("lifecycle:"):
                                skills.append((t2, s2))
                    if econ.is_human(r2):
                        humans.append(t2)
            skills.sort()
            humans.sort()
            bounds = []
            for t2, s2 in skills:
                ph = econ.PHASE_OF_SKILL.get(s2)
                if ph and not any(bb[1] == ph for bb in bounds):
                    bounds.append((t2, ph))
                    nxt = {"clarify": "implement", "review": "answers"}.get(ph)
                    if nxt:
                        h = next((h for h in humans if h > t2), None)
                        if h:
                            bounds.append((h, nxt))
            bounds.sort()
            phases = defaultdict(lambda: [0, 0.0, 0.0])  # calls, sum ctx, read $
            for m in ordered:
                cur = "before"
                for bt, ph in bounds:
                    if bt <= m["t"]:
                        cur = ph
                phases[cur][0] += 1
                phases[cur][1] += econ.context_of(m["usage"])
                phases[cur][2] += money(m["usage"].get("cache_read_input_tokens", 0), P["read"])
            a["phases"] = {k: tuple(v) for k, v in phases.items()}
            # --- context
            ctx = [econ.context_of(m["usage"]) for m in ordered]
            tot = defaultdict(float)
            for m in ordered:
                for k, v in split_cost(m["usage"]).items():
                    tot[k] += v
            main_cost = sum(v for k, v in tot.items() if not k.endswith("_tok"))
            a.update(
                base=ctx[0],
                peak=max(ctx),
                mean=st.mean(ctx),
                calls=len(ordered),
                main=main_cost,
                split=dict(tot),
                compacts=[(p, tr) for _, p, tr in compacts],
            )
            # calls whose only tool use is the app's plan pane or wrap-up
            pane = 0
            pane_cost = 0.0
            for m in ordered:
                names = [b.get("name") for b in m["content"] if b.get("type") == "tool_use"]
                texts = [b for b in m["content"] if b.get("type") == "text" and b.get("text", "").strip()]
                if names and all(n.startswith("mcp__ccd_turn__") for n in names) and not texts:
                    pane += 1
            # the call after a pane-only call exists only because of it
            for j, m in enumerate(ordered[:-1]):
                names = [b.get("name") for b in m["content"] if b.get("type") == "tool_use"]
                if names and all(n.startswith("mcp__ccd_turn__") for n in names):
                    pane_cost += money(econ.context_of(ordered[j + 1]["usage"]), P["read"])
            a["pane_calls"], a["pane_cost"] = pane, pane_cost
            # tool output carried, by category
            cat = defaultdict(lambda: [0, 0.0])
            for i, b in uses:
                ch = res_chars.get(b.get("id"), 0)
                name = b.get("name", "")
                cmd = (b.get("input") or {}).get("command", "") if name in ("Bash", "PowerShell") else ""
                if name in ("Bash", "PowerShell"):
                    if VIEW_RE.search(cmd):
                        k = "gh issue view"
                    elif re.search(r"pytest|gradle|npm (run )?test|cargo test|ruff|lifecycle (gate|ci)|vitest|tsc\b", cmd):
                        k = "gate/test runs"
                    elif re.search(r"git (diff|show|log)", cmd):
                        k = "git diff/show/log"
                    elif re.search(r"\b(cat|head|tail|sed -n|grep|rg|find|ls)\b", cmd):
                        k = "shell reads"
                    else:
                        k = "other shell"
                elif name == "Read":
                    k = "Read"
                elif name in ("Grep", "Glob"):
                    k = "Grep/Glob"
                elif name == "Agent":
                    k = "Agent returns"
                elif name == "Skill":
                    k = "Skill"
                elif name.startswith("mcp__Claude_Browser"):
                    k = "browser"
                else:
                    k = "other tools"
                cat[k][0] += ch
                cat[k][1] += carried_cost(ch / 4, later(i))
            a["carried"] = {k: tuple(v) for k, v in cat.items()}
            # --- cache paid twice: main session
            ctimes = sorted(t for t, _, _ in [(c[0], 0, 0) for c in compacts] if t)
            gaps = []
            for j in range(1, len(ordered)):
                m, pm = ordered[j], ordered[j - 1]
                if any(pm["t"] <= c <= m["t"] for c in ctimes):
                    continue
                gap = (m["t"] - pm["t"]).total_seconds()
                sc = split_cost(m["usage"])
                wtok = sc["w5m_tok"] + sc["w1h_tok"]
                gaps.append(
                    {
                        "gap": gap,
                        "wtok": wtok,
                        "rtok": m["usage"].get("cache_read_input_tokens", 0),
                        "ctx": econ.context_of(m["usage"]),
                        "excess": sc["w5m"] + sc["w1h"] - money(wtok, P["read"]),
                    }
                )
            a["gaps"] = gaps
            # --- subagents
            subs = subagent_rows(path)
            agent_calls = {b.get("id"): (i, b) for i, b in uses if b.get("name") == "Agent"}
            for s in subs:
                s["repo"] = repo
                sub_all.append(s)
                if s["kind"] == "other":
                    other_desc.append((repo, s["type"], s["desc"], s["first"][:160], s["cost"]))
                if "(pasted)" in s["kind"] or (s["kind"] != "other" and s["type"] != "lifecycle:reviewer"):
                    # why: an earlier reviewer launch in the same session that errored
                    errs = []
                    for tid, (i, b) in agent_calls.items():
                        inp = b.get("input") or {}
                        if inp.get("subagent_type") == "lifecycle:reviewer" and res_err.get(tid):
                            errs.append(tid)
                    tried = sum(
                        1
                        for _, b in agent_calls.values()
                        if (b.get("input") or {}).get("subagent_type") == "lifecycle:reviewer"
                    )
                    fallback_why.append((repo, a["id"], s["kind"], s["type"], tried, len(errs)))
            a["subs"] = subs
            sess.append(a)

    out = []
    w = out.append

    def by_repo(f):
        return {repo: [x for x in sess if x["repo"] == repo] for repo in REPOS} | {"all": sess}

    # ===== 1. #123
    w("== 1. #123's measure: whole-body issue writes and reads a task session (1.x task sessions)")
    w("repo | n | writes/session med (max) | routes | body chars written med | out tok of the writing call med | reads/session med (max) | redirected reads | body chars read med (max) | creates/session")
    for repo, xs in by_repo(None).items():
        wn = [len(x["writes"]) for x in xs]
        rn = [len([r for r in x["reads"] if not r["redirected"]]) for x in xs]
        routes = Counter(wr["route"] for x in xs for wr in x["writes"])
        wch = [wr["chars"] for x in xs for wr in x["writes"] if wr["chars"]]
        wout = [wr["out_tok"] for x in xs for wr in x["writes"]]
        rch = [r["chars"] for x in xs for r in x["reads"] if not r["redirected"]]
        red = sum(1 for x in xs for r in x["reads"] if r["redirected"])
        piped = sum(1 for x in xs for r in x["reads"] if r["piped"] and not r["redirected"])
        big = [r["chars"] for x in xs for r in x["reads"] if r["chars"] >= 4000]
        w(
            f"{repo} | {len(xs)} | {med(wn)} ({max(wn)}) | {dict(routes)} | {med(wch):.0f} | {med(wout):.0f} | "
            f"{med(rn)} ({max(rn)}) | {red} | {med(rch):.0f} ({max(rch) if rch else 0}) | {med([x['creates'] for x in xs])}"
        )
        w(
            f"  {repo}: reads into context piped through a filter {piped}; reads of >=4000 chars {len(big)}, "
            f"/session {len(big) / len(xs):.1f}, their chars med {med(big):.0f}; "
            f"text-heredoc chars med {med([wr['chars'] for x in xs for wr in x['writes'] if wr['route'] == 'heredoc text']):.0f}"
        )
    w("")
    w("What they cost a session (median; carried = chars/4 tokens written once to the 1-hour cache, then read by every later call until compaction or the end):")
    w("repo | write output $ (all output tokens of the writing calls) | writes carried $ | reads carried $ | sum $ | sum as share of session cost (med) | later calls a read is carried med")
    for repo, xs in by_repo(None).items():
        wo = [sum(money(wr["out_tok"], P["out"]) for wr in x["writes"]) for x in xs]
        wc = [sum(wr["carried"] for wr in x["writes"]) for x in xs]
        rc = [sum(r["carried"] for r in x["reads"] if not r["redirected"]) for x in xs]
        s = [a + b + c for a, b, c in zip(wo, wc, rc)]
        share = [v / x["cost"] for v, x in zip(s, xs)]
        lat = [r["later"] for x in xs for r in x["reads"] if not r["redirected"]]
        w(
            f"{repo} | {med(wo):.2f} | {med(wc):.2f} | {med(rc):.2f} | {med(s):.2f} | {med(share):.1%} | {med(lat):.0f}"
        )
    w("")
    w("Calls holding a body read or write, and the cache read of the call after each (the context read again because of it):")
    for repo, xs in by_repo(None).items():
        w(
            f"{repo} | calls med {med([x['issue_calls'] for x in xs]):.0f} | next-call reads $ med {med([x['issue_calls_read'] for x in xs]):.2f} | "
            f"as share of session med {med([x['issue_calls_read'] / x['cost'] for x in xs]):.1%}"
        )
    w("")
    # ===== 2. context
    w("== 2. The main session's context (1.x task sessions, medians)")
    w("repo | n | base ctx | peak ctx | mean ctx | calls | main $ | cache reads $ | reads share of main | reads share of session | output share of main | 1h writes share of main | sessions compacted | compactions | preTokens range")
    for repo, xs in by_repo(None).items():
        rs = [x["split"]["read"] / x["main"] for x in xs]
        rss = [x["split"]["read"] / x["cost"] for x in xs]
        os_ = [x["split"]["out"] / x["main"] for x in xs]
        ws = [(x["split"]["w1h"] + x["split"]["w5m"]) / x["main"] for x in xs]
        comp = [c for x in xs for c in x["compacts"]]
        pre = [p for p, _ in comp if p]
        w(
            f"{repo} | {len(xs)} | {med([x['base'] for x in xs]):.0f} | {med([x['peak'] for x in xs]):.0f} | "
            f"{med([x['mean'] for x in xs]):.0f} | {med([x['calls'] for x in xs]):.0f} | {med([x['main'] for x in xs]):.2f} | "
            f"{med([x['split']['read'] for x in xs]):.2f} | {med(rs):.0%} | {med(rss):.0%} | {med(os_):.0%} | {med(ws):.0%} | "
            f"{sum(1 for x in xs if x['compacts'])} | {len(comp)} | {min(pre) if pre else '-'}-{max(pre) if pre else '-'} | triggers {dict(Counter(t for _, t in comp))}"
        )
    w("")
    w("By phase (medians over sessions that had the phase): main calls, mean context, cache reads $")
    w("repo | phase | sessions | calls med | mean ctx med | cache reads $ med")
    for repo, xs in by_repo(None).items():
        for ph in ("before", "clarify", "implement", "review", "answers", "complete"):
            ys = [x["phases"][ph] for x in xs if ph in x["phases"]]
            if not ys:
                continue
            w(
                f"{repo} | {ph} | {len(ys)} | {med([y[0] for y in ys]):.0f} | {med([y[1] / y[0] for y in ys]):.0f} | {med([y[2] for y in ys]):.2f}"
            )
    w("")
    w("Tool output carried in the main context, by source (sum over sessions; carried $ as above):")
    w("repo | source | chars med/session | carried $ med/session")
    for repo, xs in by_repo(None).items():
        keys = sorted({k for x in xs for k in x["carried"]})
        tot_c = sorted(
            keys, key=lambda k: -sum(x["carried"].get(k, (0, 0))[1] for x in xs)
        )
        for k in tot_c[:6]:
            ch = [x["carried"].get(k, (0, 0))[0] for x in xs]
            cc = [x["carried"].get(k, (0, 0))[1] for x in xs]
            w(f"{repo} | {k} | {med(ch):.0f} | {med(cc):.2f}")
    w("")
    w("The app's plan pane (mcp__ccd_turn__*): calls that held only it, and the reads of the call each one adds:")
    for repo, xs in by_repo(None).items():
        w(
            f"{repo} | pane-only calls med {med([x['pane_calls'] for x in xs]):.0f} | the next call's cache read $ med {med([x['pane_cost'] for x in xs]):.2f}"
        )
    w("")
    # ===== 3. cache paid twice
    w("== 3. Cache paid twice")
    w("Main session: calls after an idle gap (not after a compaction), by gap; a rewrite is a call writing >50% of its context")
    w("repo | gap | calls | rewrites | rewrite tokens med | excess $ total (write - what a read would cost) | excess $ med/session | sessions with one")
    for repo, xs in by_repo(None).items():
        for lo, hi, label in ((0, 300, "<=5m"), (300, 3600, "5-60m"), (3600, 1e9, ">60m")):
            g = [(x["id"], y) for x in xs for y in x["gaps"] if lo < y["gap"] <= hi]
            rw = [(i, y) for i, y in g if y["wtok"] > 0.5 * y["ctx"]]
            per_s = defaultdict(float)
            for i, y in rw:
                per_s[i] += y["excess"]
            vals = [per_s.get(x["id"], 0.0) for x in xs]
            w(
                f"{repo} | {label} | {len(g)} | {len(rw)} | {med([y['wtok'] for _, y in rw]):.0f} | "
                f"{sum(y['excess'] for _, y in rw):.2f} | {med(vals):.2f} | {len(per_s)}"
            )
    w("")
    w("Cache lifetime written, main session and subagents (tokens):")
    for repo, xs in by_repo(None).items():
        m1 = sum(x["split"]["w1h_tok"] for x in xs)
        m5 = sum(x["split"]["w5m_tok"] for x in xs)
        s1 = sum(s["split"].get("w1h_tok", 0) for x in xs for s in x["subs"])
        s5 = sum(s["split"].get("w5m_tok", 0) for x in xs for s in x["subs"])
        w(f"{repo} | main 1h {m1:.0f} 5m {m5:.0f} | subagents 1h {s1:.0f} 5m {s5:.0f}")
    w("")
    w("Reviewers' second passes: the first call after the resume")
    w("repo | second passes | gap med s (range) | past 5 min | rewrite tokens med | excess $ each med | excess $ total | second pass cost $ med")
    for repo, xs in by_repo(None).items():
        sp = [s["second"] for x in xs for s in x["subs"] if s["second"] and s["kind"] != "other"]
        w(f"  {repo}: required in second returns {[s['req_last'] for x in xs for s in x['subs'] if s['second'] and s['kind'] != 'other']}")
        gaps = [y["gap_s"] for y in sp]
        w(
            f"{repo} | {len(sp)} | {med(gaps):.0f} ({min(gaps) if gaps else 0:.0f}-{max(gaps) if gaps else 0:.0f}) | "
            f"{sum(1 for g in gaps if g > 300)} | {med([y['write_tok'] for y in sp]):.0f} | {med([y['excess'] for y in sp]):.2f} | "
            f"{sum(y['excess'] for y in sp):.2f} | {med([y['cost'] for y in sp]):.2f}"
        )
    w("")
    # ===== 4. launches by kind
    w("== 4. Reviewer launches by kind (1.x task sessions)")
    w("repo | kind | launches | /session | cost $ med | cost $ mean | calls med | base ctx med | Required/launch (n with a line) | none | effort | agent type")
    for repo in REPOS + ("all",):
        ss = [s for s in sub_all if repo == "all" or s["repo"] == repo]
        nsess = len([x for x in sess if repo == "all" or x["repo"] == repo])
        for kind in sorted({s["kind"] for s in ss}):
            k = [s for s in ss if s["kind"] == kind]
            req = [s["req_first"] for s in k if s["req_first"] is not None]
            w(
                f"{repo} | {kind} | {len(k)} | {len(k) / nsess:.2f} | {med([s['cost'] for s in k]):.2f} | {st.mean([s['cost'] for s in k]):.2f} | "
                f"{med([s['calls'] for s in k]):.0f} | {med([s['base_ctx'] for s in k]):.0f} | "
                f"{(sum(req) / len(req)) if req else 0:.2f} ({len(req)}) | {sum(1 for x in req if x == 0)} | "
                f"{dict(Counter(s['effort'] for s in k))} | {dict(Counter(s['type'] for s in k))}"
            )
    w("")
    w("Reviewer output vs reads in a reviewer's cost (all reviewer kinds, sums):")
    for repo in REPOS:
        ss = [s for s in sub_all if s["repo"] == repo and s["kind"] != "other"]
        tot = defaultdict(float)
        for s in ss:
            for k2, v in s["split"].items():
                if not k2.endswith("_tok"):
                    tot[k2] += v
        T = sum(tot.values()) or 1
        w(f"{repo} | " + ", ".join(f"{k2} {v / T:.0%}" for k2, v in sorted(tot.items())))
    w("")
    w("Fallback launches (a reviewer packet in a non-reviewer agent):")
    w("repo | session | kind | agent type | lifecycle:reviewer launches tried in the session | of them errored")
    for f in fallback_why:
        w(" | ".join(str(x) for x in f))
    if not fallback_why:
        w("none")
    w("")
    w("What econ.py's rows miss on 1.x (sessions.json against this script):")
    w(f"sessions with any Required count in sessions.json: {sum(1 for r in sel if r['required'])} of {len(sel)}")
    w(
        f"reviewer launches returning by SubagentHandback: {sum(1 for s in sub_all if s['handbacks'] and s['kind'] != 'other')} "
        f"of {sum(1 for s in sub_all if s['kind'] != 'other')}"
    )
    mis = [s for s in sub_all if s["econ_kind"] == "other" and s["kind"] != "other"]
    for repo in REPOS:
        ms = [s for s in mis if s["repo"] == repo]
        w(f"{repo}: reviewer launches econ.py counts as other (packet in a file): {len(ms)}, ${sum(s['cost'] for s in ms):.2f}")
    w("")
    # ===== 5. other subagents
    w("== 5. Other subagents (kind other)")
    cls = Counter()
    cost_by = defaultdict(float)
    def category(typ, desc):
        d = desc.lower()
        if typ == "web-fetch":
            return "a doc page fetched"
        if "count findings" in d:
            return "review records counted"
        if "repeat tests" in d:
            return "repeat tests searched"
        if any(x in d for x in ("study", "mine", "classify", "analyze")):
            return "another repository's history or logs studied"
        return "other"

    sess_with = defaultdict(set)
    for repo, typ, desc, first, c in other_desc:
        k = (repo, typ, category(typ, desc))
        cls[k] += 1
        cost_by[k] += c
    w("repo | agent type | what (by its description) | launches | cost $ sum | cost $ mean")
    for k in sorted(cls):
        w(f"{k[0]} | {k[1]} | {k[2]} | {cls[k]} | {cost_by[k]:.2f} | {cost_by[k] / cls[k]:.2f}")
    for repo in REPOS:
        xs = [x for x in sess if x["repo"] == repo]
        n = sum(1 for x in xs if any(s["kind"] == "other" for s in x["subs"]))
        w(f"{repo}: sessions with an other subagent {n} of {len(xs)}")
    w("")
    # ===== 6. effort
    w("== 6. Effort on 1.x task sessions")
    for repo in REPOS:
        xs = [r for r, _ in per[repo]]
        w(f"{repo} | main session effort {dict(Counter(tuple(r['effort']) for r in xs))}")
    w("")
    # ===== per-session share of cost
    w("== 7. Where a 1.x task's cost goes (medians of per-session shares)")
    w("repo | main cache reads | main output | main cache writes | main input | reviewers | other agents | median session $")
    for repo, xs in by_repo(None).items():
        def share(f):
            return med([f(x) / x["cost"] for x in xs])

        rev = lambda x: sum(s["cost"] for s in x["subs"] if s["kind"] != "other")  # noqa: E731
        oth = lambda x: sum(s["cost"] for s in x["subs"] if s["kind"] == "other")  # noqa: E731
        w(
            f"{repo} | {share(lambda x: x['split']['read']):.0%} | {share(lambda x: x['split']['out']):.0%} | "
            f"{share(lambda x: x['split']['w1h'] + x['split']['w5m']):.0%} | {share(lambda x: x['split']['in']):.0%} | "
            f"{share(rev):.0%} | {share(oth):.0%} | {med([x['cost'] for x in xs]):.2f}"
        )
    print("\n".join(out))
    # the classification aid goes to stderr only, never into the output file
    for repo, typ, desc, first, c in other_desc:
        print(f"OTHER {repo} {typ} ${c:.2f} :: {desc} :: {first[:120]!r}", file=sys.stderr)


if __name__ == "__main__":
    main()
