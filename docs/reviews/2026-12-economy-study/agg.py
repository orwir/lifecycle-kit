"""Phase 0: the baseline rebuilt from sessions.json, and each repository's 1.x task count.

Usage: python agg.py sessions.json > phase0.txt

A task session ran the clarify and the review skill (murmur's sessions before 1.0
ran its own unprefixed copies, which econ.py reads as the kit's). A session that
launched reviewers but named no skill is left out, as the recorded baseline left it
out (Phase 1 #7).

The baseline is selected two ways: by the session's own dates (it ended on or after
2026-11-23 and started before 2026-12-02), and by the economy review's § Method (its
log was modified on or after 2026-11-23, by the mtime econ.py recorded). The first
comes nearest the kit's recorded median; the second reproduces murmur's and
kotland's exactly.
"""

import json
import statistics as st
import sys

# The baselines as recorded, docs/reviews/2026-12-economy-review.md §1 and §2.
RECORDED = {
    "kit": "n=35, $17.33, $6.66-28.36, 44 min",
    "murmur": "n=21, $44.51, $11.26-93.20, 78 min; max n=7 $63.13, xhigh n=14 $30.53",
    "kotland": "n=6, $18.86, $13.16-43.48, 47 min",
    "gengfu": "n=3, $10.16, $7.99-14.24",
}
# When each repository's move to 1.x landed (issue closed, or commit time).
MOVED = {
    "kit": "2026-12-02T22:53:18+00:00",  # v1.0.0 tagged
    "murmur": "2026-12-03T10:17:27+00:00",  # orwir/murmur#1139
    "kotland": "2026-12-03T00:14:24+00:00",  # orwir/kotland#30
    "gengfu": "2026-12-03T01:20:37+00:00",  # orwir/gengfu#72
    "ideas": "2026-12-03T00:33:16+00:00",  # orwir/ideas f3fd01b
}
WINDOWS = (
    ("ended on or after 2026-11-23", "end"),
    ("log modified on or after 2026-11-23 (the economy review's § Method)", "mtime"),
)


def is_task(r):
    return r["task"]


def on_1x(r):
    return all(v.split(".")[0] != "0" for v in r["kit_versions"])


def line(rows):
    if not rows:
        return "n=0"
    c = [r["cost"] for r in rows]
    m = [r["machine_min"] for r in rows]
    return f"n={len(rows)}, ${st.median(c):.2f}, ${min(c):.2f}-{max(c):.2f}, {st.median(m):.0f} min"


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        rows = json.load(f)
    for label, field in WINDOWS:
        print(f"== Baseline rebuilt: task sessions started before 2026-12-02, {label}")
        for repo in ("kit", "murmur", "kotland", "gengfu"):
            t = [
                r
                for r in rows
                if r["repo"] == repo
                and is_task(r)
                and r[field][:10] >= "2026-11-23"
                and r["start"][:10] < "2026-12-02"
            ]
            print(f"{repo}: rebuilt {line(t)} | recorded {RECORDED[repo]}")
        print()
    print("== Murmur, every task session before 1.0 (logs from 2026-11-17), by effort")
    m = [r for r in rows if r["repo"] == "murmur" and is_task(r) and r["start"][:10] < "2026-12-02"]
    print(f"all: {line(m)}")
    for effort in ("max", "xhigh"):
        print(f"{effort}: {line([r for r in m if effort in r['effort']])}")
    print("\n== Task sessions on 1.x, started after the repository's move landed")
    for repo, moved in MOVED.items():
        after = [r for r in rows if r["repo"] == repo and r["start"] > moved]
        t = [r for r in after if is_task(r) and on_1x(r)]
        print(f"{repo}: {len(t)} task sessions, {len(after)} sessions in all")
        for r in t:
            print(f"  {r['start'][:16]} {r['session'][:8]} ${r['cost']:.2f} {r['kit_versions']}")


if __name__ == "__main__":
    main()
