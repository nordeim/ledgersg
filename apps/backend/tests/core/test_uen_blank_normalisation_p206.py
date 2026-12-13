"""P206 (audit 2026-12-13 report 1: F-03) — the blank-UEN collision
closes: a UEN-less organisation stores NULL, not the empty string.

F-03's measured truth: ``uen VARCHAR(20) UNIQUE`` — the empty STRING
is a VALUE, so the SECOND UEN-less org collided on the constraint and
read ``400 "An organisation with this UEN already exists"`` — a
message that lies twice for a caller who filed no UEN at all. PG's
UNIQUE treats NULLs as distinct: the normalisation (blank → NULL) lets
UEN-less orgs register while a real duplicate UEN still refuses.
"""

import uuid
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.core.models import AppUser
from apps.core.services.organisation_service import create_organisation

pytestmark = pytest.mark.django_db


def _verified_user(domain: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"uen@{domain}",
        full_name="UEN Probe",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
        email_verified_at=timezone.now(),
    )
    user.set_password("testpassword123")
    user.save()
    return user


class TestUenBlankNormalisationP206:
    def test_two_uenless_orgs_register(self) -> None:
        """RED for F-03: the second UEN-less org registers — the blank
        stores NULL (UNIQUE's distinct-NULL semantics), and the
        misleading "UEN already exists" message never fires for a
        caller who filed no UEN."""
        user = _verified_user("p206uen.test")
        first = create_organisation(user=user, name="UEN-less A")
        second = create_organisation(user=user, name="UEN-less B")
        assert first.uen is None or first.uen == ""
        # the normalised shape: both land NULL, both distinct
        first.refresh_from_db()
        second.refresh_from_db()
        assert first.uen is None, "the blank UEN stores NULL, not ''"
        assert second.uen is None
        assert first.id != second.id

    def test_a_real_duplicate_uen_still_refuses(self) -> None:
        """The honest duplicate keeps refusing — the message is TRUE
        for a real UEN (the collision the constraint exists for)."""
        user = _verified_user("p206uen2.test")
        create_organisation(user=user, name="Dup A", uen="202612345D")
        with pytest.raises(Exception, match="UEN"):
            create_organisation(user=user, name="Dup B", uen="202612345D")

    def test_a_uencarrying_org_registers_unchanged(self) -> None:
        """The ordinary row: a real UEN persists verbatim."""
        user = _verified_user("p206uen3.test")
        org = create_organisation(user=user, name="Carrying", uen="202612349Z")
        org.refresh_from_db()
        assert org.uen == "202612349Z"
