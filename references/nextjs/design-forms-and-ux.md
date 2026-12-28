# Next.js Reference: Implementation Plans, Design Fidelity, Forms, Axios Live Data & Architecture

> **Context Pointer Target:** Loaded by [`nextjs_agent_md.md`](../../agents/nextjs_agent_md.md) when planning implementations, designing UI components, setting up global CSS themes, drafting missing screen designs, building forms, modals, or Axios live API integrations.
> **Live Best-Practice Rule:** Consult official Next.js (`https://nextjs.org/docs`), React (`https://react.dev`), Tailwind CSS (`https://tailwindcss.com/docs`), and Shadcn UI documentation for current patterns. Consult one specific workspace skill only when a concrete edge case requires it; do not scan or preload a skill list.

---

## 1. Mandatory Pre-Execution Implementation Plan & Task List Protocol

Before creating, scaffolding, or modifying any frontend code or component files, the developer MUST author a dedicated **Implementation Plan & Task List** artifact (or checklist in `docs/`):
1. **Scope & Screen Inventory:** Map every screen to be built against `screens/*/code.html`, `screen.png`, and `DESIGN.md`.
2. **Component Breakdown Tree:**
   - Thin Page Orchestrator: `page.tsx` ($\le 80\text{--}150$ lines).
   - Domain Sub-Components: `src/components/features/<domain>/` (each $\le 150\text{--}200$ lines).
   - Standalone Modals: `src/components/modals/`.
3. **Global CSS Theme Tokens:** Declare CSS Custom Properties for colors (`--primary`, `--accent`, `--background`, `--foreground`) and typography (`--font-sans`, `--font-serif`).
4. **Axios Endpoints & Data Contracts:** Specify the exact backend routes to fetch live data from, request/response DTO interfaces, and error handling states.
5. **Granular Ordered Checklist:** Step-by-step checklist with checkboxes (`[ ]` $\rightarrow$ `[x]`) tracking execution progress.
6. **Verification & QA Gates:** Accessibility (WCAG 2.1 AA), responsive viewport tests (mobile <768px, desktop >1024px), and unit/e2e tests.

---

## 2. Design Source-of-Truth Mandate (`screens/`), Layout Preservation & Reusable Framework Styling

### A. Non-Negotiable `screens/` Folder Protocol & 100% Layout Preservation
- **Inspect `screens/` First:** Prior to writing or styling ANY UI code, inspect the `<ProjectRoot>/screens/` directory (`screens/*/code.html`, `screen.png`, `DESIGN.md`).
- **Non-Negotiable Layout Preservation Invariant:** The layout of the design must **NOT be changed unless explicitly stated by the user**. What is on the left stays on the left; a 3-column grid stays a 3-column grid; cards above stay above. Grid structures, column counts, flex directions, section sequences, and spatial positioning established in `code.html` and `screen.png` are frozen. Developers must never alter or rearrange layouts for developer convenience.
- **Strict Implementation Fidelity:** The implementation **MUST strictly match** the layout structure, colors, font families, font sizes, line heights, letter spacing, padding, margins, border radii, and elevation shadows defined in `screens/*/code.html`.
- **Authentic Marketing & Legal Copywriting (Verified Pre-Dev):** Static and marketing pages must strictly preserve their exact copywriting from `code.html` and `DESIGN.md`, **especially legal pages** (Terms of Service, Privacy Policy, NDPA 2023 / GDPR Compliance, Cookie Policies, Risk Warnings, Dispute Disclosures, and FCCPC fee transparency). Preserve exact approved copy; check its project approval record and current evidence before treating legal disclosures as verified. A design file alone does not establish approval. Flag missing approval or conflicting claims to the responsible owner and continue independent work without inventing approval or silently rewriting the disclosure. Never summarize, rewrite, or replace verified copy with generic filler or "Lorem Ipsum".

