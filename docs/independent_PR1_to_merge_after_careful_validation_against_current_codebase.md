# Validation Plan and Pull Request — LedgerSG Audit Findings

**Validated against:** `https://github.com/nordeim/ledgersg`, branch `main`, raw source fetched **2026-12-19**
**Important re-baseline:** The audit reports targeted **P250 / schema v1.2.85**. Current `main` is already at **schema banner v1.2.87** and contains **P257** fixes in `coverage_service.py`. Several findings are therefore stale or partially fixed. This PR is a **delta against current `main`**, not against P250.

---

## 1. Validation Plan

### 1.1 Method

Static source inspection only — **no test suite was executed**. Each claim was checked by opening the exact file on `main` and reading the current code path, then classifying it as:

| Status | Meaning |
|---|---|
| **Confirmed** | Current code still exhibits the claimed behaviour |
| **Partially fixed** | A later sprint changed part of the code, but a residual issue remains |
| **Fixed** | Current code no longer exhibits the claim |
| **Not validated** | Out of scope for this pass / insufficient source evidence |

### 1.2 Files examined

| File | Purpose |
|---|---|
| `apps/backend/config/settings/base.py` | `REST_FRAMEWORK`, `BrowsableAPIRenderer` |
| `apps/backend/config/settings/production.py` | Production overrides / boot guards |
| `apps/backend/common/db/backend/base.py` | `get_new_connection` DDL fallback |
| `apps/backend/apps/peppol/services/coverage_service.py` | Deadline, supply type, channel, declaration |
| `apps/backend/apps/peppol/models.py` | `InvoiceNowCoverageDocument` constraints |
| `apps/backend/apps/banking/services/reconciliation_service.py` | `reconcile()`, `import_csv()` |
| `apps/backend/apps/core/models/bank_transaction.py` | Bank transaction model constraints |
| `apps/backend/pyproject.toml` | Django version pin |
| `apps/web/package.json` | Next.js / eslint-config-next pins |
| GitHub repository description | `"100% secure"` claim |

### 1.3 Reproduction commands (to be run in CI)

```bash
# Backend settings validation
DJANGO_SETTINGS_MODULE=config.settings.production \
  python -c "from django.conf import settings; print(settings.REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'])"

# Static DDL gate
rg -n "CREATE SCHEMA|GRANT USAGE" apps/backend/common/db/backend/base.py

# Targeted test suites (paths to be confirmed against the repo's pytest layout)
pytest apps/peppol/tests/ -k "coverage"
pytest apps/banking/tests/ -k "reconcil"
pytest apps/backend/config/settings/tests/ -k "production"
```

---

## 2. Validation Results Matrix

