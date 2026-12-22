# Deviations from the plan

Every change made after a step started is listed here with its date and reason.

1. **2026-12-22, after step 1:** only 5 of 14 candidates qualified.
   - Four candidates (P04, P08, P09, P10) timed out waiting for the network to go idle. They are re-screened with `--wait=load` (page load event, plus the same 3-second pause).
   - Six candidates (P15 to P20) were appended to the end of the list and are screened in their listed order.
   - The first 10 qualifying pages are still taken in list order: P01 to P14 first, then P15 to P20.
   - No vendor had been called when this change was made.
2. **2026-12-22, after the step 1 retry:** 8 pages qualified (P01, P03, P05, P07, P12, P15, P17, P18).
   - P17 qualifies on facts. Its raw HTML holds the package description, so that description is not used as a fact.
   - P21 to P25 were appended and are screened in order until 10 qualify.
   - No vendor had been called when this change was made.
3. **2026-12-22, freeze (step 3):** 10 pages: P01, P03, P05, P07, P12, P15, P17, P18, P22, P23. That is 30 facts, all absent from the raw HTML and present after rendering (`python3 check_facts.py`).
   - P21 was dropped: its rendered page showed a load error.
   - P24 and P25 were not needed.
   - API options are in `tasks.json`, each with the doc URL and the date it was read.
   - TinyFetch documents no separate JavaScript option, so it has one variant. That makes 50 calls per run instead of the planned 60.
   - Every API is called with caching off (TinyFetch `ttl: 0`, Firecrawl `maxAge: 0`, Jina `X-No-Cache`).
   - No vendor had been called when this commit was made.
4. **2026-12-22, before run 1:** Firecrawl runs on its keyless tier (no account). `run.py` sends no Authorization header when `FIRECRAWL_API_KEY` is unset, and paces keyless Firecrawl calls 6 s apart, because its keyless limits are not published.
   - One unscored probe call (`/v2/scrape`, P01 crates.io/serde, HTTP 200) was made at about 05:28 UTC to confirm the keyless tier works. It is not part of any run.
   - A keyless rate-limit refusal (HTTP 429) is recorded as a failure, as planned. It is listed separately in the write-up so it is not read as a page failure.
