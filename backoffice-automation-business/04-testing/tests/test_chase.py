#!/usr/bin/env python3
"""Automated test suite for the Month-End Chase System demo engine.

Run from the repo:
    cd backoffice-automation-business
    python3 -m unittest discover -s 04-testing/tests -v
"""

import csv
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "03-demo", "src"))
sys.path.insert(0, SRC)

import chase  # noqa: E402

BASE_CONFIG = {
    "firm_name": "Testfirm",
    "period": "2026-06",
    "as_of": "2026-07-18",
    "due_day_of_following_month": 10,
    "data_dir": "data",
    "output_dir": "output",
    "backup_dir": "backups",
    "max_backups": 3,
    "reminder_tiers": [
        {"name": "gentle", "min_days_overdue": 0, "max_days_overdue": 5},
        {"name": "firm", "min_days_overdue": 6, "max_days_overdue": 12},
        {"name": "escalation", "min_days_overdue": 13, "max_days_overdue": 99999},
    ],
    "doc_types": {
        "bank_statement": {"label": "Bank statement",
                           "aliases": ["bank statement", "bank stmt", "statement"],
                           "allowed_extensions": [".pdf", ".csv"]},
        "payroll_report": {"label": "Payroll report",
                           "aliases": ["payroll"],
                           "allowed_extensions": [".pdf", ".csv"]},
    },
}

CLIENT_FIELDS = ["client_id", "client_name", "contact_name", "email",
                 "required_docs", "active", "due_date_override", "notes"]


