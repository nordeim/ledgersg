# REMEDIATION PLAN — P220 — 2026-12-15 (session 445)

## The MFA resolver EXECUTE-hygiene + argument-binding wave — the four 2026-12-15 audit reports' LSG-L02 row (report 4's defence-in-depth finding) validated a fourth time against the P219 remediated tree (`a5c1444`, pushed; the smoke matrix green on it: the corpus gates + the P217/P218/P219 standing gates 34/34 · ruff 0 · the mobile-nav family 17/17 live — the EIGHTH consecutive live proof, NO TailwindCSS v4 bug), closed TDD-first with a schema rung (v1.2.66) + the standing gate that pins it

The head: this session's directive (the owner's 2026-12-15 continuation
instruction, the session-444 prompt) re-validated the four reports
against the P219 tree at `ee429013` (the P219 commit + the owner's own
session-443 log preserved; the code tree byte-identical to the pushed
P219 state). The fourth-order validation verdict:

- **The dev/demo posture family stays IGNORED per the owner's standing
  instruction** — no dev-env change, same as P217/P218/P219.
- **The P219 residual verified closed** (the retained-asset
  integrity-truth gate green inside the smoke).
- **The P216-registered redesign family stays REGISTERED** (F7
  supersession, the payment reconciliation, the F8 public-creation
  route, the IGDS evidence model, the UEN entity-claim) — each a
  schema rung + an ADR + a dedicated wave that changes statutory
  record shapes; deliberately out of any single-row wave's scope.
