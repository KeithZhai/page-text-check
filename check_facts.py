#!/usr/bin/env python3
"""Step 2 check: every fact pattern must be absent from the raw HTML text and present in the rendered text."""
import json, re, sys

ok = True
for p in json.load(open(sys.argv[1] if len(sys.argv) > 1 else "tasks.json"))["pages"]:
    raw = open(f"screen/{p['id']}.raw.txt").read()
    ren = open(f"screen/{p['id']}.rendered.txt").read()
    for pat in p["facts"]:
        in_raw, in_ren = bool(re.search(pat, raw, re.I)), bool(re.search(pat, ren, re.I))
        good = in_ren and not in_raw
        ok &= good
        print(f"{p['id']} {'ok ' if good else 'BAD'} raw={in_raw!s:5} rendered={in_ren!s:5} {pat}")
sys.exit(0 if ok else 1)
