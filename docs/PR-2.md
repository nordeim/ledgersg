**What I actually did:** resolved `nordeim/ledgersg` via the GitHub API, pinned HEAD `7269e42050d75ff399ef0eb2fd09731d6b8cc0b9` (2026‑12‑19T11:12:30Z), pulled the full tree (9,583 entries / 8,189 blobs), and read `database_schema.sql` (12,678 lines, banner **v1.2.87**), `coverage_service.py` (540 lines), `reconciliation_service.py` (560 lines), both settings modules, the custom DB backend, five models, `pytest.ini`, `pyproject.toml`, `apps/web/package.json`. Every "before" snippet below is verbatim current code with real line numbers. **No test suite was executed** — all tests are RED‑first specifications, and all "after" snippets are proposed patches.

Three headline outcomes: PR‑1's `FIX-4` contains a **provably dead branch**; PR‑1's `FIX-9` index **disagrees with the service it is meant to protect**; and I found **eight defects none of the five prior documents report**, including one that returns HTTP 500 on a value the service explicitly accepts.

---

# PR-2.md

```markdown
# Validation Plan and Pull Request — LedgerSG (delta against live `main`)

Validated against: https://github.com/nordeim/ledgersg
Pinned commit:     7269e42050d75ff399ef0eb2fd09731d6b8cc0b9
Commit date:       2026-12-19T11:12:30Z
Validation date:   2026-12-19
Schema banner:     v1.2.87 (12,678 lines)
Supersedes:        PR-1.md (baseline v1.2.87, static pass, no line references)
```

## 0. Re-baseline and scope

PR-1 correctly re-baselined from P250/v1.2.85 to v1.2.87. This pass confirms **v1.2.87 is still current** at HEAD, and adds three things PR-1 did not have: exact `file:line` evidence, the *authoritative* classification source in the schema, and eight previously unreported defects.

| Surface | PR-1 / reports said | Live HEAD | Delta |
|---|---|---|---|
| Schema | v1.2.87 | **v1.2.87** (`database_schema.sql:6`) | unchanged |
| Test badge | 5,817 (4388/1343/86) | **5,918 (4489/1343/86)** — `README.md:3` | +101 backend; arithmetic ✓ |
| Repo description | "100% secure" | **still present** (API `description`) | not fixed |
| Django | `6.0.11` | `django==6.0.11` (`pyproject.toml:24`) | unchanged |
| Next / eslint | `^16.4.6` / `16.1.6` | `^16.4.6` / `16.1.6` (`package.json:46,72`) | unchanged |
| Latest commit | — | `Create Independent_Code_Review_Audit_Report_2026-12-19_15.md` | another AI audit round, no code fix |

> **Note on the last row:** HEAD is a *documentation* commit adding a 15th same-day audit report. The confirmed code defects below are untouched by it. This is the correlated-blind-spot pattern in miniature: more review artefacts, same open code.

---

## 1. Validation Plan

### 1.1 Method

Static source inspection at a **pinned SHA** via the GitHub Contents / Git Blobs API. No clone, no build, no test execution. Every claim carries a `file:line` at that SHA so it is independently reproducible.

| Status | Meaning |
|---|---|
| **Confirmed** | Current code at the pinned SHA exhibits the claimed behaviour; line reference given |
| **Partially fixed** | A later sprint changed part of the path; a named residual remains |
| **Refuted** | The claim is false at the pinned SHA (recorded to stop it propagating) |
| **Blocked** | Real defect, but the correct fix needs a fact I could not verify this pass |
| **Not verified** | Out of scope this pass; explicitly *not* asserted |

### 1.2 Reproduce this validation

```bash
SHA=7269e42050d75ff399ef0eb2fd09731d6b8cc0b9
git clone https://github.com/nordeim/ledgersg && cd ledgersg && git checkout $SHA

# F-1
sed -n '345,365p' apps/backend/config/settings/base.py
grep -c REST_FRAMEWORK apps/backend/config/settings/production.py   # expect 0

# F-2
sed -n '33,58p' apps/backend/common/db/backend/base.py

# A01 — the authoritative classification source
sed -n '4324,4390p' apps/backend/database_schema.sql               # tax-code seed
sed -n '113,165p'  apps/backend/apps/peppol/services/coverage_service.py

# N-01 — the 500
sed -n '399,404p'   apps/backend/apps/peppol/services/coverage_service.py
sed -n '306,309p'   apps/backend/apps/peppol/models.py
sed -n '12474,12475p' apps/backend/database_schema.sql

# A08 / A09
sed -n '405,425p' apps/backend/apps/banking/services/reconciliation_service.py
sed -n '237,311p' apps/backend/apps/banking/services/reconciliation_service.py
sed -n '1753,1779p' apps/backend/database_schema.sql
```

### 1.3 Files examined (complete list)

`apps/backend/config/settings/base.py` · `production.py` · `common/db/backend/base.py` · `apps/peppol/services/coverage_service.py` · `apps/peppol/models.py` · `apps/banking/services/reconciliation_service.py` · `apps/core/models/{tax_code,invoice_document,invoice_line,bank_transaction}.py` · `database_schema.sql` · `pytest.ini` · `pyproject.toml` · `apps/web/package.json` · `README.md` (header) · repo metadata/tree.

### 1.4 Execution commands (to be run in CI — not run by me)

```bash
cd apps/backend
pytest apps/peppol/tests/ -k coverage -q
pytest apps/banking/tests/ -k "reconcil or import" -q
pytest tests/ -k "production or backend_no_runtime_ddl" -q
```

---

## 2. Validation Results Matrix

