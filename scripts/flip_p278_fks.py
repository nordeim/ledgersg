#!/usr/bin/env python3
"""P278 Wave A — the schema file's ten CASCADE → RESTRICT flips (the
statutory evidence chain's retention hardening, LSG26-M05).

Each line is targeted BY NUMBER (the org_id CASCADE form appears in
many tables — a global replace would flip the non-statutory families
too). The ten statutory lines:

  791   gst."return"              org_id        → core.organisation
  1282  invoicing.document        org_id        → core.organisation
  1531  gst.peppol_transmission_log org_id      → core.organisation
  1532  gst.peppol_transmission_log document_id → invoicing.document
  8374  gst.retained_asset        org_id        → core.organisation
  8375  gst.retained_asset        return_id     → gst."return"
  9632  gst.settlement_allocation org_id        → core.organisation
  9633  gst.settlement_allocation return_id     → gst."return"
  12510 gst.invoicenow_coverage_document org_id → core.organisation
  12511 gst.invoicenow_coverage_document gst_return_id → gst."return"
"""
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "apps" / "backend" / "database_schema.sql"

# line (1-based) → the expected fragment (a guard against drift)
TARGETS = {
    791: "gst.return org_id",
    1282: "invoicing.document org_id",
    1531: "peppol_transmission_log org_id",
    1532: "peppol_transmission_log document_id",
    8374: "retained_asset org_id",
    8375: "retained_asset return_id",
    9632: "settlement_allocation org_id",
    9633: "settlement_allocation return_id",
    12510: "invoicenow_coverage_document org_id",
    12511: "invoicenow_coverage_document gst_return_id",
}

lines = SCHEMA.read_text().splitlines(keepends=True)
assert len(lines) >= 12511, f"schema file too short: {len(lines)}"

for lineno, label in TARGETS.items():
    raw = lines[lineno - 1]
    if "REFERENCES" not in raw or "ON DELETE CASCADE" not in raw:
        raise SystemExit(
            f"line {lineno} ({label}) is not a CASCADE FK line — the "
            f"schema drifted: {raw!r}"
        )
    lines[lineno - 1] = raw.replace("ON DELETE CASCADE", "ON DELETE RESTRICT")
    print(f"flipped line {lineno}: {label}")

SCHEMA.write_text("".join(lines))
print("the schema file carries the ten statutory RESTRICT flips")
