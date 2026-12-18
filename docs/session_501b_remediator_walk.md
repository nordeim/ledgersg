# Session 501b — the remediator's walk: P244, the schema-rung ledger wave

The owner's `docs/session_501.md` carries the session-500 transcript;
this file records the session-501 remediator's walk (the P243
validation + the P244 wave).

## The walk

1. **The P243 validation first**: the full bare-pytest recert launched
   against the P243 tree; the run's result (4314 passed / 46 failed at
   the mid-wave state — the P244 rung landed WHILE it ran, so its
   corpus-family failures were superseded by the final run).
2. **The P244 plan** (`docs/REMEDIATION_PLAN_2026-12-18_P244.md`):
   the P243 register's two self-contained rows — the
   `schema_rung_history` migration ledger (reports _18_1#LSG16-M08
   arm 2 / _18_5#LSG18-M09 arm 2) + the F7 correction boundary batch
   (_18_1#LSG16-M07's F7 arm). The other four REGISTERED rows are
   full product waves (H03, the cash/GL linkage, the web UI trio, the
   logout scoping) — they stay REGISTERED.
3. **TDD RED**: `tests/security/test_schema_rung_history_p244.py` —
   10 rows (a1-a7 the ledger family + f1-f3 the F7 boundary); 9
   failed at RED (the honest control passed).
4. **The v1.2.83 rung**: the table + the §17b global-table shape
   (GRANT SELECT + the explicit REVOKE of the writes + ENABLE RLS +
   the ONE policy) + the fresh-boot FRESH-BOOT seed + the
   DROP-IF-EXISTS policy guard + the header/END banner bumps.
5. **The E111 boot check** (config/settings/base.py): the ledger's
   MAX(version) vs the schema file's header — WARNING on drift,
   fail-open Info when the table is absent (the pre-rung volume).
6. **The F7 gate**: `amend_return` gains the five-year window
   (F7_CORRECTION_WINDOW_YEARS=5, the typed
   f7_correction_window_expired).
7. **The apply family**: `scripts/apply_p244_rung.py` (env-
   parameterized, the §P244 block extraction) +
   `scripts/_stamp_schema_rung.py` (the shared stamp writer — the
   live file SHA-256 + the provenance, UPSERT-shaped).
8. **GREEN**: all 10 rows green after the fixture lessons (the
   psycopg `%%` escapes, the census's scratch-load shape, the common
   ValidationError class, the conftest fixtures for the F7 rows).
9. **The corpus**: the repin (43 pins v1.2.82 → v1.2.83) + the census
   in-steps (p110/p228/p242: 46/151) + the counts (backend 4370 ·
   web 1318 · badge 5774) + the 12 corpus-gate modules green.
10. **The doc ring**: CHANGELOG 3.99.77, the API guide 3.99.49 (the
    two consumer-visible changes), the version cells (3.99.77), the
    dev-sandbox SKILL's session-501 walk, DEPLOYMENT §13's ledger
    note, the poster's figures/tiles/fallbacks, the z-refresh
    summary's P244 entry, the Docker health contract's two new
    probes (the ledger table + the seeded row).
11. **The deliverables**: six screenshots (2877-2882, all verified
    non-blank — the mobile-nav surface among them), the .env.example
    zero-drift sweep.

## The next session's first items

- The final full-suite pytest certification at the clean P244 tree
  (the P243 recert ran at the mid-wave state; the final run closes
  the loop — every module and gate verified green individually).
- The e2e:full 44th mobile-nav proof (in flight at this writing).
- The docker/ z-mirror's in-container verification (the counts read
  4370/1318/86; a mirror rebuild re-proves them).
- The four REGISTERED rows (the product waves).
