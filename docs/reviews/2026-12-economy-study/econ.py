"""Per-session cost of task sessions, from Claude Code session logs.

Rebuilds the method of docs/reviews/2026-12-economy-review.md (its scripts aged
out): API-equivalent dollars at Opus 5.5 list prices, API messages deduplicated
by message id, subagents attributed to the phase the parent was in when they
started, machine minutes as every gap between events except those that end in a
message from the maintainer.

Usage: python econ.py <repos.json> <since YYYY-MM-DD> <until YYYY-MM-DD> <out.json>

<repos.json> maps each repository's name to the session-log folders named for
its checkouts, {"kit": ["<folder>", ...], ...}, a folder's worktrees matched
as "<folder>--claude-worktrees-*". It is kept outside the tree: the folder
names are local paths, some of private repositories.

A session is read when its log was modified on or after <since>, and kept when
it started before <until>. The output holds one aggregated row per session; no
log text is copied.
"""

import glob
import json
import os
import re
import sys
from datetime import UTC, datetime

PROJECTS = os.path.expanduser("~/.claude/projects")
PRICE = {"in": 4.0, "out": 20.0, "w5m": 5.0, "w1h": 8.0, "read": 0.20}  # $ per M
SKILL_RE = re.compile(r"<command-name>/?((?:lifecycle:)?[a-z-]+)</command-name>")
# Murmur ran its own copies of the task skills, unprefixed, before 1.0.
BARE = {"clarify", "review", "handback", "complete", "release", "upgrade"}


def skill_name(s):
    return "lifecycle:" + s if s in BARE else s


VERSION_RE = re.compile(r"lifecycle[\\/]+(\d+\.\d+\.\d+)[\\/]+skills")
PHASE_OF_SKILL = {
    "lifecycle:clarify": "clarify",
    "lifecycle:review": "review",
    "lifecycle:handback": "review",
    "lifecycle:complete": "complete",
    "lifecycle:release": "release",
    "lifecycle:upgrade": "upgrade",
}


def ts(record):
    t = record.get("timestamp")
    return datetime.fromisoformat(t.replace("Z", "+00:00")) if t else None


def cost(usage):
    cc = usage.get("cache_creation") or {}
    w1h = cc.get("ephemeral_1h_input_tokens")
    w5m = cc.get("ephemeral_5m_input_tokens")
    if w1h is None and w5m is None:
        w5m, w1h = usage.get("cache_creation_input_tokens", 0), 0
    return (
        usage.get("input_tokens", 0) * PRICE["in"]
        + usage.get("output_tokens", 0) * PRICE["out"]
        + (w5m or 0) * PRICE["w5m"]
        + (w1h or 0) * PRICE["w1h"]
        + usage.get("cache_read_input_tokens", 0) * PRICE["read"]
    ) / 1e6


def texts(record):
    c = record.get("message", {}).get("content")
    if isinstance(c, str):
        return [c]
    out = []
    for b in c or []:
        if b.get("type") == "text":
            out.append(b.get("text", ""))
    return out


def is_human(record):
    if record.get("type") != "user" or record.get("isMeta"):
        return False
    origin = record.get("origin")
    if origin is not None:
        return origin.get("kind") == "human"
    c = record.get("message", {}).get("content")
    if isinstance(c, list) and any(b.get("type") == "tool_result" for b in c):
        return False
    t = " ".join(texts(record)).strip()
    skip = ("<local-command", "<command-message", "Base directory for this skill", "Caveat:")
    if not t or t.startswith(skip):
        return False
    return "<task-notification>" not in t


def read_log(path):
    """Messages by id, with usage, effort, model, first timestamp; and every record."""
    msgs, records = {}, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            records.append(r)
            if r.get("type") != "assistant":
                continue
            m = r.get("message", {})
            mid = m.get("id") or r.get("uuid")
            u = m.get("usage")
            if not u:
                continue
            prev = msgs.get(mid)
            if prev is None:
                msgs[mid] = {
                    "usage": u,
                    "t": ts(r),
                    "effort": r.get("effort"),
                    "model": m.get("model"),
                    "content": [],
                }
            else:
                prev["usage"] = u  # later records carry the final usage
            msgs[mid]["content"] += m.get("content") or []
    return msgs, records


