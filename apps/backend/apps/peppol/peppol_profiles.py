"""P129 — the single source of truth for the Peppol document identity.

Audit 2's H-01 (the 2026-12-08 independent audit, High): "Both generator
and mapper pin ``PROFILE_ID = 'urn:peppol:bis:billing'`` as a
server-side constant, while every checked-in caller fixture feeds
``profile_id = 'urn:peppol:pint:billing-1@sg-1'`` … documents can carry
a PINT-SG CustomizationID beside a BIS ProfileID." The audit's fix:
"reconcile to the primary IMDA/Peppol PINT-SG source in ONE shared
constant, align generator + mapper."

This module IS that one constant. The values were already correct (the
P95 pin + the P119 gate); the P129 change is the single-sourcing: both
services import from here, so the two-site disagreement the audit caught
is structurally impossible, and the P129 identity gate
(``tests/peppol/test_peppol_profile_identity_p129.py``) asserts the
constants are (identity-) THIS module's.

Primary sources (re-fetched live 2026-12-08):

- IRAS's e-Tax guide on the GST InvoiceNow requirement — "For PINT SG:
  ``urn:peppol:bis:billing`` (Auto-populated by software)" —
  https://www.iras.gov.sg/docs/default-source/e-tax/
  etaxguide_gst_invoicenow_requirement.pdf
- IRAS API Services Interface Specifications — the sample UBL carries
  ``<cbc:CustomizationID>urn:peppol:pint:billing-1@sg-1</cbc:…>`` +
  ``<cbc:ProfileID>urn:peppol:bis:billing</cbc:…>`` —
  https://file.go.gov.sg/apex-invoice-data-sub.pdf
- IMDA's InvoiceNow TX2 data-specification annex —
  https://www.imda.gov.sg/-/media/imda/files/programme/
  nationwide-e-invoicing-framework/invoicenow-technical-playbook/
  tx2---annex---data-specifications.pdf
- the OpenPeppol PINT-SG rulebook —
  https://docs.peppol.eu/poac/sg/pint-sg/bis
  ("Element cbc:CustomizationID, Element cbc:ProfileID. Invoice and
  credit note. urn:peppol:pint:billing-1@sg-1 / urn:peppol:bis:billing")

The live sandbox ``DELIVERED`` receipt (the H-01 live half) stays
registered forward — it needs a daemon/network-equipped host with a
route to a Peppol access point.
"""

# The Singapore PINT-SG profile identifier (cbc:ProfileID) — the
# transport/process identity. Per IRAS: auto-populated by software.
PROFILE_ID = "urn:peppol:bis:billing"

# The Singapore PINT-SG customization identifier (cbc:CustomizationID)
# — the @sg-1 regional document specification.
CUSTOMIZATION_ID = "urn:peppol:pint:billing-1@sg-1"
