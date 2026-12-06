"""Provision the P103 screenshot throwaway org (the digest surface).

Registers a throwaway owner (ORM — the dev DB), creates their org, one
persona contact, and mints a live EMAIL consent — the surfaces the
P103 capture walks: the Settings privacy card's subject-access export
with the NEW integrity digest line (M-07b's web proof). Demo org is
never touched. Mirrors scripts/provision_p102_screenshot.py.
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

from apps.core.models import AppUser, Contact, Organisation, Role, UserOrganisation  # noqa: E402

STAMP = os.environ.get("P103_STAMP") or datetime.datetime.now().strftime("%H%M%S")
OWNER_EMAIL = f"p103-owner-{STAMP}@ledgersg.sg"
PERSONA_EMAIL = "p103.persona@ledgersg.example.sg"
OWNER_PASSWORD = "P103-Owner-Pw-Cc3x"


def main() -> None:
    owner = AppUser.objects.create_user(
        email=OWNER_EMAIL,
        password=OWNER_PASSWORD,
        full_name="P103 Capture Owner",
    )
    org = Organisation.objects.create(
        name="P103 Capture Org",
        legal_name="P103 Capture Org Pte Ltd",
        uen=f"P103{datetime.datetime.now().strftime('%H%M%S')}",
    )
    owner_role = Role.objects.create(
        org=org, name="Owner", description="Owner",
        can_manage_org=True, can_export_data=True, can_view_reports=True,
        can_view_contact_pii=True,
    )
    UserOrganisation.objects.create(
        user=owner, org=org, role=owner_role, accepted_at=datetime.datetime.now()
    )
    persona = Contact.objects.create(
        org=org,
        name="P103 Digest Persona",
        email=PERSONA_EMAIL,
        phone="91234567",
        contact_type="CUSTOMER",
    )
    from apps.core.services.pdpa_service import ConsentService

    ConsentService.grant_consent(
        org.id, persona.id, user_id=owner.id, purpose="MARKETING",
        channel="EMAIL", source="p103-capture",
    )
    print(f"ORG_ID={org.id}")
    print(f"OWNER={OWNER_EMAIL}:{OWNER_PASSWORD}")
    print(f"PERSONA={PERSONA_EMAIL}")


if __name__ == "__main__":
    main()
