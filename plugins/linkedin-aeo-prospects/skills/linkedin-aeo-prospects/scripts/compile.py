#!/usr/bin/env python3
"""Merge the closeness shortlist with AEO-fit judgements into one ranked CSV.

Usage:
  python3 -I compile.py --shortlist <dir>/shortlist.csv --scores <dir>/aeo_scores.json --out <dir>/aeo_prospects.csv

aeo_scores.json is a list of objects written during the skill run, one per shortlisted person:
  {"id": "<linkedin slug from shortlist.csv>", "aeo_fit": 1-5, "angle": "client|partner", "company_website": "...",
   "company_summary": "...", "why_aeo": "...", "opener": "...",
   "competitors": "A, B, C", "ai_visibility": "...", "signals": "..."}   # last three only after the deep dive
"""
import argparse
import csv
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shortlist", required=True)
    ap.add_argument("--scores", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    people = {r["id"]: r for r in csv.DictReader(open(a.shortlist, encoding="utf-8"))}
    scores = json.load(open(a.scores, encoding="utf-8"))
    if not scores:
        sys.exit("aeo_scores.json is empty")
    missing = [s.get("id") for s in scores if s.get("id") not in people]
    if missing:
        sys.exit(f"ids in aeo_scores.json not found in shortlist: {missing[:5]}")

    rows = []
    for s in scores:
        p = people[s["id"]]
        fit = int(s.get("aeo_fit") or 0)
        closeness = float(p["closeness"])
        rows.append({
            "rank": 0,
            "name": p["name"],
            "position": p["position"],
            "company": p["company"],
            "company_website": s.get("company_website", ""),
            "aeo_fit_1to5": fit,
            "angle": s.get("angle", "client"),
            "closeness": closeness,
            # Fit matters most; closeness breaks ties and lifts warm-but-decent fits.
            "priority": round(fit * 20 + min(closeness, 80) / 2, 1),
            "why_aeo": s.get("why_aeo", ""),
            "ai_visibility": s.get("ai_visibility", ""),
            "competitors": s.get("competitors", ""),
            "signals": s.get("signals", ""),
            "closeness_why": p["closeness_why"],
            "last_message": p["last_message"],
            "opener": s.get("opener", ""),
            "linkedin_url": p["linkedin_url"],
            "email": p["email"],
            "company_summary": s.get("company_summary", ""),
        })

    rows.sort(key=lambda r: r["priority"], reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({
        "ranked": len(rows),
        "strong_fit_4_5": sum(1 for r in rows if r["aeo_fit_1to5"] >= 4),
        "partners": sum(1 for r in rows if r["angle"] == "partner"),
        "deep_dived": sum(1 for r in rows if r["ai_visibility"]),
        "not_scored": len(people) - len(rows),
        "out": a.out,
    }, indent=2))


if __name__ == "__main__":
    main()
