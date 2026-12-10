# REMEDIATION PLAN — P173 (2026-12-10, session 355)
## The gst_payment sid-seam repair + the TTL-ADR completion + the invariants typing slice (the P171 Leg B re-run)

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (full task chain). The P172 record closed audit 1's M-01 + L-02 and re-ran the P171-loss Leg A slice; the push landed (`e9fe5e6e`, verified on the remote). The owner's `0a9d6f09` "z-sandbox tests update" then added `docs/session_354.md` — the saved raw log of the P172 session (doc-only; verified: `git diff e9fe5e6e..0a9d6f09` = 1 file, +95 lines). This cycle's live re-validation of the two audit reports found ONE NEW defect the audits never named: the `gst_payment` step-up seam threads no sid |
| Base | `0a9d6f09` (the owner's session_354 raw-log upload over the pushed P172 `e9fe5e6e`) |
| Doctrine | The P145–P172 audit-remediation doctrine: RED-first, typed error codes, the honest guard; the P162–P170 typing doctrine (annotations are claims about EXISTING code, never behavior changes). The P149 sid-lineage doctrine: an unbindable window is no window — but a window the caller can never bind is a broken seam, not a closed one |
| Standing gate at base | pytest **2940/2940** · vitest **1075/1075 (138 files)** · e2e:full **86 (85 passed + 1 documented fail-soft skip)** · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 (bare + mechanical; the scripts profile green under the repo-root pyproject) · mypy ratchet **0/0** (the venv-python invocation) · mobile-nav **17/17 (verdict #139: NO TailwindCSS v4 bug)** + translate PROBE PASS · env sweep zero drift · corpus manifest badge **4101** · the tests/ tree re-measured **4333 raw / 281 files** (the P171-loss remainder + the two P172 test files, live-measured this session) |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both independent audits (2026-12-09, at `12da3656`/P144-era) re-validated
finding-by-finding against the live tree at `0a9d6f09`, this session:

- **Report 1** (MFA/GST): 4/4 High closed or sub-item-deferred (H-03's
  disclosure landed; `filing_reference` optional + no "unconfirmed" FILED
  marker remain the registered product decisions); 10/12 Medium closed
  (**M-06 partial** — the seam census: PDPA erase/export, GST amend/F7,
  tax-code writes, bank writes all still ungated by step-up; **M-08
  partial** — Box 13 still sourced from sales documents, no DB CHECK);
  10/10 Low closed (M-01 and L-02 both genuinely closed by P172 —
  verified in the code).
- **Report 2**: all three High closed or ADR-deferred (H-02 myTax by
  its own ADR); 7/7 Medium closed; L-01 **PARTIAL** — the P172 ADR
  exists (`docs/ADR-P172-TTL-doctrine.md`) but its own three residuals
  never landed: (a) the in-code TTL comments still cite only the P100
  doctrine, never the ADR; (b) the ADR is absent from `docs/README.md`'s
  live-contract table AND from the census `LIVE_DOCS` set
  (`tests/security/test_docs_index_p161.py:36`); (c) the ADR's
  Consequences section cites `tests/security/test_step_up_sid_p149.py`
  — a file that does NOT exist (the TTL/sid pins live in
  `tests/security/test_mfa_step_up_p137.py`).
- **The validation's own live find (the cycle's Leg A):** the
  `gst_payment` step-up seam is broken for exactly the users it exists
  to gate. `return_service.py:1634` calls
  `require_step_up(actor_id, scope="gst_payment")` with NO sid, while
  its own template (`file_return`, `:713`) threads
  `sid=actor_sid` from the view's token (`mfa_service.actor_sid(request)`,
  `views.py:543`). The P149 gate requires `sid is not None and
  stamp_sid == sid` (`mfa_service.py:701-708`) — so an MFA-ENABLED
  actor with a fresh, correctly-bound step-up stamp is ALWAYS refused
  (`MfaStepUpRequired`): fail-closed, never a security hole, but the
  happy path is unreachable by construction. The only pinned arm is
  the refusal (`tests/gst/test_gst_payment_p149.py:129`); the web pay
  surface (`usePayGSTReturn` → `PaymentDialog`) has no
  `mfa_step_up_required` branch at all — a typed 403 renders only an
  error toast. The API guide's P149 addendum promises "an MFA-enabled
  caller needs the fresh step-up window" — a window the API can never
  accept. Verified live at every site this session.
- **Report 3** (2026-12-09_3): closed at HEAD (the F-01…F-14 register
  re-checked — one paragraph in the session log).

