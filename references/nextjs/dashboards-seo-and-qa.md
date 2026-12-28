# Next.js Reference: Multi-Persona App Router Hierarchy, Data Tables, Notifications, SEO/GEO & QA

> **Context Pointer Target:** Loaded by [`nextjs_agent_md.md`](../../agents/nextjs_agent_md.md) when scaffolding multi-persona routes, building dashboards and data tables, wiring real-time notifications, implementing SEO/GEO metadata, or writing Vitest/Playwright tests.
> **Live Best-Practice Rule:** Always consult official Next.js App Router documentation (`https://nextjs.org/docs`) and React docs (`https://react.dev`) for current API signatures (including asynchronous `params` and `searchParams` Promises in Next.js).

---

## 1. Unified Multi-Persona App Router Directory Hierarchy

Maintain clean route separation across public marketing perimeter, legal suite, counterparty guest portal, standalone auth, multi-persona customer/merchant workspaces, and stealth admin portal:

- **`src/app/(marketing)/`** — Public static perimeter:
  - `page.tsx` (Landing page: Hero, PAS, Interactive Demo/Preview, Social Proof, FAQ)
  - `pricing/page.tsx` (Transparent tiers, billing switch, interactive fee + 7.5% VAT calculator)
  - `about/page.tsx` (Origin story, leadership, CAC corporate disclosures in `NIGERIA_VENTURE` mode)
  - `contact/page.tsx` (Concise/stepped inquiry form, 1-click WhatsApp support desk, SLA badge)
  - `faq/page.tsx` (Searchable categorized FAQ accordion)
  - `status/page.tsx` (Real-time uptime monitor for API, Webhooks, Transfers, Queues, Web App)
- **`src/app/(marketing)/(legal)/`** — Mandatory 5-document legal suite:
  - `terms/page.tsx`, `privacy/page.tsx` (NDPA 2023 & GDPR compliant), `refunds/page.tsx`, `security/page.tsx` (Non-custodial TSP & encryption disclosure), `cookies/page.tsx`
- **`src/app/p/[token]/`** (or `/checkout/[reference]`) — **Counterparty / Guest Magic-Link Portal:**
  - `page.tsx` (Zero-signup proposal/invoice/ticket preview, itemized fee + VAT disclosure, instant escrow funding/payment, and 1-click post-payment *"Claim Your Account"* conversion card)
- **`src/app/auth/`** — Standalone 7-route authentication suite (`login` [with Google OAuth], `register` [minimal-entry + Google OAuth], `callback/[provider]` [OAuth PKCE + state exchange], `forgot-password`, `reset-password`, `verify-email`, `mfa`) + post-signup progressive onboarding wizard.
- **`src/app/(dashboard)/dashboard/`** — Role-Adaptive Customer, Merchant & Team Workspace:
  - `page.tsx` (Role-aware KPI overview, 3-Bucket Sub-Wallet header for Merchants, Active Milestones/Orders timeline for Buyers, KYC Tier banner)
  - `merchant/` (Multi-step creation wizard, deliverable upload vault, NUBAN payout & settlement center, customer CRM, tax invoice exports)
  - `buyer/` (Funded contracts/orders/passes tracker, deliverable inspection & 1-click approve/revision/dispute console, tax receipt vault, refund tracker)
  - `[models]/page.tsx` & `[models]/[id]/page.tsx` (`nuqs` server-paginated tables, full-page tabbed detail views, and rapid-triage slide-over drawers)
  - `tickets/page.tsx` & `tickets/[id]/page.tsx` (Split-pane support center & transaction-linked dispute escalation)
  - `settings/` (`profile`, `security` [with Connected OAuth Accounts manager], `notifications`, `team`, `billing`, `api-keys`, `merchant`, `account`)
  - `activity/page.tsx` (Personal security, consent, & session audit log)
- **`src/app/(admin)/[admin_path]/`** — Role-Segregated Stealth Admin Portal:
  - All **8 Operational Admin Desks** (`/dashboard`, `/users`, `/kyc`, `/transactions`, `/disbursements`, `/disputes`, `/broadcasts` [including `/broadcasts/new` 3-step filtered audience & multi-channel composer wizard and `/broadcasts/[id]` telemetry/retry inspector], `/system` [including Email/SMS Dispatch Logs], `/tickets`, `/audit-logs`) + **8 Zero-JSON Admin Settings Views** (`/settings/*` with live *"Send Test Email"* modal, OAuth Provider Credential cards, and Maker-Checker approval prompts).
