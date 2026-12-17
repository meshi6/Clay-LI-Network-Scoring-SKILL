#!/usr/bin/env python3
"""Rank LinkedIn connections by how close you are to them, using a LinkedIn data export.

Usage:
  python3 -I closeness.py --export <zip-or-folder> --out <dir> [--top 50] [--segment founders|marketing|agencies|all]

Writes to --out:
  close_contacts.csv   every connection with a closeness score and the reasons behind it
  shortlist.csv        the top N after the segment filter (the people sent to Clay)
  clay_people.jsonl    one line per shortlisted person, ready for `clay routines runs start --bulk`
"""
import argparse
import csv
import io
import json
import math
import re
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from urllib.parse import unquote

SEGMENTS = {
    # Founders / CEOs: the person who decides on marketing spend at small and mid-size companies.
    "founders": r"\b(co-?\s?founder|founder|foundress|ceo|chief executive|owner|managing director|president|"
                r"fundador[a]?|co-?fundador[a]?|cofundador[a]?|due[ñn][oa]|director[a]? general|"
                r"gerente general|socio fundador|socia fundadora|gr[üu]nder|gesch[äa]ftsf[üu]hrer)\b",
    # Marketing leaders: own the budget for SEO / content / brand.
    "marketing": r"\b(cmo|chief marketing|head of (marketing|growth|seo|content|brand|demand)|vp,? (of )?marketing|"
                 r"marketing (director|lead|manager)|director of marketing|growth (lead|manager)|seo|"
                 r"content (lead|director|strategist)|director[a]? de marketing|gerente de marketing|"
                 r"responsable de marketing)\b",
    # Agencies & consultants: referral or resale partners rather than direct buyers.
    "agencies": r"\b(agency|agencia|consultant|consultor[a]?|consultancy|freelance|fractional|"
                r"seo specialist|marketing partner|studio)\b",
}
# Titles that match a segment word but are not the decision-maker.
EXCLUDE_RE = re.compile(r"\b(vice president|vp|assistant to|executive assistant|office of the|intern|student)\b", re.I)
EMOJI_RE = re.compile(r"[^\w\s.'’\-,()&/]", re.UNICODE)


def in_segment(segment, position, company):
    if segment == "all":
        return True
    text = f"{position} {company}" if segment == "agencies" else position
    if not re.search(SEGMENTS[segment], text, re.I):
        return False
    # VP Marketing is a fine marketing lead; only exclude VP-type titles for the founders segment.
    return segment != "founders" or not EXCLUDE_RE.search(position)


def clean_name(s):
    return " ".join(EMOJI_RE.sub(" ", s or "").split())


def slug(url):
    """Normalise a LinkedIn profile URL to its lowercase /in/ slug."""
    if not url:
        return ""
    m = re.search(r"linkedin\.com/in/([^/?#\s]+)", unquote(url.strip()), re.I)
    return m.group(1).lower().rstrip("/") if m else ""


class Export:
    """Reads CSVs from either the export zip or an unzipped folder."""

    def __init__(self, path):
        self.zip = None
        self.dir = None
        if zipfile.is_zipfile(path):
            self.zip = zipfile.ZipFile(path)
            self.names = {n.split("/")[-1].lower(): n for n in self.zip.namelist()}
        else:
            import os
            self.dir = path
            self.names = {}
            for root, _, files in os.walk(path):
                for f in files:
                    self.names.setdefault(f.lower(), os.path.join(root, f))

    def text(self, name):
        key = name.lower()
        if key not in self.names:
            return None
        if self.zip:
            return self.zip.read(self.names[key]).decode("utf-8-sig", errors="replace")
        with open(self.names[key], encoding="utf-8-sig", errors="replace") as fh:
            return fh.read()

    def rows(self, name, header_starts=None):
        txt = self.text(name)
        if txt is None:
            return []
        if header_starts:
            # Connections.csv starts with a "Notes:" preamble before the real header.
            i = txt.find(header_starts)
            if i > 0:
                txt = txt[i:]
        return list(csv.DictReader(io.StringIO(txt)))


