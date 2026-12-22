#!/usr/bin/env python3
"""Step 5: render each page in headless Chromium within the run's hour; record main-text words and recheck facts.

A page whose facts are no longer on the live page is marked skip and not scored.
Usage: python3 baseline.py data/run1   (needs playwright)
"""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(user_agent=UA)
    for t in T["pages"]:
        text = ""
        for wait in ("networkidle", "load"):
            try:
                page.goto(t["url"], wait_until=wait, timeout=45000)
                page.wait_for_timeout(3000)
                text = page.evaluate("() => (document.querySelector('main') || document.body).innerText")
                break
            except Exception:
                continue
        found = [bool(re.search(f, text, re.I)) for f in t["facts"]]
        out[t["id"]] = {"words": len(text.split()), "facts_live": found, "skip": not all(found),
                        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        print(t["id"], out[t["id"]])
    b.close()
json.dump(out, open(os.path.join(sys.argv[1], "baseline.json"), "w"), indent=1)
