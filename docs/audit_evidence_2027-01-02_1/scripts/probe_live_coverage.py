"""Diagnostic probe for the two live-harness coverage failures.

Replays the exact setup of apps/web/audit_live_api.py (same org payload,
contacts, tax codes, documents, return) and then dumps the FULL
InvoiceNow coverage response so the row keys/values can be compared with
what the harness asserts. Also lists every GST return for the org (the
coverage view picks "latest open return by period_end" when no
?return_id= is passed) and checks whether account 2510 (the BCRS deposit
liability) exists — the harness silently skips its BCRS assertion when it
does not.

Cleans up: deletes the synthetic org, restores the default org, logs out.
Stdlib only.
"""
import base64
import datetime as dt
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("LEDGERSG_API_BASE", "https://ledgersg-api.jesspete.shop")
EMAIL = os.environ["E2E_DEMO_EMAIL"]
PASSWORD = os.environ["E2E_DEMO_PASSWORD"]
RUN = f"{int(time.time())}-{secrets.token_hex(3)}"
token = None
created_orgs = []
original_default = None
out = {"run": RUN, "started_utc": dt.datetime.now(dt.timezone.utc).isoformat()}


def call(path, method="GET", body=None, auth=True):
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json", "User-Agent": "LedgerSG-Independent-Audit/1.0"}
    if auth and token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw, status, hdrs = resp.read().decode("utf-8", "replace"), resp.status, resp.headers
    except urllib.error.HTTPError as err:
        raw, status, hdrs = err.read().decode("utf-8", "replace"), err.code, err.headers
    try:
        parsed = json.loads(raw) if raw else None
    except json.JSONDecodeError:
        parsed = {"_non_json": raw[:500]}
    return status, parsed, hdrs


def must(name, expected, actual, payload):
    if actual != expected:
        raise RuntimeError(f"{name}: expected {expected}, got {actual}: {json.dumps(payload)[:800]}")
    return True


