# NestJS Reference: 5-Tier Clean Architecture, Prisma, 3-Bucket Double-Entry Ledger & Multi-Guard Auth

> **Context Pointer Target:** Loaded by [`nestjs_agent_md.md`](../../agents/nestjs_agent_md.md) when designing module layers (Requests/DTOs, Controllers, Services, Repositories, Resources), Prisma schemas, 3-bucket financial ledgers, state machines, multi-persona guards, or third-party integrations.
> **Live Best-Practice Rule:** Consult official NestJS documentation (`https://docs.nestjs.com`), Prisma documentation (`https://www.prisma.io/docs`), for the latest patterns. Consult specialized workspace skills on-demand only when tackling edge cases.

---

## 1. 5-Tier Clean Architecture Mandate (Requests $\rightarrow$ Controllers $\rightarrow$ Services $\rightarrow$ Repositories $\rightarrow$ Resources)

Every backend domain module must enforce strict structural separation across five tiers. Controllers and services **MUST NEVER** execute raw Prisma ORM queries.

```
Incoming HTTP Request
       ↓
[1. Request / DTO] (`src/modules/<domain>/dto/` — class-validator + ValidationPipe)
       ↓
[2. Controller] (`src/modules/<domain>/controllers/` — Thin orchestrator, route guards, DTO passing)
       ↓
[3. Service / Domain Action] (`src/modules/<domain>/services/` — Business rules, state transitions, ledger tx)
       ↓
[4. Repository] (`src/modules/<domain>/repositories/` — Abstract IRepository & Concrete Prisma queries)
       ↓
[5. Resource / Serializer] (`src/modules/<domain>/resources/` — API envelope, PII scrubbing, minor subunit format)
       ↓
HTTP Response JSON ({ success: true, data: T, message: string, meta?: IPaginatedMeta })
```

