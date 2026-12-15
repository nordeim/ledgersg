# Session 445 (2026-12-15) — P220: the MFA resolver EXECUTE-hygiene + argument-binding wave

**The brief:** the owner's 2026-12-15 continuation session (session
444's prompt) — the workspace refreshed (the remote's `ee429013` = the
session-443 log preserved as `docs/session_444.md`; the code tree
byte-identical to the pushed P219 state), the environment verified
(all four services alive; 141 policies), the smoke matrix green (the
standing gates 34/34 · ruff 0 · **the mobile-nav family 17/17 live —
the EIGHTH consecutive live proof, NO TailwindCSS v4 bug**), then the
fourth-order audit: the register's next material.

**The fourth-order audit verdict:** the P219 residual verified closed;
the P216-registered redesign family (F7 supersession, the payment
reconciliation, the F8 public route, the IGDS evidence, the UEN
entity-claim) each needs an ADR + a dedicated wave (they change
statutory record shapes); and **LSG-L02 — report 4's
defence-in-depth row, held REGISTERED since P216 — is the one row
that fits a single tight schema rung**, verified open at source:

1. **The argument-trust leg:** the resolver's WHERE filters on the
   SUPPLIED UUID, never consulting `app.current_user_id` (every live
   caller happens to pass its own id — verified by grep: the consult
   is called only through `enforced_mfa_bindings(user.id)` — but an
   injection as the app role could enumerate another user's
   org/role bindings).
2. **The EXECUTE posture:** the §15 blanket grant leaves
   PostgreSQL's default PUBLIC execute riding under it — the live DB
   answered `has_function_privilege('public', ...) = TRUE`.
3. **The comment truth:** the schema comment's absolute "a foreign
   user's consult returns nothing" claim was never enforced by the
   function itself (the argument-trust gap).

**The sprint (TDD RED-first, +8 backend tests → 3829):** the gate
`tests/security/test_mfa_resolver_execute_binding_p220.py` measured
**5 RED / 3 controls** on the P219 tree (the two mismatch rows, the
PUBLIC-execute row, the two schema pins; the matching + NULL-GUC +
app-role-execute controls green); the schema rung **v1.2.66** landed
(the GUC-binding arm: a non-NULL GUC that mismatches the argument
answers the EMPTY set, never an error — the empty answer is
indistinguishable from "no bindings"; a NULL GUC keeps the argument
path — the trusted-caller contract; the REVOKE-from-PUBLIC +
GRANT-to-app pair; the comment re-worded to the enforced truth),
applied live to both DBs (dev + test — `CREATE OR REPLACE` in place +
the grants idempotent). **Gate GREEN 8/8.**

**The fallout (all in-step version-pin re-aims):** the p207 gate's
schema-header pin (1.2.65 → 1.2.66), the p214 gate's backend-README
row, the p213 gate's poster top-comment pin, TESTING.md's tail count
— all re-aimed; the corpus gates 22/22 after the bump. The gate rows
that mint a request context with a GUC but consult another user's id
— none exist (the only direct callers pass the actor's own id).

**The verification matrix after:** pytest **3829/3829** · vitest
1314/1314 · e2e 86/86 · ruff 0 · the corpus bump
(`scripts/bump_status_corpus_p220.py`: backend 3822 → 3829, badge
5222 → 5229, the schema-version pins v1.2.65 → v1.2.66) · FUNCTION
ONLY — the census HOLDS at 42/141.

**The docs batch:** CHANGELOG **3.99.53**; the API guide **3.99.27**
(the P220 register row: the API surface is UNCHANGED); the poster
re-aimed at P220; this session log; the worklog entry; the sandbox
SKILL's P220 notes; the P220 plan's execution record.

**The tree shipped:** commit on `main`, pushed via the SSH wrapper
(the operator key materialized outside the repo and shredded after
the push, the remote ref verified equal to local HEAD).

**The honest-count correction (this session's own second finding):**
mid-verification the collected-count ground truth surfaced a corpus
arithmetic error carried since P219: the P219 manifest read backend
3822 while the P219 tree collected 3821 (the P219 bump script's
docstring said "+6" while its gate module carries 5 rows); this
session's own first bump inherited the wrong baseline (3822 + 8 =
3830) while the tree collects **3829** (3821 + 8). Both corrected in
this wave: the manifest + every surface now read backend **3829**,
badge **5229** (the collected twice-verified ground truth), and the
corpus gates re-verified green on the honest figures (44/44 across
the drift/unpinned/pad/apptier/runbook/lint families). The lesson,
recorded in the sandbox SKILL: a bump script's arithmetic must be
`collected-count before + gate rows = collected-count after`, never
`manifest before + gate rows`.