| ID | Claim | Current code evidence | Status | Severity |
|---|---|---|---|---|
| **F-1** | `BrowsableAPIRenderer` remains in production | `base.py` sets `DEFAULT_RENDERER_CLASSES = [DecimalSafeJSONRenderer, BrowsableAPIRenderer]`; `production.py` contains **no `REST_FRAMEWORK` override** (full-text scan returned zero matches) | **Confirmed** | Low / P1 |
| **F-2** | DB backend falls back to `CREATE SCHEMA` + `GRANT … TO PUBLIC` | `get_new_connection()` catches **any** exception, reconnects without `search_path`, executes `CREATE SCHEMA IF NOT EXISTS …` and `GRANT USAGE ON SCHEMA … TO PUBLIC` | **Confirmed** | Low–Medium / P0 |
| **A01** | Binary supply classification | P257 added line-tax-code logic, but still conflates **zero-rated** (`is_gst_charged=True`, `rate=0`) with **exempt** (`is_gst_charged=False`) because the loop only sets `gst_charged_any` when `rate > 0`. Auto path also never returns `OUT_OF_SCOPE` | **Partially fixed** | Medium |
| **A02** | Failed/pending Peppol attempts classified as non-Peppol | `transmissions` is built only from `status__in={"DELIVERED"}`; `channel = "PEPPOL" if transmission else "NON_PEPPOL"` | **Confirmed** | Medium–High |
| **A03** | Concurrent duplicate declaration race | `declare_document()` does a pre-check `filter().first()` then `.create()` with no `IntegrityError` handling. A DB unique constraint exists on `(org, gst_return, direction, document_type, document_ref)` | **Confirmed** (typed error missing) | Medium |
| **A04/A07** | "Append-only" evidence is mutable; cascade risk | `InvoiceNowCoverageDocument` has `updated_at`, mutable fields, and `on_delete=models.CASCADE` on `org` and `gst_return`; `build_coverage_ledger` uses `update_or_create()` | **Confirmed** | Medium |
| **A05** | Manual vs automatic deadline inconsistency | P257 added the statutory pair at/after filing. Pre-filing estimate still differs: auto uses `doc.due_date`, manual uses `document_date`. `_earlier_of` docstring says NULL falls back to issue date, but code returns `filing_due` | **Partially fixed** | Medium |
| **A06** | Declaration validation distributed / incomplete | `declare_document()` validates direction, date, amounts, channel, supply type. It does **not** require `exclusion_reason` for exclusions, and does not validate GST-amount consistency against supply type | **Confirmed** | Medium |
| **A08** | `reconcile()` accepts unexplained S$1.00 variance | `tolerance = Decimal("1.00")`; if diff ≤ tolerance, both rows are marked reconciled with **no adjustment journal** | **Confirmed** | High |
| **A09** | CSV import SELECT-then-INSERT race | `existing = BankTransaction.objects.filter(**dedupe_filter).first()` then `create()`. `BankTransaction` model has **no unique constraint** on the dedupe identity; `external_id` is not unique | **Confirmed** | Medium |
| **Django** | `django==6.0.11` non-LTS, EOL Apr 2027 | Pinned in `pyproject.toml`. No downgrade to 5.2 recommended | **Confirmed** | Strategic |
| **Next** | `next ^16.4.6` vs `eslint-config-next 16.1.6` | `package.json` | **Confirmed** | Low |
| **Title** | Repository description claims `"100% secure"` | GitHub repo title/description | **Confirmed** | High (marketing) |
| **Dual auth seams** | Middleware + DRF both parse JWT | Not inspected in this pass | **Not validated** | — |
| **God modules / repo bloat** | `return_service.py` ~4,934 LOC; ~180 MB repo | Not inspected in this pass | **Not validated** | — |

---

# 3. Pull Request

```markdown
# fix(security, accounting): close validated P250 audit residuals on current main

## Summary

Re-validated the P250 audit findings against `main` at schema v1.2.87 (2026-12-19).
P257 already fixed parts of A01/A05; this PR closes the **confirmed residuals**:

- F-1: remove `BrowsableAPIRenderer` from production
- F-2: remove the runtime `CREATE SCHEMA` / `GRANT … TO PUBLIC` fallback
- A01: stop conflating zero-rated with exempt supplies
- A02: track Peppol channel independently from delivery outcome
- A03: translate duplicate-declaration races into the typed error
- A05: unify the pre-filing deadline source and correct `_earlier_of`
- A06: require exclusion reasons and enforce GST/supply-type consistency
- A07: never let the source build overwrite a manual declaration
- A08: require exact amounts in `reconcile()`
- A09: add a DB-backed import identity for CSV bank imports
- Django 6.0 → 6.1.x; Next.js / eslint-config-next alignment
- Remove `"100% secure"` from the repository description

## Evidence

Static inspection of `main` on 2026-12-19. No test suites were executed in
this validation pass. Every "before" snippet below is the current code.

## Changes

### FIX-1 — production renderer hardening

**File:** `apps/backend/config/settings/production.py`

`base.py` sets `BrowsableAPIRenderer`; `production.py` has no `REST_FRAMEWORK`
override. Rebinding the renderer list removes the HTML/template surface from
the API-only production profile.

```python
# after the existing CONTENT_SECURITY_POLICY rebind

# P258: the API is JSON-only in production. The Browsable API's HTML surface,
# template execution, and content-negotiation branch are unnecessary attack
# surface for an API-only backend.
REST_FRAMEWORK = {  # type: ignore[no-redef]
    **REST_FRAMEWORK,
    "DEFAULT_RENDERER_CLASSES": [
        "common.renderers.DecimalSafeJSONRenderer",
    ],
}
```

**Test** (`apps/backend/config/settings/tests/test_production_renderers.py`):

```python
def test_production_renderers_exclude_browsable():
    from config.settings import production

    renderers = production.REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"]
    assert "rest_framework.renderers.BrowsableAPIRenderer" not in renderers
