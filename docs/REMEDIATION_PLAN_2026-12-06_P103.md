# Remediation Plan — P103: the IRAS-ack reconciliation + retention completion + schema-hygiene batch

> **Date:** 2026-12-06 · **Sprint:** P103 · **Session:** 226-follow-on
> **Source register:** the P102 report's forward register (docs/
> REMEDIATION_2026-12-06_P102_REPORT.md) — M-06 (single-source DDL),
> M-07 (the remaining matrix rows — the hash-anchored export evidence),
> M-08 (IRAS ack reconciliation), F-13 (the standing third-rail
> remainder), the live Docker build proof (no daemon in this sandbox —
> re-registered honestly).
>
> **Baseline reproduced before any change:** backend **1611P/0F/0S**
> (`pytest --reuse-db --no-migrations`, 42s) · vitest **875/875
> (108 files, 143s)** · the dev stack live (PG 17 :5432 rootless, Redis
> :6379, the 8000 dev server, web :3000) · schema **v1.2.11** on both
> databases (34 domain objects / 113 policies, the §12-vs-live probe
> read in-sprint: all 26 org_id tables RLS-enabled+forced with ≥1
> policy each).

## 0. The findings, validated live (the pre-execution audit)

**M-06 — the schema's two-source DDL drift hazard (Open, Verified).**
The §12 DO-block generates 4 policies for a hand-maintained VALUES
list of 19 (schema, table) pairs; every table added since P95 gets its
own hand-written "§17-pattern" block instead. Two defects confirmed by
live reads:

1. **Dead duplicate DDL.** `core.organisation`'s four policies are
   created in §12's special-case block (unhardened SELECT
   `USING (id = core.current_org_id())`) and then dropped+recreated in
   §17's hardened P95/A04 form (SELECT admits the caller's own
   memberships) — §12's block is dead weight on every fresh load
   (§17 always supersedes it). `audit.event_log`'s SELECT+INSERT
   policies are created in §17, then §18 drops+recreates the two
   **byte-identical** bodies, then §19 drops the INSERT and creates
   the SECURITY DEFINER writer — §18's two CREATEs are verbatim repeats
   with no end-state effect.
2. **The two sources can drift.** 27 tables now carry org_id (26 in
   schema schemas + the organisation root); 19 are in the §12 loop,
   the rest are hand-blocks. A future table with org_id that misses
   BOTH sources ships silently unguarded. No live drift exists today
   (probed: every org_id table is enabled+forced with policies) — the
   hazard is the maintainability gap the audit names.

**M-07 — the retention matrix's remainder (Mitigated, Verified →
partial).** P102's matrix rows 1-7 cover the PDPA-side classes. Two
gaps remain, both confirmed by live reads:

1. **The platform-wide schedule's financial rows.** The journal/
   banking/GST/document classes (the IRAS 5-year floor's statutory
   content) and the Peppol transmission-log evidence class are named
   "Not in scope" — the audit asked for the **platform-wide** per-table
   schedule; an operator reading the matrix has no single table that
   names the financial rows' rules.
2. **Tamper-evidence.** `subject_access_report()` returns the export
   with no integrity anchor — nothing binds the exported payload to
   the audit trail (the audit's "hash-anchored exports").

**M-08 — the IRAS acknowledgment reconciliation (Open, Reasoned).**
The lifecycle exists (transmit → retry → +60s status check → the
15-min sweep; the overdue doc sweep) — but the MLR/IRAS fields
(`mlr_status`, `mlr_received_at`, `iras_submission_id`) are declared
on `PeppolTransmissionLog` and **written by no code path** (grep
verified: zero non-model references). No ack ingestion exists, no
reconciliation surface, no SLA alert. The operational half of the
InvoiceNow mandate is unbuilt.

**F-13 — the standing third-rail remainder (Open, as-observed).**
git-lfs / the archive-branch / the skills-submodule are the operator's
own decisions (repo owner). Re-verified each sprint since P81 by the
standing doctrine; re-registered forward — no code change.

## 1. The work items (TDD, RED-first)

### P103-M1 (M-06) — the schema single-source hygiene + the drift gate

- **M1a — the dead-DDL removal.** Delete §12's organisation
  special-case block (the four DROPs + four unhardened CREATEs — §17
  recreates all four hardened; the §17 block keeps the historical
  P95/A04 annotation). Delete §18's two verbatim CREATEs (SELECT+INSERT
  on audit.event_log — byte-identical to §17's; §18's P64/BE-M1
  comment stays, now documenting the policy §17 defines and §19
  completes). End-state on a fresh load: UNCHANGED (113 policies —
  verifiable before/after by the P91 count gate). The entity words in
  the §9 CHECK and the §21 re-add block must stay equal (the new M1c
  pins it).
