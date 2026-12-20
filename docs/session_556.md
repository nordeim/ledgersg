# Session 556 — P275: the two-way reconciliation model's BUILD side (2026-12-20)

## The inputs and the scoping pass

The owner's brief centred on the last session's completion (session_554/555 — the P274 convergence wave, all eight independent audit reports remediated and pushed at `03c0aa8c..183ecf94`). The re-audit pass against the P274 tree verified every report-named OPEN residual is remediated at source (the OS/OP 500, the SGT civil-date deadline, the refund sign, the measured journal, the MFA fail-closed, the dashboard base-currency/schema, the AP fields, the attribution freeze) — no new findings beyond the register. The dev/demo-posture family stays IGNORED per the standing instruction (the z_sandbox dev env unchanged); the z-mirror rebuild stays the owner's (no feedback received); Django 6.1 stays skipped (django-celery-beat 2.9.0 pins `Django<6.1`).

The wave's scope came from the P274 plan's REGISTERED items (each re-validated): the two-way model's BUILD-side decisions — the register's own language across three waves — became actionable code work per the owner's mandate ("establish baseline for the registered items in the next remediation wave"). The plan: `docs/REMEDIATION_PLAN_2026-12-20_P275.md` (Waves A–E, the open decisions resolved in §3).

## The waves (TDD, RED-first; 19 new rows across 3 modules)

- **Wave A — the persisted content identity (schema rung v1.2.91):** the coverage row gains `content_checksum` (a stable 16-hex truncated SHA-256 over the P270 comparison basis — the canonical field order is the contract) + `build_version` (the schema version at materialisation). BOTH writers stamp them; the staleness read gains the checksum fast path (semantics UNCHANGED — the field comparison stays the authority). The census HOLDS 48/157.
- **Wave B — the batch-upsert build:** the per-document `update_or_create` loop becomes one bulk INSERT + one bulk UPDATE + ZERO writes for unchanged rows (the checksum skip). The write shape is CONSTANT in the document count (pinned: a 12-document steady-state rebuild writes nothing; one change + one new issues at most 3 statements).
- **Wave C — the resolved deletion policy:** a stale source-linked row (its source voided/basis-moved/deleted) is the build's own materialisation gone stale — the next build DELETES it. The trigger's DELETE arm narrows to MANUAL rows (the pre-v1.2.91 trigger guarded ALL deletes — a real constraint the RED rows exposed); the P268 between-builds disclosure role holds.
- **Wave D — the manual-evidence UPGRADE seam:** a DECLARED row gains its IRAS submission evidence exactly ONCE — `submit_manual_evidence` (the typed refusal family mirroring `declare_document`) + `POST /peppol/invoice-now-coverage/evidence/` (POST-only, CanFileGST) + the v1.2.91 trigger carve-out (evidence_ref/submitted_at fill from NULL, every other column frozen).
- **Wave E — the F7 display honesty:** the deadlines read carries the additive `f7_window_closed` (computed from the same `_f7_correction_window_close` helper the file/amend/request seams enforce) — R8 §5.1's named residual closed.

## The finds along the way

- The base ALTER block's first write was malformed (a bare ADD COLUMN after the is_manual statement's semicolon — the fresh-load scratch test caught it: `syntax error at or near "ADD"`); fixed to a proper second ALTER.
- The P274 session's `check_docker_health.py` probes NEVER landed (the batch's first anchor failed and only the service-script bump went through) — discovered this session; the v1.2.91 stamp probe + the P274 attribution-freeze probe + the P275 content-identity probe now all ride the health check (closing the P274 gap honestly).
- The trigger's DELETE arm guarded ALL rows (not only manual) — the append-only doctrine's own text was narrower than its implementation; v1.2.91 aligns them.

## The gates

pytest 4702 (4683 + 19; 0 failed 0 skipped — the first full run read 4693/9-failed where all 9 were the corpus-re-pin stragglers, each fixed and re-verified green: the mfa_rls assertIn pin, the DEPLOYMENT §13 ladder's missing v1.2.90 + v1.2.91 rows, the quantize gate's explicit-rounding demand + the 86→88 population re-pin, the README's **4683 tests passing** form, the root P274_status_summary.md artefact [git-mv'd to docs/archive/], and the ladder census's unlisted guard re-application) · vitest holds 1366 (165 files; the evidence endpoint's web affordance is REGISTERED for the next wave — the API guide documents the seam) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds the 3428 pin · schema v1.2.91 · census 48/157 (verified on a fresh scratch load). **The e2e:full canonical run: 86/86 passed (6.8m) — the 40th consecutive mobile-nav no-Tailwind-v4-bug proof.** The .env.example parity verified (48/48 backend keys). The screenshot set: docs/screenshots/p275-{login,dashboard,mobile-dashboard,mobile-nav-open}.png.

## The corpus re-pin

The manifest (backend 4702 · badge 6154 · the P275 note · session_556) · CHANGELOG 3.100.8 · AGENTS 3.100.8 + the count rows + Total Passing 6,154 · CLAUDE 2.182.0 · README badge + standing-gate + Database row (v1.2.91) · TESTING.md · the backend README + BACKEND_STATUS · the PAD · the poster (13 surfaces) · both sandbox SKILLs · the hostinger SKILL · the docker runner's expect-lines (4702/1366/86) + the z-summary's P275 upstream row + session pointer · DEPLOYMENT's counts + versions · the API guide's P275 Addendum · the backend Docker service script 2.35.0 + the health check's corrected probe family.