```

---

### FIX-2 — remove runtime DDL from the DB backend

**File:** `apps/backend/common/db/backend/base.py`

The current `get_new_connection()` catches **any** exception and attempts
`CREATE SCHEMA IF NOT EXISTS …` plus `GRANT USAGE ON SCHEMA … TO PUBLIC`.
This masks real connection errors and violates the SQL-First / least-privilege
doctrine. Schema creation belongs to the deploy/bootstrap path.

```python
def get_new_connection(self, conn_params: dict[str, Any]) -> Any:
    """Create a new connection.

    Schema creation is a deploy-time concern (bootstrap script / management
    command), never a request-time fallback. A connection error must surface
    as a connection error, not trigger DDL with a broader role.
    """
    return super().get_new_connection(conn_params)
```

**Test** (`apps/backend/common/db/tests/test_backend_no_runtime_ddl.py`):

```python
from pathlib import Path
from common.db.backend import base


def test_db_backend_contains_no_runtime_ddl():
    source = Path(base.__file__).read_text(encoding="utf-8")
    assert "CREATE SCHEMA" not in source
    assert "GRANT USAGE" not in source
```

---

### FIX-3 — exact matching in `reconcile()`

**File:** `apps/backend/apps/banking/services/reconciliation_service.py`

Tolerance belongs in `suggest_matches()` only. Automatic reconciliation must
not mark two records as reconciled when an unexplained variance remains.
Bank fees, rounding, and FX differences require an explicit adjustment journal.

```python
# replace the tolerance block in reconcile()

if transaction_obj.amount != payment.amount:
    raise ValidationError(
        f"Amount mismatch: Transaction ({transaction_obj.amount}) vs "
        f"Payment ({payment.amount}). Reconciliation requires an exact "
        "match; use suggest_matches() for tolerant candidates and post an "
        "explicit adjustment journal for bank fees or rounding differences."
    )
```

`unreconcile()` and `suggest_matches()` remain unchanged.

**Test** (`apps/banking/tests/test_reconciliation_exact.py`):

```python
def test_reconcile_rejects_one_cent_difference(...):
    with pytest.raises(ValidationError, match="exact match"):
        ReconciliationService.reconcile(..., amount_difference=Decimal("0.01"))


def test_reconcile_accepts_exact_match(...):
    result = ReconciliationService.reconcile(...)
    assert result.is_reconciled is True
```

---

### FIX-4 — separate zero-rated from exempt in `_supply_type()`

**File:** `apps/backend/apps/peppol/services/coverage_service.py`

The P257 loop only sets `gst_charged_any` when `rate > 0`, so a zero-rated line
(`is_gst_charged=True`, `rate=0`) is currently classified `EXEMPT`. It also
never returns `OUT_OF_SCOPE` on the automatic path.

```python
def _supply_type(doc: Any) -> str:
    net_gst = doc.gst_total or Decimal("0")
    if net_gst > 0:
        return "STANDARD_RATED"

    lines = list(doc.lines.all()) if hasattr(doc, "lines") else []
    present_codes = [
        getattr(line, "tax_code", None)
        for line in lines
        if getattr(line, "tax_code", None) is not None
    ]

    if present_codes:
        # A supply is exempt only when every coded line is explicitly
        # non-GST-charged. A zero-rated line is GST-charged at 0%.
        if all(not getattr(code, "is_gst_charged", True) for code in present_codes):
            return "EXEMPT"

        gst_charged = [
            code for code in present_codes if getattr(code, "is_gst_charged", False)
        ]
        if gst_charged:
            rates = [
                getattr(code, "rate", None) or Decimal("0")
                for code in gst_charged
            ]
            if all(rate == 0 for rate in rates):
                return "ZERO_RATED"
            return "STANDARD_RATED"

    supply_class = (getattr(doc, "supply_class", "STANDARD") or "STANDARD").upper()
    if supply_class == "OUT_OF_SCOPE":
        return "OUT_OF_SCOPE"
    if supply_class in {
        "IMPORTED_SERVICE",
        "IMPORTED_LVG",
        "REMOTE_SERVICE",
        "LVG",
    }:
        return "ZERO_RATED"

    # Zero tax with no line evidence: the conservative fallback.
    return "ZERO_RATED"
```

**Test** (`apps/peppol/tests/test_coverage_supply_type.py`):

```python
def test_zero_rated_line_is_not_exempt(...):
    assert _supply_type(zero_rated_doc) == "ZERO_RATED"


