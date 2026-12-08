"""Phase 1: a task's cost on 1.x against the rebuilt baseline, per repository.

Usage: python phase1.py <repos.json> sessions.json > phase1.txt

Selects sessions by agg.py's definitions (is_task, on_1x, MOVED), so Phase 0 and
Phase 1 read the same sessions, then re-reads only those sessions' logs, by econ.py's
reader, for what sessions.json does not hold: the cost split by what is paid for
(input, output, cache writes, cache reads) for the main session, the reviewers and the
other subagents, and each reviewer launch's cost and `Required:` count, read from the
return's first SubagentHandback message (econ.py reads only text blocks, so its `required`
is empty). Prints aggregates only: no log text, no paths; a session by the first eight
characters of its id, as phase0.txt.

Baselines, as Phase 0 rebuilt them: the kit and kotland, task sessions that ended on
or after 2026-11-23 and started before 2026-12-02; murmur, every task session before
2026-12-02 (logs from 2026-11-17), whole and by effort. 1.x: task sessions on 1.x that
started after the repository's move landed.
"""

import glob
import json
import os
import random
import re
import statistics as st
import sys
from datetime import UTC, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agg import MOVED, RECORDED, is_task, on_1x  # noqa: E402
from econ import (  # noqa: E402
    PHASE_OF_SKILL,
    PRICE,
    PROJECTS,
    SKILL_RE,
    is_human,
    skill_name,
    read_log,
    required_count,
    subagent_kind,
    texts,
    ts,
)

PHASES = ("before", "clarify", "implement", "review", "answers", "complete", "release", "upgrade")
COMPONENTS = ("input", "output", "cache_write", "cache_read")
GROUPS = ("plan", "work:base", "work:model-facing", "work:person-facing", "claim")


def components(u):
    """econ.cost, split by what is paid for, in dollars."""
    cc = u.get("cache_creation") or {}
    w1h, w5m = cc.get("ephemeral_1h_input_tokens"), cc.get("ephemeral_5m_input_tokens")
    if w1h is None and w5m is None:
        w5m, w1h = u.get("cache_creation_input_tokens", 0), 0
    return {
        "input": u.get("input_tokens", 0) * PRICE["in"] / 1e6,
        "output": u.get("output_tokens", 0) * PRICE["out"] / 1e6,
        "cache_write": ((w5m or 0) * PRICE["w5m"] + (w1h or 0) * PRICE["w1h"]) / 1e6,
        "cache_read": u.get("cache_read_input_tokens", 0) * PRICE["read"] / 1e6,
    }


def add(a, b):
    for k, v in b.items():
        a[k] = a.get(k, 0.0) + v
    return a


def group_of(kind):
    return kind.replace("(pasted)", "").replace("(file)", "")


def kind_of(first_text, meta):
    """econ.py's subagent_kind, and, as phase2.py, a launch it calls "other" whose agent
    type is `lifecycle:reviewer` (its packet in a file) by its description."""
    kind = subagent_kind(first_text.lstrip())
    if kind == "other" and meta.get("agentType") == "lifecycle:reviewer":
        d = meta.get("description", "").lower()
        lens = next((x for x in ("person-facing", "model-facing") if x in d), "base")
        kind = ("plan" if "plan" in d else "work:" + lens) + "(file)"
    return kind


def phase_bounds(records):
    """econ.py's session_row phase boundaries, rebuilt to attribute each launch."""
    events = sorted(((ts(r), r) for r in records if ts(r)), key=lambda e: e[0])
    skills, humans = [], []
    for t, r in events:
        if r.get("type") == "assistant":
            for b in r.get("message", {}).get("content") or []:
                if b.get("type") == "tool_use" and b.get("name") == "Skill":
                    s = skill_name((b.get("input") or {}).get("skill", ""))
                    if s.startswith("lifecycle:"):
                        skills.append((t, s))
        elif r.get("type") == "user":
            for x in texts(r):
                for s in map(skill_name, SKILL_RE.findall(x)):
                    if s.startswith("lifecycle:"):
                        skills.append((t, s))
            if is_human(r):
                humans.append(t)
    bounds = []
    for t, s in skills:
        ph = PHASE_OF_SKILL.get(s)
        if ph and not any(b[1] == ph for b in bounds):
            bounds.append((t, ph))
            nxt = {"clarify": "implement", "review": "answers"}.get(ph)
            if nxt:
                h = next((h for h in humans if h > t), None)
                if h:
                    bounds.append((h, nxt))
    return sorted(bounds)


