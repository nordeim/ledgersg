# REMEDIATION PLAN — P283 (2026-12-21, session 572): the retention-aware archival tier — the export-before-purge guarantee

> **The completion of LSG26-M05's own recommended fix.** Report 2's
> remedy read: "prohibit hard deletion of statutory
> organisations/returns; introduce **retention-aware archival**/legal
> hold, RESTRICT where appropriate, and a separately authorised purge
> only after the retention floor and legal-hold checks." The RESTRICT
> (P278's DB rung), the legal hold + the floor (P282's rung v1.2.96)
> and the authorised purge (P282's operator shell) all landed; **the
> ARCHIVAL is the missing piece** — today the purge deletes the
> evidence with no export. This wave makes the export-before-purge
> guarantee STRUCTURAL: no archive, no purge.

## §0 The inputs and the validation pass

| Input | Class | The validated disposition |
| --- | --- | --- |
| The P282 register (`docs/P282_session570_completion_report.md`, re-read in full) | Register | The z-mirror (the owner's, no feedback) and Django 6.1 (skipped per instruction) stay REGISTERED. The turnover monitor + the cohort/transaction-date ruling stay REGISTERED (tax-owner rulings). The IRAS-exception policy beyond F7, the normalized child-table composition, the GitHub branch-protection rows stay REGISTERED. **The retention-aware ARCHIVAL tier — TAKEN (the headline). The bounded-batch row (0.31s at 1k, the 60s ceiling rule) — the 10k measurement rides Wave C per the register's own graduation rule.** |
| The 8 independent audit reports | Re-audit | No new findings beyond the register; LSG26-M05's recommended fix is this wave's shape (the archival arm). |
| The P281–P282 diff surfaces | This wave's own re-audit (the standing instruction) | The retention service's seams (the purge's pre-checks, the audit anchor, the carve-out setting) + the P282 rung's guard bodies (the last-body convention) re-read; the export idiom grounds in the PDPA service's own canonical-JSON + SHA-256 digest convention (`_INTEGRITY_ALGORITHM = "sha256"`, `_canonical_subjects_json`, `_digest_subjects` — the tamper evidence rides the append-only audit row). |
| The P282 tree's own gates | Baseline | pytest 4792 / vitest 1381 / e2e 86 (the 47th mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy 3428 / schema v1.2.96 / census 48/157 / badge 6259 — re-measured before any change. |

## §1 The remediation waves (executed in this order)

### Wave A — the archival serialization (RED-first)

- **A1 (the RED lane):** `apps/backend/tests/security/test_retention_archival_p283.py` — (a1) the archive document serializes the return + its return-bound statutory children (the coverage rows, the settlement allocations, the retained assets) in the canonical form (sorted keys, the deterministic separators); (a2) the SHA-256 digest of the canonical JSON is re-derivable by the receiver (the tamper evidence); (a3) the archive document carries its own envelope (the schema version, the purged-at stamp, the operator, the org, the return id — the archive is self-describing); (a4) the children are read BEFORE the purge (the serialization is of the LIVE evidence, never a post-hoc reconstruction).
- **A2 (the service):** `retention_service.archive_return(ret, *, as_user)` — the envelope + the children's serialization + the digest; no I/O yet (the pure serialization seam, testable in isolation).

### Wave B — the export-before-purge guarantee (the structural form)

- **B1 (the RED lane's additions):** (b1) `--purge --commit` WITHOUT `--archive-dir` refuses (the guarantee is structural, never a prompt); (b2) the archive file lands in the named dir, named `return_<id>.json` (deterministic); (b3) the file's bytes hash to the audit row's digest (the round-trip); (b4) the audit row carries the archive path + the digest (`RETENTION_PURGE_APPLIED`'s new_data gains both); (b5) a non-existent dir refuses (a typo'd destination never silently creates trees); (b6) an existing file at the path refuses (a prior archive is never overwritten — the append-only doctrine at the file level); (b7) the children are gone, the return is gone, the archive REMAINS (the warm-storage tier).
- **B2 (the command + the service):** the purge gains `--archive-dir <dir>` (REQUIRED for `--purge --commit`); the service writes the archive (the serialization from Wave A) BEFORE the deletes, the audit row after.

### Wave C — the bounded-batch 10k measurement (the register's own rule)

- **C1:** the P278 benchmark's extension — the coverage rebuild measured at **10k documents** (the 1k measurement: 0.31s, 3,232 docs/s; the register's rule: the batching graduates to a headline only if a measurement fails the 60s ceiling). The measurement lands in the register either way: if it holds (~3.1s projected at the linear rate), the row stays measurement-backed REGISTERED at 10k; if it fails the ceiling, the batching graduates (a future wave's headline, honestly out of this wave's scope if the ceiling holds).

## §2 The P282 REGISTERED items — the re-validation ledger

| P282 REGISTERED item | This wave's disposition |
| --- | --- |
| The retention-aware archival tier | **TAKEN — the headline** (the export-before-purge guarantee). |
| The bounded-batch row (0.31s at 1k) | The 10k measurement rides Wave C (the register's graduation rule). |
| The turnover monitor; the cohort/transaction-date ruling | Still REGISTERED (tax-owner rulings — not mine to default). |
| The IRAS-exception policy beyond F7; the normalized child-table composition; the GitHub branch-protection rows | Still REGISTERED. |
| z-mirror; Django 6.1 | The owner's / skipped. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The archive is a FILE, not a table row:** the purged evidence's warm-storage tier is a JSON file in the operator-named directory — the DB is where the evidence LIVED; after the purge, the DB must not hold it (a table row would be a shadow purge, contradicting the purge's own semantics). The file is the honest warm-storage shape.
2. **`--archive-dir` is REQUIRED, never defaulted:** the operator names the destination explicitly (the break-glass doctrine of explicit actions). A settings-level default would let a misconfigured env silently write archives to the wrong place; the refusal is the guarantee.
3. **The dir must exist; the file must not:** a typo'd `--archive-dir` refuses (never silently creates trees); an existing file at the target path refuses (a prior archive is never overwritten — the append-only doctrine at the file level).
4. **The digest rides the audit row (the PDPA convention):** the append-only 5-year audit trail IS the tamper evidence — the archive's SHA-256 lands in the purge's CRITICAL row, re-derivable by the receiver.
5. **The serialization is of the LIVE evidence:** the children are read before any delete (the archive is never a post-hoc reconstruction).

## §4 The gates after (the wave's own acceptance)

pytest **4792 → ~4801** (the archival lane's ~9 rows) · vitest **holds 1381** (no web surface) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **holds v1.2.96** (no rung this wave — the archival is service + command surface only) · census **holds 48/157** · e2e holds **86** · the corpus re-pin rides the measured counts.
