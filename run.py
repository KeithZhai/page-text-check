#!/usr/bin/env python3
"""Step 4: one call per page, API and variant from tasks.json. Saves raw JSON per call; keys are never written.

Keys from env: TINYFISH_API_KEY (required), FIRECRAWL_API_KEY and JINA_API_KEY (optional; keyless tier if absent). An API without a required key is skipped.
Usage: python3 run.py data/run1
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")))
UA = "page-text-check"


def call(method, url, headers, body=None, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    h = {"User-Agent": UA, **headers, **({"Content-Type": "application/json"} if data else {})}
    t0 = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method=method), timeout=timeout) as r:
            status, raw = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read().decode("utf-8", "replace")[:4000]
    except Exception as e:  # recorded, not retried
        status, raw = 0, repr(e)
    ms = round((time.time() - t0) * 1000)
    try:
        payload = json.loads(raw)
    except ValueError:
        payload = {"_text": raw}
    return status, ms, payload


def text_of(api, payload):
    if api == "tinyfetch":
        return " ".join(r.get("text") or "" for r in payload.get("results") or [])
    if api == "firecrawl":
        return ((payload.get("data") or {}).get("markdown")) or ""
    return ((payload.get("data") or {}).get("content")) or payload.get("_text") or ""


def run_one(api, variant, opts, url):
    if api == "tinyfetch":
        key = os.environ["TINYFISH_API_KEY"]
        return call("POST", "https://api.fetch.tinyfish.ai", {"X-API-Key": key, "X-TF-Client-Name": UA}, {"urls": [url], **opts["body"]})
    if api == "firecrawl":
        key = os.environ.get("FIRECRAWL_API_KEY")
        auth = {"Authorization": "Bearer " + key} if key else {}  # keyless tier when no key
        return call("POST", "https://api.firecrawl.dev/v2/scrape", auth, {"url": url, **opts["body"]})
    key = os.environ.get("JINA_API_KEY")
    h = {"Accept": "application/json", **opts["headers"], **({"Authorization": "Bearer " + key} if key else {})}
    return call("GET", "https://r.jina.ai/" + url, h)


def main():
    out = sys.argv[1]
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)
    need = {"tinyfetch": "TINYFISH_API_KEY"}
    apis = [a for a in T["apis"] if a not in need or os.environ.get(need[a])]
    for p in T["pages"]:
        for api in apis:
            for variant, opts in T["apis"][api]["variants"].items():
                status, ms, payload = run_one(api, variant, opts, p["url"])
                rec = {"page": p["id"], "url": p["url"], "api": api, "variant": variant, "status": status, "ms": ms,
                       "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "text": text_of(api, payload), "response": payload}
                json.dump(rec, open(os.path.join(out, "raw", f"{p['id']}_{api}_{variant}.json"), "w"), indent=1)
                print(p["id"], api, variant, status, ms, len(rec["text"].split()), "words")
                if api == "jina" and not os.environ.get("JINA_API_KEY"):
                    time.sleep(3.5)  # keyless Reader allows 20 requests per minute
                if api == "firecrawl" and not os.environ.get("FIRECRAWL_API_KEY"):
                    time.sleep(6)  # keyless limits are unpublished; pace conservatively


main()
