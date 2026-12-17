---
name: linkedin-aeo-prospects
description: |
  Find the people in your own LinkedIn network who know you well and likely need AEO (Answer
  Engine Optimization: getting a business named and cited by ChatGPT, Perplexity, Gemini and
  Google AI Overviews). It ranks every connection by real relationship strength from your LinkedIn
  data export (balanced two-way messages, recency, endorsements, recommendations), enriches only
  the closest founders, marketers or agencies with Clay, scores each one's AEO fit as client or
  partner, optionally checks competitors, hiring and web visibility for the strong fits, and
  delivers a ranked CSV with a personal opener per person in their language. Use whenever someone
  asks: find my closest LinkedIn contacts who could need AEO help, warm leads for my AEO or GEO
  agency, who in my network should I pitch AI search visibility to, rank my LinkedIn connections
  by how close we are, or which friends and ex-colleagues run companies that need to show up in
  ChatGPT. Do NOT use it to find net-new cold prospects outside your network, to send messages or
  connection requests, to audit a single company's AI visibility in depth, or to score accounts
  already in a CRM.
---

## Transport — read before any step below

This skill's commands are written for the Clay CLI. Clay may instead reach this session over
the Clay MCP connector.

**A missing `clay` command does NOT mean Clay is unavailable.** Before concluding anything,
check what Clay tools this session actually has.

Most steps below reach their outcome on either surface. Some may not: the connector has no
table, workflow-authoring, credits-balance, approvals or action-catalogue surface. A step that
needs one of those is unavailable there — say which, and stop, rather than guessing.

Every step below names an OUTCOME; the `clay` command written under it is one way to reach that
outcome, not the only way. **Substitute the transport, never the provider.**

- **The transport** is how you reach Clay — a sign-in check, a workspace lookup, a people or
  company search, reading a record. If your surface has a tool that reaches the same outcome,
  use it: read what each tool says it does rather than matching on its name, and name the tool
  you actually used.
- **The provider** is a named function that computes a paid answer — a specific email finder,
  validator or enrichment action. That name is part of the result. A different function
  returning a similar-looking value is a different claim, with different provenance and no
  validation behind it. If the named one is unreachable, the step did not run.

Never report a result you did not actually produce.

When a step's tool is unavailable on your surface, what to do depends on what that step is for.
This decides it even for a step the skill lists under **Halts**: a halt you cannot reach is not
a halt you can claim.

- **A gate** — a check that saves credits, screens bad input, or prices a run before it
  happens. Say plainly that you could not run it and what it would have caught, then
  continue. Never claim it passed.
- **A deliverable** — a step that produces the answer, or part of it. Stop that step and name
  it. Hand over what the rest of the skill genuinely produced, with the missing part visibly
  empty and labelled as not produced — never filled from another source, never inferred, and
  never a value that reached you some other way presented as this step's output.

# LinkedIn AEO prospects (rank by conversation, not by connection)

The insight: **a LinkedIn connection is not a relationship. The relationship is in the messages,
and only balanced two-way conversation predicts a warm reply.** When the author ran this on a
real network of several thousand connections, fewer than one in ten had ever had a two-way 1:1
conversation with the owner. The inbound-only threads were overwhelmingly cold pitches. And a heavy
conversation from a decade earlier ranked in the top 10 until message weight was made to decay with
age. So
the skill never ranks on connection date, mutuals or inbound volume. It scores conversation
balance and recency first. Then it spends Clay credits only on the closest few, and only after
they pass a free segment filter. Who is close is computed for free. What the company needs is
what you pay Clay to find out. Whether they need AEO (getting named and cited by ChatGPT,
Perplexity, Gemini and Google AI Overviews) is judged by you, the agent, for free.

**Do not start a step before the steps above it have their answers.** If a declared input is
missing, ask for it. Never assume a default and continue.

Paths below are relative to this skill's directory. Run every script with `python3 -I`.

## Declared inputs

**Nothing here ships with a value.** Each one is the installer's, not the author's: ask for it, never
substitute a plausible default, and where an answer does not exist say which step becomes unavailable
rather than guessing. Where a default IS defensible it is named below, and using it means saying so in
the output.

