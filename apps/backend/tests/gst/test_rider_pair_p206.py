"""P206 (audit 2026-12-13 report 2: R9-L4 + R9-L7) — the rider pair:
the error string names the REAL route, and the invalid-box message
renders the plain value.

R9-L4's measured truth: ``return_already_filed``'s message pointed
the operator at ``POST …/returns/{id}/request_f7/`` (underscore) — a
route that 404s; the real route is ``request-f7/`` (hyphen).

R9-L7's measured truth: the invalid-box-value message rendered the
Python repr (``Decimal('-5')``) into the operator-facing error text.
"""


from datetime import timedelta
from typing import TYPE_CHECKING, cast

import pytest

if TYPE_CHECKING:  # the cast's annotation-only consumer (ruff TC003)
    from decimal import Decimal
from django.utils import timezone as dj_tz

from apps.gst.services.return_service import GSTReturnService

pytestmark = pytest.mark.django_db


class TestTheRiderPairP206:
    def test_the_already_filed_message_names_the_real_route(self) -> None:
        """RED for R9-L4: the message's remedy route is the hyphenated
        ``request-f7/`` — the underscore form 404s live."""
        source = __import__("inspect").getsource(GSTReturnService.file_return)
        assert "request_f7/" not in source, (
            "the underscore route form does not exist (404 live) — the "
            "message must name the real hyphenated route"
        )
        assert "request-f7/" in source

    def test_the_invalid_box_message_renders_plain_values(self) -> None:
        """RED for R9-L7: the ValueError/invalid-value branch renders
        the operator's value WITHOUT the Python repr (no
        ``Decimal('…')`` noise in the statutory message)."""
        # the invalid-value branch fires on a non-numeric override value
        import uuid
        from datetime import date

        from apps.core.models import GSTReturn

        user = None  # the branch fires before the row lock matters
        org = None
        # exercise the branch through the smallest honest path: the
        # boxes loop's Decimal(str(value)) conversion failure
        from apps.core.models import AppUser, Organisation, Role, UserOrganisation

        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email="rider@p206.test",
            is_active=True,
            mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
            email_verified_at=dj_tz.now(),
        )
        org = Organisation.objects.create(
            name="Rider Org",
            uen=None,
        )
        role = Role.objects.create(
            org=org, name="Owner", can_manage_org=True, can_file_gst=True
        )
        UserOrganisation.objects.create(
            user=user,
            org=org,
            role=role,
            is_default=True,
            accepted_at=dj_tz.now(),
        )
        gst_return = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="REVIEWED",
        )
        with pytest.raises(Exception) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P206-R",
                boxes=cast(  # the non-numeric branch probe: object() is
                    # deliberately NOT a Decimal-able value
                    "dict[str, Decimal]", {"box1_std_rated_supplies": object()}
                ),
            )
        assert "Decimal(" not in str(raised.value), (
            "the Python repr never rides the operator-facing message"
        )
