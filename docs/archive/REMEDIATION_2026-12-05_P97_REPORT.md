# LedgerSG Remediation Report P97: The Egress Seam (the AP-Secret Envelope + the URL Allow-List [A15/H-02]) + the CSV Import Dedupe (H-03's Remainder) + the CSP Enforcing Flip (A20) + the Registered `ruff format` Sweep

**Date:** 2026-12-05 (session 213/214)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-05_P97.md` (validated against the codebase before execution — every finding re-verified in code, TDD RED-first)
**Prior:** the P96 report (`docs/REMEDIATION_2026-12-05_P96_REPORT.md`, executed at `de61067a`, pushed; schema v1.2.7)

## 0. The environment + the baseline

The surviving-environment restart (PG 17, Redis 7.2.5, both dev servers) + `git pull --ff-only` (`cad0cd0a` = the user's `docs/session_213.md` log). **Baseline before any change:** pytest **1496P/0F/0S** · vitest **845/845**.

## 1. The audit validation (the register items, in code)

**CONFIRMED and fixed this sprint:**

- **A15 + report-2's H-02 (the headline).** The per-org
  `OrganisationPeppolSettings` row carries the Access Point API key in
  PLAINTEXT (the schema's own comment: "should be encrypted at
  application level") and the endpoint URL unconstrained — whatever is
  stored is handed to the HTTP client at transmission time. (The API
  write path never touches the key/URL — operator-set fields — so the
  tenant-SSRF framing weakens, but the stored-value classes stand.)
- **H-03 (the dedupe remainder).** `import_csv` deduped on
  (account, date, amount, **description**) — free text that varies
  between exports — and skipped duplicates SILENTLY (no report). The
  audit's identity (reference) and report were both missing.
- **A20.** `CONTENT_SECURITY_POLICY = None  # Disable enforcing mode
  initially` — the enforcing mode was never flipped.
- **The registered `ruff format` sweep.** 220 files pending at
  line-length 100 (measured pre-existing at the P96 audit) — the
  register's own rule: its own commit, never mixed with semantic work.

**REGISTERED forward (validated, deliberately not executed):** the
M-02/M-04 golden-test batch (the natural next sprint), A11 (F5 Boxes
16–21), A14 (account security), A18 (number at approval), M-03
(PDPA), M-06/M-07/M-08, L-04, F-13, the SECURITY DEFINER read
functions, the live Docker build-and-boot proof (no daemon in this
sandbox — the P93/P94/P95 static gates + the health self-test remain
the ceiling).

## 2. The remediation (TDD RED-first — 10 RED, then GREEN)

1. **The `ruff format` sweep (its OWN commit `b0314e10`)** — 220 files,
   `make format-check` **213 → 0**, the full suite re-run green (1496)
   proving neutrality.
2. **The AP-secret envelope (A15/H-02):** `common/ap_crypto.py`
   (`seal`/`unseal`/`is_sealed` — Fernet, `enc:`-prefixed; the legacy
   plaintext passthrough on read; the rotated-key decrypt fails closed
   with a typed error; `seal` refuses to run without
   `AP_ENCRYPTION_KEY`); `OrganisationPeppolSettings.save()` seals
   every write (idempotent on an already-sealed value);
   `get_adapter_for_org` unseals at the egress moment.
   `AP_ENCRYPTION_KEY` is env-driven (`.env.example` documents it; the
   dev/testing profiles set labelled throwaway Fernet keys — the sweep
   gate re-run zero-drift). `cryptography==51.0.1` joins the pins —
   and the no-dead-dependencies gate caught the unmapped pin RED-first
   (the convention map now carries it with the verified reference).
3. **The AP URL allow-list (H-02's egress half):** `AP_URL_ALLOWLIST`
   (default: the two documented Storecove hosts) — the adapter
   construction refuses a stored wrong or hostile URL (fail closed; an
   empty allow-list refuses everything). The wiring test's `.example`
   host moved to the allow-listed host (the living-contract
   convention).
4. **The CSV import dedupe (H-03's remainder):** the row identity is
   `(account, date, amount, reference)` (the description fallback for
   reference-less exports); every skipped duplicate is REPORTED
   (`duplicates[]` in the response envelope, capped at 20 like
   `errors[]`).
5. **The CSP enforcing flip (A20):** the production profile ENFORCES
   the same directive set base ships report-only; dev/testing keep the
   report-only posture; the `prod-csp-smoke.js` gate stands.

## 3. The gate (POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest | **1511P/0F/0S ×2** (1496 + 15) |
| vitest | **845/845 (101 files)** |
| `ruff check .` | **0 tree-wide** |
| lint-mechanical + lint-scripts | **0 / 0** |
| `make format-check` | **0** (213 → 0 — the sweep's own proof) |
| mypy ratchet | **595/823, measured FLAT** (the stash baseline is 595; the +4 the new code introduced — the save-override typing — fixed in-sprint) |
| env sweep | zero drift (the two new keys documented) |
| mobile-nav | **17/17** + translate — the THIRTY-FIFTH consecutive sprint, **no TailwindCSS v4 bug** |
| rls_smoke | **13/13 as `ledgersg_app`** |
| e2e:full | **63/63** |
| corpus-truth | the manifest moved: backend **1496 → 1511**, badge **2404 → 2419**; the six surfaces in the same batch |
| screenshots | **800-807** pixel-verified (the standing surfaces on the reset canonical substrate) |

## 4. The honest notes

- The AP settings' API write path never touches the key/URL — the
  tenant-SSRF framing weakens, but the egress allow-list still closes
  the stored-value class and the envelope closes the at-rest class;
  both shipped (belt-and-braces).
- No schema change this sprint (v1.2.7 carries forward — T2/T3/T4 are
  pure Python + settings).
- The format sweep is behavior-neutral by proof (the full suite re-run
  green on the swept tree), not by assertion.
