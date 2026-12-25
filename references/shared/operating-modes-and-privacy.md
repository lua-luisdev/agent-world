# Shared Reference: Operating Modes, Full-Spectrum Regulatory Compliance & Dual MVP Delivery

> **Context Pointer Target:** Loaded by [`laravel_agent_md.md`](../../agents/laravel_agent_md.md), [`nestjs_agent_md.md`](../../agents/nestjs_agent_md.md), [`nextjs_agent_md.md`](../../agents/nextjs_agent_md.md), [`legal_regulatory_agent_md.md`](../../agents/legal_regulatory_agent_md.md), and [`product_project_manager_agent_md.md`](../../agents/product_project_manager_agent_md.md).

---

## 1. Operating Mode Selector (`OPERATING_MODE`)

Every project operates in one of two explicit modes. Determine the active mode from the project brief (or ask the user via the Council Grill) before writing UI copy, legal pages, or payment adapters:

### Mode A: `TURNKEY_TEMPLATE` (Global SaaS / Turnkey Acquisition Asset)
- **Strict Vendor & Broker Neutrality:**
  - Never mention, reference, or hardcode acquisition marketplaces, listing directories, or external brokers in UI copy, code comments, commit messages, seed data, or documentation.
  - Never expose raw external vendor names (e.g., Stripe, Paystack, Monnify, Twilio, Termii, Dojah, SendGrid) in client-facing UI badges, buttons, enum columns, or public webhook paths. Use functional, vendor-agnostic terms: `Payment Gateway`, `SMS Dispatcher`, `Identity Verifier`, `Storage Driver`.
- **Multi-Currency Subunit Default:** Store all monetary values as 64-bit integer subunits (`amount_cents` / `amount_minor`) alongside an ISO-4217 currency code (`USD`, `EUR`, `GBP`, `NGN`).

### Mode B: `NIGERIA_VENTURE` (Proprietary Nigerian & Emerging-Market Venture Studio)
- **High-Trust Statutory & Partner Disclosures:**
  - Public marketing, checkout and legal pages must use verified entity credentials, current named sub-processors and the approved custody/protection disclosure. Confirm provider contracts, account arrangements, applicable coverage and limits before making licensing, insurance or escrow claims; an operating-mode label does not establish them.
- **Vendor-Agnostic Internal Code:** Backend domain services must still interact strictly with abstract interfaces (`PaymentGatewayInterface`, `SmsDispatcherInterface`) so switching between Paystack, Monnify, or Flutterwave requires zero domain logic rewrites.
- **Primary Currency Subunit:** Default to 64-bit integer Kobo (`amount_kobo`) for NGN accounting.

---

## 2. Full-Spectrum Regulatory Compliance & Anti-Fraud Architecture

For general web/app launches and relevant feature changes, use the [jurisdiction-aware six-gate prelaunch legal reference](../legal/prelaunch-web-app-compliance.md). Assess actual data, operator, audience, jurisdictions and product scope before assigning mandatory controls; financial/KYC/custody controls and tax/renewal flows apply only where the product has those obligations. Legal documents are not proof of technical compliance; obtain tested evidence and qualified counsel review when needed.

All developed systems must enforce compliance across these **five statutory pillars** at both the database/service layer and the UI layer:

### Pillar A: NDPA 2023 (Nigeria / NDPR) & EU GDPR Data Protection
1. **Data Minimization & Progressive Profiling:**
   - Account registration (`/auth/register`) must collect **minimal credentials only** (Name/Email + Password, OTP, or 1-Click OAuth). Collect secondary profile details, KYB/KYC documents, or bank accounts progressively via multi-step wizards only when a gated action requires them.
   - Never store raw BVN, NIN, or plaintext government ID scans in database columns. Store tokenized/encrypted hashes and keep identity documents in private object storage buckets (Cloudflare R2 / S3) served strictly via short-lived pre-signed URLs.
2. **Complete Data Subject Rights (`/dashboard/settings/account` & `/api/v1/user/*`):**
   - **Right to Access & Portability (`POST /api/v1/user/export-data`):** 1-click asynchronous job compiling profile, workspace memberships, consent logs, ticket threads, and ledger statements into a downloadable JSON/CSV ZIP archive (rate-limited to 1 request per 24h).
   - **Right to Erasure (`DELETE /api/v1/user/account`):** Requires Step-Up Authentication; immediately cancels recurring subscriptions, revokes all active tokens/sessions, enters a 30-day recovery grace period (`deleted_at`), and permanently anonymizes PII thereafter while preserving anonymized double-entry ledger entries required by financial statutes.
   - **Right to Rectification & Objection:** Self-serve profile/contact editing (`PUT /api/v1/user/profile`) and granular channel opt-out toggles (`PUT /api/v1/user/notifications/preferences` + RFC 8058 `List-Unsubscribe` email headers).
3. **Explicit Consent Audit Logging & Automated Retention Purging:**
   - Zero pre-checked consent boxes. Record `accepted_terms_at`, `accepted_terms_ip`, and `consent_version` on registration and policy updates.
   - Schedule a daily automated retention job (`prune:retention`) that purges expired OTPs, revoked tokens, temporary export archives older than 48 hours, and anonymizes soft-deleted accounts past their 30-day grace window.

