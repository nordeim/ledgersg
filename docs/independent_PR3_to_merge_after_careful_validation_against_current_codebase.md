## Validation Verdict on `docs/PR-2.md`

**PR‑2 is substantially correct.** I re-validated its claims against the live repository at the **same pinned commit** (`7269e42050d75ff399ef0eb2fd09731d6b8cc0b9`, committed `2026-12-19T11:12:30Z`) using raw GitHub content and the GitHub API. No test suite was executed.

The core findings — F‑1, F‑2, A01–A09, N‑01–N‑10, and the R‑01/R‑02 refutations — **hold up against the current code**. The proposed patches are generally appropriate. A small number of **line references and file-size statements in PR‑2 are inaccurate**, but they do not change the substance of any finding. The updated PR below supersedes PR‑2 with corrected references and the validated snippets.

---

# PR‑3.md

```markdown
# PR-3 — Validation of `docs/PR-2.md` and final patch set (delta against live main)

Pinned commit:     7269e42050d75ff399ef0eb2fd09731d6b8cc0b9
Commit date:       2026-12-19T11:12:30Z
Validation date:   2026-12-19
Schema banner:     v1.2.87
Supersedes:        PR-2.md
Method:            static source inspection at the pinned SHA via raw GitHub
                   content and the GitHub API. No test suite executed.

## 0. Validation result

PR-2's substantive findings are confirmed. The following table records the
evidence actually observed at HEAD.

| ID | PR-2 claim | Observed at HEAD | Verdict |
|---|---|---|---|
| HEAD | `7269e42…` | API `commits/main`: `sha` `7269e42…`, `date` `2026-12-19T11:12:30Z` | Confirmed |
| Schema | v1.2.87 | `database_schema.sql` banner: `Version: 1.2.87` | Confirmed |
| Badge | 5,918 (4489/1343/86) | `README.md`: `5918 passing (backend 4489 · web 1343 · e2e 86)` | Confirmed |
| Description | `"100% secure"` | GitHub API `description` still contains it | Confirmed |
| Django | `6.0.11` | `pyproject.toml`: `django==6.0.11`; classifier `Django :: 6.0` | Confirmed |
| Next / eslint | `^16.4.6` / `16.1.6` | `package.json`: `"next": "^16.4.6"`, `"eslint-config-next": "16.1.6"` | Confirmed |
| F-1 | Browsable API in production | `base.py` lists `BrowsableAPIRenderer`; `production.py` has **zero** `REST_FRAMEWORK` occurrences | Confirmed |
| F-2 | Runtime DDL + `GRANT … TO PUBLIC` | `common/db/backend/base.py` `get_new_connection` bare `except Exception` → `CREATE SCHEMA` ×7 → `GRANT USAGE … TO PUBLIC` | Confirmed |
| A01 | Zero-rated conflated with exempt | `_supply_type` sets `gst_charged_any` only when `rate > 0`; a ZR line (`is_gst_charged=True`, `rate=0`) leaves `exempt_all=True` → returns `EXEMPT` | Confirmed |
| A01b | `OUT_OF_SCOPE` unreachable | `_supply_type` has no `OUT_OF_SCOPE` return; `InvoiceDocument.SUPPLY_CLASSES` has no `OUT_OF_SCOPE` member | Confirmed |
| A02 | Failed/pending Peppol → `NON_PEPPOL` | `_TRANSMITTED_STATUSES={"DELIVERED"}`; `channel = "PEPPOL" if transmission else "NON_PEPPOL"` | Confirmed |
| A03 | Duplicate-declaration race → 500 | `declare_document` pre-check `.first()` then `.create()`; no `IntegrityError` handler; model has `uq_invoicenow_coverage_document` | Confirmed |
| A04/A07 | Mutable "append-only" evidence | Model has `updated_at`; `source_document` is `SET_NULL`; `update_or_create` overwrites defaults | Confirmed |
| A05 | Deadline inconsistency | Auto uses `doc.due_date`; manual uses `document_date`; `_earlier_of` docstring claims issue-date fallback but code returns `filing_due` | Confirmed |
| A06 | Incomplete declaration validation | No `exclusion_reason` requirement; no GST/supply-type consistency; no length caps | Confirmed |
| A08 | S$1.00 tolerance in `reconcile()` | `tolerance = Decimal("1.00")`; both rows marked reconciled with no adjustment entry | Confirmed |
| A09 | CSV SELECT-then-INSERT race | `import_csv` filters then creates; `BankTransaction` model has no unique constraint on the dedupe identity | Confirmed |
| N-01 | `channel="OTHER"` accepted by service, rejected by model/DB | Service allows `{"PEPPOL","NON_PEPPOL","OTHER"}`; model `CHANNELS` has only `PEPPOL`, `NON_PEPPOL` | Confirmed |
| N-02 | Unbounded strings vs bounded columns | Service applies no cap; model has `document_ref` 50, `counterparty_name` 200, `counterparty_uen` 20, `evidence_ref` 100 | Confirmed |
| N-04 | `external_id` collected then ignored | `external_id` parsed and stored, but `dedupe_filter` uses `reference` else `description` | Confirmed |
| N-05 | N+1 in coverage build | `select_related("contact")` only; `doc.lines.all()` per document; `tax_code` per line | Confirmed |
| N-06 | PR-1 FIX-4's `OUT_OF_SCOPE` branch is dead | `InvoiceDocument.SUPPLY_CLASSES` = `STANDARD, IMPORTED_SERVICE, IMPORTED_LVG, REMOTE_SERVICE, LVG` | Confirmed |
| N-07 | Classification reads current code rate, not line snapshot | `_supply_type` uses `tax_code.rate`; `InvoiceLine.tax_rate` exists | Confirmed |
| N-08 | Period membership uses `issue_date`, not tax point | Build filters `issue_date`; `InvoiceDocument.tax_point_date` exists | Confirmed |
| N-09 | `filterwarnings` dead key | `pytest.ini` sets `-p no:warnings` and `filterwarnings = ignore::DeprecationWarning …` | Confirmed |
| N-10 | `source_document_id IS NULL` unsafe as manual discriminator | Model: `source_document = ForeignKey(..., on_delete=models.SET_NULL)` | Confirmed |
| R-01 | `reconcile()` might lack transaction | `@transaction.atomic()` present | Refuted (correctly) |
| R-02 | UPDATE policy without `WITH CHECK` is a re-tenancy hole | PostgreSQL reuses `USING` as `WITH CHECK` when omitted | Refuted (correctly) |

## 1. Corrections to PR-2 (references only; no substantive finding changed)

- **File sizes / line references are inaccurate in PR-2.**
  - `coverage_service.py` is **253 lines** at HEAD, not 540. `_supply_type` is at
    roughly lines 59–84 in the raw file; PR-2's `:113-165` does not match.
  - `reconciliation_service.py` is **224 lines**, not 560. `reconcile()` is at
    roughly line 140; PR-2's `:405-425` does not match.
  - `base.py`'s `BrowsableAPIRenderer` is at roughly line 225, not 358–361.
  - `package.json`'s `next` / `eslint-config-next` are at lines 26–27 and 36,
    not 46/72.
- **Schema line-level references were not independently opened** because the
  692 KB `database_schema.sql` could not be fetched beyond its header through
  the available tooling. The schema-dependent claims are nevertheless
  corroborated by the Django models:
  - `InvoiceNowCoverageDocument.CHANNELS` has only two values → N-01.
  - `source_document` is `SET_NULL` → N-10.
  - Column `max_length` values match N-02.
  - `uq_invoicenow_coverage_document` exists → A03.
  - `TaxCode` has no `supply_classification` column → RUNG-1 is genuinely new.
- All substantive findings and fix designs in PR-2 remain valid.

## 2. Updated PR body

The PR-2 fix snippets are accepted, with the corrections below. Only the
snippets that need adjustment or are most load-bearing are reproduced here;
the remaining fixes (FIX-1, FIX-5, FIX-7, FIX-8, FIX-11, FIX-12, FIX-13,
FIX-15) stand as written in PR-2.

### FIX-2 — Remove runtime DDL; keep the router contract honest

`common/db/backend/base.py` currently catches any exception and executes
`CREATE SCHEMA` + `GRANT … TO PUBLIC`. Replace `get_new_connection` with:

```python
def get_new_connection(self, conn_params: dict[str, Any]) -> Any:
    """Create a new connection. No DDL, ever.

    Schema creation is a deploy-time concern (the SQL-First rung ladder).
    PostgreSQL does NOT error on a search_path naming absent schemas --
    they are silently ignored. The removed fallback misreported credential,
    network and connection-limit errors as "missing schemas" and widened
    schema usage to PUBLIC.
    """
    return super().get_new_connection(conn_params)
