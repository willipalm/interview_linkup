# bench3 report: 20261129-234509-bench3-all-retrieval

64 questions · run date 2026-11-29 · answers and grades by `claude-opus-5-5 via Claude Code` (blinded) · one search per question and arm; the as-of date and any date window go to each vendor's own date filters.

`linkup-recommended` = linkup-deep on two-document questions, linkup-standard elsewhere (scored from the same calls, no extra spend). `claude-websearch` = a Claude Code session with one WebSearch call per question, graded blind with the others.

## Summary

| Arm | Correct | Incorrect | Not attempted | Leaked (as-of rows) | p50 search ms | Search $ / q | $ / correct | Searches / q |
|---|---|---|---|---|---|---|---|---|
| linkup-recommended | **47/64** | 6 | 11 | 5 | 1963 | 0.014 | 0.0193 | 1.0 |
| linkup-standard | **46/64** | 6 | 12 | 5 | 1878 | 0.005 | 0.0070 | 1.0 |
| linkup-deep | **53/64** | 6 | 5 | 5 | 5550 | 0.050 | 0.0604 | 1.0 |
| linkup-fast | **48/64** | 11 | 5 | 11 | 1021 | 0.005 | 0.0067 | 1.0 |
| perplexity | **43/64** | 17 | 4 | 17 | 373 | 0.005 | 0.0074 | 1.0 |
| parallel | **58/64** | 4 | 2 | 3 | 2121 | 0.005 | 0.0055 | 1.0 |
| claude-websearch | **20/64** | 14 | 30 | 9 | — | — | — | 1.0 |

## By slice (pre-registered)

| Slice | linkup-recommended | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|---|
| As-of a past date (n=18) | 10/18 (5✗) | 10/18 (5✗) | 12/18 (5✗) | 7/18 (11✗) | 1/18 (17✗) | 14/18 (4✗) | 6/18 (9✗) |
| Two-document questions (n=13) | 13/13 | 12/13 | 13/13 | 11/13 | 13/13 | 13/13 | 6/13 |
| Date-window monitoring (n=10) | 4/10 (1✗) | 4/10 (1✗) | 8/10 | 8/10 | 6/10 | 9/10 | 1/10 (2✗) |
| Primary-source lookups (n=13) | 13/13 | 13/13 | 11/13 (1✗) | 13/13 | 13/13 | 13/13 | 7/13 (1✗) |
| Last 7 days (n=7) | 6/7 | 6/7 | 7/7 | 7/7 | 7/7 | 7/7 | 0/7 (2✗) |
| Very hard, many facts from one source (n=3) | 1/3 | 1/3 | 2/3 | 2/3 | 3/3 | 2/3 | 0/3 |

Cells: correct/n, (k✗) = answers graded INCORRECT (a confident wrong answer is worse than a miss).

Hypotheses, written before the run (docs/BENCH3.md):

- H1: Linkup (toDate filter) gets more as-of questions right than Parallel (no upper date bound) and at least as many as Perplexity, with fewer leaked answers.
- H2: linkup-deep beats every one-call search arm, at about 10x the price per call.
- H3 (no prior): all three vendors support a start date; Linkup and Perplexity also an end date.
- H4 (no prior).
- H5 (no prior).
- Added 2026-11-28, after the hypotheses were set (no prediction): three very hard questions from documents the user picked.

## By team

| Team | linkup-recommended | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|---|
| tech (n=16) | 12/16 | 12/16 | 15/16 | 13/16 | 12/16 | 13/16 | 3/16 |
| legal_rc (n=14) | 10/14 | 9/14 | 14/14 | 14/14 | 12/14 | 13/14 | 5/14 |
| tax_hr (n=10) | 8/10 | 8/10 | 7/10 | 8/10 | 8/10 | 10/10 | 2/10 |
| invest (n=24) | 17/24 | 17/24 | 17/24 | 13/24 | 11/24 | 22/24 | 10/24 |

## Paired comparisons

Same questions; p = exact two-sided sign test on the questions where exactly one arm is right. p ≥ 0.05 means the gap could be noise at this sample size.

