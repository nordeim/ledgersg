"""Provision the P104 screenshot throwaway org (the unlock surface).

Registers a throwaway owner (ORM — the dev DB), creates their org, and
a SECOND member whose account is locked (the P101 lockout state:
failed_login_attempts=5 + a live locked_until) — the surface the P104
capture walks: the Settings members card's Locked badge + the Unlock
confirm dialog (A's web proof). Demo org is never touched. Mirrors
scripts/provision_p103_screenshot.py.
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

STAMP = os.environ.get("P104_STAMP") or datetime.datetime.now().strftime("%H%M%S")
OWNER_EMAIL = f"p104-owner-{STAMP}@ledgersg.sg"
LOCKED_EMAIL = f"p104-locked-{STAMP}@ledgersg.sg"
OWNER_PASSWORD = "P104-Owner-Pw-Vb7m"
MANAGER_FLAGS = {
    "can_manage_org": True,
    "can_manage_users": True,
    "can_view_reports": True,
}
MEMBER_FLAGS = {k: False for k in MANAGER_FLAGS}
MEMBER_FLAGS["can_view_reports"] = True


def main() -> None:
    owner = AppUser.objects.create_user(
        email=OWNER_EMAIL,
        password=OWNER_PASSWORD,
        full_name="P104 Capture Owner",
    )
    locked_member = AppUser.objects.create_user(
        email=LOCKED_EMAIL,
        password="P104-Member-Pw-Qq9z",
        full_name="P104 Locked Member",
    )
    org = Organisation.objects.create(
        name="P104 Capture Org",
        legal_name="P104 Capture Org Pte Ltd",
        uen=f"P104{datetime.datetime.now().strftime('%H%M%S')}",
    )
    owner_role = Role.objects.create(
        org=org,
        name="Owner",
        can_manage_org=True,
        can_manage_users=True,
        can_view_reports=True,
    )
    member_role = Role.objects.create(
        org=org,
        name="Member",
        can_manage_org=False,
        can_manage_users=False,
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
    UserOrganisation.objects.create(
        user=locked_member,
        org=org,
        role=member_role,
        is_default=True,
        invited_at=datetime.datetime.now(),
        accepted_at=datetime.datetime.now(),
    )
    # the P101 lockout state on the second member — the surface under
    # capture (the roster's Locked badge derives from this state)
    locked_member.failed_login_attempts = 5
    locked_member.locked_until = datetime.datetime.now() + datetime.timedelta(
        minutes=15
    )
    locked_member.save(
        update_fields=["failed_login_attempts", "locked_until", "updated_at"]
    )

    print(f"P104_OWNER_EMAIL={OWNER_EMAIL}")
    print(f"P104_OWNER_PASSWORD={OWNER_PASSWORD}")
    print(f"P104_LOCKED_EMAIL={LOCKED_EMAIL}")


if __name__ == "__main__":
    main()