### B. Framework-First Styling, Zero Inline Styling & Reusable Style Sheets Fallback
- **Framework-First Styling Standard:** All styling must strictly follow proper frameworks (Tailwind CSS, Radix UI, Shadcn UI primitives, and CSS Custom Properties).
- **Strict Prohibition on Inline Styling:** Developers must **NEVER use inline styling** (`style={{ ... }}` in JSX / `style="..."` in HTML) for layout, positioning, typography, colors, or visual effects.
- **Centralized Global CSS Tokens:** All primary theme colors, neutral surfaces, accent highlights, and font families must be configured as CSS Custom Properties in `src/app/globals.css` (`:root` and `.dark` variables or Tailwind CSS `@theme` block). Changing a theme color in `globals.css` must seamlessly propagate across the entire application.
- **Reusable Style Sheets Fallback:** If custom styling is genuinely required (if!) because designs cannot be achieved through Tailwind utilities or Shadcn default variants, style sheets can be utilized. However, custom styles must **never be inline**, must **never be tied to one component or page**, and **must be reusable** across the application design system (e.g., `.mesh-gradient-surface`, `.glass-blur-card`, `.tactile-press-scale` defined in `globals.css`).

### C. Autonomous Design Drafting Protocol (When Missing from `screens/`)
When a screen does NOT exist in `<ProjectRoot>/screens/`, draft a high-craftsmanship, anti-slop design using active design skills:
1. **Synthesize Semantic System (`design-md` & `stitch-design-taste`):**
   - Extract the visual atmosphere and design tokens from neighboring screens in `screens/*/DESIGN.md`.
   - Structure the derived design across 7 pillars: Atmosphere, 3-Layer Token Palette, Typography Scale, Component Stylings, Layout Principles, Motion Philosophy, and Anti-Patterns.
2. **Apply Anti-UI-Slop Playbooks (`ui-taste` & `stitch-design-taste`):**
   - NO Emojis as UI Icons (use Lucide SVG icons `lucide-react` exclusively).
   - NO Inter Font as Default (use Geist, Plus Jakarta Sans, Outfit, Cabinet Grotesk).
   - NO Pure Black (`#000000`) (use `zinc-950` / `slate-950`).
   - NO Neon/Outer Glow Shadows (use soft, diffused ambient shadows).
   - NO Generic 3-Column Equal Card Rows (use asymmetric bento grids or interactive spreads).
   - NO Filler UI Copy (ban "Elevate", "Seamless", "Unleash", "Next-Gen").

---

## 3. Component-First Architecture, Standalone Modals & File-Length Ceilings

### A. Component-First Directory Structure
Every UI element must be built modularly in its proper component folder:
- `src/components/ui/` — Base primitives (`button.tsx`, `input.tsx`, `badge.tsx`, `card.tsx`, `dialog.tsx`, `dropdown-menu.tsx`, `tabs.tsx`).
- `src/components/shared/` — Global reusables (`navbar.tsx`, `footer.tsx`, `workspace-switcher.tsx`, `notification-bell.tsx`, `user-nav.tsx`, `breadcrumbs.tsx`).
- `src/components/modals/` — Standalone dialogs, drawers, and confirmation modals.
- `src/components/forms/` — Reusable form inputs, currency steppers, file dropzones, multi-step progress bars.
- `src/components/tables/` — Reusable data table headers, pagination bars, column pickers, facet popovers.
- `src/components/features/[domain]/` — Feature-specific domain components (`wallet-card.tsx`, `milestone-item.tsx`, `dispute-timeline.tsx`).

### B. Standalone Modals Mandate
- **Zero Embedded Dialog Bloat:** Never declare complex dialog/modal JSX or multi-step wizard forms inline inside pages or table rows.
- **Standalone Export Pattern:** Every modal, drawer, or sheet must live in `src/components/modals/` (or `src/components/features/[domain]/modals/`) with its own clear prop contract (`isOpen`, `onClose`, `onSuccess`), internal state management, and accessible focus trap (`@radix-ui/react-dialog`).