| Input | What the installer supplies | If it is missing |
|---|---|---|
| **LinkedIn data export** | the zip (or unzipped folder) from LinkedIn's "Get a copy of your data", **complete** archive. How to request it: [references/linkedin-export.md](references/linkedin-export.md) | no default. Look in Downloads, Desktop and Documents for `*LinkedInDataExport*`; if none, explain how to request it and stop. Without `messages.csv` (the basic archive) say closeness falls back to endorsements, recommendations and tenure, and that this is much weaker |
| **The offer** | what they sell, in one line (e.g. "AEO audits + content for B2B SaaS") | no default. The fit rubric and every opener depend on it |
| **Sender name** | the name openers are signed with | ask; never take it from the export's profile without confirming |
| **Segment** | `founders` (founders, CEOs, owners, MDs), `marketing` (CMO, head of growth/SEO/content), `agencies` (agencies and consultants, as partners), or `all` | `founders` is defensible for an AEO offer; if used without a choice, say it was the default |
| **Batch size** | how many of the closest people to enrich | 50 is defensible; state its cost (Step 3) and say it was the default |
| **Deep dive** | whether to research competitors, hiring and headcount for the strong fits, and for how many | ask at Step 6 with its price; never run it unasked. Cap of 10 companies is defensible |
| **Output location** | where the final CSV is copied | the session's working folder; say where it went |

**If an answer sheet is present beside this skill, load it and ask only for what it does not cover.**
A partial sheet is normal; a value it is missing gets asked for on its own rather than restarting the
interview. **Say which values came from the sheet** before using them — a sheet applied silently is a
wrong field nobody catches. **If there is no sheet, say nothing about sheets** — the check is a file
lookup, not a question, so run the interview as though the feature did not exist rather than reporting
an absence. At delivery, offer to save the answers back (identifiers only — never a token or a
password), private and never published — and phrase the offer so it explains itself: *"want me to save
your answers to a file, so you don't have to answer these again next time?"*

## What this skill touches

- **Reads** — the installer's LinkedIn data export, on their machine: connections, 1:1 message metadata (who, how many, when), endorsements, recommendations and invitations. Plus the Clay enrichment it runs.
- **Writes** — local files only, in a run folder the installer can see: a ranked CSV and intermediate JSON. Nothing in Clay, LinkedIn or any CRM.
- **Never** — reads message text for scoring, sends message content or email addresses to Clay, quotes a private conversation in an opener, or sends a message to anyone. Openers are drafts.
- **Halts** — Step 2 sample-review, Step 4 spend-approval, Step 5 sample-review, Step 6 spend-approval.
- **Vendor-specific** — LinkedIn. The contact list and every closeness signal come from LinkedIn's data export format; there is no reduced mode without it.

## Step 0 — Check the platform works, and say where the work runs

Run `clay --version` and `clay credits balance`. If either fails, say which, give the one command
that fixes it (`clay login`, or installing the Clay CLI), and stop. **Do not install, upgrade or
fetch anything to repair it.**

Tell the installer, in one sentence, where the work runs: *"Ranking your network and judging AEO
fit run here, free. Only the enrichment of the people you approve runs in Clay, at roughly 1 credit
a person. Your messages never leave this machine."*

## Step 1 — Collect the definition (interview; do not guess)

Ask in one round, skipping what they already said: the export location, **the offer**, **sender
name**, **segment** and **batch size**. Leave the deep dive for Step 6. Make a run folder, `$RUN`,
in the session's scratch or working folder.

## Step 2 — Rank the network by closeness (free)

```bash
python3 -I scripts/closeness.py --export "EXPORT_PATH" --out "$RUN" --top 50 --segment founders
```

What the score counts, all from metadata:

