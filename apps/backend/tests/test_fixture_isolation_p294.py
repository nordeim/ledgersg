"""P294/Wave A — the fixture's own name (the mirror's own isolation).

The owner's z-mirror feedback channel (docs/z_sandbox_deploy_run_tests_log.md,
the post-P293 rebuild at HEAD dcfecef4): the backend suite died with
3544 ``organisation_uen_key`` UniqueViolations on the hardcoded UEN
``123456789A`` — 100 failed / 1772 errors across 281 files. The root
cause: the shared ``test_organisation`` fixture (tests/conftest.py:93)
and the test_api_endpoints.py local twin hardcode the SAME natural-key
value, so under ``--reuse-db`` any committed row with that UEN (a
``transaction=True`` class whose teardown never ran — a crashed run,
a killed concurrent process, the mirror's exact stale-PID shape)
poisons every later fixture use. The log's own prescription:
"unique UEN per fixture / test" — the same discipline the suite
already applies at 30+ per-test sites (``uen=f"T{uuid...}"``).

The contract this file pins:
  a1 — the shared fixture mints a VALID, run-unique UEN (never the
       legacy literal, never a repeat across draws);
  a2 — a committed legacy row never blocks the next fixture-shaped
       org creation (the poisoned-volume survival — the mirror's
       exact failure, reproduced as the RED matrix);
  a3 — the test_api_endpoints.py local twin mints the same
       run-unique shape (the second entry point closed).
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import TYPE_CHECKING, Any

import pytest

from apps.core.models import Organisation
from apps.core.validators import validate_uen

if TYPE_CHECKING:
    from apps.core.models import AppUser

# the legacy literal the mirror died on — the shape the fixture must
# NEVER mint again
_LEGACY_UEN = "123456789A"

# the fixture's own value shape (the local-company UEN form the
# fixture carried pre-P294 — value-shape-preserving, so no downstream
# assertion that reads the format can flip)
_UEN_LOCAL_COMPANY = r"^\d{9}[A-Z]$"


def _org_kwargs(uen: str) -> dict[str, Any]:
    """The fixture's own org shape (the conftest field set)."""
    return {
        "id": uuid.uuid4(),
        "name": "P294 Isolation Org",
        "legal_name": "P294 Isolation Pte Ltd",
        "uen": uen,
        "entity_type": "PRIVATE_LIMITED",
        "gst_registered": True,
        "gst_reg_number": "M12345678K",
        "gst_reg_date": date(2024, 1, 1),
        "fy_start_month": 1,
        "base_currency": "SGD",
        "is_active": True,
    }


@pytest.mark.django_db
class TestTheFixturesOwnNameP294:
    """a1 — the shared fixture's UEN is valid and run-unique."""

    def test_a1_the_shared_fixture_mints_a_valid_run_unique_uen(
        self, test_organisation: Organisation
    ) -> None:
        from tests.conftest import unique_uen

        minted = test_organisation.uen
        assert minted is not None, "the fixture UEN must be set"
        # never the legacy literal (the mirror's poison value)
        assert minted != _LEGACY_UEN, (
            "the shared fixture still hardcodes the legacy UEN — "
            "the mirror's 3544-UniqueViolation class stays open"
        )
        # the fixture's own value shape, and the ACRA validator
        import re

        assert re.match(_UEN_LOCAL_COMPANY, minted), (
            f"the fixture UEN left the local-company shape: {minted}"
        )
        assert validate_uen(minted) is True

        # run-unique: 100 fresh draws never repeat the minted value
        # or each other (the uuid-seeded discipline)
        seen = {minted}
        for _ in range(100):
            draw = unique_uen()
            assert draw != _LEGACY_UEN
            assert validate_uen(draw) is True
            assert draw not in seen, f"the UEN draw repeated: {draw}"
            seen.add(draw)

    def test_a3_the_api_endpoints_twin_mints_the_same_shape(
        self, test_organisation: Organisation
    ) -> None:
        """The test_api_endpoints.py local ``test_organisation``
        fixture (the second hardcoded-UEN entry point) adopts the
        same run-unique mint — read through its own module so the
        pin follows the twin, not a copy."""
        import inspect
        import re

        import tests.test_api_endpoints as endpoints_module

        source = inspect.getsource(endpoints_module.test_organisation)
        assert "123456789A" not in source, (
            "the test_api_endpoints twin still hardcodes the legacy UEN"
        )
        assert "unique_uen" in source, (
            "the twin must ride the same run-unique mint as the shared fixture"
        )
        # and the twin's own org (this test's fixture IS the conftest
        # one; the twin is pinned by source above) carries a valid UEN
        assert test_organisation.uen is not None
        assert re.match(_UEN_LOCAL_COMPANY, test_organisation.uen)


@pytest.mark.django_db(transaction=True)
class TestThePoisonedVolumeP294:
    """a2 — the mirror's exact failure, reproduced then closed.

    A committed legacy-UEN row (a crashed transaction=True run's
    residue under --reuse-db) must NEVER block the next fixture-shaped
    org creation. The unmanaged models are never flushed by
    pytest-django, so this class owns its cleanup (the p276 idiom).
    """

    @pytest.fixture(autouse=True)
    def _cleanup_the_committed_world(self) -> Any:
        """P295/L-2 — the cleanup runs on BOTH sides of the test. The
        teardown arm keeps a passing run's world clean; the SETUP arm
        (new) deletes a prior run's crash residue BEFORE the poison
        insert — a run killed mid-a2 (the mirror's stale-PID class,
        the very scenario this file reproduces) left the committed
        legacy-UEN row behind, and the next run's a2 failed with
        IntegrityError at its own poison insert: the pin was the
        poison. Crash-residue-idempotent now."""
        from django.db import connection

        def _sweep() -> None:
            with connection.cursor() as cursor:
                cursor.execute("SET session_replication_role = replica")
                cursor.execute(
                    "DELETE FROM core.organisation WHERE uen = %s",
                    [_LEGACY_UEN],
                )
                cursor.execute(
                    "DELETE FROM core.organisation WHERE name = 'P294 Isolation Org'"
                )
                cursor.execute("SET session_replication_role = DEFAULT")

        _sweep()  # the setup arm: a crashed predecessor's residue
        yield
        _sweep()  # the teardown arm: this run's own committed world

    def test_a2_a_committed_legacy_uen_never_blocks_the_next_org(
        self, test_user: AppUser
    ) -> None:
        from tests.conftest import unique_uen

        # the poison: a committed row carrying the legacy literal —
        # exactly the residue the mirror's killed concurrent run left
        Organisation.objects.create(**_org_kwargs(_LEGACY_UEN))

        committed = set(Organisation.objects.values_list("uen", flat=True))
        assert _LEGACY_UEN in committed

        # the fixture's own draw never lands on a committed value,
        # and the fixture-shaped creation succeeds BESIDE the poison
        for _ in range(25):
            draw = unique_uen()
            assert draw not in committed
        org = Organisation.objects.create(**_org_kwargs(unique_uen()))
        assert org.uen is not None
        assert org.uen != _LEGACY_UEN
        assert validate_uen(org.uen) is True
