#!/usr/bin/env python3
"""Generates the synthetic demo dataset for the Month-End Chase System.

Everything here is fictional: client names, contacts, and emails are invented,
and every "document" is a small text placeholder. The roster deliberately
includes messy real-world cases: missing documents at three overdue tiers,
duplicates, a wrong file format, unicode and punctuation in names, a late
arrival, a client with no email, an inactive client who sent a file, an empty
(0-byte) file, an unlogged file, a logged-but-missing file, an ambiguous
filename, an unknown document type, a bad date in the intake log, and an
unknown required-doc type in the roster.
"""

import csv
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
RECEIVED = os.path.join(DATA, "received", "2026-06")

PLACEHOLDER = ("Synthetic placeholder document created for the Month-End Chase "
               "System demonstration. Not a real client file.\n") * 3

# client_id, name, contact, email, required_docs, active, due_override
CLIENTS = [
    ("C001", "Anders Landscaping", "Rolf", "rolf@example.com", "bank_statement|credit_card_statement", "yes", ""),
    ("C002", "Bright Smile Dental", "Dana", "dana@example.com", "bank_statement|payroll_report", "yes", ""),
    ("C003", "Cedar Creek Yoga", "Ivy", "ivy@example.com", "bank_statement", "yes", ""),
    ("C004", "Dockside Seafood Grill", "Marco", "marco@example.com", "bank_statement|sales_report|payroll_report", "yes", ""),
    ("C005", "Evergreen Pet Care", "Tess", "tess@example.com", "bank_statement|credit_card_statement", "yes", ""),
    ("C006", "Fairway Auto Detailing", "Gus", "gus@example.com", "bank_statement", "yes", ""),
    ("C007", "Golden Gate Tutoring", "Priya", "priya@example.com", "bank_statement|receipts", "yes", ""),
    ("C008", "Hillside Coffee Roasters", "Noah", "noah@example.com", "bank_statement|sales_report", "yes", ""),
    ("C009", "Ironwood Fitness", "Bea", "bea@example.com", "bank_statement|payroll_report", "yes", ""),
    ("C010", "Juniper Floral Design", "Kim", "kim@example.com", "bank_statement|credit_card_statement", "yes", ""),
    ("C011", "Kite & Anchor Toys", "Sam", "sam@example.com", "bank_statement|sales_report", "yes", ""),
    ("C012", "Lakeshore Realty Group", "Vera", "vera@example.com", "bank_statement|credit_card_statement|loan_statement", "yes", ""),
    ("C013", "Maple & Main Bakery", "Luis", "luis@example.com", "bank_statement|sales_report", "yes", ""),
    ("C014", "Northstar HVAC", "Earl", "earl@example.com", "bank_statement|payroll_report", "yes", "2026-07-01"),
    ("C015", "Orchard Lane Daycare", "Fay", "fay@example.com", "bank_statement|payroll_report", "yes", "2026-07-15"),
    ("C016", "Pinnacle Legal Services", "Ada", "ada@example.com", "bank_statement", "yes", ""),
    ("C017", "Quarry Stone Masonry", "Hank", "hank@example.com", "bank_statement", "yes", ""),
    ("C018", "Café Müller GmbH", "Anneliese", "anneliese@example.com", "bank_statement|credit_card_statement", "yes", ""),
    ("C019", "O'Brien & Sons Plumbing", "Pat", "pat@example.com", "bank_statement", "yes", ""),
    ("C020", "Riverbend Catering", "Jo", "", "bank_statement", "yes", ""),
    ("C021", "Summit Ski Rentals", "Max", "max@example.com", "bank_statement", "no", ""),
    ("C022", "Trailhead Outfitters", "Ren", "ren@example.com", "bank_statement", "yes", ""),
    ("C023", "Umbrella Insurance Group", "Sol", "sol@example.com", "bank_statement", "yes", ""),
    ("C024", "Vista Point Photography", "Lena", "lena@example.com", "bank_statement", "yes", ""),
    ("C025", "Harbor Freight Logistics", "Cy", "cy@example.com", "bank_statement", "yes", ""),
    ("C026", "Blue Harbor Cafe", "Mia", "mia@example.com", "bank_statement|sales_report", "yes", ""),
    ("C027", "Willow & Sage Boutique", "Zoe", "zoe@example.com", "bank_statement", "yes", ""),
    ("C028", "Zenith Consulting", "Ray", "ray@example.com", "bank_statement", "yes", ""),
    ("C029", "Aspen Ridge Builders", "Ned", "ned@example.com", "bank_statement", "yes", ""),
    ("C030", "Beacon Hill Books", "Una", "una@example.com", "bank_statement|badgers|sales_report", "yes", ""),
]