try:
    status, login, _ = call("/api/v1/auth/login/", "POST", {"email": EMAIL, "password": PASSWORD}, auth=False)
    must("login", 200, status, login)
    token = login["tokens"]["access"]
    part = token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
    original_default = claims.get("default_org_id")
    status, orgs, _ = call("/api/v1/auth/organisations/")
    out["org_list_count"] = len(orgs.get("results", []))
    out["org_list_sample"] = [
        {"id": r.get("org", {}).get("id"), "name": r.get("org", {}).get("name"), "role": r.get("role")}
        for r in orgs.get("results", [])[:6]
    ]

    uen = f"2026{secrets.randbelow(90000) + 10000}D"
    status, org, _ = call("/api/v1/organisations/", "POST", {
        "name": f"ZZ-AUDIT-DIAG-{RUN}-NOT-IRAS", "uen": uen, "entity_type": "PRIVATE_LIMITED",
        "gst_registered": True, "gst_reg_number": "M9034567K", "gst_reg_date": "2025-01-01",
        "fy_start_month": 12, "base_currency": "SGD",
    })
    must("create org", 201, status, org)
    org_id = org["id"]
    created_orgs.append(org_id)
    api = f"/api/v1/{org_id}"
    status, patched, _ = call(api + "/", "PATCH", {
        "address_line_1": "1 Synthetic Audit Way", "address_line_2": "Unit NOT-IRAS",
        "city": "Singapore", "postal_code": "048618", "country": "SG"})
    must("address", 200, status, patched)
    status, settings, _ = call(api + "/settings/", "PATCH", {"gst_filing_frequency": "MONTHLY"})
    must("settings", 200, status, settings)

    status, fps, _ = call(api + "/fiscal-periods/?limit=500")
    must("fiscal periods", 200, status, fps)
    today = dt.date.today()
    closed = sorted((r for r in fps.get("results", []) if r.get("end_date") and dt.date.fromisoformat(r["end_date"]) < today),
                    key=lambda r: r.get("start_date", ""))
    scenario = closed[-1]
    issue_date = scenario["start_date"]
    period_start = issue_date[:8] + "01"
    due_date = (dt.date.fromisoformat(issue_date) + dt.timedelta(days=30)).isoformat()
    out["fiscal_period_count"] = fps.get("count")
    out["fiscal_periods"] = [(r.get("start_date"), r.get("end_date"), r.get("is_open"), r.get("status")) for r in fps.get("results", [])]
    out["scenario_period"] = {"start": issue_date, "end": scenario["end_date"], "is_open": scenario.get("is_open")}
    if scenario.get("is_open") is False:
        status, opened, _ = call(api + f"/fiscal-periods/{scenario['id']}/open/", "POST", {})
        must("open period", 200, status, opened)

    # --- returns that exist BEFORE the harness creates its own ---
    status, pre_returns, _ = call(api + "/gst/returns/?limit=100")
    out["returns_before_create"] = {"http": status, "count": pre_returns.get("count") if isinstance(pre_returns, dict) else None,
                                    "rows": [{"id": r.get("id"), "start": r.get("period_start"), "end": r.get("period_end"),
                                              "status": r.get("status"), "type": r.get("return_type")} for r in (pre_returns.get("results") or [])]}

    contacts = {}
    for kind in ("CUSTOMER", "SUPPLIER"):
        status, c, _ = call(api + "/invoicing/contacts/", "POST", {
            "name": f"Synthetic {kind.title()} {RUN} NOT-IRAS", "contact_type": kind,
            "is_customer": kind == "CUSTOMER", "is_supplier": kind == "SUPPLIER",
            "email": f"diag-{kind.lower()}-{RUN}@example.invalid",
            "address_line_1": "2 Synthetic Counterparty Road", "city": "Singapore", "country": "SG"})
        must(f"contact {kind}", 201, status, c)
        contacts[kind] = c["id"]

    status, accounts, _ = call(api + "/accounts/?is_active=true")
    must("accounts", 200, status, accounts)
    rows = accounts["results"]
    out["accounts_count"] = accounts.get("count")
    out["account_codes"] = sorted(r["code"] for r in rows)
    revenue = next(r for r in rows if r["code"] == "4000" and r["account_type"] == "REVENUE")
    expense = next(r for r in rows if r["code"] == "6100" and r["account_type"].startswith("EXPENSE"))
    deposit_liability = next((r for r in rows if r["code"] == "2510"), None)
    out["deposit_liability_2510_present"] = deposit_liability is not None
    out["liability_accounts_2xxx"] = sorted(r["code"] for r in rows if r["code"].startswith("2"))

    status, codes, _ = call(api + f"/gst/tax-codes/?is_active=true&effective_on={issue_date}")
    must("tax codes", 200, status, codes)
    out["tax_codes"] = [{"code": r.get("code"), "rate": r.get("rate"), "is_reverse_charge": r.get("is_reverse_charge"),
                         "f5_supply_box": r.get("f5_supply_box"), "f5_tax_box": r.get("f5_tax_box")} for r in codes.get("results", [])]
    tax = {r["code"]: r for r in codes["results"] if r.get("rate") in (None, "0.0000", "0.0900")}

    def line(account, desc, amount, code, bcrs=False):
        v = {"account_id": account, "description": desc, "quantity": "1.0000", "unit_price": str(amount), "tax_code_id": code}
        if bcrs:
            v["is_bcrs_deposit"] = True
        return v

    def create_doc(dtype, cid, ref, lines):
        s, d, _ = call(api + "/invoicing/documents/", "POST", {"document_type": dtype, "contact_id": cid, "issue_date": issue_date,
                                                                "due_date": due_date, "currency": "SGD", "reference": ref, "lines": lines})
        must(f"create {ref}", 201, s, d)
        s, a, _ = call(api + f"/invoicing/documents/{d['id']}/approve/", "POST", {})
        must(f"approve {ref}", 200, s, a)
        return d["id"]

    sales_lines = [line(revenue["id"], "Standard-rated synthetic supply", "1500.00", tax["SR"]["id"]),
                   line(revenue["id"], "Zero-rated synthetic supply", "500.00", tax["ZR"]["id"]),
                   line(revenue["id"], "Exempt synthetic supply", "300.00", tax["ES"]["id"])]
    if deposit_liability:
        sales_lines.append(line(deposit_liability["id"], "Refundable BCRS deposit", "10.00", tax["NA"]["id"], True))
    sales_id = create_doc("SALES_INVOICE", contacts["CUSTOMER"], f"DIAG-{RUN}-SALES", sales_lines)
    purchase_id = create_doc("PURCHASE_INVOICE", contacts["SUPPLIER"], f"DIAG-{RUN}-PURCHASE", [
        line(expense["id"], "Directly attributable taxable purchase", "200.00", tax["TX"]["id"]),
        line(expense["id"], "Residual mixed-use purchase", "100.00", tax["TX-RE"]["id"]),
        line(expense["id"], "Reverse-charge imported service", "400.00", tax["RS"]["id"])])

    status, periods, _ = call(api + "/gst/returns/", "POST", {"filing_frequency": "MONTHLY", "start_date": period_start, "periods": 1})
    must("create return", 201, status, periods)
    return_id = periods["results"][0]["id"]
    status, computed, _ = call(api + f"/gst/returns/{return_id}/?force=true", "POST", {})
    must("compute", 200, status, computed)
    out["computed_boxes"] = computed.get("boxes")
    out["computed_apportionment"] = computed.get("apportionment")

    status, all_returns, _ = call(api + "/gst/returns/?limit=100")
    out["returns_after_compute"] = [{"id": r.get("id"), "start": r.get("period_start"), "end": r.get("period_end"),
                                     "status": r.get("status"), "type": r.get("return_type"), "due": r.get("filing_due_date")}
                                    for r in (all_returns.get("results") or [])]
    out["harness_return_id"] = return_id

    # (A) exactly what the harness calls: no ?return_id=
    status, cov_a, _ = call(api + "/peppol/invoice-now-coverage/?limit=20")
    out["coverage_A_no_return_id"] = {"http": status, "return": cov_a.get("return") if isinstance(cov_a, dict) else None,
                                      "row_count": len(cov_a.get("rows", [])) if isinstance(cov_a, dict) else None,
                                      "windowed": cov_a.get("windowed") if isinstance(cov_a, dict) else None,
                                      "totals": cov_a.get("totals") if isinstance(cov_a, dict) else None,
                                      "activation": cov_a.get("activation") if isinstance(cov_a, dict) else None,
                                      "missing_source_rows": cov_a.get("missing_source_rows") if isinstance(cov_a, dict) else None,
                                      "rows": cov_a.get("rows") if isinstance(cov_a, dict) else cov_a}
    if isinstance(cov_a, dict) and cov_a.get("rows"):
        out["coverage_A_row_keys"] = sorted(cov_a["rows"][0].keys())
        # what the harness's filters WOULD see if they used the real key
        real = cov_a["rows"]
        out["harness_filter_with_real_key"] = {
            "overdue_non_oos_via_submission_status": [r.get("document_ref") for r in real if r.get("submission_status") == "OVERDUE_NEVER_SUBMITTED" and r.get("supply_type") != "OUT_OF_SCOPE"],
            "rc_rows_via_supply_type": [r.get("document_ref") for r in real if r.get("supply_type") == "OUT_OF_SCOPE" and "reverse charge" in (r.get("exclusion_reason") or "").lower()],
            "any_row_with_status_key": any("status" in r for r in real),
            "supply_types": {r.get("document_ref"): r.get("supply_type") for r in real},
            "submission_statuses": {r.get("document_ref"): r.get("submission_status") for r in real},
        }
    # (B) explicit ?return_id= (the deterministic target)
    status, cov_b, _ = call(api + f"/peppol/invoice-now-coverage/?limit=20&return_id={return_id}")
    out["coverage_B_explicit_return_id"] = {"http": status, "return": cov_b.get("return") if isinstance(cov_b, dict) else None,
                                            "rows": cov_b.get("rows") if isinstance(cov_b, dict) else cov_b}
    out["A_and_B_same_return"] = (isinstance(cov_a, dict) and isinstance(cov_b, dict) and
                                  (cov_a.get("return") or {}).get("id") == (cov_b.get("return") or {}).get("id"))
except Exception as exc:  # diagnostic probe: record and move to cleanup
    out["probe_exception"] = f"{type(exc).__name__}: {str(exc)[:800]}"
finally:
    cleanup = {}
    if token:
        for oid in created_orgs:
            s, b, _ = call(f"/api/v1/{oid}/", "DELETE")
            cleanup[str(oid)] = s
        if original_default:
            s, b, _ = call("/api/v1/auth/set-default-org/", "POST", {"org_id": original_default})
            cleanup["default_restored"] = s == 200
        s, b, _ = call("/api/v1/auth/logout/", "POST", {})
        cleanup["logout"] = s == 200
    out["cleanup"] = cleanup
    out["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    json.dump(out, sys.stdout, indent=2, default=str)
    print()