class Harness(unittest.TestCase):
    """Creates an isolated workspace per test."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="chase_test_")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.received_dir = os.path.join(self.dir, "data", "received", "2026-06")
        os.makedirs(self.received_dir)
        self.config_path = os.path.join(self.dir, "config.json")
        self.write_config(BASE_CONFIG)

    def write_config(self, cfg):
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f)

    def write_clients(self, rows):
        with open(os.path.join(self.dir, "data", "clients.csv"), "w",
                  encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CLIENT_FIELDS)
            w.writeheader()
            w.writerows(rows)

    def write_log(self, rows):
        with open(os.path.join(self.dir, "data", "received_log.csv"), "w",
                  encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["filename", "client_hint", "received_date", "source"])
            w.writerows(rows)

    def write_file(self, name, content="synthetic placeholder\n"):
        with open(os.path.join(self.received_dir, name), "w", encoding="utf-8") as f:
            f.write(content)

    def client(self, cid="C001", name="Acme Widgets", email="a@example.com",
               docs="bank_statement", active="yes", override="", contact="Al"):
        return {"client_id": cid, "client_name": name, "contact_name": contact,
                "email": email, "required_docs": docs, "active": active,
                "due_date_override": override, "notes": ""}

    def run_engine(self):
        with redirect_stdout(io.StringIO()):
            return chase.run(self.config_path)

    def statuses(self, result):
        return {(r["client_id"], r["doc_type"]): r["status"] for r in result["status_rows"]}

    def exc_types(self, result):
        return [e["type"] for e in result["exceptions"]]


class TestNormalOperation(Harness):
    def test_on_time_document_is_received(self):
        self.write_clients([self.client()])
        self.write_log([["acme widgets bank statement june.pdf", "", "2026-07-05", "email"]])
        self.write_file("acme widgets bank statement june.pdf")
        r = self.run_engine()
        self.assertEqual(self.statuses(r)[("C001", "bank_statement")], "RECEIVED")
        self.assertEqual(r["exceptions"], [])
        self.assertEqual(r["drafts"], {})

    def test_missing_document_is_overdue_with_reminder(self):
        self.write_clients([self.client()])
        self.write_log([])
        r = self.run_engine()
        row = r["status_rows"][0]
        self.assertEqual(row["status"], "OVERDUE")
        self.assertEqual(row["days_overdue"], 8)  # as_of 07-18 vs due 07-10
        self.assertIn("C001", r["drafts"])
        self.assertIn("Tier: firm", r["drafts"]["C001"])

    def test_not_yet_due_is_missing_without_reminder(self):
        self.write_clients([self.client(override="2026-07-25")])
        self.write_log([])
        r = self.run_engine()
        self.assertEqual(r["status_rows"][0]["status"], "MISSING")
        self.assertEqual(r["drafts"], {})

    def test_late_arrival_is_received_late(self):
        self.write_clients([self.client()])
        self.write_log([["acme widgets bank statement.pdf", "", "2026-07-14", "email"]])
        self.write_file("acme widgets bank statement.pdf")
        r = self.run_engine()
        self.assertEqual(r["status_rows"][0]["status"], "RECEIVED_LATE")

    def test_reminder_tiers_gentle_and_escalation(self):
        self.write_clients([
            self.client(cid="C001", name="Gentle Corp", override="2026-07-15"),
            self.client(cid="C002", name="Escalate Corp", email="e@example.com",
                        override="2026-07-01"),
        ])
        self.write_log([])
        r = self.run_engine()
        self.assertIn("Tier: gentle", r["drafts"]["C001"])
        self.assertIn("Tier: escalation", r["drafts"]["C002"])

    def test_client_hint_beats_name_matching(self):
        self.write_clients([self.client(cid="C001", name="Harbor Freight"),
                            self.client(cid="C002", name="Harbor Cafe", email="b@example.com")])
        self.write_log([["harbor bank statement.pdf", "C002", "2026-07-05", "email"]])
        self.write_file("harbor bank statement.pdf")
        r = self.run_engine()
        s = self.statuses(r)
        self.assertEqual(s[("C002", "bank_statement")], "RECEIVED")
        self.assertEqual(s[("C001", "bank_statement")], "OVERDUE")


class TestDirtyInputs(Harness):
    def test_duplicate_files_flagged_first_kept(self):
        self.write_clients([self.client()])
        self.write_log([["acme widgets bank statement.pdf", "", "2026-07-05", "email"],
                        ["acme widgets bank stmt v2.pdf", "", "2026-07-06", "email"]])
        self.write_file("acme widgets bank statement.pdf")
        self.write_file("acme widgets bank stmt v2.pdf")
        r = self.run_engine()
        self.assertEqual(r["status_rows"][0]["status"], "RECEIVED")
        self.assertEqual(r["status_rows"][0]["filename"], "acme widgets bank statement.pdf")
        self.assertIn("DUPLICATE_FILE", self.exc_types(r))

    def test_wrong_format_flagged_and_still_outstanding(self):
        self.write_clients([self.client()])
        self.write_log([["acme widgets bank statement.docx", "", "2026-07-05", "email"]])
        self.write_file("acme widgets bank statement.docx")
        r = self.run_engine()
        self.assertEqual(r["status_rows"][0]["status"], "WRONG_FORMAT")
        self.assertIn("WRONG_FORMAT", self.exc_types(r))
        self.assertIn("re-send", r["drafts"]["C001"])

    def test_empty_file_is_exception_and_outstanding(self):
        self.write_clients([self.client()])
        self.write_log([["acme widgets bank statement.pdf", "", "2026-07-05", "email"]])
        self.write_file("acme widgets bank statement.pdf", content="")
        r = self.run_engine()
        self.assertIn("EMPTY_FILE", self.exc_types(r))
        self.assertEqual(r["status_rows"][0]["status"], "OVERDUE")

    def test_bad_log_date_falls_back_to_mtime(self):
        self.write_clients([self.client()])
        self.write_log([["acme widgets bank statement.pdf", "", "July 5th", "email"]])
        self.write_file("acme widgets bank statement.pdf")
        r = self.run_engine()
        self.assertIn("BAD_LOG_ROW", self.exc_types(r))
        self.assertIn(r["status_rows"][0]["status"], ("RECEIVED", "RECEIVED_LATE"))

    def test_log_entry_without_file(self):
        self.write_clients([self.client()])
        self.write_log([["ghost.pdf", "", "2026-07-05", "email"]])
        r = self.run_engine()
        self.assertIn("LOG_FILE_NOT_FOUND", self.exc_types(r))

    def test_unlogged_file_flagged_but_counted(self):
        self.write_clients([self.client()])
        self.write_log([])
        self.write_file("acme widgets bank statement.pdf")
        r = self.run_engine()
        self.assertIn("UNLOGGED_FILE", self.exc_types(r))
        self.assertIn(r["status_rows"][0]["status"], ("RECEIVED", "RECEIVED_LATE"))

    def test_ambiguous_filename_unmatched(self):
        self.write_clients([self.client(cid="C001", name="Harbor Freight"),
                            self.client(cid="C002", name="Harbor Cafe", email="b@example.com")])
        self.write_log([["harbor bank statement.pdf", "", "2026-07-05", "email"]])
        self.write_file("harbor bank statement.pdf")
        r = self.run_engine()
        self.assertIn("UNMATCHED_FILE", self.exc_types(r))
        detail = [e for e in r["exceptions"] if e["type"] == "UNMATCHED_FILE"][0]["detail"]
        self.assertIn("ambiguous", detail)

    def test_unknown_doc_type_in_filename(self):
        self.write_clients([self.client()])
        self.write_log([["acme widgets utility bill.pdf", "", "2026-07-05", "email"]])
        self.write_file("acme widgets utility bill.pdf")
        r = self.run_engine()
        self.assertIn("UNKNOWN_DOC_TYPE", self.exc_types(r))

    def test_inactive_client_file_flagged_and_not_tracked(self):
        self.write_clients([self.client(active="no")])
        self.write_log([["acme widgets bank statement.pdf", "C001", "2026-07-05", "email"]])
        self.write_file("acme widgets bank statement.pdf")
        r = self.run_engine()
        self.assertIn("INACTIVE_CLIENT_FILE", self.exc_types(r))
        self.assertEqual(r["status_rows"], [])

    def test_missing_email_blocks_reminder_with_exception(self):
        self.write_clients([self.client(email="")])
        self.write_log([])
        r = self.run_engine()
        self.assertIn("MISSING_EMAIL", self.exc_types(r))
        self.assertEqual(r["drafts"], {})

    def test_unicode_names_and_filenames(self):
        self.write_clients([self.client(name="Café Müller GmbH", contact="Änne")])
        self.write_log([["café müller bank statement juni.pdf", "", "2026-07-05", "email"]])
        self.write_file("café müller bank statement juni.pdf")
        r = self.run_engine()
        self.assertEqual(r["status_rows"][0]["status"], "RECEIVED")

    def test_bad_client_rows_skipped_with_exceptions(self):
        self.write_clients([
            self.client(cid="", name="No ID Co"),                       # missing id
            self.client(cid="C001", name="Acme Widgets"),
            self.client(cid="C001", name="Dup Id Co", email="d@example.com"),  # duplicate id
            self.client(cid="C002", name="Odd Docs Co", email="o@example.com",
                        docs="bank_statement|badgers"),                 # unknown doc type
        ])
        self.write_log([])
        r = self.run_engine()
        kinds = self.exc_types(r)
        self.assertEqual(kinds.count("BAD_CLIENT_ROW"), 3)
        ids = {row["client_id"] for row in r["status_rows"]}
        self.assertEqual(ids, {"C001", "C002"})
        # unknown doc ignored but valid doc still tracked
        self.assertIn(("C002", "bank_statement"), self.statuses(r))

    def test_bad_due_date_override_uses_default(self):
        self.write_clients([self.client(override="soon")])
        self.write_log([])
        r = self.run_engine()
        self.assertIn("BAD_CLIENT_ROW", self.exc_types(r))
        self.assertEqual(r["status_rows"][0]["due_date"], "2026-07-10")


class TestFatalErrors(Harness):
    def assert_fatal(self, fragment):
        with self.assertRaises(chase.FatalError) as ctx:
            self.run_engine()
        self.assertIn(fragment, str(ctx.exception))

    def test_empty_clients_file_is_fatal_and_clear(self):
        self.write_clients([])
        self.write_log([])
        self.assert_fatal("empty")

    def test_missing_clients_file_is_fatal(self):
        self.write_log([])
        self.assert_fatal("Client list not found")

    def test_invalid_config_json_is_fatal(self):
        with open(self.config_path, "w") as f:
            f.write("{not json")
        self.assert_fatal("not valid JSON")

    def test_bad_period_is_fatal(self):
        cfg = dict(BASE_CONFIG, period="June 2026")
        self.write_config(cfg)
        self.assert_fatal("YYYY-MM")

    def test_bad_as_of_is_fatal(self):
        cfg = dict(BASE_CONFIG, as_of="18/07/2026")
        self.write_config(cfg)
        self.assert_fatal("as_of")

    def test_missing_config_key_is_fatal(self):
        cfg = {k: v for k, v in BASE_CONFIG.items() if k != "doc_types"}
        self.write_config(cfg)
        self.assert_fatal("doc_types")

    def test_cli_returns_error_code_on_fatal(self):
        self.write_clients([])
        self.write_log([])
        with redirect_stdout(io.StringIO()):
            code = chase.main(["chase.py", "run", self.config_path])
        self.assertEqual(code, 1)

    def test_failed_run_leaves_previous_outputs_untouched(self):
        self.write_clients([self.client()])
        self.write_log([])
        self.run_engine()
        tracker = os.path.join(self.dir, "output", "status_tracker.csv")
        with open(tracker) as f:
            before = f.read()
        os.remove(os.path.join(self.dir, "data", "clients.csv"))  # make next run fatal
        with self.assertRaises(chase.FatalError):
            self.run_engine()
        with open(tracker) as f:
            self.assertEqual(f.read(), before)


class TestRobustness(Harness):
    def test_idempotent_reruns(self):
        self.write_clients([self.client(), self.client(cid="C002", name="Beta LLC",
                                                       email="b@example.com")])
        self.write_log([["acme widgets bank statement.pdf", "", "2026-07-05", "email"]])
        self.write_file("acme widgets bank statement.pdf")
        self.run_engine()
        out = os.path.join(self.dir, "output")
        with open(os.path.join(out, "status_tracker.csv")) as f:
            tracker1 = f.read()
        with open(os.path.join(out, "exceptions.csv")) as f:
            exc1 = f.read()
        self.run_engine()
        with open(os.path.join(out, "status_tracker.csv")) as f:
            self.assertEqual(f.read(), tracker1)
        with open(os.path.join(out, "exceptions.csv")) as f:
            self.assertEqual(f.read(), exc1)
        with open(os.path.join(out, "audit_log.csv")) as f:
            self.assertEqual(len(f.readlines()), 3)  # header + 2 runs

    def test_backup_created_and_rollback_restores(self):
        self.write_clients([self.client()])
        self.write_log([])
        self.run_engine()
        tracker = os.path.join(self.dir, "output", "status_tracker.csv")
        with open(tracker) as f:
            v1 = f.read()
        # second run with changed data
        self.write_log([["acme widgets bank statement.pdf", "", "2026-07-05", "email"]])
        self.write_file("acme widgets bank statement.pdf")
        self.run_engine()
        with open(tracker) as f:
            self.assertNotEqual(f.read(), v1)
        cfg = dict(BASE_CONFIG)
        cfg["output_dir"] = os.path.join(self.dir, "output")
        cfg["backup_dir"] = os.path.join(self.dir, "backups")
        chase.rollback(cfg)
        with open(tracker) as f:
            self.assertEqual(f.read(), v1)

    def test_backup_pruning_respects_max(self):
        self.write_clients([self.client()])
        self.write_log([])
        for _ in range(6):
            self.run_engine()
        backups = os.listdir(os.path.join(self.dir, "backups"))
        self.assertLessEqual(len(backups), BASE_CONFIG["max_backups"])

    def test_large_roster_1000_clients(self):
        rows = [self.client(cid=f"C{i:04d}", name=f"Client Number {i} LLC",
                            email=f"c{i}@example.com") for i in range(1000)]
        self.write_clients(rows)
        self.write_log([])
        r = self.run_engine()
        self.assertEqual(len(r["status_rows"]), 1000)
        self.assertEqual(len(r["drafts"]), 1000)

    def test_outputs_are_valid_csv_and_html(self):
        self.write_clients([self.client(name='Quote "Heavy", Inc')])
        self.write_log([])
        self.run_engine()
        out = os.path.join(self.dir, "output")
        with open(os.path.join(out, "status_tracker.csv"), newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows[0]["client_name"], 'Quote "Heavy", Inc')
        with open(os.path.join(out, "dashboard.html")) as f:
            html_text = f.read()
        self.assertIn("Quote &quot;Heavy&quot;, Inc", html_text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
