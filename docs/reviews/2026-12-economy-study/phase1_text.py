"""Phase 1: the text read on every task, before the move to 1.x, at the move, and now.

Usage: python phase1_text.py kit=<checkout> murmur=<checkout> kotland=<checkout> > phase1_text.txt

Each checkout is read at fixed refs by `git show`, never its working tree, and only
aggregated sizes are printed. Characters are counted as kit 0.20's `lifecycle context`
counted them (a CRLF as one; a file under `descriptions` counts only its front matter,
the lines between its opening `---` and the next), which is how #118's numbers were
taken (orwir/murmur#1139, orwir/kotland#30). Bytes, `git show | wc -c` as the economy
review's §3 counted, are printed beside them.
"""

import fnmatch
import subprocess
import sys

# The sets as each repository defined them before its move: `[context]` in its
# `.lifecycle.toml` at the ref named, files counted whole, descriptions by front matter.
SETS = {
    "murmur": {
        "files": ["AGENTS.md", ".claude/rules/*"],
        "descriptions": [".claude/commands/*.md"],
        "refs": [
            ("before: df6c2198, read by #1139", "df6c2198"),
            ("the move: 0e2108d1, #1139 landed", "0e2108d1"),
            ("now: origin/main", "origin/main"),
        ],
        "recorded": "32,179 -> 10,097 (#1139: AGENTS.md 8,512, rules 1,436, /design 149)",
    },
    "kotland": {
        "files": ["AGENTS.md"],
        "descriptions": [".claude/skills/*/SKILL.md"],
        "refs": [
            ("before: 7cb5adc^", "7cb5adc^"),
            ("the move: 7cb5adc, #30 landed", "7cb5adc"),
            ("now: origin/main", "origin/main"),
        ],
        "recorded": "17,762 -> 7,925 (#30: AGENTS.md 7,595, the card skill 330)",
    },
}

# The kit: the always-read set of the economy review's §3 at its `next`, and what
# 1.x's task skills and reviewer read: the developer reads `task.md` whole at clarify
# and review, each reviewer reads it whole (agents/reviewer.md § Read first).
KIT = [
    (
        "baseline: c7fce05 (economy review §3)",
        "c7fce05",
        {
            "method": ["method/task_review.md"],
            "skills": [
                "skills/clarify/SKILL.md",
                "skills/review/SKILL.md",
                "skills/handback/SKILL.md",
                "skills/complete/SKILL.md",
            ],
            "reviewer": ["agents/reviewer.md"],
            "AGENTS.md": ["AGENTS.md"],
        },
    ),
    (
        "1.0.0: v1.0.0",
        "v1.0.0",
        {
            "method": ["method/task.md"],
            "skills": [
                "skills/clarify/SKILL.md",
                "skills/review/SKILL.md",
                "skills/complete/SKILL.md",
            ],
            "reviewer": ["agents/reviewer.md"],
            "AGENTS.md": ["AGENTS.md"],
        },
    ),
    (
        "now: v1.2.0",
        "v1.2.0",
        {
            "method": ["method/task.md"],
            "skills": [
                "skills/clarify/SKILL.md",
                "skills/review/SKILL.md",
                "skills/complete/SKILL.md",
            ],
            "reviewer": ["agents/reviewer.md"],
            "AGENTS.md": ["AGENTS.md"],
        },
    ),
]


def git(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, check=True)
    return r.stdout


def tree(root, ref):
    return git(root, "ls-tree", "-r", "--name-only", ref).decode("utf-8").splitlines()


def blob(root, ref, path):
    return git(root, "show", f"{ref}:{path}")


def chars(text):
    return len(text.replace("\r\n", "\n"))


def front_matter(text):
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0].strip() != "---":
        return ""
    end = next((i for i, x in enumerate(lines[1:], 1) if x.strip() == "---"), None)
    return "" if end is None else "\n".join(lines[1:end])


def measure(root, ref, files, descriptions):
    paths = tree(root, ref)
    whole = [p for p in paths if any(fnmatch.fnmatch(p, s) for s in files)]
    listed = [
        p for p in paths if any(fnmatch.fnmatch(p, s) for s in descriptions) and p not in whole
    ]
    items = []
    for p in whole:
        raw = blob(root, ref, p)
        items.append((p, chars(raw.decode("utf-8", "replace")), len(raw), "whole"))
    for p in listed:
        fm = front_matter(blob(root, ref, p).decode("utf-8", "replace"))
        items.append((p, chars(fm), len(fm.encode("utf-8")), "front matter"))
    return items


def main():
    roots = dict(a.split("=", 1) for a in sys.argv[1:])
    print("== The text read on every task, by repository (characters, CRLF as one; bytes)")
    for repo, spec in SETS.items():
        print(f"\n{repo}: recorded {spec['recorded']}")
        for label, ref in spec["refs"]:
            items = measure(roots[repo], ref, spec["files"], spec["descriptions"])
            total = sum(i[1] for i in items)
            parts = ", ".join(f"{p} {c}" + (" (fm)" if k != "whole" else "") for p, c, _, k in items)
            print(f"  {label}: {total} chars, {sum(i[2] for i in items)} bytes | {parts}")
    print("\n== The kit: what a task reads every time (bytes, as §3; characters beside)")
    print("   §3 recorded at c7fce05: task_review.md 44.8K, four skills 41.5K, reviewer 5.1K, AGENTS.md 10.5K")
    for label, ref, groups in KIT:
        cells, tb, tc = [], 0, 0
        for g, paths in groups.items():
            b = sum(len(blob(roots["kit"], ref, p)) for p in paths)
            c = sum(chars(blob(roots["kit"], ref, p).decode("utf-8")) for p in paths)
            tb, tc = tb + b, tc + c
            cells.append(f"{g} {b / 1000:.1f}K")
        allm = [p for p in tree(roots["kit"], ref) if p.startswith("method/")]
        mb = sum(len(blob(roots["kit"], ref, p)) for p in allm)
        print(f"  {label}: {', '.join(cells)}; total {tb / 1000:.1f}K bytes, {tc / 1000:.1f}K chars; all of method/ {mb / 1000:.0f}K")
        dev = sum(len(blob(roots["kit"], ref, p)) for g in ("method", "AGENTS.md") for p in groups[g])
        rev = sum(len(blob(roots["kit"], ref, p)) for g in ("method", "reviewer") for p in groups[g])
        print(f"    one read each: developer method+AGENTS.md {dev / 1000:.1f}K, a reviewer method+reviewer {rev / 1000:.1f}K")


if __name__ == "__main__":
    main()
