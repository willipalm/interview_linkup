# Retrieval scorecard: 20261129-234509-bench3-all-retrieval

Questions: **bench3** · split: **all** · rows: 64 · one search per question and arm, query as typed · no LLM · as-of date in query text on point-in-time rows: all · run date: 2026-11-29

These metrics need no model. Correctness comes after the Claude Code session answers and grades (see handoff/INSTRUCTIONS.md), in scorecard.md.

| Arm | Errors | Results / q | Evidence in results | Chance match | Gold source in results | Benchmark page returned | Authoritative share of results | Metadata complete | Point-in-time leaks | p50 search ms | Search $ / q (list) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| linkup-standard | 0 | 9.1 | 35/64 | 3 | 9/64 | 0/64 | 8% | 81% | 0/160 dated after cutoff | 1878 | 0.005 |
| linkup-deep | 0 | 10.0 | 39/64 | 3 | 15/64 | 0/64 | 8% | 0% | 0/180 dated after cutoff | 5550 | 0.050 |
| linkup-fast | 0 | 10.0 | 40/64 | 4 | 4/64 | 0/64 | 1% | 86% | 0/180 dated after cutoff | 1021 | 0.005 |
| perplexity | 0 | 9.2 | 38/64 | 5 | 38/64 | 0/64 | 29% | 85% | 0/180 dated after cutoff | 373 | 0.005 |
| parallel | 0 | 10.0 | 40/64 | 2 | 61/64 | 0/64 | 32% | 85% | 0/180 dated after cutoff | 2121 | 0.005 |

- **Evidence in results**: a required fact or acceptable variant appears word for word in a result's title or content, or, for numeric facts ("rounding errors are allowed", "accept $X to $Y"), the gold number does (±0.5%, any thousand/million scale) or a money amount inside the accepted range does. A rough recall proxy: it misses paraphrases, and on number-heavy pages it can hit by luck.
- **Chance match**: the same check with each question's facts tested against a different question's results (same question type). Read evidence as the gap above this, not the raw count.
- **Benchmark page returned**: questions where the arm returned a page that republishes the source benchmark with its answers (the dataset, a mirror, a published results file). Those results are removed from every other column and from the handoff, so no arm gets credit for finding the answer key.
- **Gold source in results**: a result's domain matches a gold source's domain, over the questions that have a gold source other than the benchmark itself.
- **Point-in-time leaks**: results whose publish date is after the row's cutoff. Results with no date can't be checked, and pages rewritten after publication keep their old date, so this is a lower bound.

## Evidence in results, by team

Chance match in brackets where it is above zero.

| Slice | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel |
|---|---|---|---|---|---|
| invest (n=24) | 9/24 (1) | 11/24 (1) | 10/24 (1) | 11/24 (1) | 11/24 (1) |
| legal_rc (n=14) | 8/14 (1) | 8/14 (1) | 9/14 (1) | 6/14 (1) | 7/14 (1) |
| tax_hr (n=10) | 5/10 | 4/10 | 6/10 | 6/10 | 6/10 |
| tech (n=16) | 13/16 (3) | 16/16 (1) | 15/16 (2) | 15/16 (3) | 16/16 (2) |

## Evidence in results, by question type

Chance match in brackets where it is above zero.

| Slice | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel |
|---|---|---|---|---|---|
| P1 (n=16) | 5/16 | 7/16 | 8/16 | 4/16 | 6/16 |
| P2 (n=15) | 13/15 (1) | 11/15 (2) | 13/15 (2) | 13/15 (3) | 13/15 (1) |
| P3 (n=11) | 4/11 | 5/11 | 5/11 | 5/11 | 5/11 |
| P4 (n=14) | 7/14 | 8/14 | 7/14 | 8/14 | 8/14 |
| P5 (n=8) | 6/8 (2) | 8/8 (1) | 7/8 (2) | 8/8 (2) | 8/8 (1) |

## Evidence in results, by origin

Chance match in brackets where it is above zero.

| Slice | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel |
|---|---|---|---|---|---|
| bench3-cisa-kev (n=4) | 2/4 | 4/4 | 3/4 | 3/4 | 4/4 |
| bench3-cisa-kev+nvd (n=5) | 5/5 (1) | 5/5 | 5/5 | 5/5 (1) | 5/5 (1) |
| bench3-federal-register (n=23) | 12/23 (1) | 11/23 (1) | 14/23 (1) | 11/23 (2) | 12/23 (1) |
| bench3-github-releases (n=7) | 6/7 (2) | 7/7 (1) | 7/7 (2) | 7/7 (2) | 7/7 (1) |
| bench3-irs-newsroom (n=1) | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 |
| bench3-reuters (n=1) | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 |
| bench3-sec-8k (n=12) | 2/12 (1) | 3/12 (1) | 2/12 (1) | 3/12 (1) | 3/12 (1) |
| bench3-sec-proxy (n=1) | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 |
| bench3-sec-xbrl (n=10) | 5/10 (1) | 6/10 (1) | 6/10 (2) | 6/10 (1) | 6/10 (3) |

## Evidence in results, by workflow

Chance match in brackets where it is above zero.

| Slice | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel |
|---|---|---|---|---|---|
| chat Q&A (n=64) | 35/64 (3) | 39/64 (3) | 40/64 (4) | 38/64 (5) | 40/64 (2) |
