#!/usr/bin/env python3
"""Find the Clay-managed enrichment routines this skill needs, in the current workspace.

Usage:
  python3 -I find_routines.py

Pages through `clay routines list` and prints the ids and per-record credit cost of the
managed "Enrich Person" and "Enrich Company" routines as JSON. Exits non-zero if the CLI
fails or "Enrich Person" is missing.
"""
import json
import subprocess
import sys

WANTED = ("Enrich Person", "Enrich Company")


def clay(*args):
    p = subprocess.run(["clay", *args], capture_output=True, text=True)
    try:
        out = json.loads(p.stdout or "{}")
    except json.JSONDecodeError:
        sys.exit(f"clay {' '.join(args)} returned non-JSON output (exit {p.returncode}): {p.stderr.strip()[:300]}")
    if p.returncode != 0 or "error" in out:
        sys.exit(json.dumps({"failed": f"clay {' '.join(args)}", "error": out.get("error") or p.stderr.strip()[:300]}))
    return out


def main():
    found, cursor = {}, None
    intent = ["--intent", "Find managed enrichment routines for warm-lead scoring"]
    for _ in range(50):  # hard stop on runaway pagination
        page = clay("routines", "list", *(["--cursor", cursor] if cursor else []), *intent)
        for r in page.get("data") or []:
            if r.get("name") in WANTED and r.get("source") == "managed" and r["name"] not in found:
                found[r["name"]] = r["id"]
        cursor = page.get("cursor")
        if not cursor or len(found) == len(WANTED):
            break

    result = {}
    for name, rid in found.items():
        info = clay("routines", "get", rid, *intent)
        info = info.get("data", info)
        result[name] = {
            "id": rid,
            "inputs": list(((info.get("inputSchema") or {}).get("properties") or {}).keys()),
            "credits_per_record": (info.get("estimatedCreditCost") or {}).get("perRun"),
        }
    print(json.dumps(result, indent=2))
    if "Enrich Person" not in result:
        sys.exit("Managed 'Enrich Person' routine not found in this workspace.")


if __name__ == "__main__":
    main()