- **`src/components/`** — Modular Component Architecture:
  - `ui/` (Primitives: button, input, badge, card, dialog, dropdown, tabs, tooltip)
  - `shared/` (Navbar, footer, workspace switcher, notification bell, user nav, breadcrumbs)
  - `modals/` (Standalone dialogs, drawers, confirmation sheets)
  - `forms/` (Reusable form inputs, currency steppers, file dropzones, multi-step progress bars)
  - `tables/` (Enterprise data table headers, pagination bars, column pickers, facet popovers)
  - `features/[domain]/` (Domain-specific components: wallet cards, milestone items, dispute timelines)
- **`src/types/` & `src/interfaces/`** — Dedicated data contracts & TypeScript interfaces directory (zero inline `interface` or `type` definitions allowed inside `src/app/`, `src/components/`, `src/hooks/`, or `src/lib/`).
- **Global Root Files:** `not-found.tsx`, `error.tsx`, `loading.tsx`, `sitemap.ts`, `robots.ts`, `public/llms.txt`, `public/llms-full.txt`, and `public/manifest.json` (PWA).

---

## 2. Server Components, Data Tables, Super Admin Controls & Notification Bell

- **Server Components & Thin Page Orchestrators:**
  - Keep pages and layouts as async Server Components by default; push `'use client'` strictly to interactive leaves. Always `await params` and `await searchParams` in Next.js.
  - Keep `page.tsx` files as thin orchestrators ($\le 80\text{--}150$ lines). Extract complex cards, tables, and forms into `src/components/features/` and `src/components/modals/`.
- **Enterprise Data Tables (Customer, Merchant & Admin Parity):**
  - Implement server-side pagination (`10`, `25`, `50`, `100`), multi-column sorting, multi-facet popover filters (Status, Persona/Tier, Date Range, Category), 300ms debounced search synced via `nuqs`, column visibility toggles, bulk selection bar, dimensionally accurate skeleton rows, and custom SVG empty states with primary CTAs.
- **Super Admin Re-Query Transactions & Relational Jump Navigation:**
  - **Re-Query Transaction Action:** Provide a 1-click **"Re-Query Gateway"** button on transaction detail views and table action dropdowns that calls the payment gateway API (Paystack, Stripe) directly to resolve stuck pending/processing states without database edits.
  - **Relational Jump Navigation:** Every entity link must be a clickable anchor with breadcrumb trails (`Transaction` $\rightarrow$ `User` $\rightarrow$ `Wallet` $\rightarrow$ `Dispute`) allowing administrators to jump across related records instantly.
  - **Account Controls:** Include freeze/activate buttons with mandatory audit reason modal, session revocation, and API key rotation.
- **In-App Notification Center & Preference Sync:**
  - Header notification bell with unread counter badge, category tabs (`All`, `Transactions & Escrow`, `Disputes & Support`, `Security`), optimistic 1-click *"Mark All as Read"*, deep links to target resources, and direct link to `/dashboard/settings/notifications`.
- **Idempotent Mutations & Payment Polling:**
  - Attach client-generated `Idempotency-Key` UUID to all payment, payout, and creation POST requests.
  - Implement graceful webhook status polling / SSE with clear user feedback on `/p/[token]` and checkout confirmation views.

---

## 3. SEO, Generative Engine Optimization (GEO) & Turnkey Documentation

- **Dynamic Metadata & Social Cards:** Implement `generateMetadata` (awaiting `params`), OpenGraph cards via `@vercel/og` (`app/api/og/route.tsx`), dynamic `app/sitemap.ts`, and `app/robots.ts` with explicit AI crawler rules (`GPTBot`, `ClaudeBot`, `PerplexityBot` allowed on public pages, disallowed on `/dashboard/*`, `/[admin_path]/*`, `/api/*`).
- **Structured Data (Schema.org JSON-LD):** Inject semantic JSON-LD on public pages (`SoftwareApplication`, `Organization`, `FAQPage`, `BreadcrumbList`, `Offer`).
- **GEO Discovery Endpoints:** Provide `public/llms.txt` and `public/llms-full.txt` summarizing product capabilities, APIs, and documentation for LLM discovery.
- **Turnkey Documentation Suite in `docs/`:**
  - Mandatory documentation suite must be maintained in `<ProjectRoot>/docs/` (NEVER in the root directory):
    - `docs/ARCHITECTURE.md` (System design, data models, auth flow, security boundaries)
    - `docs/DEPLOYMENT_GUIDE.md` (Zero-downtime deployment, environment configuration, SSL, DNS)
    - `docs/SETUP_CHECKLIST.md` (Local dev setup, seed credentials, environment variables, test runners)
    - `docs/TESTING.md` (Test matrix, coverage gates, E2E test scenarios)

