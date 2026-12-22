# Run 1: hand check of every match (Dec 22, 2026)

The frozen facts are unchanged. Every call's returned text was checked against all 3 facts for its page.

## Strict misses caused by Markdown formatting (content was present)

All of these are Firecrawl and Jina Reader. TinyFetch had none.

- **P01, fact 2:** crates.io styles "**ser**ializing" and "**de**serializing". Firecrawl and Jina return `_ser_ ializing`, so the phrase doesn't match strictly. The content is there.
- **P17, fact 3:** Firecrawl and Jina return "Installation is done using the" followed by a line break and a link (`[npm install command](...)`). The content is there.
- **P22, facts 1 and 2:** "Cloud Native Computing Foundation" and "prometheus.io" are links in Firecrawl and Jina output. The content is there.

`python3 score_normalized.py data/run1` rescores after removing Markdown link syntax, emphasis inside words, and line breaks:

| API | Facts found (strict, as frozen) | Facts found (Markdown normalized) |
|---|---|---|
| Firecrawl (plain and with waitFor) | 19/30 | 23/30 |
| Jina Reader (plain and with browser engine) | 18/30 | 22/30 |
| TinyFetch | 10/30 | 10/30 |

**Both scores will be reported.** The strict score is the preregistered measure. The normalized score corrects formatting misses found in this hand check. No miss in the other direction was found: no strict match landed on text unrelated to the fact.

## Other observations

- **P05, fact 1:** the display name "Language Support for Java(TM) by Red Hat" is only in the `title` field of TinyFetch's and Jina's responses, not in the body text. Titles are not scored, as frozen.
- **Variants:** for 9 of 10 pages, the plain and JavaScript variants returned identical text for both Firecrawl and Jina. The extra options changed little on these pages.
- **Firecrawl and Jina ran on keyless tiers** (DEVIATIONS 4).