### C. Strict File-Length Ceilings & Thin Page Orchestrators
- **Page Orchestrator Rule:** `page.tsx` files should be thin orchestrators ($\le 80\text{--}150$ lines) that fetch data, check permissions, and compose modular feature components.
- **Strict Size Limits:** Target $\le 150\text{--}200$ lines, absolute maximum $250$ lines for any single file. If a component exceeds 200 lines, immediately break it down into focused sub-components.

---

## 4. Forms Architecture: Creation vs Edit Prefilling Rules & Disabled Submit States

### A. Creation Forms: Zero Prefilled Values
- **Rule:** Form fields across all creation/new screens (login, register, checkout, onboarding, settings, creation wizards, modals) must **NEVER be prefilled** with default or demo values (e.g. `value="test@example.com"`).
- **Clear Placeholder Guidance:** All creation inputs must start completely blank and use clear, accessible, intuitive `placeholder="..."` hints only.

### B. Authorized Exceptions Where Prefilling IS Required
1. **Update / Edit Workflows:** Forms modifying existing entities (e.g. edit profile, edit scheduled transfer, update bank account, change security settings) MUST be prefilled with the entity's current live data from the API so the user can see and modify existing attributes.
2. **Existing or Previously Collected Data:** In multi-step wizards or checkout funnels where user information has already been collected in earlier steps or already exists in the authenticated user profile (e.g. name, verified email, phone, billing address), prefill these fields to streamline the user experience and eliminate redundant typing.

### C. Conditionally Disabled Continue & Submit Buttons
- **Rule:** Continue and Submit buttons must remain **disabled** until all required fields, personal information (PI), and validation criteria are fully processed and filled.
- **Implementation:**
  - Bind button `disabled={!isFormValid || isSubmitting}` attribute.
  - Apply accessible ARIA attributes (`aria-disabled={!isFormValid}`).
  - Provide distinct visual disabled styling (e.g. `opacity-50 cursor-not-allowed pointer-events-none`).
  - Enable the button smoothly as soon as all required inputs satisfy validation schemas.

### D. Multi-Step Wizards for Long Forms (>4–5 Fields)
Split any form with >4–5 inputs into logical step components (`Step1*.tsx`, `Step2*.tsx`, `Step3*.tsx` inside a shared `MultiStepWizardShell` component) with a visual progress bar, `aria-live` step announcements, per-step `zod` validation, `Back` / `Continue` navigation, preserved draft state, and client-generated `Idempotency-Key` headers on submit.

---

## 5. Live Backend Data Fetching via Axios, Zero Mocking & Dynamic Financial Data

