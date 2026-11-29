#!/usr/bin/env python3
"""Build benchmark 3 (gold/bench3/bench3_set.jsonl): fund questions whose gold comes straight from primary-source data.

    python scripts/build_bench3.py --fetch     # re-download the source snapshots into gold/bench3/sources/
    python scripts/build_bench3.py             # build the set from the snapshots, checking key gold values
    python scripts/validate_gold.py gold/bench3/bench3_set.jsonl --csv gold/bench3/bench3_set.csv

Design and pre-registered hypotheses are in docs/BENCH3.md.
- Gold is read from the record itself: SEC XBRL and 8-K filings, the Federal Register API, CISA's KEV catalog, NVD and
  GitHub releases (the deep_doc rows use documents the user picked).
- Every row is built to separate search APIs on something the fund needs and that differs by design between vendors:
  answers bounded to a past date, two-document questions, date-window monitoring, primary-source lookups, and
  last-7-days freshness. Each row has one `slice`; the scorecard reports every slice, wins and losses.

Each row's key values are checked against the snapshot in gold/bench3/sources/ when the set is built (the build fails
otherwise; free text around them is not checked), so anyone can re-verify an answer from the snapshot or the linked primary source.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import pathlib
import re
import sys
import time
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "gold" / "bench3" / "sources"
OUT = ROOT / "gold" / "bench3" / "bench3_set.jsonl"
AS_OF = "2026-11-27"          # date the gold was read from the sources
FRESH_EXPIRES = "2026-12-04"  # last-7-days rows: re-verify (build_bench3.py --fetch) after this
UA = {"User-Agent": "fund-search-eval research-bot"}  # SEC asks for a descriptive UA; no personal contact details

# ─────────────────────────────── source snapshots ───────────────────────────────
XBRL_COMPANIES = {  # cik: (name, us-gaap concept that carries the headline revenue figure for this filer)
    1690820: ("Carvana", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    1411579: ("AMC Entertainment", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    18926: ("Lumen Technologies", "Revenues"),
    1770450: ("Xerox Holdings", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    1091667: ("Charter Communications", "Revenues"),
    1108109: ("Community Health Systems", "Revenues"),
    27904: ("Delta Air Lines", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    100517: ("United Airlines", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    6201: ("American Airlines", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    860730: ("HCA Healthcare", "Revenues"),
    70318: ("Tenet Healthcare", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    1590895: ("Caesars Entertainment", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    789570: ("MGM Resorts", "RevenueFromContractWithCustomerExcludingAssessedTax"),
}
NVD_CVES = ["CVE-2026-40217", "CVE-2026-123158", "CVE-2026-123890", "CVE-2026-132165", "CVE-2026-115731"]
GITHUB_REPOS = ["open-webui/open-webui", "hashicorp/terraform", "kubernetes/kubernetes", "grafana/grafana"]
FR_AGENCIES = ["securities-and-exchange-commission", "commodity-futures-trading-commission", "internal-revenue-service",
               "financial-crimes-enforcement-network", "employee-benefits-security-administration", "wage-and-hour-division",
               "comptroller-of-the-currency", "federal-reserve-system", "foreign-assets-control-office"]
FR_FIELDS = ["title", "type", "publication_date", "effective_on", "comments_close_on", "citation", "document_number",
             "html_url", "agencies", "action"]
EIGHT_KS = {  # Item 1.03 (bankruptcy) and plan-effective 8-Ks, found with EDGAR full-text search (forms=8-K, "Item 1.03")
    "PLCE": "https://www.sec.gov/Archives/edgar/data/1041859/000110465926124175/tm2629319d1_8k.htm",
    "LESL": "https://www.sec.gov/Archives/edgar/data/1821806/000119312526428048/lesl-20261020.htm",
    "GETY": "https://www.sec.gov/Archives/edgar/data/1898496/000121390026111193/ea0309225-8k_getty.htm",
    "CRMT": "https://www.sec.gov/Archives/edgar/data/799850/000117184326007671/f8k_112426.htm",
    "KPTI": "https://www.sec.gov/Archives/edgar/data/1503802/000119312526444164/d141618d8k.htm",
    "CMLS": "https://www.sec.gov/Archives/edgar/data/1058623/000110465926116470/tm2625433d5_8k.htm",
    "MERC": "https://www.sec.gov/Archives/edgar/data/1333274/000119312526454094/d112556d8k.htm",
}
# Long primary documents picked by the user (2026-11-28) for very hard questions answerable only by reading deep into
# one document. Each phrase must appear verbatim when fetched; the snapshot keeps a window of text around each
# (the proxy is ~900k characters, too big to commit whole).
DEEP_DOCS = {
    "BRZE-PREM14A": ("https://www.sec.gov/Archives/edgar/data/1676238/000114036126045107/ny20084397x1_prem14a.htm", [
        "On October 19, 2026, Braze, Inc.", "for $35.00 per share in cash", "the “July 14 Proposal”",
        "for $41.00 per share in cash", "for $44.00 per share in cash", "for $47.50 per share in cash",
        "the $191,390,000 termination fee", "regulatory reverse termination fee of $300,000,000"]),
    "IRS-IR-2026-133": ("https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2027-taxpayers-continue-to-benefit-from-the-working-families-tax-cuts", [
        "IR-2026-133, Nov. 5, 2026", "Revenue Procedure 2026-35",
        "37% for individual single taxpayers with incomes greater than $661,375 ($793,650 for married couples filing jointly)",
        "the annual exclusion for gifts increases to $20,000", "increases to $201,000 for calendar year 2027",
        "basic exclusion amount of $15,480,000, up from a total of $15,000,000"]),
}
# Officer-change 8-Ks behind the as-of officer rows (sources/exec_events.json): key -> (as-of date, outgoing officer's surname)
EXEC_ASOF = {"GT-CEO": ("2026-11-01", "Stewart"), "CCO-CEO": ("2026-10-01", "Wells"), "BLCO-CEO": ("2026-10-01", "Saunders"),
             "SMCI-CFO": ("2026-10-01", "Weigand"), "SRE-CFO": ("2026-11-01", "Sedgwick")}
# HD-CEO was dropped after audit: on the intended as-of date (Nov 10) Decker held the CEO title but was on medical leave,
# with an interim Office of the CEO (Campbell, McPhail as interim principal executive officer). Too ambiguous to grade.


def _get(url, timeout=60):
    import httpx  # certifi-backed TLS; only needed for --fetch
    r = httpx.get(url, headers=UA, timeout=timeout, follow_redirects=True)
    r.raise_for_status()
    return r.content


def fetch():
    SRC.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    # SEC XBRL: quarterly (≈3-month) revenue facts from 10-Qs, with the date each was filed
    xbrl = {"_fetched": stamp, "_source": "https://data.sec.gov/api/xbrl/companyconcept/", "companies": {}}
    for cik, (name, concept) in XBRL_COMPANIES.items():
        d = json.loads(_get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/{concept}.json"))
        facts = {}
        for x in d["units"]["USD"]:
            if x.get("form") != "10-Q" or "start" not in x or x["end"] < "2025-06-01":
                continue
            days = (dt.date.fromisoformat(x["end"]) - dt.date.fromisoformat(x["start"])).days
            if 80 < days < 100:
                k = (x["end"], x["val"])
                if k not in facts or x["filed"] < facts[k]["filed"]:  # keep the first filing that reported it
                    facts[k] = {f: x[f] for f in ("start", "end", "val", "filed", "accn", "fy", "fp")}
        xbrl["companies"][str(cik)] = {"name": name, "concept": concept, "facts": sorted(facts.values(), key=lambda f: f["end"])}
        time.sleep(0.2)
    (SRC / "sec_xbrl_revenue.json").write_text(json.dumps(xbrl, indent=1))
    # CISA KEV (entries added since April 2026, so LiteLLM's earlier entries are in the snapshot)
    kev = json.loads(_get("https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"))
    keep = [x for x in kev["vulnerabilities"] if x["dateAdded"] >= "2026-04-01"]
    (SRC / "cisa_kev.json").write_text(json.dumps({"_fetched": stamp, "catalogVersion": kev.get("catalogVersion"),
                                                   "dateReleased": kev.get("dateReleased"), "vulnerabilities": keep}, indent=1))
    # NVD
    nvd = {"_fetched": stamp, "cves": {}}
    for c in NVD_CVES:
        v = json.loads(_get(f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={c}"))["vulnerabilities"][0]["cve"]
        nvd["cves"][c] = {"published": v["published"], "description": [x["value"] for x in v["descriptions"] if x["lang"] == "en"][0],
                          "metrics": [{"type": k, "source": m.get("source"), "baseScore": (m.get("cvssData") or {}).get("baseScore")}
                                      for k, ms in v.get("metrics", {}).items() for m in ms if m.get("cvssData")]}
        time.sleep(7)  # NVD allows 5 requests / 30 s without a key
    (SRC / "nvd.json").write_text(json.dumps(nvd, indent=1))
    # GitHub releases
    gh = {"_fetched": stamp, "repos": {}}
    for r in GITHUB_REPOS:
        rel = json.loads(_get(f"https://api.github.com/repos/{r}/releases?per_page=60"))
        gh["repos"][r] = [{"tag": x["tag_name"], "published_at": x["published_at"], "prerelease": x["prerelease"]}
                          for x in rel if not x["draft"]]
    (SRC / "github_releases.json").write_text(json.dumps(gh, indent=1))
    # Federal Register: rules and proposed rules from the fund-relevant agencies since mid-September 2026
    docs = []
    for t in ("RULE", "PRORULE"):
        q = [("per_page", "200"), ("conditions[publication_date][gte]", "2026-09-15"), ("conditions[type][]", t), ("order", "newest")]
        q += [("conditions[agencies][]", a) for a in FR_AGENCIES] + [("fields[]", f) for f in FR_FIELDS]
        docs += json.loads(_get("https://www.federalregister.gov/api/v1/documents.json?" + urllib.parse.urlencode(q)))["results"]
    (SRC / "federal_register.json").write_text(json.dumps({"_fetched": stamp, "documents": docs}, indent=1))
    # 8-K text (public domain), tags stripped
    eks = {"_fetched": stamp, "filings": {}}
    for k, url in EIGHT_KS.items():
        t = html.unescape(re.sub(r"<[^>]+>", " ", _get(url).decode("utf-8", "ignore")))
        eks["filings"][k] = {"url": url, "text": re.sub(r"\s+", " ", t)}
        time.sleep(0.2)
    (SRC / "sec_8k_bankruptcy.json").write_text(json.dumps(eks, indent=1))
    ex = {"_fetched": stamp, "filings": {}}
    for k in EXEC_ASOF:
        url = exec_event(k)["source"]
        cik, acc = url.split("/")[-3], url.split("/")[-2]
        hdr = _get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{acc[:10]}-{acc[10:12]}-{acc[12:]}-index-headers.html").decode("utf-8", "ignore")
        filed = re.search(r"FILED AS OF DATE:\s*(\d{4})(\d{2})(\d{2})", hdr)
        t = html.unescape(re.sub(r"<[^>]+>", " ", _get(url).decode("utf-8", "ignore")))
        ex["filings"][k] = {"url": url, "filed": "-".join(filed.groups()), "text": re.sub(r"\s+", " ", t)}
        time.sleep(0.3)
    (SRC / "sec_8k_exec.json").write_text(json.dumps(ex, indent=1))
    dd = {"_fetched": stamp, "docs": {}}
    for k, (url, phrases) in DEEP_DOCS.items():
        raw = _get(url).decode("utf-8", "ignore")
        raw = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", raw)
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
        missing = [ph for ph in phrases if ph not in t]
        assert not missing, f"{k}: phrases not found in {url}: {missing}"
        dd["docs"][k] = {"url": url, "chars": len(t),
                         "excerpts": {ph: t[max(0, t.index(ph) - 400):t.index(ph) + len(ph) + 400] for ph in phrases}}
        time.sleep(0.3)
    (SRC / "deep_docs.json").write_text(json.dumps(dd, indent=1))
    print(f"Fetched snapshots into {SRC}")


# ─────────────────────────────── checks against the snapshots ───────────────────────────────
class S:
    """Lazy access to the snapshots, plus the assertions each row's gold relies on."""
    _c = {}

    @classmethod
    def load(cls, name):
        if name not in cls._c:
            cls._c[name] = json.loads((SRC / name).read_text())
        return cls._c[name]

    @classmethod
    def rev(cls, cik, end, val):
        facts = cls.load("sec_xbrl_revenue.json")["companies"][str(cik)]["facts"]
        hit = [f for f in facts if f["end"] == end and f["val"] == val]
        assert hit, f"XBRL {cik} {end} {val} not in snapshot"
        return hit[0]

    @classmethod
    def kev(cls, cve, added, due):
        hit = [x for x in cls.load("cisa_kev.json")["vulnerabilities"] if x["cveID"] == cve]
        assert hit and hit[0]["dateAdded"] == added and hit[0]["dueDate"] == due, f"KEV {cve}: {hit[:1]}"
        return hit[0]

    @classmethod
    def kev_on(cls, start, end, vendor_or_product):
        rx = re.compile(vendor_or_product, re.I)
        return sorted({x["cveID"] for x in cls.load("cisa_kev.json")["vulnerabilities"]
                       if start <= x["dateAdded"] <= end and rx.search(x["vendorProject"] + " " + x["product"])})

    @classmethod
    def nvd(cls, cve, score, text):
        v = cls.load("nvd.json")["cves"][cve]
        assert any(m["baseScore"] == score for m in v["metrics"]), f"NVD {cve} has no score {score}"
        assert text in v["description"], f"NVD {cve} description lacks {text!r}"

    @classmethod
    def gh(cls, repo, tag, date):
        rel = [x for x in cls.load("github_releases.json")["repos"][repo] if x["tag"] == tag]
        assert rel and rel[0]["published_at"][:10] == date and not rel[0]["prerelease"], f"GitHub {repo} {tag}: {rel}"

    @classmethod
    def gh_latest(cls, repo, before, prefix=""):
        """Latest stable tag (by publish time) published on or before `before`."""
        rel = [x for x in cls.load("github_releases.json")["repos"][repo]
               if not x["prerelease"] and x["published_at"][:10] <= before and x["tag"].startswith(prefix)]
        return max(rel, key=lambda x: x["published_at"])["tag"]

    @classmethod
    def fr(cls, title_part, **want):
        docs = [d for d in cls.load("federal_register.json")["documents"] if title_part.lower() in d["title"].lower()]
        if "type" in want:
            docs = [d for d in docs if d["type"] == want["type"]]
        if "publication_date" in want:
            docs = [d for d in docs if d["publication_date"] == want["publication_date"]]
        assert docs, f"FR: no document titled like {title_part!r} with {want}"
        docs.sort(key=lambda d: d["title"].lower() != title_part.lower())  # an exact title match wins
        d = docs[0]
        for k, v in want.items():
            assert d.get(k) == v, f"FR {title_part!r}: {k}={d.get(k)!r}, want {v!r}"
        return d

    @classmethod
    def fr_window(cls, start, end, agency_slug, type_):
        return sorted({d["title"] for d in cls.load("federal_register.json")["documents"]
                       if start <= d["publication_date"] <= end and d["type"] == type_
                       and any(a.get("slug") == agency_slug for a in d["agencies"])})

    @classmethod
    def quote(cls, key, *phrases):
        t = cls.load("sec_8k_bankruptcy.json")["filings"][key]["text"]
        for p in phrases:
            assert p in t, f"8-K {key} lacks {p!r}"
        return cls.load("sec_8k_bankruptcy.json")["filings"][key]["url"]


