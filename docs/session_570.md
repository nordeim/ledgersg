# Session 570 — P282: the retention policy's completion (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_568/569 (the P281 wave at f37fce64 + the owner's session_569 re-upload). The environment survived intact (PG v1.2.95, Redis, venv). The register's oldest standing product row — report 2's LSG26-M05, the ledger families' own retention policy (the P278 wave landed the STATUTORY arm: ten FKs flipped CASCADE→RESTRICT at the DB level; the ledger families' own policy stayed REGISTERED) — was re-read and TAKEN as the headline. The re-audit of the P278-P281 surfaces then found the gap that made it urgent: **the ORM mirror never landed** — common/models.py's TenantModel.org still declared on_delete=CASCADE, and Django's deletion collector follows the MODEL's declaration (children deleted first, in Python), so the P278 DB RESTRICT never fired on any Django-driven delete: LSG26-M05's privileged-erase scenario was alive on the ORM path. The plan: docs/REMEDIATION_PLAN_2026-12-21_P282.md.

## The waves (TDD; 26 backend rows + a schema rung + three guard carve-outs)

- **Wave A — the ORM RESTRICT mirror:** nine FK sites flip on_delete=PROTECT (GSTReturn.org + InvoiceDocument.org as the TenantModel-inheritance overrides, the transmission/asset/allocation/coverage org + return FKs); the TenantModel base stays CASCADE (the non-statutory families keep the org lifecycle); the settings' org FK was over-flipped by my first sweep and reverted (the exact mirror — the DB says CASCADE for it).
- **Wave B — the statutory floor (rung v1.2.96):** gst."return" gains retention_until DATE (DERIVED by the trg_return_retention_stamp trigger — period_end + 5 years, never writable) + legal_hold BOOLEAN; the statutory guard (prevent_filed_return_mutation) gains the AUTHORISED-PURGE arm + the retention-METADATA arm (the design collision with the guard's absolute FILED/AMENDED permanence resolved IN the guard — the deletion policy's doctrine home).
- **Wave C — the authorised purge path:** retention_service.py + the retention_purge_admin command (the break-glass idiom: dry-run default, --commit, --as-user required, the CRITICAL audit row on the surviving org anchor, the honest typed refusals); the legal-hold toggle; the allocation/coverage child guards' purge carve-outs; the audit action vocabulary grown at every action-CHECK site.

## The finds along the way (a hard wave)

- **The stale-body regression:** the schema file carries each guard's evolution as multiple CREATE OR REPLACE bodies (the base + the rung re-applies) — my apply script's FIRST-body extraction re-applied a stale guard and broke 22 settlement rows; the fix takes the LAST body (the file's final live form) and the P282 arms landed on it.
- **The p235 drift pin:** the older apply script's embedded guard body must stay code-identical to the schema's §11e body — both P282 arms synced into it.
- **The partial-index anchor:** my stamp-trigger insertion anchored on uq_gst_return_f5_f8_period's own ON-line (a PARTIAL index whose WHERE rides the next line) — the fresh load broke; the index restored whole, the fresh load clean (0 errors on a scratch DB).
- **The code-quality rows my own new code tripped:** the naive date.today() (→ dj_tz.localdate()), the broad except Exception (→ the typed LedgerSGException), the atomic-error lint (a .delete() preceding a typed raise — the dead post-delete check removed), the unused imports, the TC001-class import sort.
- My own probe residue (again): a committed 2019 FILED return from a mid-wave debug probe polluted the c9 inventory — purged through the wave's own purge path (the honest irony).

## The gates

pytest **4792** (4766 + 26; 0 failed 0 skipped) · vitest holds **1381** (168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.95 → v1.2.96** · census holds **48/157** · **e2e:full 86/86 (6.4m — the 47th consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6259**.

## The corpus re-pin

The manifest (backend 4792 · badge 6259 · the P282 note · session_570) · CHANGELOG 3.104.0 · AGENTS 3.104.0 + the count rows + Total Passing 6,259 · CLAUDE 2.189.0 · README badge + standing gate + database row + the expected-output comment · TESTING.md · the backend README (schema row v1.2.96) + BACKEND_STATUS · the PAD · the poster (13 surfaces) · both sandbox SKILLs + the hostinger SKILL + the docker runner's expect-lines (4792/1381/86 at v1.2.96) + the z-summary's P282 upstream row + session pointer · DEPLOYMENT's ladder v1.2.96 row · the API guide's P282 Addendum (the operator-shell purge + the read-only retention surfaces) · 5 screenshots.