def context_of(u):
    return (
        u.get("input_tokens", 0)
        + u.get("cache_read_input_tokens", 0)
        + u.get("cache_creation_input_tokens", 0)
    )


def subagent_kind(first_text):
    if first_text.startswith("Plan review:"):
        return "plan"
    if first_text.startswith("Review request:"):
        m = re.search(r"^Lens:\s*([a-z-]+)", first_text, re.M)
        return "work:" + (m.group(1) if m else "base")
    if first_text.startswith("Claim check:"):
        return "claim"
    if "Plan review:" in first_text[:4000]:
        return "plan(pasted)"
    if "Review request:" in first_text[:4000]:
        m = re.search(r"^Lens:\s*([a-z-]+)", first_text, re.M)
        return "work(pasted):" + (m.group(1) if m else "base")
    return "other"


def subagents(session_path):
    folder = os.path.join(os.path.splitext(session_path)[0], "subagents")
    out = []
    for p in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
        msgs, records = read_log(p)
        first_user = next((r for r in records if r.get("type") == "user"), None)
        first_text = "\n".join(texts(first_user)) if first_user else ""
        times = [t for t in (ts(r) for r in records) if t]
        if not times:
            continue
        meta = {}
        if os.path.exists(p[:-6] + ".meta.json"):
            with open(p[:-6] + ".meta.json", encoding="utf-8") as f:
                meta = json.load(f)
        kind = subagent_kind(first_text.lstrip())
        if kind == "other" and meta.get("agentType") == "lifecycle:reviewer":
            # The packet sat in a file: the launch's description names its round and lens.
            d = meta.get("description", "").lower()
            lens = next((x for x in ("person-facing", "model-facing") if x in d), "base")
            kind = ("plan" if "plan" in d else "work:" + lens) + "(file)"
        ordered = sorted(msgs.values(), key=lambda m: m["t"] or min(times))
        # A 1.x reviewer returns by the SubagentHandback tool, and hands back again
        # after a second pass: its first return is the first pass's.
        handbacks = [
            (b.get("input") or {}).get("message", "")
            for m in ordered
            for b in m["content"]
            if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"
        ]
        last_text = "\n".join(
            b.get("text", "") for m in ordered[-3:] for b in m["content"] if b.get("type") == "text"
        )
        out.append(
            {
                "kind": kind,
                "start": min(times),
                "end": max(times),
                "cost": sum(cost(m["usage"]) for m in msgs.values()),
                "calls": len(msgs),
                "out_tokens": sum(m["usage"].get("output_tokens", 0) for m in msgs.values()),
                "effort": next((m["effort"] for m in msgs.values() if m["effort"]), None),
                "first_text": first_text,
                "return_text": handbacks[0] if handbacks else last_text,
            }
        )
    return out


SEVERITY_ROW = re.compile(r"^\|[^|]*\|[^|]*\|\s*\**\s*(Real bug|Drift)\b(?!-)", re.I)


def required_count(text):
    """The return's `Required:` line; else, as the economy review's § Method, the
    `Real bug` and `Drift` rows of an older return's `| id | location | severity |` table."""
    m = re.search(r"^\s*Required:\s*(none|\d+)", text, re.M)
    if m:
        return 0 if m.group(1) == "none" else int(m.group(1))
    if re.search(r"^\|\s*id\s*\|\s*location\s*\|\s*severity\s*\|", text, re.M | re.I):
        return sum(1 for x in text.splitlines() if SEVERITY_ROW.match(x))
    return None


