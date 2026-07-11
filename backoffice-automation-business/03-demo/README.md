# Month-End Chase System — Working Demonstration

**Demonstration project using synthetic data; not a claim about a real client.**

This is a genuinely functional model of the productized service: an automated
document-tracking and reminder system for a fictional bookkeeping firm
("Harborview Bookkeeping") with 30 synthetic clients whose June 2026 documents
arrive messy — missing, late, duplicated, misnamed, wrong format, unicode
names, empty uploads, and intake-log errors.

## Quick start

```bash
python3 src/generate_synthetic_data.py   # writes data/ (synthetic roster + files)
python3 src/chase.py run config.json     # reconciles and writes output/
open output/dashboard.html               # visual summary
```

No dependencies beyond Python 3 standard library. Re-running is safe
(idempotent); previous outputs are backed up automatically to `backups/`.
`python3 src/chase.py rollback config.json` restores the last backup.

## What it produces

| Output | Purpose |
|---|---|
| `output/status_tracker.csv` | One row per client × required document: RECEIVED / RECEIVED_LATE / MISSING / OVERDUE / WRONG_FORMAT, due date, days overdue |
| `output/exceptions.csv` | Everything a human must look at, with severity and a plain-English action |
| `output/reminders/*.txt` | Tiered reminder email drafts (gentle → firm → escalation). **Drafts only — nothing is ever auto-sent** |
| `output/dashboard.html` | Self-contained status dashboard (KPIs + item table + exceptions) |
| `output/audit_log.csv` | Append-only record of every run |

## Failure and exception paths demonstrated

Duplicate files, wrong file format, empty (0-byte) upload, file not in intake
log, log entry with no file, unreadable date in log, ambiguous filename
matching two clients, unknown document type, document from an inactive client,
unexpected document not on the client's list, client with no email address,
unknown required-doc type in the roster. Each produces a specific row in
`exceptions.csv` — the system never guesses silently.

## Production variants

- **Google Workspace (primary):** `apps_script/Code.gs` + `apps_script/INSTALL.md` — same logic inside the client's own Google Sheet, reminder drafts created in their Gmail.
- **Microsoft 365:** same data model in Excel + Power Automate/Outlook drafts (built per engagement).
- The Python engine itself is also handover-able for firms comfortable running a script.

## Documentation

- `docs/user-guide.md` — how a nontechnical operator runs the weekly cycle
- `docs/troubleshooting.md` — every error message and what to do
- `docs/backup-rollback.md` — backup and restore procedure
- `../04-testing/` — test plan, automated tests, and test report
