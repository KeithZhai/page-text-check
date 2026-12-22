# page-text-check

A planned, small, reproducible check: when a page only shows its content after JavaScript runs, does a fetch API return that content? It compares TinyFetch, Firecrawl and Jina Reader on 10 such pages, with 3 known facts per page.

**Status: frozen (Dec 22, 2026).** The pages, the 30 facts, the API options and the scripts are fixed in this commit. No vendor has been called yet. The method is in [PLAN.md](PLAN.md). The candidate pages are in [candidates.json](candidates.json), listed in the order they will be screened. Every later change is committed with a date, so the history shows what was fixed before the first call.

**Disclosure:** this is planned and run by people at TinyFish, which makes TinyFetch. The plan, the pages, the facts and the scoring are fixed and public before any vendor call. The result is published whichever way it goes.

## Step 1: screen the candidates (no vendor calls)

```bash
pip install playwright && playwright install chromium
python3 screen.py candidates.json screen
```

`screen.py` fetches each page twice: once as raw HTML (no JavaScript) and once rendered in headless Chromium. It saves both texts and their word counts. A page qualifies when its 3 facts are missing from the raw HTML but present after rendering.

## Later steps

```bash
python3 check_facts.py              # every fact: absent from raw HTML, present after render
python3 run.py data/run1            # 50 calls; keys from env, never written
python3 baseline.py data/run1       # browser baseline in the same hour
python3 score.py data/run1
```

## License

MIT