def session_row(repo, path):
    msgs, records = read_log(path)
    events = sorted(((ts(r), r) for r in records if ts(r)), key=lambda e: e[0])
    if not events:
        return None
    skills, versions, humans = [], set(), []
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
                versions.update(VERSION_RE.findall(x))
            if is_human(r):
                humans.append(t)
    names = {s for _, s in skills}
    # Phase boundaries: a skill's start opens its phase; the maintainer's first
    # message after clarify opens implement, and after review opens answers.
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
    bounds.sort()

    def phase_at(t):
        cur = "before"
        for bt, ph in bounds:
            if bt <= t:
                cur = ph
        return cur

    by_phase = {}
    ordered = sorted(msgs.values(), key=lambda m: m["t"] or events[0][0])
    for m in ordered:
        ph = phase_at(m["t"] or events[0][0])
        d = by_phase.setdefault(
            ph, {"main": 0.0, "reviewers": 0.0, "other_agents": 0.0, "calls": 0}
        )
        d["main"] += cost(m["usage"])
        d["calls"] += 1
    agents = subagents(path)
    launches = {}
    req = {}
    for a in agents:
        ph = phase_at(a["start"])
        d = by_phase.setdefault(
            ph, {"main": 0.0, "reviewers": 0.0, "other_agents": 0.0, "calls": 0}
        )
        is_rev = a["kind"] not in ("other",)
        d["reviewers" if is_rev else "other_agents"] += a["cost"]
        launches[a["kind"]] = launches.get(a["kind"], 0) + 1
        n = required_count(a["return_text"])
        if is_rev and n is not None:
            req.setdefault(a["kind"], []).append(n)
    human_set = set(humans)
    machine = 0.0
    prev = None
    for t, _ in events:
        if prev is not None and t not in human_set:
            machine += max(0.0, (t - prev).total_seconds())
        prev = t
    ctx = [context_of(m["usage"]) for m in ordered]
    main_cost = sum(cost(m["usage"]) for m in ordered)
    agents_cost = sum(a["cost"] for a in agents)
    reviewers_cost = sum(a["cost"] for a in agents if a["kind"] != "other")
    efforts = sorted({m["effort"] for m in ordered if m["effort"]})
    return {
        "repo": repo,
        "session": os.path.basename(path)[:-6],
        "mtime": datetime.fromtimestamp(os.path.getmtime(path), UTC).isoformat(),
        "start": events[0][0].isoformat(),
        "end": events[-1][0].isoformat(),
        "kit_versions": sorted(versions),
        "skills": sorted(names),
        "skill_runs": {s: sum(1 for _, x in skills if x == s) for s in names},
        "task": "lifecycle:clarify" in names
        and ("lifecycle:review" in names or "lifecycle:handback" in names),
        "effort": efforts,
        "cost": round(main_cost + agents_cost, 4),
        "main": round(main_cost, 4),
        "reviewers": round(reviewers_cost, 4),
        "other_agents": round(agents_cost - reviewers_cost, 4),
        "by_phase": {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in by_phase.items()},
        "calls": len(ordered),
        "base_context": ctx[0] if ctx else 0,
        "peak_context": max(ctx) if ctx else 0,
        "machine_min": round(machine / 60, 1),
        "human_messages": len(humans),
        "launches": launches,
        "required": req,
        "out_tokens": sum(m["usage"].get("output_tokens", 0) for m in ordered),
    }


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        repos = json.load(f)
    since = datetime.fromisoformat(sys.argv[2]).replace(tzinfo=UTC)
    until = datetime.fromisoformat(sys.argv[3]).replace(tzinfo=UTC)
    out = sys.argv[4]
    rows = []
    folders = os.listdir(PROJECTS)
    for repo, prefixes in repos.items():
        for folder in folders:
            low = folder.lower()
            if not any(low == p.lower() or low.startswith(p.lower() + "--") for p in prefixes):
                continue
            for path in glob.glob(os.path.join(PROJECTS, folder, "*.jsonl")):
                mtime = datetime.fromtimestamp(os.path.getmtime(path), UTC)
                if mtime < since:
                    continue
                row = session_row(repo, path)
                if row and datetime.fromisoformat(row["start"]) < until:
                    rows.append(row)
    rows.sort(key=lambda r: r["start"])
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1)
    print(f"{len(rows)} sessions -> {out}")


if __name__ == "__main__":
    main()