**Out of scope this sprint (registered, honest):** M-06's seam
extension (a product decision each — the register's standing shape),
M-08's GL sourcing + DB CHECK (a schema rung — v1.2.44 HOLDS), H-03's
`filing_reference`-mandatory + "unconfirmed" FILED display (product
decisions), the myTax integration (ADR-P154), audit 2's I-04
reminder flow.

## 1. Leg A — the gst_payment sid seam (the new find, TDD RED-first)

The fix mirrors `file_return`'s own template exactly:

- **Service**: `pay_return` gains `actor_sid: str | None = None` (the
  parameter slot after `actor_id`, the template's shape) and threads
  it: `require_step_up(actor_id, scope="gst_payment", sid=actor_sid)`.
- **View**: `GSTReturnPaymentView.post` passes
  `actor_sid=mfa_service.actor_sid(request)` (the filing view's own
  sourcing).
- **Web**: the pay flow gains the filing flow's exact typed-403
  pattern — `payReturn.mutate(..., { onError })` checks
  `error.code === "mfa_step_up_required"`, opens the `StepUpPrompt`
  (factor off `error.details?.factor`), and the verified retry
  re-fires the same mutation (the P137 banking-forms doctrine, the
  reports surface's own precedent at `reports-client.tsx:865`).

TDD: RED — (a) the service-level row: an MFA-confirmed actor with a
FRESH stamp bound to the caller's sid CAN pay (today: refused — the
defect); (b) the view-level row: the pay endpoint with a sid-bearing
token + fresh stamp succeeds (today: 403); (c) the mismatch arm stays
refused (the fail-closed contract, pinned alongside). Web: the typed
403 renders the step-up prompt + the verified retry re-fires (the
banking forms' test shape, `make-payment-form.test.tsx:292-312`).

## 2. Leg B — audit 2's L-01 completion (the ADR's own residuals)

- **The in-code pointers**: the TTL constants' comments
  (`mfa_service.py` `MFA_STEP_UP_TTL_SECONDS` and
  `webauthn_service.py` `WEBAUTHN_CHALLENGE_TTL_SECONDS`) gain the
  one-line pointer at `docs/ADR-P172-TTL-doctrine.md` — the audit's
  literal ask, never delivered by P172.
- **The registration**: `docs/README.md`'s live-contract table gains
  the ADR-P172 row; the census `LIVE_DOCS` set
  (`tests/security/test_docs_index_p161.py`) gains the file — a NEW
  census row rides the same commit (the P161 doctrine).
- **The ADR's own citation**: `tests/security/test_step_up_sid_p149.py`
  → the real file `tests/security/test_mfa_step_up_p137.py` (verified:
  the TTL pins + the sid-lineage rows live there).

## 3. Leg C — the PAD diagram label (audit 1's I-01 trivial residual)

`Project_Architecture_Document.md:678` — the Mermaid node still reads
"PostgreSQL 16" while `:839` (and the live sandbox) say 17. One word.

## 4. Leg D — the invariants typing slice (the P171 Leg B re-run)

Live-measured this session: `tests/invariants/` = **536 raw / 31
files** (the exact pre-P171 shape: p109 67 · p106 42 · p148 38 ·
p119 35 · p129 31 · tieout 30 · p111 28 · p108 28 · …). The sprint
works the family top-down, file by file, each triple-gated (mypy on
the file → ruff on the file → the family's pytest selection green),
the P168 honest-annotation doctrine throughout (never a default, the
field's truth read at each def). The batch annotator rides the repo's
`scripts/` convention (the P171 script was lost with its session).
The close prints the honest remainder. The other families (security
1358 · integration 1085 · gst 454 · core 340) stay registered.

## 5. The vitest + playwright verification (the cycle's standing ask)

Both configs already mature and green at base (verified this
session: vitest 1075/1075, tsc 0, eslint 0E, e2e:full 86, the
mobile-nav band green inside e2e:full, the 17/17 audit probe, the
translate probe — **verdict #139, NO TailwindCSS v4 bug**). Leg A adds
the pay-flow step-up wiring rows; no config change is warranted.

## 6. The verification matrix (the sprint's standing gate)

pytest **2940 + the Leg A rows** (the corpus manifest + the six pinned
surfaces + the badge move IN THE SAME COMMIT — the P84 doctrine) ·
vitest **1075 + the Leg A web rows** · e2e:full **86** unchanged ·
tsc 0 · eslint 0E · ruff 0 (both gates) · mypy ratchet **0/0** (the
scope unchanged; Leg D measured ad-hoc per family, honest count
printed) · rls_smoke **13/13** · mobile-nav **17/17 + verdict #139**
· translate PASS · env sweep zero drift · corpus + census + Docker
gates green (the census gains the ADR-P172 LIVE_DOCS row — an
expected, additive gate change) · the screenshot set (the session_355
group) · NO schema rung — **v1.2.44 HOLDS, the domain census stays
39/129/34**.

## 7. The deliverables batch (the cycle's own asks)

Screenshots under `docs/screenshots/` (the session_355 set, md5-unique,
pixel-verified) · the `.env.example` trio re-verified against the
sweep gate · `docs/DEPLOYMENT.md` review pass + the §16 P173 row ·
`API_CLI_Usage_Guide.md` — the P149 addendum's sid-binding repair note
(the guide's contract becomes actually deliverable; a version row
moves only if the drift gate demands it) · the poster
(`docs/ledgersg_poster.html`) P173 alignment · the dev-sandbox SKILL's
own-environment refresh · the Docker batch (the backend compose stack
+ the z-sandbox mirror — the static gates re-validated; the honest
review record, not a rewrite: the owner's `158cd31c` batch
live-verified both) · `worklog.md` + `docs/session_355.md` (the
session number: the owner's `0a9d6f09` consumed 354 for the raw P172
log).

## 8. Forward (registered, not executed)

1. **The tests-tree typing remainder** (the live count after Leg D —
   the security 1358 · integration 1085 · gst 454 · core 340 families).
2. **M-06's seam extension** (PDPA erasure/export, GST amend/F7,
   tax-code + bank writes — a product decision each; register an ADR
   when opened).
3. **M-08's remaining legs** (Box 13 GL sourcing + the DB CHECK — a
   schema rung).
4. **Audit 1's H-03 deferred sub-items** (mandatory `filing_reference`,
   the "unconfirmed" FILED display).
5. **Audit 2's I-04** (the filing-due reminder flow).
6. The standing product decisions (the OVR catalogue + myTax ADR
   reopen conditions — unchanged).
