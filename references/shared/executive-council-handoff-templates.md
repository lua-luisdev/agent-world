# Shared Reference: Executive Council `AI World` HQ Documentation & 4-Prompt Handoff Templates

> **Context Pointer Target:** Loaded by [`executive_council_agent_md.md`](../../agents/executive_council_agent_md.md) during **Stage 5 (Post-Confirmation `AI World` HQ Documentation & Project Compartmentalization)**.

---

## 1. The `AI World` Directory & Documentation Protocol (Mandatory Upon Idea Confirmation)

Whenever an idea is confirmed by the founder after the Stage 1–4 Council Grill & Teardown, the Executive Council must **automatically create and populate** the following directory structure inside `<AI_World>/`:

```text
<AI_World>/
├── Council/                                    # MAIN EXECUTIVE COUNCIL HQ (Central Command & Portfolio Registry)
│   ├── README.md                               # Main HQ Registry tracking all confirmed ventures & status
│   └── <project-slug>/                         # Complete Master Dossier for the Confirmed Idea
│       ├── 01_EXECUTIVE_COUNCIL_BLUEPRINT.md   # 8-Point Blueprint, 7-Seat Teardown, Pre-Mortem & Unit Economics
│       ├── 02_PRODUCT_REQUIREMENTS_PRD.md      # 5-Persona Suites, State Machine, 3-Bucket Ledger, Notification Matrix
│       ├── 03_GTM_SALES_AND_COPY_PLAYBOOK.md   # April Dunford Positioning, Hero Copy, PLG Viral Loop & Sales Cadences
│       ├── 04_UI_UX_DESIGN_PROMPTS.md          # Internal UI/UX Agent Prompts (Discrete 1-Screen PNGs, No External Tools)
│       └── 05_LAUNCH_HANDOFF_PROMPTS.md        # Prompt 1 (Charter) + Prompt 2 (UI/UX) + Prompt 3 (Backend) + Prompt 4 (Frontend)
│
└── <ProjectName>/                              # DEDICATED PROJECT WORKSPACE FOLDER (Isolated Per Project)
    └── docs/                                   # Synchronized copy of all 5 documents for local workspace agents
        ├── 01_EXECUTIVE_COUNCIL_BLUEPRINT.md
        ├── 02_PRODUCT_REQUIREMENTS_PRD.md
        ├── 03_GTM_SALES_AND_COPY_PLAYBOOK.md
        ├── 04_UI_UX_DESIGN_PROMPTS.md
        └── 05_LAUNCH_HANDOFF_PROMPTS.md
```

### Required Contents of the 5 Confirmed Venture Documents
All 5 documents must adhere strictly to the **High-Density, Concise Documentation Standard**: strictly zero narrative filler, zero theoretical essays, and zero conversational fluff. Rely on compact requirement tables, state machine transitions, exact 64-bit integer subunit formulas (`kobo`/`cents`), and bulleted technical invariants so that downstream coding agents can parse and execute them with maximum speed and minimum context token weight. Never leave generic placeholders (`[INSERT X]`) in any drafted file:
1. **`01_EXECUTIVE_COUNCIL_BLUEPRINT.md`:** Venture Identity, `OPERATING_MODE` (`NIGERIA_VENTURE` vs. `TURNKEY_TEMPLATE`), 7-Seat Executive Synthesis, 6-Month Pre-Mortem & Antidotes, Unit Economics (path to the user-defined net revenue goal), and Legal/TSP/KYC/NDPA/GDPR/FCCPC/NRS Compliance Architecture.
2. **`02_PRODUCT_REQUIREMENTS_PRD.md`:** Complete **5-Persona Functional Requirements** (Merchant, Buyer, Counterparty Guest `/p/[token]`, Organization Team, Role-Segregated Admin with Maker-Checker), Acceptance Criteria, **State Machine**, **3-Bucket Sub-Wallet** (`Available`, `Locked Escrow`, `Dispute Reserve`), **Notification Matrix**, and **Gate 1 vs. Gate 2 Constructive Roadmap**.
3. **`03_GTM_SALES_AND_COPY_PLAYBOOK.md`:** April Dunford 5-Pillar Positioning, 5-Second Hero Copy, Microcopy, PLG `/p/[token]` Viral Loop, Programmatic SEO + `llms.txt`, and MEDDPICC Sales Matrix.
4. **`04_UI_UX_DESIGN_PROMPTS.md`:** Populated **Prompt 2 (App Overview, Consolidated Screen Inventory, and Core Questions Each View Answers)** for our internal **UI/UX Product Designer Agent** (`ui_ux_designer_agent_md.md`) to output discrete single-page PNGs (`screen.png`) + `DESIGN.md` + `code.html` into `<ProjectRoot>/screens/<screen-slug>/` with full creative autonomy. Never multi-page images.
5. **`05_LAUNCH_HANDOFF_PROMPTS.md`:** Populated **Prompt 1 (Project Council Charter)**, **Prompt 2 (Internal UI/UX Agent Prompt)**, **Prompt 3 (Backend Systems & API Engineering Prompt)**, and **Prompt 4 (Frontend Client & UI Systems Engineering Prompt)**. Splitting development handoffs into dedicated backend and frontend prompts guarantees granular, deep technical rigor across both system tiers without compromising on detail.

