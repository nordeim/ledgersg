# Session 298 Log — the P144 sprint (the READ-ONLY-TRANSACTION DOCTRINE for safe-method requests — audit 1's F-05 deeper half, the register's head; the PDF route's named closure)

> The continuation after the context cut: the P143 sprint (the two
> registered e2e journeys) was complete, committed `82394ef7`,
> pushed with the session-296 log (`12acc2e3`). This session
> re-cloned the repo (the workspace had been reset), recovered the
> environment on the RECOVERED-DATA shape (the session-288/294/296
> shape: the PG data directory survived at v1.2.35 on both
> databases — the census 39/129 verified on both through the §9
> housekeeping-dir repair, zero data loss; Redis + the venv +
> node_modules rebuilt as three parallel daemon legs, the
> chromium-1208 re-pulled), reproduced every standing baseline
> EXACTLY before any change (backend **2515** · vitest
> **1005/1005** · tsc/eslint/ruff 0 · mypy 683/823 · the env
> sweep zero drift · mobile-nav **17/17 (the verdict #106 — NO
> TailwindCSS v4 bug)** · the translate probe PASS), re-validated
> the two 2026-12-08 audits' closure register at HEAD (the spot
> probes: F-01/F-03/F-04/F-08 + audit 2's H-01 code half + M-04),
> audited the P143 code clean, and executed the register's head.

**The sprint selection:** the P143 plan's §4 register row 1 —
audit 1's F-05 deeper half, the read-only-transaction doctrine
for the PDF route (architectural; P134 closed the executable
timeouts half). The audit's own fix text: "render PDFs in a
read-only view using SET with a short-lived transaction."

**The design ground (the live PG-17 probes, before the design):**
`SET TRANSACTION READ ONLY` after BEGIN and before the first
query is honored (a write is refused with SQLSTATE 25006);
`SET LOCAL` still lands inside a read-only transaction (the RLS
GUC pair keeps working); and inside a SAVEPOINT the read-only
attribute scopes to the subtransaction only — the pytest shape:
the middleware's atomic nests as a savepoint inside the TestCase
transaction, so the doctrine reproduces faithfully under test
while the outer test transaction stays read-write.

**The write-shape census (the doctrine's blast radius, validated
at HEAD):** no GET view in the tree writes — the audit-log CSV
export is a read by its own doctrine (audit_log.py:142), the
banking suggest-matches GET, the reporting/coa reads, and the
PDPA GET trio are all reads; the auth namespace is not org-scoped
and never opens a middleware transaction. The full suite is the
systematic backstop — and it proved the census: **ZERO existing
tests moved** when the doctrine landed.

**The sprint (TDD RED-first, +7 backend tests → 2522; NO schema
change — v1.2.35 holds, the census UNCHANGED at 39/129/34):**

- **The middleware doctrine** (`common/middleware/tenant_context.py`):
  the module-level `_SAFE_METHODS` frozenset (GET / HEAD / OPTIONS —
  the methods that cannot carry write semantics under DRF) + the
  `_mark_read_only_if_safe` helper, called as the FIRST statement
  inside each of the middleware's FOUR transaction sites (the
  unauthenticated org-scoped branch, the authenticated
  non-org-scoped branch, the no-org-id branch, the main
  org-scoped branch): safe methods get `SET TRANSACTION READ
  ONLY`; write methods (POST / PUT / PATCH / DELETE) keep the
  read-write shape unchanged. A GET can never write, never take a
  row lock, and is bounded by the P134 role timeouts.
- **The PDF route — the audit's named exhibit** — inherits the
  doctrine by being a GET: the read-gather + the template render +
  the WeasyPrint write_pdf all execute inside the provably
  read-only, time-bounded transaction. No PDF-route code changes.
- **The doctrine's suite**
  (`tests/security/test_read_only_transaction_doctrine_p144.py`,
  7 tests): the GET/POST read-only pair (the transaction's own
  `current_setting('transaction_read_only')` probe read from
  inside the middleware's get_response — `on` for GET, `off` for
  POST), the GET-shaped write's typed **25006
  read_only_sql_transaction** DB refusal (a CREATE TEMP TABLE
  attempt inside a GET request's transaction — the live-probe
  class, reproduced through the middleware), the POST
  write-completes pin (an ORM write inside a POST request
  succeeds — the write path is provably intact), the two auxiliary
  branches (the NULL-RLS unauthenticated GET + the non-org-scoped
  authenticated GET), and the static four-call-site source gate
  (the byte-pin pattern).
- **The TDD discipline:** RED 6 failed (the doctrine is not in
  the tree — the GET probes read `off`, the GET-shaped write
  SUCCEEDED, the static count was 0) + one test-side fix along
  the way (the POST write probe's Organisation fixture needed a
  unique UEN — the unique-constraint failure was a spec bug, not
  the doctrine) → GREEN 7/7 after the middleware change → the
  full suite **2522 with ZERO existing-test movement** (the
  census's proof). One static-gate catch: the first helper draft
  left the cursor parameter untyped — mypy 683 → 684 (the ratchet
  may never grow) — fixed at the source with the `CursorWrapper`
  annotation, the ratchet back to **683/823 ZERO growth**.

**The verification matrix (all green):** backend **2522 ×2**
(66.59s + the post-docs round) · vitest **1005/1005** ·
e2e:full **85/85 ×2** (both rounds first-run clean; the live
GET-shaped journeys ride the read-only transaction unchanged —
the strongest live proof the doctrine is invisible to correct
consumers) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
**683 = 683 ZERO growth** · rls_smoke **13/13 as ledgersg_app**
(the GET-shaped probe steps ride the read-only transaction) ·
the Docker static gates (52 green — the doctrine is code-level,
the contained backend carries it) · the doc-truth gates · the env
sweep zero drift (no new knobs) · mobile-nav **17/17 (the verdict
#106 re-confirmed post-change)** · the translate probe PASS · the
screenshots **1488-1496 pixel-verified** (the canonical 8 + the
doctrine's own surface).

**The sprint's live lesson (re-confirmed, documented in the §9
table):** a bare `nohup npm run test:e2e:full &` inside a Bash
tool call DIES at the tool-call boundary (the background e2e
round left an empty log and no process); the repo's own
`scripts/daemonize.py` is the working pattern for long runs — the
row is now in the skill's §9 table explicitly.

**The docs batch:** the P144 plan + the CHANGELOG row + the corpus
surfaces (the manifest bumped FIRST: 2522 / 1005 / 85 / badge
**3612**; the README badge + intro + Backend row + expected-output
comment; the CLAUDE Frontend row head; the PAD Test Coverage row +
the 3.77.0 version head; the DEPLOYMENT preamble + §7 + the
contained-stack doctrine note) + the API guide **3.77.0** (the
posture-only version head + the P144 Addendum: the doctrine's
API-invisible semantics + the 25006 refusal class) + both posters
(the P144 comment row + the numbers; the qw4 sprint count 128 →
129) + the sandbox skill §7/§8 numbers + the session-298 note +
the two §9 rows (the read-only doctrine's triage row + the
nohup-e2e lesson) + the AGENTS/CLAUDE heads (CLAUDE 2.140.0) +
the `.env.example` re-verified (the sweep zero drift — no new
knobs).

**The forward register (P145 candidates):** audit 1's I-03
cash-discount half (the prompt-payment cash-discount display —
the product decision + the schema rung) · the H-01 live half
(the standing no-daemon/no-credentials constraint) · the
long-term register (the live Docker build proof, the IRAS API
filing).
