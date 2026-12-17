#!/usr/bin/env python3
"""End-to-end tests for the local scripts, on a synthetic LinkedIn export (no real data, no Clay calls).

Run:  python3 -I plugins/linkedin-aeo-prospects/tests/test_pipeline.py
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "linkedin-aeo-prospects", "scripts")
ME = "https://www.linkedin.com/in/test-owner"


def url(slug):
    return f"https://www.linkedin.com/in/{slug}"


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def make_export(path):
    """A tiny export: a close founder, a stale founder, a cold-pitcher, a marketer, a VP, an agency."""
    connections = "Notes:\n\"Some emails may be missing.\"\n\n" + csv_text(
        ["First Name", "Last Name", "URL", "Email Address", "Company", "Position", "Connected On"],
        [
            ["Ana 🚀", "Close", url("ana-close"), "", "Acme SaaS", "Co-Founder & CEO", "01 Jan 2020"],
            ["Ben", "Stale", url("ben-stale"), "", "OldCo", "Founder", "01 Jan 2012"],
            ["Cara", "Cold", url("cara-cold"), "", "PitchCo", "CEO", "01 Jun 2026"],
            ["Dan", "Mkt", url("dan-mkt"), "", "Shop DTC", "Head of Marketing", "01 Jan 2022"],
            ["Eve", "Vp", url("eve-vp"), "", "BigCo", "Vice President, Founder Relations", "01 Jan 2022"],
            ["Fay", "Agency", url("fay-agency"), "", "Bright SEO Agency", "Owner", "01 Jan 2021"],
            ["Gus", "Quiet", url("gus-quiet"), "", "QuietCo", "Founder", "01 Jan 2021"],
        ],
    )
    msgs = []

    def conv(cid, other, pattern, date):
        # pattern: string of 'm' (me) / 'o' (other)
        for i, who in enumerate(pattern):
            frm, to = (ME, url(other)) if who == "m" else (url(other), ME)
            msgs.append([cid, "", "x", frm, "y", to, f"{date} 10:{i:02d}:00 UTC", "", "private text", "INBOX", "", "No", "No"])

    conv("c1", "ana-close", "momomomomo", "2026-10-01")
    conv("c2", "ben-stale", "momomomomo", "2015-03-01")
    conv("c3", "cara-cold", "ooo", "2026-10-20")
    conv("c4", "dan-mkt", "mom", "2026-05-01")
    conv("c5", "fay-agency", "mo", "2026-02-01")
    # A group chat must be ignored.
    for i in range(5):
        msgs.append(["g1", "", "x", url("gus-quiet"), "y", f"{ME},{url('ana-close')}",
                     f"2026-10-30 09:{i:02d}:00 UTC", "", "", "INBOX", "", "No", "No"])
    messages = csv_text(
        ["CONVERSATION ID", "CONVERSATION TITLE", "FROM", "SENDER PROFILE URL", "TO", "RECIPIENT PROFILE URLS",
         "DATE", "SUBJECT", "CONTENT", "FOLDER", "ATTACHMENTS", "IS MESSAGE DRAFT", "IS CONVERSATION DRAFT"], msgs)
    endorse = csv_text(["Endorsement Date", "Skill Name", "Endorser First Name", "Endorser Last Name",
                        "Endorser Public Url", "Endorsement Status"],
                       [["2024/01/01 10:00:00 UTC", "SEO", "Ben", "Stale", "www.linkedin.com/in/ben-stale", "ACCEPTED"]])
    recs = csv_text(["First Name", "Last Name", "Company", "Job Title", "Text", "Creation Date", "Status"],
                    [["Ana", "Close", "Acme SaaS", "CEO", "great", "01/01/24", "VISIBLE"]])
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("Connections.csv", connections)
        z.writestr("messages.csv", messages)
        z.writestr("Endorsement_Received_Info.csv", endorse)
        z.writestr("Recommendations_Given.csv", recs)


def run(script, *args):
    p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise AssertionError(f"{script} failed: {p.stderr or p.stdout}")
    return json.loads(p.stdout)


def read_csv(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.export = os.path.join(cls.tmp, "Complete_LinkedInDataExport_test.zip")
        make_export(cls.export)

    def closeness(self, segment, top=10):
        out = os.path.join(self.tmp, segment)
        summary = run("closeness.py", "--export", self.export, "--out", out, "--top", str(top), "--segment", segment)
        return summary, read_csv(os.path.join(out, "shortlist.csv")), out

    def test_owner_and_ranking(self):
        summary, rows, _ = self.closeness("founders")
        ids = [r["id"] for r in rows]
        self.assertEqual(summary["connections"], 7)
        self.assertEqual(ids[0], "ana-close", "recent balanced conversation + recommendation ranks first")
        self.assertLess(ids.index("ben-stale"), ids.index("cara-cold"), "old two-way beats inbound-only")
        self.assertIn("last talked 2015", rows[ids.index("ben-stale")]["closeness_why"])
        self.assertNotIn("eve-vp", ids, "VP titles are not founders")
        self.assertNotIn("dan-mkt", ids)

    def test_group_chats_ignored_and_no_signal_dropped(self):
        _, rows, _ = self.closeness("founders")
        self.assertNotIn("gus-quiet", [r["id"] for r in rows], "group chat only = no relationship signal")

    def test_inbound_only_scores_low(self):
        _, rows, _ = self.closeness("all")
        cara = next(r for r in rows if r["id"] == "cara-cold")
        self.assertEqual(cara["closeness_why"].split(";")[0], "inbound only")

    def test_segments(self):
        _, mkt, _ = self.closeness("marketing")
        self.assertEqual([r["id"] for r in mkt], ["dan-mkt"])
        _, ag, _ = self.closeness("agencies")
        self.assertIn("fay-agency", [r["id"] for r in ag])

    def test_names_cleaned_and_jsonl(self):
        _, rows, out = self.closeness("founders")
        self.assertEqual(rows[0]["name"], "Ana Close")
        line = json.loads(read_text(os.path.join(out, "clay_people.jsonl")).splitlines()[0])
        self.assertEqual(line, {"id": "ana-close", "inputs": {"Professional Profile URL": url("ana-close")}})

    def test_message_content_not_exported(self):
        _, _, out = self.closeness("all")
        for f in os.listdir(out):
            self.assertNotIn("private text", read_text(os.path.join(out, f)))

    def test_extract_and_compile(self):
        _, rows, out = self.closeness("founders")
        person = {"data": [
            {"id": "ana-close", "status": "complete", "result": {"Enrich person": {
                "title": "CEO", "org": "Acme SaaS", "headline": "Building Acme", "summary": "About",
                "country": "Spain", "languages": [{"language": "Spanish"}],
                "latest_experience": {"title": "Co-Founder & CEO", "company": "Acme SaaS", "is_current": True,
                                      "company_domain": "acme.io", "url": "https://www.linkedin.com/company/acme"}}}},
            {"id": "ben-stale", "status": "complete", "result": {"Enrich person": {
                "latest_experience": {"title": "Founder", "company": "OldCo", "is_current": True,
                                      "url": "https://www.linkedin.com/company/oldco"}}}},
            {"id": "cara-cold", "status": "failed", "result": None},
        ]}
        deep = {"data": [{"id": "ana-close", "status": "complete", "result": {"Competitors": {"names": ["X", "Y"]}}}]}
        write_json(os.path.join(out, "person_1.json"), person)
        write_json(os.path.join(out, "deep_competitors.json"), deep)
        s = run("extract.py", "--person", os.path.join(out, "person_*.json"),
                "--deep", os.path.join(out, "deep_*.json"), "--out", os.path.join(out, "enriched.json"))
        self.assertEqual(s["enriched"], 2)
        self.assertEqual(s["failed"], ["cara-cold"])
        self.assertEqual(s["companies_to_enrich"], 1)
        self.assertEqual(s["deep_results_attached"], 1)
        enriched = json.loads(read_text(os.path.join(out, "enriched.json")))
        self.assertEqual(enriched["ana-close"]["languages"], ["Spanish"])

        scores = [
            {"id": "ben-stale", "aeo_fit": 2, "angle": "client", "why_aeo": "w", "opener": "o"},
            {"id": "ana-close", "aeo_fit": 5, "angle": "client", "why_aeo": "w", "opener": "o",
             "competitors": "X, Y", "ai_visibility": "X ranks; Acme doesn't", "signals": "hiring SEO"},
        ]
        write_json(os.path.join(out, "aeo_scores.json"), scores)
        c = run("compile.py", "--shortlist", os.path.join(out, "shortlist.csv"),
                "--scores", os.path.join(out, "aeo_scores.json"), "--out", os.path.join(out, "final.csv"))
        self.assertEqual(c["ranked"], 2)
        self.assertEqual(c["deep_dived"], 1)
        final = read_csv(os.path.join(out, "final.csv"))
        self.assertEqual(final[0]["name"], "Ana Close")
        self.assertEqual(final[0]["rank"], "1")

    def test_compile_rejects_unknown_ids(self):
        _, _, out = self.closeness("founders")
        write_json(os.path.join(out, "bad.json"), [{"id": "nobody", "aeo_fit": 5}])
        p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "compile.py"), "--shortlist",
                            os.path.join(out, "shortlist.csv"), "--scores", os.path.join(out, "bad.json"),
                            "--out", os.path.join(out, "x.csv")], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)

    def test_unzipped_folder_works(self):
        folder = os.path.join(self.tmp, "unzipped")
        zipfile.ZipFile(self.export).extractall(folder)
        s = run("closeness.py", "--export", folder, "--out", os.path.join(self.tmp, "fromdir"))
        self.assertEqual(s["connections"], 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)
