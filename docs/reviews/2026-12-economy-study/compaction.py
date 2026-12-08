"""Close-out: what compacting at Claude Code's auto-compact point saves, against a threshold
raised to the window, in the 1.x task sessions.

Usage: python compaction.py sessions.json > compaction.txt

Runs Phase 2's unrun check on Phase 2's selection (agg.is_task, agg.on_1x, started after
agg.MOVED). Each session is replayed call by call against a counterfactual that compacts
only when its context would pass WINDOW tokens (the 1M-token window #123 records):

- every compaction the session made instead adds the tokens it dropped (preTokens less
  the next call's context) to what the counterfactual still holds, read again by each
  later call at the cache-read price;
- when a call's context plus what the counterfactual holds would pass WINDOW, the
  counterfactual compacts there and holds nothing more;
- a compaction's cost is its summary call, estimated as its context read from cache plus
  postTokens of output (the log holds no usage for it), and the cache written after it:
  the session's own at the next call; the counterfactual's priced like the session's
  median compaction.

Prints aggregates only.
"""

import json
import os
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agg  # noqa: E402
import econ  # noqa: E402
import phase2  # noqa: E402

P = econ.PRICE
WINDOW = 1_000_000


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        rows = json.load(f)
    sel = [
        r
        for r in rows
        if r["repo"] in phase2.REPOS
        and r["start"] > agg.MOVED[r["repo"]]
        and agg.is_task(r)
        and agg.on_1x(r)
    ]
    per = []
    for r in sel:
        msgs, records = econ.read_log(phase2.find_log(r["session"]))
        ordered = sorted(msgs.values(), key=lambda m: m["t"])
        comps = [
            (econ.ts(x), x.get("compactMetadata") or {})
            for x in records
            if x.get("type") == "system" and x.get("subtype") == "compact_boundary"
        ]
        if not comps:
            continue
        own_cost, own_costs, pre, post, secs = 0.0, [], [], [], 0.0
        drops = []  # (time, tokens dropped)
        for t, cm in comps:
            after = [m for m in ordered if m["t"] > t]
            if not after:
                continue
            first_ctx = econ.context_of(after[0]["usage"])
            sc = phase2.split_cost(after[0]["usage"])
            c = (
                sc["w1h"]
                + sc["w5m"]
                + phase2.money(cm.get("preTokens", 0), P["read"])
                + phase2.money(cm.get("postTokens", 0), P["out"])
            )
            own_cost += c
            own_costs.append((c, cm.get("preTokens", 0)))
            drops.append((t, cm.get("preTokens", 0) - first_ctx))
            pre.append(cm.get("preTokens", 0))
            post.append(first_ctx)
            secs += (cm.get("durationMs") or 0) / 1000
        # replay: what the counterfactual still holds above the session's own context
        held, saved, cf_comps, peak = 0, 0.0, 0, 0
        di = 0
        for m in ordered:
            while di < len(drops) and drops[di][0] < m["t"]:
                held += drops[di][1]
                di += 1
            ctx = econ.context_of(m["usage"])
            if ctx + held > WINDOW:
                cf_comps += 1
                held = 0
            peak = max(peak, ctx + held)
            saved += phase2.money(held, P["read"])
        # the counterfactual's compactions, priced like the session's own at the window
        unit = st.median(c - phase2.money(p, P["read"]) for c, p in own_costs)
        cf_cost = cf_comps * (unit + phase2.money(WINDOW, P["read"]))
        net = saved - (own_cost - cf_cost)
        per.append(
            (
                r["repo"],
                len(drops),
                cf_comps,
                saved,
                own_cost,
                cf_cost,
                net,
                r["cost"],
                pre,
                post,
                secs,
                peak,
            )
        )
    print(
        f"Compacting at the auto-compact point against compacting only at the window ({WINDOW // 1000}K tokens)"
    )
    print(
        "repo | task sessions | compacted (compactions) | context before / at the next call, median | sessions that would reach the window (its compactions) | reads saved a compacted session, median (sum) | compaction cost: the session's / the counterfactual's, median | net saving, median; share of the session, median | seconds a compacted session, median"
    )
    for repo in phase2.REPOS:
        n = sum(1 for r in sel if r["repo"] == repo)
        xs = [p for p in per if p[0] == repo]
        if not xs:
            print(f"{repo} | {n} | 0 | - | - | - | - | - | -")
            continue
        pre = [v for p in xs for v in p[8]]
        post = [v for p in xs for v in p[9]]
        print(
            f"{repo} | {n} | {len(xs)} ({sum(p[1] for p in xs)}) | "
            f"{st.median(pre) / 1000:.0f}K / {st.median(post) / 1000:.0f}K | "
            f"{sum(1 for p in xs if p[2])} ({sum(p[2] for p in xs)}) | "
            f"${st.median(p[3] for p in xs):.2f} (${sum(p[3] for p in xs):.2f}) | "
            f"${st.median(p[4] for p in xs):.2f} / ${st.median(p[5] for p in xs):.2f} | "
            f"${st.median(p[6] for p in xs):.2f}; {st.median(p[6] / p[7] for p in xs) * 100:.0f}% | "
            f"{st.median(p[10] for p in xs):.0f}"
        )
    print(f"counterfactual peak context, max: {max(p[11] for p in per) / 1000:.0f}K")


if __name__ == "__main__":
    main()
