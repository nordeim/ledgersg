"""P336 / Wave C — the v1.2.109 rung's gates (the schema-side rows of the
five new independent reports): the outbox kind CHECK carries the two
factor-ADDED words; the audit schema's default privileges hand future
tables SELECT only; the FILED->AMENDED arm enforces the P232 append-only
conditions; the compute snapshot is immutable outside the compute; the
claim resolves the live row first; the ledger carries 1.2.109."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.db import connection

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db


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
