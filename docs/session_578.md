# Session 578 — P286: the ratchet's own teeth — the self-audit wave + the registered rung family (v1.2.98)

> The plan: `docs/REMEDIATION_PLAN_2026-12-22_P286.md`. The inputs: the
> owner's standing mandate — a rigorous code audit of the P284/P285
> waves themselves to establish the baseline for the registered items —
> plus the residual register from the six 2026-12-21 audit reports.
> Every row re-validated at HEAD `4eb33762` before planning. (The
> P285 wave's continuation narrative — the tail of session 576 after
> its context reset — is `docs/session_577.md`, the owner's upload.)

## The self-audit's finds (the P285 wave's own seams)

1. **HIGH — the C3 demotion loop's GUC clobber** (organisation_service):
   the loop set `app.current_org_id` to each PRIOR org and never
   restored it; everything after `_assign_owner_role` in
   `create_organisation`'s atomic ran under the WRONG org's RLS
   context — the serving role's second-org creation was refused by
   `rls_insert_tax_code` and rolled back. The pytest lane's superuser
   connection made RLS inert (the structural blind spot).
2. **MEDIUM — the replay revocation coupled to audit-writer
   availability** (auth_service): the emit sat inside the sweep's
   atomic and re-raises — an outage rolled back the fence row + sweep
   and escaped as a 500.
3. **MEDIUM — the dead fresh-boot detector** (_stamp_schema_rung):
   psql at default VERBOSITY prints no SQLSTATE; the `"42P01"` match
   could never fire (live-verified against the local server).
4. **MEDIUM — apply_p285's stamp contract**: any non-zero exit was
   fatal, including the documented exit-3 already-ahead no-op.

## The waves (all TDD: RED observed, then GREEN)

- **Wave A** — the reorder (demote-then-create) + the GUC restore +
  the app-role second-org lane; `set-default-org` refuses inactive
  targets typed and the flip LANDS under the serving role (the
  org-scoped UPDATE policies silently no-op'd both directions on the
  non-org-scoped route).
- **Wave B** — the emit moves to its own atomic AFTER the sweep; the
  outage is CRITICAL-logged, never a 500, never a rollback of the
  fence. The test rides the p103 logger-orphan idiom (the module's
  own logger — the mid-suite `disable_existing_loggers` orphaning was
  the in-family failure b1 needed two bisections to isolate).
- **Wave C** — the detector runs `-v VERBOSITY=verbose` + the
  namespace probe (a genuine fresh boot BOOTSTRAPS the ledger and
  stamps; a damaged held volume refuses); the exit-3 branch; the p253
  shared-stamper provenance (the behavioral test stamps a held volume
  at v1.2.86).
- **Wave D** — the rung v1.2.98 (`scripts/apply_p286_rung.py`): the
  six auth-table REVOKEs, the one-default partial unique index (with
  the all-but-newest adjudication for legacy rows), journal.entry's
  org FK CASCADE → RESTRICT (the NOT VALID fallback for the test DB's
  orphaned rows — never deleted to make a constraint land). Applied to
  both live DBs; the fresh load verified end-to-end (48/158, v1.2.98,
  zero orphan grants). The two auth-group orphan grants found at the
  rung's postcondition were the §15c deliberate framework grants —
  the probe narrowed to the census convention's exclusions.
- **Wave E** — `unfiled_gst_liability` on the dashboard (backend +
  the amber card line, parsed from the raw 4dp value — the P11/M-7
  NaN lesson); the coverage dialog's late/timing disclosure line; the
  settlement refusal's File F5 link.
- **Wave F** — the strict coverage POST boundaries (three serializers:
  declare / evidence / supersede) — unknown keys and non-scalars
  refuse typed; the service keeps every domain rule.
- **Wave G** — the z-sandbox SKILL census gate (42/141 → the measured
  48/158), the PAD's 48-domain-objects row (per-schema counts), and
  `docs/AUDIT_INDEX.md` — the 66-report register
  (`scripts/build_audit_index.py`).

## The gates (measured, all green)

- **pytest 4875/4875** (4850 + 25; the canonical bare-`pytest` scope —
  the `tests/`-only invocation misses the app-level trees, 393 rows).
  The 46 in-suite failures triaged: 45 version/corpus re-pins (the
  P286 sweep: 35 files re-pinned via the line-scoped script + the
  README/PAD/AGENTS/poster/hostinger/DEPLOYMENT surfaces) + the b1
  logger-orphan + the p112 freeze bump (64 → 65, the documented B1
  catch).
- **vitest 1388/1388** (169 files; 1384 + 4). The full-suite silent
  death (three runs, ~28-37 files in) is a memory-contention class —
  the serialized chunked runs (banking alone 157; A 581; B 299;
  C1 149; C2 127) all exit 0; the counts are the per-file sums.
- **tsc 0 · eslint 0 · ruff 0 · mypy 0/0 product + 3428/3428 tests**
  (the +1 catch: the `list[tuple]` annotation needed `Any`).
- **schema v1.2.98 both DBs · census 48/158 (holds)**.
- **e2e 86/86** (the standing post-change full run — the detached
  setsid invocation; the earlier nohup runs died with the shell).
- **The 51st consecutive mobile-nav no-Tailwind-v4-bug proof** — the
  live drawer probe at 375×812: `transitionProperty: "transform,
  translate, visibility"` (the exact contract), 8 links rendered in
  the open drawer; the 5-shot p286 screenshot set PIL-verified
  (login, dashboard, reports, mobile-dashboard, mobile-nav-open) +
  the 8 standing canonical surfaces (3720-3727, session 577).

## The corpus re-pin

The manifest (4875/1388/86, badge 6349, P286, session_578) + README
(badge, standing gate, backend/frontend rows, the test-running
sections) + AGENTS/CLAUDE/PAD status lines, test tables, relations
rows + the poster (8 surfaces) + both docker lines (the runner's
census gate 48/158 — stale since P285 — and the expect-lines; the
docker README totals; the z-summary's P286 upstream row + session
pointer) + both SKILLs (the setup SKILL header; the z-sandbox SKILL's
target sentence) + the hostinger skill figures + DEPLOYMENT (the §9
row, the rung ladder, the expected-output lines) + the API guide's
P286 addendum + CHANGELOG 3.108.0 + this session log + the worklog.

## The register after P286

The archive-purge transactional boundary (R2-DB-03/R6-M06) is P287's
first candidate (the staged-export + resumable-manifest design needs
its own rehearsal infrastructure). The populated-volume rehearsal
rides the owner's z-mirror. The tax-owner ruling family, FIN-01
netting, OPS-01 pagination, the bounded-batch row, the BCRS component
disclosure stay REGISTERED. The dev-mirror posture family stays
ignored-by-design.
