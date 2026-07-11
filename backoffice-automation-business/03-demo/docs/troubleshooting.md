# Troubleshooting Guide

## Fatal errors (the run stops, nothing is changed)

| Message starts with | Cause | Fix |
|---|---|---|
| `Config file not found` | Wrong folder or renamed config | Run from the demo folder; the command is `python3 src/chase.py run config.json` |
| `Config file ... is not valid JSON` | A stray comma/quote after editing | Undo your last edit, or restore config from your backup copy |
| `Config 'period' must look like YYYY-MM` | e.g. `2026-6` or `June` | Use two digits: `2026-06` |
| `Config 'as_of' must be a valid YYYY-MM-DD date` | e.g. `18/07/2026` | Use `2026-07-18` |
| `Client list not found` | `data/clients.csv` moved/renamed | Put it back or restore from backup |
| `Client list ... is empty` | File exists but has no rows | Re-paste the roster; the header row alone is not enough |
| `No backups found — nothing to roll back to` | Rollback before any successful run | Nothing to restore; just run normally |

## Exception rows (the run completes; these need a human)

| type | What happened | What to do |
|---|---|---|
| `UNMATCHED_FILE` | Filename didn't clearly identify one client | Add the file's row in `received_log.csv` with `client_hint` = the client_id, rerun |
| `UNKNOWN_DOC_TYPE` | Client recognized, document type not | Rename the file to include e.g. "bank statement", or add an alias in `config.json` |
| `WRONG_FORMAT` | e.g. a .docx where a .pdf/.csv is needed | Use the auto-generated reminder draft asking for a re-send |
| `DUPLICATE_FILE` | Two files for the same item | Check whether the second is a correction; delete the wrong one, rerun |
| `EMPTY_FILE` | 0-byte file (failed upload) | Ask the client to re-send; delete the empty file |
| `UNLOGGED_FILE` | File in folder, not in log | Add a log row so the received date is accurate |
| `LOG_FILE_NOT_FOUND` | Log row, no file | Find the file (checked the wrong folder? typo in name?) |
| `BAD_LOG_ROW` / `BAD_CLIENT_ROW` | Unreadable date, duplicate/missing IDs, unknown doc types | The message names the exact line — fix it, rerun |
| `MISSING_EMAIL` | Outstanding items but no address | Add the email in `clients.csv`, rerun |
| `INACTIVE_CLIENT_FILE` | An inactive client sent something | Reactivate them (`active` = yes) if they're back |
| `UNEXPECTED_DOC` | Client sent a doc not on their list | If they now have (say) a loan, add `loan_statement` to their `required_docs` |

## General rules

- **Rerunning is always safe.** Fix the input, run again; outputs are rebuilt from scratch and the previous version is backed up.
- **Never edit the files in `output/`** — they are overwritten on every run. Edit the inputs in `data/` instead.
- If the outputs ever look badly wrong: `python3 src/chase.py rollback config.json` restores the previous outputs, then contact support with the last lines of `output/audit_log.csv`.