### A. API Confirmation for Affected Integrations
- Apply the shared [frontend API verification gate](../frontend/xss-cookies-forms-and-live-data.md#frontend-api-verification-gate) before implementing UI integrations that depend on backend behavior.

### B. Strict Prohibition on Runtime Mocking
- Runtime frontend components, pages, widgets, telemetry cards, and charts must **NEVER mock API calls** or display hardcoded stub arrays/objects.
- All widgets and views must fetch live, authentic data from backend endpoints using **Axios** (`src/lib/axios.ts`).

### C. Centralized Browser Axios Client (`src/lib/axios.ts`)

Browser calls use same-origin BFF routes. The BFF authenticates the HttpOnly session, checks resource authorization and CSRF controls for mutations, then attaches Bearer credentials upstream in a server-only client. Do not reuse this browser module for Server Components; use the server-only forwarder there. Define the BFF route prefix in the project contract and never expose private upstream tokens through public environment variables.

```typescript
'use client';

import axios from 'axios';

export const apiClient = axios.create({
  baseURL: '/api/v1', // Same-origin BFF prefix, not a direct upstream API URL.
  headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
  timeout: 15000,
});

// The browser sends its same-origin HttpOnly session cookie automatically.
// Mutations must supply the project's CSRF token where required; the BFF
// validates it and/or the configured origin policy before forwarding.
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && !window.location.pathname.startsWith('/auth/')) {
      window.location.href = '/auth/login?expired=1';
    }
    return Promise.reject(error);
  },
);
```

Keep credentials in HttpOnly storage and forward upstream authorization server-side. An explicitly chosen decoupled SPA may instead keep short-lived access tokens only in memory with a protected HttpOnly refresh route; memory-held tokens are still exposed to active same-page XSS. Never persist raw tokens in localStorage or script-readable cookies.

### D. Triad Lifecycle State Handling
Every widget, chart, and table must provide explicit visual states:
- **Loading State:** Dimensionally accurate skeleton loaders matching final layout dimensions (zero CLS < 0.1).
- **Error State:** Friendly human-readable error alert with retry button.
- **Empty State:** Composed illustration and single clear primary action button.

### E. Dynamic Live Fetching for Fees, Settings & Caps (Zero Stale Data)
- **Mandate:** Dashboards, billing screens, fee calculators, transaction caps, tier limits (Tier 0/1/2 limits), and system configuration settings must **ALWAYS fetch live values dynamically from the API** (`GET /api/v1/settings`, `GET /api/v1/fees`, `GET /api/v1/limits`).
- **Strict Prohibition on Hardcoded Financial Constants:** Never hardcode fee percentages (e.g., "1.5% + ₦100" or "$0.30"), transaction caps, withdrawal limits, or escrow timing rules as static strings or constants in Next.js views or components.
- **Rationale:** Financial regulations, payment gateway tariffs, and operational risk limits fluctuate. Hardcoded numbers lead to stale data, user disputes, ledger imbalances, and regulatory non-compliance. Always synchronize with the backend single source of truth.

---

## 6. Separated Types/Interfaces & Google OAuth

### A. Strict Separation of Types & Interfaces (`src/types/` & `src/interfaces/`)
- **Zero Inline Type/Interface Definitions:** Never declare TypeScript `interface` or `type` definitions inline inside React page/layout/component files (`*.tsx`), custom hooks (`use*.ts`), or API client actions.
- **Dedicated Type Directories:** Organize all TypeScript contracts into `src/types/` & `src/interfaces/`:
  - `src/types/`: Domain entity types (`auth.types.ts`, `wallet.types.ts`, `persona.types.ts`), branded nominal IDs (`UserId`, `WalletId`).
  - `src/interfaces/`: API request/response contracts, component prop interfaces.

### B. ABSOLUTE BAN on Displaying Test/Demo Credentials on the Platform UI
- **Zero UI Leaks of Credentials:** NEVER render demo/test credentials, auto-fill demo login buttons, or credential hint callouts on `/auth/login`, `/auth/register`, or anywhere on the UI.
- Test and seed credentials belong strictly in backend seeders and `docs/SETUP_CHECKLIST.md`.

### C. Mandatory End-to-End OAuth (Google Universal Minimum)
- Implement **working OAuth 2.0 / 2.1 authentication (at minimum *"Continue with Google"* on both `/auth/login` and `/auth/register`)** using Authorization Code + PKCE + `state` CSRF protection or Google Identity Services (`id_token`) verified by backend.
- Never render an un-wired or placeholder OAuth button. Include loading states and graceful error handling.

---

## 7. Mandatory Custom Form Controls & Zero Native Defaults

To ensure cross-platform visual consistency, keyboard accessibility, and cohesive design system styling, native browser form pickers are strictly prohibited:
1. **Never use `<select>`:** Always use `@radix-ui/react-select` (`Select`, `SelectTrigger`, `SelectContent`, `SelectItem`).
2. **Never use `<input type="date">` or `<input type="datetime-local">`:** Always use custom `Calendar` (`react-day-picker`) composed within a Radix `Popover` using `date-fns`.
3. **Never use `<input type="time">`:** Use custom segmented buttons (Hour, Minute, AM/PM) or scrollable popover pickers.
4. **Never use unstyled browser checkboxes or radios:** Always use `@radix-ui/react-checkbox`, `@radix-ui/react-radio-group`, and `@radix-ui/react-switch`.
