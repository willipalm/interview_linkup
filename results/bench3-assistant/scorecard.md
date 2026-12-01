# Scorecard: 20261129-234844-bench3-assistant

Questions: **bench3** · split: **all** · rows: 26 · agent: `claude-opus-5-5 via Claude Code (assistant mode, writes its own searches)` (effort n/a) · judge: `claude-opus-5-5 via Claude Code` · date filter on point-in-time rows: off · as-of date in query text: off · run date: 2026-11-29

> All rows, dev and test together. The dev rows were used for tuning linkup-tuned, so report test-split numbers for that arm.

## Summary

| Arm | Correct | Incorrect | Not attempted | Accuracy when attempted | F1 | Errors | Authoritative citations | Gold-source hit | Result metadata complete | Searches / q | p50 search ms | p50 answer s | LLM $ / q | Search $ / q (list) | Search $ / correct |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| linkup-assistant | **25/26** | 0 | 1 | 100% | 0.98 | 0 | 28/173 | 13/26 | 59% of 757 | 3.0 | 1780 | 1.9 | 0.000 | 0.031 | 0.0320 |
| perplexity-assistant | **26/26** | 0 | 0 | 100% | 1.00 | 0 | 69/163 | 21/26 | 70% of 548 | 2.5 | 397 | 0.4 | 0.000 | 0.013 | 0.0127 |
| parallel-assistant | **25/26** | 0 | 1 | 100% | 0.98 | 0 | 96/183 | 25/26 | 78% of 580 | 2.2 | 2176 | 2.1 | 0.000 | 0.011 | 0.0116 |
| claude-assistant | **24/26** | 0 | 2 | 100% | 0.96 | 0 | 69/123 | 23/26 | 0% of 0 | 4.2 | — | 0.0 | 0.000 | — | — |

Grading: SimpleQA grader (openai/simple-evals) plus this benchmark's required-facts rules. Not attempted = the answer doesn't give the required facts but contradicts nothing (an honest "couldn't find it" lands here). Accuracy when attempted = correct / (correct + incorrect); F1 is SimpleQA's harmonic mean of that and overall correct. An API that guesses less scores higher on accuracy when attempted.

Result metadata complete = the result has a URL, a title and a publish date (publisher comes from the URL). Search $ = vendor list price per call x calls: Linkup $0.005 fast/standard, $0.05 deep (searchResults); Perplexity Search API $0.005 per request; Parallel Search API $0.005 per request in its default advanced mode with 10 results (pricing pages read 2026-11-24). Search $ / correct = total search spend / correct answers; it leaves out the answering model, which is the same for every arm. — = no checked list price. Contract pricing will differ.

## Head-to-head (paired, same questions)

| Linkup arm | vs | Only Linkup right | Only competitor right | Both right | Both wrong |
|---|---|---|---|---|---|
| linkup-assistant | perplexity-assistant | 0 | 1 | 25 | 0 |
| linkup-assistant | parallel-assistant | 0 | 0 | 25 | 1 |
| linkup-assistant | claude-assistant | 1 | 0 | 24 | 1 |

## By team

| Team | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|
| tech (n=8) | 8/8 | 8/8 | 8/8 | 8/8 |
| legal_rc (n=6) | 6/6 | 6/6 | 6/6 | 6/6 |
| tax_hr (n=3) | 3/3 | 3/3 | 3/3 | 3/3 |
| invest (n=9) | 8/9 | 9/9 | 8/9 | 7/9 |

## By question type

| Question type | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|
| P1 news / freshness (n=11) | 10/11 | 11/11 | 10/11 | 9/11 |
| P2 official source (n=1) | 1/1 | 1/1 | 1/1 | 1/1 |
| P4 multi-hop (n=14) | 14/14 | 14/14 | 14/14 | 14/14 |

## By freshness

| Freshness | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|
| volatile (n=14) | 13/14 | 14/14 | 13/14 | 12/14 |
| slow (n=12) | 12/12 | 12/12 | 12/12 | 12/12 |

## By workflow

| Workflow | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|
| chat Q&A (no workflow) (n=26) | 25/26 | 26/26 | 25/26 | 24/26 |

## By source benchmark

| Source benchmark | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|
| bench3-cisa-kev (n=2) | 2/2 | 2/2 | 2/2 | 2/2 |
| bench3-cisa-kev+nvd (n=5) | 5/5 | 5/5 | 5/5 | 5/5 |
| bench3-federal-register (n=8) | 8/8 | 8/8 | 8/8 | 8/8 |
| bench3-github-releases (n=1) | 1/1 | 1/1 | 1/1 | 1/1 |
| bench3-irs-newsroom (n=1) | 1/1 | 1/1 | 1/1 | 1/1 |
| bench3-reuters (n=1) | 0/1 | 1/1 | 0/1 | 0/1 |
| bench3-sec-8k (n=3) | 3/3 | 3/3 | 3/3 | 2/3 |
| bench3-sec-proxy (n=1) | 1/1 | 1/1 | 1/1 | 1/1 |
| bench3-sec-xbrl (n=4) | 4/4 | 4/4 | 4/4 | 4/4 |

Cells: correct/n, with (k✗) = answers graded INCORRECT. Freshness: breaking = event in the last ~7 days, volatile = can change within weeks, point-in-time twin = asked as of a past date with the date filter on.

## Per question

✅ correct · ❌ incorrect · ➖ not attempted · ⚠️ error

| ID | Team | Pattern | Trap | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant | Linkup only? |
|---|---|---|---|---|---|---|---|---|
| INV-B3-DEEP-BRZE | invest | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-DEEP-RENT | invest | P1 |  | ➖ | ✅ | ➖ | ➖ | **Linkup loses** |
| INV-B3-MH-AALUAL | invest | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-BK1 | invest | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-BK2 | invest | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-DALUAL | invest | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-HCATHC | invest | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-MH-MGMCZR | invest | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| INV-B3-WIN-BK | invest | P1 |  | ✅ | ✅ | ✅ | ➖ |  |
| LRC-B3-MH-DOLDL | legal_rc | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-MH-SECDL | legal_rc | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-WIN-FED | legal_rc | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-WIN-FINCEN | legal_rc | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-WIN-OFAC | legal_rc | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| LRC-B3-WIN-SECPR | legal_rc | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| TAX-B3-DEEP-IRS27 | tax_hr | P2 |  | ✅ | ✅ | ✅ | ✅ |  |
| TAX-B3-WIN-EBSA | tax_hr | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| TAX-B3-WIN-IRS | tax_hr | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-MH-KEV1 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-MH-KEV2 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-MH-KEV3 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-MH-KEV4 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-MH-KEV5 | tech | P4 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-WIN-CISIV | tech | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-WIN-KEV | tech | P1 |  | ✅ | ✅ | ✅ | ✅ |  |
| TECH-B3-WIN-OWUI | tech | P1 |  | ✅ | ✅ | ✅ | ✅ |  |

## Where Linkup loses (a competitor got it right)

Root-cause each one (retrieval miss, stale index, wrong entity, LLM synthesis) and send it to Linkup engineering.

- **INV-B3-DEEP-RENT** (linkup-assistant): Court, judge, date, standard, lease window and about 1 million units are right, but the required 'of 2.3 million rental units' (or nearly half) is not given. Missing: about 1 million of 2.3 million rental units (the 2.3 million total / nearly-half share is absent)

## Caveats

- parallel-assistant: `to_date` not supported, so the filter wasn't applied (capability gap)
