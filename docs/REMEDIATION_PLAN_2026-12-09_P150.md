# REMEDIATION PLAN — P150 (2026-12-09, session 310)
## H-01 — the privileged-seam MFA enforcement + the payment UX panel (schema rung v1.2.39)

| Item | Value |
|---|---|
| Input | The P149 plan's §3 forward register + audit report 2; this session's fresh source validation below |
| Base | `1108fe55` (the user's session-309 record; P149 landed at `3495c2aa`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2632** · vitest **1009/1009** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (684/823) · e2e:full **85/85** · rls_smoke 13/13 · mobile-nav 17/17 (verdict #109: no TailwindCSS v4 bug) · translate PASS · the corpus gate 4/4 (manifest 2632/1009/85, badge 3726) |

---

## 0. The validation ledger (this session's source-verified status)

| ID | Sev | Status | The evidence (re-read at `1108fe55`) |
|---|---|---|---|
| **H-01** — MFA is opt-in only; privileged actors file GST and move money single-factor | High | **OPEN — this sprint (Leg A)** | The residual is precisely bounded: the P139 escalation seam ALREADY refuses a factor-less member escalated into the privileged class (`membership_service.py:394-410`, the typed `privileged_mfa_required`) — the seven CONTROL flags + `Role.is_privileged` exist (`role.py:115-138`). What remains: **the factor-less actor who ALREADY holds a privileged role** — the org-creation bootstrap Owner (`organisation_service.py:255-286`: the Owner role carries every flag; `_assign_owner_role` grants it to a brand-new factor-less user) and the grandfathered pre-P139 memberships — passes every sensitive seam silently (`require_step_up`'s factor-less early return, `mfa_service.py:525-537`). The audit's fix: role-scoped enforcement + a 14-day grandfather + the typed `mfa_enrolment_required` refusal. **The design (the audit's own shape, built on the P149 sid plumbing): `core.app_user.mfa_enrolment_deadline TIMESTAMPTZ NULL` (rung v1.2.39, column-only) — the grandfather stamp; the gate's factor-less path gains the privileged check: `_holds_privileged_role(user_id)` (UserOrganisation ⋈ Role.is_privileged) → privileged + factor-less + (deadline NULL or elapsed) → the typed `mfa_enrolment_required` refusal whose details carry the enrolment remedy (the remaining window when one exists); privileged + factor-less + deadline in the future → pass (the countdown window); unprivileged → the silent pass (the zero-regression contract holds for the creation tier). The bootstrap seeding: `_assign_owner_role` stamps the creator's deadline NOW()+14d when factor-less; the rung seeds existing factor-less privileged members NOW()+14d. The step-up-with-factor path is UNCHANGED (the P149 sid semantics).** |
| **The payment UX** — the P149 API has no web surface | Info | **OPEN — this sprint (Leg B)** | The P149 payment rung is API-only (`pay_return` + the route + the detail's `payment` block; `grep: no pay caller in web/src`); the reports page's FILED row offers only Amend (`reports-client.tsx:634-643`). **The design: the FILED row (canFileGst) gains "Record payment" — a dialog (payment date + amount + reference) → POST the route → the row shows the paid state (a Paid badge + the payment block in the expanded row); a vitest component test + the e2e flow.** |
| H-02/M-02 — the structured filing declaration (JSONB replacing free-text notes) | High | **FORWARD (§3)** | A schema-carrying feature row (the JSONB column + the serializer + the UI) — the next rung's lane after the H-01 enforcement lands. |
| H-03 — DNC parity CI · M-04 — F7 assist · M-05 — parity CI · M-06 — the corpus gauge | Med | **FORWARD (§3)** | The CI-shaped pair + the two feature rows — unchanged from the P149 register. |

---

## 1. Leg A — the privileged-seam MFA enforcement (schema rung v1.2.39, the enrolment-deadline column)

1. **The schema:** `core.app_user` gains `mfa_enrolment_deadline TIMESTAMPTZ NULL` — column-only (the census UNCHANGED at 39/129/34); the rung section + the changelog row + the header 1.2.38 → 1.2.39; the idempotent ladder block seeds existing factor-less privileged members (`UPDATE core.app_user SET mfa_enrolment_deadline = NOW() + interval '14 days' WHERE mfa_enrolment_deadline IS NULL AND (no live device/passkey) AND (holds a privileged role)` — the SQL form of the seed).
2. **The model:** the field on `AppUser`.
3. **The gate:** `require_step_up`'s factor-less early return gains the privileged check — `_holds_privileged_role(user_id)`: the typed `MfaEnrolmentRequired` refusal (the audit's own code name; details: the scope, the remaining days, the enrolment remedy) when the deadline is NULL or elapsed; the pass within the window; the silent pass for the unprivileged.
4. **The bootstrap seeding:** `_assign_owner_role` stamps the factor-less creator's deadline NOW()+14d; the invitation-acceptance path that grants a privileged role does the same (the P139 seam refuses factor-less escalation — only the bootstrap-shaped grants need the stamp).
5. **The tests (RED first):** (1) a factor-less privileged actor at a sensitive seam → the typed refusal (RED: passes silently today); (2) the same actor within the 14-day window → passes; (3) the unprivileged factor-less actor → still silent (the zero-regression pin); (4) the elapsed deadline → refuses; (5) the privileged actor WITH a factor → the P149 sid-window path unchanged; (6) the bootstrap seeding (the org-creation stamps the deadline); (7) the rung pin (the column + the header + the ladder row).

## 2. Leg B — the payment UX panel (the web surface for the P149 API)

1. **The API client:** `use-reports.ts` (or the reports client's own mutation) gains the `payReturn` mutation → `POST /api/v1/orgs/{org}/gst/returns/{id}/pay/`.
2. **The UI:** the FILED row (canFileGst) gains "Record payment" → a dialog (date defaults to today, amount defaults to the return's net GST, reference free) → the POST → success shows the row's Paid badge + the payment block in the expanded row (paid_at / amount / reference from the detail's `payment` block).
3. **The tests:** a vitest component test (the dialog renders on FILED rows only, the un-FILED row refuses, the mutation posts the payload) + the e2e flow (the reports page: the filed return → Record payment → the paid state).

## 3. Forward (registered, not executed)

1. **H-02/M-02** — the structured filing declaration (JSONB: the boxes filed, filer, timestamp, myTax confirmation, the computed-snapshot hash).
2. **H-03** (DNC parity CI) · **M-04** (F7 assist) · **M-05** (parity CI) · **M-06** (the corpus gauge).
3. The myTax integration ADR (the medium-term H-02 evaluation).

## 4. The verification matrix (the sprint's standing gate)

pytest green (2632 + ~7 the Leg A suite ≈ **2639**) · vitest green (1009 + 1-2 the Leg B component tests ≈ **1010-1011**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · the corpus gate 4/4 (the manifest + badge surfaces) · e2e:full (85 + the payment flow ≈ **86**) · rls_smoke 13/13 · the mobile-nav 17/17 + translate probes · the screenshots (session 310: the canonical 8 at **1584-1591** + the sprint's own surface **1592** the payment panel) · the API guide **3.83.0** (the MFA enrolment enforcement's consumer-visible shape + the payment UI note) · both posters · `docs/session_310.md` + the worklog entry.