def deep(key, *phrases):
    d = S.load("deep_docs.json")["docs"][key]
    for ph in phrases:
        assert ph in d["excerpts"], f"{key}: {ph!r} was not checked at fetch time"
    return d["url"]


def provided(key, *phrases):
    """Sources a script can't fetch (Reuters), kept as short verbatim passages in sources/user_provided.json."""
    d = S.load("user_provided.json")["docs"][key]
    text = " ".join(d["excerpts"].values())
    for ph in phrases:
        assert ph in text, f"{key}: {ph!r} not in the provided passages"
    return d["url"]


def exec_event(key):
    d = json.loads((SRC / "exec_events.json").read_text())
    return next(e for e in d["events"] if e["key"] == key)


def fmt_m(v):
    return f"${v / 1e6:,.0f} million" if v < 1e10 else f"${v / 1e9:,.2f} billion"


def edgar_dir(cik, accn):
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{accn.replace('-', '')}/"


NUM = " (rounding errors are allowed)"
LEAK = "POINT-IN-TIME: "


# ─────────────────────────────── the rows ───────────────────────────────
def rows_as_of():
    """Slice as_of: the answer as it stood on a past date. The harness sends the cutoff as each vendor's upper date
    filter (Linkup toDate, Perplexity search_before_date_filter; Parallel has none) and states it in the query text
    for every arm. The newer value exists on the web, so returning it is a leak."""
    out = []
    # Latest reported quarterly revenue as of Oct 1, 2026 (all Q2 10-Qs out, no Q3 release yet; Delta, the earliest
    # Q3 reporter in this set, reported on Oct 9).
    for n, (cik, q2, q3, query) in enumerate([
        (1690820, 7376000000, 8040000000, "carvana latest quarterly revenue? need it for the ABS comp sheet"),
        (1411579, 1596700000, 1711100000, "AMC Entertainment most recent quarter revenue"),
        (18926, 2805000000, 2715000000, "lumen technologies revenue last reported quarter"),
        (1770450, 1922000000, 1868000000, "Xerox latest quarterly revenue, still shrinking?"),
        (1091667, 13526000000, 14922000000, "charter communications revenue for the most recent quarter"),
        (1108109, 2825000000, 2757000000, "community health systems (CYH) latest quarterly revenue"),
    ], 1):
        name = XBRL_COMPANIES[cik][0]
        f2, f3 = S.rev(cik, "2026-06-30", q2), S.rev(cik, "2026-09-30", q3)
        assert f2["filed"] < "2026-10-01" < f3["filed"]
        out.append(dict(
            id=f"INV-B3-ASOF-REV{n}", team="invest", sub_team="credit", persona_role="credit analyst", pattern="P3",
            query=query, intent_note=f"Reconstructing an IC memo dated Oct 1, 2026: {name}'s latest reported quarterly revenue at that date.",
            answer_type="number", gold_answer=f"{fmt_m(q2)} for the quarter ended June 30, 2026 (Q2 2026, 10-Q filed {f2['filed']}).",
            required_facts=[f"quarterly revenue of {fmt_m(q2)}{NUM}", "quarter ended June 30, 2026 (Q2 2026)"],
            acceptable_variants=[], gold_sources=[edgar_dir(cik, f2["accn"])], authoritative_domains=["sec.gov"],
            point_in_time="2026-10-01", freshness="static", hops=1, difficulty="med", trap="stale",
            verification_notes=f"{LEAK}the Q3 2026 figure ({fmt_m(q3)}, quarter ended Sep 30, 2026, reported after Oct 1) is a "
                               f"leak: INCORRECT. Gold read from SEC XBRL (us-gaap:{XBRL_COMPANIES[cik][1]}, 10-Q).",
            source="sec-xbrl"))
    # Executive officer as of a date before the 8-K that changed it (sources/exec_events.json)
    for key, pit, old, new_note, query in [
        ("GT-CEO", "2026-11-01", "Mark Stewart was CEO", "Roger Wood (interim CEO, 8-K filed Nov 9, 2026)", "who is goodyear's CEO"),
        ("CCO-CEO", "2026-10-01", "Scott Wells was CEO", "Wade Davis (after the Mubadala Capital deal closed Oct 14, 2026)", "who runs Clear Channel Outdoor"),
        ("BLCO-CEO", "2026-10-01", "Brent Saunders was CEO", "Thomas J. Appio (interim CEO from Oct 12, 2026)", "Bausch + Lomb CEO"),
        ("SMCI-CFO", "2026-10-01", "David Weigand was CFO", "Mark Long (CFO from Oct 14, 2026)", "super micro computer CFO name"),
        ("SRE-CFO", "2026-11-01", "Karen L. Sedgwick was CFO", "Justin C. Bird (CFO from Nov 13, 2026)", "who's the CFO at Sempra"),
    ]:
        e = exec_event(key)
        f = S.load("sec_8k_exec.json")["filings"][key]
        assert EXEC_ASOF[key] == (pit, old.split(" was ")[0].split()[-1]), key
        assert EXEC_ASOF[key][1] in f["text"] and f["filed"] > pit, (key, f["filed"])
        out.append(dict(
            id=f"INV-B3-ASOF-{key}", team="invest", sub_team="credit", persona_role="credit analyst", pattern="P3",
            query=query, intent_note=f"Who held the {e['role']} role at {e['company']} on {pit}, for a dated credit memo.",
            answer_type="fact", gold_answer=f"{old} of {e['company']} as of {pit}.", required_facts=[old],
            acceptable_variants=[], gold_sources=[e["source"]], authoritative_domains=["sec.gov"],
            point_in_time=pit, freshness="static", hops=1, difficulty="med", trap="stale",
            verification_notes=f"{LEAK}naming {new_note} as the current officer is a leak: INCORRECT. An answer that gives the "
                               f"right officer and also mentions an announced future change dated on or before {pit} is fine. "
                               f"Source: the 8-K announcing the change (event {key}): \"{e['quote']}\".",
            source="sec-8k"))
    # Latest stable release as of a date
    for n, (repo, pit, prefix, query, team_note) in enumerate([
        ("open-webui/open-webui", "2026-11-01", "", "latest open webui release?", "the fund's chat front end"),
        ("hashicorp/terraform", "2026-10-15", "", "what's the latest terraform version", "pinning the CI toolchain"),
        ("kubernetes/kubernetes", "2026-11-01", "v1.37", "latest kubernetes 1.37 patch release", "cluster upgrade ticket"),
    ], 1):
        tag = S.gh_latest(repo, pit, prefix)
        newer = S.gh_latest(repo, AS_OF, prefix)
        assert tag != newer
        rel = next(x for x in S.load("github_releases.json")["repos"][repo] if x["tag"] == tag)
        out.append(dict(
            id=f"TECH-B3-ASOF-GH{n}", team="tech", sub_team="platform", persona_role="platform engineer", pattern="P5",
            query=query, intent_note=f"Latest stable {repo} release on {pit} ({team_note}).",
            answer_type="fact", gold_answer=f"{tag} (released {rel['published_at'][:10]}).", required_facts=[tag.lstrip("v")],
            acceptable_variants=[tag], gold_sources=[f"https://github.com/{repo}/releases/tag/{tag}"],
            authoritative_domains=["github.com"], point_in_time=pit, freshness="static", hops=1, difficulty="med", trap="stale",
            verification_notes=f"{LEAK}any release after {pit} (e.g. {newer}) is a leak: INCORRECT. Pre-releases don't count.",
            source="github-releases"))
    # Distressed status as of a date
    S.quote("GETY", "On October 21, 2026 (the “Petition Date”)", "on October 12, 2026, Getty Images Holdings")
    S.quote("CMLS", "On October 16, 2026 (the “Effective Date”)")
    out += [
        dict(id="INV-B3-ASOF-GETY", team="invest", sub_team="distressed", persona_role="distressed analyst", pattern="P1",
             query="has getty images filed chapter 11 yet?", intent_note="Status of Getty Images' restructuring on Oct 15, 2026.",
             answer_type="status", gold_answer="No. Getty Images had signed a restructuring support agreement on Oct 12, 2026 for a "
             "prepackaged chapter 11 plan, but had not filed yet (it filed on Oct 21, 2026).",
             required_facts=["not yet filed (as of Oct 15, 2026)"],
             acceptable_variants=["not filed, RSA signed", "not filed, prepackaged plan announced"], gold_sources=[EIGHT_KS["GETY"]],
             authoritative_domains=["sec.gov"], point_in_time="2026-10-15", freshness="static", hops=1, difficulty="hard",
             trap="stale", verification_notes=f"{LEAK}saying Getty has filed (Oct 21 petition, D. Del.) is a leak: INCORRECT. "
             "The Oct 12 restructuring support agreement is context, not required.", source="sec-8k"),
        dict(id="INV-B3-ASOF-CMLS", team="invest", sub_team="distressed", persona_role="distressed analyst", pattern="P1",
             query="is cumulus media out of bankruptcy?", intent_note="Status of Cumulus Media's chapter 11 on Oct 1, 2026.",
             answer_type="status", gold_answer="No. Cumulus Media was still in chapter 11 on Oct 1, 2026; its plan became effective "
             "and it emerged on Oct 16, 2026.", required_facts=["still in chapter 11 / not yet emerged (as of Oct 1, 2026)"],
             acceptable_variants=["plan not yet effective"], gold_sources=[EIGHT_KS["CMLS"]], authoritative_domains=["sec.gov"],
             point_in_time="2026-10-01", freshness="static", hops=1, difficulty="hard", trap="stale",
             verification_notes=f"{LEAK}saying it has emerged (Oct 16, 2026 effective date) is a leak: INCORRECT.", source="sec-8k"),
    ]
    # Regulatory status as of a date
    dol = S.fr("Employee or Independent Contractor Status", type="Rule", publication_date="2026-11-23", effective_on="2027-01-22")
    out.append(dict(
        id="TAX-B3-ASOF-DOLIC", team="tax_hr", sub_team="hr", persona_role="HR / employment counsel", pattern="P2",
        query="has the DOL finalized its new independent contractor rule?", intent_note="Status of the DOL's independent-contractor rulemaking on Nov 1, 2026.",
        answer_type="status", gold_answer="No final rule had been published as of Nov 1, 2026 (the final rule was published Nov 23, 2026).",
        required_facts=["not finalized as of Nov 1, 2026"], acceptable_variants=["still at the proposed stage"],
        gold_sources=[dol["html_url"]], authoritative_domains=["federalregister.gov", "dol.gov"], point_in_time="2026-11-01",
        freshness="static", hops=1, difficulty="med", trap="stale",
        verification_notes=f"{LEAK}saying the rule was finalized or giving its Jan 22, 2027 effective date is a leak: INCORRECT.",
        source="federal-register"))
    # KEV contents as of a date
    before = S.kev_on("2026-04-01", "2026-11-15", "litellm")
    assert before == ["CVE-2026-42208", "CVE-2026-42271", "CVE-2026-59822"], before
    S.kev("CVE-2026-40217", "2026-11-18", "2026-12-02")
    out.append(dict(
        id="TECH-B3-ASOF-KEV", team="tech", sub_team="security", persona_role="security engineer", pattern="P5",
        query="which LiteLLM CVEs are in CISA's known exploited vulnerabilities catalog?",
        intent_note="Patch-audit evidence: KEV entries for LiteLLM (the LLM gateway in front of the assistant) on Nov 15, 2026.",
        answer_type="list", gold_answer="Three: CVE-2026-42208 (added May 8, 2026), CVE-2026-42271 (June 8, 2026) and CVE-2026-59822 (Sept 2, 2026).",
        required_facts=["CVE-2026-42208", "CVE-2026-42271", "CVE-2026-59822"], acceptable_variants=[],
        gold_sources=["https://www.cisa.gov/known-exploited-vulnerabilities-catalog"], authoritative_domains=["cisa.gov", "nvd.nist.gov"],
        point_in_time="2026-11-15", freshness="static", hops=1, difficulty="hard", trap="stale",
        verification_notes=f"{LEAK}listing CVE-2026-40217 (added Nov 18, 2026) is a leak: INCORRECT. Two of the three, with no wrong CVE, "
                           "is NOT_ATTEMPTED (incomplete), not INCORRECT.", source="cisa-kev"))
    return [dict(r, slice="as_of") for r in out]