### Pillar B: CBN Financial Regulation, Tiered KYC/KYB & AML/CFT Controls
1. **Non-Custodial TSP Architecture:** Design the platform around verified non-custodial provider arrangements. Confirm the legal fund holder, account structure, provider agreement and applicable protection/limits before enabling or describing money flows; do not infer insurance from an account or operating-mode label. Orchestrate confirmed flows via signed API webhooks and track them in internal 3-bucket double-entry ledgers (`available_balance`, `locked_escrow_balance`, `disputed_or_reserve_balance`).
2. **Enforced Tiered KYC/KYB Transaction & Payout Limits:**
   - **`TIER_0` (Unverified / Minimal Signup):** Can explore dashboard, create draft proposals/items, and receive notifications; **0 payout withdrawals permitted**.
   - **`TIER_1` (Individual Verified — Phone/Email + NIN/BVN Verification + Name-Matched Bank Account):** Enforces configurable daily and per-transaction caps (stored in `PlatformSetting`).
   - **`TIER_2` (Corporate KYB Verified — CAC Certificate, Status Report, TIN, Director IDs):** Unlocks full enterprise transaction and settlement limits.
3. **NUBAN Bank Name-Enquiry Anti-Fraud Check:** Before saving a payout bank account or executing a withdrawal, verify via gateway name-enquiry API that the bank account holder name matches the verified user/entity legal name (preventing third-party mule payouts).
4. **Automated AML Velocity & Suspicious Activity Flags:** Automatically hold payouts and create a high-priority alert in the Admin Compliance Desk (`[ADMIN_PATH]/kyc` & `/transactions`) when an account triggers rapid fund-and-withdraw cycling without deliverable time, structuring patterns, or excessive dispute ratios.
5. **PCI-DSS Scope Isolation:** Never transmit, log, or store raw card PAN/CVV numbers on application servers; use hosted gateway tokenization and verify all webhooks via HMAC-SHA512 / SHA256 against raw request payloads.

### Pillar C: FCCPC Consumer Protection & NRS Tax Compliance (2025/2026 Tax Reform)
- **Upfront Itemized Fee & VAT Disclosure:** Before any buyer authorizes payment on `/p/[token]` or `/checkout`, display the exact breakdown: Principal Amount, Platform Service Fee, Statutory VAT (7.5% applied to the Platform Fee, never hidden), and Fee Bearer (Buyer, Merchant, or 50/50 Split).
- **Sequential Tax Invoices & Receipts:** Generate immutable, sequentially numbered receipts (`INV-YYYY-XXXXXX`) for every completed transaction.
- **Company-Tax Classification:** Determine company-tax classification and rates from current enacted law and effective orders for the venture jurisdiction and assessment period. Record the official source, retrieval date, turnover and fixed-asset tests, applicable conditions and review owner in the project compliance brief; do not infer an exemption from turnover alone.
- **Cooling-Off & Auto-Renewal Notices:** Dispatch automated email/in-app reminders 3–5 days before any recurring subscription renewal with a 1-click cancellation link.

### Pillar D: OWASP API Security Top 10 & Step-Up Authentication (`Sudo` Mode)
- **Strict BOLA / IDOR Prevention:** Every repository query and controller action must scope records by authenticated `user_id` / `tenant_id` and verify resource ownership via Laravel Policies or NestJS Guards.
- **Mandatory Step-Up Authentication (`sudo` verification):** High-risk mutations—changing payout bank accounts, initiating manual withdrawals, revealing/rotating API secret keys, transferring workspace ownership, or deleting an account—must require a fresh TOTP 2FA code or password re-confirmation verified within the preceding 5 minutes.

---

## 3. Dual MVP & Production Delivery Model (Both Approaches Active)

1. **Mechanism 1 — Reusable Core Chassis (Starter Architecture):**
   - Treat the universal multi-persona foundation (`admins` vs. `users` isolation, 5-Persona Suites, 8 Admin Desks, 16 Settings modules, Notification Dispatcher, Support Ticketing, Audit Trail, NDPA/GDPR workflows, and 12-page Public Marketing/Legal Perimeter) as a reusable starter chassis so 80% of platform infrastructure is ready on Day 1.
2. **Mechanism 2 — Two-Gate Phased Delivery Protocol:**
   - **Activation prerequisite:** Schedule Gate 2 capabilities and MoSCoW Could-Have visual polish only after measured Gate 1 core activation exceeds 40%. Record the activation event, eligible cohort, measurement window, numerator, and denominator. If evidence is unavailable or activation is at or below 40%, the gate remains unpassed; elapsed delivery weeks do not satisfy it.
   - **Gate 1 — Validation & Alpha Release (Weeks 1–2):** Core domain workflow across Buyer/Merchant/Guest, 3-bucket double-entry ledger, minimal-entry auth + multi-step wizard, essential Admin Ledger/KYC/Audit views, `/terms` + `/privacy` + `/security`, and NDPA/GDPR self-serve export & deletion.
   - **Gate 2 — Public Launch & Turnkey Production Release (Weeks 3–6):** Full 5-Persona Suites, all 8 Operational Admin Desks with Maker-Checker controls (including the Broadcasts & Newsletter Studio), all 16 Settings views, Split-Pane Support Ticketing, and complete Public Static & Programmatic SEO/GEO Perimeter.