# filename, client_hint, received_date, source, in_log, create_file, empty
FILES = [
    ("anders landscaping bank statement jun 2026.pdf", "", "2026-07-03", "email", True, True, False),
    ("anders landscaping cc statement jun.pdf", "", "2026-07-03", "email", True, True, False),
    ("bright smile dental bank stmt june.pdf", "", "2026-07-05", "portal", True, True, False),
    ("bright smile payroll report june.csv", "", "2026-07-05", "portal", True, True, False),
    ("cedar creek yoga bank statement 06-2026.pdf", "", "2026-07-02", "email", True, True, False),
    ("cedar creek yoga payroll june.pdf", "", "2026-07-02", "email", True, True, False),  # not on required list
    ("dockside seafood bank statement june.pdf", "", "2026-07-06", "email", True, True, False),
    ("dockside sales report june.xlsx", "", "2026-07-06", "email", True, True, False),
    ("dockside payroll june.csv", "", "2026-07-06", "email", True, True, False),
    ("evergreen pet care bank statement june.pdf", "", "2026-07-04", "email", True, True, False),
    ("evergreen pet care visa statement june.pdf", "", "2026-07-04", "email", True, True, False),
    ("fairway auto detailing bank statement jun2026.pdf", "", "2026-07-07", "whatsapp", True, True, False),
    ("golden gate tutoring bank statement june.pdf", "", "2026-07-03", "email", True, True, False),
    ("golden gate receipts june.zip", "", "2026-07-08", "email", True, True, False),
    ("hillside coffee bank statement.pdf", "", "2026-07-02", "portal", True, True, False),
    ("hillside coffee square sales june.csv", "", "2026-07-02", "portal", True, True, False),
    ("ironwood fitness bank statement.pdf", "", "2026-07-05", "email", True, True, False),
    ("ironwood fitness gusto payroll.csv", "", "2026-07-05", "email", True, True, False),
    ("juniper floral bank statement.pdf", "", "2026-07-06", "email", True, True, False),
    ("juniper floral amex statement.pdf", "", "2026-07-06", "email", True, True, False),
    ("kite anchor toys bank statement.pdf", "", "2026-07-04", "email", True, True, False),
    ("kite anchor toys shopify sales.csv", "", "2026-07-04", "email", True, True, False),
    ("lakeshore realty bank statement.pdf", "", "2026-07-03", "portal", True, True, False),
    ("lakeshore realty cc stmt.pdf", "", "2026-07-03", "portal", True, True, False),
    ("lakeshore realty loan statement.pdf", "", "2026-07-03", "portal", True, True, False),
    ("maple main bakery sales june.csv", "", "2026-07-05", "email", True, True, False),          # bank missing
    ("orchard lane daycare bank statement.pdf", "", "2026-07-05", "email", True, True, False),   # payroll missing
    ("pinnacle legal bank statement june.pdf", "", "2026-07-03", "email", True, True, False),
    ("pinnacle legal bank stmt june v2.pdf", "", "2026-07-05", "email", True, True, False),      # duplicate
    ("quarry stone masonry bank statement.docx", "", "2026-07-06", "email", True, True, False),  # wrong format
    ("café müller bank statement juni.pdf", "", "2026-07-04", "email", True, True, False),       # unicode
    ("obrien sons plumbing bank statement.pdf", "", "2026-07-14", "email", True, True, False),   # late
    ("summit ski rentals bank statement.pdf", "C021", "2026-07-05", "email", True, True, False), # inactive client
    ("trailhead outfitters bank statement.pdf", "", "2026-07-05", "email", True, True, True),    # empty file
    ("umbrella insurance group bank statement.pdf", "", "", "", False, True, False),             # not in log
    ("vista point photography bank statement.pdf", "", "2026-07-06", "email", True, False, False),  # log only
    ("harbor bank statement june.pdf", "", "2026-07-05", "email", True, True, False),            # ambiguous
    ("blue harbor cafe sales june.csv", "", "2026-07-05", "email", True, True, False),
    ("willow sage utility bill.pdf", "", "2026-07-06", "email", True, True, False),              # unknown doc type
    ("zenith consulting bank statement.pdf", "", "2026-07-16", "email", True, True, False),      # very late
    ("aspen ridge builders bank statement.pdf", "", "July 5th", "email", True, True, False),     # bad log date
    ("beacon hill books bank statement.pdf", "", "2026-07-06", "email", True, True, False),
    ("beacon hill books sales report.csv", "", "2026-07-06", "email", True, True, False),
]


def main():
    os.makedirs(RECEIVED, exist_ok=True)

    with open(os.path.join(DATA, "clients.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["client_id", "client_name", "contact_name", "email",
                    "required_docs", "active", "due_date_override", "notes"])
        for row in CLIENTS:
            w.writerow(list(row) + ["synthetic demo client"])

    with open(os.path.join(DATA, "received_log.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["filename", "client_hint", "received_date", "source"])
        for fname, hint, rdate, source, in_log, _create, _empty in FILES:
            if in_log:
                w.writerow([fname, hint, rdate, source])

    for fname, _hint, _rdate, _source, _in_log, create, empty in FILES:
        if not create:
            continue
        path = os.path.join(RECEIVED, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write("" if empty else PLACEHOLDER)

    print(f"Synthetic dataset written to {DATA}")
    print(f"  clients.csv: {len(CLIENTS)} clients")
    print(f"  received_log.csv + {sum(1 for x in FILES if x[5])} files in received/2026-06/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