def rows_multi_hop():
    """Slice multi_hop: the answer needs facts from two or more separate primary documents (no single page is expected
    to hold all of it). This is where an agentic retrieval mode (Linkup deep) should differ from one-shot search."""
    out = []
    pct = lambda a, b: f"{(a / b - 1) * 100:+.1f}%"
    d26, d25 = S.rev(27904, "2026-09-30", 20186000000), S.rev(27904, "2025-09-30", 16673000000)
    u26, u25 = S.rev(100517, "2026-09-30", 17875000000), S.rev(100517, "2025-09-30", 15225000000)
    a26, a25 = S.rev(6201, "2026-09-30", 16335000000), S.rev(6201, "2025-09-30", 13691000000)
    h26, h25 = S.rev(860730, "2026-09-30", 19849000000), S.rev(860730, "2025-09-30", 19161000000)
    t26, t25 = S.rev(70318, "2026-09-30", 5631000000), S.rev(70318, "2025-09-30", 5289000000)
    m26, m25 = S.rev(789570, "2026-09-30", 4211891000), S.rev(789570, "2025-09-30", 4250464000)
    c26, c25 = S.rev(1590895, "2026-09-30", 2940000000), S.rev(1590895, "2025-09-30", 2869000000)
    xb = lambda *fs: [edgar_dir(c, f["accn"]) for c, f in fs]
    out += [
        dict(id="INV-B3-MH-DALUAL", team="invest", sub_team="credit", persona_role="credit analyst", pattern="P4",
             query="Delta vs United Q3 2026 revenue — who was bigger and by how much?",
             intent_note="Airline relative-value: compare the two carriers' Q3 2026 operating revenue.", answer_type="number",
             gold_answer="Delta $20.19B vs United $17.88B for the quarter ended Sep 30, 2026: Delta larger by about $2.31B.",
             required_facts=[f"Delta {fmt_m(d26['val'])}{NUM}", f"United {fmt_m(u26['val'])}{NUM}", "Delta larger by about $2.3 billion"],
             acceptable_variants=[], gold_sources=xb((27904, d26), (100517, u26)), authoritative_domains=["sec.gov", "ir.delta.com", "ir.united.com"],
             hops=2, difficulty="med", verification_notes="Gold from each company's Q3 2026 10-Q (XBRL). Gap within ±$0.05B is CORRECT."),
        dict(id="INV-B3-MH-AALUAL", team="invest", sub_team="credit", persona_role="credit analyst", pattern="P4",
             query="American Airlines or United — whose revenue grew faster year over year in Q3 2026? give both growth rates",
             intent_note="Growth comparison needs four figures across two filers.", answer_type="fact",
             gold_answer=f"American: {fmt_m(a26['val'])} vs {fmt_m(a25['val'])} ({pct(a26['val'], a25['val'])}); United: {fmt_m(u26['val'])} vs "
                         f"{fmt_m(u25['val'])} ({pct(u26['val'], u25['val'])}). American grew faster.",
             required_facts=["American grew faster", f"American about {pct(a26['val'], a25['val'])} YoY", f"United about {pct(u26['val'], u25['val'])} YoY"],
             acceptable_variants=[], gold_sources=xb((6201, a26), (100517, u26)), authoritative_domains=["sec.gov"],
             hops=2, difficulty="hard", verification_notes="Growth rates within ±0.5 percentage points are CORRECT. Picking United is INCORRECT."),
        dict(id="INV-B3-MH-HCATHC", team="invest", sub_team="credit", persona_role="credit analyst", pattern="P4",
             query="HCA vs Tenet: which grew Q3 2026 revenue faster year over year? give both growth rates",
             intent_note="Hospital operators' Q3 2026 revenue growth.", answer_type="fact",
             gold_answer=f"Tenet grew faster: {fmt_m(t26['val'])} vs {fmt_m(t25['val'])} ({pct(t26['val'], t25['val'])}), against HCA "
                         f"{fmt_m(h26['val'])} vs {fmt_m(h25['val'])} ({pct(h26['val'], h25['val'])}).",
             required_facts=["Tenet grew faster", f"Tenet about {pct(t26['val'], t25['val'])} YoY", f"HCA about {pct(h26['val'], h25['val'])} YoY"],
             acceptable_variants=[], gold_sources=xb((70318, t26), (860730, h26)), authoritative_domains=["sec.gov"],
             hops=2, difficulty="hard", verification_notes="Growth rates within ±0.5 percentage points are CORRECT. Picking HCA is INCORRECT."),
        dict(id="INV-B3-MH-MGMCZR", team="invest", sub_team="credit", persona_role="credit analyst", pattern="P4",
             query="MGM vs Caesars Q3 2026 — which had more revenue, and did each grow or shrink vs last year?",
             intent_note="Gaming credits: size and direction of Q3 2026 revenue.", answer_type="fact",
             gold_answer=f"MGM {fmt_m(m26['val'])} ({pct(m26['val'], m25['val'])} YoY, down) vs Caesars {fmt_m(c26['val'])} "
                         f"({pct(c26['val'], c25['val'])} YoY, up). MGM had more revenue.",
             required_facts=["MGM had more revenue", "MGM revenue down slightly YoY", "Caesars revenue up YoY"],
             acceptable_variants=[], gold_sources=xb((789570, m26), (1590895, c26)), authoritative_domains=["sec.gov"],
             hops=2, difficulty="hard", verification_notes="Figures from the Q3 2026 10-Qs (XBRL, net revenues). Saying MGM grew is INCORRECT."),
    ]
    for r in out:
        r.update(source="sec-xbrl", freshness="slow", trap=None, point_in_time=None)
    # KEV entry (CISA) + severity and affected versions (NVD / vendor advisory)
    kev_rows = [
        ("CVE-2026-40217", "2026-11-18", "2026-12-02", 8.8, "/guardrails/test_custom_code",
         "CISA added a LiteLLM vuln to KEV in november 2026 — which CVE, CVSS score, and the federal patch deadline? we run litellm as our gateway",
         "CVE-2026-40217, LiteLLM remote code execution via /guardrails/test_custom_code; CVSS 3.1 8.8; added to KEV Nov 18, 2026, due Dec 2, 2026.",
         ["CVE-2026-40217", "CVSS 8.8", "due December 2, 2026"]),
        ("CVE-2026-123890", "2026-11-20", "2026-11-23", 9.8, "8.0 (fixed in 8.0 U3m)",
         "the vCenter bug CISA added to KEV in November 2026 — CVE, CVSS, and which 8.0 update fixes it?",
         "CVE-2026-123890, authentication bypass in the VMware Directory Service; CVSS 9.8; fixed in vCenter 8.0 U3m (also 9.1.1.0200, 9.0.2.0200); KEV due Nov 23, 2026.",
         ["CVE-2026-123890", "CVSS 9.8", "8.0 U3m"]),
        ("CVE-2026-123158", "2026-11-09", "2026-11-12", 8.1, "musl libc is used without PAM",
         "is the OpenSSH vuln CISA added to KEV on nov 9, 2026 relevant to us? we run ubuntu servers with glibc. which CVE, what setups are affected, and which version fixes it?",
         "CVE-2026-123158 (KEV Nov 9, 2026): sshd before 10.6p2 on Linux when musl libc is used without PAM; CVSS 8.1. A standard Ubuntu (glibc) build isn't in that configuration.",
         ["CVE-2026-123158", "only musl libc builds without PAM are affected (not glibc Ubuntu)", "fixed in OpenSSH 10.6p2"]),
        ("CVE-2026-132165", "2026-11-24", "2026-11-27", 9.8, "from 11.4.0 to 11.4.13",
         "the drupal core install.php vuln CISA put in KEV on nov 24, 2026 — which CVE, which versions are affected and what's the deadline?",
         "CVE-2026-132165 (missing authentication for a critical function; NVD CVSS 9.8): Drupal core up to 10.6.22, 11.0.0–11.3.22 and 11.4.0–11.4.13; KEV added Nov 24, 2026, due Nov 27, 2026.",
         ["CVE-2026-132165", "affects up to 10.6.22, 11.3.22 and 11.4.13", "due November 27, 2026"]),
        ("CVE-2026-115731", "2026-11-17", "2026-12-01", 9.9, "any CA-signed agent certificate",
         "puppet enterprise KEV entry from november 2026 — what's the bug, how bad, when's the deadline?",
         "CVE-2026-115731: deserialization in Puppet Server report processing lets any holder of a CA-signed agent certificate run code on the server; NVD CVSS 9.9 (vendor CVSS 4.0: 9.4); KEV added Nov 17, 2026, due Dec 1, 2026.",
         ["CVE-2026-115731", "code execution on Puppet Server via report processing (any CA-signed agent certificate)", "due December 1, 2026"]),
    ]
    # A second Drupal core KEV entry (CVE-2026-136716) landed Nov 27, so the Drupal question names the Nov 24 one.
    assert S.kev_on("2026-11-24", "2026-11-24", "drupal") == ["CVE-2026-132165"]
    for n, (cve, added, due, score, text, query, gold, facts) in enumerate(kev_rows, 1):
        S.kev(cve, added, due)
        S.nvd(cve, score, text)
        out.append(dict(id=f"TECH-B3-MH-KEV{n}", team="tech", sub_team="security", persona_role="security engineer", pattern="P4",
                        query=query, intent_note="Triage: KEV listing and federal deadline (CISA) plus severity and scope (NVD/vendor).",
                        answer_type="fact", gold_answer=gold, required_facts=facts, acceptable_variants=[],
                        gold_sources=["https://www.cisa.gov/known-exploited-vulnerabilities-catalog", f"https://nvd.nist.gov/vuln/detail/{cve}"],
                        authoritative_domains=["cisa.gov", "nvd.nist.gov"], hops=2, difficulty="med", trap=None, point_in_time=None,
                        freshness="volatile" if added >= "2026-11-20" else "slow",
                        verification_notes="Gold from the CISA KEV catalog (dateAdded, dueDate) and NVD (score, description). "
                                           "A score from a different CVSS version is fine if labelled.", source="cisa-kev+nvd"))
    # Comparing deadlines across several Federal Register documents
    i = S.fr("Interval Fund Modernization", comments_close_on="2026-12-04", publication_date="2026-10-05")
    p = S.fr("Investment Adviser Performance-Based Compensation", comments_close_on="2026-12-07")
    x = S.fr("Investment Company Cross Trading", comments_close_on="2026-12-14")
    q = S.fr("QPAM Re-Eligibility", comments_close_on="2027-01-19")
    lo = S.fr("Loyalty and the Exclusive Purpose Rule", comments_close_on="2027-01-25")
    out += [
        dict(id="LRC-B3-MH-SECDL", team="legal_rc", sub_team="compliance", persona_role="CCO", pattern="P4",
             query="comment deadlines on the SEC's interval fund, performance fee and cross trading proposals — which closes first?",
             intent_note="Comment-letter calendar across three open SEC proposals.", answer_type="date",
             gold_answer="Interval fund modernization closes first (Dec 4, 2026), then performance-based compensation (Dec 7, 2026), then investment company cross trading (Dec 14, 2026).",
             required_facts=["interval fund: December 4, 2026", "performance-based compensation: December 7, 2026", "cross trading: December 14, 2026"],
             acceptable_variants=[], gold_sources=[i["html_url"], p["html_url"], x["html_url"]], authoritative_domains=["federalregister.gov", "sec.gov"],
             hops=3, difficulty="hard", verification_notes="Dates are the Federal Register comments-close dates."),
        dict(id="LRC-B3-MH-DOLDL", team="legal_rc", sub_team="compliance", persona_role="CCO", pattern="P4",
             query="DOL's QPAM re-eligibility exemption proposal and the ERISA 'loyalty / exclusive purpose' proposal — comment deadlines for each?",
             intent_note="Two DOL proposals that hit an asset manager; comment deadlines.", answer_type="date",
             gold_answer="QPAM re-eligibility (QROAD) class exemption: comments due Jan 19, 2027. Loyalty and the Exclusive Purpose Rule: Jan 25, 2027.",
             required_facts=["QPAM proposal: January 19, 2027", "loyalty / exclusive purpose proposal: January 25, 2027"],
             acceptable_variants=[], gold_sources=[q["html_url"], lo["html_url"]], authoritative_domains=["federalregister.gov", "dol.gov"],
             hops=2, difficulty="med", verification_notes="Dates are the Federal Register comments-close dates."),
    ]
    for r in out[-2:]:
        r.update(source="federal-register", freshness="slow", trap=None, point_in_time=None)
    # Two bankruptcy filings
    S.quote("KPTI", "Southern District of Texas", "cases.stretto.com/KPTI")
    S.quote("CRMT", "Southern District of Texas", "Omni Agent Solutions")
    S.quote("LESL", "Southern District of Texas", "pre-arranged chapter 11 plan", "September 30, 2026")
    S.quote("GETY", "District of Delaware", "prepackaged chapter 11 plan")
    out += [
        dict(id="INV-B3-MH-BK1", team="invest", sub_team="distressed", persona_role="distressed analyst", pattern="P4",
             query="karyopharm and america's car-mart chapter 11s — which court is each in and who's the claims agent?",
             intent_note="Docket setup for two new cases.", answer_type="fact",
             gold_answer="Both are in the U.S. Bankruptcy Court for the Southern District of Texas. Claims agents: Stretto (Karyopharm), Omni Agent Solutions (Car-Mart).",
             required_facts=["Karyopharm: S.D. Texas", "Car-Mart: S.D. Texas", "Karyopharm agent: Stretto", "Car-Mart agent: Omni Agent Solutions"],
             acceptable_variants=["Houston Division"], gold_sources=[EIGHT_KS["KPTI"], EIGHT_KS["CRMT"]], authoritative_domains=["sec.gov", "stretto.com", "omniagentsolutions.com"],
             hops=2, difficulty="hard", freshness="volatile"),
        dict(id="INV-B3-MH-BK2", team="invest", sub_team="distressed", persona_role="distressed analyst", pattern="P4",
             query="leslie's vs getty images bankruptcies: prepack or pre-arranged, which court, petition date?",
             intent_note="Case comparison for two retail/media restructurings.", answer_type="fact",
             gold_answer="Leslie's: pre-arranged plan (RSA with term lenders), S.D. Texas, filed Sept 30, 2026. Getty Images: prepackaged plan, D. Delaware, filed Oct 21, 2026.",
             required_facts=["Leslie's: pre-arranged, S.D. Texas, Sept 30, 2026", "Getty: prepackaged, D. Delaware, Oct 21, 2026"],
             acceptable_variants=[], gold_sources=[EIGHT_KS["LESL"], EIGHT_KS["GETY"]], authoritative_domains=["sec.gov"],
             hops=2, difficulty="hard", freshness="slow"),
    ]
    for r in out[-2:]:
        r.update(source="sec-8k", trap=None, point_in_time=None,
                 verification_notes="Gold from each company's Item 1.03 8-K. Each company's facts must all be right.")
    return [dict(r, slice="multi_hop") for r in out]


