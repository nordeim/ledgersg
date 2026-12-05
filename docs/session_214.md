# Session 214 — P97: The Egress Seam + the Registered Format Sweep

**Date:** 2026-12-05 · **Plan:** `docs/REMEDIATION_PLAN_2026-12-05_P97.md` · **Prior:** P96 (`de61067a`, pushed)

## The environment

The surviving-environment restart (PG 17 via the idempotent setup script, Redis 7.2.5 daemonized, both dev servers via `scripts/daemonize.py`) + `git pull --ff-only` (`cad0cd0a` = the user's `docs/session_213.md` log — the only intervening remote change). **Baseline before any change:** pytest **1467+29=1496P/0F/0S** · vitest **845/845** (reproduced).

## The remediation (TDD RED-first — 10 RED, then GREEN; 15 new tests across 3 files)

1. **The registered `ruff format` sweep (T1, its OWN commit `b0314e10`)** — 220 files at line-length 100, `make format-check` **213 → 0**, the full suite re-run green (1496) proving neutrality. Never mixed with the semantic work (the P96 register's own rule).
2. **The AP-secret envelope (A15/H-02, T2)** — `access_point_api_key` is SEALED at every write (`common/ap_crypto.py`: Fernet, `enc:`-prefixed, idempotent re-save, the legacy plaintext passthrough on read, the rotated-key decrypt fails closed with a typed error) and UNSEALED at the egress moment (`get_adapter_for_org`); the schema's own "should be encrypted at application level" comment finally honored. `AP_ENCRYPTION_KEY` (env-driven; the dev/testing profiles set labelled throwaway Fernet keys) + `cryptography==51.0.1` joins the pins (mapped in the no-dead-dependencies convention — the gate caught the unmapped pin RED-first in the suite run).
3. **The AP URL allow-list (H-02's egress half, T2)** — `AP_URL_ALLOWLIST` (default: the two documented Storecove hosts): a stored wrong or hostile URL is refused at the adapter construction, fail closed (an empty allow-list refuses everything). The wiring test's `.example` host moved to the allow-listed host (the living-contract convention).
4. **The CSV import dedupe (H-03's remainder, T3)** — the row identity is `(account, date, amount, reference)` with the description fallback for reference-less exports; every skipped duplicate is REPORTED (`duplicates[]` in the response envelope, capped at 20 like `errors[]`) — never silently absorbed. The pre-P97 description key wrongly skipped same-day same-amount rows with DISTINCT references and wrongly imported re-exports with edited narratives.
5. **The CSP enforcing flip (A20, T4)** — the production profile ENFORCES the same directive set base ships report-only (`CONTENT_SECURITY_POLICY = CONTENT_SECURITY_POLICY_REPORT_ONLY`); dev/testing keep the report-only posture.

## The gate (POST-change, all green)

pytest **1511P/0F/0S ×2** (1496 + 15) · vitest **845/845** · `ruff check .` **0 tree-wide** · lint-mechanical + lint-scripts 0 · **`make format-check` 0** · mypy ratchet **595/823** (measured flat: the stash baseline is 595 — the save-override typing fixes brought the +4 down to 0) · env sweep **zero drift** (the two new keys documented) · mobile-nav **17/17** + translate (the THIRTY-FIFTH consecutive sprint, no TailwindCSS v4 bug) · rls_smoke **13/13 as `ledgersg_app`** · e2e:full **63/63** · the corpus manifest **1496 → 1511, badge 2404 → 2419** (the six surfaces in the same batch) · screenshots **800-807** pixel-verified on the reset canonical substrate.

## The honest notes

- The AP settings' API write path never touches the key/URL (operator-set fields only) — the tenant-SSRF framing weakens, but the egress allow-list still closes the stored-URL class (a wrong or hostile stored value is refused at the egress moment), and the envelope closes the at-rest class. Both shipped.
- The dead-dependencies gate caught the unmapped `cryptography` pin RED-first (the suite run) — the convention map now carries it with the verified reference.
- No schema change this sprint (v1.2.7 carries forward; T2/T3/T4 are pure Python + settings).
- **Registered forward:** the M-02/M-04 golden-test batch (the next sprint's natural scope), A11 (F5 Boxes 16–21), A14 (account security), A18 (number at approval), M-03 (PDPA), M-06/M-07/M-08, L-04, F-13, the SECURITY DEFINER read functions, the live Docker build-and-boot proof (no daemon in this sandbox).
