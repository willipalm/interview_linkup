#!/usr/bin/env python3
"""bench3 report: the pre-registered slices and hypotheses (docs/BENCH3.md), from an ingested retrieval run.

    .venv/bin/python scripts/bench3_report.py runs/<run_id>      # -> runs/<run_id>/bench3_report.md

Reads judgments.jsonl and agent.jsonl (written by `retrieval_run.py ingest`). Adds two things the generic scorecard
doesn't have:
- `linkup-recommended`: the setup we recommend to the fund, scored from calls already made (no extra spend):
  linkup-deep on multi-hop rows, linkup-standard everywhere else. In production the assistant chooses depth per
  query (see the setup guide); here the row's slice decides, so treat it as the best case of that routing rule.
- Paired comparisons with an exact two-sided sign test on the questions where exactly one of the two arms is right,
  so a 2-question gap isn't sold as a win.
"""
from __future__ import annotations

import collections
import json
import math
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_eval as R  # noqa: E402

SLICES = [
    ("as_of", "As-of a past date", "H1: Linkup (toDate filter) gets more as-of questions right than Parallel (no upper date bound) and at least as many as Perplexity, with fewer leaked answers."),
    ("multi_hop", "Two-document questions", "H2: linkup-deep beats every one-call search arm, at about 10x the price per call."),
    ("window", "Date-window monitoring", "H3 (no prior): all three vendors support a start date; Linkup and Perplexity also an end date."),
    ("official", "Primary-source lookups", "H4 (no prior)."),
    ("fresh", "Last 7 days", "H5 (no prior)."),
    ("deep_doc", "Very hard, many facts from one source", "Added 2026-11-28, after the hypotheses were set (no prediction): three very hard questions from documents the user picked."),
]
TEAMS = ["tech", "legal_rc", "tax_hr", "invest"]
RECOMMENDED = {"multi_hop": "linkup-deep"}  # everything else: linkup-standard
REC = "linkup-recommended"


