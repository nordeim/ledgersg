# REMEDIATION PLAN — P152 (2026-12-09, session 314)
## H-03 — the DNC-check evidence + M-05 — the preview↔server parity batch (schema rung v1.2.41)

| Item | Value |
|---|---|
| Input | The P151 plan's §3 forward register (the top two lanes) + audit report 2; this session's fresh source validation below |
| Base | `71532b7d` (the user's session-313 record; P151 landed at `5bcc37ee`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2650** · vitest **1017/1017** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (686/823) · e2e:full **86/86** · rls_smoke 13/13 · mobile-nav 17/17 (verdict #111: no TailwindCSS v4 bug) · translate PASS · the corpus gate 4/4 (manifest 2650/1017/86, badge 3753) |

---

## 0. The validation ledger (this session's source-verified status)

| ID | Sev | Status | The evidence (re-read at `71532b7d`) |
|---|---|---|---|
| **H-03** — DNC Registry check is an operator manual duty, not an enforced control | High | **OPEN — this sprint (Leg A)** | The audit's fix: *"integrate a DNC-check evidence field (checked-at, source, ticket) that `marketing_clearance` requires before clearing"*. The seam: `pdpa_service.marketing_clearance` (:191-221) — the two-source gate (a live MARKETING consent + the do-not-contact flag unset), the statutory DNC-registry check documented as out-of-system. **The design (rung v1.2.41, COLUMN-ONLY — the census unchanged): `core.contact.dnc_attestation JSONB NULL` — the operator's registry check made a system record (`{checked_at, source, ticket, checked_by}`). The clearance gate: the registry channels (SMS, PHONE — the DNC Registry covers Singapore telephone numbers; EMAIL is not registry-checkable and keeps the consent+unsubscribe regime) require a FRESH attestation (`DNC_ATTESTATION_MAX_AGE_DAYS = 30`); the typed reasons gain `dnc_check_missing` / `dnc_check_stale`; the response carries `attestation_required`, `dnc_attestation` (the evidence + its age in days). The write path: `POST /invoicing/contacts/{id}/dnc-check/` (can_manage_org-gated) — the {source, ticket} payload → the attestation write + the P96 `_emit_pdpa_audit` row (the compliance-mandated mutation, CRITICAL-emission per the P132 doctrine). The web: the data-subject dialog's clearance panel gains the attestation action + the new reasons' chips.** |
| **M-05** — Frontend GST preview ↔ server computation parity rests on discipline, not a gate | Med | **OPEN — this sprint (Leg B)** | The audit's fix: *"add a parity test batch (fixed invoice fixtures → assert preview output equals server recompute) and run it in CI; pin the GST fraction/rounding constants in a shared contract test."* The seams: `apps/web/src/lib/gst-engine.ts` (the preview-only engine, the header correctly disclaims authority) vs `calculation_service.py`. **The design: the shared fixture (`docs/parity_fixtures/gst_parity_p152.json` — the invoice shapes + the expected line/box figures, committed to the repo) + TWO suites reading the SAME file: the vitest batch (the preview engine over every fixture → the expected figures) + the pytest batch (`GSTCalculationService` over the same → the same); both pin the rounding constants (the 2-dp fraction behaviour). A drift on either side fails its own suite — the parity gate the discipline now isn't.** |
| **M-04** — F7 revised figures are entirely operator-supplied | Med | FORWARD (§3) | The F7 assistance view — a feature lane of its own (the pre-fill + the box-by-box confirm), not this sprint's shape. |
| **M-06** — Breach-corpus screening fails open silently | Med | FORWARD (§3) | The startup check + the health gauge — small but its own lane (the boot-gate semantics need care). |
| **M-01** — Recovery codes carry ~40 bits each | Med | FORWARD (§3) | The 128-bit mint + the next-enrolment migration. |
| **M-03** — Registration lacks email verification | Med | FORWARD (§3) | The claim gate on `email_verified_at`. |

---

## 1. Leg A — the DNC-check evidence (schema rung v1.2.41, COLUMN-ONLY)

1. **The schema:** `core.contact` gains `dnc_attestation JSONB NULL` — column-only (the census UNCHANGED at 39/129/34); the rung section + the changelog row + the header 1.2.40 → 1.2.41; NO seed (NULL = no check recorded — the honest pre-rung state).
2. **The model:** `dnc_attestation = models.JSONField(null=True)` on `Contact`.
3. **The gate (`marketing_clearance`):** for SMS/PHONE — no attestation → `dnc_check_missing`; older than 30 days → `dnc_check_stale`; the response gains `attestation_required` + `dnc_attestation` (the evidence + `age_days`). EMAIL keeps the two-source gate (the registry does not cover email addresses — the consent + unsubscribe regime governs it; the statutory-honest shape).
4. **The write (`record_dnc_check` + the endpoint):** `POST /api/v1/{org}/invoicing/contacts/{id}/dnc-check/` (can_manage_org-gated, ratelimited like the consent grant) — the {source, ticket} payload (source ∈ a small allow-list: `DNC_REGISTRY`, `MANUAL_REVIEW`, `OTHER`? Keep it free-form-but-required ≥3 chars + ticket required) → the attestation write + the `_emit_pdpa_audit` row (the compliance mutation is audited).
5. **The web (`data-subject-dialog.tsx`):** the clearance panel — the per-channel chip row gains the attestation status (fresh/stale/missing); the "Record DNC check" action (source + ticket inputs) → the new endpoint → the clearance refetch.
6. **The tests (RED first):** (1) the registry channel without an attestation → `dnc_check_missing`; (2) a fresh attestation → cleared (when the consent gate passes); (3) a stale attestation (31d) → `dnc_check_stale`; (4) EMAIL never requires one (the consent gate alone); (5) the endpoint writes the attestation + the audit row (the count + the payload shape); (6) the response's evidence block; (7) the rung pins (the column + the header + the census unchanged).

## 2. Leg B — the preview↔server parity batch (M-05)

1. **The fixture:** `docs/parity_fixtures/gst_parity_p152.json` — ~6 invoice shapes spanning the parity-relevant matrix (standard-rated, zero-rated, exempt, mixed apportionment, FX-translated, the negative-line credit-note shape) each with the line inputs + the expected outputs (the tax figures at 2dp).
2. **The vitest batch:** `apps/web/src/lib/__tests__/gst-parity.p152.test.ts` — the preview engine over every fixture → the expected figures.
3. **The pytest batch:** `tests/gst/test_gst_parity_p152.py` — `GSTCalculationService` over the same fixture file → the same expected figures (the fixture path resolved from the repo root).
4. **The constants pin:** both suites pin the rounding constants (the 2-dp half-up fraction behaviour) — a drift in either engine's constants fails its own suite.
5. **The CI shape:** both suites are part of the standing corpus (the vitest/pytest counts) — no new CI config needed (the audit's "run it in CI" is satisfied by the corpus membership).

## 3. Forward (registered, not executed)

1. **M-04** (F7 assist) · **M-06** (the corpus gauge) · **M-01** (the 128-bit recovery codes) · **M-03** (the email-verification gate).
2. The myTax integration ADR (the H-02 medium-term evaluation).

## 4. The verification matrix (the sprint's standing gate)

pytest green (2650 + ~10 the Leg A suite + ~4 the Leg B batch ≈ **2664**) · vitest green (1017 + ~6 the Leg A dialog suite + ~4 the parity batch ≈ **1027**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · the corpus gate 4/4 (the manifest + badge surfaces) · e2e:full 86/86 (the data-subject dialog's existing e2e — extend with the attestation flow only if cheap) · rls_smoke 13/13 · the mobile-nav 17/17 + translate probes · the screenshots (session 314: the canonical 8 at **1616-1623** + the sprint's own surface **1624** the DNC attestation panel) · the API guide **3.85.0** (the dnc-check endpoint + the clearance's new fields) · both posters · `docs/session_314.md` + the worklog entry.
