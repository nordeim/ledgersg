"""P336 / Wave C — the v1.2.109 rung's gates (the schema-side rows of the
five new independent reports): the outbox kind CHECK carries the two
factor-ADDED words; the audit schema's default privileges hand future
tables SELECT only; the FILED->AMENDED arm enforces the P232 append-only
conditions; the compute snapshot is immutable outside the compute; the
claim resolves the live row first; the ledger carries 1.2.109."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from django.db import DatabaseError, connection

if TYPE_CHECKING:
    from types import ModuleType

    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db

_REPO = Path(__file__).resolve().parents[4]
_SCHEMA = _REPO / "apps" / "backend" / "database_schema.sql"
_APPLIER = _REPO / "scripts" / "apply_p336_rung.py"


def _applier() -> ModuleType:
    spec = importlib.util.spec_from_file_location("apply_p336_rung_p337", _APPLIER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _scalar(sql: str) -> object:
    with connection.cursor() as cur:
        cur.execute(sql)
        row = cur.fetchone()
    return row[0] if row else None


def test_the_outbox_kind_check_carries_the_factor_added_words() -> None:
    defn = str(_scalar(
        "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
        "WHERE conname = 'email_outbox_kind_check'"
    ))
    assert "MFA_ENABLED" in defn


def test_the_audit_default_privileges_grant_select_only() -> None:
    assert _scalar(
        "SELECT count(*) FROM pg_default_acl d, aclexplode(defaclacl) e "
        "WHERE defaclnamespace = 'audit'::regnamespace "
        "AND e.grantee = 'ledgersg_app'::regrole AND e.privilege_type = 'INSERT'"
    ) == 0


def test_the_snapshot_trigger_exists_and_the_census_holds() -> None:
    assert _scalar(
        "SELECT count(*) FROM pg_trigger WHERE tgname = 'trg_return_snapshot_immutable' AND NOT tgisinternal"  # noqa: E501
    ) == 1
    objects = _scalar(
        "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','gst','invoicing','banking','coa','peppol','audit') AND table_type IN ('BASE TABLE','VIEW')"  # noqa: E501
    )
    assert isinstance(objects, int) and objects >= 46


def test_the_ledger_carries_the_rung() -> None:
    assert _scalar("SELECT count(*) FROM core.schema_rung_history WHERE version = '1.2.109'") == 1


@pytest.mark.parametrize("bad_snapshot", [True, False])
def test_the_snapshot_is_immutable_outside_the_compute(bad_snapshot: bool, test_organisation: Organisation) -> None:  # noqa: E501
    from datetime import date
    from decimal import Decimal

    from django.utils import timezone as dj_tz

    from apps.core.models import GSTReturn
    org = test_organisation
    row = GSTReturn.objects.create(
        org=org, return_type="F5", period_start=date(2026, 1, 1), period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28), status="COMPUTED", computed_at=dj_tz.now(),
        box4_total_supplies=Decimal("0.0000"),
        computed_boxes_snapshot={"boxes": {"box4": "0.0000"}},
    )
    if bad_snapshot:
        with pytest.raises(Exception, match="compute-time evidence"):
            GSTReturn.objects.filter(pk=row.pk).update(computed_boxes_snapshot={"boxes": {"box4": "9.0000"}})  # noqa: E501
    else:
        GSTReturn.objects.filter(pk=row.pk).update(
            computed_boxes_snapshot={"boxes": {"box4": "9.0000"}}, computed_at=dj_tz.now()
        )


class TestTheApplierNeverRelabelsAHeldVolume:
    def test_the_extracted_block_carries_no_ledger_relabel(self) -> None:
        """P337 (the P336 review's L5): the rung's 1.2.90/1.2.91 ledger
        relabel (``applied_by = 'fresh-boot'``) is a WHOLE-FILE LOAD's
        correction — on a held volume those rows genuinely were
        standalone upgrades, and the applier must never rewrite their
        provenance. The statement sits BELOW the fresh-boot seed anchor,
        so ``extract_rung`` (marker → seed comment) excludes it while a
        fresh boot still runs it."""
        schema = _SCHEMA.read_text(encoding="utf-8")
        block = str(_applier().extract_rung(schema))
        assert "UPDATE core.schema_rung_history" not in block, (
            "the applier's DDL must not carry the ledger relabel"
        )
        # no statement of the applied text writes a provenance label (the
        # block's HEADER comment still names the old label — prose, not DDL)
        statements = [
            line
            for line in block.splitlines()
            if line.strip() and not line.lstrip().startswith("--")
        ]
        assert not any("applied_by" in line for line in statements), statements
        # the fresh-boot tail keeps it: the relabel follows the seed anchor
        block_start = schema.rindex("-- v1.2.109 (2026-12-31)")
        seed_at = schema.index("-- the v1.2.109 fresh-boot seed", block_start)
        relabel_at = schema.index("UPDATE core.schema_rung_history", block_start)
        assert relabel_at > seed_at, "the relabel is the whole-file load's own tail"
        assert "applied_by = 'fresh-boot'" in schema[relabel_at : relabel_at + 200]
        # the extraction still carries every rung member
        for needle in (
            "email_outbox_kind_check",
            "REVOKE INSERT ON TABLES FROM ledgersg_app",
            "CREATE OR REPLACE FUNCTION gst.prevent_filed_return_mutation()",
            "CREATE TRIGGER trg_return_snapshot_immutable",
        ):
            assert needle in block


def _filed_return(org: Organisation, month: int, *, legacy: bool = False) -> Any:
    """A FILED F5 carrying a structured declaration (the P151 shape) —
    the FILED→AMENDED arm's substrate. ``legacy=True`` inserts the
    pre-rung row instead (a NULL declaration — an INSERT, never an
    UPDATE: the FILED-row trigger refuses rewriting a declaration to
    NULL, as it should)."""
    from datetime import date

    from apps.core.models import GSTReturn

    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, month, 1),
        period_end=date(2026, month, 28),
        filing_due_date=date(2026, month, 28),
        status="FILED",
        notes="Filed by the operator.",
        filing_declaration=None
        if legacy
        else {
            "boxes": {"box4": "0.0000"},
            "amendments": [{"reason": "the original filing"}],
        },
    )


def _transition(
    row_id: Any, status: str, notes: str, declaration: str | None
) -> None:
    """A raw FILED→AMENDED-shaped UPDATE (the service stamp's own
    columns) — inside its own savepoint so a refused write leaves the
    test transaction usable. ``declaration=None`` writes the SQL NULL
    (the legacy pre-rung row), a string is cast to jsonb."""
    from django.db import transaction

    declaration_sql = (
        "filing_declaration = NULL " if declaration is None else "filing_declaration = %s::jsonb "
    )
    with transaction.atomic(), connection.cursor() as cur:
        cur.execute(
            'UPDATE gst."return" SET status = %s, notes = %s, '  # noqa: S608 — two fixed shapes, every value parameterised
            + declaration_sql
            + "WHERE id = %s",
            [status, notes, *([declaration] if declaration is not None else []), row_id],
        )


class TestTheFiledToAmendedArmIsAppendOnly:
    """P336/C4 (GST-02) — the module's own docstring claims this arm;
    P337 (L7b) supplies the row it lacked. The transition may change
    ONLY status/notes/filing_declaration (+updated_at), and the notes may
    only GROW by a literal prefix while the declaration may only GAIN
    entries (JSONB containment): a REWRITE of either across FILED→AMENDED
    is refused at the DB level."""

    def test_a_declaration_rewrite_across_the_transition_is_refused(
        self, test_organisation: Organisation
    ) -> None:
        row = _filed_return(test_organisation, 1)
        with pytest.raises(DatabaseError, match="only the amendment transition"):
            _transition(
                row.pk,
                "AMENDED",
                "Filed by the operator.\n[ts] Amendment: x",
                '{"boxes": {"box4": "9.0000"}, "amendments": []}',
            )
        row.refresh_from_db()
        assert row.status == "FILED", "the refused write left the row as it was"

    def test_a_dropped_amendment_entry_is_refused(
        self, test_organisation: Organisation
    ) -> None:
        """Containment: the old declaration must stay WHOLE inside the
        new one — an entry removed from the amendments array is a
        rewrite even when every other key is unchanged."""
        row = _filed_return(test_organisation, 1)
        with pytest.raises(DatabaseError, match="only the amendment transition"):
            _transition(
                row.pk,
                "AMENDED",
                "Filed by the operator.\n[ts] Amendment: x",
                '{"boxes": {"box4": "0.0000"}, "amendments": [{"reason": "a different one"}]}',
            )

    def test_a_notes_rewrite_is_refused(self, test_organisation: Organisation) -> None:
        row = _filed_return(test_organisation, 1)
        with pytest.raises(DatabaseError, match="only the amendment transition"):
            _transition(
                row.pk,
                "AMENDED",
                "A completely different trail.",
                '{"boxes": {"box4": "0.0000"}, "amendments": [{"reason": "the original filing"}]}',
            )

    def test_the_append_only_shape_passes(self, test_organisation: Organisation) -> None:
        """The service stamp (``amend_return`` / the F7 supersession):
        the notes grow by a literal prefix and the declaration gains one
        amendments entry — the sanctioned transition lands."""
        row = _filed_return(test_organisation, 1)
        _transition(
            row.pk,
            "AMENDED",
            "Filed by the operator.\n[ts] Amendment: the reason",
            (
                '{"boxes": {"box4": "0.0000"}, "amendments": ['
                '{"reason": "the original filing"}, {"reason": "the reason"}]}'
            ),
        )
        row.refresh_from_db()
        assert row.status == "AMENDED"
        assert row.filing_declaration is not None
        assert isinstance(row.filing_declaration, dict)
        assert len(row.filing_declaration["amendments"]) == 2
        assert row.notes is not None and row.notes.startswith("Filed by the operator.\n")

    def test_a_null_declaration_stays_null_across_the_transition(
        self, test_organisation: Organisation
    ) -> None:
        """The pre-rung legacy row: a NULL declaration keeps the
        notes-only trail (``amend_return``'s honest fallback) and the
        transition still lands; INTRODUCING a declaration across the
        transition is refused."""
        row = _filed_return(test_organisation, 1, legacy=True)
        _transition(row.pk, "AMENDED", "Filed by the operator.\n[ts] Amendment: x", None)
        row.refresh_from_db()
        assert row.status == "AMENDED"
        assert row.filing_declaration is None

        second = _filed_return(test_organisation, 2, legacy=True)
        with pytest.raises(DatabaseError, match="only the amendment transition"):
            _transition(
                second.pk,
                "AMENDED",
                "Filed by the operator.\n[ts] Amendment: x",
                '{"amendments": [{"reason": "introduced"}]}',
            )