def test_all_non_gst_charged_lines_are_exempt(...):
    assert _supply_type(exempt_doc) == "EXEMPT"


def test_out_of_scope_supply_class(...):
    assert _supply_type(out_of_scope_doc) == "OUT_OF_SCOPE"
```

---

### FIX-5 — Peppol channel independent of delivery outcome

**File:** `apps/backend/apps/peppol/services/coverage_service.py`

The current code only reads `DELIVERED` transmissions when deriving the channel.
A failed or pending Peppol attempt is therefore recorded as `NON_PEPPOL`.
Channel identity must come from **any** attempt; submission evidence still
comes only from delivered attempts.

```python
# channel identity: any attempt means the document was sent via Peppol
channel_by_document: dict[Any, str] = {}
for log_row in PeppolTransmissionLog.objects.filter(org=org).order_by(
    "transmitted_at"
):
    channel_by_document[log_row.document_id] = "PEPPOL"

# evidence: only delivered attempts carry the IRAS submission reference
transmissions = {
    log_row.document_id: log_row
    for log_row in PeppolTransmissionLog.objects.filter(
        org=org, status__in=_TRANSMITTED_STATUSES
    ).order_by("transmitted_at")
}

# inside the document loop
channel = channel_by_document.get(doc.id, "NON_PEPPOL")
transmission = transmissions.get(doc.id)
```

**Test** (`apps/peppol/tests/test_coverage_channel.py`):

```python
def test_failed_peppol_attempt_keeps_peppol_channel(...):
    row = build_coverage_ledger(...)
    assert row.channel == "PEPPOL"
    assert row.evidence_ref is None
```

---

### FIX-6 — translate duplicate-declaration races

**File:** `apps/backend/apps/peppol/services/coverage_service.py`

The pre-check plus insert is a TOCTOU window. The unique constraint protects
data integrity, but the losing concurrent request currently gets an
`IntegrityError` → HTTP 500 instead of the documented typed duplicate error.

```python
from django.db import IntegrityError, transaction  # add IntegrityError

# replace the .create() call in declare_document()
try:
    with transaction.atomic():
        row = InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=gst_return,
            direction=direction,
            channel=channel,
            document_type=document_type,
            document_ref=document_ref,
            document_date=document_date,
            counterparty_name=str(
                payload.get("counterparty_name", "Unknown counterparty")
            ),
            counterparty_uen=payload.get("counterparty_uen") or None,
            supply_type=supply_type,
            net_amount=net_amount,
            gst_amount=gst_amount,
            deadline=deadline,
            submitted_at=submitted_at,
            evidence_ref=payload.get("evidence_ref") or None,
            exclusion_reason=payload.get("exclusion_reason") or None,
            created_by=user,
        )
except IntegrityError as exc:
    raise CoverageError(
        "A ledger row for this document already exists in the period's "
        "coverage (the unique identity: org + period + direction + type + "
        "reference).",
        code="coverage_duplicate_document",
    ) from exc
```

**Test** (`apps/peppol/tests/test_coverage_declare_race.py`):

```python
def test_concurrent_duplicate_declaration_returns_typed_error(...):
    with pytest.raises(CoverageError) as exc_info:
        declare_document(...)
    assert exc_info.value.code == "coverage_duplicate_document"
```

---

### FIX-7 — manual-declaration domain validation

**File:** `apps/backend/apps/peppol/services/coverage_service.py`

After parsing `supply_type` and the amounts, enforce the invariants that
currently depend on the API serializer or the database.

```python
# after supply_type validation and after net_amount / gst_amount parsing
if supply_type == "OUT_OF_SCOPE" and not (
    payload.get("exclusion_reason") or ""
).strip():
    raise CoverageError(
        "An OUT_OF_SCOPE declaration requires a non-empty exclusion_reason.",
        code="coverage_exclusion_reason_required",
    )

if supply_type != "STANDARD_RATED" and gst_amount != Decimal("0"):
    raise CoverageError(
        "GST amount must be zero for a non-standard-rated supply.",
        code="coverage_gst_not_allowed",
    )

if supply_type == "STANDARD_RATED" and gst_amount < Decimal("0"):
    raise CoverageError(
        "GST amount cannot be negative for a standard-rated supply.",
        code="coverage_invalid_gst_amount",
    )