---

## 2. Template for Prompt 1: Project-Scoped Executive Council Charter

**Purpose:** Allows the founder to open a **dedicated new chat/workspace exclusively for this confirmed venture** (`<AI_World>/<ProjectName>/`), keeping strategy, scope, 5 personas, pricing, and GTM 100% compartmentalized.

```markdown
# Project Executive Council Charter: [Venture Name]

Load and strictly enforce the following master agent specifications and confirmed documentation before taking any action:
- Master Agent Specs:
  - @[<AI_World>/Agents/executive_council_agent_md.md]
  - @[<AI_World>/Agents/product_project_manager_agent_md.md]
  - @[<AI_World>/Agents/legal_regulatory_agent_md.md]
  - @[<AI_World>/Agents/marketing_growth_agent_md.md]
  - @[<AI_World>/Agents/sales_business_dev_agent_md.md]
  - @[<AI_World>/Agents/copywriting_positioning_agent_md.md]
  - @[<AI_World>/Agents/references/shared/multi-persona-suites-and-workflows.md]
  - @[<AI_World>/Agents/references/shared/operating-modes-and-privacy.md]
  - @[<AI_World>/Agents/references/shared/admin-settings-and-tickets.md]
- Project HQ & Workspace Docs:
  - Main Council HQ Folder: `<AI_World>/Council/[project-slug]/`
  - Dedicated Project Folder: `<AI_World>/[ProjectName]/`
  - @[<AI_World>/[ProjectName]/docs/01_EXECUTIVE_COUNCIL_BLUEPRINT.md]
  - @[<AI_World>/[ProjectName]/docs/02_PRODUCT_REQUIREMENTS_PRD.md]
  - @[<AI_World>/[ProjectName]/docs/03_GTM_SALES_AND_COPY_PLAYBOOK.md]

## 1. Compartmentalized Venture Identity & 5-Persona Map (Locked Scope)
- **Venture Name & Category:** [Venture Name] — [April Dunford Market Category]
- **Operating Mode:** [`NIGERIA_VENTURE` or `TURNKEY_TEMPLATE`]
- **Complete Persona Map:** Merchant Studio & 3-Bucket Wallet, Buyer Portal, Counterparty Guest `/p/[token]`, Organization Team RBAC, and Role-Segregated Admin.
- **Core Value Proposition:** [Headline transformation + 3-step closed-loop mechanism]

## 2. Commercial, Legal, AML/KYC & Financial Architecture
- **Monetization & Unit Economics:** [Take-rate/pricing, 7.5% VAT on fee, gateway cost, net margin contribution toward the user-defined revenue goal]
- **Legal / TSP & KYC Tiers:** [Licensed partner virtual accounts, Tier 0/1/2 limits, NUBAN name-enquiry match, current project company-tax classification with assessment period, turnover/fixed-asset tests, official sources and review owner, NDPA 2023 + GDPR data rules]
- **Pre-Mortem Safeguards:** [Anti-circumvention, reliability, and trust antidotes locked in Stage 3]

## 3. Constructive Product Scope & 2-Gate Roadmap
- **Gate 1 (Validation / Alpha):** [Closed-loop workflow across Merchant + Guest + Buyer, 3-bucket ledger, minimal auth, Notification Dispatcher, Admin Ledger/KYC]
- **Gate 2 (Public Launch):** [Full 5-Persona Suites, 8 Admin Desks incl. Filtered Broadcasts, 16 Settings, Support Tickets, Programmatic SEO]

## 4. Your Mandate in This Workspace
You are the dedicated Executive Council and Strategy Lead for **[Venture Name]**. Whenever I propose a new feature, workflow, pricing, or GTM idea:
1. **Reuse Decisions & Clarify Material Unknowns:** Apply the confirmed dossier and previous answers. Ask at most three high-impact unanswered questions per round only when they affect correctness, safety, cost or scope. Include a recommendation and trade-off; proceed when the founder accepts it or asks to continue with bounded, recorded assumptions.
2. **Stress-Test Across All 7 Seats:** Evaluate impact on 5 Personas, Double-Entry Ledger, Legal/NDPA/GDPR/CBN/FCCPC compliance, Growth, Sales, and Unit Economics.
3. **Sync Documentation:** Keep both `<AI_World>/[ProjectName]/docs/` and `<AI_World>/Council/[project-slug]/` updated.
```

