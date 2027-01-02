import base64
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request

# P341: any stack — `LEDGERSG_API_BASE=http://127.0.0.1:8000` for a local dev server.
BASE = os.environ.get("LEDGERSG_API_BASE", "https://ledgersg-api.jesspete.shop")

# P347 (the P346 harness-truth lesson, propagated): a run without the
# demo credentials fails TYPED (exit 2 naming the pair), never a raw
# KeyError; and any failed row exits 1 so a CI lane can gate on the
# exit code.
DEMO_EMAIL = os.environ.get("E2E_DEMO_EMAIL")
DEMO_PASSWORD = os.environ.get("E2E_DEMO_PASSWORD")
if not DEMO_EMAIL or not DEMO_PASSWORD:
    print(
        "ERROR: set E2E_DEMO_EMAIL and E2E_DEMO_PASSWORD (the demo credential pair)",
        file=sys.stderr,
    )
    sys.exit(2)
RUN = f"{int(time.time())}-{secrets.token_hex(3)}"
token = None
org_id = None
original_default = None
results = []


def call(path, method="GET", body=None):
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json", "User-Agent": "LedgerSG-Independent-Audit/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            status, raw = response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read().decode("utf-8", "replace")
    try:
        parsed = json.loads(raw) if raw else None
    except json.JSONDecodeError:
        parsed = {"_non_json": raw[:300]}
    return status, parsed


def record(name, passed, detail=None):
    results.append({"name": name, "passed": bool(passed), "detail": detail})
    print(("PASS" if passed else "FAIL") + " " + name + " " + json.dumps(detail, default=str)[:900], flush=True)


def require(name, expected, actual, body):
    if expected != actual:
        raise RuntimeError(f"{name}: expected {expected}, got {actual}: {json.dumps(body)[:1000]}")
    record(name, True, {"status": actual})


