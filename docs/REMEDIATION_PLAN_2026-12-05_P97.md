# LedgerSG Remediation Plan P97 — The Egress Seam (the AP-Secret Envelope + the URL Allow-List [A15/H-02]) + the CSV Import Dedupe (H-03's Remainder) + the CSP Enforcement Flip (A20) + the Registered `ruff format` Sweep

**Date:** 2026-12-05 (session 213/214)
**Inputs:** the two independent audit reports (`..._1.md` A15/A20/H-03-remainder, `..._2.md` H-02/H-03) + the P96 report's forward register (§4)
**Prior:** P96 (`de61067a`, pushed; the historical-rate truth + the exact balance + the privilege seam, schema v1.2.7)
**Doctrine:** every finding re-verified in code BEFORE this plan was written; every fix lands RED-first; the SQL-First architecture (schema v1.2.7 carries forward — no schema change this sprint unless T2's audit surprises); `skills/` excluded from every gate.

## 0. The environment + the baseline (re-verified this session)

The surviving-environment restart (PG 17 via the idempotent
`docs/setup_pg_z.sh`, Redis 7.2.5 daemonized, both dev servers via
`scripts/daemonize.py`) + `git pull --ff-only` (`cad0cd0a` = the user's
`docs/session_213.md` log — the only intervening remote change).
**Baseline BEFORE any change:** pytest **1496P/0F/0S** · vitest
**845/845** (reproducing; the P96 state) · the fast gates re-run
POST-change below.

## 1. The audit validation (every register item, in code, TODAY)

- **A15/H-02 — CONFIRMED (the headline).** The AP settings are
  PER-ORG tenant fields: `OrganisationPeppolSettings.access_point_api_url`
  (URLField) + `access_point_api_key` (plaintext CharField, the schema's
  own comment: "should be encrypted at application level"). The
  settings are writable by a `can_manage_org` member (the tenant-driven
  SSRF surface — an org member can point the backend at ANY URL, and
  `_get_adapter` (transmission_service.py:390-402) hands the org's
  plaintext key to it); the key sits in the DB in cleartext and is read
  plaintext at transmission time. Verified in code.
- **H-03 (the dedupe remainder) — CONFIRMED.** `import_csv`
  (reconciliation_service.py:108) has the 5 MB cap + the 10,000-row
  ceiling (P19/X-M2) but NO dedupe: re-importing the same file
  duplicates every transaction row. Verified in code.
- **A20 — CONFIRMED.** `CONTENT_SECURITY_POLICY = None  # Disable
  enforcing mode initially` + the report-only dict (base.py:400+) —
  the enforcing mode was never flipped.
- **M-05's successors (M-02/M-04) — REGISTERED** (the golden-test
  batch; no production change, but they deserve their own sprint).
- **The `ruff format` sweep — REGISTERED as its own mechanical batch**
  (213 files, pre-existing; "its own commit, never mixed with semantic
  work" — the P96 report's own rule).

## 2. The plan (TDD, RED-first)

### T1 — the `ruff format` sweep (FIRST, its own commit)

`ruff format .` over the whole tree (line-length 100, the pyproject
config) + the full gate re-run (pytest/vitest/tsc/eslint/ruff/mypy
ratchet — the sweep must be behavior-neutral: `-0-` diffs in the
compiled sense, no import moves, no string changes — ruff format only
touches whitespace/line-wrapping). `make format-check` goes green
(213 → 0). **This lands as its OWN commit before any semantic work.**

### T2 — A15/H-02: the egress seam (the URL allow-list + the key envelope)

- **The allow-list (the SSRF closer):** a settings-driven
  `AP_URL_ALLOWLIST` (default: `api.storecove.com` +
  `api-sandbox.storecove.com` — the documented hosts). The settings
  WRITE path validates the URL's host against the list (400
  `ap_url_not_allowed`, fail closed); `_get_adapter` re-validates at
  construction (belt-and-braces — the stored value is also checked at
  the egress moment). Env-driven override for private deployments.
- **The envelope (the at-rest key):** `cryptography` joins the pins
  (Fernet); a `common/ap_crypto.py` envelope helper
  (`seal`/`unseal` with the `enc:` prefix + a legacy-plaintext
  passthrough — existing rows keep transmitting, re-sealed on their
  next write); the key from `AP_ENCRYPTION_KEY` (a settings knob +
  `.env.example` entry; the sweep gate stays zero-drift). The settings
  write path SEALs the key; `_get_adapter` UNSEALS at the egress
  moment. The API never returns the key (existing masking, re-verified).
- **RED tests (`tests/peppol/test_ap_egress_seam_p97.py`):** a write
  with a non-allow-listed host → 400 (the write path) + the adapter
  factory refuses the stored non-allow-listed URL; a written key is
  stored `enc:`-prefixed (NOT the plaintext); the adapter receives the
  UNSEALED key; a legacy plaintext row still constructs (the
  passthrough); a missing/invalid AP_ENCRYPTION_KEY fails closed at
  seal time with a typed error.

### T3 — H-03 (the remainder): the import dedupe

- `import_csv` gains the row identity: `(bank_account, date, amount,
  reference)` — a digest per row; rows whose identity already exists
  for the account are SKIPPED and reported (`duplicates_skipped` +
  the first N duplicate rows in the response envelope); the happy
  path is unchanged (the audit's fix: "Skip and report duplicates,
  never a partial silent import").
- **RED tests (`tests/banking/test_import_dedupe_p97.py`):** importing
  the same file twice → the second run creates ZERO new rows and
  reports every one as a duplicate; distinct rows import; the
  reference field distinguishes otherwise-identical rows (no
  over-deduping); the cap + ceiling behaviors unchanged.

### T4 — A20: the CSP enforcing flip

- `CONTENT_SECURITY_POLICY` = the report-only dict's policy (the same
  directives, now ENFORCED) in the production profile; dev/testing keep
  the report-only posture (the tooling surface). The
  `prod-csp-smoke.js` gate re-run green.
- **RED tests (`tests/security/test_csp_enforced_p97.py`):** the
  production profile's `CONTENT_SECURITY_POLICY is not None` and the
  `CONTENT_SECURITY_POLICY_REPORT_ONLY` flip is documented; the base
  dict's directives carry the pinned script-src/style-src posture.

### Registered forward (unchanged + this sprint's additions)

M-02/M-04 (the golden-test batch — the next sprint's natural scope),
A11 (F5 Boxes 16–21), A14 (account security), A18 (number at approval),
M-03 (PDPA), M-06/M-07/M-08, L-04, F-13, the SECURITY DEFINER read
functions, the live Docker build-and-boot proof (no daemon here).

## 3. The verification gate (POST-change, the full table)

pytest (full suite, ×2) · vitest 845 · tsc/eslint 0 ·
ruff-mechanical + lint-scripts 0 · **`make format-check` 0 (the
sweep's own proof)** · mypy ratchet (the shrink-only pin) · env sweep
zero-drift (with the new AP keys) · mobile-nav 17/17 + translate ·
rls_smoke 13/13 · e2e:full 63/63 · `prod-csp-smoke.js` green · the
corpus manifest move · screenshots (the next session block,
pixel-verified).

## 4. The standing briefs

Docker: the P95 least-privilege stack stands (self-test re-run);
schema v1.2.7 carries forward (T2/T3/T4 touch no DDL). Docs: the P97
report + session_214 + worklog + the API guide addendum (the
settings-write 400 + the envelope) + the AGENTS/CLAUDE/README/PAD/
posters batch. `.env.example`: the new keys join (the sweep gate).