### A. Tier 1: Requests & DTOs (`src/modules/<domain>/dto/`)
- Every HTTP route accepting payload data (mutation or query parameters) must define a dedicated DTO class.
- Apply type-appropriate `class-validator` decorators to every property. Use `@Type(() => Number)` only for non-monetary numeric fields whose accepted range is proven safe, with explicit range and integer validation where applicable; never apply numeric coercion to monetary fields.
- Monetary JSON fields must remain decimal integer strings during DTO validation. Validate syntax, sign, signed 64-bit range, and currency constraints exactly, then parse to `bigint` for domain arithmetic and explicitly serialize back to decimal strings. Do not use `Number`, `@Type(() => Number)`, or implicit numeric conversion for these fields; follow the [shared exact-money wire contract](../shared/engineering-and-agent-policy.md#financial-operations-and-json-contracts).
- Never allow unvalidated or loose `any` objects into controllers.

### B. Tier 2: Thin Controllers (`src/modules/<domain>/controllers/`)
- Controllers must be thin orchestrators ($\le 80\text{--}150$ lines).
- Responsibilities:
  1. Bind route decorators (`@Post()`, `@Get()`, `@Patch()`, `@Delete()`).
  2. Bind authentication and authorization guards (`@UseGuards(JwtAuthGuard, RolesGuard)`).
  3. Extract validated DTOs (`@Body() dto: CreateOrderDto`), query parameters (`@Query() query: FilterOrdersDto`), and user session (`@CurrentUser() user: IUserJwtPayload`).
  4. Delegate 100% of domain execution directly to the Service layer (`this.orderService.create(user.id, dto)`).
  5. Transform the resulting domain entity via a Resource serializer before returning.
- **Strict Rule:** Controllers must NEVER call `PrismaService`, write `prisma.*`, or perform business calculations.

### C. Tier 3: Services & Domain Actions (`src/modules/<domain>/services/`)
- Encapsulate all business workflows: validating preconditions, executing domain state machine transitions, running 3-bucket double-entry ledger transactions inside `prisma.$transaction(...)`, and emitting post-commit BullMQ events.
- **Repository Dependency Injection:** Services must inject abstract repository interfaces (`@Inject(ORDER_REPOSITORY) private readonly orderRepo: IOrderRepository`), never `PrismaService` directly.
- **Modularity:** Keep service files concise ($\le 150\text{--}200$ lines). For complex operations (e.g. Escrow Dispute Arbitration, Payout Execution), create dedicated single-action classes (`ArbitrateDisputeAction`, `ExecutePayoutAction`).

### D. Tier 4: Repositories (`src/modules/<domain>/repositories/` & `interfaces/`)
- Define repository interface contracts in `src/modules/<domain>/interfaces/` (e.g. `IOrderRepository.ts`) declaring generic finder and mutation methods (`findById`, `findManyPaginated`, `create`, `updateStatus`, `lockForUpdate`).
- Implement concrete repositories in `src/modules/<domain>/repositories/` (e.g. `OrderRepository.ts`) using `PrismaService`.
- 100% of Prisma queries (`prisma.order.findUnique`, `prisma.order.findMany`, deterministic `SELECT ... FOR UPDATE` row locking, relational includes) live exclusively inside repositories.

### E. Tier 5: Resources & Serializers (`src/modules/<domain>/resources/`)
- Transform internal Prisma models into sanitized client responses (`OrderResource.toJson(order)`).
- Enforce the standard envelope: `{ success: true, data: T, message: string, meta?: IPaginatedMeta }`.
- Strip sensitive internal fields: `password`, `twoFactorSecret`, `salt`, `is_internal_note: true`, gateway private credentials.
- Format 64-bit integer minor subunits (`amountKobo` / `amountCents`) into formatted currency figures while keeping exact integers accessible.

---

## 2. Prisma Release Selection & Multi-Persona Schema Design

1. **Mandatory Registry GA Check (No Pre-Release ORMs):**
   - Always check `npm view prisma dist-tags` before installing or upgrading Prisma. Never install `-rc`, `-beta`, `-dev`, or `-alpha` tags; pin strictly to the latest verified General Availability (GA) stable release (e.g., latest stable Prisma release verified from the official package registry).
2. **Database Indexing & Engine Constraints:**
   - Declare explicit `@@index` and `@@unique` constraints in `schema.prisma` for all foreign keys, `tenantId`, `status`, and recurring composite filter/sort columns (`@@index([tenantId, createdAt])`, `@@index([status, scheduledFor])`).
   - Enforce relational integrity via explicit `onDelete: Restrict` or `Cascade` rules.
3. **Comprehensive Multi-Persona Seed Script (`prisma/seed.ts`):**
   - Seed interconnected records across all 5 personas: `Admin` (all 5 admin RBAC roles), `Tenant`, `User` (Merchants across `TIER_0/1/2` with 3-bucket wallets, Buyers, and Team Members), `PlatformSetting`, domain contracts across all lifecycle states, `Ticket`, `NotificationDispatchLog`, and `AuditLog`.
   - Never expose seed/test credentials on the UI or in public API responses.

---

## 3. 3-Bucket Financial Sub-Wallet & Deadlock-Free Concurrency

1. **64-Bit Integer Subunits & 3-Bucket Sub-Wallets:**
   - Store all monetary columns as 64-bit integer subunits (`BigInt` / integer minor subunits `amountKobo` or `amountCents`) in PostgreSQL—never `Float`.
   - Every `Wallet` record must track three explicit integer balances:
     - `availableBalance` — Cleared funds ready for bank withdrawal.
     - `lockedEscrowBalance` — Client-funded escrow deposits awaiting milestone approval or auto-release countdown.
     - `disputedOrReserveBalance` — Funds frozen during active arbitration or rolling reserve windows.
2. **Interactive Prisma Transactions & Deterministic Row Locking:**
   - Execute all balance and state mutations inside `prisma.$transaction(async (tx) => { ... })`.
   - When locking multiple wallet rows in a transfer, escrow release, or dispute split, **always sort target wallet IDs ascending before acquiring `SELECT ... FOR UPDATE` row locks** to eliminate PostgreSQL `40P01` deadlocks.
   - Assert within the transaction that paired debit and credit `LedgerEntry` rows sum to zero net discrepancy and no wallet bucket is negative.
   - Generate sequential, immutable tax invoice numbers (`INV-YYYY-XXXXXX`) capturing Principal, Platform Fee, and 7.5% VAT on the Platform Fee.
3. **Tiered KYC/KYB Limits & NUBAN Name-Enquiry Verification:**
   - Validate actor's KYC tier (`TIER_0`, `TIER_1`, `TIER_2`) against single-transaction and daily cumulative volume caps in `PlatformSetting` before permitting funding or payouts.
   - Verify via `IPaymentGateway.resolveBankAccount()` that the resolved NUBAN account holder name matches the verified user/company legal name before saving payout banks or executing withdrawals.
4. **Idempotency & Post-Commit Dispatch:**
   - Use composite uniqueness for client operation keys scoped by tenant/principal, method and normalized operation route; compare canonical request fingerprints and persist outcome with the mutation as required by the shared durable idempotency contract. Scope provider webhook IDs/payment references by provider account/namespace and verify HMAC signatures against the raw request buffer (`rawBody: true`) before processing or replay.
   - Never enqueue BullMQ jobs or dispatch notifications until **after** `prisma.$transaction(...)` has resolved and committed.

---

## 4. API Documentation First, Stateless JWT Auth & Zero-Mock Runtime

1. **Mandatory API Documentation BEFORE Frontend Starts Work:**
   - The backend engineer MUST author and export complete API documentation before frontend engineers implement the dependent integrations.
   - Deliverables:
     - OpenAPI specification exported to `docs/openapi.yaml` or `docs/openapi.json`.
     - Interactive Swagger UI running at `/api/docs`.
     - Human-readable endpoint manual in `docs/API_DOCUMENTATION.md` detailing route paths, HTTP methods, required `Authorization: Bearer <token>` headers, DTO validation schemas, success response envelopes (`{ success: true, data: T, message: string }`), and error envelopes (400, 401, 403, 404, 422, 500).
   - Frontend developers must verify that affected endpoints are live and usable before integrating them.

2. **Stateless JWT Bearer Authentication (`@nestjs/jwt` + `passport-jwt`):**
   - Classify login/signup, OAuth callbacks, signed guest resources and provider webhooks separately and verify their credentials, state/PKCE, signed capability or raw-payload signature as appropriate. Follow the shared route trust-boundary policy; customer Bearer tokens are not required for provider webhooks.
   - Protected REST API routes (`/api/v1/*`) must authenticate via stateless Bearer tokens:
     - Strategy: `JwtUserStrategy` and `JwtAdminStrategy` validating stateless signed JWTs.
     - Request Header: `Authorization: Bearer <token>`.
   - Upstream Bearer APIs must not depend on browser session cookies; browser-facing BFF routes follow the shared authorization/CSRF policy.

3. **Strict Zero-Mock Runtime Rule:**
   - Connect directly to actual vendor API endpoints (official sandbox, test, or live). Absolute prohibition on runtime mocks, fake in-memory drivers, or stubbed responses in application runtime.
   - All controller actions must execute actual queries via generic repositories against PostgreSQL; never return hardcoded arrays or mock responses from controllers. Rich test data is provided strictly via database seeds (`prisma/seeds/*`).

4. **Client File Upload Guardrails:**
   - Hard size limits (e.g. 5MB avatars, 25MB documents).
   - Strict MIME type + **magic byte binary header inspection** (`file-type` / buffer sniff) to block MIME-type spoofing or executable masquerading.
   - Sanitized storage keys (`UUID + sanitized_ext`). Store in private cloud buckets (S3 / Cloudflare R2) and serve exclusively via short-lived signed presigned URLs.

---

## 5. Mandatory OAuth 2.0 / 2.1 (Google Universal Minimum), Multi-Guard Auth & Step-Up

- **Mandatory End-to-End OAuth Sign-In & Sign-Up (`OAuthAccount` & Google OAuth):**
  - Implement OAuth 2.0 / 2.1 (Authorization Code + PKCE + `state` CSRF validation or Google ID Token verification via `passport-google-oauth20` / `google-auth-library`) for both **Sign-In** and **Sign-Up**, with **Google OAuth mandatory on every build** (`/api/v1/auth/oauth/google` & `/api/v1/auth/oauth/google/callback`).
  - Hydrate `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and `GOOGLE_CALLBACK_URL` dynamically from cached `PlatformSetting` (`[ADMIN_PATH]/settings/integrations` with `ConfigService` `.env` fallback).
  - Persist linked identities in the `OAuthAccount` Prisma model (`userId`, `provider`, `providerUserId`, `providerEmail`, `avatarUrl`, encrypted tokens, `@@unique([provider, providerUserId])`).
  - **Safe Account Binding & Atomic Provisioning:** Only auto-link to an existing `User` when Google asserts `email_verified === true`; on first-time Google OAuth Sign-Up, atomically create the `User` (`emailVerifiedAt: new Date()`), `OAuthAccount` row, and 3-bucket `Wallet` (`TIER_0`) inside `prisma.$transaction(...)` and log in `AuditLog`. Never permit OAuth login/signup on `Admin` accounts.
- **Isolated `Admin` vs. `User` JWT Strategies, 5-Persona Resource Guards & Step-Up Auth:**
  - `JwtUserStrategy` (`JWT_USER_SECRET`) validates customers/merchants against `users`; `JwtAdminStrategy` (`JWT_ADMIN_SECRET`) validates operators against `admins`.
  - Enforce BOLA/IDOR resource-ownership guards across all 5 personas (**Merchant**, **Buyer**, **Counterparty Guest** `/p/[token]`, **Organization Team RBAC**, and **Admin RBAC** with **Maker-Checker Dual Control**).
  - Require a fresh `@RequireStepUpAuth()` token (<5 mins) before payout bank changes, manual withdrawals, API secret reveals, ownership transfers, or account deletion.

For JSON amount DTOs and serializers, follow the [shared exact-money wire contract](../shared/engineering-and-agent-policy.md#financial-operations-and-json-contracts): validated decimal integer strings at JSON boundaries, exact integer domain arithmetic, and matching OpenAPI/client types. Validate monetary fields without coercing full-range values to Number.
