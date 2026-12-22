# Page text check: does a fetch API return the text of a JavaScript-heavy page?

Status: **plan only.** Nothing has been run. Before step 4 (the first vendor call), Keith says yes, because steps 4 to 6 spend calls on Keith's own Firecrawl key (and Jina's, if one exists).

## Why this check

- **The gap it fills.** The freshness check tests search: does the API find a new answer? This one tests fetch: given a URL that only shows its content after JavaScript runs, does the API return that content?
- **What exists already.** ScrapingBench's scrape track (Oct 2026) covers fetch on mostly static documentation pages. There, TinyFish scored 31/40, below the top tier.
- **What we would learn.** No public check isolates JavaScript-rendered pages, and that is the case the TinyFetch docs address ("JavaScript-heavy pages are rendered in a browser when needed", docs.tinyfish.ai/tinyfetch/index.md, read Dec 22).
- **Risk.** TinyFetch may lose. The plan is fixed before the first call, and we publish whatever comes out. If Keith doesn't want to publish a possible loss, stop before step 4.

## What is compared

| API | Call | Options (fixed in step 3, from each vendor's docs) |
|---|---|---|
| TinyFetch | `POST https://api.fetch.tinyfish.ai`, `{"urls":[url],"format":"markdown","ttl":0}`, header `X-API-Key`, `X-TF-Client-Name: page-text-check` | `ttl: 0` (live fetch, no cache) |
| Firecrawl | `POST https://api.firecrawl.dev/v2/scrape`, `{"url":url,"formats":["markdown"]}`, Bearer key | the documented JavaScript option, if any |
| Jina Reader | `GET https://r.jina.ai/<url>` (keyless tier if no key) | the documented browser-engine header, if any |

Each API gets one call per page per run, with its default call ("plain") and its documented JavaScript option ("js") if it has one. That makes at most 10 pages × 3 APIs × 2 variants = 60 calls per run. There are two runs, on different days.

## Pages (10, chosen in step 1, frozen in step 3)

A page qualifies only if **all three** facts are **missing from the raw HTML** (a plain `curl`) and **present after a real browser renders it** (Playwright, headless Chromium). Facts must not change in a day: license, repository URL, maintainer, a fixed description sentence. Avoid version numbers and counts.

Candidates to screen (keep the first 10 that qualify, in this order, and log the rest with the reason they failed):

1. crates.io crate page, e.g. https://crates.io/crates/serde (license, repository, description)
2. Docker Hub official image, e.g. https://hub.docker.com/_/python (description sentence, maintainer, a supported tag family)
3. Artifact Hub Helm chart, e.g. https://artifacthub.io/packages/helm/bitnami/nginx (publisher, license, description)
4. VS Code Marketplace, e.g. https://marketplace.visualstudio.com/items?itemName=ms-python.python (publisher, description, repository)
5. Open VSX, e.g. https://open-vsx.org/extension/redhat/java (publisher, license, description)
6. Chrome Web Store item, one extension (developer, description sentence, category)
7. Kaggle dataset page, one public dataset (owner, license, description sentence)
8. Hugging Face Space, one public Space (owner, title, SDK)
9. Product Hunt product page, one product (maker, tagline, topic)
10. Observable notebook, one public notebook (author, title, first paragraph)
11. Statuspage-style status page (component names)
12. A single-page-app docs site with client-side rendering (title, first paragraph, one code sample line)

There are no login pages and no paywalls, and we don't fetch our own or a vendor's site. A page that blocks plain `curl` (403) qualifies only if the browser render still works without a login.

## Measures

- **Facts found (headline):** for each page, how many of its 3 facts appear in the returned text (case-insensitive regex, written in step 3). Reported as found/30 per API and variant, plus the per-page table.
- **Words returned:** the word count of the returned text, next to the word count of the browser-rendered page's main text (Playwright `innerText` of `main` or `body`). Reported as a median ratio, with the caveat that more words can mean more boilerplate.
- **Failures:** HTTP errors, timeouts, empty text. Listed by page, never dropped.
- **Latency:** recorded, but not a headline. It depends on the client network.

Every match is checked by hand before publishing, as in the freshness check.

## Steps (all on Keith's Mac)

1. **Screen candidates (no vendor calls).** Run `python3 screen.py candidates.json` (curl plus Playwright). It writes `screen.json`, which records each candidate as qualified or not and why. Needs `pip install playwright && playwright install chromium`.
2. **Write facts.** For the 10 qualifying pages, write 3 facts each with match patterns into `tasks.json`, copied from the browser render. Check that each pattern doesn't match the raw HTML.
3. **Freeze.**
   - Read each vendor's docs for its JavaScript option and write the option, with the doc URL and the date read, into `tasks.json`.
   - Commit `tasks.json`, `screen.json` and the scripts to a new public repo, KeithZhai/page-text-check, before any vendor call.
4. **Run 1 (needs Keith's yes).** `set -a; . ~/.tinyfish-vendors.env; set +a; python3 run.py data/run1` makes one call per page, API and variant, and saves raw JSON per call. Keys are never written.
5. **Browser baseline.** `python3 baseline.py data/run1` renders each page with Playwright in the same hour and stores `innerText` for the word-count ratio and a fresh fact check. If a fact disappeared from the live page, that page is flagged and not scored.
6. **Run 2,** on another day, with the same commands into `data/run2`.
7. **Score.** `python3 score.py data/run1 data/run2` produces the tables. Then check every match by hand.
8. **Publish:**
   - README with the result, method and limits, including the disclosure that TinyFish ran it.
   - A dataset with one row per call on Hugging Face (keithzhai/page-text-check).
   - Add one line to the "Other public results" sections only if the result is accurate as stated.

Steps 1 to 3 cost nothing and can start now. Steps 4 to 6 spend 60 calls per run per vendor and need Keith's yes for Firecrawl and Jina.

## Limits to state up front

- 10 pages from one machine and location, on two days.
- Pages chosen by TinyFish. We reduce selection bias by screening in a fixed order before any vendor call.
- Fetch APIs change their rendering choices often, so rerun before relying on the result.
- Facts found measures completeness, not cleanliness. A response can hold the facts and a lot of navigation text.

## Rules carried over

- No pricing, limit or speed claims in the write-up.
- Never "fastest". Quote it as a spot check with its scope.
- Never type or print a key.
- No reruns on competitor keys without asking.
- Code sends `X-TF-Client-Name`.
