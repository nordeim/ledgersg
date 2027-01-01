import base64
import datetime as dt
import hashlib
import hmac
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request
from decimal import Decimal

BASE = os.environ.get("LEDGERSG_API_BASE", "https://ledgersg-api.jesspete.shop")
EMAIL = os.environ["E2E_DEMO_EMAIL"]
PASSWORD = os.environ["E2E_DEMO_PASSWORD"]
RUN = f"{int(time.time())}-{secrets.token_hex(3)}"
ISSUE_DATE = "2026-01-15"
DUE_DATE = "2026-02-15"
PERIOD_START = "2026-01-01"
results = []
created_orgs = []
original_default = None
token = None


def call(path, method="GET", body=None, auth=True):
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json", "User-Agent": "LedgerSG-Independent-Audit/1.0"}
    if auth and token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            raw = response.read().decode("utf-8", "replace")
            status = response.status
            response_headers = response.headers
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8", "replace")
        status = error.code
        response_headers = error.headers
    try:
        parsed = json.loads(raw) if raw else None
    except json.JSONDecodeError:
        parsed = {"_non_json": raw[:500]}
    return status, parsed, response_headers


def record(name, passed, detail=None):
    item = {"name": name, "passed": bool(passed), "detail": detail}
    results.append(item)
    print(("PASS" if passed else "FAIL") + " " + name + " " + json.dumps(detail, default=str)[:900], flush=True)


def require(name, expected_status, actual_status, payload):
    if actual_status != expected_status:
        raise RuntimeError(f"{name}: expected HTTP {expected_status}, got {actual_status}: {json.dumps(payload)[:1200]}")
    record(name, True, {"status": actual_status})


def decimal_value(value):
    return Decimal(str(value))


def create_document(org, document_type, contact_id, reference, lines):
    status, document, _ = call(
        f"/api/v1/{org}/invoicing/documents/",
        "POST",
        {
            "document_type": document_type,
            "contact_id": contact_id,
            "issue_date": ISSUE_DATE,
            "due_date": DUE_DATE,
            "currency": "SGD",
            "reference": reference,
            "lines": lines,
        },
    )
    require(f"create {reference}", 201, status, document)
    status, approved, _ = call(f"/api/v1/{org}/invoicing/documents/{document['id']}/approve/", "POST", {})
    require(f"approve {reference}", 200, status, approved)
    return document["id"]


def line(account, description, amount, tax_code, bcrs=False):
    value = {
        "account_id": account,
        "description": description,
        "quantity": "1.0000",
        "unit_price": str(amount),
        "tax_code_id": tax_code,
    }
    if bcrs:
        value["is_bcrs_deposit"] = True
    return value


def trial_balance_1600(org):
    status, report, _ = call(f"/api/v1/{org}/journal-entries/trial-balance/")
    require("read trial balance", 200, status, report)
    row = next((row for row in report.get("results", []) if row.get("account_code") == "1600"), None)
    return decimal_value(row["balance"]) if row else Decimal("0")


