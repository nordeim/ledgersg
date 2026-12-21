import json, urllib.request, urllib.error
BASE = "https://velvety-olivedrab-narwhal-24.hostingersite.com"
def call(path, method="GET", token=None, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")
for label, path in [("root", "/"), ("login page", "/login"), ("health", "/api/v1/health/"), ("unauth orgs", "/api/v1/organisations/")]:
    code, _ = call(path)
    print(f"{label}: {code}")
code, body = call("/api/v1/auth/login/", method="POST", body={"email": "demo@ledgersg.sg", "password": "demo1234pass"})
print("demo login POST:", code)
token = json.loads(body)["tokens"]["access"]
code, body = call("/api/v1/organisations/", token=token)
rows = json.loads(body); rows = rows.get("results", rows if isinstance(rows, list) else [])
print("orgs list:", code, "| orgs:", [(o.get("name"), o.get("id", "")[:8]) for o in rows])
oid = rows[0]["id"]
code, body = call(f"/api/v1/{oid}/settings/", token=token)
d = json.loads(body); d = d.get("data", d)
print("settings GET:", code, "| igds_verification:", d.get("igds_verification"))
code, body = call(f"/api/v1/{oid}/filing-break-glass/", token=token)
print("filing-break-glass GET:", code, "|", body[:140].replace("\n", " "))
code, body = call(f"/api/v1/{oid}/uen-claim/", token=token)
print("uen-claim GET:", code, "|", body[:140].replace("\n", " "))
code, body = call(f"/api/v1/{oid}/gst/returns/", token=token)
d = json.loads(body); rows = d.get("results", d.get("data", d))
print("gst returns list:", code, "| rows:", len(rows) if isinstance(rows, list) else "?")
