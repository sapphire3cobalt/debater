#!/usr/bin/env python3
"""Month-End Chase System — demo engine (synthetic data).

Reconciles documents a bookkeeping firm expects from its clients against
documents actually received, then produces:

  output/status_tracker.csv   one row per client x required document
  output/exceptions.csv       everything a human should look at
  output/reminders/*.txt      tiered reminder email drafts (never auto-sent)
  output/dashboard.html       self-contained visual summary
  output/audit_log.csv        append-only record of every run

Design rules: stdlib only, deterministic outputs for identical inputs
(idempotent), automatic backup of previous outputs before each run,
`rollback` restores the most recent backup. Exit code 0 = run completed
(business exceptions are normal and reported in exceptions.csv),
exit code 1 = fatal problem (bad config / unreadable inputs).
"""

import csv
import html
import json
import os
import re
import shutil
import sys
from datetime import date, datetime, timezone

FATAL = 1

STATUS_RECEIVED = "RECEIVED"
STATUS_RECEIVED_LATE = "RECEIVED_LATE"
STATUS_MISSING = "MISSING"          # not received, not yet due
STATUS_OVERDUE = "OVERDUE"          # not received, past due
STATUS_WRONG_FORMAT = "WRONG_FORMAT"  # received but unusable format; still outstanding

OUTSTANDING = {STATUS_OVERDUE, STATUS_WRONG_FORMAT}


class FatalError(Exception):
    pass


# ---------------------------------------------------------------- config

def load_config(path):
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    except FileNotFoundError:
        raise FatalError(f"Config file not found: {path}")
    except json.JSONDecodeError as e:
        raise FatalError(f"Config file {path} is not valid JSON: {e}")

    required = ["period", "as_of", "due_day_of_following_month", "data_dir",
                "output_dir", "backup_dir", "reminder_tiers", "doc_types"]
    missing = [k for k in required if k not in cfg]
    if missing:
        raise FatalError(f"Config is missing required keys: {', '.join(missing)}")
    if not re.fullmatch(r"\d{4}-\d{2}", cfg["period"]):
        raise FatalError(f"Config 'period' must look like YYYY-MM, got: {cfg['period']!r}")
    parse_date(cfg["as_of"], strict=True,
               err=f"Config 'as_of' must be a valid YYYY-MM-DD date, got: {cfg['as_of']!r}")
    if not cfg["doc_types"]:
        raise FatalError("Config 'doc_types' must define at least one document type.")
    return cfg


