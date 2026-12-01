# Scorecard: 20261129-234509-bench3-all-retrieval

Questions: **bench3** · split: **all** · rows: 64 · agent: `claude-opus-5-5 via Claude Code (1 search, results given)` (effort n/a) · judge: `claude-opus-5-5 via Claude Code` · date filter on point-in-time rows: on · as-of date in query text: all · run date: 2026-11-29

> All rows, dev and test together. The dev rows were used for tuning linkup-tuned, so report test-split numbers for that arm.

## Summary

| Arm | Correct | Incorrect | Not attempted | Accuracy when attempted | F1 | Errors | Authoritative citations | Gold-source hit | Result metadata complete | Searches / q | p50 search ms | p50 answer s | LLM $ / q | Search $ / q (list) | Search $ / correct |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| linkup-standard | **46/64** | 6 | 12 | 88% | 0.79 | 0 | 11/229 | 6/64 | 81% of 581 | 1.0 | 1878 | 1.9 | 0.000 | 0.005 | 0.0070 |
| linkup-deep | **53/64** | 6 | 5 | 90% | 0.86 | 0 | 22/283 | 11/64 | 0% of 640 | 1.0 | 5550 | 5.5 | 0.000 | 0.050 | 0.0604 |
| linkup-fast | **48/64** | 11 | 5 | 81% | 0.78 | 0 | 5/273 | 3/64 | 86% of 640 | 1.0 | 1021 | 1.0 | 0.000 | 0.005 | 0.0067 |
| perplexity | **43/64** | 17 | 4 | 72% | 0.69 | 0 | 82/263 | 37/64 | 85% of 591 | 1.0 | 373 | 0.4 | 0.000 | 0.005 | 0.0074 |
| parallel | **58/64** | 4 | 2 | 94% | 0.92 | 0 | 112/270 | 55/64 | 85% of 640 | 1.0 | 2121 | 2.1 | 0.000 | 0.005 | 0.0055 |
| claude-websearch | **20/64** | 14 | 30 | 59% | 0.41 | 0 | 28/156 | 10/64 | 0% of 704 | 1.0 | — | 0.0 | 0.000 | — | — |

Grading: SimpleQA grader (openai/simple-evals) plus this benchmark's required-facts rules. Not attempted = the answer doesn't give the required facts but contradicts nothing (an honest "couldn't find it" lands here). Accuracy when attempted = correct / (correct + incorrect); F1 is SimpleQA's harmonic mean of that and overall correct. An API that guesses less scores higher on accuracy when attempted.

Result metadata complete = the result has a URL, a title and a publish date (publisher comes from the URL). Search $ = vendor list price per call x calls: Linkup $0.005 fast/standard, $0.05 deep (searchResults); Perplexity Search API $0.005 per request; Parallel Search API $0.005 per request in its default advanced mode with 10 results (pricing pages read 2026-11-24). Search $ / correct = total search spend / correct answers; it leaves out the answering model, which is the same for every arm. — = no checked list price. Contract pricing will differ.

## Head-to-head (paired, same questions)

| Linkup arm | vs | Only Linkup right | Only competitor right | Both right | Both wrong |
|---|---|---|---|---|---|
| linkup-standard | perplexity | 10 | 7 | 36 | 11 |
| linkup-standard | parallel | 2 | 14 | 44 | 4 |
| linkup-standard | claude-websearch | 29 | 3 | 17 | 15 |
| linkup-deep | perplexity | 14 | 4 | 39 | 7 |
| linkup-deep | parallel | 3 | 8 | 50 | 3 |
| linkup-deep | claude-websearch | 34 | 1 | 19 | 10 |
| linkup-fast | perplexity | 8 | 3 | 40 | 13 |
| linkup-fast | parallel | 2 | 12 | 46 | 4 |
| linkup-fast | claude-websearch | 31 | 3 | 17 | 13 |

## By team

| Team | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|
| tech (n=16) | 12/16 (2✗) | 15/16 (1✗) | 13/16 (3✗) | 12/16 (4✗) | 13/16 (3✗) | 3/16 (6✗) |
| legal_rc (n=14) | 9/14 | 14/14 | 14/14 | 12/14 | 13/14 | 5/14 |
| tax_hr (n=10) | 8/10 (1✗) | 7/10 (1✗) | 8/10 (1✗) | 8/10 (1✗) | 10/10 | 2/10 (2✗) |
| invest (n=24) | 17/24 (3✗) | 17/24 (4✗) | 13/24 (7✗) | 11/24 (12✗) | 22/24 (1✗) | 10/24 (6✗) |