| ID | Claim | Live evidence (SHA 7269e42) | Status | Severity |
|---|---|---|---|---|
| **F-1** | Browsable API in production | `base.py:358-361` lists `BrowsableAPIRenderer`; `production.py` contains **zero** `REST_FRAMEWORK` occurrences | **Confirmed** | Low / P1 |
| **F-2** | Runtime DDL + `GRANT … TO PUBLIC` | `common/db/backend/base.py:33-58`: bare `except Exception` → `CREATE SCHEMA IF NOT EXISTS` ×7 → `GRANT USAGE … TO PUBLIC` → `commit()` → reconnect | **Confirmed** | **High** / P0 |
| **A01** | Zero-rated conflated with exempt | `coverage_service.py:138-157`: `gst_charged_any` set only when `rate > 0`. Seed `ZR` = `rate 0.0000, is_gst_charged TRUE` (`schema:4352-4357`) ⇒ **ZR-only document returns `EXEMPT`** | **Confirmed (worse than reported)** | **Blocker** |
| **A01b** | `OUT_OF_SCOPE` unreachable | `_supply_type` has no `OUT_OF_SCOPE` return on any path (`:113-165`); seed `OS` exists (`schema:4385-4390`) | **Confirmed** | High |
| **A02** | Failed/pending Peppol → `NON_PEPPOL` | `:67` `_TRANSMITTED_STATUSES={"DELIVERED"}`; `:190-199` `channel = "PEPPOL" if transmission else "NON_PEPPOL"`. Log statuses include `PENDING/TRANSMITTING/FAILED/REJECTED` (`models.py:27-33`) | **Confirmed** | Medium–High |
| **A03** | Duplicate-declaration race → 500 | `:326-339` pre-check `.first()`; `:417` `.create()`; **no `IntegrityError` handler, no savepoint**. Constraint exists (`schema:12494-12495`) | **Confirmed** | Medium |
| **A04/A07** | "Append-only" is mutable; cascade risk | `schema:12520-12521` comment says *"NO DELETE … the append-only doctrine"*, yet `:12517` grants `UPDATE`, `:12546` UPDATE policy, `:12493` `updated_at`, `:12470-71` **`ON DELETE CASCADE` ×2** | **Confirmed** | High |
| **A05** | Deadline source inconsistency | Auto: `:236` `_coverage_deadline(gr, doc.due_date)`. Manual: `:367` `_coverage_deadline(gr, document_date)`. `_earlier_of` docstring `:90-95` claims issue-date fallback; `:96-97` returns `filing_due` | **Partially fixed** (P257 fixed the post-filing pair only) | Medium |
| **A06** | Declaration validation incomplete | `:296-415` validates vocabularies/dates/decimals; **no** `exclusion_reason` requirement, **no** GST/supply-type consistency, **no** length caps | **Confirmed** | Medium |
| **A08** | ≤ S$1.00 unexplained variance auto-reconciled | `reconciliation_service.py:411-416` tolerance; `:418-424` sets both flags; no adjustment entry. `suggest_matches` default tolerance `:516` | **Confirmed** | **Blocker** |
| **A09** | CSV import SELECT-then-INSERT race | `:263` `.filter(**dedupe_filter).first()` → `:294` `.create()`; model has **no** unique constraint (`bank_transaction.py:79-84`); DDL has none (`schema:1753-1779`); only non-unique indexes (`:4140-4141`) | **Confirmed** | High |
| **N-01** | *(new)* Service accepts a channel the DB rejects | service `:400` allows `{"PEPPOL","NON_PEPPOL","OTHER"}`; model `CHANNELS` = 2 values (`models.py:306-309`); DDL `CHECK (channel IN ('PEPPOL','NON_PEPPOL'))` (`schema:12474-12475`) ⇒ `channel="OTHER"` → **IntegrityError → HTTP 500** | **Confirmed** | **High** |
| **N-02** | *(new)* Unbounded strings vs bounded columns | `document_ref` VARCHAR(50), `counterparty_name` VARCHAR(200), `counterparty_uen` VARCHAR(20), `evidence_ref` VARCHAR(100) (`schema:12478-12488`); service `:302,425,426,432` applies **no cap** ⇒ `DataError` → 500 | **Confirmed** | Medium–High |
| **N-03** | *(new)* Schema promises an invariant that does not exist | `schema:12515`: *"An exclusion without a reason never lands"* — no CHECK, no service rule | **Confirmed** | Medium |
| **N-04** | *(new)* `external_id` collected then ignored for dedupe | parsed `:238-243`, stored `:306`, **absent** from `dedupe_filter` `:254-262` | **Confirmed** | High |
| **N-05** | *(new)* N+1 in the coverage build | `:179-185` `select_related("contact")` only; `:138` `doc.lines.all()` per document; `:143` `line.tax_code` per line | **Confirmed** | Medium |
| **N-06** | *(new)* `supply_class` has no `OUT_OF_SCOPE` member | `invoice_document.py:65-71` = `STANDARD, IMPORTED_SERVICE, IMPORTED_LVG, REMOTE_SERVICE, LVG` ⇒ **PR-1 FIX-4's `OUT_OF_SCOPE` branch is dead code** | **Confirmed** | High (defect in PR-1) |
| **N-07** | *(new)* Classification reads the code's *current* rate, not the line snapshot | `:148` `tax_code.rate`; `InvoiceLine.tax_rate` exists (`invoice_line.py:35`); `TaxCode` unique on `(org, code, effective_from)` ⇒ rate history | **Confirmed** | Medium |
| **N-08** | *(new)* Coverage period membership uses `issue_date`, not the tax point | `:181-182` filters `issue_date`; `InvoiceDocument.tax_point_date` exists (P108 earlier-of rule, `invoice_document.py:51`) | **Confirmed shape / Blocked impact** | Medium |
| **N-09** | *(new)* `filterwarnings` is a dead config key | `pytest.ini` sets `-p no:warnings` **and** `filterwarnings = ignore::DeprecationWarning / ignore::PendingDeprecationWarning` — the plugin that reads `filterwarnings` is disabled | **Confirmed** | Medium |
| **N-10** | *(new)* `source_document_id IS NULL` is an unsafe "manual row" test | `schema:12490` `source_document_id … ON DELETE SET NULL` ⇒ deleting a source doc silently converts a derived row into a "manual" one. **PR-1 FIX-8 keys on exactly this.** | **Confirmed** | High (defect in PR-1) |
| **N-11** | *(new)* F-2's stated premise is factually wrong | PostgreSQL does **not** error on a `search_path` naming absent schemas — they are silently ignored. The comment "If connection fails due to missing schemas" cannot describe a real PG failure mode | **Confirmed (logic + PG semantics)** | supports F-2 removal |
| **N-12** | *(new)* Schema deadline comment contradicts P257 code | `schema:12511` still documents *"earlier of filing_due_date and the document's own due date"*; `coverage_service.py:81-86` now uses `min(filed_at, filing_due)` post-filing | **Confirmed** | Medium (doc) |
| **N-13** | *(new)* Stale census in the P249 rung | `schema:12464` "census moves 46 → 47/151"; current census 47/154 | **Confirmed** | Low (doc) |
| **R-01** | `reconcile()` might lack a transaction | `:347-348` **has** `@staticmethod @transaction.atomic()` | **Refuted** | — |
| **R-02** | UPDATE policy missing `WITH CHECK` is a re-tenancy hole | `schema:12546-12547` is `FOR UPDATE USING (...)`. PostgreSQL reuses `USING` as `WITH CHECK` when the latter is omitted ⇒ **safe** | **Refuted** | — |
| Django lifecycle | `6.0.11` non-LTS, EOL Apr 2027 | `pyproject.toml:24`; `django-stubs==5.2.9` (`:79`); classifier `Framework :: Django :: 6.0` (`:19`) | **Confirmed** | Strategic / separate PR |
| Next pins | `^16.4.6` vs `eslint-config-next 16.1.6` | `package.json:46,72`; web `"version": "0.1.0"` (`:3`) vs backend `1.0.0` | **Confirmed** | Low |
| "100% secure" | Repo description | API `description` field at HEAD | **Confirmed** | High (claims) |
| Dual auth seams · god modules · repo bloat · Argon2 · HS256/`SECRET_KEY` · PgBouncer · WeasyPrint SSRF · CSV injection · git-history secrets · backup/restore · load | — | **Not inspected this pass** | **Not verified** | — |

---

## 3. Corrections to PR-1

PR-1 was a good static pass. Four of its patches are wrong or incomplete, and I can show why from source.

| PR-1 item | Defect in the proposed fix | Evidence |
|---|---|---|
| **FIX-4** (supply type) | Checks `if supply_class == "OUT_OF_SCOPE"` — **that value does not exist** in `SUPPLY_CLASSES`. A permanently dead branch, in a repo with a standing no-dead-code gate. | `invoice_document.py:65-71` (**N-06**) |
| **FIX-4** | Still derives from `is_gst_charged`/`rate`. A mixed ZR+ES document falls to `all(rate == 0) → ZERO_RATED`, hiding the exempt portion. Keeps `return "ZERO_RATED"` as an evidence-free default while the docstring claims "never an invented classification". | `coverage_service.py:113-165`; seed `schema:4352-4390` |
| **FIX-8** (preserve manual rows) | Discriminates manual rows by `existing.source_document_id is None`. That column is `ON DELETE SET NULL`, so deleting a source document reclassifies a derived row as manual and permanently freezes it. | `schema:12490` (**N-10**) |
| **FIX-9** (import identity) | Index keys on `COALESCE(external_id, reference)` but the **service filter still uses `reference`-else-`description`** and never `external_id`. Index and service disagree ⇒ rows the service believes are new raise `IntegrityError`. Also merges two identity namespaces into one expression, and omits `org_id`. | service `:254-262`, `:306` (**N-04**) |
| **FIX-2** (remove fallback) | Deletes the bare `except` whose inline comment says it is load-bearing for a **DB-router probe**. Removing it without addressing that contract can turn a routing decision into a crash. Its test (`assert "CREATE SCHEMA" not in source`) is substring-based and will false-positive on its own docstring. | `common/db/backend/base.py:38` |
| **FIX-11 / FIX-12** | Hard-pins `django==6.1.4` and `next ^16.5.3` — patch numbers I could not verify and you should not merge unverified. | — |

---

## 4. Pull Request

```
fix(accounting, security, schema): close validated coverage/reconciliation defects at 7269e42

Re-validated every P250/PR-1 finding against live main (schema v1.2.87).
Adds 8 defects not present in any prior report (N-01..N-08) and corrects
4 incorrect patches proposed in PR-1.

Evidence: static inspection at SHA 7269e42050d75ff399ef0eb2fd09731d6b8cc0b9.
No test suite was executed in this pass. All tests below are RED-first specs.
```

### FIX-1 — Remove the Browsable API from production

**File:** `apps/backend/config/settings/production.py`

Before (`base.py:358-361`, no production override anywhere):

```python
    "DEFAULT_RENDERER_CLASSES": [
        "common.renderers.DecimalSafeJSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
```

After — append to `production.py`, following the file's existing copy-on-write rebind idiom:

```python
# P258/F-1: the production API is JSON-only. The Browsable API adds an
# HTML/template-rendering branch that no JSON test exercises, selected by
# `Accept: text/html`. Remove the branch, not just its inline JS (CSP).
REST_FRAMEWORK = {  # type: ignore[no-redef]
    **REST_FRAMEWORK,
    "DEFAULT_RENDERER_CLASSES": [
        "common.renderers.DecimalSafeJSONRenderer",
    ],
}
```