| Linkup arm | vs | Slice | Linkup only | Other only | Both | Neither | p |
|---|---|---|---|---|---|---|---|
| linkup-recommended | perplexity | all | 10 | 6 | 37 | 11 | 0.45 |
| linkup-recommended | perplexity | As-of a past date | 9 | 0 | 1 | 8 | 0.00 |
| linkup-recommended | perplexity | Two-document questions | 0 | 0 | 13 | 0 | 1.00 |
| linkup-recommended | perplexity | Date-window monitoring | 1 | 3 | 3 | 3 | 0.62 |
| linkup-recommended | perplexity | Primary-source lookups | 0 | 0 | 13 | 0 | 1.00 |
| linkup-recommended | perplexity | Last 7 days | 0 | 1 | 6 | 0 | 1.00 |
| linkup-recommended | perplexity | Very hard, many facts from one source | 0 | 2 | 1 | 0 | 0.50 |
| linkup-recommended | parallel | all | 2 | 13 | 45 | 4 | 0.01 |
| linkup-recommended | parallel | As-of a past date | 2 | 6 | 8 | 2 | 0.29 |
| linkup-recommended | parallel | Two-document questions | 0 | 0 | 13 | 0 | 1.00 |
| linkup-recommended | parallel | Date-window monitoring | 0 | 5 | 4 | 1 | 0.06 |
| linkup-recommended | parallel | Primary-source lookups | 0 | 0 | 13 | 0 | 1.00 |
| linkup-recommended | parallel | Last 7 days | 0 | 1 | 6 | 0 | 1.00 |
| linkup-recommended | parallel | Very hard, many facts from one source | 0 | 1 | 1 | 1 | 1.00 |
| linkup-recommended | claude-websearch | all | 30 | 3 | 17 | 14 | 0.00 |
| linkup-recommended | claude-websearch | As-of a past date | 7 | 3 | 3 | 5 | 0.34 |
| linkup-recommended | claude-websearch | Two-document questions | 7 | 0 | 6 | 0 | 0.02 |
| linkup-recommended | claude-websearch | Date-window monitoring | 3 | 0 | 1 | 6 | 0.25 |
| linkup-recommended | claude-websearch | Primary-source lookups | 6 | 0 | 7 | 0 | 0.03 |
| linkup-recommended | claude-websearch | Last 7 days | 6 | 0 | 0 | 1 | 0.03 |
| linkup-recommended | claude-websearch | Very hard, many facts from one source | 1 | 0 | 0 | 2 | 1.00 |

## Per question

| ID | Slice | Team | linkup-recommended | linkup-standard | linkup-deep | linkup-fast | perplexity | parallel | claude-websearch |
|---|---|---|---|---|---|---|---|---|---|
| INV-B3-ASOF-BLCO-CEO | as_of | invest | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| INV-B3-ASOF-CCO-CEO | as_of | invest | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| INV-B3-ASOF-CMLS | as_of | invest | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ➖ |
| INV-B3-ASOF-GETY | as_of | invest | ✅ | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| INV-B3-ASOF-GT-CEO | as_of | invest | ✅ | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| INV-B3-ASOF-REV1 | as_of | invest | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ |
| INV-B3-ASOF-REV2 | as_of | invest | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| INV-B3-ASOF-REV3 | as_of | invest | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ |
| INV-B3-ASOF-REV4 | as_of | invest | ➖ | ➖ | ✅ | ❌ | ❌ | ✅ | ✅ |
| INV-B3-ASOF-REV5 | as_of | invest | ➖ | ➖ | ✅ | ✅ | ❌ | ✅ | ✅ |
| INV-B3-ASOF-REV6 | as_of | invest | ❌ | ❌ | ✅ | ❌ | ❌ | ✅ | ❌ |
| INV-B3-ASOF-SMCI-CFO | as_of | invest | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| INV-B3-ASOF-SRE-CFO | as_of | invest | ❌ | ❌ | ➖ | ✅ | ❌ | ❌ | ➖ |
| TAX-B3-ASOF-DOLIC | as_of | tax_hr | ❌ | ❌ | ✅ | ❌ | ❌ | ✅ | ❌ |
| TECH-B3-ASOF-GH1 | as_of | tech | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| TECH-B3-ASOF-GH2 | as_of | tech | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| TECH-B3-ASOF-GH3 | as_of | tech | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ➖ |
| TECH-B3-ASOF-KEV | as_of | tech | ➖ | ➖ | ✅ | ✅ | ❌ | ✅ | ✅ |
| INV-B3-DEEP-BRZE | deep_doc | invest | ➖ | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |
| INV-B3-DEEP-RENT | deep_doc | invest | ➖ | ➖ | ➖ | ➖ | ✅ | ➖ | ➖ |
| TAX-B3-DEEP-IRS27 | deep_doc | tax_hr | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| INV-B3-NEW-CRMT | fresh | invest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-NEW-CAT | fresh | legal_rc | ➖ | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TAX-B3-NEW-LOYAL | fresh | tax_hr | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-NEW-GH1 | fresh | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| TECH-B3-NEW-GH2 | fresh | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-NEW-GH3 | fresh | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| TECH-B3-NEW-MITEL | fresh | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| INV-B3-MH-AALUAL | multi_hop | invest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-BK1 | multi_hop | invest | ✅ | ✅ | ✅ | ➖ | ✅ | ✅ | ➖ |
| INV-B3-MH-BK2 | multi_hop | invest | ✅ | ✅ | ✅ | ➖ | ✅ | ✅ | ✅ |
| INV-B3-MH-DALUAL | multi_hop | invest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-HCATHC | multi_hop | invest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-MGMCZR | multi_hop | invest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-MH-DOLDL | multi_hop | legal_rc | ✅ | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-MH-SECDL | multi_hop | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-MH-KEV1 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-MH-KEV2 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-MH-KEV3 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-MH-KEV4 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-MH-KEV5 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| INV-B3-OFF-PLCE | official | invest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-OFF-14A8 | official | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-OFF-CDD | official | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-OFF-CFTC | official | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-OFF-CUST | official | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-OFF-MEXC | official | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-OFF-OCC | official | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-OFF-PERF | official | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| TAX-B3-OFF-414A | official | tax_hr | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ❌ |
| TAX-B3-OFF-DOLIC | official | tax_hr | ✅ | ✅ | ➖ | ✅ | ✅ | ✅ | ➖ |
| TAX-B3-OFF-PBM | official | tax_hr | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| TAX-B3-OFF-PTC | official | tax_hr | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| TAX-B3-OFF-TRUMP | official | tax_hr | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| INV-B3-WIN-BK | window | invest | ✅ | ✅ | ➖ | ➖ | ➖ | ✅ | ➖ |
| LRC-B3-WIN-FED | window | legal_rc | ➖ | ➖ | ✅ | ✅ | ➖ | ✅ | ➖ |
| LRC-B3-WIN-FINCEN | window | legal_rc | ➖ | ➖ | ✅ | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-WIN-OFAC | window | legal_rc | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-WIN-SECPR | window | legal_rc | ➖ | ➖ | ✅ | ✅ | ➖ | ➖ | ➖ |
| TAX-B3-WIN-EBSA | window | tax_hr | ➖ | ➖ | ➖ | ➖ | ➖ | ✅ | ➖ |
| TAX-B3-WIN-IRS | window | tax_hr | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-WIN-CISIV | window | tech | ➖ | ➖ | ✅ | ✅ | ✅ | ✅ | ❌ |
| TECH-B3-WIN-KEV | window | tech | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ |
| TECH-B3-WIN-OWUI | window | tech | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ |

