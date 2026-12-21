"""P282 Wave B — the statutory retention floor (report 2's
LSG26-M05, the ledger families' own retention policy;
``docs/REMEDIATION_PLAN_2026-12-21_P282.md`` §1).

The IRAS record-keeping doctrine: GST records are kept for at least
five years after the end of the accounting period. The P278 rung
guarded the PARENT cascade (an org with live statutory records
refuses deletion); this rung guards the RETURN's own lifecycle —
``retention_until`` is DERIVED (``period_end + 5 years``, a BEFORE
INSERT OR UPDATE trigger — never a writable value, never an app-side
stamp that a raw insert could skip), ``legal_hold`` is the owner's
hold, and a raw DELETE inside the floor (or during a hold) is
refused at the engine level with the doctrine named. The only path
past the floor is the authorised purge (Wave C — the session
carve-out ``app.retention_purge = 'authorised'``).
"""

from __future__ import annotations

from datetime import date

import pytest
from django.db import connection, transaction
from django.db.utils import DatabaseError

from apps.core.models import Organisation
from apps.core.models.gst_return import GSTReturn

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P282 Floor Org {suffix}",
        legal_name=f"P282 Floor {suffix} Pte Ltd",
        uen=f"202622{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"N9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(
    org: Organisation,
    *,
    start: date = date(2026, 1, 1),
    end: date = date(2026, 1, 31),
    status: str = "FILED",
) -> GSTReturn:
    """A FILED return by default — the statutory evidence the floor
    guards (a DRAFT is the app's own lifecycle, never filed)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2026, 2, 28),
        status=status,
    )


def _raw_delete_return(pk: str) -> None:
    """The raw DELETE attempt in a savepoint — the engine-level
    probe (the P278 lane's own idiom)."""
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute('DELETE FROM gst."return" WHERE id = %s', [pk])


class TestTheDerivedStamp:
    """The floor itself is data: ``retention_until`` rides every
    return row, derived from the period end — never writable."""

    def test_b1_the_stamp_is_period_end_plus_five_years(self) -> None:
        org = _make_org("S01")
        ret = _make_return(org)
        ret.refresh_from_db()
        assert ret.retention_until == date(2031, 1, 31)

    def test_b2_the_stamp_re_derives_on_a_period_change(self) -> None:
        """The re-derivation rides a DRAFT row — a FILED period
        never changes (the statutory guard's own doctrine); the
        draft's period edit is the app's own lifecycle."""
        org = _make_org("S02")
        ret = _make_return(org, status="DRAFT")
        ret.refresh_from_db()
        assert ret.retention_until == date(2031, 1, 31)
        GSTReturn.objects.filter(id=ret.id).update(
            period_start=date(2026, 2, 1),
            period_end=date(2026, 2, 28),
        )
        ret.refresh_from_db()
        assert ret.retention_until == date(2031, 2, 28)


class TestTheFloorGuard:
    """A raw DELETE inside the floor is refused at the engine level
    (the doctrine named); the only path past is the authorised
    purge's session carve-out."""

    def test_b3_the_raw_delete_inside_the_floor_is_refused(self) -> None:
        org = _make_org("F03")
        ret = _make_return(org)  # the floor runs to 2031-01-31
        with pytest.raises(DatabaseError) as excinfo:
            _raw_delete_return(str(ret.id))
        # the statutory guard's own refusal (the deletion policy's
        # home — the P282 purge arm is the sole exception)
        assert "statutory record" in str(excinfo.value)
        assert "P282" in str(excinfo.value)
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_b4_the_carve_out_path_deletes_a_past_floor_return(
        self,
    ) -> None:
        """The authorised purge's own half: a return PAST its floor
        (the period ended seven years back) deletes through the
        carve-out setting — the raw delete without it is still
        refused (the two-step authorisation, never a blanket
        permission)."""
        org = _make_org("F04")
        ret = _make_return(
            org,
            start=date(2019, 1, 1),
            end=date(2019, 1, 31),  # the floor ran out 2024-01-31
        )
        with pytest.raises(DatabaseError):
            _raw_delete_return(str(ret.id))  # no carve-out: refused
        assert GSTReturn.objects.filter(id=ret.id).exists()

        with (
            transaction.atomic(),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "SET LOCAL app.retention_purge = 'authorised'"
            )
            cursor.execute(
                'DELETE FROM gst."return" WHERE id = %s', [str(ret.id)]
            )
        assert not GSTReturn.objects.filter(id=ret.id).exists()

    def test_b5_the_legal_hold_blocks_a_past_floor_delete(self) -> None:
        org = _make_org("H05")
        ret = _make_return(
            org,
            start=date(2019, 2, 1),
            end=date(2019, 2, 28),  # past the floor — but HELD
        )
        with connection.cursor() as cursor:
            cursor.execute(
                'UPDATE gst."return" SET legal_hold = TRUE '
                "WHERE id = %s",
                [str(ret.id)],
            )
        with (
            pytest.raises(DatabaseError) as excinfo, transaction.atomic(),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "SET LOCAL app.retention_purge = 'authorised'"
            )
            cursor.execute(
                'DELETE FROM gst."return" WHERE id = %s',
                [str(ret.id)],
            )
        # the guard's purge arm demands legal_hold = FALSE — the
        # held row falls to the statutory refusal (the row survives)
        assert "statutory record" in str(excinfo.value)
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_b7_the_draft_lifecycle_is_the_apps_own(self) -> None:
        """A DRAFT return was never filed — no statutory evidence
        exists — the app's own draft deletion is unchanged (the
        floor guards the FILED record, never the draft lifecycle)."""
        org = _make_org("D07")
        ret = _make_return(
            org,
            start=date(2026, 1, 1),
            end=date(2026, 1, 31),
            status="DRAFT",
        )
        _raw_delete_return(str(ret.id))
        assert not GSTReturn.objects.filter(id=ret.id).exists()


class TestTheModelSurface:
    """The model carries the read side: the derived stamp + the
    hold flag ride the return row (the app's own disclosure)."""

    def test_b6_the_model_reads_the_stamp_and_the_hold(
        self,
    ) -> None:
        org = _make_org("M06")
        ret = _make_return(org)
        ret.refresh_from_db()
        assert ret.retention_until == date(2031, 1, 31)
        assert ret.legal_hold is False