```

**Test** (`apps/peppol/tests/test_coverage_declaration_validation.py`):

```python
def test_out_of_scope_without_reason_is_rejected(...):
    with pytest.raises(CoverageError) as exc_info:
        declare_document(...)
    assert exc_info.value.code == "coverage_exclusion_reason_required"


def test_exempt_supply_with_gst_is_rejected(...):
    ...
```

---

### FIX-8 — preserve manual declarations from the source build

**File:** `apps/backend/apps/peppol/services/coverage_service.py`

`build_coverage_ledger()` uses `update_or_create()` keyed on the ledger
identity. A manual declaration with the same `document_ref` as a source
document can be silently overwritten on the next F5 compute. Manual evidence
must be owned by the declaration path, not the source rebuild.

```python
# inside the document loop, before update_or_create
existing = InvoiceNowCoverageDocument.objects.filter(
    org=org,
    gst_return=gst_return,
    direction=direction,
    document_type=ledger_type,
    document_ref=doc.document_number,
).first()

if existing is not None and existing.source_document_id is None:
    # A manual declaration owns this identity; the source build must not
    # overwrite it.
    logger.info(
        "Coverage build skipped manual row: org=%s return=%s ref=%s",
        org.id,
        gst_return.id,
        doc.document_number,
    )
    rows.append(existing)
    continue
```

**Test** (`apps/peppol/tests/test_coverage_manual_preservation.py`):

```python
def test_build_does_not_overwrite_manual_declaration(...):
    manual = declare_document(...)
    build_coverage_ledger(...)
    manual.refresh_from_db()
    assert manual.evidence_ref == original_evidence
    assert manual.channel == original_channel
```

---

### FIX-9 — DB-backed import identity for CSV bank imports

**Files:** `apps/backend/database_schema.sql` (new rung), `reconciliation_service.py`

The import path currently does `SELECT` then `INSERT`. Two simultaneous
imports of the same statement can both pass the check. The schema already has
`external_id`; use it, falling back to the bank reference, and let a partial
unique index adjudicate races.

**Schema rung (v1.2.88):**

```sql
-- §15: bank transaction import identity
-- The application role must not create this index at runtime; it is a
-- deploy-time rung like every other schema change.
CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_transaction_import_ref
    ON banking.bank_transaction (
        bank_account_id,
        transaction_date,
        amount,
        COALESCE(
            NULLIF(btrim(external_id), ''),
            NULLIF(btrim(reference), '')
        )
    )
    WHERE COALESCE(
        NULLIF(btrim(external_id), ''),
        NULLIF(btrim(reference), '')
    ) IS NOT NULL;
```

Rows without an external ID or reference keep the existing application-level
dedupe (description fallback); the DB index covers the identity-bearing case.

**Service:**

```python
from django.db import IntegrityError  # add

# replace the create block in import_csv()
try:
    with transaction.atomic():
        BankTransaction.objects.create(...)
    imported += 1
except IntegrityError as exc:
    duplicates.append(
        f"Row {row_num}: duplicate import identity "
        f"({transaction_date} {amount} {reference or external_id})"
    )
    skipped += 1
except Exception as exc:  # noqa: BLE001 — per-row contract
    errors.append(f"Row {row_num}: {exc}")
    skipped += 1
```

**Pre-flight check before merging** (the index will fail if existing duplicate
rows share the identity):

```sql
SELECT bank_account_id, transaction_date, amount,
       COALESCE(NULLIF(btrim(external_id), ''), NULLIF(btrim(reference), '')) AS ident,
       count(*)
FROM banking.bank_transaction
WHERE COALESCE(NULLIF(btrim(external_id), ''), NULLIF(btrim(reference), '')) IS NOT NULL
GROUP BY 1,2,3,4
HAVING count(*) > 1;
```

**Test** (`apps/banking/tests/test_import_identity.py`):

```python
def test_concurrent_duplicate_import_is_reported_not_inserted(...):
    # simulate the second insert hitting the unique index
    result = ReconciliationService.import_csv(...)
    assert result["imported"] == 0
    assert any("duplicate import identity" in d for d in result["duplicates"])
