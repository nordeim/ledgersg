# REMEDIATION PLAN — P284 (2026-12-21, session 574): the archive's completeness — the reminder-delivery evidence + the last silent cascade into the statutory record

> **The re-audit's own find** (the standing instruction's rigorous code
> audit of the P282–P283 retention family). The FK census of
> `gst."return"` shows **five** incoming foreign keys; the P283 archive
> serializes **three** children (the coverage rows, the settlement
> allocations, the retained assets). The fourth —
> `gst.reminder_delivery.return_id` — is **ON DELETE CASCADE at the
> DB** (the P186 delivery-outbox family, deliberately operational at
> P278): the purge's raw `DELETE FROM gst."return"` **silently
> cascades the delivery rows, unarchived**. The filing-reminder
> delivery history (which milestones fired, when, to which recipient,
> the sent stamps) is the evidence the app discharged its
> notification duty — LSG26-M05's doctrine (the purge must not erase
> evidence; the archive is the warm-storage tier) demands it ride the
> archive. The fifth FK is the amendment lineage's own self-reference
> (`source_return_id`, NO ACTION — the prior return is a parent, not
> a child; the archive serializes it as the return's own field ✓).

## §0 The inputs and the validation pass

| Input | Class | The validated disposition |
| --- | --- | --- |
| The P283 register (`docs/P283_session572_completion_report.md`, re-read in full) | Register | Every remaining row re-validated: the turnover monitor + the cohort/transaction-date ruling (tax-owner rulings), **the IRAS-exception policy beyond F7 (also a tax-owner ruling — P267/P268's own framing: "the tax-owner's call"; the five-year gate enforces the horizon, an exception seam is not invented)**, the normalized child-table composition (the alternative shape), the GitHub branch-protection rows (the owner's repo-settings), the z-mirror rebuild (the owner's — no feedback received), Django 6.1 (skipped per instruction). **No engineering row remains REGISTERED — the wave's shape is the standing re-audit of the recent waves' own surfaces** (the P281→P283 precedent: each re-audit found its own headline). |
| The standing instruction's re-audit | This wave's own mandate | The P282–P283 retention family audited seam by seam: the ORM PROTECT mirror ✓ (the nine redeclarations hold); the floor trigger's derivation ✓ (status-independent, the FILED/DRAFT split in the CHECK); the guard's purge arm + metadata arm ✓ (the last-body convention holds); the archival digest basis ✓ (the round-trip lane proves it). **THE FIND: the archive's children enumeration vs the FK census — the reminder family missing.** |
| The audit reports' doctrine | Cross-check | LSG26-M05 (report 2): "prohibit hard deletion … retention-aware archival … separately authorised purge." The purge now archives (P283) but the archive's completeness was never measured against the schema's own FK census — this wave closes that. |
| The P283 tree's own gates | Baseline | pytest 4802 / vitest 1381 / e2e 86 (the 48th mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy 3428 / schema v1.2.96 / census 48/157 / badge 6269 — re-measured before any change (the baseline run). |

## §1 The remediation waves (executed in this order)

### Wave A — the reminder rows ride the archive (RED-first)

- **A1 (the RED lane):** `apps/backend/tests/security/test_retention_archive_completeness_p284.py` — (a1) the archive document carries `reminder_deliveries` (the LIVE read before any delete); (a2) the fields serialize (the milestone_day, the recipient_email, the claimed_at/claim_expires_at lease pair, the sent_at evidence stamp); (a3) the purge deletes the reminder rows EXPLICITLY in the children-first order (never the silent cascade) and the archive file holds them after the purge; (a4) the digest basis covers the new child list (the re-derivation still round-trips).
- **A2 (the service + the purge):** `archive_return` gains the `reminder_deliveries` list (ordered by milestone_day, recipient_email); `purge_return`'s children-first block gains `ReminderDelivery.objects.filter(return_obj=ret).delete()` — the block becomes **exhaustive by construction** (every FK child explicitly deleted after being archived).

### Wave B — the no-silent-cascade doctrine, made structural (the FK census drift-gate)

- **B1 (the census test):** a test that walks `pg_constraint` for every FK into `gst."return"` and asserts each child is one of: (i) **archived** (its rows serialized by `archive_return` — the coverage, allocation, asset, reminder families), (ii) **RESTRICT at the DB** (the P278 statutory mirror — no silent delete possible), or (iii) the self-FK (the amendment lineage — a parent reference, not a child). A future FK addition into the statutory record **fails the census** until its family is handled — the doctrine is enforced by the schema's own truth, never a hand-maintained list.
- **B2 (the model-vs-DB consistency note):** the reminder family's own lifecycle stays operational (the model + DB CASCADE — a COMPUTED return's normal delete must not refuse on delivery-log rows); the purge path is covered by A2's explicit delete. The census test documents this split as the deliberate P278 scope.

### Wave C — the recovery notes + the remaining retention edges

- **C1 (the stale-archive recovery):** the command's help + the completion report document the honest recovery: a purge whose transaction rolls back AFTER the file write leaves a stale archive of a return that was never purged — the file is a faithful snapshot of live evidence (no harm), and the retry's "never overwritten" refusal names the operator's recovery (remove the stale file, re-run). The safe direction is deliberate: an archive without a purge beats a purge without an archive.
- **C2 (the re-audit's remaining edges re-validated):** the `--list` path ✓; the hold toggle ✓; the retention_until derivation (period_end + 5 years — the per-return floor, the P282 basis) ✓; the P278 self-FK's NO ACTION (the lineage — a parent, serialized as the return's own field) ✓.

## §2 The P283 REGISTERED items — the re-validation ledger

| P283 REGISTERED item | This wave's disposition |
| --- | --- |
| (none — the archival landed at P283) | — |
| The turnover monitor; the cohort/transaction-date ruling; the IRAS-exception policy beyond F7 | Still REGISTERED (tax-owner rulings — not mine to default). |
| The bounded-batch row | Measurement-backed REGISTERED at 10k (3.67s, 2,725 docs/s — the ceiling holds; the P278 graduation rule). |
| The normalized child-table composition; the GitHub branch-protection rows | Still REGISTERED (the alternative shape / the owner's repo-settings). |
| z-mirror; Django 6.1 | The owner's / skipped per instruction. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The reminder family stays operational (no FK flip):** flipping to RESTRICT + PROTECT would regress the normal lifecycle — a COMPUTED return approaching its due date carries delivery-log rows, and its owner-initiated delete (the app's own pre-filing lifecycle) must not refuse on operational rows. The purge path is covered by the explicit delete (A2); the census gate (B1) holds the doctrine. The split is the deliberate P278 scope, now documented in the census test.
2. **The exhaustive children-first order:** the purge's delete block enumerates every FK child explicitly — the raw return delete finds nothing left to cascade. The belt: the census test (B1) fails if a future FK child is added without the archive or the RESTRICT mirror.
3. **The archive's order key:** the reminder rows serialize ordered by (milestone_day, recipient_email) — the deterministic form (the digest's own demand).
4. **No schema rung this wave:** the FK stays CASCADE (the operational split, decision 1) — the wave is service + command + test surface only; the schema holds v1.2.96.

## §4 The gates after (the wave's own acceptance)

pytest **4802 → ~4807** (the completeness lane's ~4 rows + the census gate's row) · vitest **holds 1381** (no web surface) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **holds v1.2.96** · census **holds 48/157** · e2e holds **86** · the corpus re-pin rides the measured counts.
