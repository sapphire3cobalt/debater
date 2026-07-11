# Back-Office Automation Business — Complete Build

A sale-ready, solo, productized-service business: **document-chase automation for small bookkeeping firms**, sold remotely from the Philippines to US/CA/UK/AU/NZ. Built 2026-07-11 from live market research through working demo, tests, and full sales/delivery machinery.

**The offer:** *We help bookkeeping firms with 3–15 staff eliminate the monthly scramble of chasing clients for missing documents by implementing an automated tracking and reminder system inside the firm's own Google Workspace or Microsoft 365, normally within 2 weeks, for a fixed $2,500 (pilot $750, audit $250).*

## Start here

1. **`START-HERE-TOMORROW.md`** — the first two days, hour by hour
2. **`ACTIONS-ONLY-YOU-CAN-DO.md`** — everything requiring a human, chronological
3. **`12-operating-manual.md`** — how to run this safely as a beginner

## Try the demo (2 commands, no dependencies)

```bash
cd 03-demo
python3 src/generate_synthetic_data.py && python3 src/chase.py run config.json
# then open output/dashboard.html
```

Tests: `python3 -m unittest discover -s 04-testing/tests` (32 cases, all passing).

## Map

| Folder | Contents |
|---|---|
| `01-research/` | Evidence log, 5-niche weighted scorecard, niche decision (with sources) |
| `02-offer/` | 5-workflow comparison, full productized offer definition |
| `03-demo/` | **Working system**: engine, synthetic 30-client dataset, dashboard, reminder drafts, exception report, audit log, Apps Script production variant, user/troubleshooting/rollback guides |
| `04-testing/` | Test plan, 32-test automated suite, test report (bugs found & fixed, limitations) |
| `05-pricing/` | Pricing + unit economics; interactive ROI calculator (`roi_calculator.html`) |
| `06-case-study/` | Portfolio case study (clearly labeled synthetic) + 2-min and 5-min demo scripts |
| `07-sales-assets/` | Landing page (HTML + txt), bio/positioning, one-pager, capability statement, proposal, pilot offer, SOW + invoice templates, FAQ, objection handling, marketplace kit, discovery-call kit |
| `08-prospecting/` | ICP, **34 researched real prospects** (`prospects.csv`), directories, communities, daily process |
| `09-outreach/` | Full message set (cold → break-up → referral) + 10 personalized drafts (approval-gated) |
| `10-sales/` | Qualification, call scripts, red flags, price calculator rules, good/dangerous roleplays |
| `11-delivery/` | All 20 onboarding/delivery templates + pilot and standard schedules + AI-vs-human split |
| `12-operating-manual.md` · `13-execution-plan-30-60-90.md` | Operating manual · 30/60/90 plan with targets and stop/change criteria |

## Honesty rules baked throughout

Synthetic demo always labeled as such · no invented testimonials, clients, or experience · ROI shown as labeled-assumption formulas, never claimed results · reminder emails are drafts a human sends · no accounting/tax/legal advice — the service automates administration only · client data never enters AI tools without written authorization · SOW legal sections flagged for professional review.
