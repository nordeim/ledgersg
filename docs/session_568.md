# Session 568 — P281: the component composition + the review row's web rendering (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_566/567 (the P280 wave at 3919eb0a + the owner's session_567 re-upload). The environment survived intact (PG v1.2.94, Redis, venv). The re-audit found no new audit-report findings beyond the register — but the standing instruction's own pass (the P279/P280 diff surfaces) found a REAL read-side gap: P280 grew the position's vocabulary (REVIEW_REQUIRED + the review_required counter) but the web's coverage dialog was never taught it (no style mapping — the blank badge; no counter — the P271 every-member doctrine broken; no composition surface). The wave took R2's LSG26-M03 FIRST fix shape (the component-level amounts preservation — the register's deeper rung) as the headline + the web rendering as Wave B. The plan: `docs/REMEDIATION_PLAN_2026-12-20_P281.md`. The GitHub metadata rows were re-validated as the branch-protection ask (R2's LSG26-M07 / R5's repeat) — an owner's repo-settings action, kept REGISTERED.

## The waves (TDD; 8 backend rows + 4 web rows + a schema rung)

- **Wave A — the component composition (rung v1.2.94 → v1.2.95):** the eight per-family columns component_{sr,zr,es,os}_{net,gst} NUMERIC(19,4) NULL; the unified identity scan (_component_amounts derives the per-family sums AND _supply_type becomes its set-logic consumer — one scan, both consumers); the build's desired/diff/bulk machinery writes them; the position's rows expose the components list.
- **Wave B — the review row's web rendering:** the REVIEW badge, the REVIEW_REQUIRED violet tier, the composition disclosure on review rows, the CoveragePosition type grown (+ the defensive optional).

## The finds along the way

- **The P280 latent find:** the P280 model field-widen hit document_type instead of supply_type (the first max_length=16 in the file) — Django's bulk_update truncates at the model's max_length (the create path does not), so the a8 rebuild's MIXED row stored as the 16-char MIXED_REVIEW_REQ and the six-value CHECK refused it. supply_type now max_length=24, document_type reverted to 16, the SUPPLY_TYPES choices grown with the markers.
- **The r3 mystery:** the full run failed test_r3_build_is_idempotent (assert 3 == 1) while every pairwise probe passed — the cause was MY OWN manual probe: two direct-DB probe rows + a return committed outside any transaction (the probe script aborted on the CHECK violation before its cleanup), which the unfiltered r3 count saw; the run's own later tests cascaded them away. Cleaned + the clean final run confirmed 4766/4766. The standing lesson re-learned: never leave a manual probe without a finally-cleanup.
- The schema file's supply_type column has no trailing comma (the CHECK rides the next line — my first anchor missed); the eight columns join between them.
- The ruff TC001 (the TYPE_CHECKING block for the fixture annotations) + the apply-stamp's hash must re-stamp AFTER the schema file edit (the stamp predates the edit otherwise).

## The gates

pytest **4766** (4758 + 8; 0 failed 0 skipped) · vitest **1381** (1377 + 4; 168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.95** · census holds **48/157** · the numeric-column census **65 → 73** · **e2e:full 86/86 (6.4m — the 46th consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6233**.

## The corpus re-pin

The manifest (backend 4766 · web 1381 · badge 6233 · the P281 note · session_568) · CHANGELOG 3.103.0 · AGENTS 3.103.0 + the count rows + Total Passing 6,233 · CLAUDE 2.188.0 · README badge + standing-gate + database row + the vitest rows + the expected-output comment + the full 1377→1381 sweep · TESTING.md · the backend README (schema row v1.2.95 + the numeric census 73) + BACKEND_STATUS · the PAD · the poster (13 surfaces) · both sandbox SKILLs + the hostinger SKILL + the docker runner's expect-lines (4766/1381/86) + the z-summary's P281 upstream row + session pointer · DEPLOYMENT's ladder v1.2.95 row · the API guide's P281 Addendum (the components member) · 5 screenshots.