```

Add a fail-closed boot check (`ledgersg.E097`) that probes the required
schemas. The test must be AST-based, not substring-based, so the docstring
above cannot false-positive:

```python
DDL_VERBS = ("CREATE SCHEMA", "GRANT ", "ALTER ", "DROP ")

def test_backend_executes_no_ddl():
    tree = ast.parse(pathlib.Path(base.__file__).read_text(encoding="utf-8"))
    offenders = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                and node.func.attr == "execute":
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    if any(v in arg.value.upper() for v in DDL_VERBS):
                        offenders.append((node.lineno, arg.value))
    assert offenders == []
```

### FIX-3 — Exact matching in `reconcile()`

Replace the tolerance block:

```python
if transaction_obj.amount != payment.amount:
    raise ValidationError(
        f"Amount mismatch: Transaction ({transaction_obj.amount}) vs "
        f"Payment ({payment.amount}). Automatic reconciliation requires an "
        "exact match. Use suggest_matches() for tolerant candidates and post "
        "an explicit adjustment for bank charges, rounding or FX differences."
    )
```

`suggest_matches()` keeps its default `Decimal("1.00")`. `reconcile()` already
has `@transaction.atomic()`; no transaction change is needed.

### FIX-4 — Correct supply classification

The current `_supply_type` conflates zero-rated with exempt. Replace the
line-classification loop with a class-set approach:

```python
def _supply_type(doc: Any) -> str:
    net_gst = doc.gst_total or Decimal("0")
    if net_gst > 0:
        return "STANDARD_RATED"

    classes: set[str] = set()
    for line in doc.lines.all():
        code = line.tax_code
        if not code.is_gst_charged:
            classes.add("EXEMPT")
            continue
        rate = line.tax_rate if line.tax_rate is not None else (code.rate or Decimal("0"))
        classes.add("STANDARD_RATED" if rate > 0 else "ZERO_RATED")

    if not classes:
        logger.warning(
            "coverage supply_type inferred without line evidence: doc=%s org=%s",
            getattr(doc, "id", None), getattr(doc, "org_id", None),
        )
        return "ZERO_RATED"

    if len(classes) > 1:
        logger.warning(
            "coverage supply_type spans multiple classes %s: doc=%s",
            sorted(classes), getattr(doc, "id", None),
        )
    for label in ("STANDARD_RATED", "ZERO_RATED", "EXEMPT"):
        if label in classes:
            return label
    return "ZERO_RATED"
