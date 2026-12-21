#!/usr/bin/env python3
import json, urllib.request, urllib.error

BASE = "https://velvety-olivedrab-narwhal-24.hostingersite.com"

def call(method, path, token=None, body=None, raw=False):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            payload = r.read().decode()
            return r.status, payload if raw else json.loads(payload or "{}")
    except urllib.error.HTTPError as e:
        payload = e.read().decode()
        try:
            return e.code, json.loads(payload or "{}")
        except Exception:
            return e.code, payload

for path in ["/", "/login", "/api/v1/health/", "/api/v1/organisations/"]:
    code, _ = call("GET", path, raw=True)
    print(f"GET {path} -> {code}")

code, login = call("POST", "/api/v1/auth/login/", body={"email": "demo@ledgersg.sg", "password": "demo1234pass"})
token = (login.get("tokens") or {}).get("access") if isinstance(login, dict) else None
print(f"POST login -> {code} token={'yes' if token else 'NO'}")

code, orgs = call("GET", "/api/v1/organisations/", token=token)
results = orgs.get("results", orgs) if isinstance(orgs, dict) else orgs
print(f"GET orgs -> {code} count={len(results) if isinstance(results, list) else '?'}")
for o in results if isinstance(results, list) else []:
    print("  org:", o.get("id"), o.get("name"))

org_id = None
for o in results if isinstance(results, list) else []:
    if o.get("id", "").startswith("be758b0d"):
        org_id = o["id"]
if not org_id and isinstance(results, list) and results:
    org_id = results[0]["id"]
print("demo org (be758b0d expected):", org_id)

for label, path in [
    ("settings", f"/api/v1/{org_id}/settings/"),
    ("filing-break-glass", f"/api/v1/{org_id}/filing-break-glass/"),
    ("uen-claim", f"/api/v1/{org_id}/uen-claim/"),
    ("gst returns", f"/api/v1/{org_id}/gst/returns/"),
    ("documents", f"/api/v1/{org_id}/documents/?limit=100"),
]:
    code, body = call("GET", path, token=token)
    snippet = json.dumps(body)[:220] if not isinstance(body, str) else body[:220]
    print(f"GET {label} -> {code} {snippet}")