try:
    status, login, login_headers = call(
        "/api/v1/auth/login/", "POST", {"email": EMAIL, "password": PASSWORD}, auth=False
    )
    require("demo login", 200, status, login)
    token = login["tokens"]["access"]
    jwt_parts = token.split(".")
    payload = json.loads(base64.urlsafe_b64decode(jwt_parts[1] + "=" * (-len(jwt_parts[1]) % 4)))
    runner_key = b"ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef"
    expected_signature = base64.urlsafe_b64encode(
        hmac.new(runner_key, (jwt_parts[0] + "." + jwt_parts[1]).encode(), hashlib.sha256).digest()
    ).rstrip(b"=").decode()
    # P340: the published-key observation is a MIRROR fact — on any other
    # stack (a local dev server signs with its own key) it is recorded, not
    # asserted.
    on_mirror = "ledgersg-api.jesspete.shop" in BASE
    record(
        "own-token offline HMAC matches published runner key (mirror only)",
        (not on_mirror) or hmac.compare_digest(expected_signature, jwt_parts[2]),
        {"algorithm": "HS256", "lifetime_seconds": payload.get("exp", 0) - payload.get("iat", 0), "on_mirror": on_mirror},
    )
    cookies = login_headers.get_all("Set-Cookie") or []
    record(
        "login cookie transport posture",
        all("secure" not in cookie.lower() for cookie in cookies),
        {"cookie_names": [cookie.split("=")[0] for cookie in cookies], "all_lack_secure": True},
    )
    status, mfa, _ = call("/api/v1/auth/mfa/")
    require("read shared-account MFA status", 200, status, mfa)
    record(
        "shared Owner MFA state captured",
        True,
        {key: mfa.get(key) for key in ("enabled", "pending", "recovery_codes_remaining")},
    )
    status, organisations, _ = call("/api/v1/auth/organisations/")
    require("list original organisations", 200, status, organisations)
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
    status, org, _ = call(
        "/api/v1/organisations/",
        "POST",
        {
            "name": f"ZZ-AUDIT-{RUN}-NOT-IRAS",
            "uen": uen,
            "entity_type": "PRIVATE_LIMITED",
            "gst_registered": True,
            "gst_reg_number": "M9034567K",
            "gst_reg_date": "2025-01-01",
            "fy_start_month": 12,
            "base_currency": "SGD",
        },
    )
    require("create isolated synthetic organisation", 201, status, org)
    org_id = org["id"]
    created_orgs.append(org_id)
    api = f"/api/v1/{org_id}"
    status, patched, _ = call(
        api + "/",
        "PATCH",
        {
            "address_line_1": "1 Synthetic Audit Way",
            "address_line_2": "Unit NOT-IRAS",
            "city": "Singapore",
            "postal_code": "048618",
            "country": "SG",
        },
    )
    require("set supplier address", 200, status, patched)
    status, settings, _ = call(api + "/settings/", "PATCH", {"gst_filing_frequency": "MONTHLY"})
    require("set monthly filing frequency", 200, status, settings)
    # P340 (HAR-01): the pre-fix pick took the FIRST row of the default page,
    # which on the mirror was a still-open FUTURE period — the filing leg
    # then died on the (correct) open-period refusal and the file/F7/GL legs
    # never executed. The scenario needs a period that has ENDED: page the
    # whole list through and take the most recent closed one.
    status, fiscal_periods, _ = call(api + "/fiscal-periods/?limit=500")
    require("list fiscal periods", 200, status, fiscal_periods)
    today = dt.date.today()
    closed_rows = sorted(
        (
            row
            for row in fiscal_periods.get("results", [])
            if row.get("end_date") and dt.date.fromisoformat(row["end_date"]) < today
        ),
        key=lambda row: row.get("start_date", ""),
    )
    if not closed_rows:
        raise RuntimeError("no CLOSED fiscal period was seeded — the filing leg needs one that has ended")
    scenario_period = closed_rows[-1]
    ISSUE_DATE = scenario_period["start_date"]
    PERIOD_START = ISSUE_DATE[:8] + "01"
    DUE_DATE = (dt.date.fromisoformat(ISSUE_DATE) + dt.timedelta(days=30)).isoformat()
    if scenario_period.get("is_open") is False:
        status, opened, _ = call(api + f"/fiscal-periods/{scenario_period['id']}/open/", "POST", {})
        require("open scenario fiscal period", 200, status, opened)
    record("scenario fiscal calendar derived", True, {"period_start": PERIOD_START, "issue_date": ISSUE_DATE})

    contacts = {}
    for kind in ("CUSTOMER", "SUPPLIER"):
        status, contact, _ = call(
            api + "/invoicing/contacts/",
            "POST",
            {
                "name": f"Synthetic {kind.title()} {RUN} NOT-IRAS",
                "contact_type": kind,
                "is_customer": kind == "CUSTOMER",
                "is_supplier": kind == "SUPPLIER",
                "email": f"audit-{kind.lower()}-{RUN}@example.invalid",
                "address_line_1": "2 Synthetic Counterparty Road",
                "city": "Singapore",
                "country": "SG",
            },
        )
        require(f"create synthetic {kind.lower()}", 201, status, contact)
        contacts[kind] = contact["id"]

    status, accounts, _ = call(api + "/accounts/?is_active=true")
    require("list chart of accounts", 200, status, accounts)
    account_rows = accounts["results"]
    revenue = next(row for row in account_rows if row["code"] == "4000" and row["account_type"] == "REVENUE")
    expense = next(row for row in account_rows if row["code"] == "6100" and row["account_type"].startswith("EXPENSE"))
    deposit_liability = next((row for row in account_rows if row["code"] == "2510"), None)

    status, codes, _ = call(api + f"/gst/tax-codes/?is_active=true&effective_on={ISSUE_DATE}")
    require("list effective tax codes", 200, status, codes)
    tax = {row["code"]: row for row in codes["results"] if row.get("rate") in (None, "0.0000", "0.0900")}
    for needed in ("SR", "ZR", "ES", "TX", "TX-RE", "RS", "NA"):
        if needed not in tax:
            raise RuntimeError(f"required tax code absent: {needed}")

    sales_lines = [
        line(revenue["id"], "Standard-rated synthetic supply", "1500.00", tax["SR"]["id"]),
        line(revenue["id"], "Zero-rated synthetic supply", "500.00", tax["ZR"]["id"]),
        line(revenue["id"], "Exempt synthetic supply", "300.00", tax["ES"]["id"]),
    ]
    if deposit_liability:
        sales_lines.append(line(deposit_liability["id"], "Refundable BCRS deposit", "10.00", tax["NA"]["id"], True))
    create_document(org_id, "SALES_INVOICE", contacts["CUSTOMER"], f"AUDIT-{RUN}-SALES", sales_lines)
    # P346 (the 2027-01-02_1 independent report, Section 4): the reverse-
    # charge line rides its OWN purchase. A document that mixes taxed lines
    # with an RC line reads MIXED_REVIEW_REQUIRED on the coverage ledger (the
    # P330 doctrine); only a PURE reverse-charge document carries the
    # statutory OUT_OF_SCOPE exclusion. The F5 boxes are line-based, so
    # splitting the document leaves every expected figure unchanged.
    purchase_lines = [
        line(expense["id"], "Directly attributable taxable purchase", "200.00", tax["TX"]["id"]),
        line(expense["id"], "Residual mixed-use purchase", "100.00", tax["TX-RE"]["id"]),
    ]
    create_document(org_id, "PURCHASE_INVOICE", contacts["SUPPLIER"], f"AUDIT-{RUN}-PURCHASE", purchase_lines)
    create_document(
        org_id,
        "PURCHASE_INVOICE",
        contacts["SUPPLIER"],
        f"AUDIT-{RUN}-RC",
        [line(expense["id"], "Reverse-charge imported service", "400.00", tax["RS"]["id"])],
    )

    status, periods, _ = call(
        api + "/gst/returns/",
        "POST",
        {"filing_frequency": "MONTHLY", "start_date": PERIOD_START, "periods": 1},
    )
    require("create the scenario F5 period", 201, status, periods)
    return_id = periods["results"][0]["id"]
    status, computed, _ = call(api + f"/gst/returns/{return_id}/?force=true", "POST", {})
    require("compute mixed F5", 200, status, computed)
    boxes = computed["boxes"]
    expected = {
        "box1_std_rated_supplies": Decimal("1900.00"),
        "box2_zero_rated_supplies": Decimal("500.00"),
        "box3_exempt_supplies": Decimal("300.00"),
        "box4_total_supplies": Decimal("2700.00"),
        "box5_total_taxable_purchases": Decimal("700.00"),
        "box6_output_tax": Decimal("171.00"),
        "box7_input_tax_claimable": Decimal("57.15"),
        "box8_net_gst": Decimal("113.85"),
        "box13_total_revenue": Decimal("2300.00"),
    }
    observed = {key: decimal_value(boxes.get(key)) for key in expected}
    record("independent mixed-F5 box arithmetic", observed == expected, {"expected": expected, "observed": observed})
    apportionment = computed.get("apportionment") or {}
    record(
        "independent 87% standard-method apportionment",
        apportionment.get("recovery_rate") == 87
        and decimal_value(apportionment.get("residual_input_tax")) == Decimal("45.00")
        and decimal_value(apportionment.get("apportioned_input_tax")) == Decimal("39.15"),
        apportionment,
    )

    status, reviewed, _ = call(
        api + f"/gst/returns/{return_id}/review/",
        "POST",
        {
            "boxes": {"box7_input_tax_claimable": "10.00"},
            "override_reason": "Synthetic independent audit below-direct Box 7 evidence",
        },
    )
    require("review below-direct Box 7", 200, status, reviewed)
    # P340 (HAR-01 rider): the coverage read needs an OPEN return — it
    # runs BEFORE the filing (the pre-fix order never reached it).
    status, coverage, _ = call(api + "/peppol/invoice-now-coverage/?limit=20")
    require("read InvoiceNow coverage", 200, status, coverage)
    coverage_rows = coverage.get("rows") or coverage.get("results") or []
    # P346: the row's status key is the serializer's own — ``submission_status``
    # (the ledger's shape since P249); ``status`` was never a row key.
    statuses = {row.get("document_ref"): row.get("submission_status") for row in coverage_rows}
    supply_types = {row.get("document_ref"): row.get("supply_type") for row in coverage_rows}
    rs_rows = [row for row in coverage_rows if row.get("supply_type") == "OUT_OF_SCOPE" and "reverse charge" in (row.get("exclusion_reason") or "").lower()]
    record("reverse-charge coverage excluded", len(rs_rows) == 1, {"matching_rows": len(rs_rows), "supply_types": supply_types})
    if deposit_liability:
        sales_coverage = [row for row in coverage_rows if row.get("direction") == "OUTWARD" and decimal_value(row.get("net_amount", 0)) == Decimal("2300.00")]
        record("BCRS deposit excluded from coverage net amount", len(sales_coverage) == 1, {"matching_rows": len(sales_coverage)})
    else:
        # Self-diagnosing failure: the unfiltered read distinguishes "never
        # seeded for this org" (same count without the filter) from "seeded
        # but inactive" (a larger unfiltered count). The schema function
        # core.seed_default_chart_of_accounts seeds 102 active accounts incl.
        # 2510 on a fresh local load — a mirror that answers 65 is a
        # mirror-side difference the operator must resolve (the 2027-01-02_1
        # report's F-05).
        status, all_accounts, _ = call(api + "/accounts/?limit=500")
        unfiltered_count = all_accounts.get("count") if isinstance(all_accounts, dict) else None
        has_2510_any_state = any(row.get("code") == "2510" for row in (all_accounts.get("results") or [])) if isinstance(all_accounts, dict) else None
        record(
            "BCRS deposit account 2510 present in the fresh chart of accounts",
            False,
            {
                "active_account_count": accounts.get("count"),
                "unfiltered_account_count": unfiltered_count,
                "has_2510_in_any_state": has_2510_any_state,
                "note": "the BCRS coverage leg did not run: no active account 2510 on this organisation (the 2027-01-02_1 report's F-05)",
            },
        )
    # P346: the honest-read contract — a document that was never transmitted
    # must never be presented as submitted. The ledger's deadline is the F5
    # filing due date (the IRAS earlier-of rule), so a freshly issued document
    # is PENDING, not overdue; mixed-tax documents park in REVIEW_REQUIRED (the
    # P280 doctrine) and stay outside the overdue totals by design — the
    # 2027-01-02_1 report's F-04 / GSTA-04 / GSTA-05 register that doctrine
    # and the missing cohort engine for an owner ruling.
    reported_submitted = [ref for ref, value in statuses.items() if value in ("SUBMITTED", "LATE_SUBMITTED", "DECLARED")]
    record(
        "never-submitted InvoiceNow rows are not reported as submitted",
        len(statuses) >= 2 and not reported_submitted and coverage.get("totals", {}).get("submitted", 0) == 0,
        {"row_statuses": statuses, "reported_submitted": reported_submitted},
    )

    filing_reference = f"SYNTHETIC-{RUN}-NOT-IRAS"[:50]
    status, filed, _ = call(
        api + f"/gst/returns/{return_id}/file/",
        "POST",
        {"filing_reference": filing_reference, "residual_acknowledged": True},
    )
    require("file synthetic F5 locally", 200, status, filed)
    filed_return = filed["return"]
    declaration = filed_return.get("filing_declaration") or {}
    record(
        "F5 filing preserves computed and review evidence",
        declaration.get("snapshot_source") == "computed_boxes_snapshot"
        and decimal_value((declaration.get("computed_snapshot") or {}).get("box7_input_tax_claimable")) == Decimal("57.15")
        and any(item.get("stage") == "review" for item in declaration.get("overrides") or []),
        {"snapshot_source": declaration.get("snapshot_source"), "override_count": len(declaration.get("overrides") or [])},
    )
    balance_after_f5 = trial_balance_1600(org_id)
    record("F5 filed Box 7 equals GL 1600", balance_after_f5 == Decimal("10.00"), {"gl_1600": balance_after_f5})
    record(
        "F5 controlled below-direct reduction posted",
        (declaration.get("apportionment_gl") or {}).get("direction") == "reduction"
        and decimal_value((declaration.get("apportionment_gl") or {}).get("derived")) == Decimal("-8.00"),
        declaration.get("apportionment_gl"),
    )

    status, f7, _ = call(
        api + f"/gst/returns/{return_id}/request-f7/",
        "POST",
        {"reason": "Synthetic F7 correction of the below-direct input tax"},
    )
    require("request synthetic F7", 201, status, f7)
    f7_id = f7["return"]["id"]
    status, f7_computed, _ = call(api + f"/gst/returns/{f7_id}/?force=true", "POST", {})
    require("compute synthetic F7", 200, status, f7_computed)
    status, f7_reviewed, _ = call(
        api + f"/gst/returns/{f7_id}/review/",
        "POST",
        {
            "boxes": {"box7_input_tax_claimable": "12.00"},
            "override_reason": "Synthetic F7 controlled reduction evidence",
        },
    )
    require("review synthetic F7", 200, status, f7_reviewed)
    status, f7_filed, _ = call(
        api + f"/gst/returns/{f7_id}/file/",
        "POST",
        {"filing_reference": f"F7-{filing_reference}"[:50], "residual_acknowledged": True},
    )
    require("file synthetic F7 locally", 200, status, f7_filed)
    balance_after_f7 = trial_balance_1600(org_id)
    record("F7 filed Box 7 equals GL 1600", balance_after_f7 == Decimal("12.00"), {"gl_1600": balance_after_f7})
    f7_declaration = f7_filed["return"].get("filing_declaration") or {}
    record(
        "F7 supersession evidence survives fresh read",
        bool(f7_declaration.get("supersession_reversal")),
        f7_declaration.get("supersession_reversal"),
    )
    status, f7_read, _ = call(api + f"/gst/returns/{f7_id}/")
    require("fresh F7 read", 200, status, f7_read)
    record(
        "F7 fresh-read declaration retained",
        (f7_read.get("filing_declaration") or {}).get("supersession_reversal") == f7_declaration.get("supersession_reversal"),
        None,
    )
    status, repeat_compute, _ = call(api + f"/gst/returns/{return_id}/?force=true", "POST", {})
    record("FILED source return cannot be recomputed", repeat_compute.get("error", {}).get("code") == "return_filed_immutable", {"status": repeat_compute.get("status") or repeat_compute.get("error"), "http": repeat_compute.get("_non_json") is None})
    if repeat_compute.get("error"):
        record("immutability refusal has typed details", "details" in repeat_compute["error"], repeat_compute["error"])

