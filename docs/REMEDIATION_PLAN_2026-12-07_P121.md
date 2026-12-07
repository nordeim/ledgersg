# Remediation Plan — P121: the period-lock DB trigger (audit 2's H-04,
# the registered P15 hardening item)

> **Date:** 2026-12-07 · **Sprint:** P121 · **Session:** 263
> **Source register:** audit 2
> (`docs/Independent_Code_Review_Audit_Report_2026-12-07_2.md`),
> finding H-04 re-validated against the **P120-remediated** codebase
> (HEAD `baea4fea`, schema v1.2.21) BEFORE this plan was written.
>
> **Baseline reproduced before any change:** backend **2009** (run 1,
> 59.37s; the ×2 confirmation rides the post-change gate) · tsc 0 ·
> mobile-nav **17/17 — the 68th consecutive verdict: NO TailwindCSS v4
> bug** · the stack survived with its processes (the tenth consecutive
> session: PG 17 :5432, Redis, backend :8000 health 200, web :3000,
> /tmp/backend.log 15 MB — under the §7a OOM threshold).

## 0. The validation ledger

**H-04 (audit 2, High) — CONFIRMED, still live at v1.2.21.** The
finding: "The GST period lock is application code, not a database
trigger (the registered P15 item) — any writer that skips the guard
can back-post into a filed period." The guard
(`apps/gst/services/period_lock.py::assert_not_gst_locked`) is a
runtime EXISTS check against FILED/AMENDED returns, enforced at
exactly three service sites — `JournalService.create_entry`
(`journal_service.py:242`), the document approve path
(`document_service.py:599`), and the document void path
(`document_service.py:1101`) — with the payment-void path covered
transitively. A direct-ORM writer (a shell, a migration, a future
service that forgets the guard) back-posts into a filed period today
with no DB-level refusal: the statutory figures of the filed F5 no
longer match the ledger basis. The audit's fix: "Fix with a BEFORE
INSERT/UPDATE trigger (+ privileged override) and a RED-first
direct-ORM back-post test. Compliance: IRAS record integrity."

**The amendment-flow check:** `amend_return`
(`return_service.py:584`) transitions FILED → AMENDED and posts NO
journal entry inside the locked period — the F5 amendment flow needs
no override. The GUC override seam is the §11e privileged-bypass
pattern (a session setting the service layer never sets): the
documented operator escape hatch for a future voluntary-disclosure /
superadmin correction flow.

**The register's other items** stay as registered (the P120 forward
ledger): the F5-panel UI note, the fallback-row exclusion/gating
legs, H-03 MFA (long-term), M-01 the catalogue parity, M-03/M-04/M-05,
the stamp-before-status reorder, the M-06/L-06 doc archival, H-05,
F-13, the live proofs — none is executable this session per the
standing one-theme discipline.

## 1. The design (schema v1.2.22)

A DB trigger layer mirroring the service guard at the ledger basis
(the journal), following the §11e immutability posture:

- **`core.enforce_gst_period_lock()`** — a trigger function: when the
  session override GUC (`ledgersg.period_lock_override`) is `'on'`
  (the privileged seam, e.g. `SET LOCAL` in a maintenance script),
  allow; otherwise resolve the target posting's `(org_id, entry_date)`
  and refuse (a `check_violation`-grade RAISE) when a FILED/AMENDED
  `gst.return` covers that date for that org — the same predicate as
  `assert_not_gst_locked`, enforced at the storage layer.
- **Triggers:** BEFORE INSERT OR UPDATE on `journal.line` (every
  posting fact — insert a new line or change an existing one inside a
  locked period = changing the ledger basis), and BEFORE UPDATE OF
  `entry_date, org_id` on `journal.entry` (re-dating/re-orging an
  existing entry re-bases its whole posting; a bare entry INSERT
  carries no lines and no basis — the line trigger catches the
  posting when the lines arrive).
- **Blast-radius posture:** normal fixtures (DRAFT returns or none)
  never trip the trigger — the lock bites only when a FILED/AMENDED
  return covers the posting date. The three guarded service paths
  raise their typed 409 BEFORE the DB write, so their contract is
  unchanged. The full-suite ×2 + e2e ×2 runs are the arbiter: any
  legitimate writer caught by the trigger is either a real bug (the
  audit's point) or gets an explicit, documented GUC-bypass.
- **No table, no policy, no enum change: 35 domain objects / 117
  policies UNCHANGED** (one function + two triggers). Schema version
  v1.2.21 → v1.2.22, the changelog row, the §13 ladder rung, both dev
  databases updated, the six version-pin in-steps.

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/security/test_period_lock_trigger_p121.py` (NEW,
  ~8 tests): the direct-ORM back-post (a shell-grade writer skipping
  the guard) must be REFUSED by the DB (RED today — it succeeds); the
  direct-ORM line UPDATE inside a locked period refused; the
  entry re-dating UPDATE refused; the GUC override seam allows a
  privileged write; unlocked periods flow freely (the negative case);
  the service guard's 409 contract unchanged (the guard fires before
  the write); the schema pins (v1.2.22 header + changelog + the
  trigger function + both trigger attachments + 35/117 unchanged).
- **A2 —** the schema edits (v1.2.22) + both DBs + the §13 rung + the
  six pin in-steps (the derived-version doctrine).
- **A3 —** `period_lock.py`'s docstring updated (the "registered P15
  hardening item" note → the landed P121 layer), with the GUC seam
  documented.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (2009 + ~8) · vitest 920 (no web-source change) ·
tsc 0 · eslint 0 errors · ruff 0 tree-wide · mypy ratchet ≤823 ·
**e2e:full 81/81 ×2** (truncate /tmp/backend.log first — the §7a
lesson; never concurrent with pytest) · rls_smoke 13/13 · the corpus
gate (manifest bumped FIRST) · the Docker static gates · the env
sweep (no new Django settings) · the mobile-nav probe (the 69th
verdict) · the screenshots (the session-263 set, 1300-1307) · the
schema gates (v1.2.22 header + changelog + the §13 rung; 35/117
unchanged).

## 4. Registered forward (deliberately not executed)

The F5-panel UI note for the fallback count · the fallback-row
exclusion/gating legs (data remediation) · H-03 MFA/TOTP + step-up ·
M-01 the tax-code catalogue parity · M-03 the audit-coverage extension
· M-04 the superadmin central helper · M-05 the role-password
hardening · the stamp-before-status reorder (the §11e full-freeze
enabler) · the M-06/L-06 doc archival · H-05 the changed_fields window
disclosure · audit-2 M-04/M-05/M-07 · F-13 · the live Docker build
proof · the live InvoiceNow AP round-trip · IRAS API filing.
