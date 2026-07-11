# Installing the Chase System in a client's Google Workspace

Everything runs inside the client's own Google account. No external server, no data leaves their Workspace, nothing is ever auto-sent.

## Prerequisites
- A Google account in the firm's Workspace (ask the firm to create `bookkeeping-ops@firmdomain.com` or use an existing shared account).
- Edit access to a new Google Sheet.

## Steps (about 30 minutes)

1. **Create the spreadsheet.** New Google Sheet named `Month-End Chase — <Firm Name>`.
2. **Create four tabs** with exactly these names and header rows:
   - `Clients`: `client_id | client_name | contact_name | email | required_docs | active | due_date_override`
     - `required_docs` is pipe-separated, e.g. `bank_statement|payroll_report`
   - `Received Log`: `filename | client_hint | received_date | source`
   - `Settings`: two columns `key | value` with rows: `period` (e.g. `2026-06`), `as_of` (e.g. `2026-07-18`), `due_day` (e.g. `10`), `firm_name`
   - The script creates `Status Tracker`, `Exceptions`, and `Audit Log` itself.
3. **Install the script.** Extensions → Apps Script → delete the placeholder → paste `Code.gs` → Save → close the editor → reload the spreadsheet. A **Chase System** menu appears.
4. **Authorize.** Run *1. Refresh status tracker* once; Google asks for permission (Sheets + Gmail drafts). Approve with the firm's account. This is the standard Google consent screen — walk the client through it on a call so they see exactly what is granted.
5. **Load real data.** Paste the client roster into `Clients`. Log incoming files in `Received Log` (or connect the firm's intake process — see user guide).
6. **Weekly cycle.** Menu → *1. Refresh status tracker* → review `Exceptions` → *2. Create reminder drafts in Gmail* → a human reviews and sends each draft from Gmail → Drafts.

## Uninstall / rollback
Extensions → Apps Script → delete the project. The spreadsheet and all data remain untouched. Revoke access at myaccount.google.com → Security → Third-party access.

## Notes
- Drafts are never sent automatically. Auto-send is deliberately not implemented in v1; if the firm wants it after a month of clean cycles, that is a scoped change request.
- The Microsoft 365 equivalent uses Excel + Power Automate (drafts via Outlook). Same data model; build on request.
