# Case Study — Month-End Chase System

> ## ⚠️ Demonstration project using synthetic data; not a claim about a real client.
> "Harborview Bookkeeping" and all 30 of its clients are fictional. Every file, name, and email in this study was generated for demonstration. It exists to show exactly what the system does — the mechanics are real and the code is inspectable; the firm is not.

## The situation (fictional, but modeled on documented industry patterns)

Harborview Bookkeeping: 6 staff, ~30 monthly bookkeeping clients (the production system handles up to 300), on QuickBooks Online and Google Workspace. Every month the same cycle: documents trickle in by email, portal, and WhatsApp; a senior bookkeeper keeps a mental list of who still owes what; follow-ups get written one at a time; some clients get asked twice for the same file, others never get asked; the month's books close late because two bank statements arrived on the 16th.

Industry sources describe exactly this pattern — the "client chase" as the top workflow blocker, with hours of non-billable follow-up per request round (see `01-research/niche-scorecard.md` for citations).

## The old workflow

1. Documents arrive across 3+ channels; whoever sees one saves it (or doesn't).
2. No single list of expected-vs-received. Status lives in people's heads and inbox searches.
3. Reminders written ad hoc — inconsistent tone, no escalation, no record of what was requested when.
4. Problems (wrong format, empty upload, mislabeled file) discovered weeks later at close time.

## The implemented system

One tracking workbook + one script inside the firm's own account:

- **Requirements matrix** — every client's monthly document list, one row each.
- **Automated reconciliation** — files dropped into the received folder (with a one-line intake log) are matched to client + document type; the tracker updates to RECEIVED / RECEIVED_LATE / MISSING / OVERDUE / WRONG_FORMAT.
- **Tiered reminder drafts** — gentle at first, firmer after a week, escalation after two — generated automatically, **sent only by a human**.
- **Exception report** — anything ambiguous (duplicate files, unreadable formats, files that match no client, empty uploads, missing email addresses) is queued for a person with a plain-English action. The system never guesses silently.
- **Audit log** — every run recorded: what was expected, received, outstanding.

## Demonstration results (synthetic month: June 2026, 30 clients, 47 expected documents)

| Metric | Value |
|---|---|
| Documents auto-reconciled correctly | 47/47 items tracked; 33 received (4 late), 12 outstanding |
| Reminder drafts generated | 10, at 3 escalation tiers, each listing exactly the missing items |
| Messy cases caught and routed to a human | 12 (duplicates, wrong format, empty upload, ambiguous filename, unknown doc type, intake-log errors, missing email, inactive client) |
| Human time for the whole cycle | Minutes to review the dashboard + exceptions and send drafts — versus item-by-item inbox archaeology |

*(These are outputs of running the demo on its synthetic dataset — reproducible with two commands; see `03-demo/README.md`. They are not client results.)*

## Before / after process map

**Before:** document arrives → someone maybe saves it → mental note → owner asks "did Maple & Main send their bank statement?" → inbox search → write reminder from scratch → repeat per client → close late.

**After:** document arrives → saved to received folder + one-line log entry → weekly run → dashboard shows all 30 clients at a glance → exceptions worked from a list → drafts reviewed and sent in one batch → audit trail kept.

## Time-saving model

Conservative formula and editable calculator in `05-pricing/` — prospects plug in their own client count and minutes-per-client. We do not state a dollar saving as fact for any real firm.

## Limitations (stated up front)

- Filename-based matching needs light naming conventions; unclear files go to the exception queue for a human (by design).
- The system verifies presence, format, and timing — not the *content* of documents. Review by the bookkeeper remains.
- Reminders are drafts; a person sends them. Auto-send is offered only after a clean first month, as a scoped change.

## Security & privacy approach

- Runs entirely inside the firm's own Google Workspace / Microsoft 365; no external server, no third-party data processor added.
- Demo and sales conversations use synthetic data only. Real client data is touched only after a signed agreement with a data-handling checklist (access-scoped account, least privilege, offboarding revocation — see `11-delivery/`).
- No client data is ever placed into AI tools without the firm's explicit written authorization.

## Deliverables recap

Requirements matrix · tracking sheet + dashboard · reconciliation automation · tiered reminder drafts · exception report · audit log · installation in the firm's account · team training (recorded) · user guide, troubleshooting guide, backup/rollback procedure · 30 days of fixes.

---

## Two-minute demo script (video or live)

1. **[0:00]** "Every bookkeeping firm I talk to loses hours every month chasing clients for bank statements and payroll reports. This is a working system that ends the guesswork. Everything you'll see is synthetic demo data — no real clients."
2. **[0:20]** Show the received-files folder: "Documents arrive messy — look: a duplicate, a Word doc where a PDF should be, a file that just says 'harbor bank statement' when two clients have Harbor in their name."
3. **[0:40]** Run the command / click Refresh. Show the dashboard: "47 expected documents, 33 in, 12 outstanding, and 12 things a human should look at — computed in seconds."
4. **[1:10]** Open a reminder draft: "For every client with missing items, a ready-to-send email — polite at 3 days, firmer at 8, escalation at 17. Nothing sends itself; your team reviews and clicks send."
5. **[1:35]** Show the exception report: "The messy stuff isn't guessed — it's queued with an action: this file is ambiguous, this one's an unreadable format, this client has no email on file."
6. **[1:50]** "It lives in your own Google or Microsoft account. Fixed price, two weeks, your team trained. If you want, I'll map your current chase process free of charge on a 15-minute call."

## Five-minute version (adds)

- **[+1 min]** The requirements matrix: how each client's document list is captured; adding a client is one row.
- **[+1 min]** A live failure: drop in an empty file and a misnamed file, re-run, show both appear as exceptions with instructions — "the system refuses to guess."
- **[+30 s]** The audit log: "every run recorded — who was chased for what, when. Useful when a client says 'you never asked me.'"
- **[+30 s]** Backup/rollback: re-run safety, previous outputs restorable with one command; in Sheets, native version history.
