#!/usr/bin/env python3
"""Flatten Clay routine results into a compact table for AEO scoring.

Usage:
  python3 -I extract.py --person <run>/person_*.json [--company <run>/company_*.json ...]
                        [--deep <run>/deep_*.json ...] --out <run>/enriched.json

--deep takes results of the optional deep-dive routines (Company Competitors, Open Jobs, Headcount
Growth, ...) run with the shortlist person id as each item's id; they are attached per person under
"deep", keyed by the routine's result step name and clipped to keep the file small.

Inputs are saved outputs of `clay routines runs get <id> --wait` for the managed Enrich Person and
(optionally) Enrich Company routines. Prints a summary that includes companies still lacking a
website, which are the candidates for Enrich Company, written to <out dir>/clay_companies.jsonl.
"""
import argparse
import glob
import json
import os


def load_items(paths):
    for pattern in paths or []:
        for p in sorted(glob.glob(pattern)):
            d = json.load(open(p, encoding="utf-8"))
            for it in d.get("data") or []:
                yield it


def first_result(item):
    """A routine result is {"<Step name>": {...}}; return the inner object whatever the step is called."""
    res = item.get("result") or {}
    if isinstance(res, dict) and len(res) == 1 and isinstance(next(iter(res.values())), dict):
        return next(iter(res.values()))
    return res if isinstance(res, dict) else {}


def clip(s, n=400):
    s = " ".join(str(s or "").split())
    return s[:n] + ("…" if len(s) > n else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--person", nargs="+", required=True)
    ap.add_argument("--company", nargs="*")
    ap.add_argument("--deep", nargs="*")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    companies = {}
    for it in load_items(a.company):
        c = first_result(it)
        if it.get("status") != "complete" or not c:
            continue
        companies[it["id"]] = {
            "name": c.get("name"),
            "website": c.get("website") or c.get("domain"),
            "industry": c.get("industry"),
            "size": c.get("size") or c.get("employee_count"),
            "description": clip(c.get("description"), 500),
            "country": c.get("country"),
        }

    people, failed, need_company, no_identifier = {}, [], {}, []
    for it in load_items(a.person):
        p = first_result(it)
        if it.get("status") != "complete" or not p:
            failed.append(it.get("id"))
            continue
        cur = p.get("latest_experience") or {}
        if not cur.get("is_current", True):
            cur = {}
        domain = cur.get("company_domain")
        co_url = cur.get("url")
        co_key = co_url or domain or ""
        people[it["id"]] = {
            "current_title": cur.get("title") or p.get("title"),
            "current_company": cur.get("company") or p.get("org"),
            "company_domain": domain,
            "company_linkedin": co_url,
            "company_blurb": clip(cur.get("summary"), 400),
            "started": cur.get("start_date"),
            "headline": clip(p.get("headline"), 200),
            "about": clip(p.get("summary"), 500),
            "country": p.get("country") or p.get("location_name"),
            "languages": [(l.get("language") or l.get("name")) if isinstance(l, dict) else l
                          for l in (p.get("languages") or [])],
            "followers": p.get("num_followers"),
            "company_key": co_key,
            "company": companies.get(co_key),
            "no_current_role": not bool(cur),
        }
        if co_key and co_key not in companies and not domain:
            need_company[co_key] = {"id": co_key, "inputs": {"Company Identifier": co_key}}
        if not co_key:
            no_identifier.append(it["id"])

    deep_found = 0
    for it in load_items(a.deep):
        if it.get("id") in people and it.get("status") == "complete":
            for step, val in (it.get("result") or {}).items():
                people[it["id"]].setdefault("deep", {})[step] = clip(json.dumps(val, ensure_ascii=False), 1200)
                deep_found += 1

    out_dir = os.path.dirname(os.path.abspath(a.out))
    json.dump(people, open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(out_dir, "clay_companies.jsonl"), "w", encoding="utf-8") as fh:
        for row in need_company.values():
            fh.write(json.dumps(row) + "\n")
    print(json.dumps({
        "enriched": len(people),
        "failed": failed,
        "no_current_role": [k for k, v in people.items() if v["no_current_role"]],
        "companies_to_enrich": len(need_company),
        "no_company_identifier": no_identifier,  # check these by hand or with a web search
        "company_candidates_file": os.path.join(out_dir, "clay_companies.jsonl"),
        "deep_results_attached": deep_found,
        "out": os.path.abspath(a.out),
    }, indent=2))


if __name__ == "__main__":
    main()
