# Phase 12 — Beginner Operating Manual

*Read once fully, then keep for reference. Everything here assumes zero prior business experience.*

## 1. What you're selling, in plain English

Bookkeeping firms need their customers to send documents (bank statements, payroll reports) every month. Customers forget. Firm staff waste hours nagging them and tracking who sent what — hours nobody pays for. You sell a **system** — a smart tracking sheet plus a small program inside the firm's own Google or Microsoft account — that knows what every customer owes, notices what arrived, and writes the nag emails automatically (a human still clicks send). You charge a fixed price to set it up ($2,500, or $750 for a small pilot) and optionally $200/month to keep it tuned.

You are selling **the outcome of a working system**, not your hours, not software, and *not* bookkeeping. Never do bookkeeping, tax, or accounting work — you're not licensed for it, and the SOW excludes it.

## 2. What happens from first message to final payment

1. You find a firm that fits (Phase 8 checklist) → send one personalized message (Phase 9) — **you approve every send**
2. They reply → 15-minute triage call (script in `10-sales/`)
3. Fit → they pick audit ($250) / pilot ($750) / full build ($2,500)
4. Paperwork: SOW signed, deposit invoiced and **received** before work starts
5. Delivery per `11-delivery/`: access → requirements → build → parallel run → acceptance tests → training → handover
6. Acceptance sign-off → final invoice → paid → 30-day fix window → optional support plan
7. Ask permission for an anonymized case study — your second sale gets easier

## 3. What you personally must do vs. delegate to AI

**Only you:** every call and every send; creating accounts (yours); verifying access setup; approving money things (invoices, refunds); the acceptance and training sessions; judging red flags; the honesty calls ("this isn't a fit").
**AI does (you verify):** research, drafts of all messages and documents, the code, test preparation, summaries of interviews, training decks, status updates, maintenance reports. **Rule: AI drafts, you decide.** Never send or ship anything you haven't read.

## 4. The ten terms you must understand

1. **Productized service** — fixed scope, fixed price, repeatable (opposite of hourly freelancing)
2. **Reconciliation** — comparing two lists (expected vs. received) and explaining every difference
3. **Exception** — an item the system won't guess about, queued for a human
4. **Idempotent** — safe to run twice; same inputs, same outputs (why reruns can't hurt)
5. **Acceptance criteria** — the written pass/fail list that defines "done" and triggers final payment
6. **SOW (statement of work)** — the contract describing exactly what's included/excluded
7. **Deposit / milestone** — money before work starts / money tied to defined progress
8. **Scope creep** — untracked extra requests eating your margin; antidote = change requests
9. **Loaded hourly cost** — wage + taxes + benefits + overhead (~1.35×); the number ROI math uses
10. **Audit trail** — the append-only log proving what happened when (your defense and theirs)

## 5. Most likely technical failures (and first moves)

Match rate low on real filenames → tune aliases + client_hints (expected in week 1, say so in advance) · client's list export is garbage → validate day 2, return it with specific gaps · Apps Script authorization confusion → walk the consent screen together on a call · client edits the output tabs and "breaks" it → outputs are regenerated, inputs are the truth; retrain · timezone bugs on due dates → always confirm the firm's timezone in Settings.

## 6. Most likely sales failures (and fixes)

Silence (normal — it's volume, not rejection; work the follow-up schedule) · demo dazzles but no close (you skipped quantifying *their* pain first — return to the three triage questions) · "too expensive" (you pitched before value; use the calculator with their numbers) · winning only price-shoppers (raise personalization quality, not discounts) · one prospect strings you along for weeks (cap at the day-14 direct question; a fast no beats a slow no).

## 7. When to stop the AI and investigate yourself

Any output naming a **real person/firm fact you didn't verify** · anything **legal, tax, or regulatory** (get a human professional) · money calculations going to a client (recompute by hand once) · code touching a **client's live environment** (run the test plan, no exceptions) · an outreach draft that **claims experience you don't have** — delete on sight · anything that feels confidently wrong: AI is fluent even when mistaken. **The rule: AI is your intern, not your partner. Interns don't sign, send, or ship.**

## 8. When to refuse a client

The five red-flag patterns in `10-sales/sales-process.md §3` (auto-blast demands, bookkeeping scope creep, no deposit, credential sharing, deception requests) — plus: you'd need data you're not equipped to protect (medical, trust accounts), or the person makes you dread the phone. Refusing is one polite paragraph; the roleplay shows the tone.

## 9. How to avoid damaging live data — the five commandments

1. Work on **copies** until acceptance day; parallel-run beside their existing process, never replacing it mid-month
2. The system **reads** inputs and **writes only its own outputs** — never modify their source files or accounting software
3. Backup before every destructive step; **know the rollback before you need it** (it's documented and tested)
4. Scoped account only — if you *can't* touch it, you *can't* break it
5. Any surprise in a live environment → stop, screenshot, tell the client, then investigate. Hiding beats disclosure zero times out of ten.

## 10. Backups and rollback (your own practice too)

Client side: `03-demo/docs/backup-rollback.md` is the procedure you hand over. Your side: this repo is the business — keep it pushed to GitHub; keep signed SOWs/invoices in a dedicated cloud folder with version history; keep the prospect CSV backed up. Weekly 5-minute check: is everything current?

## 11. Talking about your inexperience (memorize the stance)

Never volunteer a confession; never lie when asked. The line: **"This is a new specialized practice, and I've structured it so you don't have to take that on faith: a working demo you can inspect, written acceptance criteria, half the fee only on acceptance, and if I can't cure a miss in 14 days you don't owe the balance."** Philosophy degree, if it comes up: "my training is in making implicit rules explicit — that's most of what process automation is." No apologies, no overcompensation, no fake team ("we"), no purchased testimonials — the demo does the talking.

## 12. How to avoid becoming unpaid tech support forever

The 30-day window is **defects only** — things that contradict the signed requirements doc. Everything else has a price: matrix changes → support plan; new features → change request; "quick questions" beyond the second → "that's covered in the support plan — want me to switch it on?" Say it warmly and every time; the firms that push hardest respect it most. Every engagement ends with either an active support plan or a completed offboarding — never an ambiguous "call me if anything comes up."

## 13. Money & compliance basics (Philippines) — verify, don't improvise

**[Flagged for professional advice — see ACTIONS-ONLY-YOU]** Register as self-employed with the BIR before invoicing real clients (TIN, official receipts; the 8% income-tax option exists for small service providers — confirm current rules with a PH accountant, ~₱1–3k consult). Receive USD via Wise/Payoneer (register accounts yourself, never through a middleman). Keep every invoice and receipt from day one, even before registration is finalized. Foreign clients generally don't withhold for PH contractors, but *their* paperwork (e.g., US W-8BEN) may be requested — that form is normal, not scary.
