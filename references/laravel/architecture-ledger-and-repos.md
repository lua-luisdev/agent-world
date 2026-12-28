# Laravel Reference: Clean Architecture, Repositories, Ledger & Multi-Persona Authorization

> **Context Pointer Target:** Loaded by [`laravel_agent_md.md`](../../agents/laravel_agent_md.md) when designing module layers (FormRequests, Controllers, Services/Actions, Repositories, JsonResources), schemas, migrations, financial ledgers, or third-party integrations.
> **Live Best-Practice Rule:** Consult official Laravel documentation (`https://laravel.com/docs`), PHP manual, for the latest syntax. Consult specialized workspace skills on-demand only when tackling edge cases.

---

## 1. 5-Tier Clean Architecture Mandate (Requests $\rightarrow$ Controllers $\rightarrow$ Services $\rightarrow$ Repositories $\rightarrow$ Resources)

Every backend domain module must enforce strict structural separation across five tiers. Controllers and services **MUST NEVER** execute raw Eloquent or Query Builder database queries directly.

```
Incoming HTTP Request
       ↓
[1. FormRequest] (`app/Http/Requests/Api/v1/<Domain>/` — authorize + rules + toDTO)
       ↓
[2. Controller] (`app/Http/Controllers/Api/v1/<Domain>/` — Thin orchestrator, passes DTO to Action)
       ↓
[3. Service / Domain Action] (`app/Services/<Domain>/` or `app/Actions/<Domain>/` — Business logic, state transitions, ledger tx)
       ↓
[4. Repository] (`app/Contracts/Repositories/` & `app/Repositories/Eloquent/` — @template TModel)
       ↓
[5. JsonResource] (`app/Http/Resources/Api/v1/<Domain>/` — Standard envelope, PII scrubbing, minor subunit format)
       ↓
HTTP Response JSON ({ "success": true, "data": [...], "message": "...", "meta": { ... } })
```

### A. Tier 1: FormRequests (`app/Http/Requests/Api/v1/<Domain>/`)
- Every HTTP route accepting mutation or query data must define a dedicated `FormRequest` class (`CreateOrderRequest.php`, `FundMilestoneRequest.php`, `FilterTransactionsRequest.php`).
- Implement `authorize()` to evaluate policies or permission gates before validation runs.
- Define strongly typed validation `rules()` using Laravel rule objects (`Rule::enum()`, `Rule::exists()`, `Password::defaults()`).
- Provide a `$request->toDTO()` helper method mapping validated inputs to an immutable typed DTO in `app/DTOs/`.
- Zero inline validation in controllers.

### B. Tier 2: Thin Controllers (`app/Http/Controllers/Api/v1/<Domain>/`)
- Keep controllers thin and declarative ($\le 80\text{--}150$ lines). Prefer single-action controllers (`__invoke`) or focused resource controllers.
- Responsibilities:
  1. Receive the incoming `FormRequest`.
  2. Map request data to a DTO (`$dto = $request->toDTO()`).
  3. Delegate execution directly to the Service or Action class (`$result = $action->execute($dto)`).
  4. Wrap the returned domain model in an API `JsonResource` (`return new OrderResource($result);`).
- **Strict Rule:** Controllers must NEVER call `Model::where()`, `DB::table()`, or perform calculations.

### C. Tier 3: Services & Domain Actions (`app/Services/<Domain>/` or `app/Actions/<Domain>/`)
- Encapsulate all business logic: state machine transitions, policy enforcement, atomic ledger entries inside `DB::transaction(...)`, and post-commit events (`ShouldQueueAfterCommit`).
- **Repository Dependency Injection:** Services must inject abstract repository interfaces (e.g. `OrderRepositoryInterface $orders`, `WalletRepositoryInterface $wallets`), never concrete Eloquent models directly.
- **Modularity:** Keep service/action classes focused ($\le 150\text{--}200$ lines). Complex operations (e.g. `ReleaseMilestoneEscrowAction`, `SubmitDisputeEvidenceAction`) must be isolated as standalone action classes.

