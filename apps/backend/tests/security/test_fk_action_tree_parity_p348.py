"""P348 (the P347 fix audited fresh — its class-completion): the WHOLE-TREE
FK-action parity gate.

The P347 gate pinned the eight columns the 12-31_2 report named; this wave's
whole-tree sweep (every first-party concrete model FK vs the live constraint
catalog) found the report's list was NOT exhaustive — ``AccountSubType.
account_type`` and ``BankTransaction.bank_account`` declare ``CASCADE``
against the DDL's bare NO ACTION, the same M-05 class both the report and
the P347 instance list missed. A list pins instances; this gate walks the
class.

The rule, per column (the model FK's ``db_column`` on its ``db_table``):

- the comparison target is the BASE single-column FK constraint
  (``conkey`` cardinality == 1). The composite org-scoped constraints the
  later rungs added (``conkey`` > 1) are the additive RLS-parity family —
  never the model's declaration surface — and are excluded (the
  ``journal.line.entry_id`` case: the base CASCADE + the composite bare
  would otherwise read as a conflict against a true mirror).
- PASS when the model's ``on_delete`` MIRRORS the mapped DDL action
  (``a`` → DO_NOTHING, ``c`` → CASCADE, ``r`` → RESTRICT, ``n`` → SET_NULL,
  ``d`` → SET_DEFAULT — the P347 file's map read ``'r' → PROTECT``, a latent
  bug never exercised by its eight rows; PostgreSQL ``confdeltype 'r'`` is
  SQL RESTRICT, which is Django ``RESTRICT``).
- PASS when the DDL is bare (NO ACTION) and the model is in the
  stricter-ORM allowance {SET_NULL, PROTECT, RESTRICT} — none of these
  plans child writes; they refuse earlier than the DB would (the
  ``Payment.contact`` / ``Payment.bank_account`` shape, and the P282/P318/
  P324 org-FK convention).
- FAIL otherwise — the M-05 class is exactly "the model plans child
  deletions (CASCADE) the base DDL never sanctioned", plus any future
  under-declaration.

Documented exclusions: third-party apps (``auth``, ``contenttypes``,
``sessions``, ``admin``, ``django_celery_beat`` — Django's ``Permission``
and celery-beat's ``PeriodicTask`` hard-code CASCADE against the DDL's NO
ACTION; the DDL is the guard, and no repo code path deletes those parents)
and ``AuditEventLog.org`` (the P81 immutability doctrine: the audit trail
carries NO FK by design — the trail survives the org).
"""

from __future__ import annotations

from typing import Any

import pytest
from django.apps import apps
from django.db import connection
from django.db import models as dj

# the corrected map (P348/B3 — the P347 file's 'r' → PROTECT was never
# exercised by its rows and is wrong: confdeltype 'r' is SQL RESTRICT)
ACTION_TO_ON_DELETE: dict[str, Any] = {
    "a": dj.DO_NOTHING,
    "r": dj.RESTRICT,
    "c": dj.CASCADE,
    "n": dj.SET_NULL,
    "d": dj.SET_DEFAULT,
}

THIRD_PARTY_APPS = {"auth", "contenttypes", "sessions", "admin", "django_celery_beat"}

# the P81 doctrine: the audit log's org AND user columns carry NO FK by
# design (the immutability doctrine — the trail survives both)
NO_CONSTRAINT_BY_DESIGN = {("AuditEventLog", "org"), ("AuditEventLog", "user")}

# the stricter-ORM allowance: the DDL is bare (NO ACTION) and the model
# refuses earlier in the ORM without planning any child write
ALLOWED_STRICTER = {dj.SET_NULL, dj.PROTECT, dj.RESTRICT}

# the conventional pair (the P282/P318/P324 doctrine, stated in the org
# fields' own comments): the model's PROTECT is the ORM-side mirror of the
# DDL's ON DELETE RESTRICT — both refuse the parent delete; PROTECT never
# plans child writes.
CONVENTIONAL_PAIR = (dj.RESTRICT, dj.PROTECT)


