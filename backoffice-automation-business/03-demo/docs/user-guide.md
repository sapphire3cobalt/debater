# User Guide — Month-End Chase System (weekly cycle)

Written for a nontechnical operator. The whole cycle takes 10–20 minutes.

## The three files you own

1. **`data/clients.csv`** — the client roster. One row per client:
   - `client_id` — short unique code (C001, C002…). Never reuse a code.
   - `client_name`, `contact_name`, `email` — who the reminders go to. No email = no reminder (you'll be warned in Exceptions).
   - `required_docs` — what they must send every month, separated by `|`. Valid values: `bank_statement`, `credit_card_statement`, `payroll_report`, `sales_report`, `receipts`, `loan_statement` (extendable in `config.json`).
   - `active` — `yes` or `no`. Inactive clients are not chased.
   - `due_date_override` — leave blank for the standard due date; fill (YYYY-MM-DD) only for special arrangements.
2. **`data/received/<period>/`** — drop every incoming file here, named `<client name> <document type> <month>.pdf` (e.g. `maple main bakery bank statement june.pdf`). The name just needs the client's name and the document type in it.
3. **`data/received_log.csv`** — one row per incoming file: `filename, client_hint, received_date, source`. `client_hint` (the client_id) is optional but removes all guesswork — always fill it for clients with similar names.

## The weekly cycle

1. **Set the date.** In `config.json`, set `as_of` to today and check `period` is the month you're closing.
2. **Run it:** `python3 src/chase.py run config.json` (double-clickable shortcut provided at handover).
3. **Open `output/dashboard.html`.** Green = received, red = overdue.
4. **Work the Exceptions list first.** Each row says exactly what to do (re-file, ask for re-send, add an email address…). Errors before warnings.
5. **Review the reminder drafts** in `output/reminders/`. Each is a ready-to-send email with the right tone for how overdue the client is. Edit anything you like.
6. **Send them yourself** by copy-paste into your email (or, in the Google Sheets version, the drafts appear directly in Gmail → Drafts).

## Rules that keep you safe

- The system **never sends email by itself** and **never touches QuickBooks/Xero**.
- Re-running is always safe; every run backs up the previous outputs first.
- If anything looks wrong, stop and run `python3 src/chase.py rollback config.json`, then call support.

## Monthly rollover

At the start of a new month: change `period` in `config.json` (e.g. `2026-06` → `2026-07`), create the new folder `data/received/2026-07/`, and carry on. Prior months' outputs stay in your backups.
