"""Provision the P105 screenshot throwaway org (the DPO console surfaces).

Registers a throwaway owner (ORM — the dev DB), creates their org, and
seeds ONE assessed breach record through the P104-B service (the
log_breach + assess_breach round-trip — the record the DPO console
renders: the class/status/scale badges + the assessed outcome) and one
OPEN record (the Assess affordance's row). Demo org is never touched.
Mirrors scripts/provision_p104_screenshot.py.
"""

import datetime
import os
import sys

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "apps", "backend"))
)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

import django  # noqa: E402

django.setup()

from apps.core.models import AppUser, Organisation, Role, UserOrganisation  # noqa: E402
from apps.core.services import breach_log_service  # noqa: E402

STAMP = os.environ.get("P105_STAMP") or datetime.datetime.now().strftime("%H%M%S")
OWNER_EMAIL = f"p105-owner-{STAMP}@ledgersg.sg"
OWNER_PASSWORD = "P105-Owner-Pw-Tm4k"


def main() -> None:
    owner = AppUser.objects.create_user(
        email=OWNER_EMAIL,
        password=OWNER_PASSWORD,
        full_name="P105 Capture Owner",
    )
    org = Organisation.objects.create(
        name="P105 Capture Org",
        legal_name="P105 Capture Org Pte Ltd",
        uen=f"P105{datetime.datetime.now().strftime('%H%M%S')}",
    )
    owner_role = Role.objects.create(
        org=org,
        name="Owner",
        can_manage_org=True,
        can_manage_users=True,
        can_view_reports=True,
    )
    UserOrganisation.objects.create(
        user=owner,
        org=org,
        role=owner_role,
        is_default=True,
        invited_at=datetime.datetime.now(),
        accepted_at=datetime.datetime.now(),
    )

    # the assessed record (the s26B outcome stamped — the badge row)
    breach_log_service.log_breach(
        org.id,
        actor_user=owner,
        payload={
            "discovered_at": datetime.datetime(2026, 12, 1, 9, 30),
            "breach_class": "UNAUTHORISED_DISCLOSURE",
            "affected_count": 640,
            "description": "Misdirected monthly statement envelope to the wrong customer.",
            "containment_action": "Recalled; recipient confirmed destruction.",
        },
    )
    assessed = breach_log_service.list_breaches(org.id).first()
    breach_log_service.assess_breach(
        org.id,
        assessed.id,
        actor_user=owner,
        assessment_outcome="NOTIFIABLE_PDPC",
        pdpc_notified_at=datetime.datetime(2026, 12, 2, 10, 0),
        individuals_notified_at=None,
    )

    # the OPEN record (the Assess affordance's row)
    breach_log_service.log_breach(
        org.id,
        actor_user=owner,
        payload={
            "discovered_at": datetime.datetime(2026, 12, 4, 14, 0),
            "breach_class": "LOSS",
            "affected_count": 4,
            "description": "Unencrypted backup device lost in transit.",
            "containment_action": "Device remotely wiped same day.",
        },
    )

    print(f"P105_OWNER_EMAIL={OWNER_EMAIL}")
    print(f"P105_OWNER_PASSWORD={OWNER_PASSWORD}")
    print(f"P105_ORG_ID={org.id}")


if __name__ == "__main__":
    main()