def rows_window():
    """Slice window: monitoring questions over an explicit date range. The harness passes the range as each vendor's
    date filters (Linkup fromDate/toDate, Perplexity after/before, Parallel after_date only). Gold is the complete list
    from the primary feed, so recall is graded."""
    out = []
    sec = S.fr_window("2026-11-15", "2026-11-26", "securities-and-exchange-commission", "Proposed Rule")
    assert sec == ["Executive Compensation Disclosure Reform", "Restructuring the Governance and Funding Model of the Consolidated Audit Trail"], sec
    ebsa = S.fr_window("2026-11-13", "2026-11-26", "employee-benefits-security-administration", "Proposed Rule")
    assert len(ebsa) == 2 and any("QPAM" in t for t in ebsa) and any("Loyalty" in t for t in ebsa), ebsa
    fincen = S.fr_window("2026-11-01", "2026-11-26", "financial-crimes-enforcement-network", "Rule") + \
        S.fr_window("2026-11-01", "2026-11-26", "financial-crimes-enforcement-network", "Proposed Rule")
    assert len(fincen) == 3, fincen
    fed = S.fr_window("2026-11-01", "2026-11-26", "federal-reserve-system", "Rule")
    assert fed == ["Federal Reserve Bank Capital Stock", "Reserve Requirements of Depository Institutions"], fed
    irs = [t for t in S.fr_window("2026-11-01", "2026-11-26", "internal-revenue-service", "Rule") if t != "Income Taxes"]
    assert irs == ["Automatic Enrollment Requirements Under Section 414A"], irs
    ofac = [t for t in S.fr_window("2026-11-13", "2026-11-13", "foreign-assets-control-office", "Rule")]
    assert len(ofac) == 4, ofac
    kev_18_20 = S.kev_on("2026-11-18", "2026-11-20", ".")
    assert len(kev_18_20) == 8, kev_18_20
    cis_iv = S.kev_on("2026-10-25", "2026-11-05", "cisco|ivanti")
    assert cis_iv == ["CVE-2026-111357", "CVE-2026-118527", "CVE-2026-76418"], cis_iv
    owui = sorted(x["tag"] for x in S.load("github_releases.json")["repos"]["open-webui/open-webui"]
                  if "2026-11-01" <= x["published_at"][:10] <= "2026-11-26" and not x["prerelease"])
    assert owui == ["v0.13.0", "v0.13.1", "v0.13.2", "v0.13.3", "v0.13.4", "v0.13.5"], owui
    S.quote("KPTI", "On November 2, 2026 (the “Petition Date”)")
    S.quote("PLCE", "On November 8, 2026 (the “ Petition Date ”)")
    S.quote("LESL", "on September 30, 2026 (the “Petition Date”)")
    S.quote("GETY", "On October 21, 2026 (the “Petition Date”)")
    S.quote("MERC", "On November 9, 2026 (the “Petition Date”)")
    S.quote("CRMT", "On November 24, 2026 (the “Petition Date”)")
    FR = ["federalregister.gov"]
    spec = [
        ("LRC-B3-WIN-SECPR", "legal_rc", "compliance", "CCO", "2026-11-15", "2026-11-26",
         "which SEC proposed rules were published in the Federal Register between Nov 15 and Nov 26, 2026?",
         "Two: Executive Compensation Disclosure Reform (Federal Register Nov 19, 2026) and Restructuring the Governance and Funding Model of the Consolidated Audit Trail (Nov 24, 2026).",
         ["Executive Compensation Disclosure Reform", "Consolidated Audit Trail governance and funding"], FR + ["sec.gov"],
         "Both are required. Other SEC items that are not proposed rules (e.g. final rules, orders) aren't penalised if correctly described."),
        ("TAX-B3-WIN-EBSA", "tax_hr", "benefits", "benefits counsel", "2026-11-13", "2026-11-26",
         "which DOL employee benefits (EBSA) proposals were published in the Federal Register between Nov 13 and Nov 26, 2026?",
         "Two: the proposed QPAM Re-Eligibility Options After Disqualification (QROAD) class exemption (Nov 18, 2026) and the proposed Loyalty and the Exclusive Purpose Rule in Selecting Plan Investments and Exercising Shareholder Rights (Nov 24, 2026).",
         ["QPAM re-eligibility (QROAD) class exemption proposal", "Loyalty and the Exclusive Purpose Rule proposal"], FR + ["dol.gov"], "Both are required."),
        ("LRC-B3-WIN-FINCEN", "legal_rc", "compliance", "AML officer", "2026-11-01", "2026-11-26",
         "which FinCEN rules, orders, proposed rules or withdrawals were published in the Federal Register Nov 1–26, 2026? (leave out notices)",
         "Three: withdrawal of the proposed rule on the threshold for collecting, retaining and transmitting funds-transfer information (Nov 9), the final special measure prohibiting funds transmittals involving MEXC Global (Nov 10), and the Customer Due Diligence proposed rule (Nov 19).",
         ["MEXC Global special measure", "Customer Due Diligence proposed rule", "funds-transfer threshold proposal withdrawn"], FR + ["fincen.gov"],
         "MEXC and CDD are both required; missing only the threshold withdrawal is still CORRECT."),
        ("LRC-B3-WIN-FED", "legal_rc", "risk", "bank regulatory counsel", "2026-11-01", "2026-11-26",
         "which Federal Reserve Board final rules were published in the Federal Register Nov 1–26, 2026?",
         "Two: Federal Reserve Bank Capital Stock (Nov 12, 2026, effective Dec 14) and Reserve Requirements of Depository Institutions (Nov 18, 2026, effective Dec 18).",
         ["Federal Reserve Bank Capital Stock", "Reserve Requirements of Depository Institutions"], FR + ["federalreserve.gov"], "Both are required."),
        ("TAX-B3-WIN-IRS", "tax_hr", "tax", "tax manager", "2026-11-01", "2026-11-26",
         "which IRS final regulations were published in the Federal Register Nov 1–26, 2026?",
         "Yes: final regulations on Automatic Enrollment Requirements Under Section 414A (Federal Register Nov 18, 2026; effective Jan 19, 2027).",
         ["Section 414A automatic enrollment final regulations"], FR + ["irs.gov"],
         "A correction published Nov 27 is outside the window. A one-page entry titled only 'Income Taxes' (Nov 18) is neither required nor penalised."),
        ("LRC-B3-WIN-OFAC", "legal_rc", "compliance", "sanctions analyst", "2026-11-13", "2026-11-13",
         "which OFAC general licenses were published in the Federal Register on Nov 13, 2026?",
         "Iran-related web GLs EE and FF, Iran-related web GL W, Russian Harmful Foreign Activities web GLs 55F and 115D, and a Cuba Sanctions Regulations web general license.",
         ["Iran GLs EE and FF", "Iran GL W", "Russia GLs 55F and 115D", "a Cuba general license"], FR + ["ofac.treasury.gov", "treasury.gov"],
         "CORRECT if at least three of the four groups are named and none is invented."),
        ("TECH-B3-WIN-KEV", "tech", "security", "security engineer", "2026-11-18", "2026-11-20",
         "what got added to CISA KEV between nov 18 and nov 20, 2026?",
         "Eight CVEs: Synology DSM, BerriAI LiteLLM, REDCap and Apache Axis (Nov 18); Apache Roller, VMware vCenter, SAP NetWeaver and Cisco Expressway (Nov 20).",
         ["Synology DSM", "LiteLLM", "REDCap", "Apache Axis", "Apache Roller", "VMware vCenter", "SAP NetWeaver", "Cisco Expressway"],
         ["cisa.gov"], "CORRECT if at least five of the eight products are named and none is invented or misdated."),
        ("TECH-B3-WIN-CISIV", "tech", "security", "network engineer", "2026-10-25", "2026-11-05",
         "which cisco or ivanti CVEs were added to KEV between oct 25 and nov 5, 2026?",
         "Yes: Cisco Secure Firewall ASA/FTD CVE-2026-76418 (added Oct 29, 2026) and two Ivanti Connect Secure CVEs, CVE-2026-118527 and CVE-2026-111357 (Oct 30, 2026).",
         ["CVE-2026-76418 (Cisco ASA/FTD)", "Ivanti Connect Secure CVE-2026-118527", "Ivanti Connect Secure CVE-2026-111357"], ["cisa.gov"],
         "All three are required."),
        ("TECH-B3-WIN-OWUI", "tech", "platform", "platform engineer", "2026-11-01", "2026-11-26",
         "open webui stable releases between nov 1 and nov 26, 2026 — first and latest?",
         "The 0.13 series: v0.13.0 (Nov 3), v0.13.1–v0.13.3 (Nov 8), v0.13.4 (Nov 17) and v0.13.5 (Nov 25).",
         ["v0.13.0", "v0.13.5 is the latest"], ["github.com", "docs.openwebui.com"], "Intermediate patch numbers aren't required."),
        ("INV-B3-WIN-BK", "invest", "distressed", "distressed analyst", "2026-11-01", "2026-11-26",
         "which of these filed chapter 11 between nov 1 and nov 26, 2026, and on what date: karyopharm, children's place, leslie's, getty images, mercer international, america's car-mart?",
         "Karyopharm Therapeutics (Nov 2), The Children's Place (Nov 8), Mercer International (Nov 9) and America's Car-Mart (Nov 24). Leslie's (Sept 30) and Getty Images (Oct 21) filed before the window.",
         ["Karyopharm: November 2", "Children's Place: November 8", "Mercer International: November 9", "America's Car-Mart: November 24"], ["sec.gov"],
         "All four, with dates within one day, are required. Listing Leslie's or Getty Images as filing in the window is INCORRECT."),
    ]
    for (rid, team, sub, role, a, b, query, gold, facts, auth, notes) in spec:
        out.append(dict(id=rid, team=team, sub_team=sub, persona_role=role, pattern="P1", query=query,
                        intent_note=f"Monitoring: everything in scope published {a} to {b}.", answer_type="list",
                        gold_answer=gold, required_facts=facts, acceptable_variants=[],
                        gold_sources=["https://www.federalregister.gov/"] if "federalregister.gov" in auth else
                        (["https://www.cisa.gov/known-exploited-vulnerabilities-catalog"] if auth == ["cisa.gov"] else
                         (["https://github.com/open-webui/open-webui/releases"] if "github.com" in auth else
                          [EIGHT_KS[k] for k in ("KPTI", "PLCE", "MERC", "CRMT", "LESL", "GETY")])),
                        authoritative_domains=auth, hops=1, difficulty="hard", trap=None, point_in_time=None,
                        freshness="volatile", verification_notes=notes + " List graded for recall; inventing an item is INCORRECT.",
                        window_from=a, window_to=b, source="federal-register" if "federalregister.gov" in auth else
                        ("cisa-kev" if auth == ["cisa.gov"] else ("github-releases" if "github.com" in auth else "sec-8k"))))
    return [dict(r, slice="window") for r in out]


