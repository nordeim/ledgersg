"""Provision the P107 screenshot throwaway org (the breach-clock surfaces).

Registers a throwaway owner (ORM — the dev DB), creates their org, and
seeds THREE assessed breach records through the P104-B/P107 service (the
log_breach + assess_breach round-trip — the records the DPO console
renders with the P107 s26D clock chips):

1. the OVERDUE record — assessed NOTIFIABLE_PDPC with the deadline
   forced past (the chip the sprint exists for: the red alert);
2. the running-window record — assessed NOTIFIABLE_PDPC_INDIVIDUALS
   (DUE_IN_3_DAYS — the amber/green window chip);
3. the NOTIFIED record — the duty stamp set (the green chip).

Demo org is never touched. Mirrors scripts/provision_p105_screenshot.py.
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

from django.utils import timezone as dj_timezone  # noqa: E402

from apps.core.models import (  # noqa: E402
    AppUser,
    Organisation,
    PdpaBreachLog,
    Role,
    UserOrganisation,
)
from apps.core.services import breach_log_service  # noqa: E402

STAMP = os.environ.get("P107_STAMP") or datetime.datetime.now().strftime("%H%M%S")
OWNER_EMAIL = f"p107-owner-{STAMP}@ledgersg.sg"
OWNER_PASSWORD = "P107-Owner-Pw-K7tq"


def _breach(org, owner, *, klass, count, description, containment, discovered):
    return breach_log_service.log_breach(
        org.id,
        actor_user=owner,
        payload={
            "discovered_at": discovered,
            "breach_class": klass,
            "affected_count": count,
            "description": description,
            "containment_action": containment,
        },
    )


def main() -> None:
    owner = AppUser.objects.create_user(
        email=OWNER_EMAIL,
        password=OWNER_PASSWORD,
        full_name="P107 Capture Owner",
    )
    org = Organisation.objects.create(
        name="P107 Capture Org",
        legal_name="P107 Capture Org Pte Ltd",
        uen=f"P107{datetime.datetime.now().strftime('%H%M%S')}",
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

    now = dj_timezone.now()

    # 1. the OVERDUE record — the red chip (the deadline forced past)
    overdue = _breach(
        org,
        owner,
        klass="UNAUTHORISED_DISCLOSURE",
        count=640,
        description="Misdirected monthly statement envelope to the wrong customer.",
        containment="Recalled; recipient confirmed destruction.",
        discovered=now - datetime.timedelta(days=6),
    )
    breach_log_service.assess_breach(
        org.id, overdue.id, actor_user=owner, assessment_outcome="NOTIFIABLE_PDPC"
    )
    PdpaBreachLog.objects.filter(id=overdue.id).update(pdpc_due_at=now - datetime.timedelta(days=1))

    # 2. the running-window record — DUE_IN_3_DAYS (the fresh assessment)
    running = _breach(
        org,
        owner,
        klass="LOSS",
        count=210,
        description="Unencrypted backup device lost in transit.",
        containment="Device remotely wiped same day.",
        discovered=now - datetime.timedelta(days=2),
    )
    breach_log_service.assess_breach(
        org.id,
        running.id,
        actor_user=owner,
        assessment_outcome="NOTIFIABLE_PDPC_INDIVIDUALS",
    )

    # 3. the NOTIFIED record — the green chip (the duty met)
    notified = _breach(
        org,
        owner,
        klass="ALTERATION",
        count=58,
        description="Vendor record tampered with by a departing contractor.",
        containment="Contractor access revoked; records restored from audit trail.",
        discovered=now - datetime.timedelta(days=10),
    )
    breach_log_service.assess_breach(
        org.id,
        notified.id,
        actor_user=owner,
        assessment_outcome="NOTIFIABLE_PDPC",
        pdpc_notified_at=now - datetime.timedelta(days=7),
    )

    print(f"P107_OWNER_EMAIL={OWNER_EMAIL}")
    print(f"P107_OWNER_PASSWORD={OWNER_PASSWORD}")
    print(f"P107_ORG_ID={org.id}")


if __name__ == "__main__":
    main()
