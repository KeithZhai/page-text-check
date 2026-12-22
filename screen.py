#!/usr/bin/env python3
"""Step 1: compare each candidate's raw HTML text with its browser-rendered text. No vendor calls.

Usage: python3 screen.py candidates.json [out_dir] [--wait=load] [--only=P04,P08]   (needs: pip install playwright && playwright install chromium)
Writes out_dir/<id>.raw.txt, <id>.rendered.txt and out_dir/screen.json.
"""
import html, json, os, re, sys, time, urllib.request
from playwright.sync_api import sync_playwright

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def raw_text(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # recorded, not retried
        return 0, ""
    body = re.sub(r"(?is)<(script|style|noscript|template)[^>]*>.*?</\1>", " ", body)
    return status, re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", body))).strip()


def words(t):
    return len(t.split())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    wait = opts.get("wait", "networkidle")
    only = set(opts["only"].split(",")) if "only" in opts else None
    cands = [c for c in json.load(open(args[0]))["candidates"] if only is None or c["id"] in only]
    out = args[1] if len(args) > 1 else "screen"
    os.makedirs(out, exist_ok=True)
    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(user_agent=UA)
        for c in cands:
            status, raw = raw_text(c["url"])
            rendered, err = "", None
            try:
                page.goto(c["url"], wait_until=wait, timeout=45000)
                page.wait_for_timeout(3000)
                rendered = page.evaluate("() => (document.querySelector('main') || document.body).innerText")
            except Exception as e:
                err = repr(e)[:200]
            open(os.path.join(out, c["id"] + ".raw.txt"), "w").write(raw)
            open(os.path.join(out, c["id"] + ".rendered.txt"), "w").write(rendered)
            rw, bw = words(raw), words(rendered)
            rows.append({**c, "wait_until": wait, "raw_status": status, "raw_words": rw, "rendered_words": bw,
                         "raw_to_rendered": round(rw / bw, 2) if bw else None, "render_error": err,
                         "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
            print(f"{c['id']} raw {status} {rw:>6} words | rendered {bw:>6} words {err or ''}")
        browser.close()
    name = "screen.json" if only is None and wait == "networkidle" else f"screen-{wait}-{'-'.join(sorted(only or ['all']))}.json"
    json.dump(rows, open(os.path.join(out, name), "w"), indent=1)


main()
