# Session 198 — the P89 sprint log

**The brief:** the standard six-phase prompt (the corpus now includes
session_197 — the P88 transcript the user committed at `649419af`).

**The environment (the SURVIVING-host path again):** PG 17, Redis, both
dev servers, the venv and node_modules all stood through the recycle.
The readiness walk verified each layer (PG `ledgersg_dev` +
`test_ledgersg_dev` with the 99 RLS policies, Redis +PONG, backend 401,
web 200) before use. The middleware-skip probe re-confirmed the auth
namespace's NULL-context reads; the runtime role's superuser status was
probed directly (the F-07 documented limit, unchanged).

**The audit (the P89 register + the fresh-session sweep):** the full P88
baseline reproduced BEFORE any change — pytest **1376 ×2** · vitest
**831/831** · tsc/eslint 0 · e2e:full **60/60** · mypy 630/823 · p83
probe 9/9 · env sweep zero drift — no live defect. The register items
re-verified live: the P87 service's typed `user_not_found` (the contract
this sprint replaces), the three N+1 sites (payment_service.py:526-549,
dashboard_service.py:339-377, invoicing/views.py:510-550), and the
SECURITY DEFINER read functions' honest motivation check (still zero
audit-log read consumers — deferred again with the P85 rationale).

**The execution (TDD RED-first):** (1) the schema §20 (v1.2.5) —
`core.email_invitation` + the partial unique index + the §17b policies,
applied idempotently to both live DBs; the `EmailInvitation` mirror
passes the conformance drift gate. (2) the 14-test service batch RED →
`email_invitation_service.py` (invite/claim/withdraw/list_outstanding —
the claim requiring BOTH the token and the email match) → GREEN. (3) the
13-test endpoint batch RED (404s) → the members POST dispatch + the
envelope's `pending_invitations` + the withdraw + the claim endpoints →
GREEN; the P87 typed-404 test replaced by the dispatch contract. (4) the
3 N+1 gates RED (the multiplication measured live: 4 / 6 / 18 walks) →
the grouped-aggregate closures → GREEN (≤2 / ≤2 / ≤5) with the 120-test
blast-radius re-run green. (5) the frontend: the hooks batch (4 tests)
RED → the additions → GREEN; the Members card's Emailed rows + the
withdraw flow (4 tests) RED → GREEN; the register page's invite-link
claim journey (4 tests) RED → the form restructure (the Suspense
boundary + the claim flow) → GREEN. (6) the e2e: 3 specs — the full
claim journey reads the token from the DELIVERED email (the console
backend's log — quoted-printable-normalised; **two live finds on the
way**: the MIME encoding mangling the token regex, and the claim-failure
routing that unmounted the error Alert before the full-run could see it —
the page now STAYS with the error surfaced, the product-correct fix).

**The gate (post-change, every number executed):** pytest **1405 ×2** ·
vitest **845/845** (101 files) · tsc 0 · eslint 0 · ruff 0 on touched
files · mypy **596/823 — the ratchet SHRANK** (the TenantModel.save
annotation at the source retired 30+ untyped-call findings tree-wide) ·
**e2e:full 63/63** · mobile-nav 17/17 + translate — the TWENTY-SIXTH
consecutive sprint, NO TailwindCSS v4 bug (re-proven POST-change) · the
corpus-truth gate 4/4 (**1405 · 845 · 63 = 15+48 · badge 2313**) · the
p83 probe 9/9 · the env sweep zero drift (two deliberate new keys:
`DEFAULT_FROM_EMAIL` + `INVITATION_WEB_URL`, both templated) · npm audit
0 + pip-audit 0 · 8 screenshots (688-695) pixel-verified via the
canonical pair.

**The docs batch:** the four governing headers (CLAUDE 2.87.0 / SKILL
2.71.0 / PAD 3.76.0 / AGENTS P89 status), the README (the P89 milestone
entry + the corpus surfaces + the badge), the API guide **3.23.0** + the
P89 addendum (the dispatch contract + the claim/withdraw endpoints + the
envelope's pending_invitations + the `user_not_found` retirement),
DEPLOYMENT's §16 P89 revision + the v1.2.5 schema step, both posters
(the counts + the qw4 membership card now names the email-token
invitations), the sandbox-setup runbook (the P89 counts + the
email-token e2e's log-reading convention + the `[m` transport-mangling
lesson), the `.env.example` P89 re-verification (two deliberate new
keys), worklog + this session log + the P89 report.