**Test** `apps/backend/tests/settings/test_production_renderers_p258.py`:

```python
import os
import django
from django.test import SimpleTestCase


class ProductionRendererTests(SimpleTestCase):
    def test_browsable_api_absent_from_production(self):
        os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings.production"
        django.setup()
        from django.conf import settings
        names = settings.REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"]
        self.assertNotIn("rest_framework.renderers.BrowsableAPIRenderer", names)
        self.assertEqual(names, ["common.renderers.DecimalSafeJSONRenderer"])
```

> Load the *settings module*, not the string list — a renderer override that is shadowed by a later rebind would pass a string assertion and fail in production.

---

### FIX-2 — Delete runtime DDL; keep the router contract honest

**File:** `apps/backend/common/db/backend/base.py`

Before (`:33-58`, verbatim):

```python
    def get_new_connection(self, conn_params: dict[str, Any]) -> Any:
        """Create new connection and ensure schemas exist."""
        # Try to connect with schema configuration
        try:
            return super().get_new_connection(conn_params)
        except Exception:  # noqa: BLE001 — the router probe must fall through to the default (a misconfigured DB alias is a routing decision, not a crash)
            # If connection fails due to missing schemas, connect without search_path
            # and create schemas
            temp_params = conn_params.copy()
            temp_params["options"] = "-c statement_timeout=30000 -c application_name=ledgersg_api"
            conn = super().get_new_connection(temp_params)

            # Create schemas
            with conn.cursor() as cursor:
                schemas = ["core", "coa", "gst", "journal", "invoicing", "banking", "audit"]
                for schema in schemas:
                    cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
                cursor.execute(
                    "GRANT USAGE ON SCHEMA "
                    "core, coa, gst, journal, invoicing, banking, audit TO PUBLIC"
                )
            conn.commit()
            conn.close()

            # Now connect with full search_path
            return super().get_new_connection(conn_params)
```

**Why the fallback is not merely wrong but unnecessary (N-11):** PostgreSQL silently ignores non-existent schemas in `search_path`; it does not raise at connect. The comment's premise cannot occur. What the `except` actually catches is bad credentials, network failure, TLS failure, `max_connections` exhaustion — every one of which is then *misreported* as a schema problem, retried with DDL, and amplified across workers during a brownout. `GRANT … TO PUBLIC` widens usage to every current and future role in the cluster.

After:

```python
    def get_new_connection(self, conn_params: dict[str, Any]) -> Any:
        """Create a new connection. No DDL, ever.

        P258/F-2: schema creation is a deploy-time concern (the SQL-First
        rung ladder). A connection failure must surface as a connection
        failure: the previous blanket fallback reinterpreted credential,
        network and connection-limit errors as "missing schemas", retried
        with CREATE SCHEMA + GRANT ... TO PUBLIC, and widened schema usage
        to every role in the cluster.

        Note: PostgreSQL does NOT error on a search_path naming absent
        schemas -- they are silently ignored. The removed fallback's
        stated premise was never a real failure mode.

        The DB router's "unreachable alias is a routing decision" contract
        belongs to the router: it must catch OperationalError around its
        probe and log it, not rely on the backend swallowing every error.
        """
        return super().get_new_connection(conn_params)
```

