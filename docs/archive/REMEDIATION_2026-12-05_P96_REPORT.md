# LedgerSG Remediation Report P96: The Historical-Rate Truth (the resolve_rate(code, date) Seam) + the Exact Balance (the v1.2.7 Trigger + the 6990 Rounding Line) + the Privilege Seam (the Actor-Hierarchy Guards + the Membership Audit Trail) + the PDF's Per-Line Rate + the Settings Hygiene Trio

**Date:** 2026-12-05 (session 211/212)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-05_P96.md` (validated against the codebase before execution — every register item re-verified in code, TDD RED-first)
**Prior:** the P95 report (`docs/REMEDIATION_2026-12-05_P95_REPORT.md`, executed at `e5856038`, pushed)

## 0. The environment + the baseline

The surviving-environment restart (the runbook path: PG 17, Redis 7.2.5,
both dev servers, `git pull --ff-only` — the remote's only intervening
change was the user's `docs/session_211.md` log). **Baseline, all green
BEFORE any change:** pytest **1467P/0F/0S** · vitest **845/845 (101
files)** · tsc 0 · eslint 0 · ruff-mechanical + lint-scripts 0 · mypy
ratchet **OK (597/823)** · env sweep zero drift · mobile-nav **17/17** +
translate · rls_smoke **13/13** · e2e:full **63/63**. The
`make format-check` failure (**213 files**) was measured as PRE-EXISTING
(line-length 100 confirmed in pyproject) — registered, not swept.

## 1. The audit validation (the P95 register, in code)

**CONFIRMED and fixed this sprint:** A10/H-01 (the gst
calculate/document endpoint silently defaults every rate-less
code-carrying line to 9%; the credit-note cap estimator reads undated
rate rows; no single (code, date) seam — the create-line path was
already effectivity-guarded [a prior sprint's B-3/H-04]), A17 (the
0.0001 tolerance waves real imbalances through while multi-line FX
conversion residues (up to n×0.00005) exceed it at COMMIT; the seeded
CoA already carries **6990 Rounding Difference**), A09 (the membership
mutations received NO actor — an Admin could grant the Owner role),
A13 (membership mutations were logger.info-only, AND the
`audit.append_event` emission whitelist covered only the four banking
tables — the deferred "audit-log INSERT policy" register item,
finally understood and closed), A16 (the PDF's Tax cell renders the
code but never the rate), M-01/L-02/L-05 (the SECRET_KEY insecure
default; testing CORS allow-all; the dev ALLOWED_HOSTS wildcard).
**REFUTED as a defect (registered as a proof):** M-05 —
`core.get_next_document_number` is ALREADY atomic (SELECT … FOR UPDATE
+ the increment in one plpgsql call); the stress test now pins it.

## 2. The remediation (TDD RED-first — 23 RED, then GREEN; 29 new tests across 7 files)

1. **A10/H-01:** `TaxCodeService.resolve_rate(org_id, tax_code_id,
   on_date)` — the dated row is the ONLY rate source (mirrors
   `gst.calculate`'s SQL semantics; fail-closed with a code+date
   error). The gst calculate/document endpoint gains additive
   `issue_date` + per-line `tax_code_id`: server-side resolution, a
   disagreeing client rate → 400 `rate_mismatch`, an out-of-force code
   → 400 `tax_code_not_effective`; code-less lines keep the
   explicit/default-rate contract (the endpoint has zero UI callers).
   The credit-note cap estimator routes through the same seam.
2. **A17 (schema v1.2.7):** `journal.validate_balance` goes EXACT
   (`v_diff <> 0` raises) + `create_entry`'s typed pre-check goes
   exact; the FX conversion residue posts as ONE explicit rounding
   line on **6990 Rounding Difference** (the org's base currency at
   rate 1). The audit's probe-P7 entry (100.0001/100.0000) now
   raises; the 0.0002-residue entry the old trigger REJECTED at
   commit now commits and balances exactly.
3. **A09:** invite/revoke/role-change + the email-invitation grant
   receive the acting member; only an Owner touches the Owner role,
   nobody assigns above their own rank, nobody acts on a member who
   outranks them (400 `role_hierarchy`); the last-Owner guard is
   untouched; the views thread the actor's membership.
4. **A13:** every membership mutation (invite/accept/revoke/
   role-change + the email grant/claim) emits an `AuditEventLog`
   row through the SECURITY DEFINER writer; schema v1.2.7 whitelists
   `core.user_organisation` + `core.email_invitation` (the audited
   rows carry org_id; the revoke emission precedes the delete inside
   the atomic block).
5. **A16:** the PDF's Tax cell renders `SR (9%)` / `ZR (0%)`
   (`InvoiceLine.tax_rate_pct`) + a per-line GST amount column.
6. **M-01/L-02/L-05:** base settings carry NO SECRET_KEY default
   (fail fast; CI already passes it via env); dev/testing set their
   own explicit labelled throwaway keys; testing CORS is an explicit
   localhost origin list; the dev ALLOWED_HOSTS wildcard is gone.
7. **M-05 (the proof):** 8 threads × 25 allocations → 200 unique
   contiguous numbers.

## 3. The gate (POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest | **1496P/0F/0S** (1467 + 29; reproduced ×2) |
| vitest | **845/845 (101 files)** (no frontend bytes moved) |
| tsc / eslint | **0 / 0** |
| ruff | **0 tree-wide** (`ruff check .` — mechanical + scripts gates at 0) |
| mypy ratchet | **597/823 FLAT** (the +4 the new code introduced were fixed in-sprint) |
| mobile-nav | **17/17** + translate re-proven POST-change — the THIRTY-FOURTH consecutive sprint, **no TailwindCSS v4 bug** |
| schema gates | fresh-load proof exit 0 (**31 tables + 1 view, 103 policies**, the exact trigger + the whitelist live); the drift gates green (§13 ladder carries the v1.2.7 rung) |
| corpus-truth | the manifest moved: backend **1467 → 1496**, badge **2375 → 2404**; the six surfaces in the same batch |
| rls_smoke | **13/13 as `ledgersg_app`** |
| e2e:full | **63/63** |
| env sweep | zero drift |
| health check | `--self-test` PASS (the P95 five-service stack unchanged; the v1.2.7 schema flows through the initdb automatically) |
| screenshots | **792-799** pixel-verified (the standing surfaces on the reset canonical substrate) |

## 4. The honest notes

- The credit-note estimator's dated-rate alignment is not
  behaviorally distinguishable in isolation (`add_line`'s own
  effectivity guard masks it) — implemented for truth-alignment;
  no isolation test was written as theater.
- **Schema + code ship together** (v1.2.7's exact trigger needs
  `create_entry`'s rounding line; the whitelist needs the emissions).
- The Docker brief: the P95 least-privilege stack IS the current
  backend container stack (re-audited, self-test PASS); the live
  build-and-boot proof stays registered (no Docker daemon in this
  sandbox — the P93/P94/P95 ceiling).
- **Registered forward:** the P95 register unchanged (A02-GL, A11,
  A14, A15/H-02, A18, A20, H-03-dedupe, M-02/03/04/06/07/08, L-04,
  the SECURITY DEFINER read functions, F-13, the live Docker proof)
  PLUS the `ruff format` sweep (213 files, pre-existing — one
  mechanical batch, its own commit, never mixed with semantic work).