- **The LSG-L02 EXECUTE-hygiene row — this wave's material**, the
  one register row that fits a single tight rung (the P134 role-rung /
  P207 resolver-rung precedent: a narrow, additive, doctrine-shaped
  change with no API-visible surface movement):

  1. **The argument-trust leg (report 4's "resolver trusts its
     argument"):** `core.resolve_enforced_mfa_bindings(p_user_id)`
     filters on the SUPPLIED UUID, not `app.current_user_id` — every
     live caller happens to pass its own id (verified: the consult is
     called from `enforced_mfa_bindings(user.id)` at
     `org_policy_service.py` — the login/refresh gates + the mfa seam
     gate, all three pass the authenticated actor's own id), but the
     function itself never checks. An injection as `ledgersg_app`
     could enumerate another user's org/role bindings. **The fix:**
     the resolver consults `app.current_user_id` — the documented
     login/user GUC the middleware already sets on every auth-scoped
     request — and answers rows ONLY when the argument matches the GUC
     (the "caller-binding assurance" the report names). A NULL GUC
     (no login context — the operator's psql session, the
     non-request paths) keeps the argument path (the documented
     trusted-caller contract, so the CLI/management consults keep
     working — the binding is additive assurance, not a new
     refusal). A MISMATCH answers the empty set — the row never
     surfaces, no error text to fingerprint.
  2. **The EXECUTE-posture leg (report 4's "broad EXECUTE posture"):
     the schema grants EXECUTE on ALL core functions to
     `ledgersg_app`** (`database_schema.sql:4743`) and PostgreSQL's
     default PUBLIC execute rides under it — the live DB shows PUBLIC
     + `ledgersg_app` + the owner all holding EXECUTE. **The fix:**
     the function-specific pair after the blanket grant —
     `REVOKE EXECUTE ON FUNCTION
     core.resolve_enforced_mfa_bindings(UUID) FROM PUBLIC; GRANT
     EXECUTE ... TO ledgersg_app;` — only the serving role keeps the
     consult (the owner keeps it as the schema-loading superuser; no
     other role ever needed it — verified: no other role exists in
     the serving path).
  3. **The comment-truth leg:** the schema comment's absolute
     "a foreign user's consult returns nothing for other tenants'
     orgs" and the §207 rung's own comment claim a scoping the
     function's WHERE clause does not itself enforce (the
     argument-trust gap). The comments re-worded to the enforced
     truth: the resolver answers only the GUC-matching caller's own
     bindings (or the NULL-GUC trusted-caller path).

**The shape (the standing house style):** one schema rung
(v1.2.66 — the `CREATE OR REPLACE` + the REVOKE/GRANT pair + the
comment re-wording, all inside the version-gated block; **FUNCTION
ONLY: no table, no policy, no trigger, no index — the census HOLDS at
42/141**, the P134 role-rung precedent verbatim) + the one live-DB
apply (the schema-reload path — the dev DB's existing object means
`CREATE OR REPLACE FUNCTION` applies in place, the grants/revoke land
idempotently) + zero app-code change (the callers already pass the
actor's own id — the binding is the backstop, not a behaviour change
for any live caller).

## Leg A — the RED-first gate (the module that fails on the P219 tree)

`tests/security/test_mfa_resolver_execute_binding_p220.py` — 8 rows:

1. **The mismatched-argument truth row (2 rows):** under the app role
   with `app.current_user_id` = user A, a consult passing user B's id
   answers the EMPTY set (RED on the P219 tree: the function trusts
   the argument and answers B's bindings).
2. **The matching-argument control (1 row):** the GUC-matching consult
   (A's GUC + A's argument) still answers A's own binding rows (the
   standing contract — green before and after).
3. **The NULL-GUC trusted-caller control (1 row):** with no
   `app.current_user_id` set (the operator/psql path), the argument
   path keeps working (the consult answers the argument's own rows —
   the CLI/management contract, unchanged).
4. **The EXECUTE-posture rows (2 rows):** the live-DB check —
   `has_function_privilege('public', ...)` answers FALSE (RED today:
   TRUE), and `has_function_privilege('ledgersg_app', ...)` answers
   TRUE (the serving role keeps the consult).
5. **The schema-file pin (2 rows):** the schema file carries the
   REVOKE/GRANT pair (the rung's own text — the p213/p217 house
   convention for schema-side seams) + the comment's re-worded truth
   ("the GUC-matching caller" vocabulary).

RED expectation on the P219 tree: the 2 mismatch rows + the 2
privilege rows + the 2 schema-pin rows FAIL; the 2 controls (matching
+ NULL-GUC) PASS.

## Leg B — the one schema rung (v1.2.66)

The `database_schema.sql` edit — the resolver's `WHERE` gains the
binding arm:

```sql
WHERE uo.user_id = p_user_id
  AND (core.current_user_id() IS NULL
       OR uo.user_id = core.current_user_id())
  AND ...
```

(the empty answer on mismatch — never an error), plus the
REVOKE/GRANT pair placed immediately after the §15 blanket grant, plus
the comment re-wording, all inside a new `-- v1.2.66 (2026-12-15) —
the P220 MFA resolver binding + EXECUTE-hygiene rung` header block
(the P207/P134 rung-documentation style: the finding, the fix, the
gates, the census note). The schema-version constant bump in the
file's header (v1.2.65 → v1.2.66) + the version-gate family's pinned
row wherever the schema version is pinned (the corpus-truth surfaces
the sweep re-aims in-step).

## Leg C — the fallout forecast

- `tests/security/test_mfa_policy_resolver_p207.py` — its A3
  cross-tenant row sets user A's GUC AND passes user A's id (matching
  — unaffected); its other rows pass the substrate's own ids
  (matching — unaffected). Expected ZERO fallout, verified by the
  p207 re-run.
- The login/refresh gates (`gate_login_enrolment`) + the seam gate —
  every caller passes the authenticated actor's own id under a
  request context whose middleware sets the GUC to the SAME id
  (matching — unaffected). Verified by the mfa/auth families.
- The gate rows that mint a request context with a GUC but call the
  consult DIRECTLY with another user's id — none exist (verified by
  grep: the only direct callers are `enforced_mfa_bindings` + the
  p207 gate).
- The corpus-truth surfaces that pin "v1.2.65" (the schema-header
  row in AGENTS/CLAUDE/README/Architecture + the poster's tile + the
  manifest's version field) — re-aimed in-step by the corpus bump
  (the standing convention; the drift gates then verify).

## Leg D — the verification + docs batch

The full matrix re-run (pytest [3821 + the gate's 8] · vitest 1314 ·
e2e:full 86) · the corpus bump `scripts/bump_status_corpus_p220.py`
(the manifest + the surfaces: backend **3822 → 3829**, badge **5222
→ 5229**, the schema-version rows v1.2.65 → v1.2.66) · CHANGELOG
**3.99.53** · the API guide **3.99.27** register row (the LSG-L02
closure note — no API-visible change, the resolver is internal) ·
`docs/session_445.md` · the worklog entry · the sandbox SKILL's P220
notes (the live-DB apply step — the rung's own §4 path) · the
canonical screenshot set (the 8 standing surfaces) · the commit + the
wrapper push.

## The open decisions (this session's own calls, made and recorded)

1. **The NULL-GUC path keeps the argument behaviour** — the binding is
   additive assurance for the request-scoped role, not a new refusal
   for the operator/CLI paths that have no login context. The report's
   "bind the argument to a documented login/user GUC" is satisfied by
   the GUC-match arm; a hard refusal (mismatch AND NULL both answer
   empty) would break the operator consult (the p207 gate's own
   `_connect_as_app` rows set the GUC explicitly, but the management
   shell does not) — the defence-in-depth posture the report itself
   frames ("not an established HTTP exploit") does not demand it.
2. **The mismatch answers the empty set, not an error** — an error
   text would itself disclose the enforcement state; the empty answer
   is indistinguishable from "no bindings" (the pre-P207 refusal
   vocabulary's own shape).
3. **REVOKE from PUBLIC only, not from the app role** — the serving
   role's consult is the whole point of the resolver (the R8-H3 fix);
   the owner's superuser keeps it implicitly. No other role exists in
   the serving path (verified in the live DB's role census).
4. **The schema version moves v1.2.65 → v1.2.66** — a function-body +
   grants change is a schema rung by the repo's own convention (the
   P134/P207 precedents both moved the pin for less). The corpus-truth
   surfaces re-aim in-step (the standing convention — the drift gates
   verify the alignment).

## The standing register after this wave

The P216 register (F7 supersession, the payment reconciliation, the
F8 public route, the IGDS evidence, the UEN entity-claim) remains the
forward queue — each its own schema rung + ADR + dedicated wave. With
LSG-L02 closed, **the four 2026-12-15 reports' rows are now all
closed, ignored-by-instruction, or registered-as-redesign** — the
register is the whole remaining queue.

---

## The execution record (session 445 — the plan validated, then executed)

Executed as written. The RED-first gate measured **5 RED / 3
controls** on the P219 tree (the two mismatch rows, the PUBLIC-execute
row, the two schema pins RED; the matching-argument + NULL-GUC +
app-role-execute controls green). The schema rung v1.2.66 landed (the
GUC-binding arm + the REVOKE/GRANT pair + the comment re-wording),
applied live to both DBs (the `CREATE OR REPLACE` in-place path + the
idempotent grant pair — no full reload). **Gate GREEN 8/8.** The
in-step fallout: the p207 header pin, the p214 backend-README row, the
p213 poster top-comment pin, TESTING.md's tail count — all re-aimed;
the corpus gates 22/22 after the bump (backend 3822 → 3829, badge
5222 → 5229, the schema-version pins v1.2.65 → v1.2.66). The final
matrix: pytest **3829/3829** · vitest 1314/1314 · e2e 86/86 · ruff 0
· FUNCTION ONLY — the census HOLDS at 42/141. Leg D's artifacts (the
canonical screenshot set, the docs batch, the wrapper push) executed
in full.
