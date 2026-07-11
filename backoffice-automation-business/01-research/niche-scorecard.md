# Phase 1 — Market Research, Niche Scoring, and Decision

**Research date:** 11 July 2026. All web sources checked live on this date.
**Method:** live web research on pain evidence, competitor software pricing, freelance-market pricing, and labor costs. Facts are cited; everything else is marked **[inference]** or **[assumption]**.

---

## 1. Evidence log

### Niche A — Small bookkeeping / accounting firms

- Karbon (practice-management vendor) calls the "client chase" the single biggest blocker to getting work done in firms; a firm following up with 100 clients at ~5 minutes each burns 8+ hours of non-billable time *per round* of requests, repeated monthly/quarterly/annually. Source: [Matabuild — How Accounting Firms Can Stop Chasing Clients for Documents](https://matabuild.com/blog/how-accounting-firms-can-stop-chasing-clients-for-documents). **[vendor-adjacent blog — treat numbers as illustrative, not survey data]**
- One estimate: across 50 clients in busy season, ~300 hours of salary cost goes to document chasing. Source: [Sliq360 — Stop Chasing Clients for Documents](https://sliq360.com/stop-chasing-clients-for-documents/). **[vendor blog — illustrative]**
- Documents arrive via email, WhatsApp, portals, and post; different staff chase different clients; nobody has one picture of what's outstanding. Source: [Pixie — Frustrated chasing your clients for missing info?](https://www.usepixie.com/blog/blog/frustrated-chasing-your-clients-for-missing-info). **[consistent across multiple independent sources — high confidence the pain is real]**
- Existing software: [Content Snare pricing](https://contentsnare.com/pricing/) runs $35–$215+/month (by active request volume); Keeper, Karbon, Client Hub, Pixie also sell into this. **[verified pricing]**
- **Why software doesn't finish the job [inference, well-supported]:** these tools require someone to (a) map every client's required document list, (b) configure templates and reminder schedules, (c) migrate the client roster, (d) get partners/staff to adopt it. Small firms don't have that person. Many also resist another $50–200/month subscription when they already pay for QuickBooks/Xero/Dext. A configured system inside their existing Google Sheets / Microsoft 365 — or a done-for-you setup of a tool they already own — is the actual product.
- Labor cost: US median bookkeeper wage $23.66/hr (BLS 2024) → fully loaded ~$29–38/hr using the common 1.25–1.6× multiplier. Sources: [QuickBooks — bookkeeper salary](https://quickbooks.intuit.com/r/bookkeeping/bookkeepers-salary/), [NerdWallet — bookkeeping pricing](https://www.nerdwallet.com/business/software/learn/bookkeeping-pricing). **[verified]**
- Reachability: QuickBooks Find-a-ProAdvisor, Xero Advisor Directory, ICB (UK/AU), NACPB (US), plus thousands of firms with public websites. Decision-maker = the owner, who answers the firm's own contact form. **[verified — directories exist and are public]**

### Niche B — Independent insurance agencies/brokerages (commission reconciliation)

- Manual commission reconciliation takes ~6–12 hrs/month for a 5-agent agency; agencies lose an estimated 3–6% of earned commissions to reconciliation gaps; one agency found $40k missing from two carriers. Sources: [EnrollHere — reconciliation guide](https://enrollhere.com/blogs/insurance-commission-reconciliation-guide), [Applied Systems blog](https://www1.appliedsystems.com/en-us/blog/posts/how-to-fix-reconciliation-applied-recon/), [Stella Insurance Automation](https://sternstella.com/insurance-commission-reconciliation-automation/). **[vendor sources; pain clearly real, magnitudes illustrative]**
- Very strong, money-denominated pain. But: every carrier statement is a different format; mistakes affect **agent payroll** (high blast radius for a beginner); data is sensitive; specialized competitors exist (Applied Recon, BrokerageAudit, Neudash).

### Niche C — Property management companies (owner statements / reconciliation)

- ~300-unit companies reportedly spend ~52 hrs/month on owner reporting; 68% still produce statements manually or semi-manually. Source: [US Tech Automations](https://ustechautomations.com/resources/blog/automate-owner-statement-reporting-property-management-2026). **[single vendor source — low-medium confidence in figures]**
- But AppFolio/Buildium/Propertyware generate owner statements natively; firms in pain are usually mid-migration or misusing software they already pay for. A solo outsider improving their accounting outputs touches trust-account data (regulated in AU/some US states). **[inference]**

### Niche D — Construction subcontractors / property managers (COI & compliance tracking)

- Claims of 15–20 hrs/week on certificate-of-insurance tasks for spreadsheet-based teams (~$36k/yr at $35/hr). Source: [BCS — COI tracking guide](https://www.getbcs.com/blog/your-guide-to-certificate-of-insurance-tracking). **[vendor figure — likely upper bound]**
- Workflow is a natural spreadsheet+reminders problem (expiry dates, chasing renewals) — very similar shape to Niche A. But cheap dedicated SaaS is abundant (myCOI, Jones, TrackMyVendor, Billy), and construction owners are harder to reach cold and less accustomed to buying remote services. **[inference]**

### Niche E — Small recruitment/staffing agencies (candidate/client tracking)

- Real admin pain (multi-entry of candidate data, weekly client reports described as "manual torture"), but low-cost ATS/CRM products are ubiquitous and heavily marketed (Manatal from ~$15/user/mo, RecruitBPM, Happlicant), and recruiters are relatively tech-adjacent — higher risk they DIY. Sources: [Happlicant — stop juggling spreadsheets](https://www.happlicant.com/blog/stop-juggling-spreadsheets-a-recruiters-guide-to-simple-automation), [Timecraft Advisory](https://www.timecraftadvisory.com/blog/reducing-admin-burden-in-recruitment-agencies). **[pain verified, willingness-to-pay for a service rather than software is questionable — inference]**

### Market pricing context (applies to all niches)

- Freelance-market benchmarks: a focused single-purpose Sheets/Apps Script automation starts ~$300; multi-part systems land $800–$3,000. Source: [MageSheet — hiring Apps Script developers](https://magesheet.com/blog/hire-google-apps-script-developer). **[verified marketplace signal]**
- Agency benchmarks: simple workflow automation $500–$2,500 one-time; retainers $1,000–$5,000/mo; custom builds $5,000–$25,000. Source: [Taskip — automation agency pricing](https://taskip.net/ai-automation-agency-pricing/). **[secondary source]**
- Apps Script itself is free with any Google account; Zapier Professional ~$29.99/mo; Make Core ~$9/mo. Sources: [Zapier pricing](https://zapier.com/pricing), [Automation Atlas](https://automationatlas.io/answers/google-apps-script-pricing-explained-2026/). **[verified]**
- Implication: a **$1,500–$3,500 fixed-scope implementation with optional $150–$300/mo support** sits inside what the market already pays, above commodity-freelancer floor, far below agency customs. **[pricing decision, justified below in 05-pricing]**

---

## 2. Weighted scoring model

Weights favor (per the brief): probability of a first paying customer, ease/safety of delivery, pain strength, demonstrable ROI, low infrastructure, beginner+AI suitability.

Scores 1–5 (5 = best). Weighted score = Σ(score × weight).

| Criterion | Weight | A: Bookkeeping firms | B: Insurance agencies | C: Property mgmt | D: COI tracking | E: Recruitment |
|---|---|---|---|---|---|---|
| Probability of first paying customer | 20% | **5** — owners buy productized services, huge reachable population, active demand on freelance platforms | 3 — pain is money-denominated but trust bar is high | 3 | 3 | 2 |
| Ease & safety of delivery (beginner + AI) | 20% | **5** — Sheets/Apps Script, synthetic data trivially safe, errors are recoverable (a missed reminder, not a payroll error) | 2 — payroll-impacting, many carrier formats | 2 — trust accounting risk | 4 | 4 |
| Strength/frequency of pain | 15% | **5** — monthly + quarterly + annual, universally complained about | 5 | 4 | 4 | 3 |
| Demonstrable, measurable ROI | 15% | **5** — hours chasing and days-to-books-closed are easy before/after metrics | 5 — dollars found | 4 | 4 | 3 |
| Low infrastructure requirement | 10% | **5** — lives in client's own Google/Microsoft account | 4 | 3 | 5 | 4 |
| Ease of reaching decision-makers | 10% | **5** — public directories, owner-operated, contact forms answered by the buyer | 3 | 3 | 2 | 4 |
| Low regulatory/privacy risk | 5% | 4 — client financial docs exist but demo/pilot can run on synthetic + metadata only | 2 | 2 | 4 | 3 |
| Weak DIY/software substitution | 5% | 3 — tools exist but go un-adopted (that IS the opportunity) | 4 | 2 — incumbent software does it | 2 | 2 |
| **Weighted total** | 100% | **4.80** | **3.55** | **3.00** | **3.55** | **3.05** |

## 3. Decision

**Selected niche: bookkeeping and accounting firms with roughly 3–15 staff serving ~50–300 recurring monthly clients, in the US, Canada, UK, Australia, and New Zealand, running QuickBooks Online or Xero plus Google Workspace or Microsoft 365.**

Plain-language rationale:

1. **They feel the pain every single month.** Every monthly close begins with "we're missing statements from a third of our clients," and every hour spent chasing is non-billable — it comes straight out of the owner's pocket. Multiple independent sources describe the client chase as the #1 workflow blocker.
2. **They can't or won't solve it themselves.** The software exists (Content Snare et al.) but demands configuration and adoption work that 5-person firms never get to. Selling *the configured, working system* — not software — is exactly what a solo operator can deliver.
3. **It's the safest possible first niche for a beginner.** The system tracks *which documents are missing* and drafts reminders. It never touches the books, never posts a journal entry, never affects anyone's pay. Worst realistic failure: a reminder email doesn't go out. Compare that with insurance commission reconciliation, where a bug shorts an agent's paycheck.
4. **Buyers are trivially findable.** Public advisor directories (QuickBooks ProAdvisor, Xero Advisor Directory), bookkeeper associations, and plain web search surface thousands of firms whose owner reads the contact-form inbox.
5. **ROI is honest and easy to show:** hours of chasing per month × loaded hourly cost, plus faster closes. No speculative revenue claims needed.
6. **Bonus alignment:** bookkeepers who like the work become referral partners for their own small-business clients later.

**Runner-up (kept in reserve):** insurance-agency commission reconciliation — highest raw pain, revisit after 3–5 bookkeeping deliveries build confidence, per the stop/change criteria in the 30/60/90 plan.

Key recorded assumptions:
- **[assumption]** Firms of 3–15 staff can approve a $1,500–$3,500 purchase owner-solo, no procurement. Supported by the fact that they already buy comparable subscriptions and freelance projects, but not directly verified.
- **[assumption]** Vendor-blog time figures overstate the average case; the ROI model therefore uses a conservative default of 6 staff-hours/month of chasing for a 100-client firm — about 3.5 minutes per client per month — far below the vendor illustrations.
