# REMEDIATION PLAN — 2026-12-18, P244: the schema-rung ledger wave (the migration ledger rung + the F7 boundary batch — the P243 register's two self-contained rows executed TDD-first)

**The state at the start of this wave:** P243's certification stands at
pytest 4360 · vitest 1318 (161 files) · e2e 86 · badge 5764 · schema
v1.2.82 · census 45/150 · mypy 0/0 + 3432/3432 · ruff bare 0 · the
corpus gates green. The P243 register's REMAINING rows are the input
queue; this wave executes the two self-contained ones (the other four
are full product waves — see the register at the tail).

## The scope decision (ADR-P244-0)

The P243 register carries six rows. Two are executable in one honest
TDD wave without a product decision the owner has not yet made:

1. **The `schema_rung_history` migration ledger** (reports
   _18_1#LSG16-M08 arm 2, _18_3#M08, _18_5#LSG18-M09 arm 2): a NEW
   `core.schema_rung_history` table (the census MOVES 45/150 → 46/151
   — the register's fourth object move), the fresh-boot seed, the
   apply-time stamp family, the boot/health drift check, and the
   corpus re-pin family that rides every rung. The env-parameterized
   apply-runner landed at P243; THIS wave lands the durable ledger it
   lacked.
2. **The five-year F7 correction boundary batch** (_18_1#LSG16-M07's
   F7 arm): the test-only addition for the rerun matrix — the
   five-year correction window boundary the F7 service carries in
   source but the suite never pinned.

The remaining four REGISTERED rows (the InvoiceNow purchases/non-Peppol
C5 coverage wave [H03], the settlement cash/GL linkage, the web UI
surfaces for the settlement/UEN/break-glass trio, the logout
access-token scoping design) each need their own wave or an owner
decision — they stay REGISTERED (see the tail register).

## THE SCHEMA RUNG: v1.2.82 → v1.2.83 (the census MOVES 45/150 → 46/151)

### The object (§P244)

```sql
CREATE TABLE IF NOT EXISTS core.schema_rung_history (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    version      VARCHAR(20)  NOT NULL,
    applied_at   TIMESTAMPTZ  NOT NULL DEFAULT now(),
    checksum     VARCHAR(64)  NOT NULL,
    applied_by   VARCHAR(100) NOT NULL DEFAULT 'fresh-boot',
    CONSTRAINT uq_schema_rung_version UNIQUE (version)
);
-- the version column is UNIQUE (not the PK): one row per rung, the
-- identity PK keeps the arrival ORDER queryable (id ASC = the apply
-- order — the held-volume upgrade proof's own evidence trail).
```

The columns carry the audit reports' own contract (LSG16-M08's
recommended shape): `version` + `applied_at` + `checksum` + the
`applied_by` provenance label (`fresh-boot` for a plain schema load,
`apply_pNNN_rung` for the upgrade path, `manual` for a host-side psql
walk — the label never gates anything, it is evidence only).

### The policies (the census +1)

ONE §17b policy — `core` schema's convention for a GLOBAL (non-org)
metadata table:

- `schema_rung_history_select`: the app role may READ the ledger (the
  health detail surface self-reports the rung); NO INSERT / UPDATE /
  DELETE grants for the app role — the ledger is written ONLY by the
  superuser apply path (the P197 email-outbox's own doctrine: the
  append-only evidence the runtime role can witness but never forge).

### The seed (the fresh-boot arm)

The §P244 block ends with the seed INSERT — `INSERT ... ON CONFLICT
(version) DO NOTHING` carrying the file's OWN header version + the
file's own SHA-256 (computed at load time by the block's DO block —
`pg_read_file` is superuser-only and the schema load IS superuser, so
the seed carries a NULL placeholder checksum that the apply script
family overwrites... NO — honest: the seed's checksum is the constant
`'(seeded at fresh boot — the apply-family stamps the live hash)'`
sentinel only when pg_read_file is unavailable; the standard seed
path uses the SHA-256 of the file the loader read, provided by the
apply_p244_rung.py / the 02-test-db.sh path as a literal). DECISION
(ADR-P244-1): the seed's checksum column carries the literal SHA-256
computed and injected by the apply script family (the schema file
itself cannot hash itself in static SQL without pg_read_file coupling
to a host path); the fresh-boot row lands with the sentinel checksum
`'FRESH-BOOT'` and the boot check accepts BOTH the live-hash form and
the sentinel (the sentinel row proves the rung landed; the hash row
proves the apply path ran — the distinction is evidence, never a
gate).

### The boot check (E111 — the rung-drift gate)

A new registered Django check (`config/settings/base.py`, the E110
window-bounds precedent):

