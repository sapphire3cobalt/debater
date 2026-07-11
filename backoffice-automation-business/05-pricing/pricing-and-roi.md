# Phase 5 — Pricing, Unit Economics, and ROI Model

## 1. Price points (decided)

| Package | Price | Contents |
|---|---|---|
| **Paid Chase Audit** | **$250** | Map the firm's current document-collection process, quantify hours lost, deliver a written findings memo + demo walkthrough. Credited in full toward any implementation booked within 45 days. |
| **Pilot** | **$750** | Working system for up to 25 clients, 7 days, weekly cycle. Credited toward Standard within 45 days. |
| **Standard implementation** | **$2,500 fixed** | Full system for up to 300 clients / 15 doc types, 10 business days, training + 30 days of fixes. |
| **Support plan (optional)** | **$200/month** | Monthly health check, requirement-matrix updates (≤10 client changes/mo), priority fixes. Cancel anytime, monthly billing. |
| Add-ons (scoped separately) | $500–$1,500 | Second entity/office, onboarding-checklist module, Microsoft 365 variant alongside Google, auto-send after one clean month |

**Payment terms:** 50% deposit to schedule, 50% on acceptance. Pilot: 100% upfront (small amount, kills invoice-chasing irony). Via Wise/Payoneer/Stripe — fees included in unit economics.

**Why these numbers (evidence-anchored):**
- Upwork/marketplace comps: single-purpose Sheets/Apps Script builds start ~$300; multi-part systems $800–$3,000 ([MageSheet](https://magesheet.com/blog/hire-google-apps-script-developer)). $2,500 for a configured *system with training, docs, QA, and a guarantee* sits at the top of freelancer range but below agency customs ($5k–25k, [Taskip](https://taskip.net/ai-automation-agency-pricing/)) — correct for a new provider with a strong demo and no testimonials yet.
- Software comp: Content Snare at $35–$215/mo ([pricing](https://contentsnare.com/pricing/)) proves firms pay recurring money for this exact pain; my offer differs by being done-for-you inside tools they already own, with no new subscription required.
- Price ladder exists to lower first-yes risk: $250 audit → $750 pilot → $2,500 standard. **After 3 delivered projects and 1 permitted case study, raise Standard to $3,500** (30/60/90 plan, day 75 review).

## 2. Unit economics (my side)

Assumptions marked; all costs USD.

| Item | Estimate | Basis |
|---|---|---|
| Delivery hours per Standard (with AI doing drafts/code/QA prep) | 25–40 h | **[assumption]** — beginner-loaded; falls with repetition |
| Out-of-pocket per project | ~$10–30 | payment fees ~3%, no server, client-owned tools; internet/power **[assumption]** |
| Effective hourly (Standard @ $2,500, 40 h worst case) | ~$61/h | arithmetic |
| Effective hourly (Pilot @ $750, ~15 h) | ~$50/h | arithmetic |
| Support plan margin | ~$200/mo for ~2 h → ~$100/h | **[assumption]** 2 h/client/mo after stabilization |
| Fixed monthly tooling | $0–70 | AI subscriptions already owned; landing page $0 (GitHub Pages/Carrd ~$19/yr); email domain ~$12/yr |

Context: these effective rates are 5–10× typical Philippine VA rates and in line with mid-market international freelancers — sustainable, not fantasy. Break-even on fixed costs: **one pilot covers several months of tooling.**

## 3. Client ROI model

Formula (all inputs adjustable in `roi_calculator.html`):

```
monthly_chase_hours   = clients × minutes_per_client_per_month ÷ 60
monthly_cost_now      = monthly_chase_hours × loaded_hourly_cost + rework_hours × loaded_hourly_cost
hours_saved           = monthly_chase_hours × automation_share      (default 70%)
monthly_value         = hours_saved × loaded_hourly_cost + rework_reduction_value + replaced_software_cost
annual_value          = monthly_value × 12
breakeven_months      = (fee − credited_audit) ÷ (monthly_value − support_fee)
```

Default inputs (sources in `01-research/niche-scorecard.md`): loaded hourly cost $32 (BLS median $23.66 × 1.35 loading); 100 clients; **3.5 min/client/month of chasing (deliberately far below vendor illustrations of ~5 min per round × multiple rounds)**; 2 h/mo rework from late/missing docs; $0 replaced software.

### Scenario table (defaults above; fee $2,500 + $200/mo support)

| Scenario | Minutes/client/mo | Automation share | Hours saved/mo | Monthly value | Annual value | Break-even |
|---|---|---|---|---|---|---|
| Conservative | 2.0 | 50% | 1.7 | ~$85 | ~$1,020 | not <12 mo on time alone* |
| Low | 3.5 | 60% | 3.5 | ~$175 | ~$2,100 | ~11 mo* |
| Expected | 5.0 | 70% | 5.8 | ~$250 | ~$3,000 | ~8 mo |
| High | 8.0 | 80% | 10.7 | ~$400 | ~$4,800 | ~5 mo |

\* Honest note that goes in front of prospects: on a pure stopwatch basis at very low chase volumes, payback exceeds a year — the case then rests on the second-order effects we do NOT monetize in the model (faster closes, fewer client-annoying triple requests, no cracks for items to fall through, owner evenings back). **We never present those as dollar figures.** Firms above ~100 clients or ~5 min/client are the sweet spot — that's encoded in the ICP.

**Presentation rule:** every number shown to a prospect is labeled either "your number" (they typed it) or "assumption (replace with yours)". The calculator exists so prospects compute ROI from *their own* inputs — we never assert their savings.