try:
    status, login = call(
        "/api/v1/auth/login/",
        "POST",
        {"email": DEMO_EMAIL, "password": DEMO_PASSWORD},
    )
    require("demo login for closed-period lifecycle", 200, status, login)
    token = login["tokens"]["access"]
    status, organisations = call("/api/v1/auth/organisations/")
    require("capture original default organisation", 200, status, organisations)
    # P341: the restore target is the session's ACTUAL default organisation —
    # the access token's ``default_org_id`` claim — never "the first listed
    # org": DELETE is a soft delete, deactivated rows stay listed, and
    # set-default-org answers 403 organisation_inactive for them.
    def _original_default(tokens: dict, organisations: dict) -> str | None:
        part = tokens["access"].split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
        claimed = claims.get("default_org_id")
        if isinstance(claimed, str) and claimed:
            return claimed
        active = [r for r in organisations.get("results", []) if r.get("org", {}).get("id")]
        return active[0]["org"]["id"] if active else None

    original_default = _original_default(login["tokens"], organisations)
    uen = f"2026{secrets.randbelow(90000) + 10000}D"
    status, org = call(
        "/api/v1/organisations/",
        "POST",
        {
            "name": f"ZZ-AUDIT-ZERO-{RUN}-NOT-IRAS",
            "uen": uen,
            "entity_type": "PRIVATE_LIMITED",
            "gst_registered": True,
            "gst_reg_number": "M9034567K",
            "gst_reg_date": "2025-01-01",
            "fy_start_month": 1,
            "base_currency": "SGD",
        },
    )
    require("create zero-activity synthetic organisation", 201, status, org)
    org_id = org["id"]
    api = f"/api/v1/{org_id}"
    status, settings = call(api + "/settings/", "PATCH", {"gst_filing_frequency": "MONTHLY"})
    require("set monthly filing frequency", 200, status, settings)
    status, periods = call(
        api + "/gst/returns/",
        "POST",
        {"filing_frequency": "MONTHLY", "start_date": "2026-12-01", "periods": 1},
    )
    require("create closed December 2026 F5 period", 201, status, periods)
    return_id = periods["results"][0]["id"]
    status, computed = call(api + f"/gst/returns/{return_id}/?force=true", "POST", {})
    require("compute zero-activity F5", 200, status, computed)
    boxes = computed["boxes"]
    record(
        "zero-activity F5 boxes are exactly zero",
        all(str(boxes.get(key)) in {"0", "0.00", "0.0000"} for key in (
            "box1_std_rated_supplies", "box4_total_supplies", "box5_total_taxable_purchases",
            "box6_output_tax", "box7_input_tax_claimable", "box8_net_gst", "box13_total_revenue",
        )),
        {key: boxes.get(key) for key in ("box4_total_supplies", "box6_output_tax", "box7_input_tax_claimable", "box8_net_gst")},
    )
    status, reviewed = call(api + f"/gst/returns/{return_id}/review/", "POST", {})
    require("review zero-activity F5", 200, status, reviewed)
    reference = f"ZERO-{RUN}-NOT-IRAS"[:50]
    status, filed = call(
        api + f"/gst/returns/{return_id}/file/",
        "POST",
        {"filing_reference": reference, "residual_acknowledged": True},
    )
    require("file zero-activity F5 locally", 200, status, filed)
    declaration = filed["return"].get("filing_declaration") or {}
    record(
        "zero F5 declaration uses durable compute snapshot",
        declaration.get("snapshot_source") == "computed_boxes_snapshot"
        and str((declaration.get("computed_snapshot") or {}).get("box8_net_gst")) in {"0", "0.00", "0.0000"},
        {"snapshot_source": declaration.get("snapshot_source"), "filing_reference": declaration.get("filing_reference")},
    )
    status, repeated = call(api + f"/gst/returns/{return_id}/?force=true", "POST", {})
    record(
        "FILED F5 force-recompute refused immutably",
        repeated.get("error", {}).get("code") == "return_filed_immutable" and "details" in repeated.get("error", {}),
        repeated.get("error"),
    )
    status, f7 = call(
        api + f"/gst/returns/{return_id}/request-f7/",
        "POST",
        {"reason": "Synthetic zero-value lifecycle verification only"},
    )
    require("request zero-value F7", 201, status, f7)
    f7_id = f7["return"]["id"]
    status, f7_computed = call(api + f"/gst/returns/{f7_id}/?force=true", "POST", {})
    require("compute zero-value F7", 200, status, f7_computed)
    status, f7_reviewed = call(api + f"/gst/returns/{f7_id}/review/", "POST", {})
    require("review zero-value F7", 200, status, f7_reviewed)
    status, f7_filed = call(
        api + f"/gst/returns/{f7_id}/file/",
        "POST",
        {"filing_reference": f"F7-{reference}"[:50], "residual_acknowledged": True},
    )
    require("file zero-value F7 locally", 200, status, f7_filed)
    status, source_read = call(api + f"/gst/returns/{return_id}/")
    require("fresh source-return read", 200, status, source_read)
    record("F7 supersedes source F5 as AMENDED", source_read.get("status") == "AMENDED", {"status": source_read.get("status")})
    status, f7_read = call(api + f"/gst/returns/{f7_id}/")
    require("fresh F7 read", 200, status, f7_read)
    record(
        "F7 declaration and supersession evidence survive fresh read",
        (f7_read.get("filing_declaration") or {}).get("supersession_reversal") is not None
        and (f7_read.get("filing_declaration") or {}).get("snapshot_source") == "computed_boxes_snapshot",
        (f7_read.get("filing_declaration") or {}).get("supersession_reversal"),
    )
except Exception as error:
    record("zero-activity lifecycle completed without exception", False, {"error": str(error)[:1000]})
finally:
    cleanup = {}
    if token and org_id:
        status, body = call(f"/api/v1/{org_id}/", "DELETE")
        cleanup["organisation_deleted"] = status == 204
    if token and original_default:
        status, body = call("/api/v1/auth/set-default-org/", "POST", {"org_id": original_default})
        cleanup["default_restored"] = status == 200
    if token:
        status, body = call("/api/v1/auth/logout/", "POST", {})
        cleanup["logout"] = status == 200
    record("zero-activity cleanup", all(cleanup.values()) and len(cleanup) == 3, cleanup)

print("SUMMARY " + json.dumps({"passed": sum(1 for item in results if item["passed"]), "failed": sum(1 for item in results if not item["passed"]), "total": len(results)}), flush=True)

sys.exit(1 if any(not item["passed"] for item in results) else 0)
