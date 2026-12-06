"""P102/session-225 screenshot provisioning — the throwaway PDPA substrate.

Registers a throwaway owner (API), creates their org, mints two contacts,
grants the EMAIL marketing consent on the persona contact, and provisions
an ACCEPTED Viewer membership for a second throwaway user (the system
Viewer role — can_view_contact_pii FALSE, the masked-read shot's actor).
demo@ledgersg.sg is never touched (the e2e doctrine). Prints the org id +
the two emails the capture script needs (stdout contract, one per line).
"""
import os
import sys
import datetime

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
sys.path.insert(0, "/home/z/my-project/ledgersg/apps/backend")
django.setup()

from apps.core.models import AppUser, Organisation, Role, UserOrganisation  # noqa: E402

STAMP = os.environ.get("P102_STAMP") or datetime.datetime.now().strftime("%H%M%S")
OWNER_EMAIL = f"p102-owner-{STAMP}@ledgersg.sg"
VIEWER_EMAIL = f"p102-viewer-{STAMP}@ledgersg.sg"
PERSONA_EMAIL = "p102.persona@ledgersg.example.sg"
ERASURE_EMAIL = "p102.erasure@ledgersg.example.sg"
OWNER_PASSWORD = "P102-Owner-Pw-Aa1x"
VIEWER_PASSWORD = "P102-Viewer-Pw-Bb2x"


def main() -> None:
    owner = AppUser.objects.create_user(
        email=OWNER_EMAIL,
        password=OWNER_PASSWORD,
        full_name="P102 Capture Owner",
    )
    viewer = AppUser.objects.create_user(
        email=VIEWER_EMAIL,
        password=VIEWER_PASSWORD,
        full_name="P102 Capture Viewer",
    )
    org = Organisation.objects.create(
        name="P102 Capture Org",
        legal_name="P102 Capture Org Pte Ltd",
        uen=f"{datetime.datetime.now().strftime('%H%M%S')}C",
    )
    owner_role = Role.objects.create(
        org=org, name="Owner", description="Owner",
        can_manage_org=True, can_export_data=True, can_view_reports=True,
    )
    UserOrganisation.objects.create(
        user=owner, org=org, role=owner_role, accepted_at=datetime.datetime.now()
    )
    # the system Viewer (org IS NULL) — can_view_contact_pii FALSE by the
    # §12 seed; the masked read rides the system role
    viewer_role = Role.objects.filter(org__isnull=True, name="Viewer").first()
    if viewer_role is None:
        raise SystemExit("the Viewer system seed is missing — reload the schema")
    UserOrganisation.objects.create(
        user=viewer, org=org, role=viewer_role, accepted_at=datetime.datetime.now()
    )
    # the two contacts + the live EMAIL consent, through the service layer
    from apps.core.services.pdpa_service import ConsentService

    from apps.core.models import Contact

    persona = Contact.objects.create(
        org=org,
        name="P102 Marketing Persona",
        email=PERSONA_EMAIL,
        phone="91234567",
        contact_type="CUSTOMER",
    )
    Contact.objects.create(
        org=org,
        name="P102 Erasure Persona",
        email=ERASURE_EMAIL,
        phone="97654321",
        contact_type="CUSTOMER",
    )
    ConsentService.grant_consent(
        org.id, persona.id, user_id=owner.id, purpose="MARKETING",
        channel="EMAIL", source="p102-capture",
    )
    print(f"ORG_ID={org.id}")
    print(f"OWNER={OWNER_EMAIL}:{OWNER_PASSWORD}")
    print(f"VIEWER={VIEWER_EMAIL}:{VIEWER_PASSWORD}")
    print(f"PERSONA={PERSONA_EMAIL}")


if __name__ == "__main__":
    main()