```

---

### FIX-10 — deadline source consistency (A05 residual)

**File:** `apps/backend/apps/peppol/services/coverage_service.py`

The statutory pair already wins at/after filing (P257). The residual is the
pre-filing estimate: automatic rows use `doc.due_date`, manual rows use
`document_date`, and `_earlier_of`'s docstring does not match its code.

```python
def _earlier_of(doc_due: date | None, filing_due: date) -> date:
    """Pre-filing estimate: the earlier of the document's due date and the
    filing due date.

    A NULL due date cannot be compared; the filing due date stands as the
    conservative estimate. Once the return is filed, the statutory pair
    (actual filing date vs filing due date) replaces this estimate.
    """
    if doc_due is None:
        return filing_due
    return min(doc_due, filing_due)
```

In `declare_document()`, accept an explicit due date instead of overloading
`document_date`:

```python
raw_due = str(payload.get("document_due_date") or raw_date).strip()
try:
    document_due = date.fromisoformat(raw_due)
except (TypeError, ValueError):
    raise CoverageError(
        "The document_due_date must be an ISO date (YYYY-MM-DD).",
        code="coverage_invalid_document_due_date",
    ) from None

deadline = _coverage_deadline(gst_return, document_due)
```

**Test:**

```python
def test_manual_deadline_uses_explicit_due_date(...):
    row = declare_document(..., document_due_date="2027-01-15")
    assert row.deadline == expected_earlier_of("2027-01-15", filing_due)
```

---

### FIX-11 — Django 6.0 → 6.1.x (forward, not backward)

**File:** `apps/backend/pyproject.toml`

Do **not** downgrade to 5.2 LTS. Move to the current 6.1 series now, then to
6.2 LTS when it lands in April 2027.

```toml
"django==6.1.4",  # pin the latest 6.1.x patch at merge time
```

```toml
"Framework :: Django :: 6.1",
```

Note: confirm `django-stubs` compatibility with 6.1 in the same dependency
refresh; the current `django-stubs==5.2.9` pin may need a bump.

---

### FIX-12 — Next.js / eslint-config-next alignment

**File:** `apps/web/package.json`

```json
"next": "^16.5.3",
```

```json
"eslint-config-next": "16.5.3",
```

Use the same `16.5.x` patch for both. Audit the lockfile for the December 2026
security patches before merging.

---

### FIX-13 — remove the `"100% secure"` claim

**Files:** GitHub repository description, `README.md`, `docs/CLAIMS_REGISTRY.md`

Replace the absolute claim with the scoped threat-model statement already used
in the README's own architecture section:

> "RLS-enforced tenant isolation with a trusted application role; see
> `SECURITY.md` for the threat model and known architectural limits."

Add a claims-registry row if the phrase remains anywhere, so the existing
claims gate fails on reintroduction.

---

## Test plan

```bash
# 1. Production renderer gate
DJANGO_SETTINGS_MODULE=config.settings.production \
  python -c "from django.conf import settings; \
  assert 'BrowsableAPIRenderer' not in str(settings.REST_FRAMEWORK)"

# 2. No runtime DDL gate
rg -n "CREATE SCHEMA|GRANT USAGE" apps/backend/common/db/backend/base.py \
  && exit 1 || true

# 3. Coverage / reconciliation suites
pytest apps/peppol/tests/ apps/banking/tests/ -q

# 4. Fresh DB + schema rung
createdb ledgersg_test
psql ledgersg_test -f apps/backend/database_schema.sql
pytest apps/backend/tests/ -k "schema or conformance" -q

# 5. Frontend
cd apps/web && npm ci && npm run typecheck && npm run lint
```

## Risk

- **FIX-3** changes reconciliation behaviour: previously accepted ≤S$1.00
  differences now require an explicit adjustment. This is the intended
  correctness fix but will surface previously auto-cleared cases.
- **FIX-9** adds a unique index; the pre-flight duplicate query must be run
  before applying the rung on an existing database.
- **FIX-11** Django 6.1 may require dependency bumps (stubs, third-party
  packages). Treat as its own PR if the diff is not green.
- **FIX-8** changes build semantics for manual rows; confirm no existing
  source-linked row relies on being overwritten by a manual declaration.

## Not included in this PR

The following findings were **not validated** in this pass and are out of
scope:

- Dual JWT authentication seams (middleware + DRF)
- `return_service.py` god-module decomposition
- Repository bloat / `skills/` separation
- Argon2id activation, dedicated JWT signing key
- PgBouncer pooling-mode runbook
- Backup/restore and load-test evidence
```
