# REMEDIATION PLAN — 2026-12-18, P251: the logout access-token scoping (the register's last design row) + the audit-validated residuals, executed TDD-first

**The state at the start of this wave:** P250's certification
stands (backend 4388/4388 · vitest 1343/1343 · e2e 86/86 the 50th
proof · badge 5817 · schema v1.2.85 · census 47/154). The
register's rows: the **logout access-token scoping design** (the
last design row) and the docker/ z-mirror's in-container
re-verification at the new counts. The dev/demo-posture family
stays IGNORED per the owner's standing instruction (the two
public tunnels are the intentional z_sandbox dev/demo environment
— no env changes).

## The validation pass first (the wave's step zero)

Before any code moves, re-validate the last wave (P250) and the
audit reports against the tree:

1. The P249/P250 surfaces spot-checked green (the coverage
   service + view + rung + RLS + the CoverageDialog family).
2. The five 2026-12-18 audit reports' finding families
   re-validated row-by-row against v1.2.85 — 18 families
   checked (see §5): the P243-P250 waves already FIXED 13 of
   them; the residuals are scoped below.
3. The baseline certification re-run on the fresh sandbox:
   pytest 4388/4388 · vitest 1343/1343 · e2e 86/86 (the 51st
   mobile-nav proof) — the exact manifest counts.

## 1. The logout access-token scoping design (ADR-P251-0)