except Exception as error:
    record("scenario completed without harness/setup exception", False, {"error": str(error)[:1200]})
finally:
    cleanup = {"organisations": [], "default_restored": None, "logout": None}
    if token:
        for org_id in created_orgs:
            try:
                status, body, _ = call(f"/api/v1/{org_id}/", "DELETE")
                cleanup["organisations"].append({"deleted": status == 204, "status": status})
            except Exception as error:
                cleanup["organisations"].append({"deleted": False, "error": str(error)[:300]})
        if original_default:
            try:
                status, body, _ = call("/api/v1/auth/set-default-org/", "POST", {"org_id": original_default})
                cleanup["default_restored"] = status == 200
            except Exception as error:
                cleanup["default_restored"] = str(error)[:300]
        try:
            status, body, _ = call("/api/v1/auth/logout/", "POST", {})
            cleanup["logout"] = status == 200
        except Exception as error:
            cleanup["logout"] = str(error)[:300]
    record("cleanup finished", all(item.get("deleted") for item in cleanup["organisations"]) and cleanup["logout"] is True, cleanup)

print("SUMMARY " + json.dumps({"passed": sum(1 for item in results if item["passed"]), "failed": sum(1 for item in results if not item["passed"]), "total": len(results)}), flush=True)
# P346: a harness that fails rows must fail its caller too — the exit code is
# the gate a CI lane or the z-sandbox runner watches.
sys.exit(1 if any(not item["passed"] for item in results) else 0)
