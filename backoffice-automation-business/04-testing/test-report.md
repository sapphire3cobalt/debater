# Phase 4 — Test Report

**Date:** 2026-07-11 · **Engine:** `03-demo/src/chase.py` · **Environment:** Python 3.11.15, Linux
**Result: PASS — 32/32 automated tests green, full-dataset manual verification correct.**

## Automated suite

```
python3 -m unittest discover -s 04-testing/tests
................................
Ran 32 tests — OK
```

## Manual end-to-end verification (30-client synthetic dataset)

Command: `python3 src/generate_synthetic_data.py && python3 src/chase.py run config.json`

Expected: 47 tracked items (active clients × required docs), 12 outstanding, 10 reminder drafts, 12 exceptions.
Actual: **exactly that**, and every planted scenario was verified by inspecting the outputs:

| Planted scenario | Expected behavior | Verified |
|---|---|---|
| 12 clients, all docs on time | RECEIVED, no exceptions | ✔ |
| C013 missing bank stmt (8 days over) | OVERDUE, **firm**-tier draft | ✔ |
| C014 two docs, due 07-01 (17 days) | OVERDUE ×2, **escalation** draft listing both | ✔ |
| C015 payroll, due 07-15 (3 days) | OVERDUE, **gentle** draft | ✔ |
| C016 duplicate bank statements | first kept, DUPLICATE_FILE warning | ✔ |
| C017 .docx bank statement | WRONG_FORMAT + re-send request in draft | ✔ |
| C018 "Café Müller GmbH" (unicode) | bank matched from unicode filename; cc OVERDUE with correct draft | ✔ |
| C019 "O'Brien & Sons" late file | RECEIVED_LATE, "4 days after due date" | ✔ |
| C020 no email on file | MISSING_EMAIL error, no draft | ✔ |
| C021 inactive client sent file | INACTIVE_CLIENT_FILE warning, not tracked | ✔ |
| C022 0-byte upload | EMPTY_FILE error, item stays OVERDUE, draft created | ✔ |
| C023 file not in intake log | UNLOGGED_FILE warning, mtime fallback | ✔ |
| C024 log row, file absent | LOG_FILE_NOT_FOUND error, item OVERDUE | ✔ |
| C025/C026 ambiguous "harbor" file | UNMATCHED_FILE naming both candidates; both items OVERDUE | ✔ |
| C027 "utility bill" (unknown type) | UNKNOWN_DOC_TYPE error | ✔ |
| C029 "July 5th" date in log | BAD_LOG_ROW warning, mtime fallback | ✔ |
| C030 unknown required doc "badgers" | BAD_CLIENT_ROW warning, other docs still tracked | ✔ |
| C003 sent an unrequested payroll report | UNEXPECTED_DOC warning | ✔ |
| Re-run of engine | identical tracker/exceptions, audit log +1 row, backup created | ✔ |

## Bugs found and fixed during testing

1. **Doc-type misclassification via alias overlap** — "loan statement" / "visa statement" matched `bank_statement` because the alias "statement" outranked the shorter specific alias. Fixed by adding full-phrase aliases so longest-match wins (config change); regression covered by the full-dataset check (C012's three documents classify correctly).
2. **Backup-folder collision on rapid re-runs** — run IDs had 1-second granularity; two runs in the same second crashed on `copytree`. Fixed with microsecond run IDs plus an existence-check suffix. Covered by `test_backup_pruning_respects_max` (6 back-to-back runs).
3. **Unicode client names never matched** — original normalizer stripped non-ASCII letters, so "Café Müller" could not match its own filename. Fixed with a unicode-aware normalizer; covered by `test_unicode_names_and_filenames`.

## Remaining limitations (disclosed to prospects; also in the case study)

- **Filename-based matching needs conventions.** Files that name neither the client nor a known document type are routed to the exception queue, not guessed. During delivery this is mitigated with the `client_hint` column and per-firm alias tuning; expect a short tuning period in week 1.
- **Date fallback uses file-modified time** when the intake log is missing/unreadable — accurate only if files land in the folder the day they arrive. The log is the reliable path; the fallback exists so nothing is silently dropped.
- **The Apps Script variant is logic-mirrored, not machine-tested here.** It is smoke-tested inside a real Google Sheet as a mandatory delivery-QA step on every engagement.
- **Received ≠ correct.** The system verifies presence, format, and timing of documents — a human still reviews content. This is stated in every sales document; the service never claims to eliminate review.

**Final status: READY FOR DEMONSTRATION.**