def sign_test(wins, losses):
    """Exact two-sided binomial test, p = 0.5, on discordant pairs."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def main(run_dir):
    run_dir = pathlib.Path(run_dir)
    meta = json.loads((run_dir / "meta.json").read_text())
    rows, _ = R.load_rows("all", None, meta["run_date"], True, gold=meta.get("gold", "bench3"))
    rows = {r["id"]: r for r in rows}
    J = {(j["id"], j["arm"]): j for j in R.read_jsonl(run_dir / "judgments.jsonl")}
    A = {(a["id"], a["arm"]): a for a in R.read_jsonl(run_dir / "agent.jsonl")}
    arms = [a for a in meta["arms"] if any(k[1] == a for k in J)]
    ids = sorted({k[0] for k in J}, key=lambda i: (rows[i]["slice"], i))

    if "linkup-standard" in arms and "linkup-deep" in arms:
        for i in ids:
            src = RECOMMENDED.get(rows[i]["slice"], "linkup-standard")
            if (i, src) in J:
                J[(i, REC)] = {**J[(i, src)], "arm": REC}
                A[(i, REC)] = {**A[(i, src)], "arm": REC}
        arms = [REC] + arms

    g = lambda i, a: (J.get((i, a)) or {}).get("grade", "—")
    def fee(a, rec):
        """List price of this arm's calls on one question; None when unpriced (e.g. the Claude baseline)."""
        if not rec["search_calls"]:
            return None
        backend = "linkup" if a == REC else meta["arms"][a]["backend"]
        fs = [R.call_fee(c, backend) for c in rec["search_calls"]]
        return None if any(f is None for f in fs) else sum(fs)

    assistant = meta.get("mode") == "assistant"
    if assistant:
        L = [f"# bench3 report, assistant mode: {meta['run_id']}", "",
             f"{len(ids)} questions (two-document, date-window and long-source only) · run date {meta['run_date']} · answers and grades by "
             f"`{meta.get('judge_model')}` · Claude writes its own queries, up to {meta['max_search_calls']} searches per question. Vendors are "
             "hidden from the answering sessions and from the grader. `claude-assistant` uses Claude's own WebSearch, so only its grading is blind.", "",
             "No predictions were made for this run. With this few questions only a large gap means anything.", ""]
    else:
        L = [f"# bench3 report: {meta['run_id']}", "",
         f"{len(ids)} questions · run date {meta['run_date']} · answers and grades by `{meta.get('judge_model')}` (blinded) · "
         "one search per question and arm; the as-of date and any date window go to each vendor's own date filters.", "",
         f"`{REC}` = linkup-deep on two-document questions, linkup-standard elsewhere (scored from the same calls, no extra spend). "
         "`claude-websearch` = a Claude Code session with one WebSearch call per question, graded blind with the others.", ""]

    # summary
    L += ["## Summary", "", "| Arm | Correct | Incorrect | Not attempted | Leaked (as-of rows) | p50 search ms | Search $ / q | $ / correct | Searches / q |",
          "|---|---|---|---|---|---|---|---|---|"]
    for a in arms:
        gs = [g(i, a) for i in ids if (i, a) in J]
        if not gs:
            continue
        recs = [A[(i, a)] for i in ids if (i, a) in A]
        lat = [c["latency_ms"] for r in recs for c in r["search_calls"] if "latency_ms" in c]
        fees = [fee(a, r) for r in recs]
        priced = fees and all(f is not None for f in fees)
        leaks = sum(bool((J.get((i, a)) or {}).get("stale_or_leaked")) for i in ids if rows[i]["slice"] == "as_of")
        ok = gs.count("CORRECT")
        L.append(f"| {a} | **{ok}/{len(gs)}** | {gs.count('INCORRECT')} | {gs.count('NOT_ATTEMPTED')} | {leaks} | "
                 f"{R.pct(lat, .5) if lat else '—'} | {(f'{sum(fees) / len(recs):.3f}' if priced else '—')} | "
                 f"{((f'{sum(fees) / ok:.4f}' if ok else '∞') if priced else '—')} | "
                 f"{statistics.mean(r['n_search_calls'] for r in recs):.1f} |")
    L.append("")

    # slices with hypotheses
    L += ["## By slice" + ("" if assistant else " (pre-registered)"), "", "| Slice | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
    for s, label, _ in SLICES:
        kid = [i for i in ids if rows[i]["slice"] == s]
        if not kid:
            continue
        cells = []
        for a in arms:
            c, w = sum(g(i, a) == "CORRECT" for i in kid), sum(g(i, a) == "INCORRECT" for i in kid)
            cells.append(f"{c}/{len(kid)}" + (f" ({w}✗)" if w else ""))
        L.append(f"| {label} (n={len(kid)}) | " + " | ".join(cells) + " |")
    L += ["", "Cells: correct/n, (k✗) = answers graded INCORRECT (a confident wrong answer is worse than a miss).", ""]
    if not assistant:
        L += ["Hypotheses, written before the run (docs/BENCH3.md):", ""] + [f"- {h}" for _, _, h in SLICES] + [""]

    L += ["## By team", "", "| Team | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
    for t in TEAMS:
        kid = [i for i in ids if rows[i]["team"] == t]
        if kid:
            L.append(f"| {t} (n={len(kid)}) | " + " | ".join(f"{sum(g(i, a) == 'CORRECT' for i in kid)}/{len(kid)}" for a in arms) + " |")
    L.append("")

    # paired tests
    linkups = [a for a in arms if a.startswith("linkup")]
    others = [a for a in arms if not a.startswith("linkup")]
    if linkups and others:
        L += ["## Paired comparisons", "", "Same questions; p = exact two-sided sign test on the questions where exactly one arm is right. "
              "p ≥ 0.05 means the gap could be noise at this sample size.", "",
              "| Linkup arm | vs | Slice | Linkup only | Other only | Both | Neither | p |", "|---|---|---|---|---|---|---|---|"]
        for x in [REC] if REC in arms else linkups[:1]:
            for y in others:
                for s, label, _ in [("all", "all", "")] + SLICES:
                    kid = [i for i in ids if (s == "all" or rows[i]["slice"] == s) and (i, x) in J and (i, y) in J]
                    if not kid:
                        continue
                    gx = {i: g(i, x) == "CORRECT" for i in kid}
                    gy = {i: g(i, y) == "CORRECT" for i in kid}
                    w, l = sum(gx[i] and not gy[i] for i in kid), sum(gy[i] and not gx[i] for i in kid)
                    L.append(f"| {x} | {y} | {label} | {w} | {l} | {sum(gx[i] and gy[i] for i in kid)} | "
                             f"{sum(not gx[i] and not gy[i] for i in kid)} | {sign_test(w, l):.2f} |")
        L.append("")

    # where Linkup loses / wins
    mark = {"CORRECT": "✅", "INCORRECT": "❌", "NOT_ATTEMPTED": "➖", "ERROR": "⚠️"}
    L += ["## Per question", "", "| ID | Slice | Team | " + " | ".join(arms) + " |", "|---|---|---|" + "---|" * len(arms)]
    for i in ids:
        L.append(f"| {i} | {rows[i]['slice']} | {rows[i]['team']} | " + " | ".join(mark.get(g(i, a), "—") for a in arms) + " |")
    L.append("")
    if REC in arms or (assistant and linkups):
        lead = REC if REC in arms else linkups[0]
        loss = [(i, y) for i in ids for y in others if g(i, y) == "CORRECT" and g(i, lead) != "CORRECT"]
        if loss:
            L += [f"## Where {lead} loses (another arm got it right)", "",
                  "Root-cause each (retrieval miss, stale index, date filter, wrong entity, answer synthesis) and send to Linkup engineering.", ""]
            seen = set()
            for i, y in loss:
                if i in seen:
                    continue
                seen.add(i)
                j = J.get((i, lead)) or {}
                L.append(f"- **{i}** ({rows[i]['slice']}; right on {', '.join(z for z in others if g(i, z) == 'CORRECT')}): "
                         f"{j.get('reason', '')} Missing: {', '.join(j.get('missing_facts') or ['—'])}")
            L.append("")
    out = run_dir / "bench3_report.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