### D. Tier 4: Repositories (`app/Contracts/Repositories/` & `app/Repositories/Eloquent/`)
- Define repository contracts in `app/Contracts/Repositories/` extending `BaseRepositoryInterface`. Annotate with `@template TModel of Model`.
- Implement concrete Eloquent repositories in `app/Repositories/Eloquent/` extending `EloquentBaseRepository`.
- 100% of Eloquent queries (`where`, `whereIn`, `lockForUpdate()`, `with()`, `Model::preventLazyLoading()`, ascending-ID locks) live exclusively inside repositories.

### E. Tier 5: JsonResources & ResourceCollections (`app/Http/Resources/Api/v1/<Domain>/`)
- Transform internal Eloquent models into sanitized client responses (`OrderResource.php`, `OrderCollection.php`).
- Enforce the global API envelope: `{ "success": true, "data": [...], "message": "...", "meta": { ... } }`.
- Strip sensitive and internal attributes: `password`, `remember_token`, `two_factor_secret`, `is_internal_note: true`, provider API secrets.
- Format 64-bit integer minor subunits (`amount_kobo` / `amount_cents`) into formatted currency figures while keeping exact integers accessible.

---

## 2. 3-Bucket Financial Sub-Wallet & Deadlock-Free Double-Entry Ledger

1. **64-Bit Integer Subunits & 3-Bucket Sub-Wallets:**
   - Never use `float`, `double`, or `decimal` for money. Define all monetary columns as 64-bit signed integers (`bigInteger('amount_kobo')` or `bigInteger('amount_cents')`).
   - Every Merchant/User wallet (`wallets` table) must maintain three explicit integer balances:
     - `available_balance` — Cleared funds ready for bank withdrawal.
     - `locked_escrow_balance` — Client-funded escrow deposits awaiting milestone approval or auto-release countdown.
     - `disputed_or_reserve_balance` — Funds frozen during active arbitration or rolling reserve windows.
2. **Atomic Double-Entry Transactions & Balance Invariant Check:**
   - Every balance-affecting operation must record paired debit and credit `LedgerEntry` rows inside `DB::transaction(...)` and assert that sum of debits equals sum of credits and no bucket drops below `0` before committing.
   - Generate sequential, immutable tax invoice/receipt numbers (`INV-YYYY-XXXXXX`) recording Principal, Platform Fee, and 7.5% VAT on the Platform Fee.
3. **Deterministic Row-Lock Ordering (PostgreSQL Deadlock Prevention):**
   - When locking two or more wallet rows in a transfer, escrow release, or dispute split, **always sort target wallet UUIDs/IDs in ascending lexicographical order before calling `Wallet::whereIn('id', $sortedIds)->orderBy('id')->lockForUpdate()->get()`**. This prevents PostgreSQL `40P01` circular deadlocks under concurrent requests.
4. **Tiered KYC/KYB Limit & NUBAN Name-Match Guards:**
   - Before permitting any deposit or payout mutation, validate the actor's KYC tier (`TIER_0`, `TIER_1`, `TIER_2`) against single-transaction and daily cumulative volume caps in `PlatformSetting`.
   - Before saving a payout bank account or dispatching a withdrawal, verify via `PaymentGatewayInterface::resolveBankAccount()` that the resolved NUBAN account holder name matches the verified user/company legal name.
5. **Idempotency & Post-Commit Side Effects (`ShouldQueueAfterCommit`):**
   - Use composite uniqueness for client operation keys scoped by tenant/principal, method and normalized operation route; compare canonical request fingerprints and persist outcome with the mutation as required by the shared durable idempotency contract. Scope provider webhook IDs/payment references by provider account/namespace and verify HMAC signatures (`hash_equals`) against the raw request payload before processing or replay.
   - Every queued job, notification, or outbound webhook triggered inside `DB::transaction` **must** implement `ShouldQueueAfterCommit` (or use `DB::afterCommit()`) so Horizon workers never execute against uncommitted rows.

---

## 3. API Documentation First, Stateless Token Auth & Zero-Mock Runtime

1. **Mandatory API Documentation BEFORE Frontend Starts Work:**
   - The backend engineer MUST author and export complete API documentation before frontend engineers implement the dependent integrations.
   - Deliverables:
     - OpenAPI specification exported to `docs/openapi.yaml` or `docs/openapi.json`.
     - Human-readable endpoint manual in `docs/API_DOCUMENTATION.md` detailing route paths, HTTP methods, required `Authorization: Bearer <token>` headers, FormRequest validation rules, success response envelopes (`{ success: true, data: T, message: string }`), and error envelopes (400, 401, 403, 404, 422, 500).
   - Frontend developers must verify that affected endpoints are live and usable before integrating them.