- **E111 `ledgersg.schema_rung_drift`**: at boot, read the ledger's
  `MAX(version)` (version-string sort) and compare against the schema
  file's header version. A live DB whose ledger trails the file (the
  held-volume posture: the file moved, the volume did not) answers a
  WARNING-level check naming the apply script to run. The check is
  read-only, fail-open at the check layer (a missing table answers a
  HINT, never a crash — the fresh-boot's own first boot runs BEFORE
  the ledger exists in the scratch-DB path).

### The apply-time stamp family

`scripts/apply_p244_rung.py` (the P243 env-parameterized precedent)
applies the rung to both live DBs AND stamps the ledger row with the
live schema-file SHA-256 + the `applied_by='apply_p244_rung'` label.
The stamp helper is `scripts/_stamp_schema_rung.py` (shared: any
future apply_pNNN script imports it — the family's single writer).

### The corpus re-pin family (the convention this wave rides)

- The schema header v1.2.82 → v1.2.83 (top banner + END banner).
- The census pins 45/150 → 46/151 (the p228 ladder gate + the p242
  module's census row + the Docker health contract's census probe +
  the p110 gate's own load proof).
- The tests-tree version pins re-pin in-step (the
  `scripts/p244_repin_corpus.py` walk, the P243 precedent).
- The counts bump rides the manifest at the wave's close (the
  `scripts/bump_status_corpus_p244.py` walk).

## THE TDD MODULE (RED first — `tests/security/test_schema_rung_history_p244.py`)

- **a1**: the table's shape (the five columns, the UNIQUE version, the
  identity PK — information_schema probes).
- **a2**: the fresh-boot seed (a scratch DB + the plain file load →
  the v1.2.83 row exists, `applied_by='fresh-boot'`).
- **a3**: the apply-path stamp (the apply script's stamp overwrites
  the sentinel with the live SHA-256 — the row's checksum equals the
  file's hash, `applied_by='apply_p244_rung'`).
- **a4**: the app role is SELECT-only (INSERT/UPDATE/DELETE refusals —
  the `has_table_privilege` battery, the P229 precedent).
- **a5**: the §17b policy exists and is the sole policy on the table
  (the census +1).
- **a6**: the E111 boot check — the aligned tree answers no E111; a
  trailed ledger (the held-volume simulation: an INSERT of an older
  version row + the newer file) answers E111 naming the rung.
- **a7**: the census row (46/151 on BOTH live DBs — the p228 ladder
  gate's own family).
- **f1–f3** (the F7 boundary batch): the five-year correction
  boundary — an F7 filed inside the window accepts the correction
  flow; the boundary+1 day refuses with the typed
  `f7_correction_window_expired`; the control (the boundary-day
  acceptance).

## The F7 boundary batch (the design source)

`_18_1#LSG16-M07`'s F7 arm: the service carries the five-year
correction boundary in source; the suite never pinned it. The
boundary is the IRAS five-year correction window for GST returns
(the F7 service's own `CORRECTION_WINDOW_YEARS = 5`): a return older
than five filed years answers the typed refusal. The three rows pin
the accept/refuse boundary + the control (TDD: the refusal is RED
until the boundary row exists in the service's gate — verify the
current source first; if the gate exists, the rows land GREEN and
pin it; if not, the gate lands with them).

## The deliverables (the wave's tail)

- The corpus re-pin + the counts bump + the manifest (backend
  +N rows, badge recompute).
- The Docker health contract: the census probe 46/151 + the
  schema_rung_history presence probe (the check_docker_health.py
  family).
- The z-mirror family: the runner's expect-lines + the SKILL's
  baseline + this summary's P244 entry.
- The doc ring: CHANGELOG 3.99.77, the API guide's entry (the
  health detail's rung self-report row), the AGENTS/CLAUDE/PAD/README
  status rows, DEPLOYMENT's §13 note (the ledger-checked apply path),
  the dev-sandbox SKILL's session-501 walk.
- The screenshots (the session-501 set, the convention's six
  surfaces).
- worklog + the session log + the commit + the SSH push.

## The register after this wave

- **REGISTERED (unchanged, owner-scope)**: the InvoiceNow
  purchases/non-Peppol C5 coverage wave (H03 — the accredited-sandbox
  proof + the coverage ledger + the purchase ingestion path); the
  settlement cash/GL linkage (banking.payment / bank_transaction /
  journal.entry + the DECLARED_SETTLED vs CASH_RECONCILED split); the
  web UI surfaces for the settlement ledger / the UEN claim position /
  the break-glass record (the productization wave); the logout
  access-token survival (the sid-keyed revocation design option).
- **IGNORED (the owner's standing instruction)**: the dev/demo-posture
  family (the published dev signing-key fallback, the dev serving, the
  shared demo Owner, the dev envelope keys, the throttle budget, the
  demo-data residue).
- **CLOSED this wave**: the schema_rung_history migration ledger
  (LSG16-M08 arm 2 / LSG18-M09 arm 2) + the F7 correction boundary
  batch (LSG16-M07's F7 arm).
