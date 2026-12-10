# REMEDIATION PLAN — P172 (2026-12-10, session 353)
## The audit-residual closure + the P171 recovery slice — the first post-campaign cycle

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (full task chain). The P170 record closed the typing campaign (full-tree ratchet raw 0). **P171 was lost**: the session-352 record (`1a55241d`) committed but the push never landed — the workspace reset destroyed the tree. **Validated live this session**: the top-level `tests/` tree re-measures **4399 raw across 286 files** — the exact pre-P171 baseline (P171's claimed 4399→3549 is reproduced as NOT present). The owner's `158cd31c` "z-sandbox tests update" recovered the session logs + the docker z-sandbox batch + two live RLS GUC-pinning fixes (`email_invitation_service.claim` + `membership_service.accept_membership` — validated intact, with their own comments) |
| Base | `158cd31c` (the owner's z-sandbox tests update over the uploaded `01d96e6d` session_351 record) |
| Doctrine | The P162–P170 typing doctrine, unchanged (annotations are claims about EXISTING code, never behavior changes). The audit-remediation doctrine (P145–P161): RED-first, typed error codes, the honest guard. **The M-01 lesson from the P161 register's own mis-sweep**: audit 1's M-01 (UV) was never closed — it was conflated with audit 2's M-01 (entropy). This sprint closes the real one |
| Standing gate at base | pytest **2931/2931** (re-verified this session, first full run, after the documented `ledgersg_app`/`ledgersg_owner` dev-password bootstrap seam — the 22 first-run failures were the seam, not the tree) · vitest **1075/1075** · e2e:full **86 (85 passed + 1 documented fail-soft skip)** · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 (both gates) · mypy ratchet **0/0** · mobile-nav **17/17 (verdict #138: NO TailwindCSS v4 bug)** + translate PROBE PASS + the 7-spec e2e mobile-nav band green via the per-run credential runner · env sweep **zero drift** · corpus manifest badge **4092** |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both independent audits (2026-12-09, at `12da3656`/P144-era) were re-validated
finding-by-finding against the live tree at `158cd31c`:

- **Report 1** (MFA/GST focus): 4/4 High closed (P145 filing-gate quartet,
  P145 counter-0, P145 RC-exclusion + P156 completion, P151/P154 disclosure);
  9/12 Medium closed; **M-01 OPEN** (passkey user verification never required
  — the P161 register line mis-swept it against audit 2's M-01); M-06 partial
  (session-revoke + sid-binding landed; the seam census still reads 5 call
  sites — PDPA erasure/export, amend/F7, tax-code/bank writes ungated);
  M-08 partial (negative gates landed; the PAD/AGENTS Box 13 row still
  misdescribes "= Box 4"; no DB CHECK); 8/10 Low closed; **L-02 partial**
  (kind-scoping landed; the library exception text still echoes to the
  client at `webauthn_service.py:280`/`:610`; challenge consumption is
  still an unconditional UPDATE at `:301`/`:620`).
- **Report 2**: all three High closed or ADR-deferred-by-design (P150/P157
  privileged enrolment gates; P151 declaration + P154 ADR for myTax;
  P152 DNC attestation); 7/7 Medium closed; 4/5 Low closed; **L-01 partial**
  (the TTL constants carry doctrine comments but no ADR to point at).

**Out of scope this sprint (registered, honest):** the myTax API integration
(ADR-P154 reopen conditions), M-06's seam extension (a product-scope
decision — each new seam changes the login UX for every org), M-08's GL
sourcing + DB CHECK (a schema rung — v1.2.44 HOLDS this sprint), audit 1's
H-03 deferred sub-items (mandatory `filing_reference`, "unconfirmed" FILED
display).

## 1. Leg A — audit 1's M-01: passwordless passkeys require user verification

The one live Medium defect. Possession-only passwordless login means a
stolen/unlocked device logs in single-factor. The fix is the audit's own
recommendation, scoped to the passwordless kind only (the login kind keeps
its password factor; the step-up kind keeps the authenticated session):

- `begin_passwordless`: `generate_authentication_options(...,
  user_verification="required")` — the browser then demands PIN/biometric
  (UV) at the ceremony.
- `finish_assertion`: `verify_authentication_response(...,
  require_user_verification=(challenge_row.kind == "passwordless"))` —
  the library enforces the UV flag on the assertion.

TDD: RED — (a) the passwordless begin options carry
`userVerification: "required"`; (b) a passwordless assertion WITHOUT the UV
flag is refused with the typed `webauthn_verification_failed` code and a
generic UV message (the `SoftwareAuthenticator` gains a `user_verified`
switch — the house helper, not a fake verified flag); (c) a login-kind
assertion without UV still passes (the conditional's other arm — the
password-is-the-knowledge-factor doctrine); (d) the happy-path passwordless
finish (UV present, as the suite's authenticator already always sets it)
stays green.

## 2. Leg B — audit 1's L-02 residuals (the webauthn ceremony hardening)

- **The exception echo** (`webauthn_service.py:280` and `:610`): the
  library's exception text is interpolated into the client-visible
  `ValidationError` message. Fix: a generic client message + a server-side
  `logger.warning(..., exc_info=True)` carrying the detail (the audit's own
  recipe; the module's `_emit_audit` already uses the lazy-import logging
  pattern). No test pins the interpolated text (verified by grep).
- **The conditional challenge consumption** (`:301` registration finish,
  `:620` assertion finish): the UPDATE gains `consumed_at__isnull=True` and
  a rowcount check — a concurrent winner between the `_live_challenge` read
  and the UPDATE now surfaces as the typed `webauthn_challenge_consumed`
  refusal instead of silently double-consuming. TDD: RED via a real
  race simulation — `mock.patch("webauthn.verify_authentication_response")`
  with a side effect that consumes the challenge row mid-ceremony (the
  concurrent winner's write landing between our read and our update).

## 3. Leg C — the honest doc residuals

- **M-08's PAD row**: `Project_Architecture_Document.md:878` and
  `AGENTS.md:878` still say Box 13 "= Box 4" — the honest row is
  "= Σ sales documents (IRAS: total revenue)". Pure doc truth, no code.
- **The stale comment** `return_service.py:349` ("`/amend/` creates a new
  linked version") — the P153 honest amend semantics superseded it.
- **Audit 2's L-01**: a one-paragraph ADR note (`docs/ADR-P172-TTL-doctrine.md`)
  pinning the 300 s step-up / 120 s challenge TTL values as reviewed
  decisions (the audit asked for exactly this: "a one-line comment pointing
  at the ADR").

## 4. Leg D — the P171 recovery slice (the tests-tree typing, Leg A re-run)

The lost sprint's own first leg, re-executed verbatim in shape:
`tests/conftest.py` (17 raw — **the P171 lesson: the `pytest.mark.integration`
rebind block is LIVE** and must survive with block-level
`# type: ignore[attr-defined]`, never deleted), the `tests/middleware/`
pair (37), `tests/performance/` (17), and `tests/check_docker_health.py`
(11) — 82 raw to zero, triple-gated (mypy + ruff + the family pytest
selections). The P171 remainder (invariants 536 · security 1358 · gst 454
· core 340 · integration 1085 …) stays registered — see §8.

## 5. Leg E — the vitest + playwright verification (the cycle's standing ask)

Both configs already exist and are mature (the vitest coverage ratchet with
per-glob floors; the playwright config with the live-suite serial contract).
**Verified green this session**: vitest 1075/1075 (138 files), tsc 0,
eslint 0E, e2e:full 86 specs, the mobile-nav e2e band 7/7 through the
per-run credential runner, the 17/17 audit probe, the translate probe.
No config change is warranted — the standing verdict is re-issued as
**#138 (NO TailwindCSS v4 bug)**, recorded in §6.

## 6. The verification matrix (the sprint's standing gate)

pytest **2931 + the new Leg A/B rows** (the corpus manifest + the six
pinned surfaces + the badge move IN THE SAME COMMIT — the P84 doctrine) ·
vitest **1075/1075** unchanged · e2e:full **86** unchanged · tsc 0 ·
eslint 0E · ruff 0 (both gates) · mypy ratchet **0/0** (the ratchet scope
is unchanged — `tests/` sits outside it; Leg D's slice is measured with the
same ad-hoc `mypy tests/...` command the P168/P171 registers used, honest
count printed) · rls_smoke **13/13** · mobile-nav **17/17 + verdict #138**
· translate PASS · env sweep zero drift · corpus + census + Docker gates
green · the screenshot set (the session_353 group) · NO schema rung —
**v1.2.44 HOLDS, the census stays 39/129/34**.

## 7. The deliverables batch (the cycle's own asks)

Screenshots under `docs/screenshots/` (the session_353 set, md5-unique,
pixel-verified) · the `.env.example` trio re-verified against the sweep
gate (zero drift — the working files exist at root/backend/web) ·
`DEPLOYMENT.md` — the §fresh-host step-by-step (git clone → both services)
review pass · `API_CLI_Usage_Guide.md` alignment check (the API surface is
unchanged by Legs A–C: the same routes, the same shapes; the guide's
version row moves only if the drift gate demands it) · the poster
(`docs/ledgersg_poster.html`) P172 alignment · the dev-sandbox SKILL's
own-environment refresh (the §8/§13 rows) · the Docker batch (the backend
compose stack's static validation + the z-sandbox mirror's review — both
already live-verified by the owner's `158cd31c` batch; this session's
addition is the honest review record, not a rewrite) · `worklog.md` +
`docs/session_353.md`.

## 8. Forward (registered, not executed)

1. **The tests-tree typing remainder** (~4317 after Leg D: invariants 536 ·
   security 1358 · gst 454 · core 340 · integration 1085 — the P171 Legs
   B–D re-run, the campaign's next dedicated sprint).
2. **M-06's seam extension** (PDPA erasure/export, GST amend/F7, tax-code
   + bank writes — a product decision each; register an ADR when opened).
3. **M-08's remaining legs** (Box 13 GL sourcing + the DB CHECK — a schema
   rung).
4. **Audit 1's H-03 deferred sub-items** (mandatory `filing_reference`,
   the "unconfirmed" FILED display).
5. **The standing product decisions** (the OVR catalogue + myTax ADR
   reopen conditions — unchanged).