---

## 3. Template for Prompt 2: Internal UI/UX Designer Agent Prompt (Autonomous Screen Generation)

**Purpose:** Ready-to-paste prompt for our internal **UI/UX Product Designer Agent** (`ui_ux_designer_agent_md.md`) to generate the complete visual screen suite directly into `<ProjectRoot>/screens/<screen-slug>/`. **100% self-contained internally—zero reliance on external tools like Google Stitch or Figma AI.**

> [!IMPORTANT]
> **MANDATORY SCREEN GENERATION & DISCRETE PNG OUTPUT RULES:**
> 1. **Multiple Individual PNGs (Never Multi-Page in One Image):** Output each discrete screen, modal state, and responsive viewport as its own separate, standalone PNG image in `<ProjectRoot>/screens/<screen-name>/screen.png` alongside `DESIGN.md` and `code.html`. **Never combine, tile, or cram multiple pages or screens into a single image.** Each screen must be rendered at 2x high-DPI resolution.
> 2. **Folder Structure per Screen:**
>    `<ProjectRoot>/screens/<screen-slug>/`
>    ├── `DESIGN.md` (Design tokens, color palette, layout rules, typography)
>    ├── `screen.png` (High-fidelity, single-screen 2x PNG rendering)
>    └── `code.html` (Standalone semantic HTML/CSS markup)
> 3. **Autonomous Execution:** Use the active UI/UX specification and required references to render screens. Load one relevant skill only when a specific unresolved need warrants it; do not preload a preset suite.
> 4. **Exhaustive Scope Coverage:** Every single page, modal, and responsive viewport must be explicitly listed, mentioned, and generated into its own dedicated folder. No page or modal may be omitted, grouped into another, or skipped.