def phase_at(bounds, t):
    cur = "before"
    for bt, ph in bounds:
        if bt <= t:
            cur = ph
    return cur


SEVERITY_ROW = re.compile(r"^\|[^|]*\|[^|]*\|\s*\**\s*(Real bug|Drift)\b(?!-)", re.I)


def return_text(smsgs, ordered):
    """The reviewer's first return: its first SubagentHandback message (a reviewer resumed
    for a second pass hands back again), else its last text, as econ.py."""
    hb = [
        (b.get("input") or {}).get("message", "")
        for m in ordered
        for b in m["content"]
        if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"
    ]
    if hb:
        return hb[0]
    return "\n".join(
        b.get("text", "") for m in ordered[-3:] for b in m["content"] if b.get("type") == "text"
    )


def required_of(text):
    """The `Required:` line; else, as the economy review's § Method, the Real bug and
    Drift rows of an older return's `| id | location | severity |` table."""
    n = required_count(text)
    if n is not None:
        return n, "line"
    if re.search(r"^\|\s*id\s*\|\s*location\s*\|\s*severity\s*\|", text, re.M | re.I):
        return sum(1 for x in text.splitlines() if SEVERITY_ROW.match(x)), "rows"
    return None, None


def read_session(path):
    """Components of the main session and of each subagent, with each launch's kind."""
    msgs, main_records = read_log(path)
    main = {}
    for m in msgs.values():
        add(main, components(m["usage"]))
    launches = []
    bounds = phase_bounds(main_records)
    folder = os.path.join(os.path.splitext(path)[0], "subagents")
    for p in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
        meta = {}
        if os.path.exists(p[:-6] + ".meta.json"):
            with open(p[:-6] + ".meta.json", encoding="utf-8") as f:
                meta = json.load(f)
        smsgs, records = read_log(p)
        first_user = next((r for r in records if r.get("type") == "user"), None)
        first_text = "\n".join(texts(first_user)) if first_user else ""
        times = [t for t in (ts(r) for r in records) if t]
        if not times:
            continue
        comp = {}
        for m in smsgs.values():
            add(comp, components(m["usage"]))
        ordered = sorted(smsgs.values(), key=lambda m: m["t"] or min(times))
        kind = kind_of(first_text, meta)
        req, how = required_of(return_text(smsgs, ordered))
        launches.append(
            {
                "kind": kind,
                "phase": phase_at(bounds, min(times)),
                "pasted": "(pasted)" in kind,
                "file": "(file)" in kind,
                "comp": comp,
                "cost": sum(comp.values()),
                "calls": len(smsgs),
                "effort": next((m["effort"] for m in smsgs.values() if m["effort"]), None),
                "required": req,
                "how": how,
            }
        )
    return main, launches, machine_capped(main_records)


def machine_capped(records):
    """econ.py's machine minutes, and the same with each gap capped (10, 30 min)."""
    events = sorted(t for t in (ts(r) for r in records) if t)
    human = {ts(r) for r in records if is_human(r)}
    out = {}
    for cap in (None, 30, 10):
        total, prev = 0.0, None
        for t in events:
            if prev is not None and t not in human:
                g = max(0.0, (t - prev).total_seconds())
                total += g if cap is None else min(g, cap * 60)
            prev = t
        out[cap] = total / 60
    return out


def paths_for(repos, wanted):
    """Each wanted session's log path, found as econ.py finds folders."""
    out = {}
    for repo, prefixes in repos.items():
        for folder in os.listdir(PROJECTS):
            low = folder.lower()
            if not any(low == p.lower() or low.startswith(p.lower() + "--") for p in prefixes):
                continue
            for path in glob.glob(os.path.join(PROJECTS, folder, "*.jsonl")):
                sid = os.path.basename(path)[:-6]
                if (repo, sid) in wanted:
                    out[(repo, sid)] = path
    return out


def st_mtime_day(path):
    return datetime.fromtimestamp(os.path.getmtime(path), UTC).isoformat()[:10]


def med(xs):
    return st.median(xs) if xs else 0.0


def quart(xs):
    if len(xs) < 4:
        return "-"
    q = st.quantiles(xs, n=4)
    return f"${q[0]:.2f}-{q[2]:.2f}"


