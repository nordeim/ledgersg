# REMEDIATION PLAN — P287 (2026-12-22, session 580): the archive's own durability — the purge transaction's two-phase honesty + the P286 seam tails

> **The inputs.** Two sources feed this wave. First, the
> register's own head row — the archive-purge transactional
> boundary (R2-DB-03 / R6-M06, REGISTERED since P285 §4 and named
> P287's first candidate by P286 §3 decision 7): the staged-export
> + resumable-manifest design the two reports prescribed. Second,
> the P286 self-audit's own tail — the standing mandate (a rigorous
> code audit of the recent waves' changes to establish the next
> wave's baseline) re-run over the P286 changeset at HEAD
> `4f7daedb`, which found two Mediums and a Low/Info family in the
> wave's own seams plus a doc-drift family the corpus re-pin never
> reached. Every row was re-validated against the codebase before
> this plan was written; the validation ledger is §0. Per the
> owner's standing instructions (unchanged): the dev-mirror posture
> family stays **ignored by design** (the `jesspete.shop` hostnames
> are an intentional synthetic demo); the z-mirror rebuild stays
> the owner's (act only on feedback); the Django 6.1 upgrade stays
> skipped; the tax-owner ruling family stays REGISTERED. The six
> 2026-12-21 audit reports remain the audit baseline (no new
> report batch landed since; the register is
> `docs/AUDIT_INDEX.md`).

## §0 The validation pass (every row re-checked at head before planning)

| Finding (source) | The codebase truth at head | Disposition |
| --- | --- | --- |
| **R2-DB-03 (report 2) / R6-M06 (report 6), REGISTERED head row** — the archive write and the DB rollback can diverge: `purge_return` writes the final file INSIDE the delete transaction (`target.write_bytes` at `retention_service.py:573`), so (W1) a DB rollback after the write leaves the final file blocking retry (`retention_purge_archive_exists`), (W2) disk-full mid-write leaves a truncated file at the final name, (W3) power loss after commit leaves the archive page-cache-only (no fsync anywhere — the purge commits WAL-durable while the statutory evidence may not exist), (W4) two concurrent purges pass `target.exists()` (TOCTOU) and the second `write_bytes` OVERWRITES the first archive (the never-overwrite doctrine violated) and its raw DELETE lands 0 rows but still mints a duplicate audit row, (W5) no manifest/reconciliation exists | **VERIFIED at source** — the write at `:573` precedes `SET LOCAL app.retention_purge` (`:582`), the children-first deletes (`:592-595`), the raw DELETE (`:603-606`) and the audit row (`:607-613`), all inside the single `@transaction.atomic` at `:519`; grep confirms no fsync/O_EXCL/rename/manifest anywhere; the digest basis already excludes the volatile envelope keys (`archive_document_and_digest:449-455` — the commit-time re-serialization IS deterministic) | **Wave A** (the two-phase purge) |
| **S-M1 (P286 self-audit, Medium)** — the v1.2.98 rung's NOT VALID fallback is invisible: the orphan-count `RAISE NOTICE` goes to psql stderr, `subprocess.run(capture_output=True)` swallows it on success, and `_VERIFY_FK` (`LIKE '%ON DELETE RESTRICT%'`) matches VALID and NOT VALID alike — a dirty volume stamps in-place with zero visible or durable record of the orphan count or the un-validated state | **VERIFIED at source** — `apply_p286_rung.py:107-121` (the NOTICE), `:183-192` (the capture, no print on success), `:153-159` (the verify matches both states) | **Wave B1** |
| **S-M2 (P286 self-audit, Medium)** — `unfiled_gst_liability` sums `box18_net_gst_copy` over `status__in=("COMPUTED","REVIEWED")` with NO `return_type` filter — an unfiled F7 correction carries the corrected FULL-PERIOD box18, so beside a FILED F5 the card reads "Unfiled returns owed: Y" where the true incremental liability is Y−X (the overstatement) | **VERIFIED at source** — `dashboard_service.py:162-172` (no return_type filter); `gst_return.py:31-42` (`RETURN_TYPES` F5/F7/F8; box18 restates the full-period net per box8) | **Wave B2** |
| **S-L1 (P286 self-audit, Low)** — the current prescribed period's own COMPUTED return appears in BOTH the card's Box 8 (the live current-period value) and the unfiled sibling (double presentation) | **VERIFIED at source** — the sum carries no period bound; `dashboard_service.py:114-124` computes the current prescribed period (`current_prescribed_period` — the single source of truth) | **Wave B3** |
| **S-L3 (P286 self-audit, Low)** — the replay-revocation CRITICAL log says "the sweep held: fence + blacklists are committed" while the outer ATOMIC_REQUESTS transaction is still open (the savepoint committed; the request transaction rides) | **VERIFIED at source** — `auth_service.py:1177-1183` | **Wave B4** |
| **S-L4 (P286 self-audit, Low)** — two concurrent `set-default-org` flips can interleave into a unique-index violation or row-lock deadlock surfacing as an untyped 500 (the index is the guard; the failure mode is the defect); the demotion loop's lock order is the queryset's arbitrary order | **VERIFIED at source** — `views/auth.py:476-507` (no order, no catch) | **Wave B5** |
| **S-I1 (P286 self-audit, Info)** — the stamper's fresh-boot bootstrap mirrors only the ledger `CREATE TABLE` — no `ENABLE RLS`/`GRANT SELECT` (fail-closed: the app role gets no grants; the posture converges at full schema load) | **VERIFIED at source** — `_stamp_schema_rung.py:134-148` vs the schema's `:10054-10060` | **Wave B6** |
| **S-I2/S-I3 (P286 self-audit, Info)** — dead code: `build_audit_index.py`'s `PLAN_MAP["2026-12-21"]` entry is unreachable (the `elif date == "2026-12-21"` branch always overrides it); `apply_p253_rung.py:49`'s `SEED_SQL = None` constant is dead | **VERIFIED at source** — both files | **Wave B7** |
| **S-I4 (P286 self-audit, Info)** — `set-default-org` renders "This organisation is deactivated" for an org the caller cannot SEE (RLS-invisible) — fail-closed but misleading | **VERIFIED at source** — `views/auth.py:461-473` | **Wave B8** |
| **The doc-drift family (the corpus re-pin's unreached rows)** — live gate surfaces still carrying pre-P286 numbers: `AGENTS.md:991` "1199 passed, 0 failed, 5 skipped" + `:1004` "779 passed (779)" (the docs' own expected-output blocks) + `:554` "Key Metrics (P57)" label; `Project_Architecture_Document.md:569` "46 domain objects … 150 policies" (the §4 row says 48/158 — internally inconsistent) + the same 1199/779 blocks; `README.md:9` PG badge "16+", `:113` "45 domain tables + 1 view", `:119` "P0–P80 Remediated", `:125-131` Latest Milestone = P235, `:1239` "3504 at P201", `:2274` footer "Version: 2.9.0 (P226)"; `CLAUDE.md:1807` "v1.2.84 … 151 policies", `:1812` "Latest Milestone: P86 Sprint"; `ledgersg_SKILL.md` status sections at P89 (v2.71.0) | **VERIFIED at source** — every line read this session; the live truth is v1.2.98 / 48/158 / 4875 / 1388 / badge 6349 (pre-P287) | **Wave D** |
| **S-L2 (P286 self-audit, Low)** — a rotation in flight during the replay sweep can mint a successor the sweep misses (read-committed window, bounded by the access-token TTL + the rotation-top fence) | Reasoned; inherent without serializable isolation; the fence row is the recovery record | **REGISTERED** (§3 decision 8) |
| R1-LSG31-H05 populated-volume rehearsal; the tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure; branch protection; z-mirror; Django 6.1; the dev-mirror posture family | Unchanged from the P286 §4 register — the owner's / skipped / measurement-backed / ruling-bound | **REGISTERED / IGNORED** (unchanged) |

## §1 The remediation waves (executed in this order)

### Wave A — the two-phase purge (the R2-DB-03/R6-M06 registered head row; RED-first pytest)

The reports' prescription verbatim: "Serialize on the return, stage
an exclusive durable export, verify it, and persist a resumable
manifest before deletion. Recheck holds and child snapshot at
commit. Simulate disk-full, duplicate workers, audit failure and
restore. Never discard an existing archive simply to make retry
succeed."

- **A1 (the staged durable export):** `purge_return` phases the
  file OUT of the delete transaction. Phase 1 (staging, before the
  atomic): serialize from the live rows (the existing
  `archive_document_and_digest`), write the bytes to a SIBLING
  staging file `return_<id>.json.<uuid4hex>.staging` in the
  operator's directory (a file, never a tree — the
  never-creates-trees doctrine holds) with `os.open(O_CREAT |
  O_EXCL)` (the staging name is unique per attempt — a retry never
  collides with a prior attempt's debris), `os.fsync` the file,
  `os.fsync` the directory. The staging name never blocks the
  existence check (which keeps reading the FINAL name only).
- **A2 (the commit-time re-checks):** the delete transaction now
  opens with the serialization the reports demand — `SELECT … FOR
  UPDATE` on the return row via the ORM's `select_for_update()`
  (concurrent workers block; the second worker's re-read finds the
  return GONE and refuses typed `ResourceNotFound`), then
  `check_purge_eligible` re-runs INSIDE the transaction (the
  floor/hold/status may have moved in the staging window), then the
  child-snapshot re-check: re-run `archive_document_and_digest` on
  the locked row and compare digests — a child row that landed
  between staging and commit changes the digest and the purge
  refuses typed `retention_purge_snapshot_changed` (the evidence
  would have been incomplete; re-stage and retry). Then the
  existing `SET LOCAL` + children-first delete + raw DELETE +
  CRITICAL audit row, unchanged.
- **A3 (the resumable publish + `--verify`):** AFTER the commit,
  the publish: `os.link(staging, final)` (atomic; `EEXIST` =
  TOCTOU-safe never-overwrite — the doctrine W4 could not keep),
  `os.fsync` the directory, unlink the staging file. An `EEXIST`
  whose existing file digests equal → idempotent success; unequal →
  CRITICAL log + typed refusal (the operator reconciles; the audit
  row carries the canonical digest). The manifest IS the audit row
  (the durable DB record of path + digest); the
  `retention_purge_admin` command gains `--verify`: every
  `RETENTION_PURGE_APPLIED` row must have its final file present
  with a matching digest — a committed-but-unpublished purge with a
  surviving staging file is AUTO-PUBLISHED (the resumable arm), an
  orphan final file without an audit row is NAMED (the pre-P287
  W1 debris class, now discoverable), a digest mismatch is
  CRITICAL. Never a deletion by `--verify`.
- **A4 (the simulation matrix, RED-first):** disk-full (patch the
  staging write to raise `OSError` mid-write — the refusal is
  clean, no final file, retry works); duplicate workers (the
  second `purge_return` on an already-purged return refuses typed;
  the interleaved double-DELETE never mints a duplicate audit row);
  audit failure (patch `AuditEventLog.emit` to raise — the
  transaction rolls back, the STAGING file remains (never at the
  final name — retry is NOT blocked, the W1 fix), `--verify` names
  it); restore (a committed purge with the staging file surviving +
  no final file → `--verify` publishes it and reports green).

### Wave B — the P286 seam tails (backend; RED-first pytest)

- **B1 (the rung's honesty):** `apply_p286_rung.py` prints the
  captured NOTICE/stderr lines on success (the orphan count is
  operator-visible), and the postcondition probe distinguishes
  `convalidated` (the FK's validated state reported in the summary
  line — NOT VALID is a legitimate landing on a dirty volume, but
  it must never be indistinguishable from clean).
- **B2 (the F7 exclusion):** `unfiled_gst_liability` filters
  `return_type__in=("F5","F8")` — the F7 correction's full-period
  box18 never masquerades as unfiled original liability (the
  correction's delta accounting belongs to the amendment flow's
  own disclosures, not a gross-liability card). The P286 test's
  contract widens (a COMPUTED F7 beside a FILED F5 contributes
  ZERO to the line).
- **B3 (the current-period exclusion):** the sum bounds
  `period_end__lt=current_period_start` (the
  `current_prescribed_period` anchor the card itself rides) — the
  current period's own COMPUTED preview is the card's Box 8, never
  a second presentation in the sibling line. The line's copy gains
  "prior" ("Unfiled prior returns owed:") in the web wave.
- **B4 (the log's wording):** the replay-revocation CRITICAL log
  says the savepoint-committed truth ("the sweep held at the
  savepoint — the fence + blacklists ride the request
  transaction").
- **B5 (the flip's failure mode):** the demotion loop reads in
  deterministic `pk` order (the lock order), and the view catches
  the unique-index `IntegrityError` from a concurrent promote as a
  typed 409 `default_org_flip_conflict` (retry) — one flip wins,
  the loser gets an honest refusal, never an untyped 500.
- **B6 (the bootstrap posture):** `_stamp_schema_rung`'s fresh-boot
  bootstrap adds `ENABLE ROW LEVEL SECURITY` + `GRANT SELECT … TO
  ledgersg_app` (the schema file's own posture for the ledger
  table — no privilege gap window between bootstrap and full
  load).
- **B7 (the dead pair):** `build_audit_index.py`'s unreachable
  `PLAN_MAP["2026-12-21"]` entry removed (the branch owns the
  mapping); `apply_p253_rung.py`'s dead `SEED_SQL = None` removed.
- **B8 (the message):** `set-default-org`'s refusal copy covers
  both truths ("not visible to this account or deactivated").

### Wave C — the web surface (frontend; RED-first vitest)

- **C1:** the dashboard card's unfiled line re-copies to the new
  basis ("Unfiled prior returns owed:" — the B2/B3 contract at the
  operator's eyes); the vitest rows assert the new copy and the
  F7/current-period cases ride the backend contract tests.

### Wave D — the doc honesty (the corpus re-pin's unreached rows)

- **D1:** the five status docs' stale rows re-pinned to the
  measured P287 truth: `AGENTS.md` 991/1004 (the expected-output
  blocks) + 554 (the metrics label); `PAD` 569 (the DB row —
  internally consistent with its own §4) + the same blocks;
  `README.md` 9/113/119/125-131/1239/2274 (badge, tables row,
  overall row, Latest Milestone, orchestrator comment, footer);
  `CLAUDE.md` 1807/1812 (the DB row, the milestone header);
  `ledgersg_SKILL.md` status sections refreshed off the manifest
  (the P89 counts die).
- **D2:** the standing surfaces — `DEPLOYMENT.md` (the purge
  `--verify` arm; the §9 row), `API_CLI_Usage_Guide.md` (the P287
  addendum: the retention command's new flag + the two-phase
  flow's recovery semantics), the poster's 8 surfaces, the
  dev-sandbox SKILL's census/target lines, both docker lines'
  count pins — all riding the measured counts.

### Wave E — the corpus re-pin (the measured counts land everywhere)

- The manifest (`scripts/status_manifest.json`) + README badge +
  AGENTS/CLAUDE/PAD status lines + CHANGELOG 3.109.0 + the session
  log (`docs/session_580.md`) + the worklog entry + the completion
  report (`docs/P287_session580_completion_report.md`) + the
  AUDIT_INDEX regeneration check (`build_audit_index.py` output
  unchanged — the register's rows are stable).

## §2 The gates after (the wave's own acceptance)

pytest **4875 → ~4925+** (the new lanes: A1-A4's purge matrix
~15, B1-B8 ~10; the exact count is the measured landing) · vitest
**1388 → ~1390+** (the C1 copy rows) · `tsc --noEmit` **0** ·
eslint 0 · ruff 0 · mypy holds **3428** (shrink-only; the new
tests annotated per the P199 doctrine) · schema **v1.2.98 HOLDS**
(no rung this wave — the purge hardening is service-level; §3
decision 1) · census **48/158 HOLDS** · e2e holds **86** (the 52nd
consecutive mobile-nav no-Tailwind-v4-bug proof: **17/17 probe +
the live drawer contract** `transition-property: transform,
translate, visibility`, 9 links in the open drawer — both executed
this session pre-wave) · the corpus re-pin rides the measured
counts (manifest, README badge, CHANGELOG 3.109.0, the standing
surfaces).

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **No rung this wave (v1.2.98 holds):** the purge hardening, the
   dashboard filters, the log wording and the seam tails are all
   service/view-level; no table, policy, grant or index moves. The
   schema ladder pauses — a rung with no DDL is noise.
2. **The staging file is a same-directory sibling, not a
   subdirectory:** `os.link` requires one filesystem; the
   never-creates-trees doctrine (prepare the destination first)
   reads on DIRECTORIES — a sibling file is the operator's own
   tree. The `.staging` suffix + `--verify` own the lifecycle.
3. **The publish is post-commit, never pre-commit:** a pre-commit
   publish reintroduces W1 exactly (the file at the final name
   surviving a rolled-back purge, blocking retry). The post-commit
   window (commit → link) is the resumable arm's whole reason:
   the staging file is fsynced BEFORE the transaction starts, so
   the evidence is durable before any delete commits; `--verify`
   completes an interrupted publish from the staging file.
4. **The audit row IS the manifest:** the durable record of
   path+digest already rides the CRITICAL row; a separate
   manifest file would be a second source of truth the DB row
   already is. `--verify` is the reconciliation protocol between
   the row (the truth) and the filesystem (the artifact).
5. **The F7 exclusion is the honest cut (B2):** delta-treating F7s
   (box18_F7 − box18_source) would put amendment accounting on a
   gross-liability card — the correction's own disclosures (the
   amendment flow's deadline/effective-date surfaces) own the
   delta story. F8 stays INCLUDED (a final return is an original
   filing).
6. **The current-period exclusion uses the prescribed-period
   anchor (B3):** `current_prescribed_period` is the single source
   of truth the card itself rides (P226); a same-anchor bound
   cannot disagree with the card's own basis.
7. **FIN-01 / OPS-01 / the tax-owner family / the BCRS component
   disclosure stay REGISTERED (unchanged):** FIN-01 needs the
   signed-net + counter-leg evidence model (a settlement-owner
   design decision); OPS-01 stays measurement-backed (the P283
   10k probe: 3.67s vs the 60s ceiling — no measured failure); the
   tax-owner and BCRS rows are the owner's rulings.
8. **S-L2 (the sweep race) stays REGISTERED:** the read-committed
   window is inherent without serializable isolation; the exposure
   is bounded by the access-token TTL + the rotation-top fence;
   the fence row is the recovery record. A serializable-isolation
   experiment is a design wave of its own.
9. **B5 catches rather than locks:** `select_for_update` on this
   non-org-scoped route would apply the org-scoped UPDATE policy's
   USING under the serving role (FOR UPDATE evaluates UPDATE
   policies — the rows would silently vanish from the lock set;
   the P286 A2b blind-spot class all over again). The unique
   partial index (v1.2.98) is already the serialization point; the
   fix makes its conflict an honest 409 instead of an untyped 500.

## §4 The REGISTERED items after P287 (the re-validation ledger)

| Item | Disposition |
| --- | --- |
| S-L2 — the replay sweep's read-committed rotation race (bounded by TTL + the rotation-top fence) | REGISTERED (§3 decision 8). |
| R1-LSG31-H05 — the populated-volume v1.2.89→v1.2.98 upgrade rehearsal + catalog diff | REGISTERED (rides the owner's z-mirror). |
| The tax-owner ruling family (InvoiceNow period basis; cohort/applicability; exclusion taxonomy; ME mapping; turnover monitor; IRAS-exception policy beyond F7) | Still REGISTERED (the owner's rulings). |
| FIN-01 settlement internal-transfer netting | REGISTERED (unchanged — needs the counter-leg evidence model). |
| OPS-01 coverage pagination; the bounded-batch row | REGISTERED (measurement-backed, the P278 rule). |
| The BCRS deposit's component disclosure (the tax owner's visibility ruling) | REGISTERED (unchanged). |
| The GitHub branch-protection rows; the z-mirror rebuild; Django 6.1 | The owner's / skipped per instruction. |
| The dev-mirror posture family (published signing key, DEBUG, public admin, non-Secure cookies, TRUSTED_PROXIES, shared demo credentials) | Ignored by design (unchanged). |