| Signal | Points |
|---|---|
| Two-way 1:1 conversation | `10·log2(1 + min(sent, received)) + 3·log2(1 + total)`, rewarding balance over volume |
| Age of that conversation | ×1.0 within a year, ×0.75 within three, ×0.5 older |
| Recency bonus | +15 if the last message was within 90 days, +8 within a year |
| You messaged, no reply | small (`2·log2(1 + sent)`) |
| Inbound only | +1. These are almost always cold pitches |
| Endorsements (each way) | +4 each, max 8 per direction |
| Recommendations (each way) | +15 |
| Personal note on the invitation | +3 |
| Years connected | +1 per year, max 5 |

Group chats and company or sponsored messages are excluded. Recency is measured against the
newest message in the export, not today. **If the export is more than ~3 months old, say so:**
"recent" means recent as of the export.

People with no signal at all ("connection only") are dropped from the shortlist. Segment matching
reads the position title from the export (multilingual: English, Spanish, Portuguese, German);
`agencies` also reads the company name.

**Halt, sample-review:** report the printed counts (connections, two-way conversations, people in
segment, shortlisted). Show the top 10 as `name · position · company · closeness_why`. Ask whether
the list looks right before anything is priced. If `shortlisted` is well below the batch size, say
so and offer `--segment all`.

## Step 3 — Free checks before anything paid

```bash
python3 -I scripts/find_routines.py
```

It pages through `clay routines list`, finds the managed routines by name, and reads each one's
declared cost with `clay routines get` (the list call does not carry costs). **Never hard-code a
routine id: ids differ by workspace.** If *Enrich Person* is not found, say so and stop. Never
substitute a different enrichment.

The paid steps, named:

| Step | Routine (managed) | What goes in | What to verify in the response | Declared cost at time of writing |
|---|---|---|---|---|
| 4–5 | **Enrich Person** | `Professional Profile URL` = the connection's LinkedIn URL from the export | `latest_experience.is_current` is true; `title`, `company`, `company_domain` present | 1 credit / person |
| 5 | **Enrich Company** | `Company Identifier` = the company LinkedIn URL from the person result, only when it has no `company_domain` | `website` or `domain` present | 1 credit / company |
| 6 | **Company Competitors** | `companyDomain` | three competitor names | 2.2 credits / company |
| 6 | **Open Jobs** | `companyIdentifier` = domain | postings from the last 30 days (may be legitimately empty) | 1 credit / company |
| 6 | **Headcount Growth** | `companyUrl` or `companyWebsite` | employee counts over time | 1 credit / company |

Re-read each cost with `clay routines get` at runtime; the column above is the author's snapshot,
not a promise. Check `credits_per_record × people` against `clay credits balance`. If it does not
fit, say so and stop.

## Step 4 — Small batch, then ONE gate

**Halt, spend-approval:** state the test (10 people × the Enrich Person cost) and the full run
(batch size × cost, plus up to 1 credit per company still missing a website). Get a yes. Then
enrich the first 10:

```bash
head -10 "$RUN/clay_people.jsonl" | python3 -I -c 'import sys,json;print(json.dumps({"items":[json.loads(l) for l in sys.stdin]}))' > "$RUN/batch1.json"
clay routines runs start ENRICH_PERSON_ID --input "$RUN/batch1.json"
clay routines runs get RUN_ID --wait 180 > "$RUN/person_1.json"
python3 -I scripts/extract.py --person "$RUN/person_*.json" --out "$RUN/enriched.json"
```

`extract.py` reports matched, failed and `no_current_role` people, the companies that still need a
website (written to `clay_companies.jsonl`), and people with no company identifier at all.

## Step 5 — Do the work

**Halt, sample-review:** show the test batch result (how many matched, still in role, with a
company website) and ask before enriching the rest. Send the remaining lines the same way, at most
100 per inline run, or `--bulk FILE.jsonl` for more, saving each as `person_N.json`. Then run Enrich
Company only on `clay_companies.jsonl`. Never re-run what you already have; re-run `extract.py`
after each batch.

A failed lookup is not evidence of anything. Keep that person, score them from the export alone,
and say so in `why_aeo`. For `no_company_identifier` people, a free web search for the company site
is allowed; mark the website as found by search.

## Step 6 — Grade: AEO fit, single-valued