```

`OUT_OF_SCOPE` remains **blocked** until the tax-code census is signed off.
Do not merge a guessed discriminator.

### FIX-6 — Typed duplicate on the declaration race

Wrap the create in a savepoint and translate the unique-constraint violation:

```python
try:
    with transaction.atomic():
        row = InvoiceNowCoverageDocument.objects.create(...)
except IntegrityError as exc:
    diag = getattr(getattr(exc, "__cause__", None), "diag", None)
    if getattr(diag, "constraint_name", None) == "uq_invoicenow_coverage_document":
        raise CoverageError(
            "A ledger row for this document already exists in the period's "
            "coverage (org + period + direction + type + reference).",
            code="coverage_duplicate_document",
        ) from exc
    raise CoverageError(
        "The declaration violates a coverage-ledger integrity rule.",
        code="coverage_declaration_invalid",
    ) from exc
```

### FIX-9 — Bank import identity (service and index must agree)

The service currently ignores `external_id`. Change the dedupe identity
precedence to `external_id > reference > description`, keeping the two
namespaces separate:

```python
from django.db.models import Q

base_ident = {
    "org_id": org_id,
    "bank_account": bank_account,
    "transaction_date": transaction_date_parsed,
    "amount": amount,
}
ext = external_id[:100].strip()
ref = reference[:100].strip()
if ext:
    ident_q = Q(external_id=ext)