def _column_actions(schema: str, table: str, column: str) -> tuple[str | None, set[str]]:
    """The column's FK delete actions, split base/composite.

    The BASE single-column constraint (conkey cardinality 1) is the
    model's declaration surface. The composite org-scoped constraints
    (conkey > 1) are the additive RLS-parity family — a column can be
    covered ONLY by a composite (the settlement_allocation linked_*
    family: a rung DROPS the base FKs and replaces them with org-scoped
    composites, database_schema.sql:10353-10365), in which case the
    composite's action is the enforced truth and the model's stricter-ORM
    declaration governs.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT c.confdeltype, array_length(c.conkey, 1)
            FROM pg_constraint c
            JOIN pg_class t ON t.oid = c.conrelid
            JOIN pg_namespace n ON n.oid = t.relnamespace
            JOIN pg_attribute a ON a.attrelid = t.oid AND a.attname = %s
            WHERE c.contype = 'f' AND n.nspname = %s AND t.relname = %s
              AND a.attnum = ANY(c.conkey)
            """,
            [column, schema, table],
        )
        rows = [(str(r[0]), int(r[1])) for r in cursor.fetchall()]
    base = next((a for a, n in rows if n == 1), None)
    composites = {a for a, n in rows if n > 1}
    return base, composites


def _first_party_fk_sites() -> list[tuple[str, str, str, str, str, Any, str, str]]:
    """Every first-party concrete model FK with its DDL base action."""
    sites: list[tuple[str, str, str, str, str, Any, str, str]] = []
    for model in apps.get_models():
        if model._meta.app_label in THIRD_PARTY_APPS:
            continue
        raw = model._meta.db_table.replace('"', "")
        if "." in raw:
            schema, table = raw.split(".", 1)
        else:
            schema, table = "public", raw
        for field in model._meta.get_fields():
            # the isinstance narrow IS the many_to_one rule (ForeignKey is
            # the many_to-one relation type) — and it gives mypy the
            # column/remote_field attributes the walk reads
            if not isinstance(field, dj.ForeignKey):
                continue
            if (model.__name__, field.name) in NO_CONSTRAINT_BY_DESIGN:
                continue
            column: str = field.column
            on_delete: Any = field.remote_field.on_delete
            base, composites = _column_actions(schema, table, column)
            sites.append(
                (
                    model.__name__,
                    field.name,
                    schema,
                    table,
                    column,
                    on_delete,
                    base or (sorted(composites)[0] if composites else "-"),
                    "composite" if (base is None and composites) else "base",
                )
            )
    return sites


@pytest.mark.django_db
class TestFkActionTreeParityP348:
    def test_every_first_party_fk_mirrors_or_strictens_the_ddl(self) -> None:
        sites = _first_party_fk_sites()
        assert len(sites) > 40, "the walk must reach the model tree's FK surface"
        failures: list[str] = []
        for name, field, schema, table, column, model_action, ddl_letter, kind in sites:
            if ddl_letter == "-":
                failures.append(
                    f"{name}.{field}: no FK constraint at all on "
                    f"{schema}.{table}.{column} (an unmapped column — the "
                    "model declares a relation the DDL does not carry)"
                )
                continue
            ddl_action = ACTION_TO_ON_DELETE[ddl_letter]
            if model_action is ddl_action:
                continue
            if (ddl_action, model_action) == CONVENTIONAL_PAIR:
                continue
            if ddl_action is dj.DO_NOTHING and model_action in ALLOWED_STRICTER:
                continue
            failures.append(
                f"{name}.{field} ({schema}.{table}.{column}, {kind}): model "
                f"{getattr(model_action, '__name__', model_action)} vs DDL "
                f"{getattr(ddl_action, '__name__', ddl_action)} — the M-05 "
                "class (or an under-declaration); the model must mirror the "
                "DDL, carry the PROTECT mirror of DDL RESTRICT, or sit in "
                "the stricter-ORM allowance"
            )
        assert not failures, (
            "the whole-tree FK-action parity walk found divergences:\n  "
            + "\n  ".join(sorted(failures))
        )

    def test_the_two_p348_sites_are_now_do_nothing(self) -> None:
        """The sweep's two findings, pinned by name (the report's named-eight
        plus these two = the known M-05 register; the whole-tree row above
        guards the class)."""
        from apps.core.models import AccountSubType, BankTransaction

        assert (
            AccountSubType._meta.get_field("account_type").remote_field.on_delete
            is dj.DO_NOTHING
        )
        assert (
            BankTransaction._meta.get_field("bank_account").remote_field.on_delete
            is dj.DO_NOTHING
        )