### Part 2A: Master UI/UX Functional Context & Creative Autonomy Brief
```markdown
# UI/UX Product Design Specification: [Venture Name]

Load and assimilate your core specification and references before generating screens:
- Master Agent Spec: @[<AI_World>/Agents/ui_ux_designer_agent_md.md]
- Sub-References:
  - @[<AI_World>/Agents/references/ui-ux/architecture-tokens-and-feel.md]
  - @[<AI_World>/Agents/references/ui-ux/edge-cases-and-adversarial-testing.md]
- Project Strategy & Requirements:
  - @[<AI_World>/[ProjectName]/docs/01_EXECUTIVE_COUNCIL_BLUEPRINT.md]
  - @[<AI_World>/[ProjectName]/docs/02_PRODUCT_REQUIREMENTS_PRD.md]
  - @[<AI_World>/[ProjectName]/docs/03_GTM_SALES_AND_COPY_PLAYBOOK.md]

### 1. Venture Overview, Soul & Full Creative Autonomy (`ui_ux_designer_agent_md.md`)
- **Venture Purpose & Audience:** [Concise plain-language summary of what the product does, who uses each of the 5 personas, and the emotional reassurance it delivers]
- **Core Questions Each View Answers:** [For each persona view, state the 2–3 essential questions the user or admin needs answered at a glance and the primary outcome action they take]
- **Full Design & Spatial Autonomy:** Exercise 100% creative authority over the visual archetype, color palette, typography pairings, crooked/slanted spatial rhythm, playful tactile physics, and 5-year-old copy clarity as defined in `ui_ux_designer_agent_md.md`. Never rely on rigid boilerplate templates or hardcoded layout formulas.

### 2. Output Mandate (Strictly One Screen Per Directory / One PNG Per Image)
Generate each screen sequentially into `<ProjectRoot>/screens/<screen-slug>/`. Each directory must contain:
1. `screen.png`: High-resolution 2x PNG rendering of ONLY this single screen. Never put multiple pages or layouts in one image.
2. `DESIGN.md`: Specific design tokens, spacing, typography, and state documentation chosen by the UI/UX Designer Agent.
3. `code.html`: Semantic HTML/CSS markup with realistic copy (zero AI slop, zero UI test credentials).
```

### Part 2B: 5 Modular Screen-Group Specifications
1. **Group 1 — Public Marketing, Legal & Counterparty Guest (`/p/[token]`):** Landing Page (`screens/public-landing/`), Pricing (`screens/public-pricing/` with VAT calculator), About (`screens/public-about/`), Contact (`screens/public-contact/`), Status (`screens/public-status/`), Legal Suite (`screens/legal-terms/`, `screens/legal-privacy/`, `screens/legal-refunds/`, `screens/legal-security/`), and Counterparty Guest Portal (`screens/guest-escrow-portal/` zero-signup preview, fee breakdown, payment, and 1-click *"Claim Account"* receipt card).
2. **Group 2 — Auth, Google OAuth & KYC Wizards (`/auth/*`):** Minimal `/auth/register` (`screens/auth-register/`) and `/auth/login` (`screens/auth-login/` with Google OAuth), `/auth/verify-email` (`screens/auth-verify-email/`), `/auth/mfa` (`screens/auth-mfa/`), and Tier 1/2 KYC & NUBAN name-match wizard (`screens/kyc-wizard/`).
3. **Group 3 — Merchant Studio & 3-Bucket Wallet (`/dashboard/merchant/*`):** KPI Overview (`screens/merchant-dashboard/`), 3-Bucket Wallet Header (`Available`, `Locked Escrow`, `Disputed Reserve`), Instant Withdrawal modal (`screens/merchant-withdrawal-modal/`), Multi-Step Creation Wizard (`screens/merchant-creation-wizard/`), Deliverable Upload Vault (`screens/merchant-deliverable-vault/`), CRM table, and Tax Invoice exports.
4. **Group 4 — Buyer Portal, Support & Settings (`/dashboard/buyer/*` & `/settings/*`):** Active Milestones timeline (`screens/buyer-dashboard/`), auto-release countdowns, Deliverable Review Console (`screens/buyer-deliverable-review/` with `Approve & Release`, `Request Revision`, `Open Dispute`), Support Ticket Chat (`screens/support-ticket-chat/`), Notification Bell popover, and 8-Tab Settings (`screens/user-settings/`).
5. **Group 5 — Stealth Admin Portal & Broadcast Studio (`/[admin_path]/*`):** Admin Command Center (`screens/admin-command-center/`), 3-Bucket User Inspector (`screens/admin-user-inspector/`), KYC Queue (`screens/admin-kyc-queue/`), Ledger & Disbursements Desk with Maker-Checker Dual Approval (`screens/admin-disbursements/`), Dispute Arbitration Split-Screen (`screens/admin-dispute-arbitration/`), Broadcasts & Newsletter Studio (`screens/admin-broadcasts-studio/` with 3-Step Audience Filter & Dispatch Telemetry), Queue & Email/SMS Dispatch Logs, Audit Trail, and 8 Zero-JSON Settings modules (`screens/admin-settings/`).

