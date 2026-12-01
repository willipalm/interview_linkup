# Benchmark 3: primary-source gold, sliced by what separates search APIs

64 questions written for this fund, sliced by what the fund needs and where search APIs differ by design: answers as of
a past date, facts spread over several documents, date-window monitoring, primary sources and freshness. bench3 stands
alone: its data, builder and report use nothing from `old_experiments/`. Losses get reported as plainly as wins.

## Fairness rules (fixed before the run)

1. **No web search engine found the gold.** Outside `deep_doc` (documents the user picked), it comes from the record itself:
   - SEC XBRL financial data and 8-K text;
   - the Federal Register API;
   - CISA's Known Exploited Vulnerabilities (KEV) catalog and NVD;
   - GitHub releases.

   `scripts/build_bench3.py` snapshots each source into `gold/bench3/sources/` and checks the key values of each row (not every word of the gold text) against
   the snapshot. If a value doesn't match, the build fails.
2. **Same question, same filters, every vendor.** If a question has a cutoff date ("as of Oct 1") or a date window
   ("between Nov 18 and Nov 20"), the harness passes it to each vendor's own date filters. It also writes it into the
   query text, so a vendor without that filter still sees it. A filter a vendor doesn't support is recorded as a
   capability gap.
3. **No domain allowlists.** They would mostly measure how good our allowlists are.
4. **No filtering on results.** No question was dropped because of a vendor's results. The only vendor results seen before
   the run come from small smoke tests (INV-B3-ASOF-REV1, LRC-B3-WIN-SECPR, TECH-B3-MH-KEV1). Two of those (SECPR, KEV1) were reworded
   afterwards, along with about 20 others, in a wording review on 2026-11-29: to match the question to its answer key, replace
   relative dates with fixed ones, and name the Federal Register where the gold lists its contents.
5. **Blinded grading.** Answers are written and graded by Claude Code sessions that can't see which vendor produced
   them. That includes the Claude WebSearch baseline, which is answered and graded in the same pool.
6. **Every slice is reported**, along with paired sign tests. A gap of 2 questions isn't reported as a win.

## What's in it (64 rows, all test split, gold read 2026-11-27 and 2026-11-28)

| Slice | Rows | What it asks | Why it can separate vendors | Sources |
|---|---|---|---|---|
| `as_of` | 18 | The answer as of a past date (latest quarterly revenue on Oct 1, CEO before an 8-K, latest release before a date, KEV contents before an addition, rule status before publication) | Each vendor handles an upper date bound differently: Linkup `toDate`, Perplexity `search_before_date_filter`, Parallel has none. A leaked newer value is graded INCORRECT. | SEC XBRL, 8-K, GitHub, Federal Register, KEV |
| `multi_hop` | 13 | Facts from two or more separate documents (Delta vs United revenue, YoY growth comparisons, KEV deadline plus NVD severity, three SEC comment deadlines, two bankruptcy dockets) | One call has to bring back several documents. Linkup `deep` searches iteratively. | XBRL, KEV + NVD, Federal Register, 8-K |
| `window` | 10 | Monitoring: what was published within a stated date range (SEC proposals Nov 15–26, KEV additions Nov 18–20, FinCEN actions in November, chapter 11 filings) | Start and end dates go to the vendor's filters. Recall is graded against the source feed's list (the bankruptcy row is a closed list of six companies). | Federal Register, KEV, GitHub, 8-K |
| `official` | 13 | One fact that lives on a primary source (comment deadline, effective date, case number) | Whether the API returns the primary page or only pages about it | Federal Register, 8-K |
| `fresh` | 7 | Published Nov 20–27, 2026 | How quickly each index picks up new pages | 8-K, GitHub, KEV, Federal Register |
| `deep_doc` | 3 | Five exact facts from one source, all required: Salesforce's four bids for Braze and both termination fees (merger proxy); five 2027 tax thresholds (IRS release); court, judge, legal standard, leases and unit count in the NYC rent-freeze ruling (Reuters) | The search has to find the right source and the right passage. Added 2026-11-28 from sources the user chose, after the hypotheses were set, so it's reported with no prediction. | SEC proxy (PREM14A), IRS newsroom, Reuters |

