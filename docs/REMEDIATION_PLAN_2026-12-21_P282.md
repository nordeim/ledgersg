# REMEDIATION PLAN — P282 (2026-12-21, session 570): the retention policy's completion — the ORM RESTRICT mirror + the statutory floor

> **The register's oldest standing row, completed.** Report 2's
> **LSG26-M05** (five-year retention vs cascade delete): the P278
> wave landed the STATUTORY arm (the v1.2.92 rung — ten FKs flipped
> `ON DELETE CASCADE → ON DELETE RESTRICT` at the DB level; "an org
> with live statutory records refuses deletion"), but the LEDGER
> FAMILIES' own retention policy stayed REGISTERED ("a product
> decision"). This wave completes it — and this wave's own re-audit
> of the P278–P281 changes found the gap that makes it urgent:
>
> **The ORM mirror never landed.** `common/models.py`'s
> `TenantModel.org` still declares `on_delete=models.CASCADE`, and
> the statutory models' own return/document FKs likewise. Django's
> deletion collector follows the MODEL's declaration: it deletes the
> children first, in Python, then the parent — the children are
> already gone when the parent's DELETE statement runs, so the DB
> RESTRICT the P278 rung added **never fires on any Django-driven
> delete**. LSG26-M05's exact scenario — "a privileged hard delete
> erases coverage/transmission evidence before the statutory
> retention floor" — is alive today on the ORM path (any management
> shell, any test, any future cleanup job that calls `org.delete()`
> or `ret.delete()` cascades the statutory evidence silently).

## §0 The inputs and the validation pass

| Input | Class | The validated disposition |
| --- | --- | --- |
| The P281 register (`docs/P281_session568_completion_report.md`, re-read in full) | Register | The z-mirror (the owner's, no feedback) and Django 6.1 (skipped per instruction) stay REGISTERED. The turnover monitor + the cohort/transaction-date ruling stay REGISTERED (tax-owner rulings). The IRAS-exception policy beyond F7, the bounded-batch row (0.31s at 1k), the normalized child-table composition alternative stay REGISTERED. The GitHub metadata rows stay REGISTERED (the branch-protection ask — an owner's repo-settings action). **The ledger families' retention policy — TAKEN (the headline).** |
| The 8 independent audit reports | Re-audit | No new findings beyond the register; LSG26-M05's recommended fix — "prohibit hard deletion of statutory organisations/returns; introduce retention-aware archival/legal hold, RESTRICT where appropriate, and a separately authorised purge only after the retention floor and legal-hold checks. **Test owner-role cascades, not merely app-role grants**" — is this wave's shape. |
| The P278–P281 diff surfaces | This wave's own re-audit (the standing instruction) | **The ORM mirror gap found** (the headline). The P279 effective-set handling consistent (build + position both read ACTIVE only); the P280/P281 classification + composition agree by construction (the invoicing family's own `chk_total_consistency` makes the lines-vs-totals disagreement DB-impossible); the dialog's review rendering guarded. |
| The P281 tree's own gates | Baseline | pytest 4766 / vitest 1381 / e2e 86 (the 46th mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy 3428 / schema v1.2.95 / census 48/157 / badge 6233 — re-measured before any change. |

## §1 The remediation waves (executed in this order)

### Wave A — the ORM RESTRICT mirror (the audit's find, RED-first)

- **A1 (the RED lane):** `apps/backend/tests/security/test_retention_orm_mirror_p282.py` — (a1) an owner-role `org.delete()` with live coverage rows raises `ProtectedError` (the statutory evidence never cascades through the ORM); (a2) the same for the transmission-log path (an org with a transmission log refuses deletion); (a3) a `GSTReturn` delete with coverage rows raises `ProtectedError`; (a4) a `ret.delete()` with settlement allocations / retained assets raises `ProtectedError`; (a5) the document path (a `Contact`-style RESTRICT precedent exists; the transmission log's `document_id` FK mirrors); (a6) the honest negative — a NON-statutory tenant family (a contact) still cascades (the org's own lifecycle for non-statutory data is unchanged); (a7) the org deletion with NO statutory rows succeeds (the RESTRICT is the live-records guard, never a blanket refusal).
- **A2 (the flip):** the six statutory models redeclare the ten P278 FKs with `on_delete=models.PROTECT` — `GSTReturn.org`, `InvoiceDocument.org`, `PeppolTransmissionLog.org + .document`, `RetainedAsset.org + .return`, `GSTSettlementAllocation.org + .return`, `InvoiceNowCoverageDocument.org + .gst_return`. **The `TenantModel` base stays CASCADE** (the non-statutory tenant families keep the org lifecycle); the statutory models override the inherited field at their own level (the Django abstract-inheritance replacement).

### Wave B — the statutory floor (schema rung v1.2.95 → v1.2.96, RED-first)