Read [references/aeo-fit-rubric.md](references/aeo-fit-rubric.md) and adapt it to **the offer**.
For every person in `enriched.json`, decide exactly one `aeo_fit` (1–5) and one `angle` (`client` or
`partner`). Those are the only verdicts. Write a file named aeo_scores.json in the run folder, a list with one object per
person:

```json
{"id": "slug from shortlist.csv", "aeo_fit": 4, "angle": "client",
 "company_website": "example.com", "company_summary": "one line",
 "why_aeo": "one concrete sentence about this business and the buyer question it should win",
 "opener": "two-sentence LinkedIn DM"}
```

**The opener** is from the **sender name**. It references the real relationship using only
`closeness_why` and `last_message` (never message content), names the specific AEO angle, and ends
with a low-pressure question. Write it in the contact's language, judged from `languages`, `country`
and the company's market. No invented shared history.

**Deep dive (optional). Halt, spend-approval:** offer it for up to 10 people with `aeo_fit` ≥ 4 and
a company domain. Price it as companies × (Competitors + Open Jobs + Headcount Growth) declared
cost, and run it only on a yes. Use the **person id** as each item's `id` and save results as
deep_ROUTINE.json in the run folder (one file per routine, created by this run). Then:

```bash
python3 -I scripts/extract.py --person "$RUN/person_*.json" --deep "$RUN/deep_*.json" --out "$RUN/enriched.json"
```

For each deep-dived company, also run a **free visibility check**: write the one or two questions
its buyers would ask an AI assistant, web-search them, and record whether the company appears and
which competitors do. Answer engines lean heavily on top web results, but this is a proxy. Word it as
"in a web search for X…", never as "ChatGPT doesn't mention you". Add `competitors`, `ai_visibility`
and `signals` (hiring for content, SEO or growth; headcount trend) to those entries. Adjust
`aeo_fit` by at most ±1 and rewrite the opener around the concrete finding.

If a deep-dive routine is unavailable, that part did not run. Leave its column empty and say so.
Never fill it from another source.

## Step 7 — Deliver

```bash
python3 -I scripts/compile.py --shortlist "$RUN/shortlist.csv" --scores "$RUN/aeo_scores.json" --out "$RUN/aeo_prospects.csv"
```

Ranking: `priority = aeo_fit × 20 + min(closeness, 80) / 2`. Fit leads, and closeness breaks ties.
Copy the CSV to the **output location**. Reply with the top-10 table, the coverage line, credits
spent (balance before and after), which inputs were defaults rather than choices, and the CSV's
full path. Show two or three openers as examples, not all of them.

## Representative output

### Ranked prospects CSV

`aeo_fit` is 1–5 (4 or more is a strong fit); `angle` is `client` or `partner`. Those are the only
two verdicts. Closeness has no fixed scale: in a typical network the closest people score 50–75.

| Rank | Name | Company | Fit | Angle | Why AEO | Closeness | Last talked | Opener |
|---|---|---|---|---|---|---|---|---|
| 1 | Dana Reyes | Northwind Payments | 5 / 5 | client | Developers ask AI for "best payments API for marketplaces"; in a web search for that, two competitors appear and Northwind doesn't | 68 · 41 msgs two-way, talked in last 3 months | 2026-08-14 | "Dana, good to see Northwind growing since we last spoke. I've been looking at how developers pick payment APIs through AI answers now — want me to send you where Northwind shows up versus the bigger names?" |
| 2 | Tomás Ibarra | Contoso Clínicas | 4 / 5 | client | Multi-location clinics win patients on "best clinic near me" questions; the site has no FAQ content an answer engine can cite. Hiring a content marketer | 57 · 18 msgs two-way, endorsed you | 2026-05-02 | "Tomás, ¡qué bueno ver cómo crece Contoso! Estuve mirando cómo responden ChatGPT y Perplexity cuando alguien busca clínicas como las tuyas — ¿te paso lo que encontré?" |
| 3 | Priya Nair | Fabrikam Studio | 3 / 5 | partner | A web design studio for hotels: better as a referral partner than a buyer, since her clients need to show up when travellers ask AI where to stay | 62 · 37 msgs two-way | 2025-11-20 | "Priya, love what Fabrikam is doing. Hotels are starting to win or lose bookings in AI travel answers — up for comparing notes on how we could help your clients there?" |
| 9 | Sam Okafor | Litware Holdings | 2 / 5 | client | Enrichment failed; scored from the export alone. A holding company with no product to be "the answer" for. Close friend, so better as an intro source | 72 · 29 msgs two-way, recommended you | 2024-03-02 | "Sam, it's been a while! I'm working on getting companies cited in AI answers and would value your take — up for a quick call?" |