**The finding (LSG18-M01, carried):** after
`POST /api/v1/auth/logout/` the access token still answers 200
until its TTL lapses (60 min dev / 15 min prod) — `logout_user`
blacklists the refresh token only. The P243 `tv` epoch closed the
SECURITY-EVENT family absolutely (M01/M02: the same-second
survival + the refresh-mint race — both closed by the epoch
exact-match + `select_for_update` linearisation); the logout seam
is the last unscoped surface. The TOKEN_THEFT_RUNBOOK documents
the residual as the deliberate zero-persistence trade (§3.3: "the
access token still has its ≤15-minute window — monitor per §3.1
until it lapses").

**The design (the audit's own remedy, the sid-scoped artifact):**

- **The revocation record:** `core.session_revoke` — one row per
  revoked session lineage, keyed by the token's own `sid` claim
  (the P149 session-LINEAGE id minted at login and preserved by
  the refresh rotation — every access token in the lineage
  carries it). Columns: `id`, `user_id` (FK `core.app_user`), `sid`
  (uuid-ish hex string, the claim's exact value), `revoked_at`
  (timestamptz default now()), `reason` (text — the emission's
  word, `LOGOUT` at this wave). UNIQUE (`user_id`, `sid`). RLS:
  enabled + forced, the P241 three-policy shape (SELECT-only for
  the app role; INSERT/UPDATE/DELETE via the
  `SECURITY DEFINER` audit-writer family only).
- **The logout seam:** `logout_user` (and the logout view's
  cookie path) writes the row — the sid rides the refresh token's
  own payload (`token.sid` — the same lineage id the access
  tokens carry), so the write needs NO new claims, no migration of
  outstanding tokens, and no drift risk: a refresh token whose
  sid is already revoked simply cannot rotate (the rotation
  already checks the blacklist; the sid row makes the lineage
  visible to the resource layer).
- **The resource-layer check** (`CORSJWTAuthentication.get_user`,
  beside the `tv` epoch check): a `tv`-carrying token whose `sid`
  names a revoked lineage answers the SAME typed 401
  `access_revoked` (the re-login remedy copy). A MISSING `sid`
  (a pre-P149 mint) keeps the stock semantics — the check never
  widens the pre-rung shape. A non-string `sid` fails closed.
- **The rotation guard** (`refresh_access_token`): a refresh
  token whose sid is revoked answers the typed refusal — the
  lineage cannot resurrect through the rotation even if the
  refresh token itself was never blacklisted (the
  cross-artifact fence: a logged-out lineage is dead at BOTH
  seams).
- **The revocation visibility:** the sessions console
  (`GET /api/v1/auth/sessions/`) marks a revoked-lineage row
  honestly (the `is_current` doctrine stays; a revoked sid shows
  in the listing's own copy).
- **The honest copy:** the TOKEN_THEFT_RUNBOOK's §3.3 and the
  triage table update in-step (the logout now bounds the access
  window too); the README's security-copy row updates with the
  wave's note.

**Why sid-scoped (not a global epoch bump):** logout is a
per-session act — bumping `token_version` would kill EVERY
session (the logout-everywhere posture), which is the
change-password/MFA-event semantics, NOT the single-device
sign-out the user asked for. The sid row is the minimal honest
artifact: exactly the logged-out lineage dies, other devices
keep working (the P105 sessions-console doctrine).

## 2. The audit-validated residuals (the wave's second family)

Validated open rows from the five 2026-12-18 reports against
v1.2.85 (the full 18-family validation table lives in §5):

1. **The UEN VERIFIED gate on the Peppol pre-dispatch** (the
   P243 ADR-4's transmission half — never landed):
   `_validate_peppol_requirements` still checks only `org.uen`
   existence. Land the same `require_verified_uen_filing` knob
   read the file gate uses: when the knob is ON and the org's
   active UEN claim is PENDING/EXPIRED, the transmission refuses
   with the typed 400 `uen_claim_unverified` (the file gate's
   own code) BEFORE any XML generation or adapter call. The
   LEGACY posture stays transmissible (the knob's own default
   honest copy: LEGACY orgs predate the claim registry — the
   grandfather doctrine, same as the file gate).
2. **The strict-serializer remainder (LSG18-L02's other half):**
   `POST /gst/calculate/` silently drops unknown body fields
   (`is_inclusive` probe). Add the same strict allowlist the
   reporting seam got at P243: `GSTCalculationRequestSerializer`
   raises the typed 400 `unknown_request_field` on a name outside
   its own field set.
3. **The 409-vs-400 contract drift (the row-2 nuance):** the
   schema comment + the P243 test docstring say "typed 409" but
   `wrap_response` maps `ValidationError` → 400, so
   `idempotency_payload_mismatch` answers HTTP 400. Align the
   DOC side (the typed-refusal envelope is the contract — the
   code's 400 + typed code IS the repo's own idiom for business
   refusals; the docs' stray "409" prose is the drift).

## 3. THE TDD MODULES (RED first)

**Module A — the logout scoping (`tests/security/test_logout_sid_scoping_p251.py`):**

- **a1 (RED)**: logout writes the sid revocation row — after
  `logout_user(refresh)`, `core.session_revoke` carries the
  lineage's sid (reason LOGOUT).
- **a2 (RED)**: the resource layer — a `tv`-carrying access
  token whose sid is revoked answers 401 `access_revoked`
  (typed); a token with an unrevoked sid stays 200 (the scoping
  is per-lineage, never global).
- **a3 (RED)**: the rotation guard — a refresh token with a
  revoked sid cannot rotate (the typed refusal, never a new
  access token).
- **a4 (RED)**: the missing-sid tolerance — a pre-P149 mint (no
  sid claim) keeps the stock semantics (never a regression of
  the pre-rung shape); a garbage non-string sid fails closed.
- **a5 (RED)**: the second session survives — user logs out on
  device 1; device 2's tokens (a DIFFERENT sid) stay valid (the
  per-device scoping proof, the P105 doctrine).
- **a6 (RED)**: the sessions console — a revoked lineage's
  outstanding row shows the honest revoked state.
- **a7 (RED)**: idempotence — a second logout of the same lineage
  rewrites nothing (UNIQUE(user_id, sid), the get_or_create
  calm).

**Module B — the UEN Peppol pre-dispatch gate
(`tests/peppol/test_transmission_uen_gate_p251.py`):**

- **b1 (RED)**: the knob ON + a PENDING claim → the transmission
  refuses `uen_claim_unverified` before the XML/adapter
  (no transmission log row created for the refused attempt).
- **b2 (RED)**: the knob ON + VERIFIED → transmits (the gate is
  the claim state, not a blanket block).
- **b3 (RED)**: the knob OFF (the default) → the P243 posture
  stands (no gate — the org's own knob decision).
- **b4 (RED)**: the LEGACY posture transmits (the grandfather
  doctrine).
- **b5 (RED)**: the typed refusal's copy names the knob (the
  honest remedy: verify the UEN or turn the knob off).

**Module C — the strict calculate serializer
(`tests/gst/test_calculate_strict_fields_p251.py`):**

- **c1 (RED)**: `POST /gst/calculate/ {"net_amount": ..., "is_inclusive": true}`
  → 400 `unknown_request_field` (the typed probe the LSG18-L02
  live E-matrix proved silently dropped).
- **c2 (RED)**: the known-field posture — the same POST without
  the unknown field still 200s (no false positives).

## 4. The gates + the corpus

- The schema rung **v1.2.86**: `core.session_revoke` (the table
  + RLS + the audit-word registration + the §19 whitelist) —
  census 47/154 → **48/154** (the re-pin family: the per-rung
  census/policy pins across the prior-rung test modules, the
  docker runner's EXPECTED pair, the z-summary, the poster's
  tiles, the DEPLOYMENT §13 ladder step).
- Backend 4388 → 4388+N (the three new modules); web holds 1343
  (the logout surface is backend-only — the api-client's own
  logout call shape unchanged); e2e holds 86 (the 51st
  mobile-nav proof); the badge re-pins 5817 → 5817+N; the
  manifest P251/session_508; the corpus-gate family green.
- `.env.example` zero-drift (no new settings knobs this wave —
  the gate reads the EXISTING `require_verified_uen_filing` knob;
  the SWEEP must stay OK).
- ruff + the mypy ratchet (the new modules annotated; the tests
  pin 3432 → 3432+N within the shrink-only ratchet's own update
  convention).

## 5. The audit-validation table (the wave's grounding record)

The five 2026-12-18 reports' 18 finding families re-validated
against v1.2.85 (file:line evidence checked this session):

| Family | Status at v1.2.85 | Wave |
|---|---|---|
| Same-second survival + refresh race (M01/M02) | FIXED — the `tv` epoch exact-match + `select_for_update` linearisation | P243 |
| Settlement request_hash idempotency (M04) | FIXED — `_allocation_request_hash` + the typed refusal (400 + code; the docs' stray "409" prose is this wave's §2.3 doc fix) | P243 |
| Settlement cash/GL linkage (M03) | FIXED — `linked_payment_id`/`linked_bank_transaction_id`/`linked_journal_entry_id` + partial uniques | P245 |
| Reversal uniqueness backstop (M05/M06) | FIXED — `uq_settlement_allocation_reverses` + the narrowed catch | P243 |
| Journal zero-line entry (L01) | FIXED — `journal.enforce_min_two_lines()` deferred trigger | P243 |
| Break-glass self-review + broad catch (M03) | FIXED — creator==reviewer refusal + the constraint-name-narrowed catch | P243 |
| UEN sweeper SKIP LOCKED (M05/M08) | FIXED — `FOR UPDATE SKIP LOCKED` + the status guard | P243 |
| UEN VERIFIED gate on FILED (M07) | FIXED (filing half) — the `require_verified_uen_filing` knob + `file_return` gate | P243 |
| UEN VERIFIED gate on transmission (M07) | **OPEN — this wave's §2.1** | P251 |
| Storecove legalEntityId (M07/M09/M11) | FIXED — the provider-aware `is_configured` + the pre-dispatch refusal | P243 |
| Schema rung ledger + portability (M08/M09) | FIXED — `core.schema_rung_history` + env-parameterized apply scripts | P243/P244 |
| Dashboard revenue netting (M03) | FIXED — OVERDUE included + same-window credit-note netting | P243 |
| GST deadlines overdue/missing (M04) | FIXED — the lower bound dropped + `get_missing_filing_periods` | P243 |
| Email-verification/unlock atomicity (M10/M13) | FIXED — the conditional UPDATE + `critical=True` | P243 |
| InvoiceNow coverage ledger (H03) | FIXED (backend P249 + web P250; the C5 activation proof stays out of scope per the honest naming) | P249/P250 |
| Logout access-token survival (M01) | **OPEN — this wave's §1 (the REGISTERED design row)** | P251 |
| Web UI parity (M04/M12) | FIXED — the P246-P248 + P250 surfaces | P246-P250 |
| Unknown-param strictness (L02) | PARTIAL — the reports seam fixed at P243; the calculate seam is this wave's §2.2 | P243/P251 |
| Login autocomplete (L05) | FIXED — the tokens + the a11y test | P243 |

## 6. The docker tail (the wave's config deliverables)

Docker is unavailable in this sandbox (no daemon) — the
container configs are validated as config-file deliverables:

1. **`apps/backend/docker-compose.yml`** + the orchestrator
   (`backend_api_service_docker.sh`) + the initdb chain
   (`docker-initdb/02-test-db.sh`) + the health check
   (`tests/check_docker_health.py`) — re-verified against the
   v1.2.85 census pair (47/154) and the rung-stamped count
   surface (the P249 re-pin already landed them; this wave adds
   the v1.2.86 rung's EXPECTED pair update).
2. **`docker/` (the z-mirror family)** — the compose +
   Dockerfiles + initdb + the runner's expect-lines updated to
   the P251 counts (backend 4388+N / web 1343 / e2e 86) and the
   census 48/154; the z-summary's session pointer moves to
   session_508; the README + the cloudflare addendum stay
   aligned. The in-container re-verification itself stays
   REGISTERED (needs a Docker host).

## 7. The deliverables (the wave's tail)

The screenshots (the session-508 set — the coverage dialog +
the reports family), the `.env.example` zero-drift sweep, the
doc ring (CHANGELOG 3.99.84, the API guide's logout note +
the UEN gate note, the TOKEN_THEFT_RUNBOOK §3.3 update, the
README's security row, the version cells, the poster's tiles),
the worklog, the session_508 walk, the completion report, the
commit + the SSH push.

## The register after this wave

- **CLOSED this wave**: the logout access-token scoping design
  (the register's last design row); the UEN transmission gate;
  the strict-calculate serializer; the 409-prose doc drift.
- **REGISTERED**: the docker/ z-mirror's in-container
  re-verification (needs a Docker host; the configs carry the
  new counts).
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).

## Post-execution note — the P113 query-budget cost (the ratchet's documented exception)

The resource-layer sid check (`CORSJWTAuthentication.get_user`) adds ONE
indexed `EXISTS` SELECT per authenticated request — `logout_user`'s
revocation read. The `invoicing/documents/` budget moves **5 → 6** in
`tests/performance/test_top_endpoint_query_budgets_p113.py` WITH this
note (the ratchet's own contract: never a silent bump; a legitimate new
security cost gets the remediation-plan note in the same commit). The
other endpoints keep their budgets (the check is one flat query, never
N-scaling — the P89 doctrine's count-independence class).
