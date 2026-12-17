# LinkedIn AEO Prospects

Find the people in your LinkedIn network who **know you well** and **likely need AEO**, meaning
help getting their business named and cited by ChatGPT, Perplexity, Gemini and Google AI Overviews.

Most prospecting tools find strangers. This one starts from your real relationships. It ranks every
connection by how much you've actually talked, uses [Clay](https://www.clay.com) to check what
they're doing now, scores how much their business would gain from AEO, and drafts a personal opener
for each person.

## What you get

A ranked CSV (`aeo_prospects.csv`) plus a top-10 summary in chat:

| Column | What it is |
|---|---|
| `rank`, `priority` | fit first, closeness breaks ties |
| `aeo_fit_1to5`, `angle` | how strong the AEO need is; `client` or `partner` (agencies, consultants) |
| `why_aeo` | one sentence specific to their business |
| `closeness`, `closeness_why` | e.g. "42 msgs two-way; talked in last 3 months; recommended you" |
| `competitors`, `ai_visibility`, `signals` | for strong fits: who outranks them, and whether they're hiring for marketing or growing |
| `opener` | a 2-sentence LinkedIn DM in the contact's language |

## How it works

1. **Closeness (free, local).** Reads your LinkedIn data export. Balanced two-way conversations,
   recent contact, endorsements, recommendations and personal invite notes all raise the score.
   Cold inbound pitches and group chats don't count.
2. **Enrichment (Clay).** The closest people in your chosen segment (founders/CEOs, marketing
   leaders, agencies, or everyone) go through Clay's managed *Enrich Person* routine to confirm
   their current role and company. It starts with a 10-person test and asks before spending more.
3. **AEO fit (free).** Claude scores each person with a published rubric and writes the "why"
   and the opener.
4. **Deep dive (optional, Clay).** For up to 10 strong fits, it pulls *Company Competitors*, *Open
   Jobs* and *Headcount Growth*, then web-searches the questions their buyers ask to see who shows
   up. That gives you a concrete hook: "your competitors appear, you don't".

## Requirements

- **Claude Code** with this plugin installed
- **Clay CLI**, signed in to a workspace with credits. The
  [Clay plugin](https://github.com/clay-run/agent-plugins) installs and signs in the CLI for you.
- **Your LinkedIn data export** (the complete archive, which includes messages). See
  [how to request it](skills/linkedin-aeo-prospects/references/linkedin-export.md). LinkedIn takes
  up to 24 hours to send it.
- Python 3.8+ (standard library only)

## Cost

Typical Clay credit costs (check your workspace, since pricing varies by plan):

| Step | Credits |
|---|---|
| Enrich Person | ~1 per person (50 people ≈ 50) |
| Enrich Company | ~1 per company, only when the person result has no website |
| Deep dive | ~4.2 per company (10 companies ≈ 42) |

The skill checks your balance, tells you the cost before every paid step, and always tests on 10
people first.

## Install

```
/plugin marketplace add meshi6/clay-GTM-SKILL
/plugin install linkedin-aeo-prospects@clay-gtm
```

Then ask Claude something like *"find my closest LinkedIn contacts who could need AEO help"*.

## Privacy

Your export stays on your machine. Message text is never read for scoring, never sent to Clay, and
never quoted in openers. Only who you talked to, how often and when is counted. Clay receives
LinkedIn profile URLs and company identifiers only.

## Development

```
python3 -I plugins/linkedin-aeo-prospects/tests/test_pipeline.py
```

The tests run the scripts end to end on a synthetic export. No real data and no Clay calls.
