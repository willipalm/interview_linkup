#!/usr/bin/env python3
"""Assistant mode: a Claude Code session plays the fund's assistant, writes its own queries and may search several times.
No Anthropic API calls. Grading, ingest and the report are the single-search ones.

    .venv/bin/python scripts/assistant_run.py setup                      # -> runs/<id>-assistant/, no searches yet
    # fresh session per batch (b1, b2, b3, claude): follow runs/<id>/assistant/INSTRUCTIONS_<batch>.md
    .venv/bin/python scripts/assistant_run.py status runs/<id>
    .venv/bin/python scripts/assistant_run.py finish runs/<id>           # -> retrieval.jsonl, handoff/answers.jsonl
    .venv/bin/python scripts/retrieval_run.py grade-prompts runs/<id>    # fresh session grades: handoff/INSTRUCTIONS.md
    .venv/bin/python scripts/retrieval_run.py ingest runs/<id> --model "<model>"
    .venv/bin/python scripts/bench3_report.py runs/<id>

Design (docs/BENCH3.md, "Assistant mode"):
- Questions: every multi_hop, window and deep_doc row (26), chosen before any bench3 results.
- Three vendor batches. Each batch holds every question once, with the vendor rotating across questions, so no session
  sees a question twice and session differences are spread across vendors.
- The search tool takes a task id and looks the vendor up itself; its output and errors never name the vendor.
- Same tool for every vendor: query, optional dates, and --thorough (Linkup depth deep; the other two have no such
  option here, so it changes nothing for them). At most MAX_SEARCHES searches and one --thorough per task.
- The `claude` batch uses Claude's own WebSearch, so its answering session can't be blind. Its grading is.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import random
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import retrieval_run as T  # noqa: E402
import run_eval as R  # noqa: E402
from search_backends import BACKENDS, SearchError  # noqa: E402

SLICES = ["multi_hop", "window", "deep_doc"]
VENDORS = ["linkup", "perplexity", "parallel"]
ARM = {v: f"{v}-assistant" for v in VENDORS}
CLAUDE_ARM = "claude-assistant"
MAX_SEARCHES = 6
MAX_THOROUGH = 1
MAX_FAILURES = 3
DEFAULT_LINKUP_BUDGET = 1.35  # what is left of the 2026-11-29 balance ($5.24) after the single-search run ($3.84), less slack

RULES = """You are the research assistant inside an investment fund's internal chat tool. For each line of `{pending}`, in order:

- Treat the task's `today` as the present date. Don't rely on what you remember: search before answering.
- Answer `question` using **only** what your searches for that task return. Don't use other tasks' results, other files,
  other tools or your own knowledge for facts. If the results don't settle it, say so instead of guessing.
- Write your own queries, and search again when the first results aren't enough: at most {max_s} searches per task.
- Be concise: the direct answer first, then the key facts with dates. List the result URLs you relied on.

Finish one task before you start the next. **Append** one JSON object per line to `{answers}`; never rewrite earlier lines:
`{{"task_id": "...", "answer": "...", "citations": ["https://...", ...]{extra}}}`
"""

VENDOR_INSTR = """# Claude Code task: assistant mode, batch {batch} (`{run_id}`)

{n} questions, each to be answered with a search tool. **Which search service a task uses is hidden on purpose.** Work in a
fresh session. Open only this file, `{pending}` and `{answers}`: not `_key.json`, `_calls.jsonl`, other batches' files,
`gold/`, `docs/`, the scripts, memory files or any other run. Don't try to work out which service a task uses.

{rules}
## Searching

`.venv/bin/python scripts/assistant_run.py search {run_rel} <task_id> --query "<your query>" [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--thorough]`

- `--from` / `--to` limit results to pages published in that range. Not every service supports both, so put a date that
  matters in the query as well, and check the dates on the results.
- `--thorough` asks for a slower, deeper search where the service has one. Once per task at most. Use it when the answer
  needs several documents.
- Use only this tool: no WebSearch, no WebFetch, no other commands that reach the network.
- If it prints `STOP`, stop the batch and tell the user exactly what it printed.

If your context gets full, stop after a finished task. A new session can carry on: first run
`.venv/bin/python scripts/assistant_run.py status {run_rel}`, which refreshes `{pending}`. When nothing is pending, tell
the user batch {batch} is done.
"""

CLAUDE_INSTR = """# Claude Code task: assistant mode, Claude's own search (`{run_id}`)