### Coverage line

3,850 connections · 410 with two-way conversations · 960 founders and CEOs · 50 shortlisted ·
48 enriched, 2 failed lookups (scored from the export) · 14 strong fits · 6 partners · 10 deep-dived ·
62 credits spent · segment and batch size were defaults, not choices.

## What this skill does not claim

- Closeness only sees LinkedIn. Someone you talk to weekly by email, phone or in person but never on LinkedIn will rank low.
- The visibility check is a web search, not a query to ChatGPT, Perplexity or Gemini, so it is a proxy for AI-answer visibility, not a measurement of it.
- AEO fit is the agent's judgment against a rubric. It has not been calibrated against which prospects actually bought.
- Positions in the export are as of the export date; only enriched people are confirmed as still in role.
- Run end to end once on a real export of several thousand connections, for Steps 0–4 with a 10-person Enrich Person batch, then Step 6 scoring and Step 7 delivery. Enrich Company was never needed on that run, and the three deep-dive routines have only been exercised on synthetic results, so their response fields are expected, not observed.
- Credit costs are the author's snapshot; the skill re-reads them at runtime.
- The kit's action-catalogue check was not run. Instead, the input fields and declared cost of all five named routines (Enrich Person, Enrich Company, Company Competitors, Open Jobs, Headcount Growth) were read from a live workspace with `clay routines get`, and Step 3 re-checks them at runtime.
- The local tests use a synthetic export. No real export is published with the skill.

## What good looks like

- Every person in the CSV can answer "why are they warm?" from `closeness_why` and "why AEO?" from one concrete sentence about their business.
- The top of the list mixes very close people with strong fits, and close-but-weak-fit friends sit lower with an honest "better as an intro source".
- Failed lookups are visible and counted, never silently dropped or filled in.
- Openers read like the sender wrote them to someone they know, in that person's language, and none could have been sent to anyone else.
- The common mistake: ranking by who sends you the most messages. That surfaces the people pitching you, not the people who would answer you.

## Rules

- MUST rank by conversation balance and recency; NEVER by inbound volume or connection count alone.
- MUST keep message content on the machine; NEVER send it to Clay, quote it in an opener, or include it in any output.
- MUST find routines by name and read their cost at runtime; NEVER hard-code a routine id or substitute a different enrichment for a missing one.
- MUST run the 10-person test and get spend approval before the full batch, and separate approval before the deep dive.
- MUST say which inputs were defaults rather than choices.
- NEVER send a message, connection request or email. The openers are drafts.

## Worked example

Ask: *"Find my closest LinkedIn contacts who could need AEO help. I sell AEO audits and content for
B2B SaaS and fintech."* The interview fills the offer and sender name; segment and batch size are
left as `founders` and 50, which is said aloud. Step 2: 3,850 connections, 410 with two-way
conversations, 960 founders and CEOs, top 50 shortlisted with closeness down to 22. The
installer recognises the top 10 and says go. Step 3: Enrich Person found at 1 credit, balance 500.
Step 4: 10 enriched, 9 matched and still in role, 1 failed lookup. The installer approves the
remaining 40. Step 6: of the first 10, two score 5 (a payments API; a multi-location dental group),
three score 4, two are agencies tagged `partner`, and a part-time holding company scores 2 despite
the closest relationship in the list. The installer
approves the deep dive for 10 strong fits (10 × 4.2 = 42 credits). Step 7 delivers the CSV, with the
coverage line and the default-vs-chosen note.