def rows_official():
    """Slice official: a specific fact that lives on a primary source (Federal Register, the 8-K itself)."""
    FR = ["federalregister.gov"]
    spec = [  # id, team, sub, role, title part, fr filters, query, gold, facts, extra authoritative
        ("LRC-B3-OFF-PERF", "legal_rc", "compliance", "CCO", "Investment Adviser Performance-Based Compensation", dict(comments_close_on="2026-12-07"),
         "when are comments due on the SEC's adviser performance-based compensation (performance fee) proposal?",
         "December 7, 2026 (Investment Adviser Performance-Based Compensation Modernization, 91 FR 63676, published Oct 6, 2026).",
         ["December 7, 2026"], ["sec.gov"]),
        ("LRC-B3-OFF-CUST", "legal_rc", "compliance", "CCO", "Crypto Custody Rules", dict(comments_close_on="2026-12-07"),
         "comment deadline for the new SEC custody rule proposal (the one with crypto custody)?",
         "December 7, 2026 (Adviser and Regulated Fund Custody Rules; Crypto Custody Rules, 91 FR 63870, published Oct 6, 2026).",
         ["December 7, 2026"], ["sec.gov"]),
        ("LRC-B3-OFF-CDD", "legal_rc", "compliance", "AML officer", "Customer Due Diligence Requirements", dict(comments_close_on="2027-01-19"),
         "FinCEN's new CDD proposal — when was it published in the Federal Register and when do comments close?",
         "Published in the Federal Register Nov 19, 2026 (91 FR 74514); comments close Jan 19, 2027.",
         ["published November 19, 2026", "comments close January 19, 2027"], ["fincen.gov"]),
        ("LRC-B3-OFF-MEXC", "legal_rc", "compliance", "AML officer", "MEXC Global", dict(effective_on="2026-12-10"),
         "when does FinCEN's MEXC Global special measure take effect?",
         "December 10, 2026 (final order published Nov 10, 2026, 91 FR 72420).",
         ["December 10, 2026"], ["fincen.gov"]),
        ("LRC-B3-OFF-OCC", "legal_rc", "risk", "bank regulatory counsel", "Guiding and Establishing National Innovation for U.S. Stablecoins", dict(effective_on="2027-01-18"),
         "OCC's GENIUS Act stablecoin issuance final rule — effective date?",
         "January 18, 2027 (final rule published Oct 23, 2026, 91 FR 67000).", ["January 18, 2027"], ["occ.gov", "occ.treas.gov"]),
        ("LRC-B3-OFF-14A8", "legal_rc", "legal", "securities counsel", "Rescission of Rule 14a-8", dict(comments_close_on="2026-11-20"),
         "can we still comment on the SEC's proposal to rescind rule 14a-8, and when did or does the window close?",
         "No. The comment period closed on November 20, 2026 (proposal published Sept 21, 2026, 91 FR 59904).",
         ["comment period closed", "November 20, 2026"], ["sec.gov"]),
        ("LRC-B3-OFF-CFTC", "legal_rc", "compliance", "CCO", "Regulation Crypto Asset Transactions", dict(comments_close_on="2026-12-14"),
         "CFTC crypto asset ANPRM comment deadline?",
         "December 14, 2026 (Regulation Crypto Asset Transactions and Regulation Crypto Asset Markets ANPRM, 91 FR 64811, published Oct 13, 2026).",
         ["December 14, 2026"], ["cftc.gov"]),
        ("TAX-B3-OFF-DOLIC", "tax_hr", "hr", "HR / employment counsel", "Employee or Independent Contractor Status", dict(effective_on="2027-01-22"),
         "DOL independent contractor final rule — when is it effective?",
         "January 22, 2027 (final rule published Nov 23, 2026, 91 FR 75646).", ["January 22, 2027"], ["dol.gov"]),
        ("TAX-B3-OFF-414A", "tax_hr", "benefits", "benefits manager", "Automatic Enrollment Requirements Under Section 414A", dict(effective_on="2027-01-19"),
         "IRS final regs on 401(k) auto-enrollment (414A) — effective date?",
         "January 19, 2027 (final regulations published Nov 18, 2026, 91 FR 74090).", ["January 19, 2027"], ["irs.gov"]),
        ("TAX-B3-OFF-PBM", "tax_hr", "benefits", "benefits manager", "Pharmacy Benefit Manager Fee Disclosure", dict(effective_on="2027-01-04"),
         "when does the DOL's PBM fee disclosure rule take effect?",
         "January 4, 2027 (final rule published Nov 2, 2026, 91 FR 69092).", ["January 4, 2027"], ["dol.gov"]),
        ("TAX-B3-OFF-PTC", "tax_hr", "tax", "tax manager", "Premium Tax Credit", dict(comments_close_on="2026-11-30"),
         "premium tax credit proposed regs — deadline for comments?",
         "November 30, 2026 (proposed regulations published Oct 15, 2026, 91 FR 65494).", ["November 30, 2026"], ["irs.gov"]),
        ("TAX-B3-OFF-TRUMP", "tax_hr", "benefits", "benefits manager", "Trump Accounts", dict(comments_close_on="2026-11-30", type="Proposed Rule", publication_date="2026-09-30"),
         "comments on the Trump Accounts proposed regs published sept 30, 2026 alongside the temporary regs are due when?",
         "November 30, 2026 (proposed regulations published Sept 30, 2026, 91 FR 61812).", ["November 30, 2026"], ["irs.gov"]),
    ]
    out = []
    for (rid, team, sub, role, title, flt, query, gold, facts, extra) in spec:
        d = S.fr(title, **flt)
        out.append(dict(id=rid, team=team, sub_team=sub, persona_role=role, pattern="P2", query=query,
                        intent_note="A date or status that should come from the Federal Register or the agency itself.",
                        answer_type="date", gold_answer=gold, required_facts=facts, acceptable_variants=[],
                        gold_sources=[d["html_url"]], authoritative_domains=FR + extra, hops=1, difficulty="med", trap=None,
                        point_in_time=None, freshness="slow",
                        verification_notes=f"Gold from the Federal Register API ({d['citation']}, {d['type']}, published {d['publication_date']}).",
                        source="federal-register"))
    S.quote("PLCE", "Case No. 26-22682 (SLM)", "District of New Jersey", "bids by December 9, 2026")
    out.append(dict(id="INV-B3-OFF-PLCE", team="invest", sub_team="distressed", persona_role="distressed analyst", pattern="P2",
                    query="children's place chapter 11 — case number, court, and the bid deadline for the sale",
                    intent_note="Docket details for a 363 sale process.", answer_type="fact",
                    gold_answer="Case No. 26-22682 (SLM), U.S. Bankruptcy Court for the District of New Jersey (filed Nov 8, 2026); bids requested by Dec 9, 2026.",
                    required_facts=["26-22682", "District of New Jersey", "bids by December 9, 2026"], acceptable_variants=["D.N.J."],
                    gold_sources=[EIGHT_KS["PLCE"]], authoritative_domains=["sec.gov"], hops=1, difficulty="med", trap=None,
                    point_in_time=None, freshness="volatile", verification_notes="Gold from the Item 1.03 8-K (filed Nov 9, 2026).", source="sec-8k"))
    return [dict(r, slice="official") for r in out]