{n} questions, each to be answered with WebSearch. Work in a fresh session. Open only this file, `{pending}` and
`{answers}`: not `_key.json`, `_calls.jsonl`, other batches' files, `gold/`, `docs/`, the scripts, memory files or any other run.

{rules}
## Searching

Use WebSearch with `mode: "standard"`, and no other tool that reaches the network (no WebFetch). In `searches`, list every
query you sent, in order.

If your context gets full, stop after a finished task. A new session can carry on: first run
`.venv/bin/python scripts/assistant_run.py status {run_rel}`, which refreshes `{pending}`. When nothing is pending, tell
the user the Claude batch is done.
"""


def _rel(p):
    return p.relative_to(ROOT) if p.is_relative_to(ROOT) else p


def _load(run_dir):
    run_dir = pathlib.Path(run_dir).resolve()
    meta = json.loads((run_dir / "meta.json").read_text())
    if meta.get("mode") != "assistant":
        sys.exit(f"{run_dir} is not an assistant-mode run")
    return run_dir, run_dir / "assistant", meta, json.loads((run_dir / "assistant" / "_key.json").read_text())


def _write_jsonl(path, objs):
    with open(path, "w", encoding="utf-8") as f:
        for o in objs:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")


def _answers(ad, batch):
    """Answers of one batch by task id; exits on unreadable lines or a task answered twice."""
    path, out = ad / f"answers_{batch}.jsonl", {}
    if not path.exists():
        return out
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line.strip():
            continue
        try:
            o = json.loads(line)
            tid = o["task_id"]
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            sys.exit(f"{path}: line {n} unreadable: {e}")
        if tid in out:
            sys.exit(f"{path}: {tid} answered twice")
        out[tid] = o
    return out


def _batches(key):
    return sorted({v["batch"] for v in key.values()})


def cmd_setup(args):
    rows, _ = R.load_rows("all", None, args.run_date, False)
    rng = random.Random(f"assistant:{args.run_date}")
    order = []
    for s in SLICES:  # shuffle inside each slice, so every vendor gets a similar mix of slices in every batch
        kid = [r for r in rows if r["slice"] == s]
        rng.shuffle(kid)
        order += kid
    run_id = dt.datetime.now().strftime("%Y%m%d-%H%M%S") + "-bench3-assistant"
    run_dir = (pathlib.Path(args.runs_dir).resolve() if args.runs_dir else ROOT / "runs") / run_id
    ad = run_dir / "assistant"
    ad.mkdir(parents=True)
    jobs = [(r, VENDORS[(i + b) % len(VENDORS)], f"b{b + 1}") for b in range(len(VENDORS)) for i, r in enumerate(order)]
    jobs += [(r, None, "claude") for r in order]
    ids = [f"A{n:03d}" for n in range(1, len(jobs) + 1)]
    rng.shuffle(ids)
    key = {tid: {"id": r["id"], "vendor": v, "arm": ARM[v] if v else CLAUDE_ARM, "batch": b}
           for tid, (r, v, b) in zip(ids, jobs)}
    meta = {"run_id": run_id, "mode": "assistant", "gold": "bench3", "split": "all", "run_date": args.run_date,
            "date_filter": False, "pit_query": "off", "agent_effort": "n/a", "agent_model": "none yet (Claude Code session)",
            "judge_model": "none yet (Claude Code session)", "top_k": R.TOP_K, "max_search_calls": MAX_SEARCHES,
            "budget_usd": {"linkup": args.linkup_budget},
            "arms": {**{ARM[v]: {"backend": v} for v in VENDORS}, CLAUDE_ARM: {"backend": "claude-websearch"}}}
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    (ad / "_key.json").write_text(json.dumps(key, indent=1))
    by_id = {r["id"]: r for r in rows}
    for b in _batches(key):
        tids = [t for t in key if key[t]["batch"] == b]
        rng.shuffle(tids)
        tasks = [{"task_id": t, "today": by_id[key[t]["id"]]["_today"], "question": by_id[key[t]["id"]]["query"]} for t in tids]
        _write_jsonl(ad / f"tasks_{b}.jsonl", tasks)
        _write_jsonl(ad / f"tasks_{b}_pending.jsonl", tasks)
        names = dict(pending=_rel(ad / f"tasks_{b}_pending.jsonl"), answers=_rel(ad / f"answers_{b}.jsonl"))
        rules = RULES.format(max_s=MAX_SEARCHES, extra=', "searches": ["<query>", ...]' if b == "claude" else "", **names)
        tpl = CLAUDE_INSTR if b == "claude" else VENDOR_INSTR
        (ad / f"INSTRUCTIONS_{b}.md").write_text(
            tpl.format(batch=b, run_id=run_id, n=len(tasks), rules=rules, run_rel=_rel(run_dir), **names), encoding="utf-8")
    print(f"Wrote {run_dir}: {len(order)} questions, {len(jobs)} tasks in batches {', '.join(_batches(key))}. "
          f"Linkup spend stops at ${args.linkup_budget:.2f}. No searches made.")
    return 0


def cmd_search(args):
    """The assistant's search tool. Nothing printed here may name or hint at the vendor."""
    run_dir, ad, meta, key = _load(args.run_dir)
    task = key.get(args.task_id)
    if not task or not task["vendor"]:
        sys.exit(f"no search tool for task {args.task_id!r}")
    if args.task_id in _answers(ad, task["batch"]):
        sys.exit("this task already has an answer")
    R.load_env(ROOT / ".env")
    row = T._rows_by_id(meta)[task["id"]]
    vendor = task["vendor"]
    log = ad / "_calls.jsonl"
    calls = R.read_jsonl(log)
    mine = [c for c in calls if c["task_id"] == args.task_id]
    good = [c for c in mine if not c.get("error")]
    if len(good) >= MAX_SEARCHES:
        sys.exit(f"search limit reached ({MAX_SEARCHES}): answer from what you have")
    if len(mine) - len(good) >= MAX_FAILURES:
        sys.exit("STOP: searches keep failing for this task. Tell the user.")
    if args.thorough and sum(bool(c.get("thorough")) for c in good) >= MAX_THOROUGH:
        sys.exit("--thorough was already used for this task: search again without it")
    try:
        frm, to = (d and R._iso(d) and d for d in (args.from_date, args.to_date))
    except ValueError as e:
        sys.exit(str(e))
    if frm and to and frm > to:
        sys.exit("--from is after --to: fix the dates and search again")
    depth = ("deep" if args.thorough else "standard") if vendor == "linkup" else None
    backend = BACKENDS[vendor](**({"depth": depth} if depth else {}))
    if not backend.available:
        sys.exit("STOP: the search service isn't configured. Tell the user.")
    cap = (meta.get("budget_usd") or {}).get(vendor)
    if cap is not None:
        spent = sum(c.get("fee_usd") or 0 for c in calls if c["vendor"] == vendor and not c.get("error"))
        if spent + (backend.fee_usd({"depth": depth}) or 0) > cap + 1e-9:
            sys.exit("STOP: the search budget for this run is used up. Tell the user (they can raise it in meta.json).")
    call = {"task_id": args.task_id, "vendor": vendor, "query": args.query, "thorough": bool(args.thorough), "depth": depth,
            "params": {"from_date": frm, "to_date": to}, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    lock = threading.Lock()
    try:
        out = backend.search(args.query, k=R.TOP_K, from_date=frm, to_date=to, depth=depth)
    except SearchError as e:
        R.append_jsonl(log, {**call, "error": str(e)}, lock)
        if any(code in str(e) for code in ("401", "402", "403")):
            sys.exit("STOP: the search service refused the call (account or credit). Tell the user; details are in _calls.jsonl.")
        sys.exit("The search failed. Try once more.")
    results = T.clean_results(row, out["results"])
    R.append_jsonl(log, {**call, "error": None, "latency_ms": out["latency_ms"], "request": out["request"], "raw": out["raw"],
                         "results": results, "n_results": len(results), "unsupported": out["unsupported"],
                         "fee_usd": out["fee_usd"]}, lock)
    print(json.dumps({"searches_left": MAX_SEARCHES - len(good) - 1, "results": [
        {k: x.get(k) for k in ("url", "title", "published_date", "content")} for x in results]}, ensure_ascii=False, indent=1))
    return 0


def cmd_status(args):
    run_dir, ad, meta, key = _load(args.run_dir)
    for b in _batches(key):
        done = _answers(ad, b)
        tasks = [json.loads(l) for l in open(ad / f"tasks_{b}.jsonl", encoding="utf-8")]
        pending = [t for t in tasks if t["task_id"] not in done]
        _write_jsonl(ad / f"tasks_{b}_pending.jsonl", pending)
        print(f"{b}: {len(tasks) - len(pending)}/{len(tasks)} answered")
    return 0


def cmd_finish(args):
    """Turn the batches into the files grade-prompts, ingest and the report already read."""
    run_dir, ad, meta, key = _load(args.run_dir)
    rows = T._rows_by_id(meta)
    answers = {}
    for b in _batches(key):
        if b in args.skip:
            continue
        got = _answers(ad, b)
        wrong = [t for t in got if key.get(t, {}).get("batch") != b]
        if wrong:
            sys.exit(f"answers_{b}.jsonl holds tasks of another batch: {wrong[:5]}")
        answers.update(got)
    tasks = {t: k for t, k in key.items() if k["batch"] not in args.skip}
    missing = sorted(set(tasks) - set(answers))
    if missing:
        sys.exit(f"{len(missing)} tasks have no answer yet: {missing[:10]}")
    calls = [c for c in R.read_jsonl(ad / "_calls.jsonl") if not c.get("error")]
    recs, no_search, off_list = [], [], []
    for tid, k in tasks.items():
        if k["vendor"]:
            sc = [{f: v for f, v in c.items() if f != "task_id"} for c in calls if c["task_id"] == tid]
            seen = {x["url"] for c in sc for x in c["results"]}
            if any(u not in seen for u in answers[tid].get("citations") or []):
                off_list.append(tid)
        else:
            sc = [{"query": q, "results": [], "fee_usd": None} for q in answers[tid].get("searches") or []]
        if not sc:
            no_search.append(tid)
        recs.append({**T._base_record(rows[k["id"]], k["arm"]), "date_filter": False, "error": None, "search_calls": sc,
                     "n_search_calls": len(sc), "backend_opts": {}})
    over = [t for t, k in tasks.items() if not k["vendor"] and len(answers[t].get("searches") or []) > MAX_SEARCHES]
    _write_jsonl(run_dir / "retrieval.jsonl", recs)
    hd = run_dir / "handoff"
    hd.mkdir(exist_ok=True)
    (hd / "_key.json").write_text(json.dumps({t: [k["id"], k["arm"]] for t, k in tasks.items()}, indent=1))
    _write_jsonl(hd / "answers.jsonl", [{"task_id": t, "answer": answers[t].get("answer") or "",
                                         "citations": answers[t].get("citations") or []} for t in sorted(tasks)])
    instr = T.INSTRUCTIONS.format(n=len(tasks), n_pending=0, run_id=meta["run_id"], run_rel=_rel(run_dir))
    (hd / "INSTRUCTIONS.md").write_text("# Claude Code handoff: grade assistant-mode answers\n\nWork in a fresh session. Don't open "
                                        "`_key.json` or anything outside this folder.\n\n" + instr[instr.index("## Step 2"):], encoding="utf-8")
    if args.skip:
        meta["arms"] = {a: c for a, c in meta["arms"].items() if a in {k["arm"] for k in tasks.values()}}
        (run_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    for label, bad in (("answered without any search", no_search), ("cite a URL their searches didn't return", off_list),
                       (f"used more than {MAX_SEARCHES} searches", over)):
        if bad:
            print(f"WARN  {len(bad)} tasks {label}: {sorted(bad)[:10]}")
    print(f"Wrote {run_dir / 'retrieval.jsonl'} and {len(tasks)} answers. Next: retrieval_run.py grade-prompts {_rel(run_dir)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup", help="write the batches; makes no searches")
    s.add_argument("--run-date", default=dt.date.today().isoformat())
    s.add_argument("--linkup-budget", type=float, default=DEFAULT_LINKUP_BUDGET, help="stop Linkup spend at this many dollars")
    s.add_argument("--runs-dir", help="where to create the run (default: runs/)")
    q = sub.add_parser("search", help="the assistant's search tool")
    q.add_argument("run_dir")
    q.add_argument("task_id")
    q.add_argument("--query", required=True)
    q.add_argument("--from", dest="from_date")
    q.add_argument("--to", dest="to_date")
    q.add_argument("--thorough", action="store_true")
    for name, h in (("status", "progress, and refresh the pending files"), ("finish", "collect answers for grading")):
        p = sub.add_parser(name, help=h)
        p.add_argument("run_dir")
        if name == "finish":
            p.add_argument("--skip", nargs="*", default=[], help="batches to leave out (e.g. claude)")
    args = ap.parse_args()
    return {"setup": cmd_setup, "search": cmd_search, "status": cmd_status, "finish": cmd_finish}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