- **M1b — the beat-vocabulary seam.** The audit action word
  `PEPPOL_ACK` (P103-M3) is added to BOTH action CHECK lists (§9 table
  DDL + the P103 re-add block following the P102 §21 pattern), and
  `('gst', 'peppol_transmission_log')` joins append_event's
  entity whitelist (the log carries org_id on its own row — the
  PEPPOL_ACK emission's audited entity, the P96 live-row doctrine).
- **M1c — the standing drift gate** `tests/security/
  test_schema_rls_generator_drift_p103.py`:
  - parses the §12 loop's VALUES list (the generated set, source A) and
    every hand-written `CREATE POLICY … ON <schema>.<table>` (source B);
  - asserts each (policy_name, table) pair is created **exactly once**
    in the file (the single-source doctrine — the dead-duplicate class
    becomes structurally impossible);
  - asserts source B's tables are disjoint from source A's (a table is
    either generated or hand-written, never both);
  - live (the suite's test DB): every table carrying an org_id column
    in the seven schema schemas has RLS enabled AND forced AND ≥1
    policy (the "missed both sources" class fails the suite);
  - the two action-CHECK word lists (§9 DDL vs the latest re-add block)
    are equal (the vocabulary drift class).

### P103-M2 (M-07) — the retention completion + the hash-anchored export

- **M2a — the matrix's financial rows.** `docs/
  PDPA_RETENTION_MATRIX.md` §2 gains the platform-wide rows: the
  journal/banking/GST/document statutory classes (IRAS 5-year floor —
  rows 4's doctrine generalised), the Peppol transmission-log evidence
  class (DELIVERED/REJECTED rows = delivery proof for the same 5-year
  floor; the P81 cleanup task only prunes stale in-flight rows — the
  doctrine reconciled in-text), the framework tables (transient), the
  fiscal-period/COA classes (organisation lifetime). The pdpa-doc truth
  gate (`test_pdpa_doc_truth_p102.py`) gains the new rows' table
  existence pins.
- **M2b — the hash-anchored export.** `SubjectAccessService`
  gains the integrity anchor: the canonical-JSON SHA-256 digest of the
  `subjects` list (`hashlib`, separators=(",", ":"), sort_keys) —
  returned as `integrity: {algorithm: "sha256", digest, payload:
  "subjects"}`; the DATA_EXPORT audit row's new_data gains the digest
  (the anchor lives in the append-only 5-year trail); a public
  `verify_subject_access_export(subjects, digest)` helper (the
  later-dispute verification). The stranger's export digests its empty
  list (the always-calm shape stays 200). Web: the PrivacyCard's
  result shows the digest line (+"Verifiable: SHA-256" copy); the
  SubjectAccessReport type gains the integrity field; vitest pins the
  display.

### P103-M3 (M-08) — the IRAS ack reconciliation (the operational half)

- **M3a — the ingest service.** `apps/peppol/services/
  acknowledgement_service.py`:
  - `ingest_ack(org_id, *, reference, decision, mlr_status, reason,
    user_id)`: reference = peppol_message_id OR iras_submission_id
    (exactly one required — both given and disagreeing = the typed
    `ack_reference_conflict`); finds the log (RLS-scoped), stamps
    `mlr_status` / `mlr_received_at` / `iras_submission_id` (the
    column's first-ever writer) / `response_at`; ACCEPTED → the log
    DELIVERED (a TRANSMITTING row lands delivered), REJECTED → the log
    REJECTED; emits `PEPPOL_ACK` (new audit word) on the log row;
    idempotent-calm: re-ingesting the same decision returns the same
    200 with no second audit row (a CHANGED decision supersedes and
    re-audits); the unknown reference = the calm 404
    `ack_not_found`.
  - `exception_queue(org_id)`: three live-derived classes —
    `ACK_OVERDUE` (DELIVERED, no `mlr_received_at`, older than
    `ACK_SLA_DAYS = 3`), `STUCK_TRANSMITTING` (older than
    `STUCK_TRANSMITTING_HOURS = 24`), `REJECTED_UNACTIONED` (REJECTED
    with no ack row); each entry carries age_days + the counters;
    read-derived (no state column — no DDL).
  - `sweep_ack_overdue` (apps/peppol/tasks.py): the daily beat
    producer — counts the ACK_OVERDUE class per org, logs the SLA
    alert (the beat log is the alert surface); seeded as the FIFTH
    task (`peppol-ack-sla-sweep`) — the P81 pin 4 → 5.
- **M3b — the API surface.** `POST orgs/{org_id}/peppol/acks/`
  (PeppolAckIngestView — CanManageOrg, the module's own
  PeppolSettingsView.PATCH precedent: a typed, manager-gated surface
  with no rate knob — the P102 ratelimit class was for
  stranger-facing PII surfaces, this is an operator ingest; the
  idempotent-calm contract bounds the noise) +
  `GET orgs/{org_id}/peppol/exception-queue/`
  (PeppolExceptionQueueView — IsOrgMember read). Serializers typed
  (the decision choices; the reference exactly-one validator). The
  e2e surface stays unchanged (the ingest is an operator/API surface,
  not a web journey — the agent-consumable backend the Docker batch
  serves; pytest covers it).

### P103-M4 (F-13) — the standing remainder, re-registered

No code. The honest re-verification note in the report (the operator's
git-lfs/archive/submodule decisions) — the P81 doctrine, unchanged.

## 2. The mechanical/docs batch

- Schema: header **v1.2.12** + the changelog row (the M-06 removal +
  the PEPPOL_ACK word + the entity whitelist entry + the P103 re-add
  block; NO new tables — the §4 count stays 34/113); both databases
  reloaded; DEPLOYMENT §13 ladder row + the §7 expected output; the
  P91 gates move to v1.2.12.
- `scripts/seed_beat_tasks.py` + the P81 pin 4 → 5 + the sandbox
  runbook's beat count.
- The API guide 3.37.0 + the P103 addendum (the two endpoints'
  contracts + the integrity block + the audit word).
- The matrix rows (M2a) + the truth-gate pins.
- The posters (ds1: the P103 history line + the 1611+N stat; qw4: the
  badge counter + the sprint counter 103).
- The dev-sandbox skill §8 readiness numbers; the corpus manifest
  (backend 1611+N / web 875+M / e2e 74) + the six status surfaces;
  CLAUDE.md 2.100.0 + AGENTS/README heads.
- `.env.example`: the re-verification entry (the expected ZERO new
  knobs — the SLA floors are service constants; the sweep re-executed
  live).
- Screenshots: the privacy card's digest display + the standing set
  (dashboard/banking/mobile-nav).
- The mobile-nav 17/17 + translate probe (the standing TailwindCSS-v4
  watch — the FORTY-FIRST consecutive verdict).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1611 → 1611+N: the new RED file + the drift gate +
the doc-truth pins) · vitest (875 → 875+M) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide · lint-mechanical 0 · format-check 0 · mypy ratchet
measured (639/823 or justified) · mobile-nav 17/17 + translate ·
rls_smoke 13/13 as ledgersg_app · e2e:full 74/74 (unchanged count,
re-proven) · the corpus manifest + the six surfaces · the schema
gates (v1.2.12 header + changelog + §13 row; the §4 count 34/113
unchanged) · the Docker static gates (the P93/P94/P95/P98 set — no
count changes this sprint) · the env sweep (zero knobs) · the
screenshots pixel-verified.

## 4. Registered forward (deliberately not executed)

M-01 (the SECRET_KEY default — the P2 register's remainder), L-01
(digest-pinned base image — needs the live Docker daemon this sandbox
lacks), MFA (long-term), the admin unlock console, the web re-send
surface, the breach-notification surface (operator runbook), the live
Docker build proof (no daemon — re-registered), F-13 (the operator's
own decisions).