By team: Investing 24 (credit, distressed, private markets), Legal and Compliance 14, Tech 16 (platform, security), Tax and HR 10.

Questions are written the way fund staff type them, for example "carvana latest quarterly revenue? need it for the
ABS comp sheet" or "is the OpenSSH vuln CISA added to KEV on nov 9, 2026 relevant to us?".

## Hypotheses (written before the run)

| | Hypothesis | Basis |
|---|---|---|
| H1 | On `as_of`, Linkup gets more right than Parallel and at least as many as Perplexity, with fewer leaked answers. | Linkup has a working `toDate`; Parallel has no upper bound. Earlier evidence doesn't support it (see Earlier experiments). The smoke test found Perplexity returning Carvana's Q3 10-Q (filed Oct 28) under a before-Oct-1 filter, because the filing is dated with its quarter-end. |
| H2 | On `multi_hop`, linkup-deep beats every one-call arm, at about 10× the price per call. | Deep runs several searches internally. |
| H3 | `window`: no prior. | All three vendors support a start date; Linkup and Perplexity also support an end date. |
| H4 | `official`: no prior. | Linkup was behind in an earlier experiment; that may hold. |
| H5 | `fresh`: no prior. | Linkup was slightly behind in an earlier experiment. |

If H1 or H2 fails, the recommendation changes. We don't change the slices.

## How the gold was verified

The gold was assembled by Claude, the same kind of model that answers and grades. So "Claude checked it" isn't
enough on its own. There are three layers of checking:

1. **Checked by code at every build** (`build_bench3.py`; the build fails if any check breaks). This covers:
   - every revenue figure and its filing date (SEC XBRL);
   - every KEV date and deadline, and every NVD score and the description phrase the answer relies on;
   - every GitHub tag and release date;
   - every Federal Register comment deadline and effective date, and that date-window documents fall in their range
     (other publication dates and citations were only checked in the audit below);
   - the complete membership of each date-window list;
   - a verbatim phrase from each 8-K;
   - for the as-of officer rows: that the outgoing officer is named in the 8-K, and that the 8-K was filed after the
     as-of date.
2. **One-off audit, 2026-11-27.** A separate script re-checked what the builder doesn't: the hand-typed citations, list
   names and dates in the gold text, earnings-release dates (every Q3 release came after Oct 1, every Q2 release
   before it) and which revenue concept each company tags. It found and fixed three problems:
   - **Home Depot as of Nov 10 was wrong as written.** Decker held the CEO title but was on medical leave, with an
     interim Office of the CEO in charge. The row was dropped.
   - **The FinCEN gold said "lowering" the funds-transfer threshold.** The record only says the proposal was withdrawn.
     The wording was fixed.
   - **The MEXC gold cited a legal basis that isn't in the record.** It was removed.
   - **(2026-11-28 re-fetch) A second Drupal core KEV entry was added on Nov 27.** That made "the Drupal vuln in
     KEV this week" ambiguous, so the question now names the Nov 24 install.php entry. The build check covers only
     that Nov 24 entry; it would not detect a new ambiguity elsewhere.

   Ford vs GM had already been dropped because the two companies tag different revenue concepts.
3. **Checked by a person.** `gold/bench3/spot_check.csv` lists 12 rows, chosen at random (3 per slice), with the
   primary-source link, plus every `deep_doc` row. A person ticks each one. This is the only check that doesn't
   depend on a model. If any row fails, that row is fixed and the whole slice gets re-checked before any results are
   reported. Rebuilding keeps the marks unless that row's gold has changed.

   **Status (2026-11-28):** all 15 rows (the 12 sampled plus the 3 `deep_doc` rows) were checked by the
   user, who reported them correct. The method and sources used weren't recorded.
   On 2026-11-29 the user also checked the dates in `INV-B3-WIN-BK` (not one of the 15; its gold changed in the wording
   review) and reported them correct.