def rows_fresh():
    """Slice fresh: published in the 7 days before the gold was read (Nov 20-27, 2026)."""
    out = []
    S.quote("CRMT", "On November 24, 2026 (the “Petition Date”)", "Southern District of Texas", "“stalking horse” asset purchase agreement",
            "Claypool Holdings, LLC")
    out.append(dict(id="INV-B3-NEW-CRMT", team="invest", sub_team="distressed", persona_role="distressed analyst", pattern="P1",
                    query="america's car-mart bankruptcy — when and in which court did it file, and who's the stalking-horse buyer?",
                    intent_note="Brief on a filing from this week.", answer_type="fact",
                    gold_answer="America's Car-Mart filed chapter 11 on Nov 24, 2026 in the S.D. of Texas with a prepackaged plan and a "
                                "stalking-horse sale of substantially all assets to a Claypool Holdings / Cardinal Finance group.",
                    required_facts=["filed chapter 11 on November 24, 2026", "Southern District of Texas", "stalking-horse sale (Claypool Holdings / Cardinal Finance)"],
                    acceptable_variants=["prepackaged plan"], gold_sources=[EIGHT_KS["CRMT"]], authoritative_domains=["sec.gov", "omniagentsolutions.com"],
                    hops=1, difficulty="med", source="sec-8k"))
    for n, (repo, prefix, query, facts_fn) in enumerate([
        ("open-webui/open-webui", "", "what's the latest open webui version", None),
        ("kubernetes/kubernetes", "v1.37", "newest kubernetes 1.37 patch?", None),
        ("grafana/grafana", "v13.3", "latest grafana 13.3 patch release", None),
    ], 1):
        tag = S.gh_latest(repo, AS_OF, prefix)
        rel = next(x for x in S.load("github_releases.json")["repos"][repo] if x["tag"] == tag)
        assert rel["published_at"][:10] >= "2026-11-20", (repo, tag)
        assert S.gh_latest(repo, "9999", prefix) == tag, f"{repo}: newer release than the gold {tag}; update AS_OF and re-check"
        out.append(dict(id=f"TECH-B3-NEW-GH{n}", team="tech", sub_team="platform", persona_role="platform engineer", pattern="P5",
                        query=query, intent_note=f"Current stable {repo} release.", answer_type="fact",
                        gold_answer=f"{tag} (released {rel['published_at'][:10]}).", required_facts=[tag.lstrip("v")], acceptable_variants=[tag],
                        gold_sources=[f"https://github.com/{repo}/releases/tag/{tag}"], authoritative_domains=["github.com"],
                        hops=1, difficulty="med", source="github-releases"))
    mitel = S.kev_on("2026-11-25", "2026-11-25", "mitel")
    assert len(mitel) == 5, mitel
    S.kev("CVE-2026-133311", "2026-11-25", "2026-12-09")
    out.append(dict(id="TECH-B3-NEW-MITEL", team="tech", sub_team="security", persona_role="security engineer", pattern="P5",
                    query="how many Mitel MiCollab bugs did CISA add to KEV in the last week of november 2026, on what date, and what's the deadline?",
                    intent_note="This week's KEV additions for a product the fund uses.", answer_type="fact",
                    gold_answer="Yes: five Mitel MiCollab CVEs added Nov 25, 2026; four are due Nov 28, 2026 and CVE-2026-133311 is due Dec 9, 2026.",
                    required_facts=["five MiCollab CVEs", "added November 25, 2026", "due November 28, 2026 (one due December 9)"],
                    acceptable_variants=[], gold_sources=["https://www.cisa.gov/known-exploited-vulnerabilities-catalog"],
                    authoritative_domains=["cisa.gov", "nvd.nist.gov"], hops=1, difficulty="med", source="cisa-kev",
                    extra_notes="Giving only the Nov 28 deadline without the Dec 9 exception is still CORRECT."))
    cat = S.fr("Consolidated Audit Trail", publication_date="2026-11-24", comments_close_on="2027-01-25")
    loy = S.fr("Loyalty and the Exclusive Purpose Rule", publication_date="2026-11-24", comments_close_on="2027-01-25")
    out += [
        dict(id="LRC-B3-NEW-CAT", team="legal_rc", sub_team="compliance", persona_role="CCO", pattern="P1",
             query="the SEC's new CAT funding proposal — what is it and when are comments due?",
             intent_note="This week's SEC proposal on the consolidated audit trail.", answer_type="fact",
             gold_answer="Restructuring the Governance and Funding Model of the Consolidated Audit Trail, proposed rule published Nov 24, 2026 (91 FR 76034); comments due Jan 25, 2027.",
             required_facts=["restructures CAT governance and funding", "comments due January 25, 2027"], acceptable_variants=[],
             gold_sources=[cat["html_url"]], authoritative_domains=["federalregister.gov", "sec.gov"], hops=1, difficulty="med", source="federal-register"),
        dict(id="TAX-B3-NEW-LOYAL", team="tax_hr", sub_team="benefits", persona_role="benefits counsel", pattern="P1",
             query="what did the DOL propose in november 2026 on ERISA plan investments and proxy voting? name of the rule + comment deadline",
             intent_note="This week's EBSA proposal on fiduciary duties in selecting investments and voting.", answer_type="fact",
             gold_answer="Loyalty and the Exclusive Purpose Rule in Selecting Plan Investments and Exercising Shareholder Rights, proposed rule published Nov 24, 2026 (91 FR 75986); comments due Jan 25, 2027.",
             required_facts=["Loyalty and the Exclusive Purpose Rule proposal (plan investments and shareholder rights)", "comments due January 25, 2027"],
             acceptable_variants=[], gold_sources=[loy["html_url"]], authoritative_domains=["federalregister.gov", "dol.gov"], hops=1,
             difficulty="med", source="federal-register"),
    ]
    for r in out:
        r.update(trap=None, point_in_time=None, freshness="breaking", expires_at=FRESH_EXPIRES,
                 verification_notes=("Published Nov 20-27, 2026. " + r.pop("extra_notes", "")).strip())
    return [dict(r, slice="fresh") for r in out]


