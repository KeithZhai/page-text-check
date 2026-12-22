#!/usr/bin/env python3
"""Step 7: facts found (of 3) per page, API and variant, plus words returned vs the browser baseline.

Usage: python3 score.py data/run1 [data/run2 ...]
"""
import glob, json, os, re, statistics, sys

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")))
FACTS = {p["id"]: p["facts"] for p in T["pages"]}

for run in sys.argv[1:]:
    rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(run, "raw", "*.json")))]
    base = {}
    bpath = os.path.join(run, "baseline.json")
    if os.path.exists(bpath):
        base = json.load(open(bpath))
    cols = sorted({(r["api"], r["variant"]) for r in rows})
    print(f"\n## {run}\n\n| Page | " + " | ".join(f"{a} {v}" for a, v in cols) + " |")
    print("|---" * (len(cols) + 1) + "|")
    found, ratio = {c: 0 for c in cols}, {c: [] for c in cols}
    get = {(r["page"], r["api"], r["variant"]): r for r in rows}
    for pid in FACTS:
        if base.get(pid, {}).get("skip"):
            continue
        cells = []
        for c in cols:
            r = get.get((pid,) + c)
            n = sum(1 for pat in FACTS[pid] if r and re.search(pat, r["text"], re.I))
            found[c] += n
            if r and base.get(pid, {}).get("words"):
                ratio[c].append(len(r["text"].split()) / base[pid]["words"])
            cells.append(f"{n}/3" if r and r["status"] == 200 else f"{n}/3 (HTTP {r['status'] if r else '-'})")
        print(f"| {pid} | " + " | ".join(cells) + " |")
    total = 3 * sum(1 for pid in FACTS if not base.get(pid, {}).get("skip"))
    print("\n| API | Facts found | Median words vs browser |\n|---|---|---|")
    for c in cols:
        med = f"{statistics.median(ratio[c]):.2f}x" if ratio[c] else "-"
        print(f"| {c[0]} {c[1]} | {found[c]}/{total} | {med} |")