**Companion fail-closed boot check** (the repo's own `E0xx` idiom) — add to `production.py`'s checks module:

```python
REQUIRED_SCHEMAS = ("core", "coa", "gst", "journal", "invoicing", "banking", "audit")


def check_schema_presence(app_configs, **kwargs):
    """ledgersg.E097: refuse to boot against a database missing a domain schema.

    Replaces the deleted runtime CREATE SCHEMA fallback with a fail-closed
    assertion. Recreating an empty schema at request time let the app serve
    against an empty database -- a silent-empty-state failure.
    """
    from django.db import connections

    errors = []
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute(
                "SELECT nspname FROM pg_catalog.pg_namespace WHERE nspname = ANY(%s)",
                [list(REQUIRED_SCHEMAS)],
            )
            present = {row[0] for row in cursor.fetchall()}
    except Exception as exc:  # noqa: BLE001 - surfaced as a boot error, never swallowed
        return [Error(f"Schema presence probe failed: {exc}", id="ledgersg.E097")]

    missing = sorted(set(REQUIRED_SCHEMAS) - present)
    if missing:
        errors.append(
            Error(
                "Database is missing required schemas: "
                + ", ".join(missing)
                + ". Apply database_schema.sql before starting the app.",
                hint="Schema creation is deploy-time only (SQL-First).",
                id="ledgersg.E097",
            )
        )
    return errors
```

**Test** `apps/backend/tests/db/test_backend_no_runtime_ddl_p258.py` — AST-based, so the docstring above cannot false-positive:

```python
import ast
import pathlib

from common.db.backend import base

DDL_VERBS = ("CREATE SCHEMA", "GRANT ", "ALTER ", "DROP ")


def test_backend_executes_no_ddl():
    tree = ast.parse(pathlib.Path(base.__file__).read_text(encoding="utf-8"))
    offenders = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute) or node.func.attr != "execute":
            continue
        for arg in node.args:
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                if any(v in arg.value.upper() for v in DDL_VERBS):
                    offenders.append((node.lineno, arg.value))
            elif isinstance(arg, ast.JoinedStr):
                offenders.append((node.lineno, "<f-string SQL>"))
    assert offenders == [], f"runtime DDL in DB backend: {offenders}"


def test_connection_errors_are_not_swallowed():
    src = pathlib.Path(base.__file__).read_text(encoding="utf-8")
    assert "except Exception" not in src
```

---

### FIX-3 — Exact matching in `reconcile()`

**File:** `apps/backend/apps/banking/services/reconciliation_service.py`

Before (`:411-416`):

```python
        tolerance = Decimal("1.00")
        if abs(transaction_obj.amount - payment.amount) > tolerance:
            raise ValidationError(
                f"Amount mismatch: Transaction ({transaction_obj.amount}) vs "
                f"Payment ({payment.amount}). Difference exceeds tolerance ({tolerance})."
            )
```

After:

```python
        # P258/A08: matching tolerance belongs to suggest_matches() ONLY.
        # Marking both rows reconciled with an unexplained residual leaves
        # the bank ledger and the bank statement differing by that residual
        # -- the reconciliation itself no longer ties out. A fixed absolute
        # S$1.00 is also scale-blind (50% of a S$2 payment) and currency-blind
        # (JPY has 0 decimals). Variances require an explicit, audited
        # adjustment posting; see the follow-up below.
        if transaction_obj.amount != payment.amount:
            raise ValidationError(
                f"Amount mismatch: Transaction ({transaction_obj.amount}) vs "
                f"Payment ({payment.amount}). Automatic reconciliation requires "
                "an exact match. Use suggest_matches() for tolerant candidates "
                "and post an explicit adjustment for bank charges, rounding or "
                "FX differences."
            )
```

`suggest_matches()` (`:513-545`) and `unreconcile()` are unchanged. `reconcile()` already carries `@transaction.atomic()` (`:347-348`) — **R-01 refuted**, no transaction change needed.

**Tests** `apps/backend/tests/banking/test_reconciliation_exact_p258.py`:

```python
import pytest
from decimal import Decimal
from common.exceptions import ValidationError


@pytest.mark.django_db
def test_reconcile_rejects_one_cent(txn_factory, payment_factory):
    txn = txn_factory(amount=Decimal("1000.0000"))
    pay = payment_factory(amount=Decimal("999.9900"), bank_account=txn.bank_account)
    with pytest.raises(ValidationError, match="exact match"):
        ReconciliationService.reconcile(txn.org_id, txn.id, pay.id)
    txn.refresh_from_db(); pay.refresh_from_db()
    assert txn.is_reconciled is False and pay.is_reconciled is False


@pytest.mark.django_db
def test_reconcile_accepts_exact(txn_factory, payment_factory):
    txn = txn_factory(amount=Decimal("1000.0000"))
    pay = payment_factory(amount=Decimal("1000.0000"), bank_account=txn.bank_account)
    assert ReconciliationService.reconcile(txn.org_id, txn.id, pay.id).is_reconciled is True


@pytest.mark.django_db
def test_suggest_matches_still_tolerant(txn_factory, payment_factory):
    txn = txn_factory(amount=Decimal("1000.0000"))
    pay = payment_factory(amount=Decimal("999.5000"), bank_account=txn.bank_account)
    assert any(c["payment_id"] == str(pay.id)
               for c in ReconciliationService.suggest_matches(txn.org_id, txn.id))
```

**Pre-flight — surface historical silent residuals before merge:**

```sql
SELECT bt.org_id, bt.id AS bank_txn_id, p.id AS payment_id,
       bt.amount AS bank_amount, p.amount AS ledger_amount,
       (bt.amount - p.amount) AS unexplained_residual, bt.reconciled_at
FROM banking.bank_transaction bt
JOIN banking.payment p ON p.id = bt.matched_payment_id
WHERE bt.is_reconciled AND bt.amount <> p.amount
ORDER BY abs(bt.amount - p.amount) DESC;
```

> **Deliberately not in this PR:** the adjustment-posting workflow. Inventing a bank-charges account code and a GST treatment for fees without CA sign-off would be worse than the defect. Until it lands, operators must post the adjustment manually and then reconcile exactly. This is stated in the risk section, not hidden.

---

### FIX-4 — Correct supply classification (verified minimal fix)

**File:** `apps/backend/apps/peppol/services/coverage_service.py`

Before (`:132-165`, abridged to the defect):

```python
    net_gst = doc.gst_total or Decimal("0")
    if net_gst and net_gst > 0:
        return "STANDARD_RATED"
    lines = list(doc.lines.all()) if hasattr(doc, "lines") else []
    if lines:
        gst_charged_any = False
        exempt_all = True
        for line in lines:
            tax_code = getattr(line, "tax_code", None)
            if tax_code is None:
                exempt_all = False
                continue
            if getattr(tax_code, "is_gst_charged", True):
                rate = getattr(tax_code, "rate", None) or Decimal("0")
                if rate and rate > 0:
                    gst_charged_any = True
                    exempt_all = False
                    break
        if gst_charged_any:
            return "STANDARD_RATED"
        if exempt_all:
            return "EXEMPT"
```

**The bug, proved from the seed** (`database_schema.sql:4352-4365`):

| Code | `rate` | `is_gst_charged` | `f5_supply_box` | Current result | Correct |
|---|---|---|---|---|---|
| `ZR` | `0.0000` | `TRUE` | **2** | **`EXEMPT`** ❌ | `ZERO_RATED` |
| `ES`/`ES33`/`ESN33` | `0.0000` | `FALSE` | 3 | `EXEMPT` ✓ | `EXEMPT` |
| `ZR` + `ES` mixed | — | — | 2 & 3 | **`EXEMPT`** ❌ | mixed |

A zero-rated **export** is being written to the compliance ledger as an **exempt supply**. That is the Box 2 / Box 3 boundary, which drives partial-exemption apportionment and the de-minimis test — i.e. recoverable input tax.

After:

```python
def _supply_type(doc: Any) -> str:
    """Document-level GST supply classification.

    P258/A01: a GST-charging code at rate 0 is ZERO_RATED, never EXEMPT.
    The pre-P258 loop only set ``gst_charged_any`` when ``rate > 0``, so an
    all-ZR document (seed ZR: rate 0.0000, is_gst_charged TRUE,
    f5_supply_box 2) fell through to ``exempt_all`` and returned EXEMPT --
    moving zero-rated exports from F5 Box 2 to Box 3 and corrupting the
    partial-exemption / de-minimis computation.

    P258/N-07: the rate is read from the LINE's own tax_rate snapshot, not
    from the tax code's current rate. gst.tax_code is versioned by
    effective_from, so a pre-2024 document must classify at its own rate.

    Precedence for a multi-class document: STANDARD_RATED > ZERO_RATED >
    EXEMPT. The ledger is document-grained (one row per document), so a
    mixed document cannot be represented faithfully by one label; the
    mixture is logged for CA review. Per-class rows are a schema change
    and are NOT in this PR.
    """
    net_gst = doc.gst_total or Decimal("0")
    if net_gst > 0:
        return "STANDARD_RATED"

    classes: set[str] = set()
    for line in doc.lines.all():
        code = line.tax_code                     # non-null FK (invoice_line.py:34)
        if not code.is_gst_charged:
            classes.add("EXEMPT")
            continue
        rate = line.tax_rate if line.tax_rate is not None else (code.rate or Decimal("0"))
        classes.add("STANDARD_RATED" if rate > 0 else "ZERO_RATED")

    if not classes:
        # No line evidence. Unchanged conservative default, now loud.
        logger.warning(
            "coverage supply_type inferred without line evidence: doc=%s org=%s",
            getattr(doc, "id", None), getattr(doc, "org_id", None),
        )
        return "ZERO_RATED"

    if len(classes) > 1:
        logger.warning(
            "coverage supply_type spans multiple classes %s: doc=%s -- "
            "document-grained ledger cannot represent the mixture",
            sorted(classes), getattr(doc, "id", None),
        )
    for label in ("STANDARD_RATED", "ZERO_RATED", "EXEMPT"):
        if label in classes:
            return label
    return "ZERO_RATED"
```

**Tests** `apps/backend/tests/peppol/test_supply_type_p258.py`:

```python
@pytest.mark.django_db
def test_zero_rated_export_is_not_exempt(doc_factory, line_factory, tax_codes):
    doc = doc_factory(gst_total=Decimal("0"))
    line_factory(doc=doc, tax_code=tax_codes["ZR"], tax_rate=Decimal("0.0000"))
    assert _supply_type(doc) == "ZERO_RATED"        # RED before FIX-4


@pytest.mark.django_db
def test_exempt_supply_is_exempt(doc_factory, line_factory, tax_codes):
    doc = doc_factory(gst_total=Decimal("0"))
    line_factory(doc=doc, tax_code=tax_codes["ES"], tax_rate=Decimal("0.0000"))
    assert _supply_type(doc) == "EXEMPT"


@pytest.mark.django_db
def test_historical_rate_snapshot_wins(doc_factory, line_factory, tax_codes):
    """A 2023 line at 8% whose code now reads 9% must still be standard-rated."""
    doc = doc_factory(gst_total=Decimal("0"))
    line_factory(doc=doc, tax_code=tax_codes["SR"], tax_rate=Decimal("0.0800"))
    assert _supply_type(doc) == "STANDARD_RATED"


@pytest.mark.django_db
def test_mixed_document_logs_and_is_deterministic(doc_factory, line_factory, tax_codes, caplog):
    doc = doc_factory(gst_total=Decimal("0"))
    line_factory(doc=doc, tax_code=tax_codes["ZR"], tax_rate=Decimal("0"))
    line_factory(doc=doc, tax_code=tax_codes["ES"], tax_rate=Decimal("0"))
    assert _supply_type(doc) == "ZERO_RATED"
    assert "spans multiple classes" in caplog.text
```

#### FIX-4b — `OUT_OF_SCOPE` (**Blocked**, deliberately not patched)

`OUT_OF_SCOPE` is unreachable, but I will not ship a guessed discriminator. The obvious candidate — `not is_gst_charged and f5_supply_box IS NULL` — correctly identifies the output code `OS` (`schema:4385-4390`), **but I did not verify the purchase-side seed rows** (`schema:4392+`). Purchase codes carry `f5_purchase_box` and may leave `f5_supply_box` NULL, which would misclassify ordinary exempt purchases as out-of-scope. Substituting one wrong label for another is not a fix.

**Required pre-flight before this half can be written:**

```sql
SELECT code, name, rate, is_gst_charged, is_input, is_output,
       f5_supply_box, f5_purchase_box, f5_tax_box, effective_from
FROM gst.tax_code
ORDER BY is_input, display_order, effective_from;
```

**Durable remedy (RUNG-1, §5):** add an explicit classification column so no heuristic is needed at all.

---

### FIX-5 — Channel identity independent of delivery outcome

Before (`:189-199`):

```python
    transmissions: dict[Any, PeppolTransmissionLog] = {}
    for log_row in PeppolTransmissionLog.objects.filter(
        org=org, status__in=_TRANSMITTED_STATUSES
    ).order_by("transmitted_at"):
        transmissions[log_row.document_id] = log_row
    ...
        transmission = transmissions.get(doc.id)
        channel = "PEPPOL" if transmission else "NON_PEPPOL"
```

After:

```python
    # P258/A02: channel identity comes from ANY attempt; submission
    # evidence comes only from DELIVERED attempts. A FAILED, REJECTED,
    # PENDING or TRANSMITTING attempt was still sent via Peppol -- the
    # pre-P258 shape recorded it as NON_PEPPOL, understating Peppol
    # coverage and hiding failed submissions from the coverage read.
    attempted: set[Any] = set(
        PeppolTransmissionLog.objects.filter(org=org).values_list("document_id", flat=True)
    )

    transmissions: dict[Any, PeppolTransmissionLog] = {}
    for log_row in PeppolTransmissionLog.objects.filter(
        org=org, status__in=_TRANSMITTED_STATUSES
    ).order_by("transmitted_at"):
        transmissions[log_row.document_id] = log_row
    ...
        transmission = transmissions.get(doc.id)
        channel = "PEPPOL" if doc.id in attempted else "NON_PEPPOL"
```

**Test:**

```python
@pytest.mark.django_db
def test_failed_attempt_keeps_peppol_channel_no_evidence(org, gst_return, doc_factory, log_factory):
    doc = doc_factory(status="APPROVED", issue_date=gst_return.period_start)
    log_factory(document_id=doc.id, status="FAILED", iras_submission_id=None)
    row = build_coverage_ledger(org, gst_return)[0]
    assert row.channel == "PEPPOL"          # RED before FIX-5
    assert row.evidence_ref is None
    assert coverage_position(org, gst_return)["rows"][0]["submission_status"] != "SUBMITTED"
```

---

### FIX-6 — Typed duplicate on the declaration race

Before (`:417`, no savepoint, no handler):

```python
    row = InvoiceNowCoverageDocument.objects.create(
        org=org, gst_return=gst_return, direction=direction, channel=channel, ...
    )
```

After — add `IntegrityError` to the `django.db` import at `:31`, then:

```python
    # P258/A03: the pre-check above is a TOCTOU window. The unique
    # constraint protects the data; the losing request must get the SAME
    # typed refusal, not an IntegrityError -> HTTP 500. The savepoint is
    # mandatory: without it the error poisons the enclosing
    # ATOMIC_REQUESTS transaction and every later query in the request
    # raises TransactionManagementError.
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
                counterparty_name=counterparty_name,
                counterparty_uen=counterparty_uen,
                supply_type=supply_type,
                net_amount=net_amount,
                gst_amount=gst_amount,
                deadline=deadline,
                submitted_at=submitted_at,
                evidence_ref=evidence_ref,
                exclusion_reason=exclusion_reason,
                created_by=user,
            )
    except IntegrityError as exc:
        name = getattr(getattr(exc, "__cause__", None), "diag", None)
        constraint = getattr(name, "constraint_name", None)
        if constraint == "uq_invoicenow_coverage_document":
            raise CoverageError(
                "A ledger row for this document already exists in the period's "
                "coverage (the unique identity: org + period + direction + type "
                "+ reference).",
                code="coverage_duplicate_document",
            ) from exc
        # Any other integrity violation is a domain rule, surfaced typed.
        raise CoverageError(
            "The declaration violates a coverage-ledger integrity rule.",
            code="coverage_declaration_invalid",
        ) from exc
```

**Test — a genuine race, not a sequential re-insert** (PR-1's test was sequential):

```python
class DeclarationRaceTests(TransactionTestCase):
    def test_concurrent_duplicate_yields_one_row_one_typed_error(self):
        # two threads, two connections, barrier before create()
        results, errors = [], []
        barrier = threading.Barrier(2)

        def worker():
            try:
                barrier.wait(timeout=10)
                results.append(declare_document(org=self.org, gst_return=self.ret,
                                                payload=self.payload, user=self.user))
            except CoverageError as exc:
                errors.append(exc.code)
            finally:
                connections.close_all()

        threads = [threading.Thread(target=worker) for _ in range(2)]
        [t.start() for t in threads]; [t.join(20) for t in threads]
        self.assertEqual(len(results), 1)
        self.assertEqual(errors, ["coverage_duplicate_document"])
        self.assertEqual(InvoiceNowCoverageDocument.objects.count(), 1)
```

---

### FIX-7 — Complete the declaration validator (A06 + N-01 + N-02 + N-03)

**File:** `coverage_service.py`, inside `declare_document()`.

**N-01 — the 500.** Service `:400` accepts `OTHER`; model `CHANNELS` (`models.py:306-309`) and DDL `CHECK` (`schema:12474-12475`) both allow only two values.

```python
    channel = str(payload.get("channel", "NON_PEPPOL")).strip().upper()
    if channel not in {"PEPPOL", "NON_PEPPOL"}:          # was {"PEPPOL","NON_PEPPOL","OTHER"}
        raise CoverageError(
            "The channel must be PEPPOL or NON_PEPPOL.",
            code="coverage_invalid_channel",
        )
```

**N-02 — length caps matching the columns exactly:**

```python
    # P258/N-02: the columns are bounded (schema:12478-12488). An over-long
    # value previously reached PostgreSQL and answered DataError -> 500 --
    # the same untyped-500 class P256 closed for dates and decimals.
    def _bounded(field: str, limit: int, *, required: bool = False,
                 default: str | None = None) -> str | None:
        raw = str(payload.get(field, default if default is not None else "")).strip()
        if not raw:
            if required:
                raise CoverageError(f"The {field} is required.",
                                    code=f"coverage_{field}_required")
            return None
        if len(raw) > limit:
            raise CoverageError(
                f"The {field} must be at most {limit} characters.",
                code=f"coverage_{field}_too_long",
            )
        return raw

    document_ref      = _bounded("document_ref", 50, required=True)
    counterparty_name = _bounded("counterparty_name", 200,
                                 default="Unknown counterparty")
    counterparty_uen  = _bounded("counterparty_uen", 20)
    evidence_ref      = _bounded("evidence_ref", 100)
    exclusion_reason  = (str(payload.get("exclusion_reason") or "").strip() or None)
```

**A06 / N-03 — the invariants the schema comment already promises:**

```python
    # P258/N-03: schema:12515 states "An exclusion without a reason never
    # lands". Nothing enforced it. Enforce here AND as a DB CHECK (RUNG-2).
    if supply_type == "OUT_OF_SCOPE" and not exclusion_reason:
        raise CoverageError(
            "An OUT_OF_SCOPE declaration requires a non-empty exclusion_reason.",
            code="coverage_exclusion_reason_required",
        )

    # P258/A06: only a standard-rated supply carries GST.
    if supply_type != "STANDARD_RATED" and gst_amount != Decimal("0"):
        raise CoverageError(
            "GST amount must be zero for a non-standard-rated supply.",
            code="coverage_gst_not_allowed",
        )

    # A credit note legitimately carries negative net AND negative GST;
    # opposite signs are always an error.
    if net_amount * gst_amount < 0:
        raise CoverageError(
            "net_amount and gst_amount must carry the same sign.",
            code="coverage_amount_sign_mismatch",
        )
```

**Timezone awareness (`submitted_at`)** — `datetime.fromisoformat` (`:373`) accepts a naive value:

```python
        if submitted_at is not None and timezone.is_naive(submitted_at):
            raise CoverageError(
                "The submitted_at must carry a timezone offset "
                "(e.g. 2026-12-19T10:00:00+08:00).",
                code="coverage_submitted_at_naive",
            )
```

> Marked **Reasoned**: I confirmed the naive parse in source but did not re-verify `USE_TZ` this pass. Under `USE_TZ=True` a naive value raises `RuntimeWarning` — which `pytest.ini` currently mutes (N-09), so the suite would never surface it. Confirm `USE_TZ` before merge.

**Tests:**

```python
@pytest.mark.parametrize("payload,code", [
    ({"channel": "OTHER"},                       "coverage_invalid_channel"),
    ({"document_ref": "X" * 51},                 "coverage_document_ref_too_long"),
    ({"counterparty_name": "X" * 201},           "coverage_counterparty_name_too_long"),
    ({"counterparty_uen": "X" * 21},             "coverage_counterparty_uen_too_long"),
    ({"evidence_ref": "X" * 101},                "coverage_evidence_ref_too_long"),
    ({"supply_type": "OUT_OF_SCOPE"},            "coverage_exclusion_reason_required"),
    ({"supply_type": "ZERO_RATED", "gst_amount": "9.00"}, "coverage_gst_not_allowed"),
    ({"net_amount": "100", "gst_amount": "-9"},  "coverage_amount_sign_mismatch"),
    ({"submitted_at": "2026-12-19T10:00:00"},    "coverage_submitted_at_naive"),
])
def test_declaration_refusals_are_typed(declare, payload, code):
    with pytest.raises(CoverageError) as e:
        declare(**payload)
    assert e.value.code == code
```

---

### FIX-8 — Deadline consistency and honest docstrings (A05 + N-12)

Before (`:89-98` — docstring contradicts code):

```python
def _earlier_of(doc_due: date | None, filing_due: date) -> date:
    """... a NULL document due date falls back to the document's issue date ..."""
    if doc_due is None:
        return filing_due
    return min(doc_due, filing_due)
```

After:

```python
def _earlier_of(doc_due: date | None, filing_due: date) -> date:
    """Pre-filing estimate: the earlier of the document's own due date and
    the return's filing due date.

    P258/A05: a NULL due date cannot be compared, so the filing due date
    stands as the estimate. (The pre-P258 docstring claimed an issue-date
    fallback the code never implemented.) Once the return is filed,
    _coverage_deadline replaces this estimate with the statutory pair
    min(actual filing date, filing due date).
    """
    if doc_due is None:
        return filing_due
    return min(doc_due, filing_due)
```

Manual path — stop overloading `document_date` (`:367`):

```python
    # P258/A05: document_date establishes PERIOD MEMBERSHIP; the deadline
    # needs the document's own DUE date. Both paths now feed the same field
    # semantics into _coverage_deadline.
    raw_due = str(payload.get("document_due_date") or "").strip()
    if raw_due:
        try:
            document_due: date | None = date.fromisoformat(raw_due)
        except (TypeError, ValueError):
            raise CoverageError(
                "The document_due_date must be an ISO date (YYYY-MM-DD).",
                code="coverage_invalid_document_due_date",
            ) from None
    else:
        document_due = None      # honest NULL -> filing_due estimate
    deadline = _coverage_deadline(gst_return, document_due)
```

**Test:**

```python
def test_manual_and_auto_deadlines_agree(declare, doc_factory, gst_return):
    doc = doc_factory(due_date=date(2027, 1, 15), issue_date=date(2026, 11, 15))
    auto = build_coverage_ledger(doc.org, gst_return)[0]
    manual = declare(document_ref="M-1", document_date="2026-11-20",
                     document_due_date="2027-01-15")
    assert auto.deadline == manual.deadline
```

> **Open statutory question, flagged not silently decided:** whether a *payment* due date is a lawful proxy for the InvoiceNow submission deadline pre-filing. M1 asserted IRAS §8.3 uses `min(actual filing date, filing due date)`; P257 implemented exactly that post-filing. The pre-filing estimate remains a product heuristic. **Requires CA/IRAS-guidance confirmation.** The column may ultimately need to be derived at read time rather than stored, since it depends on an event (filing) that changes it.

---

### FIX-9 — Bank import identity (A09 + N-04), index and service agreeing

**Service** — before (`:254-263`): `external_id` parsed at `:238-243`, stored at `:306`, never used.

```python
                dedupe_filter: dict[str, object] = {
                    "bank_account": bank_account,
                    "transaction_date": transaction_date_parsed,
                    "amount": amount,
                }
                if reference:
                    dedupe_filter["reference"] = reference[:100]
                else:
                    dedupe_filter["description"] = description[:500]
                existing = BankTransaction.objects.filter(**dedupe_filter).first()
```

After:

```python
                # P258/A09+N-04: the bank's own external identifier is the
                # strongest identity and was previously collected, stored,
                # and then IGNORED by the dedupe filter. Identity precedence:
                # external_id > reference > description. Two separate
                # namespaces, never COALESCE'd into one expression.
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
                existing = BankTransaction.objects.filter(
                    ident_q, **base_ident
                ).first()
```

Per-row insert — add an `IntegrityError` branch **before** the existing generic handler (`:309`):

```python
                try:
                    with transaction.atomic():
                        BankTransaction.objects.create(...)   # unchanged fields
                    imported += 1
                except IntegrityError as exc:
                    # The partial unique index adjudicated a concurrent import.
                    diag = getattr(getattr(exc, "__cause__", None), "diag", None)
                    cname = getattr(diag, "constraint_name", "") or ""
                    if cname in {
                        "uq_bank_txn_external_identity",
                        "uq_bank_txn_reference_identity",
                    }:
                        duplicates.append(
                            f"Row {row_num}: duplicate import identity "
                            f"({transaction_date} {amount} {ext or ref})"
                        )
                        skipped += 1
                    else:
                        errors.append(f"Row {row_num}: {exc}")
                        skipped += 1
                except Exception as e:  # noqa: BLE001 - per-row contract preserved
                    errors.append(f"Row {row_num}: {str(e)}")
                    skipped += 1
```

**RUNG-3** — see §5. Two partial unique indexes, `org_id` included, namespaces separate.

**Test:**

```python
@pytest.mark.django_db
def test_external_id_dedupes_when_reference_differs(import_csv, bank_account, csv_bytes):
    a = import_csv(csv_bytes(external_id="TXN-1", reference="A"))
    b = import_csv(csv_bytes(external_id="TXN-1", reference="B"))
    assert a["imported"] == 1
    assert b["imported"] == 0 and b["duplicates"]      # RED before FIX-9


@pytest.mark.django_db
def test_legitimate_identical_rows_without_identity_both_import(import_csv, csv_bytes):
    """Two identical S$5 charges, same day, no external_id and no reference."""
    r = import_csv(csv_bytes(amount="5.00", external_id="", reference="", n_rows=2))
    assert r["imported"] == 2
```

> **Known consequence, disclosed:** `import_csv` is one `@transaction.atomic()` spanning the whole file (`:105`). With the new index, a concurrent importer of the same statement will **block on the unique-index insert until the first import commits**, then report duplicates. Correct, but it converts a race into a lock wait bounded by file size. Bounded-batch chunking is the right follow-up and is out of scope here because it changes the all-or-nothing import contract.

---

### FIX-10 — Stop the source build overwriting manual evidence (A04/A07, N-10)

Before (`:207-221`) preserves **only** `evidence_ref`; `update_or_create` defaults (`:229-245`) still overwrite `supply_type`, `channel`, amounts, `deadline`, `counterparty_*`, `document_date`, and claim `source_document`.

PR-1's discriminator (`source_document_id is None`) is unsafe: `schema:12490` is `ON DELETE SET NULL`. Use an explicit, immutable provenance flag instead (RUNG-2 adds `is_manual`).

```python
        # P258/A07+N-10: provenance is an explicit column, never inferred
        # from source_document_id -- that FK is ON DELETE SET NULL, so
        # deleting a source document would silently reclassify a derived
        # row as manual and freeze it forever.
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

**Test:**

```python
@pytest.mark.django_db
def test_build_preserves_manual_row_after_source_deletion(declare, build, doc_factory):
    manual = declare(document_ref="INV-1", evidence_ref="RECEIPT-9", channel="NON_PEPPOL")
    doc = doc_factory(document_number="INV-1")
    build()
    doc.delete()                      # SET NULL on source_document_id
    build()
    manual.refresh_from_db()
    assert manual.evidence_ref == "RECEIPT-9"
    assert manual.channel == "NON_PEPPOL"
    assert manual.is_manual is True
```

---

### FIX-11 — Remove the N+1 in the coverage build (N-05)

Before (`:179-185`): `.select_related("contact")` only.

```python
    documents = InvoiceDocument.objects.filter(
        org=org,
        issue_date__gte=gst_return.period_start,
        issue_date__lte=gst_return.period_end,
        document_type__in=_TYPE_MAP.keys(),
        status__in=_COVERED_STATUSES,
    ).select_related("contact").prefetch_related("lines__tax_code")
```

**Test — a budget assertion, in the repo's own shrink-only idiom:**

```python
@pytest.mark.django_db
def test_coverage_build_query_budget(django_assert_num_queries, org, gst_return, doc_factory):
    for i in range(25):
        doc_factory(status="APPROVED", issue_date=gst_return.period_start)
    # constant in the number of documents/lines, not linear
    with django_assert_num_queries(12):
        build_coverage_ledger(org, gst_return)
```

> Set the exact budget from the first green run and ratchet it downward only. Do not guess the number into CI.

---

### FIX-12 — Un-mute the upgrade signal (N-09)

**File:** `apps/backend/pytest.ini`

Before: `addopts` contains `-p no:warnings`, and a `filterwarnings` block that the disabled plugin never reads.

After:

```ini
addopts =
    -v
    --tb=short
    --strict-markers
    --reuse-db
    --no-migrations

-p no:cacheprovider

# P258/N-09: `-p no:warnings` disabled the plugin that READS filterwarnings,
# so the previous ignore-list was a dead config key AND the ecosystem's
# early-warning channel was fully muted -- including ResourceWarning
# (unclosed connections), which matters for request-spanning transactions.
# Django 6.0 reaches end of extended support in April 2027; the 6.1 -> 6.2
# upgrade path depends on exactly these warnings.
#
# Ratchet: run `pytest -W error::DeprecationWarning` as a separate, initially
# non-blocking CI lane, record the count, and allow it only to shrink.
filterwarnings =
    default
    error::django.utils.deprecation.RemovedInDjango61Warning
```

> Do **not** flip the whole suite to `error::DeprecationWarning` in one commit — third-party deprecations will red the suite for reasons unrelated to this PR. The separate lane plus a shrink-only count gate is the repo's own strangler pattern. Confirm the exact `RemovedInDjango61Warning` symbol exists in the installed Django before enabling that line.

---

### FIX-13 — Dependency alignment (no unverified patch numbers)

**`apps/web/package.json`** — align the lint config to the *resolved* Next version, not a number I could not verify:

```bash
cd apps/web
node -p "require('next/package.json').version"        # authoritative resolved version
npm audit --omit=dev                                  # check advisories before choosing
```

```jsonc
{
  "dependencies": { "next": "<resolved-major.minor.patch>" },
  "devDependencies": { "eslint-config-next": "<same version>" }
}
```

Also unify the product version: `apps/web/package.json:3` is `0.1.0` while `apps/backend/pyproject.toml:3` is `1.0.0`. Generate both from one source; do not hand-maintain a third vocabulary.

**Django** — `django==6.0.11` (`pyproject.toml:24`), classifier `Framework :: Django :: 6.0` (`:19`), `django-stubs==5.2.9` (`:79`). Move **forward** (6.1 → 6.2 LTS), never back to 5.2: Django does not support major-version downgrade, and this project hand-writes Django's internal tables, so a downgrade means reverse-diffing Django's own schema. **Separate PR** — it must not ride along with accounting fixes. Verify the target patch on the official Django download page at merge time.

---

### FIX-14 — Withdraw the absolute security claim

Confirmed present in the live GitHub description at HEAD:

> `Production-grade IRAS 2026-compliant accounting for Singapore SMBs — Double-entry, InvoiceNow/Peppol ready, 100% secure`

Replace with:

> `IRAS-oriented double-entry accounting for Singapore SMBs — InvoiceNow/Peppol coverage ledger, RLS-enforced tenant isolation with a trusted application role. See SECURITY.md for the threat model and registered architectural limits.`

This is not cosmetic: the claim is contradicted by the repository's **own** registered limit (a caller who can set the tenant GUC as `ledgersg_app` can read any organisation's rows). Add a standing gate so it cannot return:

```python
def test_no_absolute_security_claims_in_tracked_surfaces():
    import pathlib, re
    banned = re.compile(r"100%\s*secure", re.I)
    offenders = []
    for p in pathlib.Path(".").rglob("*.md"):
        if any(part in {"skills", "node_modules", ".git"} for part in p.parts):
            continue
        if banned.search(p.read_text(encoding="utf-8", errors="replace")):
            offenders.append(str(p))
    assert offenders == [], f"absolute security claim in: {offenders}"
```

> The GitHub description itself is not a tracked file — extend the claims registry to cover repo metadata and badges, or the gate protects only half the shop window.

---

### FIX-15 — Documentation defects (N-12, N-13)

`database_schema.sql:12511` still describes the pre-P257 rule:

```sql
COMMENT ON COLUMN gst.invoicenow_coverage_document.deadline IS
  'P258: post-filing, the earlier of the return''s ACTUAL filing date and its '
  'filing due date (the statutory pair). Pre-filing, an ESTIMATE: the earlier '
  'of the document''s own due date and the filing due date; a NULL due date '
  'yields the filing due date. The estimate is replaced when the ledger '
  're-materialises on the F5 compute seam.';
```

`database_schema.sql:12464` census "46 → 47/151" is stale against 47/154 — generate census cells from a mechanical parse rather than hand-writing them, and make the census gate **exact**, not "within parse tolerance".

---

## 5. Schema rungs (deploy-time only)

All three rungs follow the SQL-First ladder: append to `database_schema.sql`, bump the banner, insert the `core.schema_rung_history` row. **The application role must never execute these at runtime** (FIX-2).

### RUNG-1 (v1.2.88) — Explicit supply classification on tax codes

Removes the need for any heuristic, and unblocks FIX-4b.

```sql
-- §P258a: an explicit classification vocabulary, so coverage supply_type
-- never has to be inferred from rate/flag combinations.
ALTER TABLE gst.tax_code
    ADD COLUMN IF NOT EXISTS supply_classification VARCHAR(16);

-- Output codes: derive from the authoritative F5 supply box already seeded.
UPDATE gst.tax_code SET supply_classification = CASE f5_supply_box
        WHEN 1 THEN 'STANDARD_RATED'
        WHEN 2 THEN 'ZERO_RATED'
        WHEN 3 THEN 'EXEMPT'
        ELSE 'OUT_OF_SCOPE' END
WHERE is_output AND supply_classification IS NULL;

-- INPUT codes: NOT auto-derived. f5_supply_box is NULL on purchase codes;
-- assigning them by inference would relabel ordinary exempt purchases as
-- out-of-scope. Populate only after CA sign-off on the pre-flight census:
--   SELECT code, is_gst_charged, f5_supply_box, f5_purchase_box FROM gst.tax_code
--   WHERE is_input ORDER BY display_order;

ALTER TABLE gst.tax_code
    ADD CONSTRAINT ck_tax_code_supply_classification
    CHECK (supply_classification IS NULL OR supply_classification IN
           ('STANDARD_RATED','ZERO_RATED','EXEMPT','OUT_OF_SCOPE'));
```

Once every active code is populated, `_supply_type` reads `line.tax_code.supply_classification` directly and FIX-4's flag logic is deleted.

### RUNG-2 (v1.2.89) — Provenance, promised invariants, evidence immutability

```sql
-- §P258b: explicit provenance (N-10). Never infer from source_document_id:
-- that FK is ON DELETE SET NULL.
ALTER TABLE gst.invoicenow_coverage_document
    ADD COLUMN IF NOT EXISTS is_manual BOOLEAN NOT NULL DEFAULT FALSE;

UPDATE gst.invoicenow_coverage_document
   SET is_manual = TRUE
 WHERE source_document_id IS NULL AND created_by_id IS NOT NULL;

-- The invariant the table comment already promises (N-03).
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT ck_coverage_exclusion_has_reason
    CHECK (supply_type <> 'OUT_OF_SCOPE'
           OR (exclusion_reason IS NOT NULL AND btrim(exclusion_reason) <> ''));

-- Only a standard-rated supply carries GST (A06).
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT ck_coverage_gst_only_standard
    CHECK (supply_type = 'STANDARD_RATED' OR gst_amount = 0);

-- Manual compliance evidence is immutable once recorded (A04/A07).
-- Source-derived rows remain refreshable -- that is legitimate.
CREATE OR REPLACE FUNCTION gst.coverage_guard_manual_evidence()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.is_manual AND TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION
          'manual coverage evidence is immutable (org=%, ref=%)', OLD.org_id, OLD.document_ref
          USING ERRCODE = 'check_violation';
    END IF;
    IF TG_OP = 'DELETE' AND OLD.is_manual THEN
        RAISE EXCEPTION
          'manual coverage evidence cannot be deleted (org=%, ref=%)', OLD.org_id, OLD.document_ref
          USING ERRCODE = 'check_violation';
    END IF;
    RETURN CASE WHEN TG_OP = 'DELETE' THEN OLD ELSE NEW END;
END;
$$;

DROP TRIGGER IF EXISTS trg_coverage_guard_manual ON gst.invoicenow_coverage_document;
CREATE TRIGGER trg_coverage_guard_manual
    BEFORE UPDATE OR DELETE ON gst.invoicenow_coverage_document
    FOR EACH ROW EXECUTE FUNCTION gst.coverage_guard_manual_evidence();

REVOKE DELETE ON gst.invoicenow_coverage_document FROM ledgersg_app;
```

**Mandatory pre-flight** (both CHECKs will fail on violating legacy rows):

```sql
SELECT id, supply_type, gst_amount, exclusion_reason
FROM gst.invoicenow_coverage_document
WHERE (supply_type = 'OUT_OF_SCOPE'
       AND (exclusion_reason IS NULL OR btrim(exclusion_reason) = ''))
   OR (supply_type <> 'STANDARD_RATED' AND gst_amount <> 0);
```

> **Not fixed here, stated plainly:** `ON DELETE CASCADE` from `core.organisation` and `gst.return` (`schema:12470-12471`) still conflicts with the five-year record-retention obligation. `REVOKE DELETE` does not stop a cascade — cascades run as the FK owner. The correct remedy is a retention/legal-hold design covering account closure and org deletion, which needs a decision, not a patch. Registered as an open finding, not closed.

### RUNG-3 (v1.2.90) — Bank import identity

```sql
-- §P258c: two namespaces, two indexes. Never COALESCE external_id and
-- reference into one expression -- a bank reference must not collide with
-- another bank's external identifier. org_id included for the composite
-- tenant convention. Rows with NO identity stay allowed: two identical
-- same-day charges are legitimate transactions.
CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_external_identity
    ON banking.bank_transaction (org_id, bank_account_id, transaction_date, amount, btrim(external_id))
    WHERE external_id IS NOT NULL AND btrim(external_id) <> '';

CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_reference_identity
    ON banking.bank_transaction (org_id, bank_account_id, transaction_date, amount, btrim(reference))
    WHERE (external_id IS NULL OR btrim(external_id) = '')
      AND reference IS NOT NULL AND btrim(reference) <> '';
```

**Mandatory pre-flight:**

```sql
SELECT org_id, bank_account_id, transaction_date, amount, btrim(external_id) AS ident, count(*)
FROM banking.bank_transaction
WHERE external_id IS NOT NULL AND btrim(external_id) <> ''
GROUP BY 1,2,3,4,5 HAVING count(*) > 1;

SELECT org_id, bank_account_id, transaction_date, amount, btrim(reference) AS ident, count(*)
FROM banking.bank_transaction
WHERE (external_id IS NULL OR btrim(external_id) = '')
  AND reference IS NOT NULL AND btrim(reference) <> ''
GROUP BY 1,2,3,4,5 HAVING count(*) > 1;
```

> Existing duplicates are **evidence of past double-imports**, not noise. Adjudicate them (and any reconciliations attached to them) before applying the rung. Do not `DELETE … USING` blindly on a statutory ledger.

---

## 6. Test plan

```bash
# 1. Static gates
pytest apps/backend/tests/db/test_backend_no_runtime_ddl_p258.py -q
pytest apps/backend/tests/settings/test_production_renderers_p258.py -q

# 2. Domain suites
cd apps/backend
pytest apps/peppol/tests/ -k coverage -q
pytest apps/banking/tests/ -k "reconcil or import" -q

# 3. Concurrency (TransactionTestCase — real connections, not sequential calls)
pytest apps/backend/tests/peppol/test_declaration_race_p258.py -q
pytest apps/backend/tests/banking/test_import_race_p258.py -q

# 4. Fresh DB + all three rungs, then conformance
createdb ledgersg_pr2
psql ledgersg_pr2 -f apps/backend/database_schema.sql
pytest apps/backend/tests/ -k "schema or conformance or census" -q

# 5. Full suite + upgrade-signal lane
pytest -q
pytest -W error::DeprecationWarning -q --continue-on-collection-errors || true  # ratchet baseline

# 6. Frontend
cd apps/web && npm ci && npm run typecheck && npm run lint && npm audit --omit=dev
```

**RED-first requirement:** every test above must be run against `7269e42` **before** its patch and observed to fail for the stated reason. A test that passes before the fix is not evidence.

---

## 7. Risk

| Change | Risk | Mitigation |
|---|---|---|
| FIX-2 | The inline comment claims a **DB-router probe** depends on the swallowed exception. Removing it may turn a routing decision into a crash. | Inspect the router before merge; move the catch there with logging. Add `E097` so a genuinely missing schema fails at boot, not at first query. |
| FIX-3 | Previously auto-cleared ≤S$1.00 matches now refuse. Real workflows will break until an adjustment path exists. | Run the residual pre-flight query; quantify affected rows; ship the adjustment workflow before announcing. |
| FIX-4 | Reclassifies historical ZR documents from EXEMPT to ZERO_RATED. If any downstream read consumed the wrong label, totals move. | Coverage ledger is not the F5 source — verify that before merge. Re-materialise affected periods and diff. |
| FIX-4b | **Blocked.** Purchase-side classification unverified. | Do not merge until the tax-code census is reviewed and signed off. |
| FIX-7 | Rejects inputs previously accepted (notably `channel="OTHER"`, which used to 500 anyway). | Typed 400 replaces untyped 500 — strictly better. Update the OpenAPI/Zod contract and the frontend enum together. |
| FIX-9 + RUNG-3 | Index creation fails on existing duplicates; concurrent imports now block for the duration of the first import. | Mandatory pre-flight + adjudication. Bounded-batch import as a follow-up. |
| RUNG-2 | `is_manual` backfill is heuristic (`source_document_id IS NULL AND created_by_id IS NOT NULL`) and may mislabel legacy rows. | Review the backfill result set before applying the immutability trigger. |
| FIX-12 | Un-muting warnings may red the suite on third-party deprecations. | Separate non-blocking lane + shrink-only ratchet; do not flip the main lane at once. |
| FIX-13 | Django major upgrade touches hand-written internal tables. | Own PR, own schema diff, own green run. |

---

## 8. Not included / not verified

Explicitly **not** validated this pass — no claim is made about them:

dual JWT authentication seams (middleware vs DRF) · `return_service.py` decomposition · whether `generate_f5` uses `tax_point_date` (**N-08 impact depends on this**) · repository bloat / `skills/` separation · Argon2id activation · dedicated JWT signing key vs `SECRET_KEY` · PgBouncer pooling mode · WeasyPrint SSRF via `url_fetcher` · CSV formula injection on exports · lxml/UBL entity hardening · Celery tenant-context isolation · membership-cache revocation latency · **git-history secret/PII scan** · backup/restore drill · load/soak evidence · `USE_TZ` confirmation.

Also not done: **no test suite was executed, no build was run, no runtime behaviour was observed.** Every "after" snippet is a proposed patch, not merged code.

---

## 9. Merge gates

1. Every finding reproduced at `7269e42` with a RED test that fails for the stated reason.
2. FIX-4b and RUNG-1 input-code values signed off by a Singapore CA / GST specialist.
3. All three pre-flight queries run; duplicates and residuals adjudicated, not auto-deleted.
4. DB-router contract inspected and preserved (FIX-2).
5. Full suite green on a fresh DB with all rungs applied; census exact, not "within tolerance".
6. OpenAPI + Zod + frontend enums updated for the narrowed channel vocabulary and new error codes.
7. `CLAIMS_REGISTRY.md` rows added for each new proof test; repo description and badges brought under the same drift gate.
8. Retention/cascade conflict and the reconciliation adjustment workflow registered as **open**, not silently closed.
```

---

## Summary of what this pass changed

**Confirmed with line-level evidence:** F‑1, F‑2, A01–A09, the Django/Next pin drift, and the live `100% secure` description.

**Escalated:** A01 is worse than reported — the seed proves a zero-rated **export** is written to the compliance ledger as an **exempt supply** (`ZR: rate 0, is_gst_charged TRUE` → `EXEMPT`), which moves value between F5 Box 2 and Box 3 and therefore changes recoverable input tax. F‑2 is High, not Low–Medium: it is a fail-open path in a fail-closed codebase, and its stated premise (PostgreSQL erroring on absent `search_path` schemas) is not a real PostgreSQL behaviour.

**New, unreported defects:** the `channel="OTHER"` service/DB contradiction that returns HTTP 500; four unbounded string fields against bounded columns; a schema comment promising an exclusion invariant that nothing enforces; `external_id` collected then ignored for dedupe; an N+1 in the coverage build; classification reading the tax code's *current* rate instead of the line snapshot; issue-date vs tax-point period attribution; and a dead `filterwarnings` key under `-p no:warnings`.

**Corrected in PR‑1:** a provably dead `OUT_OF_SCOPE` branch, an incomplete classification heuristic, an unsafe manual-row discriminator (`ON DELETE SET NULL`), and an import index that disagrees with the service it protects.

**Refuted, including my own earlier suspicions:** `reconcile()` *is* atomic, and the `USING`-only UPDATE policy *is* safe — PostgreSQL reuses `USING` as `WITH CHECK`. Recording these stops them being re-reported as findings next round.

**Deliberately left open rather than guessed:** the purchase-side supply classification, the pre-filing deadline's statutory basis, the reconciliation adjustment workflow, and the retention/cascade conflict. Each has a named pre-flight and a decision owner. Shipping a confident wrong label into a statutory ledger would be worse than the defect it replaces.