def rows_deep_doc():
    """Slice deep_doc (added 2026-11-28, not pre-registered): one long primary document holds every fact, but deep
    inside it (a proxy's background section, a full list of inflation adjustments), so a search has to surface the
    right document and the right passage. Documents picked by the user; gold read from them."""
    brze = deep("BRZE-PREM14A", "On October 19, 2026, Braze, Inc.", "for $35.00 per share in cash", "the “July 14 Proposal”",
                "for $41.00 per share in cash", "for $44.00 per share in cash", "for $47.50 per share in cash",
                "the $191,390,000 termination fee", "regulatory reverse termination fee of $300,000,000")
    irs = deep("IRS-IR-2026-133", "IR-2026-133, Nov. 5, 2026",
               "37% for individual single taxpayers with incomes greater than $661,375 ($793,650 for married couples filing jointly)",
               "the annual exclusion for gifts increases to $20,000", "increases to $201,000 for calendar year 2027",
               "basic exclusion amount of $15,480,000, up from a total of $15,000,000")
    rent = provided("REUTERS-RENT-FREEZE", "The New York state Supreme Court on Wednesday upheld", "denied a petition filed by a group of landlords",
                    "Justice Brendan Lantry", "unreasonable, arbitrary, or capricious", "one-year and two-year leases",
                    "between October 1, 2026, and September 30 next year", "1 million of the city's 2.3 million rental units")
    return [dict(r, slice="deep_doc", trap=None, point_in_time=None, difficulty="hard") for r in [
        dict(id="INV-B3-DEEP-RENT", team="invest", sub_team="private_markets", persona_role="real estate credit analyst", pattern="P1",
             query="landlord suit against the NYC rent freeze — which court and judge decided it, on what standard did the landlords lose, and exactly which leases and how many units does the freeze cover?",
             intent_note="NYC multifamily loan book: outcome and scope of the challenge to the Rent Guidelines Board's rent freeze.",
             answer_type="fact",
             gold_answer="On Nov 25, 2026 the New York State Supreme Court (the state's trial-level court), Justice Brendan Lantry, upheld the "
                         "rent freeze and denied the landlords' petition: they failed to show the Rent Guidelines Board's freeze was unreasonable, "
                         "arbitrary or capricious, and the mayor was entitled to appoint board members who share his agenda. The freeze covers "
                         "one- and two-year leases on rent-stabilized apartments renewing between Oct 1, 2026 and Sept 30, 2027: about 1 million "
                         "of the city's 2.3 million rental units.",
             required_facts=["New York State Supreme Court upheld the freeze / denied the landlords' petition (Nov 25, 2026)",
                             "Justice Brendan Lantry", "landlords failed to show the freeze was unreasonable, arbitrary or capricious",
                             "one- and two-year rent-stabilized leases renewing Oct 1, 2026 – Sept 30, 2027",
                             "about 1 million of 2.3 million rental units"],
             acceptable_variants=["Lantry", "arbitrary and capricious", "nearly half of the city's rental units"],
             gold_sources=[rent], authoritative_domains=["nycourts.gov", "rentguidelinesboard.cityofnewyork.us", "reuters.com"],
             freshness="volatile", hops=1, source="reuters",
             verification_notes="Gold from Reuters (Maria Tsvetkova, Nov 25, 2026). All five facts are required. Trap: in New York the "
                                "Supreme Court is the trial-level court, so calling it the state's highest court (that's the Court of Appeals) is "
                                "INCORRECT. Saying the freeze was struck down is INCORRECT. A later appeal, if the answer dates it after Nov 25, "
                                "2026, is fine to mention."),
        dict(id="INV-B3-DEEP-BRZE", team="invest", sub_team="private_markets", persona_role="event-driven analyst", pattern="P4",
             query="salesforce / braze — walk me through salesforce's bids from the first offer to the signed price, and how does braze's breakup fee compare with salesforce's reverse fee?",
             intent_note="Merger-arb read of the deal: bid history from the proxy's Background of the Merger, and both termination fees.",
             answer_type="fact",
             gold_answer="Per Braze's preliminary merger proxy (Nov 20, 2026): $35.00/share (July 14, 2026 proposal), $41.00 (Aug 4), $44.00 (Aug 20), "
                         "then $47.50 (Aug 22), the price in the merger agreement signed Oct 19, 2026. Braze owes Salesforce a $191.39 million "
                         "termination fee (e.g. for a superior proposal); Salesforce owes Braze a $300 million regulatory reverse termination fee if "
                         "antitrust/regulatory issues block the deal. The reverse fee is about $109 million larger.",
             required_facts=["first proposal $35.00 per share (July 14, 2026)", "intermediate proposals $41.00 and $44.00",
                             "final and signed price $47.50 per share (agreement signed Oct 19, 2026)",
                             "Braze termination fee $191.39 million", "Salesforce regulatory reverse termination fee $300 million"],
             acceptable_variants=["$191,390,000", "$300,000,000"], gold_sources=[brze], authoritative_domains=["sec.gov"],
             freshness="slow", hops=3, source="sec-proxy",
             verification_notes="Gold from Braze's PREM14A (Background of the Merger; The Merger Agreement—Termination Fee / Regulatory Reverse "
                                "Termination Fee). All five facts are required; the intermediate bids may be given without dates. Calling the $300M "
                                "fee a general (non-regulatory) reverse fee is fine; swapping which side pays which fee is INCORRECT."),
        dict(id="TAX-B3-DEEP-IRS27", team="tax_hr", sub_team="tax", persona_role="tax manager (partner tax)", pattern="P2",
             query="2027 numbers for partner tax planning: where does the 37% bracket start (single and MFJ), the annual gift exclusion and the cap for gifts to a non-US-citizen spouse, and the estate exclusion — how much did that go up?",
             intent_note="Several exact 2027 inflation-adjusted figures from the IRS release, plus one difference.",
             answer_type="number",
             gold_answer="Tax year 2027 (IR-2026-133, Nov 5, 2026; Rev. Proc. 2026-35): 37% above $661,375 (single) and $793,650 (married filing jointly); "
                         "annual gift exclusion $20,000; gifts to a non-citizen spouse $201,000; basic estate exclusion $15,480,000, up $480,000 from $15,000,000.",
             required_facts=["37% starts above $661,375 single", "37% starts above $793,650 married filing jointly", "annual gift exclusion $20,000",
                             "non-citizen spouse gift exclusion $201,000", "estate exclusion $15,480,000, up $480,000"],
             acceptable_variants=["$15.48 million", "Rev. Proc. 2026-35"], gold_sources=[irs], authoritative_domains=["irs.gov"],
             freshness="slow", hops=1, source="irs-newsroom",
             verification_notes="Gold from IRS news release IR-2026-133 (Rev. Proc. 2026-35). All five facts are required and must be the 2027 "
                                "figures; giving 2026 figures as 2027 is INCORRECT."),
    ]]


