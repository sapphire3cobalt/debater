# Phase 11 — Client Onboarding & Delivery System

Every template below is fill-in ready. **[AI]** = AI drafts/executes, you verify · **[YOU]** = only you · **[CLIENT]** = client action.

## 1. Client intake form (send after signing; Google Form or doc)

Firm name / legal name · primary contact + role · email + time zone · Google Workspace or Microsoft 365? · accounting software (QBO/Xero/other) · # active monthly clients · document types you collect (checklist: bank stmt, cc stmt, payroll, sales, receipts, loan, other) · how documents arrive today (email/portal/WhatsApp/paper/other) · who chases today · current due-day for client documents · any client-confidentiality terms binding contractors [attach] · who attends training (names/emails) · preferred kickoff slots.

## 2. Access request checklist [YOU verify every item]

☐ Client creates a **new dedicated account** (e.g., `ops-system@firm.com`) — never a personal login
☐ Access scoped: the system's Sheet/folder only; no accounting software access ever
☐ MFA enabled on that account; password via password manager or reset flow — **never chat/email**
☐ Client admin confirms they can revoke in 2 clicks (show them where)
☐ Access + start/end dates recorded in the project log

## 3. Data-processing & privacy checklist [YOU]

☐ Signed SOW incl. §9 before any real data · ☐ Work happens inside client's environment; local copies limited to transient working files, deleted at handover (deletion logged) · ☐ No client data into AI tools without the client's **written** authorization naming the tool and purpose · ☐ Client-of-client personal data minimized: the system needs names/emails/doc-types, not financial contents · ☐ UK/EU clients: confirm whether they class me as a processor needing a DPA — **flag for legal review, don't improvise** · ☐ Offboarding checklist (§20) scheduled at kickoff.

## 4. Sample-data request [AI drafts email]

Ask for: client list export (any format) · 1 month of *filenames only* (screenshot of their inbox/folder is fine) — contents not needed for build · their current tracking artifact if any exists · 3 examples of past reminder emails (for voice-matching the templates).

## 5. Workflow-interview questionnaire (45 min) [AI transcribes/summarizes; YOU run it]

The full question list is `07-sales-assets/discovery-call-kit.md §C`, plus delivery-specific: exact due-day rules and exceptions? clients with special arrangements (list them → `due_date_override`)? current reminder tone — samples? who must NOT be emailed (touchy clients → manual-only flag)? what does "escalation" mean here — owner call? pause work? what happens now with paper documents?

## 6. Current-process map template [AI drafts from interview]

One page: swimlanes (Client / Intake channel / Staff / Owner) → numbered steps → annotate each with time, failure modes, and who's blocked. Before/after versions — the after is the sales artifact for training day.

## 7. Requirements document template [AI drafts; CLIENT signs off]

Per client-of-firm: id, name, contact, email, required docs, frequency, due rule, special notes. Plus: doc-type aliases for this firm's naming habits · reminder tiers & wording sign-off · exception routing (who works the queue) · cycle day (e.g., every Tue 8am) · acceptance criteria restated. **Client signs this before build starts — it IS the spec.**

## 8. Scope confirmation [YOU send]

One email: "Building exactly: [bullets from §7]. Not included: [exclusions]. Any change = written change request (§11). Reply 'confirmed' to start the clock."

## 9. Project timeline template — standard build (10 business days)

D1 kickoff + access verified (§2) · D2–3 requirements matrix from export + interview → client sign-off · D4–6 build in client account; unit checks · D7 parallel run vs. their real current month; tune aliases · D8 fix findings; run acceptance tests (§14) · D9 training (§15) + docs handed over · D10 buffer; acceptance sign-off; invoice balance.

**Pilot (7 calendar days):** D1 kickoff+access → D2 mini-matrix (25 clients) → D3–4 build → D5 parallel run + fixes → D6 training call → D7 handover + upgrade conversation.

## 10. Weekly status-update template [AI drafts, YOU send Fri]

Done this week / next week / waiting on you: [items + since when] / risks: [from §12] / on track: 🟢🟡🔴 + one sentence.

## 11. Change-request template

CR-##: requested by, date · description · why (pain, not solution) · impact on scope/price/timeline (quote from `10-sales/sales-process.md §4`) · status: proposed → approved (client written) → done/declined. **No build on verbal approvals.**