---

## 4. Multi-Persona QA Gates & Verification Protocol

### Verification by change scope

For independent UI changes, verify the affected behavior with applicable type, lint, build, component, accessibility, or browser checks. Record any broader check that was skipped or blocked, together with the missing prerequisite and the scoped evidence. For API-dependent changes, run the applicable live integration and end-to-end checks. Run the full set of gates below for release verification.

- **Release Quality Verification Gates:**
  1. `npm run lint` & `npm run typecheck` (`tsc --noEmit`) — zero errors or warnings.
  2. `npm run test:unit` (Vitest + RTL) — testing multi-step wizard validation, Step-Up Auth modals, 3-bucket wallet rendering, table filters, and isolated types.
  3. `npm run test:e2e` (Playwright) — verifying end-to-end closed loops:
     - Minimal-entry `/auth/register` + Google OAuth callback.
     - Merchant multi-step creation $\rightarrow$ Counterparty `/p/[token]` funding & account claim.
     - Buyer deliverable review/release $\rightarrow$ Notification bell & preference toggles.
     - Super Admin Re-Query transaction $\rightarrow$ Maker-Checker approval desk.
     - NDPA/GDPR data export and account deletion flow.
  4. **WCAG 2.1 AA Compliance:** Full keyboard navigation, visible focus rings, `aria-live` step announcements, 44x44px touch targets, and Light/Dark mode contrast parity.

---

## 5. Environment Configuration, Key Management & Zod Schema Validation (`src/env.mjs`)

To guarantee that the frontend builds and runs deterministically without runtime crashes caused by missing keys:

1. **Exhaustive `.env.example` Template:**
   - Segregate public variables from private server variables:
   ```ini
   # Public Client Variables (Exposed to Browser Bundle)
   NEXT_PUBLIC_APP_URL=http://localhost:3000
   NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
   NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
   NEXT_PUBLIC_PAYSTACK_PUBLIC_KEY=pk_test_xxxxxxxxxxxxxxxx
   NEXT_PUBLIC_SENTRY_DSN=

   # Private Server-Only Variables (NEVER exposed to Client)
   APP_ENV=development
   INTERNAL_API_SECRET=dev-internal-secret-token
   AUTH_SECRET=dev-auth-secret-min-32-chars-long
   GOOGLE_CLIENT_ID=
   GOOGLE_CLIENT_SECRET=
   ```
2. **Type-Safe Validation via Zod (`src/env.mjs` or `src/lib/env.ts`):**
   ```typescript
   import { z } from 'zod';

   const serverSchema = z.object({
     APP_ENV: z.enum(['development', 'test', 'production']).default('development'),
     AUTH_SECRET: z.string().min(16),
     INTERNAL_API_SECRET: z.string().optional(),
   });

   const clientSchema = z.object({
     NEXT_PUBLIC_APP_URL: z.string().url(),
     NEXT_PUBLIC_API_URL: z.string().url(),
     NEXT_PUBLIC_PAYSTACK_PUBLIC_KEY: z.string().startsWith('pk_'),
   });

   export const env = {
     ...serverSchema.parse(process.env),
     ...clientSchema.parse({
       NEXT_PUBLIC_APP_URL: process.env.NEXT_PUBLIC_APP_URL,
       NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
       NEXT_PUBLIC_PAYSTACK_PUBLIC_KEY: process.env.NEXT_PUBLIC_PAYSTACK_PUBLIC_KEY,
     }),
   };
   ```
3. **Security Invariant:** Never prefix database passwords, JWT secrets, or payment private keys with `NEXT_PUBLIC_`.
