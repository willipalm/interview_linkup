# Search API benchmark: Linkup, Perplexity, Parallel

A harness for comparing search APIs as the retrieval tool behind an internal research assistant at an investment fund. Every arm gets the same questions and the same answering and grading setup. Only the search backend changes.

## Question set

64 questions. No web search engine found the answers. For 61 of them, gold comes from SEC XBRL and 8-K
filings, the Federal Register API, CISA's KEV catalog, NVD and GitHub releases; the other 3 use a merger proxy, an IRS release and a Reuters article. The builder snapshots each source
and checks each row's key values against it. Each question belongs to one slice (all pre-registered except the last), built to separate search
APIs on something the fund needs:

| Slice | Rows | Example |
|---|---|---|
| As of a past date | 18 | "carvana latest quarterly revenue?" as of Oct 1, 2026 (a Q3 figure is a leak) |
| Two-document questions | 13 | "American Airlines or United — whose revenue grew faster year over year in Q3 2026? give both growth rates" |
| Date-window monitoring | 10 | "what got added to CISA KEV between nov 18 and nov 20, 2026?" |
| Primary-source lookups | 13 | "can we still comment on the SEC's proposal to rescind rule 14a-8, and when did or does the window close?" |
| Last 7 days | 7 | "america's car-mart bankruptcy — when and in which court did it file, and who's the stalking-horse buyer?" |
| Very hard, many facts from one source | 3 | Salesforce's four bids for Braze and both termination fees, from the merger proxy |

By team: Investing 24, Tech 16, Legal and Compliance 14, Tax and HR 10. It adds a Claude native search baseline
(`claude-websearch`: one WebSearch call with the question exactly as typed, answered and graded blind like a vendor) and a `linkup-recommended` setup (deep for two-document
questions, standard elsewhere). Fairness rules, hypotheses and run steps are in `docs/BENCH3.md`; the report comes from
`scripts/bench3_report.py`. **Not run yet:** it's waiting on Linkup and Parallel credits.

## Arms

| Arm | What it is |
|---|---|
| `linkup-standard`, `linkup-fast`, `linkup-deep` | Linkup at each depth |
| `linkup-recommended` | Deep on two-document questions, standard elsewhere; scored from the calls above |
| `perplexity` | Perplexity Search API |
| `parallel` | Parallel Search API |
| `claude-websearch` | Baseline, not a vendor: one Claude WebSearch call per question |

## Earlier experiments

Two earlier sets are in `old_experiments/`. On the graded one (98 fund questions), Perplexity and Parallel got 95, Linkup
deep 89 and Linkup standard 88. Details are in `old_experiments/README.md` and at the end of `docs/BENCH3.md`.

## Layout

```
scripts/
  build_bench3.py       builds the question set from source snapshots and checks key values
  validate_gold.py      schema and distribution checks
  retrieval_run.py      one search per question and arm, no LLM; blinded handoff for answering and grading
  assistant_run.py      assistant mode: Claude Code sessions write their own queries, vendor hidden
  bench3_report.py      slices, hypotheses, paired sign tests, linkup-recommended
  search_backends.py    Linkup, Perplexity and Parallel clients, normalised to one result format
  simpleqa_grader.py    grading rubric (SimpleQA grader plus required-facts rules)
  run_eval.py           shared scoring code, and an agent loop that needs an Anthropic key
gold/bench3/            question set, source snapshots, spot-check sheet
docs/                   BENCH3.md (design, hypotheses, caveats), vendor due diligence
old_experiments/        archived earlier sets and their results
```

## Setup

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env    # add API keys; arms without a key are skipped
```

Run steps are in `docs/BENCH3.md`. Runs are written to `runs/<run_id>/`, which is not committed because it holds raw API
responses. Vendor security and compliance checks are in `docs/VENDOR_DUE_DILIGENCE.md`.