def parse_date(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S UTC", "%Y/%m/%d %H:%M:%S UTC", "%d %b %Y", "%m/%d/%y, %I:%M %p", "%m/%d/%y"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=int, default=50)
    ap.add_argument("--segment", choices=["founders", "marketing", "agencies", "all"], default="founders")
    a = ap.parse_args()

    ex = Export(a.export)
    connections = ex.rows("Connections.csv", header_starts="First Name,")
    if not connections:
        sys.exit("Connections.csv not found in the export — is this a LinkedIn data export?")
    messages = ex.rows("messages.csv")

    # The owner is the profile that appears in (almost) every conversation.
    seen = Counter()
    for r in messages:
        seen[slug(r.get("SENDER PROFILE URL"))] += 1
        for u in (r.get("RECIPIENT PROFILE URLS") or "").split(","):
            seen[slug(u)] += 1
    seen.pop("", None)
    owner = seen.most_common(1)[0][0] if seen else ""

    # Reference date = newest message in the export (not today), so old exports still score sensibly.
    dates = [d for d in (parse_date(r.get("DATE")) for r in messages) if d]
    ref = max(dates) if dates else datetime.now(timezone.utc)

    # --- 1:1 conversation stats ---------------------------------------------------------------
    convs = defaultdict(list)
    for r in messages:
        if (r.get("FOLDER") or "").upper() == "SPAM" or (r.get("IS MESSAGE DRAFT") or "").lower() == "yes":
            continue
        convs[r["CONVERSATION ID"]].append(r)

    stats = defaultdict(lambda: {"sent": 0, "recv": 0, "last": None})
    for msgs in convs.values():
        people = set()
        for r in msgs:
            people.add(slug(r.get("SENDER PROFILE URL")))
            for u in (r.get("RECIPIENT PROFILE URLS") or "").split(","):
                people.add(slug(u))
        people.discard("")
        people.discard(owner)
        if len(people) != 1:  # skip group chats and company/sponsored messages
            continue
        other = people.pop()
        s = stats[other]
        for r in msgs:
            if slug(r.get("SENDER PROFILE URL")) == owner:
                s["sent"] += 1
            else:
                s["recv"] += 1
            d = parse_date(r.get("DATE"))
            if d and (s["last"] is None or d > s["last"]):
                s["last"] = d

    # --- endorsements, recommendations, invitations -------------------------------------------
    def name_key(first, last):
        return f"{(first or '').strip().lower()} {(last or '').strip().lower()}".strip()

    endorsed_by = Counter(slug(r.get("Endorser Public Url")) for r in ex.rows("Endorsement_Received_Info.csv"))
    endorsed_to = Counter(slug(r.get("Endorsee Public Url")) for r in ex.rows("Endorsement_Given_Info.csv"))
    recs_recv = {name_key(r.get("First Name"), r.get("Last Name")) for r in ex.rows("Recommendations_Received.csv")}
    recs_given = {name_key(r.get("First Name"), r.get("Last Name")) for r in ex.rows("Recommendations_Given.csv")}
    invite_note = set()
    for r in ex.rows("Invitations.csv"):
        if (r.get("Message") or "").strip():
            other = r.get("inviteeProfileUrl") if r.get("Direction") == "OUTGOING" else r.get("inviterProfileUrl")
            invite_note.add(slug(other))

    # --- score every connection ---------------------------------------------------------------
    scored = []
    for c in connections:
        sl = slug(c.get("URL"))
        if not sl:
            continue
        nk = name_key(c.get("First Name"), c.get("Last Name"))
        s = stats.get(sl, {"sent": 0, "recv": 0, "last": None})
        pts, why = 0.0, []

        if s["sent"] and s["recv"]:
            days = (ref - s["last"]).days if s["last"] else 9999
            # Old conversations still count, but a friendship that went quiet years ago counts less.
            decay = 1.0 if days <= 365 else 0.75 if days <= 3 * 365 else 0.5
            pts += decay * (10 * math.log2(1 + min(s["sent"], s["recv"])) + 3 * math.log2(1 + s["sent"] + s["recv"]))
            why.append(f"{s['sent'] + s['recv']} msgs two-way")
            if days > 3 * 365 and s["last"]:
                why.append(f"last talked {s['last'].year}")
            if days <= 90:
                pts += 15; why.append("talked in last 3 months")
            elif days <= 365:
                pts += 8; why.append("talked in last year")
            else:
                pts += 3
        elif s["sent"]:
            pts += 2 * math.log2(1 + s["sent"]); why.append(f"you messaged ({s['sent']}), no reply")
        elif s["recv"]:
            pts += 1; why.append("inbound only")  # usually a cold pitch

        if endorsed_by[sl]:
            pts += min(8, 4 * endorsed_by[sl]); why.append("endorsed you")
        if endorsed_to[sl]:
            pts += min(8, 4 * endorsed_to[sl]); why.append("you endorsed them")
        if nk in recs_recv:
            pts += 15; why.append("recommended you")
        if nk in recs_given:
            pts += 15; why.append("you recommended them")
        if sl in invite_note:
            pts += 3; why.append("personal invite note")

        connected = parse_date(c.get("Connected On"))
        years = max(0.0, (ref - connected).days / 365) if connected else 0
        pts += min(5, years)

        position = (c.get("Position") or "").strip()
        company = (c.get("Company") or "").strip()
        scored.append({
            "id": sl,
            "name": clean_name(f"{c.get('First Name', '')} {c.get('Last Name', '')}"),
            "first_name": clean_name(c.get("First Name", "")),
            "linkedin_url": f"https://www.linkedin.com/in/{sl}",
            "company": company,
            "position": position,
            "email": (c.get("Email Address") or "").strip(),
            "connected_on": c.get("Connected On", ""),
            "in_segment": "yes" if in_segment(a.segment, position, company) else "no",
            "msgs_sent": s["sent"],
            "msgs_received": s["recv"],
            "last_message": s["last"].date().isoformat() if s["last"] else "",
            "closeness": round(pts, 1),
            "closeness_why": "; ".join(why) or "connection only",
        })

    scored.sort(key=lambda r: r["closeness"], reverse=True)
    pool = [r for r in scored if r["in_segment"] == "yes"]
    # Only people with some real relationship signal are worth a warm ask.
    pool = [r for r in pool if r["closeness_why"] != "connection only"] or pool
    shortlist = pool[: a.top]

    import os
    os.makedirs(a.out, exist_ok=True)
    fields = list(scored[0].keys())
    for fname, rows in (("close_contacts.csv", scored), ("shortlist.csv", shortlist)):
        with open(os.path.join(a.out, fname), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
    with open(os.path.join(a.out, "clay_people.jsonl"), "w", encoding="utf-8") as fh:
        for r in shortlist:
            fh.write(json.dumps({"id": r["id"], "inputs": {"Professional Profile URL": r["linkedin_url"]}}) + "\n")

    print(json.dumps({
        "connections": len(scored),
        "with_two_way_messages": sum(1 for r in scored if r["msgs_sent"] and r["msgs_received"]),
        "segment": a.segment,
        "in_segment": len([r for r in scored if r["in_segment"] == "yes"]),
        "shortlisted": len(shortlist),
        "shortlist_min_closeness": shortlist[-1]["closeness"] if shortlist else None,
        "reference_date": ref.date().isoformat(),
        "out": os.path.abspath(a.out),
    }, indent=2))


if __name__ == "__main__":
    main()