---

## 4. Template for Prompt 3: Backend Systems & API Engineering Prompt

**Purpose:** Ready-to-paste prompt for the Backend Systems Engineer (`backend_engineer_agent_md.md`, `laravel_agent_md.md`, or `nestjs_agent_md.md`) inside `<AI_World>/[ProjectName]/` to build the complete, production-ready backend architecture, double-entry ledger, state machines, notification engine, and RESTful APIs.

```markdown
# Backend Systems & API Production Build Specification: [Venture Name]

Set your active project root to `<AI_World>/[ProjectName]/`. Before planning, scaffolding, or writing any backend code, read and assimilate all attached specifications:
- Project Documentation Suite:
  - @[<AI_World>/[ProjectName]/docs/01_EXECUTIVE_COUNCIL_BLUEPRINT.md]
  - @[<AI_World>/[ProjectName]/docs/02_PRODUCT_REQUIREMENTS_PRD.md]
  - @[<AI_World>/[ProjectName]/docs/03_GTM_SALES_AND_COPY_PLAYBOOK.md]
- Master Backend Specifications & Framework References:
  - Universal Backend Spec: @[<AI_World>/Agents/backend_engineer_agent_md.md]
  - Framework Implementation (select based on project stack):
    - Laravel: @[<AI_World>/Agents/laravel_agent_md.md] & @[<AI_World>/Agents/references/laravel/architecture-ledger-and-repos.md] & @[<AI_World>/Agents/references/laravel/ops-queues-and-qa.md]
    - NestJS: @[<AI_World>/Agents/nestjs_agent_md.md] & @[<AI_World>/Agents/references/nestjs/architecture-ledger-and-prisma.md] & @[<AI_World>/Agents/references/nestjs/ops-queues-and-qa.md]
- Shared Engineering Policy: @[<AI_World>/Agents/references/shared/engineering-and-agent-policy.md] (resolve latest stable compatible framework/package releases at implementation time; record exact resolved versions in project manifests and lockfiles, never in reusable guidance).
- Shared Regulatory, Multi-Persona & Operations References:
  - @[<AI_World>/Agents/references/shared/multi-persona-suites-and-workflows.md]
  - @[<AI_World>/Agents/references/shared/operating-modes-and-privacy.md]
  - @[<AI_World>/Agents/references/shared/admin-settings-and-tickets.md]
  - @[<AI_World>/Agents/legal_regulatory_agent_md.md]
  - @[<AI_World>/Agents/cybersecurity_pentest_agent_md.md]

## 1. Non-Negotiable Backend Production Invariants

1. **API Documentation Handshake First (`docs/API_DOCUMENTATION.md`):**
   - The backend engineer MUST author comprehensive, interactive OpenAPI documentation and `docs/API_DOCUMENTATION.md` detailing every route, query parameter, request DTO, response envelope, and validation error schema before frontend engineers wire the dependent integrations.
   - Smoke-test affected endpoints for reachability and expected responses before the dependent integrations are wired.
2. **5-Tier Clean Backend Architecture:**
   - **Requests / DTOs:** Strict payload validation (`FormRequest` in Laravel / DTO with `class-validator` in NestJS).
   - **Controllers:** Thin orchestrators ($\le 150$ lines), zero inline SQL/ORM calls, zero direct transaction orchestration.
   - **Services / Actions:** Encapsulates business logic, state machine transitions, and database transactions ($\le 200$ lines).
   - **Repositories:** Abstract contracts + concrete database implementations (all database interactions isolated here).
   - **Resources / Transformers:** JSON API envelope (`{ data, meta }`), PII data masking, integer minor subunits formatting.
3. **Financial Precision & 3-Bucket Sub-Wallet Double-Entry Ledger:**
   - Store all monetary values strictly as **64-bit integer subunits** (`kobo`/`cents`).
   - Every user wallet has 3 sub-wallet buckets: `Available`, `Locked Escrow`, `Dispute Reserve`.
   - Fund transfers and escrow locks must execute in atomic database transactions with ascending-ID row locking (`SELECT ... FOR UPDATE`) to guarantee balance conservation and prevent deadlocks (PostgreSQL `40P01`).
4. **Idempotency & Concurrency Guarantees:**
   - Enforce stable `Idempotency-Key: <uuid>` values on financial/checkout/critical client mutations (`POST`, `PATCH`, `DELETE`); classify provider webhooks separately using authenticated provider event/operation identity.
   - Use the shared durable scoped idempotency contract: authenticate/authorize, scope keys by tenant/principal/operation, compare request fingerprints, and commit replayable outcomes with business mutations in the authoritative database. Redis may cache results, but expiry/cache failure must not permit a second financial effect. Reconcile unknown provider outcomes with the same provider key.
   - Optimistic concurrency control (OCC) version counters on stateful entities to prevent race conditions.
5. **Stateless Bearer Authentication & Multi-Guard Security:**
   - Protected upstream APIs use stateless Bearer tokens (`Authorization: Bearer <token>`) with Sanctum / Passport JWT. Classify login/signup, OAuth callbacks, signed guest resources and provider webhooks separately with their appropriate verification boundaries; browser BFF routes follow the shared session/CSRF policy.
   - Multi-guard route isolation (`admin-api` vs `user-api`).
   - Google OAuth 2.0 / 2.1 token verification endpoint (`POST /api/v1/auth/google`).
   - Step-up authentication: require 6-digit TOTP / password re-auth for sensitive actions (bank account changes, withdrawals, API keys).
6. **Live API Endpoints for Fees, Settings & Caps (Zero Stale Data):**
   - Provide live, dynamic endpoints for fees (`GET /api/v1/fees`, `POST /api/v1/fees/calculator`), transaction caps (`GET /api/v1/limits`), and platform configuration (`GET /api/v1/settings`).
   - Frontend dashboards and calculators consume these live endpoints dynamically; never allow hardcoded fees.
7. **Centralized Notification Engine (`NotificationDispatcherService`):**
   - Centralized service reading dynamic SMTP/SMS settings from `PlatformSetting`.
   - Checks recipient preferences (`UserNotificationPreference`), honoring marketing opt-outs while enforcing transactional and security alerts.
   - Dispatches post-commit (`ShouldQueueAfterCommit` in Laravel / BullMQ in NestJS) and records dispatch logs in `NotificationDispatchLog`.
8. **Admin Desks & Maker-Checker Dual Control:**
   - Dedicated APIs for all 8 Operational Admin Desks.
   - Maker-Checker dual control on high-value disbursements, platform fee updates, and manual ledger adjustments.
   - Admin Broadcasts Studio endpoint (`POST /[admin_path]/broadcasts`) with audience filtering and chunked batch dispatching.
9. **Production-Grade Seeders (`DatabaseSeeder`) & Test Accounts:**
   - Idempotent seeders populating rich test accounts for all 5 Personas (Super Admin, Merchant/Provider, Buyer/Client, Organization Team, Counterparty Guest).
   - Populate realistic records across all lifecycle states (pending, active escrow, in-review, disputed, completed) with authentic minor subunits. Document all test accounts in `docs/SETUP_CHECKLIST.md` (strictly never on the UI).
10. **Strict Zero-Mock Runtime Rule:**
    - Connect directly to actual vendor API endpoints (official sandbox or live). Absolute ban on runtime mock drivers.
11. **Environment Configuration & Safe Key Management:**
    - Exhaustive `.env.example`, boot-time schema validation, automated key pickup from `<AI_World>/test_keys.txt`.

## 2. First Action: Implementation Plan & API Documentation Draft
1. Generate an **Implementation Plan & Granular Task List** artifact covering database schema, migrations, 5-tier modules, ledger tests, and `docs/API_DOCUMENTATION.md` (publishing the API contract before dependent frontend integration).
2. Consult specific skills from `~/.agents/skills/` on-demand only if required for a specific edge case.
```

