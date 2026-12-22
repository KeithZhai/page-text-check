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
