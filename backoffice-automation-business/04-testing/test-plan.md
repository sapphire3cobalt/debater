# Phase 4 — Test Plan

**System under test:** Month-End Chase System demo engine (`03-demo/src/chase.py`) and its synthetic dataset.
**Method:** automated `unittest` suite (`tests/test_chase.py`, 32 cases) plus a manual end-to-end run of the full 30-client synthetic dataset with hand-verification of every planted scenario.

Run with:

```bash
cd backoffice-automation-business
python3 -m unittest discover -s 04-testing/tests -v
```

## Coverage map (brief requirement → test)

| Required test area | Automated test(s) |
|---|---|
| Normal inputs | `test_on_time_document_is_received`, full-dataset manual run |
| Missing values | `test_missing_document_is_overdue_with_reminder`, `test_missing_email_blocks_reminder_with_exception`, `test_bad_client_rows_skipped_with_exceptions` |
| Duplicate records | `test_duplicate_files_flagged_first_kept` (files), `test_bad_client_rows_skipped_with_exceptions` (duplicate client IDs) |
| Incorrect dates | `test_bad_log_date_falls_back_to_mtime`, `test_bad_due_date_override_uses_default`, `test_bad_as_of_is_fatal`, `test_bad_period_is_fatal` |
| Incorrect file formats | `test_wrong_format_flagged_and_still_outstanding` |
| Unusual characters | `test_unicode_names_and_filenames`, `test_outputs_are_valid_csv_and_html` (quotes/commas in names, HTML escaping) |
| Empty files | `test_empty_file_is_exception_and_outstanding` (0-byte upload), `test_empty_clients_file_is_fatal_and_clear` |
| Very large values | `test_large_roster_1000_clients` (1,000 clients — >3× contract scope cap) |
| Repeat execution / idempotency | `test_idempotent_reruns` (byte-identical outputs, audit log appends) |
| Accidental duplicate submission | `test_duplicate_files_flagged_first_kept` |
| Interrupted / failed operation | `test_failed_run_leaves_previous_outputs_untouched`, `test_cli_returns_error_code_on_fatal` |
| Backup and restoration | `test_backup_created_and_rollback_restores`, `test_backup_pruning_respects_max` |
| Clear error messages | `TestFatalErrors` asserts message content; every exception row carries a plain-English action |
| Matching correctness | `test_client_hint_beats_name_matching`, `test_ambiguous_filename_unmatched`, `test_unknown_doc_type_in_filename`, `test_inactive_client_file_flagged_and_not_tracked`, `test_unlogged_file_flagged_but_counted`, `test_log_entry_without_file` |
| Reminder tiers | `test_reminder_tiers_gentle_and_escalation`, `test_not_yet_due_is_missing_without_reminder` |

## Areas covered manually / by design rather than by automated test

- **Permissions failures:** not automatable in this environment (tests run as root, where POSIX permission checks don't apply). Behavior by design: any unreadable input raises `FatalError` with a named path, exit code 1, and previous outputs untouched (that preservation IS tested). Re-verify on the client's machine during delivery QA.
- **Formula preservation:** the demo outputs are generated CSV/HTML with no user formulas by design — inputs are never written, so nothing user-authored can be destroyed. In the Google Sheets production variant, only the script-owned tabs (`Status Tracker`, `Exceptions`, `Audit Log`) are cleared; this is on the delivery QA checklist per engagement.
- **Nontechnical usability of instructions:** checked by walkthrough of `docs/user-guide.md` against the actual commands and outputs (all commands copy-paste runnable; each exception message names its fix). Real-user validation happens in the pilot training session — flagged as a residual limitation below.
- **Apps Script variant:** logic mirrors the tested Python engine but Apps Script cannot execute in this environment; it must be smoke-tested in a real Google Sheet during each delivery (step included in the delivery QA checklist, `11-delivery/`).