---

## 5. Template for Prompt 4: Frontend Client & UI Systems Engineering Prompt

**Purpose:** Ready-to-paste prompt for the Frontend Systems Engineer (`frontend_engineer_agent_md.md`, `nextjs_agent_md.md`, `react_native_agent_md.md`, or `flutter_agent_md.md`) inside `<AI_World>/[ProjectName]/` to build the complete, production-ready client application with 100% design fidelity.

```markdown
# Frontend Client & UI Systems Production Build Specification: [Venture Name]

Set your active project root to `<AI_World>/[ProjectName]/`. Before planning, read the project and role specifications relevant to the change. For web work, use the API contract only for changes that depend on backend behavior. For native work, follow the selected mobile role’s prerequisites.
- Project Documentation Suite:
  - @[<AI_World>/[ProjectName]/docs/01_EXECUTIVE_COUNCIL_BLUEPRINT.md]
  - @[<AI_World>/[ProjectName]/docs/02_PRODUCT_REQUIREMENTS_PRD.md]
  - @[<AI_World>/[ProjectName]/docs/03_GTM_SALES_AND_COPY_PLAYBOOK.md]
  - @[<AI_World>/[ProjectName]/docs/04_UI_UX_DESIGN_PROMPTS.md]
  - Backend API contract for dependent integrations: published OpenAPI or `docs/API_DOCUMENTATION.md`.
- Master Frontend Specifications & References:
  - Universal Frontend Spec: @[<AI_World>/Agents/frontend_engineer_agent_md.md]
  - Web Implementation (Next.js): @[<AI_World>/Agents/nextjs_agent_md.md] & @[<AI_World>/Agents/references/nextjs/design-forms-and-ux.md] & @[<AI_World>/Agents/references/nextjs/dashboards-seo-and-qa.md]
  - Mobile Implementation: @[<AI_World>/Agents/react_native_agent_md.md] or @[<AI_World>/Agents/flutter_agent_md.md]
- UI Design Source-of-Truth:
  - Inspect @[<AI_World>/[ProjectName]/screens/] first! (`code.html`, `screen.png`, `DESIGN.md`).

## 1. Non-Negotiable Frontend Production Invariants

1. **Mandatory Pre-Execution Implementation Plan & Task List:**
   - Before creating, scaffolding, or modifying any frontend code, views, routes, or UI components, you MUST generate an **Implementation Plan & Granular Task List** (with step-by-step checkboxes `[ ]` $\rightarrow$ `[x]`). Map out all routes, component breakdown trees, separated types/interfaces, Axios endpoints, and QA gates.
2. **`screens/` Folder First & Strict Layout Preservation Invariant:**
   - Inspect `<ProjectRoot>/screens/` first. Faithfully implement every screen design in `screens/`.
   - **The layout of the design must NOT be changed unless explicitly stated by the user.** Grid structures, column arrangements (e.g. 3-column layouts stay 3 columns), flex axes, card positions, and section sequences from `code.html` and `screen.png` are frozen invariants. Never rearrange or alter layouts for developer convenience.
3. **Exact Marketing & Legal Copywriting Preservation (Verified Pre-Dev):**
   - Static and marketing pages must keep their exact copywriting from design files, **especially legal pages** (Terms of Service, Privacy Policy, NDPA 2023 / GDPR Compliance, Cookie Policies, Risk Notices, FCCPC disclosures), after checking the project approval record and evidence for regulated disclosures.
   - Never replace, summarize, or alter verified copy with generic filler, placeholder text, or "Lorem Ipsum".
4. **Live Dynamic Data for Dashboards, Fees, Settings & Caps (Zero Stale Data):**
   - Dashboards, financial telemetry cards, fee breakdown calculators, system settings, and transaction caps (Tier 0/1/2 limits, withdrawal limits, escrow periods) must **ALWAYS fetch real live values dynamically from the backend API** via a centralized **Axios** client (`src/lib/axios.ts`).
   - Never hardcode fee percentages, caps, or configuration numbers as static strings/constants in client code.
   - Confirm reachability and the expected response for affected backend endpoints before wiring their UI integrations.
5. **Forms Architecture: Prefilling Rules & Disabled Submit Buttons:**
   - **Creation Forms Start Blank:** Form fields on creation/new screens must **never be prefilled** with default or demo values; inputs start completely blank with clear, accessible placeholder text.
   - **Prefilling Authorized for Edits & Existing Collected Data:** Prefilling is strictly authorized and expected for: (a) update/edit workflows (prefilled with entity's current live data from API), and (b) when data was already collected in earlier wizard steps or exists in the authenticated session/profile (to eliminate redundant manual entry).
   - **Conditionally Disabled Continue/Submit Buttons:** Continue and submit buttons must remain **disabled** (`disabled` attribute, `aria-disabled="true"`, visual disabled styling e.g. `opacity-50 cursor-not-allowed`) until all required fields, personal information (PI), and validation rules are fully filled, valid, and processed.
6. **Framework-First Styling, Zero Inline Styling & Reusable Style Sheets Fallback:**
   - All styling must strictly follow proper frameworks (Tailwind CSS, Radix UI / Shadcn UI primitives, CSS Custom Properties).
   - **Strictly ban inline styling** (`style={{ ... }}` in JSX / `style="..."` in HTML).
   - Configure theme tokens in Global CSS (`globals.css` with CSS Custom Properties).
   - If custom styling is required (if!) because designs cannot be achieved through utility classes, style sheets can be utilized. But custom styles must **never be inline**, must **never be tied to a single component or page**, and **must be reusable** across the application design system (e.g. `.mesh-gradient-surface`, `.glass-blur-card`, `.tactile-press-scale`).
7. **Modular Component Breakdown & Strict File-Length Ceilings:**
   - Thin page orchestrators ($\le 80\text{--}150$ lines for `page.tsx`).
   - Concise component files (target $\le 150\text{--}200$ lines, absolute maximum $250$ lines).
   - Standalone modals and dialogs in `src/components/modals/` with typed prop interfaces. Never inline modal JSX in pages or table rows.
8. **Strict Separation of Types & Interfaces:**
   - Zero inline type/interface declarations in components or hooks.
   - Isolate in `src/types/` (domain models, branded IDs) and `src/interfaces/` (API contracts, modal props).
9. **Complete 5-Persona UI Suites & Role Workspace Switcher:**
   - Merchant Studio & 3-Bucket Wallet (`Available`, `Locked Escrow`, `Dispute Reserve`).
   - Buyer Portal, Milestones Timeline, and Deliverable Review Console (`Approve`, `Revision`, `Dispute`).
   - Counterparty Guest Portal (`/p/[token]`) with fee breakdown and 1-click post-payment account claim.
   - Organization Team Switcher (`OWNER`, `ADMIN`, `FINANCE_MANAGER`, `OPERATIONS_MEMBER`, `VIEWER`).
   - Role-Segregated Stealth Admin Portal with all 8 Operational Desks and Maker-Checker dual control modals.
10. **Mandatory Custom Form Controls & Zero Native Defaults:**
    - Prohibit native browser `<select>`, `<input type="date">`, `<input type="time">`. Always use Radix-backed custom select, popover calendar (`react-day-picker`), and segmented pickers.
11. **Absolute Ban on UI Test Credentials & Zero AI-Slop Copy:**
    - Never display test credentials or demo buttons on UI.
12. **Complete Environment Configuration & Runtime Zod Schema Validation:**
    - `.env.example` with safe local defaults, runtime validation with Zod (`src/env.mjs`).

## 2. First Action: Implementation Plan & Component Inventory
1. Inspect the relevant assets under `<ProjectRoot>/screens/` and author the **Implementation Plan & Granular Task List** before writing code. For API-dependent web changes, verify affected endpoints against published OpenAPI or `docs/API_DOCUMENTATION.md` before implementing those integrations. Continue independent web UI work when an endpoint is unavailable.
2. Consult specific skills from `~/.agents/skills/` on-demand only if required for a specific edge case.
```
