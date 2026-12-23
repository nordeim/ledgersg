"""P296 Wave B — the emit catch's own name (the P219 doctrine lands
on both recovery arms).

The P295/D3 seam treated ANY ``IntegrityError`` from the
``_emit_recovery_row`` emit as the losing-racer idempotent outcome.
The compensating arm's catch sat in front of the pre-existing
audit-outage handler; the resumable arm's inner-savepoint catch
swallowed the emit failure and published. A FOREIGN integrity
violation (a different unique constraint, an FK violation, a future
NOT NULL added to the trail) would answer ``ok`` with no error row
— the audit-outage doctrine's own masked class.

The fix narrows both catches to the NAMED violation alone
(``uq_event_log_recovery_completes``, sqlstate 23505 — the P219
doctrine: the catch consults the sqlstate + the constraint NAME;
every other violation surfaces honestly through the arm's existing
audit-outage family). The pins:

- b1a–b1d: the discriminator's unit matrix (the named violation
  alone is True — a different name, a different sqlstate, or no
  cause at all is False);
- b2 (RED): the compensating arm + a FOREIGN violation → the
  audit-outage errors row + the surviving sibling, never ``ok``;
- b2b (control): the compensating arm + the NAMED violation → the
  idempotent ``ok`` (the P295 contract holds);
- b2c (the narrowing invariant): a 23505 from a DIFFERENT
  constraint on the compensating arm → the outage class (the
  sqlstate alone is never sufficient);
- b3 (RED): the resumable arm + a FOREIGN violation → the publish
  does NOT proceed silently (the arm's own no-publish outage copy);
- b3b (control): the resumable arm + the NAMED violation → the
  publish proceeds (the b5g synthetic twin; b5g itself stays the
  REAL-DB interleave pin);
- b3c (the narrowing invariant): a 23505 from a DIFFERENT
  constraint on the resumable arm → the re-raise (never the
  idempotent pass).
"""

from __future__ import annotations

import io
import json
import time
from datetime import date
from typing import TYPE_CHECKING, Any
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError

from apps.core.models import AuditEventLog, Organisation
from apps.core.models.gst_return import GSTReturn
from apps.core.services import retention_service

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.django_db


class _FakeDiag:
    """The psycopg diag surface the cause-walk reads."""

    def __init__(self, constraint_name: str, sqlstate: str) -> None:
        self.constraint_name = constraint_name
        self.sqlstate = sqlstate


class _FakeCause(BaseException):
    """The DB error surface (the cause must be an exception — the
    psycopg3 shape): ``diag`` + the sqlstate both on the cause
    (the coverage_service idiom)."""

    def __init__(self, constraint_name: str, sqlstate: str) -> None:
        self.diag = _FakeDiag(constraint_name, sqlstate)
        self.sqlstate = sqlstate
        super().__init__(f"{sqlstate} on {constraint_name}")


def _synthetic(
    sqlstate: str, constraint: str
) -> IntegrityError:
    """A Django-shaped IntegrityError carrying the DB cause — the
    discriminator must read the cause-walk, never the message."""
    exc = IntegrityError(
        f'duplicate key value violates unique constraint "{constraint}"'
    )
    exc.__cause__ = _FakeCause(constraint, sqlstate)
    return exc


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P296 Emit Narrowing Org {suffix}",
        legal_name=f"P296 {suffix} Pte Ltd",
        uen=f"202626{suffix}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"Q9{suffix}Y",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2019, 1, 1),
        period_end=date(2019, 1, 31),
        filing_due_date=date(2019, 2, 28),
        status="FILED",
    )


def _run(*args: str) -> str:
    out = io.StringIO()
    call_command(
        "retention_purge_admin", *args, stdout=out, stderr=out
    )
    return out.getvalue()


def _fail(*args: str) -> str:
    out = io.StringIO()
    with pytest.raises(CommandError) as excinfo:
        call_command(
            "retention_purge_admin", *args, stdout=out, stderr=out
        )
    return str(excinfo.value) + "\n" + out.getvalue()


def _stage_sibling_old(
    directory: Path, return_id: Any, digest_doc: dict[str, Any]
) -> Path:
    from apps.core.services.retention_service import (
        _STAGING_IN_FLIGHT_GRACE_SECONDS,
    )

    sibling = directory / f"return_{return_id}.json.{uuid4().hex}.staging"
    sibling.write_text(
        json.dumps(digest_doc, sort_keys=True, separators=(",", ":")),
        encoding="utf-8",
    )
    old = time.time() - _STAGING_IN_FLIGHT_GRACE_SECONDS - 60
    import os

    os.utime(sibling, (old, old))
    return sibling


def _purge_one(
    test_user: Any, tmp_path: Any, suffix: str
) -> tuple[Organisation, GSTReturn, Path]:
    org = _make_org(suffix)
    ret = _make_return(org)
    _run(
        "--purge", "--return", str(ret.id),
        "--archive-dir", str(tmp_path),
        "--as-user", test_user.email, "--commit",
    )
    return org, ret, tmp_path / f"return_{ret.id}.json"


def _recovery_rows(org: Organisation) -> list[AuditEventLog]:
    return list(
        AuditEventLog.objects.filter(
            action="RETENTION_PURGE_RECOVERED", entity_id=org.id
        )
    )


