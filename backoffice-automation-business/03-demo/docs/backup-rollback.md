# Backup & Rollback Procedure

## What is backed up automatically

Before every run, the entire previous `output/` folder (tracker, exceptions, reminders, dashboard, audit log) is copied to `backups/<run-id>/`. The last 10 runs are kept; older backups are pruned automatically.

Your **input data** (`data/clients.csv`, `data/received_log.csv`, received files) is never modified by the system — it only reads them. Still, keep them inside a synced/backed-up folder (Google Drive, OneDrive, Dropbox), which gives you file-version history for free.

## Restoring outputs

```bash
python3 src/chase.py rollback config.json
```

replaces the current `output/` with the most recent backup. To restore an older run, copy the folder manually: `cp -r backups/<run-id>/. output/`.

## Restoring inputs

Use your cloud storage's version history (Drive/OneDrive/Dropbox: right-click → Version history / Manage versions). This is covered in handover training.

## Monthly archive (recommended, 1 minute)

After the month is fully closed, zip the month: outputs + the `data/received/<period>/` folder, and store it in the firm's archive drive. This is the audit trail for "what did we chase, when."

## In the Google Sheets production version

Google Sheets has built-in version history (File → Version history) covering every tab including the audit log; the Apps Script writes an `Audit Log` tab identical in spirit to `audit_log.csv`. No extra backup mechanism is needed, but the same monthly-archive habit (File → Download → xlsx into the archive drive) is recommended.