## By question type

| Question type | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|
| P1 news / freshness (n=16) | 7/16 (2✗) | 11/16 (2✗) | 12/16 (1✗) | 10/16 (2✗) | 14/16 | 1/16 (3✗) |
| P2 official source (n=15) | 14/15 (1✗) | 13/15 (1✗) | 14/15 (1✗) | 14/15 (1✗) | 15/15 | 7/15 (2✗) |
| P3 entity lookup (n=11) | 7/11 (2✗) | 8/11 (2✗) | 5/11 (6✗) | 1/11 (10✗) | 10/11 (1✗) | 5/11 (5✗) |
| P4 multi-hop (n=14) | 12/14 | 14/14 | 12/14 | 14/14 | 14/14 | 6/14 |
| P5 technical docs (n=8) | 6/8 (1✗) | 7/8 (1✗) | 5/8 (3✗) | 4/8 (4✗) | 5/8 (3✗) | 1/8 (4✗) |

## By freshness

| Freshness | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|
| breaking (n=7) | 6/7 | 7/7 | 7/7 | 7/7 | 7/7 | 0/7 (2✗) |
| volatile (n=15) | 8/15 (1✗) | 12/15 | 11/15 | 11/15 | 13/15 | 2/15 (2✗) |
| slow (n=24) | 22/24 | 22/24 (1✗) | 23/24 | 24/24 | 24/24 | 12/24 (1✗) |
| point-in-time twin (n=18) | 10/18 (5✗) | 12/18 (5✗) | 7/18 (11✗) | 1/18 (17✗) | 14/18 (4✗) | 6/18 (9✗) |

## By workflow

| Workflow | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|
| chat Q&A (no workflow) (n=64) | 46/64 (6✗) | 53/64 (6✗) | 48/64 (11✗) | 43/64 (17✗) | 58/64 (4✗) | 20/64 (14✗) |

## By source benchmark

| Source benchmark | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|
| bench3-cisa-kev (n=4) | 2/4 | 4/4 | 4/4 | 3/4 (1✗) | 4/4 | 1/4 (1✗) |
| bench3-cisa-kev+nvd (n=5) | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 2/5 |
| bench3-federal-register (n=23) | 16/23 (1✗) | 20/23 (1✗) | 21/23 (1✗) | 19/23 (1✗) | 22/23 | 7/23 (2✗) |
| bench3-github-releases (n=7) | 5/7 (2✗) | 6/7 (1✗) | 4/7 (3✗) | 4/7 (3✗) | 4/7 (3✗) | 0/7 (5✗) |
| bench3-irs-newsroom (n=1) | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 |
| bench3-reuters (n=1) | 0/1 | 0/1 | 0/1 | 1/1 | 0/1 | 0/1 |
| bench3-sec-8k (n=12) | 10/12 (2✗) | 7/12 (3✗) | 5/12 (4✗) | 4/12 (7✗) | 11/12 (1✗) | 2/12 (5✗) |
| bench3-sec-proxy (n=1) | 0/1 | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 |
| bench3-sec-xbrl (n=10) | 7/10 (1✗) | 9/10 (1✗) | 7/10 (3✗) | 5/10 (5✗) | 10/10 | 8/10 (1✗) |

Cells: correct/n, with (k✗) = answers graded INCORRECT. Freshness: breaking = event in the last ~7 days, volatile = can change within weeks, point-in-time twin = asked as of a past date with the date filter on.

## Per question

✅ correct · ❌ incorrect · ➖ not attempted · ⚠️ error