elif ref:
    ident_q = Q(reference=ref)
else:
    ident_q = Q(description=description[:500])
existing = BankTransaction.objects.filter(ident_q, **base_ident).first()
```

Add an `IntegrityError` branch before the generic per-row handler. The schema
rung (RUNG-3) must create two partial unique indexes, with `org_id` included:

```sql
CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_external_identity
    ON banking.bank_transaction
       (org_id, bank_account_id, transaction_date, amount, btrim(external_id))
    WHERE external_id IS NOT NULL AND btrim(external_id) <> '';

CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_reference_identity
    ON banking.bank_transaction
       (org_id, bank_account_id, transaction_date, amount, btrim(reference))
    WHERE (external_id IS NULL OR btrim(external_id) = '')
      AND reference IS NOT NULL AND btrim(reference) <> '';
```

Run the duplicate pre-flight queries before applying the rung.

### FIX-10 — Preserve manual evidence with an explicit provenance column

Do **not** infer manual rows from `source_document_id IS NULL`; that FK is
`SET_NULL`. RUNG-2 adds `is_manual BOOLEAN NOT NULL DEFAULT FALSE`. The build
then checks:

```python
existing = InvoiceNowCoverageDocument.objects.filter(
    org=org, gst_return=gst_return, direction=direction,
    document_type=ledger_type, document_ref=doc.document_number,
).first()
if existing is not None and existing.is_manual:
    logger.info(
        "coverage build preserved manual declaration: org=%s return=%s ref=%s",
        org.id, gst_return.id, doc.document_number,
    )
    rows.append(existing)
    continue
```

Backfill `is_manual` only after reviewing `source_document_id IS NULL AND
created_by_id IS NOT NULL` rows.

### FIX-14 — Withdraw the absolute security claim

The live GitHub description still says `"100% secure"`. Replace it with:

> IRAS-oriented double-entry accounting for Singapore SMBs — InvoiceNow/Peppol
> coverage ledger, RLS-enforced tenant isolation with a trusted application
> role. See SECURITY.md for the threat model and registered architectural limits.

Add a tracked-surface gate that fails on `100%\s*secure` and extend the claims
registry to cover repo metadata and badges.

## 3. Merge gates

1. Every finding reproduced at `7269e42` with a RED test that fails for the
   stated reason.
2. FIX-4b and RUNG-1 input-code values signed off by a Singapore CA / GST
   specialist.
3. All pre-flight queries run; duplicates and residuals adjudicated, not
   auto-deleted.
4. DB-router contract inspected and preserved (FIX-2).
5. Full suite green on a fresh DB with all rungs applied.
6. OpenAPI + Zod + frontend enums updated for the narrowed channel vocabulary
   and new error codes.
7. `CLAIMS_REGISTRY.md` rows added for each new proof test; repo description
   and badges brought under the same drift gate.
8. Retention/cascade conflict and the reconciliation adjustment workflow
   registered as **open**, not silently closed.

## 4. Not validated / out of scope

Dual JWT seams · `return_service.py` decomposition · whether `generate_f5` uses
`tax_point_date` · repo bloat / `skills/` separation · Argon2id · dedicated JWT
signing key · PgBouncer pooling mode · WeasyPrint SSRF · CSV formula injection ·
git-history secret scan · backup/restore · load/soak evidence · `USE_TZ`
confirmation. No runtime behaviour was observed.
```

---

**Summary:** PR‑2’s validation is sound. The only corrections needed are to line references and file-size statements; the findings and fix designs stand. The updated PR above can serve as the mergeable artefact.