## 12. Risk register (live doc per project)

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Client list export dirty/incomplete | High | Days slip | Day-2 validation vs. accounting-software client count; gaps to client same day |
| Firm's filenames unmatchable | Med | Match-rate low | Alias tuning day 7; client_hint column; naming one-pager for their clients |
| Staff resist ("another system") | Med | Adoption fails | Owner announces before training; train the skeptic first; show them the Sunday-email math |
| Key contact unavailable | Med | Timeline slips | §4 assumptions: slips day-for-day, in writing, no drama |
| Scope creep via "while you're in there" | High | Margin death | Everything through §11, warmly: "great idea — I'll price it as CR-02" |

## 13. Test-plan template (per engagement — mirrors `04-testing/test-plan.md`)

Rerun the standard suite logic against *their* configuration: 5 real-shaped fake rows through their matrix · one of each planted exception (duplicate, wrong format, unknown name, empty file, missing email) · tier boundaries with their due rules · idempotent rerun · backup/rollback on their storage · **[Google variant] smoke-test Apps Script in their actual Sheet: refresh, drafts appear in Gmail, audit tab writes.**

## 14. Acceptance-test checklist (client-witnessed, 30 min)

☐ Full month reflected correctly (25-client sample vs. reality, ≤2% mismatch) ☐ Drafts generate for 100% of overdue, correct recipient/items/tier ☐ Planted ambiguous file appears in exceptions with action ☐ Two staff run a full cycle unassisted from the guide ☐ Rollback demonstrated live ☐ Sign-off email: "acceptance criteria met [date]" → final invoice.

## 15. Training agenda (60 min, recorded) [YOU deliver; AI preps deck]

10' why + before/after map · 15' weekly cycle live on their data · 15' exception queue: one of each, hands-on-their-hands · 10' edits: add client, change requirements, due override · 5' backup/rollback + "when to stop and call" rules · 5' Q&A. Homework: each trainee runs one solo cycle this week; you review async.

## 16. Handover checklist

☐ All docs in *their* drive (user guide, troubleshooting, rollback, requirements doc, training recording) ☐ Config ownership transferred ☐ My transient copies deleted (logged, §3) ☐ Support terms restated in writing ☐ 30-day fix window start date confirmed ☐ Testimonial/case-study permission asked **only now** (anonymized option offered) ☐ §20 offboarding executed unless support plan continues access.

## 17. Support policy (written into handover email)

Included 30 days: defects vs. the requirements doc — fixed free, response ≤1 business day. Not defects: new clients beyond training scope, new doc types, new features (→ CR or support plan). Support plan $200/mo: monthly health check + ≤10 matrix changes + priority fixes; cancel anytime. Out of plan: quoted fixed-price per request. **Never invoice-less favors after day 30 — see operating manual on "unpaid support forever."**

## 18. Maintenance plan (support-plan clients) [AI drafts the report]

Monthly, 30 min: run health check (audit log gaps? exception pileups? match-rate drift?) · apply matrix updates · one-paragraph report: state, changes, one recommendation. Quarterly: 15-min call.

## 19. Incident-response checklist

1. Client reports problem → acknowledge <4 business hours, no diagnosis-guessing
2. Classify: data wrong / run fails / wrong email drafted / access issue
3. If outputs are suspect: client stops sending reminders → rollback (documented procedure) → verify restored state
4. Root-cause on a copy, never live · 5. Fix + rerun + verify with client on screen · 6. Two-paragraph postmortem to owner: what, why, prevention · 7. Log in incident register.

## 20. Offboarding & access removal checklist

☐ Client revokes my account access (I watch them do it — teaching moment) ☐ My local transient files deleted + logged ☐ Passwords they shared anywhere get rotated ☐ Final invoice settled ☐ Archive project record (SOW, requirements, acceptance email, incidents) in my records, contents-minimal ☐ Set 90-day check-in reminder (relationship, not support).

## AI vs. human split (summary)

**AI does:** drafts of every document above from your notes; the build (code/config); test execution prep; training deck; status drafts; maintenance reports. **You must personally:** every client call; access verification (§2); privacy checklist (§3); sending anything external; acceptance session; training delivery; incident communication. **Client must:** create/scope/revoke access; sign requirements; review first reminder batch; send all reminder emails.
