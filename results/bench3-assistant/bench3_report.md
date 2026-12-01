# bench3 report, assistant mode: 20261129-234844-bench3-assistant

26 questions (two-document, date-window and long-source only) · run date 2026-11-29 · answers and grades by `claude-opus-5-5 via Claude Code` · Claude writes its own queries, up to 6 searches per question. Vendors are hidden from the answering sessions and from the grader. `claude-assistant` uses Claude's own WebSearch, so only its grading is blind.

No predictions were made for this run. With this few questions only a large gap means anything.

## Summary

| Arm | Correct | Incorrect | Not attempted | Leaked (as-of rows) | p50 search ms | Search $ / q | $ / correct | Searches / q |
|---|---|---|---|---|---|---|---|---|
| linkup-assistant | **25/26** | 0 | 1 | 0 | 1780 | 0.031 | 0.0320 | 3.0 |
| perplexity-assistant | **26/26** | 0 | 0 | 0 | 397 | 0.013 | 0.0127 | 2.5 |
| parallel-assistant | **25/26** | 0 | 1 | 0 | 2176 | 0.011 | 0.0116 | 2.2 |
| claude-assistant | **24/26** | 0 | 2 | 0 | — | — | — | 4.2 |

## By slice

| Slice | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|
| Two-document questions (n=13) | 13/13 | 13/13 | 13/13 | 13/13 |
| Date-window monitoring (n=10) | 10/10 | 10/10 | 10/10 | 9/10 |
| Very hard, many facts from one source (n=3) | 2/3 | 3/3 | 2/3 | 2/3 |

Cells: correct/n, (k✗) = answers graded INCORRECT (a confident wrong answer is worse than a miss).

## By team

| Team | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|
| tech (n=8) | 8/8 | 8/8 | 8/8 | 8/8 |
| legal_rc (n=6) | 6/6 | 6/6 | 6/6 | 6/6 |
| tax_hr (n=3) | 3/3 | 3/3 | 3/3 | 3/3 |
| invest (n=9) | 8/9 | 9/9 | 8/9 | 7/9 |

## Paired comparisons

Same questions; p = exact two-sided sign test on the questions where exactly one arm is right. p ≥ 0.05 means the gap could be noise at this sample size.

| Linkup arm | vs | Slice | Linkup only | Other only | Both | Neither | p |
|---|---|---|---|---|---|---|---|
| linkup-assistant | perplexity-assistant | all | 0 | 1 | 25 | 0 | 1.00 |
| linkup-assistant | perplexity-assistant | Two-document questions | 0 | 0 | 13 | 0 | 1.00 |
| linkup-assistant | perplexity-assistant | Date-window monitoring | 0 | 0 | 10 | 0 | 1.00 |
| linkup-assistant | perplexity-assistant | Very hard, many facts from one source | 0 | 1 | 2 | 0 | 1.00 |
| linkup-assistant | parallel-assistant | all | 0 | 0 | 25 | 1 | 1.00 |
| linkup-assistant | parallel-assistant | Two-document questions | 0 | 0 | 13 | 0 | 1.00 |
| linkup-assistant | parallel-assistant | Date-window monitoring | 0 | 0 | 10 | 0 | 1.00 |
| linkup-assistant | parallel-assistant | Very hard, many facts from one source | 0 | 0 | 2 | 1 | 1.00 |
| linkup-assistant | claude-assistant | all | 1 | 0 | 24 | 1 | 1.00 |
| linkup-assistant | claude-assistant | Two-document questions | 0 | 0 | 13 | 0 | 1.00 |
| linkup-assistant | claude-assistant | Date-window monitoring | 1 | 0 | 9 | 0 | 1.00 |
| linkup-assistant | claude-assistant | Very hard, many facts from one source | 0 | 0 | 2 | 1 | 1.00 |

## Per question

| ID | Slice | Team | linkup-assistant | perplexity-assistant | parallel-assistant | claude-assistant |
|---|---|---|---|---|---|---|
| INV-B3-DEEP-BRZE | deep_doc | invest | ✅ | ✅ | ✅ | ✅ |
| INV-B3-DEEP-RENT | deep_doc | invest | ➖ | ✅ | ➖ | ➖ |
| TAX-B3-DEEP-IRS27 | deep_doc | tax_hr | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-AALUAL | multi_hop | invest | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-BK1 | multi_hop | invest | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-BK2 | multi_hop | invest | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-DALUAL | multi_hop | invest | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-HCATHC | multi_hop | invest | ✅ | ✅ | ✅ | ✅ |
| INV-B3-MH-MGMCZR | multi_hop | invest | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-MH-DOLDL | multi_hop | legal_rc | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-MH-SECDL | multi_hop | legal_rc | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-MH-KEV1 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-MH-KEV2 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-MH-KEV3 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-MH-KEV4 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-MH-KEV5 | multi_hop | tech | ✅ | ✅ | ✅ | ✅ |
| INV-B3-WIN-BK | window | invest | ✅ | ✅ | ✅ | ➖ |
| LRC-B3-WIN-FED | window | legal_rc | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-WIN-FINCEN | window | legal_rc | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-WIN-OFAC | window | legal_rc | ✅ | ✅ | ✅ | ✅ |
| LRC-B3-WIN-SECPR | window | legal_rc | ✅ | ✅ | ✅ | ✅ |
| TAX-B3-WIN-EBSA | window | tax_hr | ✅ | ✅ | ✅ | ✅ |
| TAX-B3-WIN-IRS | window | tax_hr | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-WIN-CISIV | window | tech | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-WIN-KEV | window | tech | ✅ | ✅ | ✅ | ✅ |
| TECH-B3-WIN-OWUI | window | tech | ✅ | ✅ | ✅ | ✅ |

## Where linkup-assistant loses (another arm got it right)

Root-cause each (retrieval miss, stale index, date filter, wrong entity, answer synthesis) and send to Linkup engineering.

- **INV-B3-DEEP-RENT** (deep_doc; right on perplexity-assistant): Court, judge, date, standard, lease window and about 1 million units are right, but the required 'of 2.3 million rental units' (or nearly half) is not given. Missing: about 1 million of 2.3 million rental units (the 2.3 million total / nearly-half share is absent)