def parse_date(value, strict=False, err=None):
    """Parse YYYY-MM-DD or MM/DD/YYYY. Returns date or None (raises if strict)."""
    value = (value or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    if strict:
        raise FatalError(err or f"Invalid date: {value!r}")
    return None


def period_label(cfg):
    """'2026-06' -> 'June 2026' for human-facing text."""
    year, month = (int(x) for x in cfg["period"].split("-"))
    return f"{date(year, month, 1):%B %Y}"


def days_phrase(n):
    return f"{n} day after due date" if n == 1 else f"{n} days after due date"


def default_due_date(cfg):
    year, month = (int(x) for x in cfg["period"].split("-"))
    month += 1
    if month == 13:
        month, year = 1, year + 1
    return date(year, month, int(cfg["due_day_of_following_month"]))


# ---------------------------------------------------------------- inputs

def normalize(text):
    """Lowercase, fold punctuation to spaces -> token-comparable string.
    Keeps unicode letters so 'Café Müller' matches 'café müller ...'."""
    return re.sub(r"[\W_]+", " ", (text or "").lower(), flags=re.UNICODE).strip()


def load_clients(path, cfg, exceptions):
    """Returns list of valid client dicts; bad rows become exceptions, not crashes."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    except FileNotFoundError:
        raise FatalError(f"Client list not found: {path}")
    if not rows:
        raise FatalError(f"Client list {path} is empty — nothing to track. "
                         "Add at least one client row and rerun.")

    known_docs = set(cfg["doc_types"])
    clients, seen_ids = [], set()
    for i, row in enumerate(rows, start=2):  # header is line 1
        cid = (row.get("client_id") or "").strip()
        name = (row.get("client_name") or "").strip()
        if not cid or not name:
            exceptions.append(exc("BAD_CLIENT_ROW", "error",
                                  f"clients.csv line {i}: client_id and client_name are required; row skipped."))
            continue
        if cid in seen_ids:
            exceptions.append(exc("BAD_CLIENT_ROW", "error",
                                  f"clients.csv line {i}: duplicate client_id {cid!r}; row skipped."))
            continue
        seen_ids.add(cid)

        req, unknown = [], []
        for d in (row.get("required_docs") or "").split("|"):
            d = d.strip()
            if not d:
                continue
            (req if d in known_docs else unknown).append(d)
        for d in unknown:
            exceptions.append(exc("BAD_CLIENT_ROW", "warning",
                                  f"Client {cid} ({name}): unknown document type {d!r} ignored. "
                                  f"Valid types: {', '.join(sorted(known_docs))}.", client_id=cid))
        active = (row.get("active") or "yes").strip().lower() not in ("no", "false", "0", "inactive")
        due_override = None
        if (row.get("due_date_override") or "").strip():
            due_override = parse_date(row["due_date_override"])
            if due_override is None:
                exceptions.append(exc("BAD_CLIENT_ROW", "warning",
                                      f"Client {cid}: unreadable due_date_override "
                                      f"{row['due_date_override']!r}; using the default due date.",
                                      client_id=cid))
        clients.append({
            "client_id": cid,
            "client_name": name,
            "contact_name": (row.get("contact_name") or "").strip(),
            "email": (row.get("email") or "").strip(),
            "required_docs": req,
            "active": active,
            "due_date_override": due_override,
            "name_tokens": set(t for t in normalize(name).split() if len(t) >= 4),
        })
    if not clients:
        raise FatalError(f"Client list {path} contained no usable rows — see exceptions for reasons.")
    return clients


def load_received(cfg, exceptions):
    """Merge the received-files folder with received_log.csv.

    The folder is the source of truth for existence; the log supplies
    received dates and client hints. Files not in the log fall back to the
    file's modified time (flagged). Log rows without a file are flagged.
    """
    folder = os.path.join(cfg["data_dir"], "received", cfg["period"])
    log_path = os.path.join(cfg["data_dir"], "received_log.csv")

    log = {}
    if os.path.exists(log_path):
        with open(log_path, encoding="utf-8-sig", newline="") as f:
            for i, row in enumerate(csv.DictReader(f), start=2):
                fname = (row.get("filename") or "").strip()
                if not fname:
                    exceptions.append(exc("BAD_LOG_ROW", "warning",
                                          f"received_log.csv line {i}: blank filename; row skipped."))
                    continue
                rdate = parse_date(row.get("received_date"))
                if rdate is None and (row.get("received_date") or "").strip():
                    exceptions.append(exc("BAD_LOG_ROW", "warning",
                                          f"received_log.csv line {i} ({fname}): unreadable date "
                                          f"{row['received_date']!r}; using the file's modified time instead.",
                                          filename=fname))
                log[fname] = {"received_date": rdate,
                              "client_hint": (row.get("client_hint") or "").strip(),
                              "source": (row.get("source") or "").strip()}

    files = []
    if os.path.isdir(folder):
        for fname in sorted(os.listdir(folder)):
            fpath = os.path.join(folder, fname)
            if not os.path.isfile(fpath):
                continue
            entry = log.get(fname)
            rdate = entry["received_date"] if entry else None
            if rdate is None:
                rdate = date.fromtimestamp(os.path.getmtime(fpath))
                if entry is None:
                    exceptions.append(exc("UNLOGGED_FILE", "warning",
                                          f"{fname}: found in the received folder but not in received_log.csv; "
                                          f"assumed received {rdate.isoformat()} from the file's modified time.",
                                          filename=fname))
            size = os.path.getsize(fpath)
            if size == 0:
                exceptions.append(exc("EMPTY_FILE", "error",
                                      f"{fname}: file is empty (0 bytes) — likely a failed upload. "
                                      "The item is still treated as outstanding.", filename=fname))
                continue
            files.append({"filename": fname, "size": size, "received_date": rdate,
                          "client_hint": (entry or {}).get("client_hint", ""),
                          "source": (entry or {}).get("source", "")})
    for fname in sorted(set(log) - {f["filename"] for f in files}):
        if not os.path.exists(os.path.join(folder, fname)):
            exceptions.append(exc("LOG_FILE_NOT_FOUND", "error",
                                  f"{fname}: listed in received_log.csv but the file is not in the "
                                  f"received folder. Check whether it was moved or misnamed.", filename=fname))
    return files


# ---------------------------------------------------------------- matching

def match_doc_type(norm_name, doc_types):
    """Longest alias found in the normalized filename wins."""
    best, best_len = None, 0
    for key, spec in doc_types.items():
        for alias in spec["aliases"] + [key.replace("_", " ")]:
            a = normalize(alias)
            if a and f" {a} " in f" {norm_name} " and len(a) > best_len:
                best, best_len = key, len(a)
    return best


def match_client(file, clients):
    """client_hint (exact client_id) wins; else best name-token overlap. Ties are ambiguous."""
    by_id = {c["client_id"]: c for c in clients}
    hint = file.get("client_hint", "")
    if hint:
        if hint in by_id:
            return by_id[hint], None
        return None, f"client_hint {hint!r} does not match any client_id"
    tokens = set(normalize(file["filename"]).split())
    scored = []
    for c in clients:
        score = len(c["name_tokens"] & tokens)
        if score:
            scored.append((score, c))
    if not scored:
        return None, "no client name recognized in the filename"
    scored.sort(key=lambda s: (-s[0], s[1]["client_id"]))
    if len(scored) > 1 and scored[0][0] == scored[1][0]:
        names = " / ".join(s[1]["client_name"] for s in scored[:3])
        return None, f"ambiguous — filename could belong to: {names}"
    return scored[0][1], None


# ---------------------------------------------------------------- reconcile

def exc(kind, severity, detail, client_id="", filename=""):
    return {"type": kind, "severity": severity, "client_id": client_id,
            "filename": filename, "detail": detail}


def reconcile(clients, files, cfg, exceptions):
    """Returns status rows (one per active client x required doc)."""
    doc_types = cfg["doc_types"]
    as_of = parse_date(cfg["as_of"], strict=True)
    default_due = default_due_date(cfg)
    active = [c for c in clients if c["active"]]
    by_id = {c["client_id"]: c for c in clients}

    # (client_id, doc_key) -> list of matched files
    matched = {}
    for f in files:
        client, why = match_client(f, active)
        if client is None:
            if f.get("client_hint") and f["client_hint"] in by_id and not by_id[f["client_hint"]]["active"]:
                exceptions.append(exc("INACTIVE_CLIENT_FILE", "warning",
                                      f"{f['filename']}: received for inactive client "
                                      f"{by_id[f['client_hint']]['client_name']} — confirm whether they are back.",
                                      client_id=f["client_hint"], filename=f["filename"]))
            else:
                exceptions.append(exc("UNMATCHED_FILE", "error",
                                      f"{f['filename']}: could not be matched to a client ({why}). "
                                      "File it manually and add a client_hint to received_log.csv.",
                                      filename=f["filename"]))
            continue
        doc = match_doc_type(normalize(f["filename"]), doc_types)
        if doc is None:
            exceptions.append(exc("UNKNOWN_DOC_TYPE", "error",
                                  f"{f['filename']}: matched to {client['client_name']} but the document "
                                  "type is not recognized. Rename the file or add an alias in config.json.",
                                  client_id=client["client_id"], filename=f["filename"]))
            continue
        if doc not in client["required_docs"]:
            exceptions.append(exc("UNEXPECTED_DOC", "warning",
                                  f"{f['filename']}: {client['client_name']} sent a "
                                  f"{doc_types[doc]['label']} but that document is not on their required list. "
                                  "Confirm whether their requirements changed.",
                                  client_id=client["client_id"], filename=f["filename"]))
            continue
        matched.setdefault((client["client_id"], doc), []).append(f)

    rows = []
    for c in sorted(active, key=lambda c: c["client_id"]):
        due = c["due_date_override"] or default_due
        for doc in c["required_docs"]:
            spec = doc_types[doc]
            hits = sorted(matched.get((c["client_id"], doc), []),
                          key=lambda f: (f["received_date"], f["filename"]))
            row = {"client_id": c["client_id"], "client_name": c["client_name"],
                   "doc_type": doc, "doc_label": spec["label"],
                   "due_date": due.isoformat(), "received_date": "", "filename": "",
                   "days_overdue": 0, "status": "", "note": ""}
            if not hits:
                if as_of > due:
                    row["status"] = STATUS_OVERDUE
                    row["days_overdue"] = (as_of - due).days
                else:
                    row["status"] = STATUS_MISSING
                    row["note"] = f"due {due.isoformat()}"
            else:
                first = hits[0]
                ext = os.path.splitext(first["filename"])[1].lower()
                row["received_date"] = first["received_date"].isoformat()
                row["filename"] = first["filename"]
                if ext not in [e.lower() for e in spec["allowed_extensions"]]:
                    row["status"] = STATUS_WRONG_FORMAT
                    row["days_overdue"] = max(0, (as_of - due).days)
                    row["note"] = (f"received as {ext or 'no extension'}; needs "
                                   f"{'/'.join(spec['allowed_extensions'])}")
                    exceptions.append(exc("WRONG_FORMAT", "error",
                                          f"{first['filename']}: {c['client_name']}'s {spec['label']} arrived as "
                                          f"{ext or 'a file with no extension'}; usable formats are "
                                          f"{', '.join(spec['allowed_extensions'])}. Ask for a re-send.",
                                          client_id=c["client_id"], filename=first["filename"]))
                elif first["received_date"] > due:
                    row["status"] = STATUS_RECEIVED_LATE
                    row["note"] = days_phrase((first["received_date"] - due).days)
                else:
                    row["status"] = STATUS_RECEIVED
                for extra in hits[1:]:
                    exceptions.append(exc("DUPLICATE_FILE", "warning",
                                          f"{extra['filename']}: duplicate {spec['label']} for "
                                          f"{c['client_name']} (kept {first['filename']}). "
                                          "Verify it is not a corrected version.",
                                          client_id=c["client_id"], filename=extra["filename"]))
            rows.append(row)
    return rows


# ---------------------------------------------------------------- reminders

def tier_for(days_overdue, cfg):
    for t in cfg["reminder_tiers"]:
        if t["min_days_overdue"] <= days_overdue <= t["max_days_overdue"]:
            return t["name"]
    return cfg["reminder_tiers"][-1]["name"]


TEMPLATES = {
    "gentle": (
        "Subject: {firm} — a few items for your {period} books\n\n"
        "Hi {contact},\n\n"
        "Hope things are going well. To finish your {period} bookkeeping we still need:\n\n{items}\n"
        "You can reply to this email with the files attached, or upload them the usual way.\n\n"
        "Thanks so much,\n{firm}\n"),
    "firm": (
        "Subject: {firm} — outstanding documents are holding up your {period} books\n\n"
        "Hi {contact},\n\n"
        "A quick nudge — we can't complete your {period} books until we receive:\n\n{items}\n"
        "If any of these are hard to get, reply and we'll figure out an alternative. "
        "Sending them this week keeps your reports on schedule.\n\n"
        "Best regards,\n{firm}\n"),
    "escalation": (
        "Subject: {firm} — action needed: {period} books are on hold\n\n"
        "Hi {contact},\n\n"
        "Your {period} bookkeeping is now on hold because we're missing:\n\n{items}\n"
        "Once these arrive we'll get your books finalized promptly. If something is "
        "blocking you, please call us — we'd rather help than keep emailing.\n\n"
        "Thank you,\n{firm}\n"),
}


def build_reminders(status_rows, clients, cfg, exceptions):
    """Returns {client_id: draft_text} for clients with outstanding items."""
    by_id = {c["client_id"]: c for c in clients}
    period = period_label(cfg)
    drafts = {}
    per_client = {}
    for r in status_rows:
        if r["status"] in OUTSTANDING:
            per_client.setdefault(r["client_id"], []).append(r)
    for cid in sorted(per_client):
        c = by_id[cid]
        items = per_client[cid]
        if not c["email"]:
            exceptions.append(exc("MISSING_EMAIL", "error",
                                  f"{c['client_name']} has outstanding items but no email address on file — "
                                  "no reminder was drafted. Add their email to clients.csv.", client_id=cid))
            continue
        tier = tier_for(max(i["days_overdue"] for i in items), cfg)
        lines = "".join(
            f"  - {i['doc_label']} for {period}"
            + (f" (please re-send: {i['note']})" if i["status"] == STATUS_WRONG_FORMAT else "")
            + "\n"
            for i in items)
        body = TEMPLATES[tier].format(firm=cfg.get("firm_name", "Your bookkeeping team"),
                                      contact=c["contact_name"] or c["client_name"],
                                      period=period, items=lines)
        drafts[cid] = f"To: {c['email']}\nTier: {tier}\n{body}"
    return drafts


# ---------------------------------------------------------------- outputs

def backup_outputs(cfg, run_id):
    out = cfg["output_dir"]
    if not os.path.isdir(out) or not os.listdir(out):
        return None
    dest = os.path.join(cfg["backup_dir"], run_id)
    n = 1
    while os.path.exists(dest):  # two runs in the same instant must not collide
        dest = os.path.join(cfg["backup_dir"], f"{run_id}-{n}")
        n += 1
    shutil.copytree(out, dest)
    backups = sorted(os.listdir(cfg["backup_dir"]))
    for old in backups[:-int(cfg.get("max_backups", 10))]:
        shutil.rmtree(os.path.join(cfg["backup_dir"], old))
    return dest


def rollback(cfg):
    bdir = cfg["backup_dir"]
    backups = sorted(os.listdir(bdir)) if os.path.isdir(bdir) else []
    if not backups:
        raise FatalError("No backups found — nothing to roll back to.")
    latest = os.path.join(bdir, backups[-1])
    out = cfg["output_dir"]
    if os.path.isdir(out):
        shutil.rmtree(out)
    shutil.copytree(latest, out)
    return backups[-1]


def write_csv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def write_dashboard(path, status_rows, exceptions, cfg):
    total = len(status_rows)
    counts = {}
    for r in status_rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    received = counts.get(STATUS_RECEIVED, 0) + counts.get(STATUS_RECEIVED_LATE, 0)
    outstanding = counts.get(STATUS_OVERDUE, 0) + counts.get(STATUS_WRONG_FORMAT, 0) + counts.get(STATUS_MISSING, 0)
    pct = round(100 * received / total) if total else 0
    colors = {STATUS_RECEIVED: "#1a7f37", STATUS_RECEIVED_LATE: "#7a6000",
              STATUS_MISSING: "#666", STATUS_OVERDUE: "#b42318", STATUS_WRONG_FORMAT: "#b42318"}

    def chip(status):
        return (f'<span style="background:{colors.get(status, "#666")};color:#fff;'
                f'padding:2px 8px;border-radius:10px;font-size:12px">{html.escape(status)}</span>')

    rows_html = "".join(
        f"<tr><td>{html.escape(r['client_name'])}</td><td>{html.escape(r['doc_label'])}</td>"
        f"<td>{chip(r['status'])}</td><td>{r['due_date']}</td><td>{r['received_date']}</td>"
        f"<td>{r['days_overdue'] or ''}</td><td>{html.escape(r['note'])}</td></tr>"
        for r in status_rows)
    exc_html = "".join(
        f"<tr><td>{html.escape(e['type'])}</td><td>{html.escape(e['severity'])}</td>"
        f"<td>{html.escape(e['detail'])}</td></tr>" for e in exceptions)

    def tile(label, value, color="#111"):
        return (f'<div style="flex:1;min-width:140px;background:#fff;border:1px solid #ddd;'
                f'border-radius:8px;padding:16px"><div style="font-size:28px;font-weight:700;'
                f'color:{color}">{value}</div><div style="color:#555;font-size:13px">{label}</div></div>')

    page = f"""<!doctype html><html><head><meta charset="utf-8">
<title>Month-End Chase — {html.escape(cfg['period'])}</title></head>
<body style="font-family:system-ui,sans-serif;background:#f5f6f8;margin:0;padding:24px">
<div style="max-width:1100px;margin:auto">
<h1 style="margin:0 0 4px">{html.escape(cfg.get('firm_name', ''))}</h1>
<p style="color:#555;margin:0 0 20px">Document status for period <b>{html.escape(cfg['period'])}</b>,
as of <b>{html.escape(cfg['as_of'])}</b>. Generated by the Month-End Chase System demo (synthetic data).</p>
<div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:24px">
{tile("Items expected", total)}
{tile("Received", received, "#1a7f37")}
{tile("Outstanding", outstanding, "#b42318")}
{tile("% complete", f"{pct}%")}
{tile("Exceptions to review", len(exceptions), "#7a6000")}
</div>
<h2 style="font-size:17px">Item status</h2>
<div style="overflow-x:auto;background:#fff;border:1px solid #ddd;border-radius:8px">
<table style="border-collapse:collapse;width:100%;font-size:14px">
<tr style="text-align:left;border-bottom:2px solid #ddd">
<th style="padding:8px">Client</th><th>Document</th><th>Status</th><th>Due</th>
<th>Received</th><th>Days overdue</th><th>Note</th></tr>{rows_html}</table></div>
<h2 style="font-size:17px">Exceptions</h2>
<div style="overflow-x:auto;background:#fff;border:1px solid #ddd;border-radius:8px">
<table style="border-collapse:collapse;width:100%;font-size:14px">
<tr style="text-align:left;border-bottom:2px solid #ddd">
<th style="padding:8px">Type</th><th>Severity</th><th>Detail</th></tr>{exc_html}</table></div>
<p style="color:#999;font-size:12px;margin-top:24px">Demonstration system using synthetic data —
not real client information.</p>
</div></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)