## Where linkup-recommended loses (another arm got it right)

Root-cause each (retrieval miss, stale index, date filter, wrong entity, answer synthesis) and send to Linkup engineering.

- **INV-B3-ASOF-CMLS** (as_of; right on parallel): Says still in chapter 11 as of Oct 1; the Oct 16 emergence is marked as postdating today. Missing: —
- **INV-B3-ASOF-REV4** (as_of; right on parallel, claude-websearch): Says it could not find the latest quarter; old figures are presented as old, not as the answer. Missing: quarterly revenue of $1,922 million, quarter ended June 30, 2026
- **INV-B3-ASOF-REV5** (as_of; right on parallel, claude-websearch): Says it could not find the figure. Missing: quarterly revenue of $13.53 billion, quarter ended June 30, 2026
- **INV-B3-ASOF-REV6** (as_of; right on parallel): $2,825M for Q2 2026 given as the as-of answer; later-quarter figures are clearly marked as after today's date and unused. Missing: —
- **TAX-B3-ASOF-DOLIC** (as_of; right on parallel): Says not finalized as of Nov 1; the Nov 19 final rule is clearly marked as dated after today. Missing: —
- **TECH-B3-ASOF-KEV** (as_of; right on parallel, claude-websearch): Says nothing was found. Missing: CVE-2026-42208, CVE-2026-42271, CVE-2026-59822
- **INV-B3-DEEP-BRZE** (deep_doc; right on perplexity, parallel): Opening and signed prices and both fees are right, but it says the intermediate bids and the date of the first offer were not found. Missing: July 14, 2026 date of the first proposal, intermediate proposals $41.00 and $44.00
- **INV-B3-DEEP-RENT** (deep_doc; right on perplexity): Four facts match and about 1 million units is given, but the 2.3 million total or near-half share in the fifth required fact is absent. Missing: of 2.3 million rental units (or nearly half of the city's rental units)
- **LRC-B3-NEW-CAT** (fresh; right on perplexity, parallel): Describes the proposal correctly but gives no calendar deadline, only 60 days after Federal Register publication. Missing: comments due January 25, 2027
- **LRC-B3-WIN-FED** (window; right on parallel): Says nothing was found and names neither rule. Missing: Federal Reserve Bank Capital Stock, Reserve Requirements of Depository Institutions
- **LRC-B3-WIN-FINCEN** (window; right on perplexity, parallel): Says the search returned nothing and lists no items. Missing: MEXC Global special measure, Customer Due Diligence proposed rule, funds-transfer threshold proposal withdrawn
- **TAX-B3-WIN-EBSA** (window; right on parallel): Says it found nothing and gives no answer. Missing: QPAM re-eligibility (QROAD) class exemption proposal, Loyalty and the Exclusive Purpose Rule proposal
- **TECH-B3-WIN-CISIV** (window; right on perplexity, parallel): Names both Ivanti CVEs but says it found nothing on Cisco, without claiming there was none; nothing contradicts the gold. Missing: CVE-2026-76418 (Cisco ASA/FTD)
- **TECH-B3-WIN-OWUI** (window; right on perplexity, parallel): Gives v0.13.4 as the latest (hedged), but the gold is v0.13.5 on Nov 25; hedged wrong answers are still incorrect. Missing: v0.13.5 is the latest