- **B1 (the RED lane):** `apps/backend/tests/gst/test_retention_floor_p282.py` — (b1) a return's `retention_until` is the period end + five years (the stamp, derived — never writable); (b2) a hard `DELETE` of a return before its floor is refused (the DB trigger, the honest error naming the doctrine); (b3) a return past its floor is deletable ONLY through the authorised purge path (the raw delete still refused without the carve-out); (b4) the `legal_hold` flag blocks even a past-floor purge; (b5) the columns exist (the rung's probe).
- **B2 (the rung v1.2.96):** `gst."return"` gains `retention_until DATE` (a BEFORE INSERT OR UPDATE trigger derives it from `period_end + interval '5 years'` — the IRAS five-year record-keeping doctrine, never a writable value) + `legal_hold BOOLEAN NOT NULL DEFAULT FALSE` (the owner's hold); a BEFORE DELETE trigger refuses the raw delete where `retention_until > now() OR legal_hold`, with the documented carve-out for the authorised purge path (the session setting `app.retention_purge`, the manual-immutable trigger's own pattern).

### Wave C — the authorised purge path (LSG26-M05's own remedy, RED-first)

- **C1 (the service + the command, the break-glass idiom):** `apps/core/management/commands/retention_purge_admin.py` — **dry-run by default** (`--list` inventories the purge-eligible returns: past floor, not held, FILED); `--purge --return <uuid> --as-user <op> --commit` performs the single-return purge: the checks (the floor, the hold, the FILED status — a DRAFT return is never purged), the ordered children-first delete (the coverage rows, the allocations, the retained assets — the PROTECT mirror demands the order), the `AuditEventLog.emit` CRITICAL row (the P126 doctrine: an unauditable privileged mutation does not happen), and the honest nonzero-exit refusals.
- **C2 (the lane):** the refusals (a before-floor return, a held return, a draft return, an unknown uuid), the dry-run default (no write without `--commit`), the successful purge (the children gone first, the audit row landed, the return gone), and **the owner-role cascade lane** (LSG26-M05's own ask: the tests run at the owner-role level — `org.delete()` refused with live statutory rows at ANY grant level).

## §2 The P281 REGISTERED items — the re-validation ledger

| P281 REGISTERED item | This wave's disposition |
| --- | --- |
| The ledger families' retention policy | **TAKEN — the headline** (the ORM mirror + the floor + the authorised purge). |
| The bounded-batch reconciliation at SCALE | REGISTERED; the 10k measurement rides this wave's fallout window if the gates leave room, else stays REGISTERED. |
| The statutory turnover monitor; the cohort/transaction-date ruling | Still REGISTERED (tax-owner rulings — not mine to default). |
| The IRAS-exception policy beyond F7; the normalized child-table composition; the GitHub branch-protection rows | Still REGISTERED (the product row / the alternative shape / the owner's repo-settings action). |
| z-mirror; Django 6.1 | The owner's / skipped. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **PROTECT, not RESTRICT, at the ORM level:** Django's `PROTECT` is the ORM's own RESTRICT mirror (raises `ProtectedError` before any statement runs). The DB constraints (P278) stay the raw-SQL guard; the model declarations guard every ORM path. Both layers compose: PROTECT catches the parent-with-children delete; the floor trigger (Wave B) catches the childless-return delete.
2. **The `TenantModel` base stays CASCADE:** the P278 rung flipped exactly ten FKs (the statutory families); the non-statutory tenant data (contacts, bank accounts, payments — the org's own lifecycle data) keeps the cascade. Flipping the base would refuse org deletion for ANY tenant row — a blanket refusal the P278 doctrine never asked for.
3. **`retention_until` is derived, never writable:** a BEFORE INSERT OR UPDATE trigger computes `period_end + 5 years` (the DB-level guarantee, the manual-immutable trigger's pattern) — an app-side stamp could drift or be skipped by a raw insert; the derived column cannot.
4. **The purge is per-return, never bulk:** the authorised purge takes one return at a time (`--purge --return <uuid>`) — the break-glass family's own one-action-per-invocation doctrine. A bulk sweep (the "cleanup job" LSG26-M05 warns about) is exactly the shape the register refuses.
5. **The FILED status is a purge precondition:** a DRAFT return is never purged (it may still be filed — the evidence is not yet complete); the purge acts only on the terminal evidence.

## §4 The gates after (the wave's own acceptance)

pytest **4766 → ~4781** (the three lanes' ~15 rows, less any re-aimed fallout) · vitest **holds 1381** (no web surface this wave) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.95 → v1.2.96** (two columns + three triggers — census-neutral: columns and triggers add no table, no policy — HOLDS 48/157) · e2e holds **86** · the corpus re-pin rides the measured counts.