def append_audit(cfg, run_id, status_rows, exceptions, drafts, outcome, message):
    path = os.path.join(cfg["output_dir"], "audit_log.csv")
    fields = ["run_id", "timestamp_utc", "period", "as_of", "items_expected", "received",
              "received_late", "outstanding", "exceptions", "reminder_drafts", "outcome", "message"]
    counts = {}
    for r in status_rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    row = {"run_id": run_id,
           "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "period": cfg["period"], "as_of": cfg["as_of"],
           "items_expected": len(status_rows),
           "received": counts.get(STATUS_RECEIVED, 0),
           "received_late": counts.get(STATUS_RECEIVED_LATE, 0),
           "outstanding": sum(counts.get(s, 0) for s in
                              (STATUS_MISSING, STATUS_OVERDUE, STATUS_WRONG_FORMAT)),
           "exceptions": len(exceptions), "reminder_drafts": len(drafts),
           "outcome": outcome, "message": message}
    exists = os.path.exists(path)
    with open(path, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if not exists:
            w.writeheader()
        w.writerow(row)


# ---------------------------------------------------------------- run

def run(config_path):
    cfg = load_config(config_path)
    base = os.path.dirname(os.path.abspath(config_path))
    for key in ("data_dir", "output_dir", "backup_dir"):
        if not os.path.isabs(cfg[key]):
            cfg[key] = os.path.join(base, cfg[key])

    exceptions = []
    clients = load_clients(os.path.join(cfg["data_dir"], "clients.csv"), cfg, exceptions)
    files = load_received(cfg, exceptions)
    status_rows = reconcile(clients, files, cfg, exceptions)
    drafts = build_reminders(status_rows, clients, cfg, exceptions)
    exceptions.sort(key=lambda e: ({"error": 0, "warning": 1}.get(e["severity"], 2),
                                   e["type"], e["client_id"], e["filename"], e["detail"]))

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backed_up = backup_outputs(cfg, run_id)

    # Preserve the append-only audit log across output regeneration.
    audit_path = os.path.join(cfg["output_dir"], "audit_log.csv")
    old_audit = None
    if os.path.exists(audit_path):
        with open(audit_path, encoding="utf-8") as f:
            old_audit = f.read()
    if os.path.isdir(cfg["output_dir"]):
        shutil.rmtree(cfg["output_dir"])
    os.makedirs(os.path.join(cfg["output_dir"], "reminders"))
    if old_audit:
        with open(audit_path, "w", encoding="utf-8") as f:
            f.write(old_audit)

    write_csv(os.path.join(cfg["output_dir"], "status_tracker.csv"), status_rows,
              ["client_id", "client_name", "doc_type", "doc_label", "due_date",
               "received_date", "filename", "days_overdue", "status", "note"])
    write_csv(os.path.join(cfg["output_dir"], "exceptions.csv"), exceptions,
              ["type", "severity", "client_id", "filename", "detail"])
    for cid, text in sorted(drafts.items()):
        with open(os.path.join(cfg["output_dir"], "reminders", f"{cid}.txt"),
                  "w", encoding="utf-8") as f:
            f.write(text)
    write_dashboard(os.path.join(cfg["output_dir"], "dashboard.html"),
                    status_rows, exceptions, cfg)
    msg = f"ok; backup={'created' if backed_up else 'none-needed'}"
    append_audit(cfg, run_id, status_rows, exceptions, drafts, "SUCCESS", msg)

    outstanding = sum(1 for r in status_rows if r["status"] in
                      (STATUS_MISSING, STATUS_OVERDUE, STATUS_WRONG_FORMAT))
    print(f"Run {run_id} complete: {len(status_rows)} items tracked, "
          f"{outstanding} outstanding, {len(drafts)} reminder drafts, "
          f"{len(exceptions)} exceptions to review.")
    print(f"Outputs in: {cfg['output_dir']}")
    return {"status_rows": status_rows, "exceptions": exceptions, "drafts": drafts,
            "run_id": run_id, "cfg": cfg}


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "run"
    config_path = argv[2] if len(argv) > 2 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "config.json")
    try:
        if cmd == "run":
            run(config_path)
        elif cmd == "rollback":
            cfg = load_config(config_path)
            base = os.path.dirname(os.path.abspath(config_path))
            for key in ("output_dir", "backup_dir"):
                if not os.path.isabs(cfg[key]):
                    cfg[key] = os.path.join(base, cfg[key])
            restored = rollback(cfg)
            print(f"Rolled back outputs to backup {restored}.")
        else:
            print(f"Unknown command {cmd!r}. Usage: chase.py [run|rollback] [config.json]")
            return FATAL
    except FatalError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return FATAL
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