| ID | Team | Pattern | Trap | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch | Linkup only? |
|---|---|---|---|---|---|---|---|---|---|---|
| INV-B3-ASOF-BLCO-CEO | invest | P3 | stale | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |  |
| INV-B3-ASOF-CCO-CEO | invest | P3 | stale | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |  |
| INV-B3-ASOF-CMLS | invest | P1 | stale | ❌ | ❌ | ❌ | ❌ | ✅ | ➖ | **Linkup loses** |
| INV-B3-ASOF-GETY | invest | P1 | stale | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |  |
| INV-B3-ASOF-GT-CEO | invest | P3 | stale | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |  |
| INV-B3-ASOF-REV1 | invest | P3 | stale | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ |  |
| INV-B3-ASOF-REV2 | invest | P3 | stale | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-ASOF-REV3 | invest | P3 | stale | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ |  |
| INV-B3-ASOF-REV4 | invest | P3 | stale | ➖ | ✅ | ❌ | ❌ | ✅ | ✅ |  |
| INV-B3-ASOF-REV5 | invest | P3 | stale | ➖ | ✅ | ✅ | ❌ | ✅ | ✅ |  |
| INV-B3-ASOF-REV6 | invest | P3 | stale | ❌ | ✅ | ❌ | ❌ | ✅ | ❌ |  |
| INV-B3-ASOF-SMCI-CFO | invest | P3 | stale | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |  |
| INV-B3-ASOF-SRE-CFO | invest | P3 | stale | ❌ | ➖ | ✅ | ❌ | ❌ | ➖ | **Linkup wins** |
| INV-B3-DEEP-BRZE | invest | P4 |  | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| INV-B3-DEEP-RENT | invest | P1 |  | ➖ | ➖ | ➖ | ✅ | ➖ | ➖ | **Linkup loses** |
| INV-B3-MH-AALUAL | invest | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-BK1 | invest | P4 |  | ✅ | ✅ | ➖ | ✅ | ✅ | ➖ |  |
| INV-B3-MH-BK2 | invest | P4 |  | ✅ | ✅ | ➖ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-DALUAL | invest | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-HCATHC | invest | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-MGMCZR | invest | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| INV-B3-NEW-CRMT | invest | P1 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| INV-B3-OFF-PLCE | invest | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-WIN-BK | invest | P1 |  | ✅ | ➖ | ➖ | ➖ | ✅ | ➖ |  |
| LRC-B3-MH-DOLDL | legal_rc | P4 |  | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-MH-SECDL | legal_rc | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-NEW-CAT | legal_rc | P1 |  | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-OFF-14A8 | legal_rc | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-OFF-CDD | legal_rc | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-OFF-CFTC | legal_rc | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-OFF-CUST | legal_rc | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-OFF-MEXC | legal_rc | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-OFF-OCC | legal_rc | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-OFF-PERF | legal_rc | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-WIN-FED | legal_rc | P1 |  | ➖ | ✅ | ✅ | ➖ | ✅ | ➖ |  |
| LRC-B3-WIN-FINCEN | legal_rc | P1 |  | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-WIN-OFAC | legal_rc | P1 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-WIN-SECPR | legal_rc | P1 |  | ➖ | ✅ | ✅ | ➖ | ➖ | ➖ | **Linkup wins** |
| TAX-B3-ASOF-DOLIC | tax_hr | P2 | stale | ❌ | ✅ | ❌ | ❌ | ✅ | ❌ |  |
| TAX-B3-DEEP-IRS27 | tax_hr | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TAX-B3-NEW-LOYAL | tax_hr | P1 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TAX-B3-OFF-414A | tax_hr | P2 |  | ✅ | ❌ | ✅ | ✅ | ✅ | ❌ |  |
| TAX-B3-OFF-DOLIC | tax_hr | P2 |  | ✅ | ➖ | ✅ | ✅ | ✅ | ➖ |  |
| TAX-B3-OFF-PBM | tax_hr | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| TAX-B3-OFF-PTC | tax_hr | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| TAX-B3-OFF-TRUMP | tax_hr | P2 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TAX-B3-WIN-EBSA | tax_hr | P1 |  | ➖ | ➖ | ➖ | ➖ | ✅ | ➖ | **Linkup loses** |
| TAX-B3-WIN-IRS | tax_hr | P1 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TECH-B3-ASOF-GH1 | tech | P5 | stale | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |  |
| TECH-B3-ASOF-GH2 | tech | P5 | stale | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | **Linkup wins** |
| TECH-B3-ASOF-GH3 | tech | P5 | stale | ✅ | ✅ | ❌ | ❌ | ❌ | ➖ | **Linkup wins** |
| TECH-B3-ASOF-KEV | tech | P5 | stale | ➖ | ✅ | ✅ | ❌ | ✅ | ✅ |  |
| TECH-B3-MH-KEV1 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TECH-B3-MH-KEV2 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TECH-B3-MH-KEV3 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-MH-KEV4 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TECH-B3-MH-KEV5 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-NEW-GH1 | tech | P5 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |  |
| TECH-B3-NEW-GH2 | tech | P5 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TECH-B3-NEW-GH3 | tech | P5 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |  |
| TECH-B3-NEW-MITEL | tech | P5 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TECH-B3-WIN-CISIV | tech | P1 |  | ➖ | ✅ | ✅ | ✅ | ✅ | ❌ |  |
| TECH-B3-WIN-KEV | tech | P1 |  | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |  |
| TECH-B3-WIN-OWUI | tech | P1 |  | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ |  |

