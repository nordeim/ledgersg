# REMEDIATION PLAN — P154 (2026-12-09, session 318)
## M-03 — the email-verification claim gate + M-07 — the reviewer≠filer segregation gate (NO schema rung: two service gates + one web branch)

| Item | Value |
|---|---|
| Input | The P153 plan's §3 forward register (the auth pair) + audit reports 1/2/3 + this session's fresh source validation below |
| Base | `124805e5` (the user's session-317 record; P153 landed at `c307919a`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base (reproduced this session on the fresh-wipe rebuild) | pytest **2685** · vitest **1039/1039** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (702/823) · mobile-nav **17/17** (verdict #113: no TailwindCSS v4 bug) · translate PASS · env sweep zero drift · backend health `breach_corpus` block LIVE |

---

## 0. The validation ledger (this session's source-verified status — the audit reports re-validated at `124805e5`)

The two named audit reports (`Independent_Code_Review_Audit_Report_2026-12-09_1.md` / `_2.md`, both auditing the P144 tree `12da3656`) plus the P145 follow-up report `_3.md`, re-validated finding-by-finding at the CURRENT tree:

### Audit report 2 (the register the P150-P153 sprints worked)

| ID | Sev | Status | The evidence (re-read at `124805e5`) |
|---|---|---|---|
| **H-01** — MFA opt-in for privileged actors | High | **CLOSED (P150)** | `mfa_service._gate_privileged_enrolment` + `core.app_user.mfa_enrolment_deadline` (v1.2.39) — the typed `mfa_enrolment_required` 403 at the four seams; verified at source. |
| **H-02** — no myTax submission; filing self-attested | High | **SHORT-TERM CLOSED (P151/P153); ADR this sprint (§3)** | The structured `filing_declaration` JSONB + the F7 confirm trail landed; the myTax boundary disclosed in the UI/API guide/README. The medium-term evaluation → the ADR below. |
| **H-03** — DNC check is an operator manual duty | High | **CLOSED (P152)** | `invoicing."contact".dnc_attestation` (v1.2.41) + the typed `dnc_check_missing`/`dnc_check_stale` reasons + the record endpoint. |
| **M-01** — recovery codes ~40 bits | Med | **CLOSED (P145) — the register's stale entry, corrected here** | `mfa_service.py:310` mints `secrets.token_hex(16)` (128-bit) with the P145 comment; report 3's §2 re-verified it. The P152/P153 plans carried "M-01 forward" from a stale register — this plan corrects the ledger: **no code work owed**. |
| **M-02** — override evidence in free-text notes | Med | **CLOSED (P151)** | `gst."return".filing_declaration` JSONB — the `{box, computed, filed, reason, filer, at}` delta trail. |
| **M-03** — registration lacks email verification; the claim binds on an unverified identifier | Med | **OPEN — this sprint (Leg A)** | Validated at source: `email_invitation_service.claim()` (the P89 email-token path) requires the token + the authenticated email match — but NEVER consults `app_user.email_verified_at`; `request_email_verification`/`confirm_email_verification` exist (auth_service:825/846) and stamp the flag, but nothing consumes it as a gate. **The fix (the audit's own remedy): gate the invitation claim AND the GST-filing role grant on `email_verified_at`; keep the token+email dual requirement.** |
| **M-04** — F7 figures operator-supplied | Med | **CLOSED (P153)** | `propose_f7_figures` + `GET /gst/returns/{id}/f7-proposal/` + the `f7_proposal` declaration key. |
| **M-05** — preview↔server parity rests on discipline | Med | **CLOSED (P152)** | The shared fixture `docs/parity_fixtures/gst_parity_p152.json` + the twin suites. |
| **M-06** — breach-corpus fails open silently | Med | **CLOSED (P153)** | `corpus_status(purpose)` on both health bodies + `ledgersg.W097` boot warning — verified LIVE on this session's restarted server. |
| **M-07** — no GST registration turnover monitor | Med | **FORWARD (§4)** | `gst.threshold_snapshot` is DDL + audit trigger only (schema:941); no model/service/view exists. A genuine feature lane — registered. |
| L-01…L-05, I-01…I-05 | Low/Info | mixed | L-02/L-03 closed (P146/P139 riders); the rest are docs/hygiene items riding the forward register. |

### Audit report 1 (the register the P145/P146 sprints worked — the residual items)

| ID | Sev | Status | The evidence (re-read at `124805e5`) |
|---|---|---|---|
| **M-07** — no segregation of duties between review and filing | Med | **OPEN — this sprint (Leg B)** | Validated at source: `review_return` stamps `reviewed_by_id`; `file_return` receives `filed_by_id`; nothing compares them. The P108 review gate (overrides force REVIEWED) can be self-approved. **The fix (the audit's own remedy): enforce `reviewed_by != filed_by` when the org has ≥ 2 accepted members holding `can_file_gst`; the single-filer org exception is explicit and documented.** |
| **M-09** — partial-exemption subset (reg-33 numerator, reg-35, incidental deduction, longer-period adjustment) | Med | **FORWARD (§4)** | No `ES33`/reg-33 handling in `calculation_service`; the longer-period adjustment remains a comment. A statutory computation lane — needs its own sprint (schema + compute + serializer work). |
| **M-12** — MFA optional everywhere | Med | **PARTIALLY CLOSED (P150)**; the org-policy knob | The privileged-role enforcement landed; the per-org `require_mfa_for_roles` setting is the remaining half — forward. |
| **L-04** — quarterly anchor consistency | Low | **FORWARD (§4)** | The generator's anchoring is unchanged since the audit. |
| **L-06** — `DEFAULT_GST_RATE` silent fallback | Low | **FORWARD (§4)** | `calculation_service.py:23` still defaults 0.09 for lines without a rate (the P131 bands fixed history, not the fallback). |
| **L-07** — RC forced through the residual pool | Low | **FORWARD (§4)** | The RS code's conservative routing is unchanged (an attribution seam — deliberate). |
| **L-08** — `PURCHASE_DEBIT_NOTE` sign | Low | **FORWARD (§4)** | The sign column: credit notes −1, debit notes +1 (calculation_service:227). Needs a domain-truth confirmation (an IRAS-form check) before any change. |
| M-04 (pre-auth oracles) | Med | **Largely CLOSED (P142)** | The passwordless begin synthesizes the decoy for the unknown/no-credential tier; the locked/reset gates fire BEFORE the decoy (the accepted-disclosure posture — documented). |
| M-10 / pay tracking | Med | **CLOSED (P149)** | `pay_return` + `paid_at`/`payment_amount`/`payment_reference`. |
| L-01/L-02/L-03/L-05/L-09 | Low | **CLOSED (P145/P146)** | Verified via report 3's §2 table. |

### Audit report 3 (the P146-P149 register — spot-verified)

F-01 atomicity (closed P146), F-02 re-auth quartet (closed P147), F-03 session revoke (closed P146), F-04/F-05 negative-box + whole-dollar (closed P146), F-06 SQL twin drift (closed — the parity family), F-07 RLS write conjunct (closed v1.2.36 — verified in the schema this session), F-08 kind-scoped challenges (closed P146), F-09/F-10 (closed P146), F-12 sid-bound step-up (closed P149), F-13 pay stub (closed P149).

**The honest conclusion:** the only genuinely-open Medium items validated at source this session are **M-03 (audit 2)** and **M-07 (audit 1)** — both service-gate shaped, both carrying the audit's own concrete remedy, both TDD-able in one sprint. They are this sprint's two legs. The register's stale M-01 entry is corrected above; the myTax ADR is §3.

---

## 1. Leg A — the email-verification claim gate (audit 2's M-03; NO schema rung)

1. **The claim gate** (`email_invitation_service.claim`): after the existing email-match guard, before the membership create — `user.email_verified_at is None` → the typed `ValidationError(code="email_not_verified")` whose message carries the remedy (the `POST /auth/verify-email/` resend + the emailed link). The token+email dual requirement UNCHANGED (the audit's "keep" clause). The claim is the audit's named seam — the identity binding no longer rests on an unverified identifier.
2. **The role-grant gate** (`membership_service.update_member_role`): next to the P139 privileged-MFA target gate — when the NEW role carries `can_file_gst` and the member's user is unverified → the typed `email_not_verified` refusal (the audit's "GST-filing role grants" half). Non-filing roles to unverified members stay permitted (scope precision — the statutory-filing surface is the gated class).
3. **The tests (RED first)** — `tests/core/test_email_verified_claim_gate_p154.py`: (1) the unverified claim refused (the typed code + the remedy in the message); (2) the verified claim succeeds (zero regression); (3) the unverified member granted a `can_file_gst` role refused; (4) the unverified member granted a non-filing role passes (the scope pin); (5) the verified member's filing-role grant passes; (6) the endpoint shape (the claim view's 400 body carries the code).

## 2. Leg B — the reviewer≠filer segregation gate (audit 1's M-07; NO schema rung)

1. **The gate** (`return_service.file_return`): after the row lock and the FILEABLE_STATUSES gate — when `gst_return.reviewed_by_id is not None and gst_return.reviewed_by_id == filed_by_id`, count the org's accepted members whose role carries `can_file_gst`; ≥ 2 → the typed `ValidationError(code="reviewer_filer_same")` whose message carries the segregation remedy (another filer must file — the control the audit trail advertises). The gate fires only on the REVIEWED path (a COMPUTED filing has no reviewer to segregate — the P108 override gate owns that class).
2. **The single-filer exception**: an org with exactly one accepted filing-capable member self-files — allowed, and the exception is explicit in the code comment + the API guide row (the audit's "surface the exception explicitly for single-person orgs").
3. **The filer count**: `_org_can_file_count(org_id)` — `UserOrganisation.objects.filter(org_id=..., accepted_at__isnull=False, role__can_file_gst=True).count()` (the P150 `_holds_privileged_role` query shape, org-scoped).
4. **The web half**: the filing-confirm dialog gains the typed `reviewer_filer_same` branch (the `mfa_step_up_required` precedent) — the dialog stays open with the actionable copy ("another member with filing rights must file this return — the segregation-of-duties control") instead of the generic toast.
5. **The tests (RED first)** — `tests/gst/test_reviewer_filer_segregation_p154.py`: (1) the multi-filer org, reviewer files own review → refused; (2) the multi-filer org, a different filer → passes; (3) the single-filer org, self-filing → passes (the documented exception); (4) the COMPUTED path (no reviewer) → passes (zero regression). The vitest batch: the dialog's typed branch renders the copy + stays open (the P145 dialog suite pattern).

## 3. The rider — the myTax integration ADR (audit 2's H-02 medium-term evaluation)

The decision record `docs/ADR-P154-myTax-submission-integration.md`: **feasibility CONFIRMED this session against the IRAS API Developer Portal** — the Corppass-gateway family exists: `POST /submitF5F8ReturnCorpPass` (file F5/F8, online), `POST /submitF5ReturnCorpPass` (offline), `POST /submitF7ReturnCorpPass` (F7 edits), `POST /submitTransactionListingCorpPass` (listings); the GST Submission Plan is rate-limited at 3500 calls/hour and requires developer subscription + Corppass authorisation by the filing entity. **The decision: DEFER the integration** — the record-then-transcribe posture (the structured declaration + the checklist, landed P151/P153) stays; the integration is a roadmap lane gated on (a) the IRAS developer-subscription onboarding, (b) the Corppass entity-authorisation UX, (c) a credential-custody security review (the gateway credentials are filing-capable secrets), (d) the submission receipt's arrival as a first-class `filing_declaration` key. The ADR records the evidence, the four endpoints, and the reopen conditions.

## 4. Forward (registered, not executed)

1. **M-09** (audit 1) — the partial-exemption completion (reg-33 numerator / reg-35 / incidental deduction / the longer-period adjustment) — the statutory computation lane.
2. **M-07** (audit 2) — the GST registration turnover monitor (the `gst.threshold_snapshot` service + the rolling 12-month compute + the 80%/100% alerts).
3. **L-06** — the `DEFAULT_GST_RATE` silent-fallback hard-fail.
4. **L-07/L-08** — the RC direct-attribution seam; the debit-note sign confirmation.
5. **M-12's remainder** — the per-org `require_mfa_for_roles` setting.
6. **L-04** — the quarterly anchor consistency.
7. **I-02** (both reports) — the docs index + the archive of the pre-P100 sprint notes.
8. The P87-accept-when-unverified consideration (the same M-03 reasoning applied to the authenticated accept path — reasoned, not the audit's named seam).
9. **L-10/I-01** — the ATOMIC_REQUESTS partial-write documentation rule; the metric reconciliation.

## 5. The verification matrix (the sprint's standing gate)

pytest green (2685 + ~6 the Leg A suite + ~4 the Leg B suite ≈ **2695**) · vitest green (1039 + ~4 the dialog suite ≈ **1043**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (702, never grown) · e2e:full 86/86 · rls_smoke 13/13 · the corpus gate 4/4 (the manifest + badge surfaces — computed by Python) · mobile-nav 17/17 + translate PASS · the screenshots (session 318: the canonical 8 at **1648-1655** + the sprint's own surface **1656** the segregation refusal dialog) · the API guide **3.87.0** (the two new typed refusals + the ADR reference) · both posters · the CHANGELOG 3.87.0 · `docs/session_318.md` + the worklog entry.
