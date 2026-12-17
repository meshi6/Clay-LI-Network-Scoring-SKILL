# Getting your LinkedIn data export

1. On LinkedIn, open **Me → Settings & Privacy → Data privacy → Get a copy of your data**
   (direct link: https://www.linkedin.com/mypreferences/d/download-my-data).
2. Choose **"Download larger data archive"**. It must be the complete archive, because the smaller
   option leaves out `messages.csv`.
3. Click **Request archive** and confirm your password.
4. LinkedIn emails you when it's ready, usually within 24 hours. The first email may cover only
   the fast part. Wait for the second one, which contains the complete archive.
5. Download the zip and keep it as it is: the skill reads the zip directly.

## Files the skill uses

| File | Used for |
|---|---|
| `Connections.csv` | the contact list: name, profile URL, company, position, date connected, email when shared |
| `messages.csv` | 1:1 conversation counts, balance and recency (the main closeness signal) |
| `Endorsement_Received_Info.csv`, `Endorsement_Given_Info.csv` | endorsements in each direction |
| `Recommendations_Received.csv`, `Recommendations_Given.csv` | written recommendations |
| `Invitations.csv` | connection requests that had a personal note |

Everything else in the archive is ignored. Message text is never read for scoring and never
leaves the machine. Only who you talked to, how often and when is counted.

## Notes

- `Connections.csv` shows each person's company and position **as of the export date**. The Clay
  enrichment step confirms they're still in that role.
- Exports older than ~3 months make "recent conversation" less accurate. Request a fresh one for
  best results.