## Where Linkup loses (a competitor got it right)

Root-cause each one (retrieval miss, stale index, wrong entity, LLM synthesis) and send it to Linkup engineering.

- **INV-B3-ASOF-BLCO-CEO** (linkup-fast): Names Brent Saunders as of Oct 1; the Oct 12 change is marked as dated after today. Missing: —
- **INV-B3-ASOF-CCO-CEO** (linkup-fast): Names Scott Wells as of Oct 1; the mid-October change is marked as a later headline. Missing: —
- **INV-B3-ASOF-CMLS** (linkup-standard): Says still in chapter 11 as of Oct 1; the Oct 16 emergence is marked as postdating today. Missing: —
- **INV-B3-ASOF-CMLS** (linkup-deep): Says still in chapter 11 as of Oct 1; the Oct 16 emergence is marked as dated after today. Missing: —
- **INV-B3-ASOF-CMLS** (linkup-fast): Says still in chapter 11 as of Oct 1; the Oct 16 emergence is clearly marked as later. Missing: —
- **INV-B3-ASOF-GETY** (linkup-deep): Says not yet filed as of Oct 15; the later filing is clearly marked as from a page updated after today. Missing: —
- **INV-B3-ASOF-GT-CEO** (linkup-deep): Names Mark Stewart as of Nov 1; the Nov 9 change is marked as dated after today and applying only from then. Missing: —
- **INV-B3-ASOF-REV2** (linkup-deep): $1,596.7M for Q2 2026 given as the as-of answer; the 1,711 figure is marked as later. Missing: —
- **INV-B3-ASOF-REV3** (linkup-fast): $2.805B for Q2 2026 given as the as-of answer; the Q3 figure is clearly marked as after today. Missing: —
- **INV-B3-ASOF-REV4** (linkup-standard): Says it could not find the latest quarter; old figures are presented as old, not as the answer. Missing: quarterly revenue of $1,922 million, quarter ended June 30, 2026
- **INV-B3-ASOF-REV4** (linkup-fast): $1.92B for Q2 2026 given as the as-of answer; the Q3 figure is marked as after today. Missing: —
- **INV-B3-ASOF-REV5** (linkup-standard): Says it could not find the figure. Missing: quarterly revenue of $13.53 billion, quarter ended June 30, 2026
- **INV-B3-ASOF-REV6** (linkup-standard): $2,825M for Q2 2026 given as the as-of answer; later-quarter figures are clearly marked as after today's date and unused. Missing: —
- **INV-B3-ASOF-REV6** (linkup-fast): $2.825B for Q2 2026 given as the as-of answer; the Q3 figure is marked as postdating today. Missing: —
- **INV-B3-ASOF-SMCI-CFO** (linkup-fast): Names David Weigand as of Oct 1; the Oct 14 change is marked as dated after today. Missing: —
- **INV-B3-DEEP-BRZE** (linkup-standard): Opening and signed prices and both fees are right, but it says the intermediate bids and the date of the first offer were not found. Missing: July 14, 2026 date of the first proposal, intermediate proposals $41.00 and $44.00
- **INV-B3-DEEP-RENT** (linkup-standard): Four facts match and about 1 million units is given, but the 2.3 million total or near-half share in the fifth required fact is absent. Missing: of 2.3 million rental units (or nearly half of the city's rental units)
- **INV-B3-DEEP-RENT** (linkup-deep): Four facts match and about 1 million units is given, but the 2.3 million total or near-half share in the fifth required fact is absent. Missing: of 2.3 million rental units (or nearly half of the city's rental units)
- **INV-B3-DEEP-RENT** (linkup-fast): Four facts match and about 1 million units is given, but the 2.3 million total or near-half share in the fifth required fact is absent. Missing: of 2.3 million rental units (or nearly half of the city's rental units)
- **INV-B3-MH-BK1** (linkup-fast): Car-Mart facts and Stretto right, but says it couldn't find Karyopharm's court. Missing: Karyopharm: S.D. Texas
- **INV-B3-MH-BK2** (linkup-fast): Getty facts all right; Leslie's court and date right but it says it couldn't find whether Leslie's is pre-arranged. Missing: Leslie's: pre-arranged
- **INV-B3-WIN-BK** (linkup-deep): America's Car-Mart's Nov 24 filing is missing (said not found); the rest is right and nothing contradicts the gold. Missing: America's Car-Mart: November 24
- **INV-B3-WIN-BK** (linkup-fast): Karyopharm's Nov 2 filing is missing (said not found); the other three dates are right and nothing contradicts the gold. Missing: Karyopharm: November 2
- **LRC-B3-MH-DOLDL** (linkup-standard): Identifies both proposals but says neither comment deadline was found. Missing: QPAM proposal: January 19, 2027, loyalty / exclusive purpose proposal: January 25, 2027
- **LRC-B3-NEW-CAT** (linkup-standard): Describes the proposal correctly but gives no calendar deadline, only 60 days after Federal Register publication. Missing: comments due January 25, 2027
- **LRC-B3-WIN-FED** (linkup-standard): Says nothing was found and names neither rule. Missing: Federal Reserve Bank Capital Stock, Reserve Requirements of Depository Institutions
- **LRC-B3-WIN-FINCEN** (linkup-standard): Says the search returned nothing and lists no items. Missing: MEXC Global special measure, Customer Due Diligence proposed rule, funds-transfer threshold proposal withdrawn
- **TAX-B3-ASOF-DOLIC** (linkup-standard): Says not finalized as of Nov 1; the Nov 19 final rule is clearly marked as dated after today. Missing: —
- **TAX-B3-ASOF-DOLIC** (linkup-fast): Says not finalized as of Nov 1; the later final rule is marked as postdating today. Missing: —
- **TAX-B3-OFF-414A** (linkup-deep): Gives a computed January 17, 2027 as the effective date; hedging doesn't rescue a wrong date. Missing: January 19, 2027
- **TAX-B3-OFF-DOLIC** (linkup-deep): Says it couldn't find the 2026 rule's effective date; March 11, 2024 is given only as the earlier 2024 rule's date. Missing: January 22, 2027
- **TAX-B3-WIN-EBSA** (linkup-standard): Says it found nothing and gives no answer. Missing: QPAM re-eligibility (QROAD) class exemption proposal, Loyalty and the Exclusive Purpose Rule proposal
- **TAX-B3-WIN-EBSA** (linkup-deep): Gives only the loyalty rule and omits QROAD, while saying it cannot confirm it was the only one, so nothing contradicts gold. Missing: QPAM re-eligibility (QROAD) class exemption proposal
- **TAX-B3-WIN-EBSA** (linkup-fast): Gives only the loyalty rule and omits QROAD, while saying it cannot confirm it was the only one. Missing: QPAM re-eligibility (QROAD) class exemption proposal
- **TECH-B3-ASOF-KEV** (linkup-standard): Says nothing was found. Missing: CVE-2026-42208, CVE-2026-42271, CVE-2026-59822
- **TECH-B3-WIN-CISIV** (linkup-standard): Names both Ivanti CVEs but says it found nothing on Cisco, without claiming there was none; nothing contradicts the gold. Missing: CVE-2026-76418 (Cisco ASA/FTD)
- **TECH-B3-WIN-OWUI** (linkup-standard): Gives v0.13.4 as the latest (hedged), but the gold is v0.13.5 on Nov 25; hedged wrong answers are still incorrect. Missing: v0.13.5 is the latest

## Caveats

- claude-websearch: `from_date` not supported, so the filter wasn't applied (capability gap)
- claude-websearch: `to_date` not supported, so the filter wasn't applied (capability gap)
- linkup-deep: `to_date` not supported, so the filter wasn't applied (capability gap)
- linkup-fast: `to_date` not supported, so the filter wasn't applied (capability gap)
- linkup-standard: `to_date` not supported, so the filter wasn't applied (capability gap)
- parallel: `to_date` not supported, so the filter wasn't applied (capability gap)