Layer 1 can't tell whether a question is ambiguous: the Home Depot row passed every value check. Layers 2 and 3 are
for that.

## Arms

| Arm | Setup | List $ / call |
|---|---|---|
| `linkup-standard` | Linkup `/search`, depth `standard`, searchResults | 0.005 |
| `linkup-deep` | depth `deep` | 0.050 |
| `linkup-fast` | depth `fast` (Linkup's default for agents) | 0.005 |
| `linkup-recommended` | Not a separate call: deep on `multi_hop`, standard elsewhere, scored from the two arms above | mix |
| `perplexity` | Perplexity Search API | 0.005 |
| `parallel` | Parallel Search API, advanced mode | 0.005 |
| `claude-websearch` | Baseline, not a vendor: one Anthropic WebSearch call per question, with the question text exactly as typed. Its output is answered and graded like any vendor's results. | not priced |

`linkup-recommended` lets the row's slice pick the depth, so it's the best case of that routing rule. In production
the assistant picks depth per query (see the setup guide).

## Assistant mode (added 2026-11-29, before any bench3 results)

The single-search run sends each question as typed, once, which isolates the search engine. The fund's assistant will
rewrite queries and search again, so a second run measures that.

- **Questions:** all 26 `multi_hop`, `window` and `deep_doc` rows, where more than one search is most likely to matter.
  Chosen by slice before any bench3 results. No predictions.
- **Arms:** `linkup-assistant`, `perplexity-assistant`, `parallel-assistant`, and `claude-assistant` (Claude's own WebSearch).
- **Same tool for every vendor:** a query, optional start and end dates, up to 6 searches, and at most one `--thorough`
  search per question. `--thorough` is Linkup depth `deep`; Perplexity and Parallel have no such option in this harness,
  so it changes nothing for them.
- **No learning across vendors:** three answering sessions, each with every question once and the vendor rotating across
  questions. Claude's own search is a fourth session.
- **Blinding:** the search tool never shows the vendor. The fourth session knows it is using WebSearch, so only its
  grading is blind. Different sessions answer the vendor and Claude batches, so that comparison is looser.
- **Spend:** about $1.25 at two searches per question. Linkup stops at a fixed budget ($1.35) and the run pauses there.
- **Not comparable with the single-search scores** question for question: wording, number of searches and filters differ.

```bash
.venv/bin/python scripts/assistant_run.py setup                # then one fresh session per batch: runs/<id>/assistant/INSTRUCTIONS_*.md
.venv/bin/python scripts/assistant_run.py status runs/<id>
.venv/bin/python scripts/assistant_run.py finish runs/<id>     # then grade-prompts, ingest and bench3_report.py, as below
```

## Run it

Searches cost about $4 on Linkup (64 × ($0.005 + $0.005 + $0.05)) and about $0.31 each on Perplexity and Parallel.
Answering and grading happen in Claude Code sessions, so there's no Anthropic API spend.

```bash
.venv/bin/python scripts/build_bench3.py              # optional: --fetch to refresh snapshots first
.venv/bin/python scripts/retrieval_run.py run --gold bench3 --no-research \
    --arms linkup-standard linkup-deep linkup-fast perplexity parallel
# Claude baseline (fresh session, WebSearch only):
.venv/bin/python scripts/retrieval_run.py baseline-prompts runs/<run_id>
#   session follows runs/<run_id>/baseline/INSTRUCTIONS.md -> baseline/results.jsonl (records output, doesn't answer)
.venv/bin/python scripts/retrieval_run.py add-baseline runs/<run_id>
# Answer (fresh session): runs/<run_id>/handoff/INSTRUCTIONS.md step 1
.venv/bin/python scripts/retrieval_run.py grade-prompts runs/<run_id>
# Grade (another fresh session): step 2
.venv/bin/python scripts/retrieval_run.py ingest runs/<run_id> --model "<model>"
.venv/bin/python scripts/bench3_report.py runs/<run_id>      # -> bench3_report.md
```

Run the baseline before the answer step, so its results go into the same blinded answer and grading pool as the others.

## Caveats

- **Two changes during the run (2026-11-29), before any answer was written or graded.** Linkup rejected the one
  single-day window (`LRC-B3-WIN-OFAC`, HTTP 400: start date must be before end date) on all three arms. Under rule 2 that
  is an unsupported filter: the end date was dropped for Linkup, recorded, and those three calls were retried. No other call
  was repeated. The Claude baseline's first item was retitled from "WebSearch summary" to "Summary", and task ids were
  reshuffled after the baseline was added, so neither gives it away.
- **Empty results count.** A search that succeeds with no results isn't retried. Linkup standard returned none on 5
  questions and Perplexity on 1.
- **This repository is filtered out.** The questions and answers are on GitHub, so any result whose URL contains
  `interview_linkup` is dropped for every vendor before scoring. Claude's WebSearch can't be filtered this way.
- **Fresh rows expire on 2026-12-04.** After that, run `build_bench3.py --fetch` first: the build fails if a newer
  release supersedes a version row. Nothing detects other changes, such as a new KEV entry or a later filing.
- **The grader is a model.** The same family of model writes the answers and grades them, in separate sessions. The
  human review CSV lists 20+ answers to spot-check by hand.
- **64 questions is small.** A 3-question gap inside a slice of 13 is noise. Read the sign tests.
- **Isn't the Claude baseline biased, since Claude built the benchmark?** Three reasons it shouldn't be:
  - **No search engine found the gold.** It came from data feeds: SEC, Federal Register, CISA, NVD, GitHub.
  - **Claude can't answer from memory.** Most facts are dated after the answering model's training cutoff (June
    2026), and every arm is answered by the same model anyway.
  - **No query or answer advantage.** The baseline session must use the question verbatim and only records output;
    the same blinded session answers it.

  One advantage can't be removed: WebSearch returns text Anthropic's search has already written from the pages,
  plus links, where vendors return page snippets. That helps the baseline. Against that,
  it gets one text of up to 1,500 characters and links without content, where a vendor gets up to ten such texts. The
  net effect is unknown, so a tie is a tie. WebSearch also has no date filters, which should hurt it on the `as_of` and `window` slices.
- **The Claude baseline isn't claude.ai.** claude.ai searches several times and answers in its own words. This is
  the same search tool used once, which is how the search arms are run. Assistant mode is the closer comparison to
  claude.ai.
- **One row relies on a news source scripts can't fetch.** Reuters blocks automated access, so the user pasted
  the rent-freeze article. Only the four sentences the gold relies on are kept, in `gold/bench3/sources/user_provided.json`,
  for copyright. Its check runs against those sentences, not a fresh fetch.
- **XBRL concepts differ by filer.** Each company's headline revenue concept was checked. Ford vs GM was dropped
  because Ford tags contract revenue, which excludes Ford Credit, while GM tags total revenue.

## Results of the 2026-11-29/30 run

Single search, 64 questions, 384 answers (`runs/20261129-234509-bench3-all-retrieval`, not committed; reports in `results/`). Strict and lenient differ only on the
18 as-of questions: strict marks any stated post-cutoff fact incorrect, lenient only when it is given as the as-of answer.

| Arm | Correct, strict (main) | Correct, lenient | As-of, strict / lenient | Date-window (10) | p50 search ms | List $ / search |
|---|---|---|---|---|---|---|
| parallel | 58 | 61 | 14 / 17 | 9 | 2121 | 0.005 |
| linkup-deep | 53 | 57 | 12 / 16 | 8 | 5550 | 0.050 |
| linkup-fast | 48 | 59 | 7 / 18 | 8 | 1021 | 0.005 |
| linkup-recommended | 47 | 50 | 10 / 13 | 4 | 1963 | 0.014 |
| linkup-standard | 46 | 49 | 10 / 13 | 4 | 1878 | 0.005 |
| perplexity | 43 | 59 | 1 / 17 | 6 | 373 | 0.005 |
| claude-websearch | 20 | 24 | 6 / 10 | 1 | not comparable | not priced |

- **H1 failed against Parallel** (strict 10 vs 14, lenient 13 vs 17) and Linkup did not leak less (5 answers vs 3). Against Perplexity
  it holds only under strict (10 vs 1, sign test p = 0.004); lenient reverses it (13 vs 17).
- **H2 failed.** linkup-deep got 13/13 on two-document questions, and so did Perplexity and Parallel; standard 12 and fast 11 are not
  significantly lower.
- linkup-recommended vs Parallel over all questions: right only here 2, only there 13 (p = 0.007); lenient 0 vs 11 (p = 0.001). vs
  Perplexity: strict 10 vs 6 (p = 0.45), lenient 2 vs 11 (p = 0.02). vs claude-websearch: 30 vs 3 (p < 0.001), one search each, the
  summary cut at 1,500 characters.
- linkup-standard returned nothing on 5 questions, all with a date filter. Official-site domains were in the results on 61/64 questions
  for Parallel, 38 Perplexity, 15 linkup-deep, 9 linkup-standard and 4 linkup-fast.
- **Assistant mode (exploratory, 26 questions):** Perplexity 26, Linkup 25, Parallel 25, Claude 24; no difference is significant.
  Linkup's search cost per question was $0.031, Perplexity's $0.013 and Parallel's $0.011.

### What happened during the run

- **As-of rule.** The four main-run graders read "facts that became true only after that date count as contradicting" differently (two
  strictly, one leniently, one both ways). One fresh grader regraded all 108 as-of answers both ways; all as-of grades come from it. Strict
  was named as the main score after the first grader reported the issue and before any score was seen by vendor. The regrader flagged
  T0357, T0282, T0302 and T0062 as close calls.
- **Assistant mode.** Answering subagents shared a temp folder and overwrote each other's scripts for about 100 seconds: 10 tasks were rerun
  in fresh sessions, chosen by timing (nine tasks searched before their batch moved to a private folder, plus one the session reported).
  Batches b2 and b3, and two rerun tasks, had trimmed search output (in b2 Linkup's text was cut to 54%, the others' to about 72%), so 46
  tasks were re-answered from their saved full results. Their queries were written from the trimmed output. The Claude arm reused facts
  between tasks on six questions and made 4.2 searches per question. One query (A099) lost its dollar amounts to the shell, and one A028
  query used a figure Claude remembered. Reported search costs leave out the dropped searches. A002 cites one page its searches didn't
  return.
- **Main run.** Answers were written in 12 shards of 32 tasks, none with the same question twice, and the logs show every task file was read
  in full. Grading put all six answers to a question in front of one grader. Some Claude-baseline searches ran on Nov 30, a day after the
  vendors'. The baseline's 64 outputs were rebuilt by script from the tool's own output, dropping a reminder line that identified the tool.
  Sessions also start with the project memory index and git status in view, which name vendors but hold no answers.
- The baseline's first item is a summary with no URL, so the answering session can tell that arm is different.
- Grades are not yet checked by a person. Around 30 should be, starting with the close calls above.

## Earlier experiments

Two earlier sets are archived in `old_experiments/`. They were moved after their results were known, so the results stay
on record here:

- **Fund questions (98, graded):** Perplexity 95, Parallel 95, linkup-deep 89, linkup-standard 88, linkup-tuned 82. Each
  competitor was right on 7 questions linkup-standard missed, and linkup-standard on none that they missed (p = 0.016;
  linkup-deep 1 vs 7, p = 0.07).
- **As-of questions in that set (11):** Perplexity and Parallel 10, linkup-standard and linkup-deep 9. The only answer
  graded as leaked was linkup-standard's. Parallel returned 11 results dated after the cutoff and linkup-standard none;
  linkup-deep returned no dates, so its leaks can't be counted.
- **Public benchmarks (104, retrieval only, not graded):** evidence found by Parallel 84, Perplexity 73, linkup-deep 72,
  linkup-tuned 71, linkup-fast 70, linkup-standard 69, linkup-rewritten 47.

The bench3 slices were chosen knowing these results.
