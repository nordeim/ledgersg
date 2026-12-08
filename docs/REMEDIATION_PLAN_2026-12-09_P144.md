# Remediation Plan — P144: the READ-ONLY-TRANSACTION DOCTRINE for safe-method requests (audit 1's F-05 deeper half — the register's head; the PDF route's named closure) — code-only, NO schema change (v1.2.35 holds, the census UNCHANGED at 39/129/34)

> **Date:** 2026-12-09 · **Sprint:** P144 · **Session:** 298
> **Source register:** the P143 plan's §4 row 1 — audit 1's F-05
> deeper half, the read-only-transaction doctrine for the PDF route
> (architectural; P134 closed the executable timeouts half —
> `statement_timeout=30s` + `idle_in_transaction_session_timeout=60s`
> on `ledgersg_app` + the PDF-route time-budget tripwire — verified
> in-tree again this session). The audit's own fix text for the
> deeper half: "render PDFs in a read-only view using `SET` with a
> short-lived transaction."
>
> - **This session's re-validation at HEAD `12acc2e3`:** the
>   environment was the RECOVERED-DATA rebuild (the session-288/294/296
>   shape: the PG data directory survived the recycle with BOTH
>   databases at **v1.2.35** — the honest census **39/129** on both,
>   the demo substrate intact — recovered through the §9
>   housekeeping-dir repair with ZERO data loss; Redis 7.2.5, the
>   backend venv, and node_modules rebuilt as three parallel daemon
>   legs; the chromium-1208 re-pulled after the version resolve; both
>   dev servers re-daemonized — the login 200 immediately). The
>   standing baselines reproduced EXACTLY before any change: backend
>   **2515** (69.75s) · vitest **1005/1005** (175.82s) · tsc 0 ·
>   eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet
>   **683/823** · the env sweep zero drift · the mobile-nav probe
>   **17/17 (the verdict #106: NO TailwindCSS v4 bug)** · the
>   translate probe PASS (sequential). The two 2026-12-08 audits'
>   fix lists re-validated CLOSED at HEAD (the spot probes: F-01's
>   `acknowledge_filed_period` + `tax_point_warnings` at
>   payment_service.py:578/672-819 — P134; F-03's `Decimal("1000.00")`
>   completeness gate at document_service.py:789 — P129; F-04's
>   payments pre-check in pdpa_service.py:505-517 — P130; F-08's CI
>   `permissions:` block at ci.yml:67 — P133; audit 2's H-01 code
>   half [the ProfileID single-sourcing] — P129; M-04's
>   TRUSTED_PROXIES fail-closed boot check — P130) · the P143 code
>   audited clean (the two e2e specs + the runner legs).
>
> **The design doctrine:** this sprint is CODE-ONLY — one middleware
> seam, no schema rung (v1.2.35 holds; the census UNCHANGED at
> 39/129/34), no web src change, no API contract change. The
> deliverable is the DB-level guarantee the audit's deeper half
> names: **every safe-method HTTP request (GET / HEAD / OPTIONS)
> runs inside a `SET TRANSACTION READ ONLY` transaction** — the
> C-03 request-spanning transaction the middleware already opens
> for the RLS context is marked read-only for safe methods, so a GET
> can never write, never take a row lock, and is bounded by the
> P134 timeouts; write methods (POST / PUT / PATCH / DELETE) keep
> the read-write shape unchanged. The PDF route — the audit's named
> surface, a GET — is the doctrine's exhibit A: reads + the
> WeasyPrint render inside a provably read-only, time-bounded
> transaction.

## 0. The validation ledger (this session's re-validation at HEAD `12acc2e3`)

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| audit 1's F-05 deeper half (the read-only-transaction doctrine for the PDF route) | Medium head | OPEN — this sprint | The P134 executable half is live (the role timeouts verified in the live DB's `pg_roles.rolconfig`; the time-budget test rides `tests/performance/test_pdf_route_time_budget_p134.py`). The deeper half is NOT in the tree: the middleware opens every org-scoped request inside `with transaction.atomic():` (the C-03 doctrine) with NO read-only marking — a GET request that acquired a row lock (`select_for_update`) or executed a write through a view bug would run unimpeded; `grep "READ ONLY" common/middleware/tenant_context.py` is empty. The live PG-17 probes this session pinned the mechanics: `SET TRANSACTION READ ONLY` after BEGIN and before the first query is honored (a write is refused with SQLSTATE 25006 "cannot execute CREATE TABLE in a read-only transaction"); `SET LOCAL` still lands inside a read-only transaction (the RLS GUC pair keeps working); and inside a SAVEPOINT the read-only attribute scopes to the subtransaction only (after RELEASE the outer transaction is read-write again) — exactly the pytest shape (the middleware's atomic nests as a savepoint inside the TestCase transaction, so the doctrine reproduces faithfully under test while the test transaction stays read-write). |
| the write-shape census (the doctrine's blast radius) | — | VALIDATED this session | No GET view in the tree writes: the audit-log CSV export is a read by its own doctrine ("The export is a read: no audit emission of its own — the P105 read doctrine", audit_log.py:142); the banking suggest-matches GET, the reporting/coa reads, the PDPA GET trio (contact detail / consent list / breach log) — all reads; the auth namespace (`/api/v1/auth/…`, including the GET verify-email landing) is NOT org-scoped and never opens a middleware transaction at all; writes ride POST/PUT/PATCH/DELETE handlers through the services. The full 2515-test suite is the systematic backstop — any GET-writing surface the grep missed fails loudly with 25006 and gets triaged (a bug to fix, or an exemption to design). |
| the register's remaining rows | — | FORWARD (unchanged) | Audit 1's I-03 cash-discount half (the product decision + the schema rung) · the H-01 live half (the sandbox `DELIVERED` receipt — the standing no-daemon/no-credentials constraint) · the long-term register (the live Docker build proof, the IRAS API filing). |

## 1. The design (the legs, RED-first)

### A. The middleware doctrine (`common/middleware/tenant_context.py`)

A module-level safe-method set + one private helper, applied at
EVERY transaction site the middleware opens (four sites: the
unauthenticated org-scoped branch, the authenticated
non-org-scoped branch, the no-org-id branch, and the main
org-scoped branch):

1. `_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}` — the methods that
   cannot carry write semantics under DRF (a HEAD mirrors its GET;
   OPTIONS is the metadata preflight; both are read-only surfaces).
2. `_mark_read_only_if_safe(cursor, request)` — the FIRST statement
   inside each `transaction.atomic()` block: `SET TRANSACTION
   READ ONLY` for safe methods, nothing for write methods. First-statement
   placement is required by PostgreSQL (the SET must precede the
   transaction's first query) and is what the live probe validated.
3. The RLS `SET LOCAL` pair, the membership verification, the role
   fetch, and the whole view execution then run inside the marked
   transaction — reads work unchanged; the GUC pair still lands
   (probe-verified); a write attempt inside a safe-method request
   is refused at the DB level with the typed 25006.

The order-of-operations wrinkle (why the helper is inline in each
cursor block rather than one blanket statement): each of the four
branches opens its own atomic block with its own cursor dance; the
helper rides each one so the read-only marking always precedes the
branch's first query. A static gate pins all four call sites.

### B. The PDF route's closure (the audit's named exhibit)

`InvoicePDFView.get` — the audit's named surface — inherits the
doctrine by being a GET: the read-gather (`_get_pdf_context`), the
template render, and the WeasyPrint `write_pdf` all execute inside
the request-spanning transaction which is now PROVABLY read-only
(and was already time-bounded by the P134 rung + the tripwire
test). No PDF-route code changes: the doctrine closes the class at
the middleware seam, exactly as the audit's fix text prescribes
("render PDFs in a read-only view using `SET` with a short-lived
transaction" — the C-03 transaction IS the short-lived
transaction; the SET is the read-only marking; the P134 timeouts
bound it).

### C. The test file (`tests/security/test_read_only_transaction_doctrine_p144.py`)

Seven tests, middleware-level (the `RequestFactory` + real user /
org / membership fixtures — the `test_rls_context.py` conventions)
plus one static source gate:

1. `test_get_request_transaction_is_read_only` — an authenticated
   GET to an org-scoped path; the middleware's own get_response
   reads `current_setting('transaction_read_only')` from the same
   connection/transaction — asserts `on`.
2. `test_post_request_transaction_is_read_write` — the same shape
   with POST — asserts `off` (the write path is UNTOUCHED).
3. `test_get_request_write_is_refused_at_the_db` — a GET whose
   get_response attempts a write (`CREATE TEMP TABLE`) — the
   doctrine's teeth: the typed `25006` read_only_sql_transaction
   refusal (the live probe's exact refusal, reproduced through the
   middleware).
4. `test_post_request_write_completes` — a POST whose get_response
   writes an ORM row — succeeds (the write path is provably
   intact; rolled back by the test framework).
5. `test_unauthenticated_org_scoped_get_is_read_only` — the
   NULL-RLS branch (the unauthenticated org-scoped GET) — asserts
   `on`.
6. `test_authenticated_non_org_scoped_get_is_read_only` — the
   orgs-list branch — asserts `on` (the doctrine is uniform across
   every transaction the middleware opens).
7. `test_the_doctrine_covers_every_transaction_site` — the static
   source gate: the middleware source must carry the read-only
   helper call at ALL FOUR transaction sites (the byte-pin
   pattern; a fifth site appearing without the branch, or one of
   the four dropping it, goes RED).

### D. The documentation batch

The corpus manifest bumped FIRST (backend **2515 → 2522**; web_unit
1005 UNCHANGED; e2e 85 UNCHANGED; badge **3605 → 3612**) + the six
pinned surfaces; the CHANGELOG P144 row; the API guide's P144 note
(a version-head bump documenting the doctrine — no API contract
change; the honest one-row addendum: a GET request can never write
— the DB-level refusal class 25006 — which no current API consumer
can observe because no GET endpoint writes); both posters (the P144
row + the numbers; the qw4 sprint count 128 → 129); the sandbox
skill §8 numbers + this session's recovered-data note + the doctrine
row (the §9 shape: a GET-shaped write appearing in a future view
fails loudly with 25006 — triage it, never blanket-exempt); the
AGENTS/CLAUDE heads (CLAUDE 2.140.0); the DEPLOYMENT preamble + the
C-03 doctrine documentation (the middleware's request-spanning
transaction is read-only for safe methods — the §12 contained-stack
note rides the same doctrine); the `.env.example` re-verified (the
sweep zero drift — no new knobs); the screenshots (the session-298
capture pair, the canonical 8 + the doctrine's own surface); the
worklog entry + the session log.

## 2. The work items (TDD, RED-first)

- **A —** the seven RED tests written FIRST (the doctrine is not
  in the tree — `grep "READ ONLY"` on the middleware is the
  proof), run RED (all seven fail against the unmarked
  middleware: 1/2/5/6 read `off`, 3's write SUCCEEDS, 7's static
  count is 0).
- **B —** the middleware implementation (the module-level set +
  the helper + the four call sites) → the seven GREEN.
- **C —** the full-suite backstop: pytest ×2 (**2522** — the +7 is
  the doctrine's own file; ZERO existing-test movement is the
  proof the census found no GET-writing surface — a moved test
  would be a live find, root-caused before proceeding). The
  vitest suite (1005 — zero web changes). The e2e:full ×2 (85/85 —
  the GET-shaped journeys ride the read-only transaction
  unchanged; the POST-shaped ones keep read-write).
- **D —** the docs batch (the manifest FIRST) + the screenshots +
  the worklog + the session log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2522** — the +7 doctrine file; the corpus gate
4/4 green inside both rounds) · vitest **1005/1005 UNCHANGED** ·
e2e:full **85/85 ×2** (both rounds first-run clean; the §7a OOM
doctrine rides the runner's own log truncation) · tsc 0 · eslint
0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet **683/823
ZERO growth** · rls_smoke **13/13 as ledgersg_app** (the GET-shaped
probe steps ride the read-only transaction; the POST-shaped ones
read-write — the 13/13 is the doctrine's live cross-tenant proof)
· the Docker static gates (the standing set, 52 green — the
doctrine is code-level; the contained backend carries it) · the
doc-truth gates · the env sweep (zero drift — no new knobs) · the
mobile-nav probe (the verdict #107 re-run — 17/17) · the translate
probe (sequential) · the screenshots pixel-verified (the canonical
8 + the doctrine's own surface) · **schema v1.2.35 UNCHANGED**
(the header/census pins — no rung this sprint).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 1's I-03 cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
2. **The H-01 live half** — the sandbox `DELIVERED` receipt (the
   standing no-daemon/no-credentials constraint).
3. **The long-term register (unchanged):** the live Docker build
   proof (the no-daemon constraint, standing) · the IRAS API
   filing.