def perm_p(a, b, n=20000, seed=0):
    """Two-sided permutation p for the difference in medians."""
    rnd = random.Random(seed)
    obs = abs(st.median(a) - st.median(b))
    pool, k, hits = a + b, len(a), 0
    for _ in range(n):
        rnd.shuffle(pool)
        if abs(st.median(pool[:k]) - st.median(pool[k:])) >= obs - 1e-12:
            hits += 1
    return (hits + 1) / (n + 1)


def selections(rows):
    def window(r):
        return r["end"][:10] >= "2026-11-23" and r["start"][:10] < "2026-12-02"

    sel = {}
    for repo in ("kit", "murmur", "kotland"):
        mine = [r for r in rows if r["repo"] == repo]
        if repo == "murmur":
            base = [r for r in mine if is_task(r) and r["start"][:10] < "2026-12-02"]
            sel[(repo, "base")] = base
            sel[(repo, "base max")] = [r for r in base if "max" in r["effort"]]
            sel[(repo, "base xhigh")] = [r for r in base if "max" not in r["effort"]]
            # Like 1.x's sessions, every one of which names the skills: is_task's
            # second arm (a plan and a work reviewer, no skill named) left out.
            sk = [r for r in base if r["task"]]
            sel[(repo, "base skills")] = sk
            sel[(repo, "base skills max")] = [r for r in sk if "max" in r["effort"]]
            sel[(repo, "base skills xhigh")] = [r for r in sk if "max" not in r["effort"]]
        else:
            sel[(repo, "base")] = [r for r in mine if is_task(r) and window(r)]
        if repo == "kotland":
            sel[(repo, "base skills")] = [r for r in sel[(repo, "base")] if r["task"]]
        sel[(repo, "1.x")] = [r for r in mine if r["start"] > MOVED[repo] and is_task(r) and on_1x(r)]
    return sel


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        repos = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        rows = json.load(f)
    sel = selections(rows)
    wanted = {(r["repo"], r["session"]) for v in sel.values() for r in v}
    paths = paths_for(repos, wanted)
    detail = {}
    for key in sorted(wanted):
        if key in paths:
            detail[key] = read_session(paths[key])
    missing = len(wanted) - len(detail)
    order = [
        ("kit", "base"),
        ("kit", "1.x"),
        ("murmur", "base"),
        ("murmur", "base max"),
        ("murmur", "base xhigh"),
        ("murmur", "base skills"),
        ("murmur", "base skills max"),
        ("murmur", "base skills xhigh"),
        ("murmur", "1.x"),
        ("kotland", "base"),
        ("kotland", "base skills"),
        ("kotland", "1.x"),
    ]

    print(f"Sessions selected {len(wanted)}, logs re-read {len(detail)}, missing {missing}.")
    recon = max(
        abs(sum(detail[(r["repo"], r["session"])][0].values())
            + sum(x["cost"] for x in detail[(r["repo"], r["session"])][1]) - r["cost"])
        for v in sel.values() for r in v if (r["repo"], r["session"]) in detail
    )
    print(f"Largest gap between the components re-read and sessions.json's cost: ${recon:.4f}")
    gapm = max(
        abs(detail[(r["repo"], r["session"])][2][None] - r["machine_min"])
        for v in sel.values() for r in v if (r["repo"], r["session"]) in detail
    )
    print(f"Largest gap between machine minutes re-read and sessions.json's: {gapm:.1f} min")

    print("\n== 0. The recorded selection, tried: task sessions started before 2026-12-02 whose log")
    print("   was modified on or after 2026-11-23 (the economy review's § Method), by today's mtime")
    cand = [r for r in rows if r["repo"] in ("kit", "murmur", "kotland") and r["start"][:10] < "2026-12-02"]
    cpaths = paths_for(repos, {(r["repo"], r["session"]) for r in cand})

    def mtime(r):
        return st_mtime_day(cpaths[(r["repo"], r["session"])])

    for repo in ("kit", "murmur", "kotland"):
        for name, f in (("skills named", lambda r: r["task"]), ("is_task", is_task)):
            rs = [r for r in cand if r["repo"] == repo and f(r) and mtime(r) >= "2026-11-23"]
            if not rs:
                continue
            c = [r["cost"] for r in rs]
            x = [r["cost"] for r in rs if "max" not in r["effort"]]
            m = [r["cost"] for r in rs if "max" in r["effort"]]
            print(
                f"{repo} {name}: n={len(c)}, ${med(c):.2f}, ${min(c):.2f}-{max(c):.2f},"
                f" {med([r['machine_min'] for r in rs]):.0f} min; xhigh n={len(x)} ${med(x):.2f}; max n={len(m)} ${med(m):.2f}"
            )

    def own(r):
        b = r["by_phase"].get("before", {})
        return r["cost"] - sum(b.get(k, 0) for k in ("main", "reviewers", "other_agents"))

    print("\n== 1. A task session's cost: median, quartiles, range, machine minutes")
    print("set | n | median | quartiles | range | machine min median | 1.x vs set: change, permutation p")
    for repo, label in order:
        rs = sel[(repo, label)]
        c = [r["cost"] for r in rs]
        m = [r["machine_min"] for r in rs]
        cmp = ""
        if label != "1.x":
            x = [r["cost"] for r in sel[(repo, "1.x")]]
            cmp = f" | {100 * (med(x) / med(c) - 1):+.0f}%, p={perm_p(x, c):.2f}"
        print(f"{repo} {label} | {len(rs)} | ${med(c):.2f} | {quart(c)} | ${min(c):.2f}-{max(c):.2f} | {med(m):.0f}{cmp}")
    for repo in ("kit", "murmur", "kotland"):
        print(f"{repo} recorded | {RECORDED[repo]}")

    print("\n== 1a. The same from the first skill on (the 'before' phase left out), and machine minutes with each gap capped")
    print("set | median from the first skill | 1.x vs set | machine min: uncapped, gaps capped at 30 min, at 10 min")
    for repo, label in order:
        rs = [r for r in sel[(repo, label)] if (r["repo"], r["session"]) in detail]
        c = [own(r) for r in rs]
        mc = [detail[(r["repo"], r["session"])][2] for r in rs]
        cmp = ""
        if label != "1.x":
            x = [own(r) for r in sel[(repo, "1.x")]]
            cmp = f"{100 * (med(x) / med(c) - 1):+.0f}%, p={perm_p(x, c):.2f}"
        print(
            f"{repo} {label} | ${med(c):.2f} | {cmp or '-'} | {med([d[None] for d in mc]):.0f},"
            f" {med([d[30] for d in mc]):.0f}, {med([d[10] for d in mc]):.0f}"
        )

    print("\n== 1c. 1.x task sessions whose 'before' phase or other subagents passed $5")
    for repo in ("kit", "murmur", "kotland"):
        for r in sel[(repo, "1.x")]:
            b = r["cost"] - own(r)
            o = sum(x["cost"] for x in detail[(r["repo"], r["session"])][1] if x["kind"] == "other")
            if b > 5 or o > 5:
                print(
                    f"{repo} {r['start'][:10]} {r['session'][:8]} | ${r['cost']:.2f} | before ${b:.2f}"
                    f" | other subagents ${o:.2f} | machine {r['machine_min']:.0f} min"
                )

    print("\n== 1b. Session shape: medians of main calls, base and peak context, main output tokens, maintainer messages")
    for repo, label in order:
        rs = sel[(repo, label)]
        print(
            f"{repo} {label} | calls {med([r['calls'] for r in rs]):.0f} | base {med([r['base_context'] for r in rs]) / 1000:.0f}K"
            f" | peak {med([r['peak_context'] for r in rs]) / 1000:.0f}K | out {med([r['out_tokens'] for r in rs]) / 1000:.0f}K"
            f" | human {med([r['human_messages'] for r in rs]):.0f} | effort {sorted({e for r in rs for e in r['effort']})}"
        )

    def rev_in(r, ph, reviewer=True):
        """A phase's reviewer (or other-subagent) cost by this script's kinds, not econ.py's."""
        return sum(
            x["cost"]
            for x in detail[(r["repo"], r["session"])][1]
            if x["phase"] == ph and (x["kind"] != "other") == reviewer
        )

    gap = max(
        abs(rev_in(r, ph) + rev_in(r, ph, False) - r["by_phase"].get(ph, {}).get("reviewers", 0)
            - r["by_phase"].get(ph, {}).get("other_agents", 0))
        for v in sel.values() for r in v for ph in PHASES
    )
    print("\n== 2. By phase: share of the set's summed cost; medians over every session (0 where absent) of main $, reviewers $, main calls")
    print(f"   reviewers by this script's kinds (a file packet a reviewer); largest gap against sessions.json's phase agents ${gap:.4f}")
    for repo, label in order:
        rs = sel[(repo, label)]
        tot = sum(r["cost"] for r in rs)
        cells = []
        for ph in PHASES:
            ds = [r["by_phase"].get(ph, {}) for r in rs]
            s = sum(d.get("main", 0) + d.get("reviewers", 0) + d.get("other_agents", 0) for d in ds)
            if not s:
                continue
            cells.append(
                f"{ph} {100 * s / tot:.0f}% (main ${med([d.get('main', 0) for d in ds]):.2f},"
                f" rev ${med([rev_in(r, ph) for r in rs]):.2f}, calls {med([d.get('calls', 0) for d in ds]):.0f})"
            )
        print(f"{repo} {label}: " + "; ".join(cells))
    print("\n   The process (clarify + review + complete, main and agents) against implement + answers, medians $")
    for repo, label in order:
        rs = sel[(repo, label)]

        def phase_sum(r, phs):
            return sum(
                sum(r["by_phase"].get(p, {}).get(k, 0) for k in ("main", "reviewers", "other_agents"))
                for p in phs
            )

        proc = [phase_sum(r, ("clarify", "review", "complete")) for r in rs]
        work = [phase_sum(r, ("implement", "answers")) for r in rs]
        print(f"{repo} {label}: process ${med(proc):.2f}, implement + answers ${med(work):.2f}")

    print("\n== 3. By what is paid for: share of the set's summed cost (median $ a session)")
    for repo, label in order:
        rs = [r for r in sel[(repo, label)] if (r["repo"], r["session"]) in detail]
        tot = sum(r["cost"] for r in rs)
        cells = []
        for who in ("main", "reviewers", "other"):
            for c in COMPONENTS:
                vals = []
                for r in rs:
                    main_c, launches, _ = detail[(r["repo"], r["session"])]
                    if who == "main":
                        vals.append(main_c.get(c, 0))
                    else:
                        vals.append(
                            sum(x["comp"].get(c, 0) for x in launches if (x["kind"] == "other") == (who == "other"))
                        )
                if sum(vals) / tot < 0.005:
                    continue
                cells.append(f"{who} {c} {100 * sum(vals) / tot:.0f}% (${med(vals):.2f})")
        print(f"{repo} {label}: " + "; ".join(cells))

    print("\n== 4. Reviewer launches: a task's mean launches; Required per launch (mean, over the launches whose return gives it)")
    print("   Required: the return's `Required:` line, else its Real bug and Drift rows (older murmur returns); parsed = line + rows / launches")
    print("   A launch econ.py calls other whose agent type is lifecycle:reviewer (its packet in a file) counts by its description, as phase2.py")
    print("set | group | launches a task | pasted, file | Required a launch | parsed (line+rows) | none | median $ a launch | median calls | efforts")
    for repo, label in order:
        rs = [r for r in sel[(repo, label)] if (r["repo"], r["session"]) in detail]
        allx = [x for r in rs for x in detail[(r["repo"], r["session"])][1]]
        for g in GROUPS:
            xs = [x for x in allx if group_of(x["kind"]) == g]
            if not xs:
                continue
            req = [x["required"] for x in xs if x["required"] is not None]
            eff = {}
            for x in xs:
                eff[x["effort"]] = eff.get(x["effort"], 0) + 1
            lines = sum(1 for x in xs if x["how"] == "line")
            print(
                f"{repo} {label} | {g} | {len(xs) / len(rs):.2f} | {sum(x['pasted'] for x in xs)}, {sum(x['file'] for x in xs)}"
                f" | {(sum(req) / len(req)) if req else 0:.2f} | {lines}+{len(req) - lines}/{len(xs)} | {sum(1 for n in req if n == 0)}"
                f" | ${med([x['cost'] for x in xs]):.2f} | {med([x['calls'] for x in xs]):.0f} | {eff}"
            )
        oth = [x for x in allx if x["kind"] == "other"]
        print(f"{repo} {label} | other subagents | {len(oth) / len(rs):.2f} | - | - | - | - | ${med([x['cost'] for x in oth]):.2f} | - | -")


if __name__ == "__main__":
    main()