def _emit_raiser(exc: BaseException) -> Any:
    def _raise(**_kwargs: Any) -> None:
        raise exc

    return _raise


class TestTheDiscriminatorsOwnMatrix:
    """b1 — the named violation ALONE is the idempotent class."""

    def test_b1a_the_named_violation_is_true(self) -> None:
        assert retention_service._is_recovery_completion_unique_violation(
            _synthetic("23505", "uq_event_log_recovery_completes")
        )

    def test_b1b_a_different_constraint_is_false(self) -> None:
        assert not (
            retention_service._is_recovery_completion_unique_violation(
                _synthetic("23505", "uq_gst_return_f5_f8_period")
            )
        )

    def test_b1c_a_foreign_sqlstate_is_false(self) -> None:
        assert not (
            retention_service._is_recovery_completion_unique_violation(
                _synthetic("23503", "uq_event_log_recovery_completes")
            )
        )

    def test_b1d_no_cause_is_false(self) -> None:
        bare = IntegrityError("a bare django-side violation")
        assert not (
            retention_service._is_recovery_completion_unique_violation(
                bare
            )
        )


class TestTheCompensatingArmNarrowing:
    """b2 — the compensating arm's catch consults the NAME: a
    foreign violation is the audit-outage class (the errors row +
    the surviving sibling), never the idempotent ok."""

    def test_b2_a_foreign_violation_is_the_outage_class(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "B2")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_old(tmp_path, ret.id, doc)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_emit_recovery_row",
                _emit_raiser(_synthetic("23503", "some_foreign_fk")),
            )
            out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "could not land" in out, (
            "a FOREIGN integrity violation takes the arm's "
            "audit-outage handling — the P295 shape answered the "
            "idempotent ok with no error row"
        )
        assert "1 unverifiable" in out, (
            "the outage row lands in the unverifiable bucket — the "
            "P295 shape answered the idempotent ok with no row"
        )
        assert "RECOVERED" not in out
        assert staging.exists(), (
            "the sibling survives for the next --verify (the "
            "outage doctrine)"
        )
        assert len(_recovery_rows(org)) == 0

    def test_b2b_the_named_violation_keeps_the_idempotent_ok(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "B2B")
        doc = json.loads(final.read_text(encoding="utf-8"))
        _stage_sibling_old(tmp_path, ret.id, doc)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_emit_recovery_row",
                _emit_raiser(
                    _synthetic(
                        "23505", "uq_event_log_recovery_completes"
                    )
                ),
            )
            out = _run("--verify", "--archive-dir", str(tmp_path))

        assert "1 ok" in out, (
            "the NAMED violation stays the P295 idempotent contract"
        )
        assert "could not land" not in out
        assert "RECOVERED" not in out
        assert len(_recovery_rows(org)) == 0

    def test_b2c_a_23505_from_a_different_constraint_is_the_outage(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The P219 narrowing invariant: the sqlstate alone is never
        sufficient."""
        org, ret, final = _purge_one(test_user, tmp_path, "B2C")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_old(tmp_path, ret.id, doc)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_emit_recovery_row",
                _emit_raiser(
                    _synthetic("23505", "uq_event_log_action_ck")
                ),
            )
            out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "could not land" in out, (
            "a 23505 from a DIFFERENT unique constraint is a "
            "foreign violation — the outage class, never the ok"
        )
        assert "1 ok" not in out
        assert staging.exists()


class TestTheResumableArmNarrowing:
    """b3 — the resumable arm's inner-savepoint catch consults the
    NAME: a foreign violation re-raises into the arm's own
    audit-outage family — never a silent un-audited publish."""

    def test_b3_a_foreign_violation_never_publishes_silently(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "B3")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_emit_recovery_row",
                _emit_raiser(_synthetic("23503", "some_foreign_fk")),
            )
            out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "could not be audited" in out, (
            "a FOREIGN violation re-raises into the arm's "
            "audit-outage family — the P295 shape swallowed it and "
            "published un-audited"
        )
        assert "no publish happened" in out
        assert "RECOVERED" not in out
        assert not final.exists(), (
            "the publish never ran (reached_link stays False)"
        )
        assert staging.exists()
        assert len(_recovery_rows(org)) == 0

    def test_b3b_the_named_violation_keeps_the_publish(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "B3B")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_emit_recovery_row",
                _emit_raiser(
                    _synthetic(
                        "23505", "uq_event_log_recovery_completes"
                    )
                ),
            )
            out = _run("--verify", "--archive-dir", str(tmp_path))

        assert "RECOVERED" in out, (
            "the NAMED violation keeps the b5g contract: the "
            "evidence still publishes"
        )
        assert "could not be audited" not in out
        assert final.exists(), "the publish ran (reached_link)"
        assert not staging.exists()

    def test_b3c_a_23505_from_a_different_constraint_re_raises(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The P219 narrowing invariant on the resumable arm."""
        org, ret, final = _purge_one(test_user, tmp_path, "B3C")
        doc = json.loads(final.read_text(encoding="utf-8"))
        _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_emit_recovery_row",
                _emit_raiser(
                    _synthetic("23505", "uq_event_log_action_ck")
                ),
            )
            out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "could not be audited" in out, (
            "a 23505 from a DIFFERENT constraint re-raises — never "
            "the idempotent pass"
        )
        assert "RECOVERED" not in out
        assert not final.exists()