2. **Stateless Bearer Token Authentication (`auth:sanctum` or JWT):**
   - Classify login/signup, OAuth callbacks, signed guest resources and provider webhooks separately and verify their credentials, state/PKCE, signed capability or raw-payload signature as appropriate. Follow the shared route trust-boundary policy; customer Bearer tokens are not required for provider webhooks.
   - Protected REST API routes (`routes/api.php`) must authenticate via stateless Bearer tokens:
     - Laravel Sanctum: `$user->createToken('auth-token')->plainTextToken` verified via `auth:sanctum`.
     - Stateless JWT: `tymon/jwt-auth`.
     - Request Header: `Authorization: Bearer <token>`.
   - Protected upstream APIs must not depend on browser session cookies; browser-facing BFF routes follow the shared authorization/CSRF policy.

3. **Strict Zero-Mock Runtime Rule:**
   - Connect directly to actual vendor API endpoints (official sandbox, test, or live). Absolute prohibition on runtime mocks, fake in-memory drivers, or stubbed responses in application runtime.
   - All controller actions must execute actual queries via repositories against PostgreSQL; never return hardcoded arrays or mock responses from controllers. Rich test data is provided strictly via database seeders (`database/seeders/*`).

4. **Client File Upload Guardrails:**
   - Hard size limits (e.g. 5MB avatars, 25MB documents).
   - Strict MIME type + **magic byte binary header inspection** (`finfo`) to block MIME-type spoofing or executable masquerading.
   - Sanitized storage keys (`UUID + sanitized_ext`). Store in private cloud buckets (S3 / Cloudflare R2) and serve exclusively via short-lived signed temporary URLs (`Storage::temporaryUrl`).

---

## 4. Mandatory OAuth 2.0 / 2.1 (Google Universal Minimum), Multi-Persona Policies & Step-Up

- **Mandatory End-to-End OAuth Sign-In & Sign-Up (`laravel/socialite` & `oauth_accounts`):**
  - Implement OAuth 2.0 / 2.1 (Authorization Code + PKCE + `state` validation or Google ID Token verification) for both **Sign-In** and **Sign-Up**, with **Google OAuth mandatory on every build** (`/api/v1/auth/oauth/{provider}/redirect` and `/api/v1/auth/oauth/{provider}/callback`).
  - Hydrate `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and `GOOGLE_REDIRECT_URI` dynamically from cached `PlatformSetting` (`[ADMIN_PATH]/settings/integrations` with `.env` fallback).
  - Persist linked identities in `oauth_accounts` (`user_id`, `provider`, `provider_user_id`, `provider_email`, `avatar_url`, encrypted tokens, unique `[provider, provider_user_id]`).
  - **Safe Account Binding & Atomic Provisioning:** Only auto-link to an existing `User` when Google asserts `email_verified === true`; on first-time Google OAuth Sign-Up, atomically create the `User` (`email_verified_at = now()`), `oauth_accounts` row, and 3-bucket `Wallet` (`TIER_0`) inside `DB::transaction(...)` and log in `AuditLog`. Never allow OAuth login/signup on the `admin` guard.
- **Multi-Persona Authorization Policies & Step-Up Auth:**
  - Enforce Laravel Authorization Policies (`Gate::authorize()`) and tenant/owner query scopes across all 5 personas (**Merchant**, **Buyer**, **Counterparty Guest** `/p/[token]`, **Organization Team RBAC**, and **Admin RBAC** with **Maker-Checker Dual Control**).
  - Require a fresh TOTP 2FA code or password confirmation verified within the last 5 minutes (`sudo_confirmed_at`) before executing payout bank changes, manual withdrawals, API secret reveals, ownership transfers, or account deletion.

For JSON amount DTOs and serializers, follow the [shared exact-money wire contract](../shared/engineering-and-agent-policy.md#financial-operations-and-json-contracts): validated decimal integer strings at JSON boundaries, exact integer domain arithmetic, and matching OpenAPI/client types. Validate monetary fields without coercing full-range values to Number.