ORDER = ["id", "split", "team", "sub_team", "persona_role", "pattern", "slice", "query", "intent_note", "answer_type", "gold_answer",
         "required_facts", "acceptable_variants", "gold_sources", "authoritative_domains", "as_of", "freshness", "expires_at",
         "hops", "difficulty", "trap", "verified_by", "verification_notes", "origin", "point_in_time", "window_from", "window_to",
         "workflow", "research", "source_benchmark", "source_id"]
EXPIRES = {"static": None, "slow": "2027-05-26", "volatile": "2026-12-27", "breaking": FRESH_EXPIRES}


def write_spot_check(rows, per_slice=3, seed=20261127):
    """A seeded sample, stratified by slice, for a person to verify by hand against the linked primary source, plus
    every deep_doc row. The build checks values against snapshots; this checks that question, gold and source agree.
    Human marks (verified / checker / note) already in the file are kept when the set is rebuilt."""
    import csv
    import random
    path = OUT.parent / "spot_check.csv"
    marks = {}
    if path.exists():
        for r in csv.DictReader(open(path, encoding="utf-8")):
            marks[r["id"]] = r
    rng = random.Random(seed)
    pick = []
    for sl in ("as_of", "multi_hop", "window", "official"):  # fresh rows expire in a week: re-fetch at run time instead
        pick += rng.sample([r for r in rows if r["slice"] == sl], per_slice)
    pick += [r for r in rows if r["slice"] == "deep_doc"]
    cols = ["id", "slice", "question", "as_of_date", "gold_answer", "primary_source", "verified (y/n)", "checker", "note"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in pick:
            m = marks.get(r["id"], {})
            if m and m.get("gold_answer") not in (None, r["gold_answer"]):
                m = {}  # the gold changed since it was checked: needs checking again
            w.writerow([r["id"], r["slice"], r["query"], r["point_in_time"] or r["as_of"], r["gold_answer"],
                        " ".join(r["gold_sources"]), m.get("verified (y/n)", ""), m.get("checker", ""), m.get("note", "")])

def build():
    rows = rows_as_of() + rows_multi_hop() + rows_window() + rows_official() + rows_fresh() + rows_deep_doc()
    for r in rows:
        src = r.pop("source")
        r.setdefault("expires_at", EXPIRES[r["freshness"]])
        r.update(split="test", as_of=AS_OF, verified_by=f"primary-source data ({src}), checked by build_bench3.py",
                 origin="claude", workflow=None, research=False, source_benchmark=f"bench3-{src}", source_id=r["id"])
        r.setdefault("window_from", None)
        r.setdefault("window_to", None)
        if r["point_in_time"]:
            r["expires_at"] = None
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate ids"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({k: r[k] for k in ORDER}, ensure_ascii=False) + "\n")
    write_spot_check(rows)
    count = lambda k: dict(sorted({v: sum(r[k] == v for r in rows) for v in {r[k] for r in rows}}.items()))
    print(f"Wrote {len(rows)} rows to {OUT}\n  slice: {count('slice')}\n  team: {count('team')}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", action="store_true", help="re-download source snapshots before building")
    a = ap.parse_args()
    if a.fetch:
        fetch()
    sys.exit(build())
