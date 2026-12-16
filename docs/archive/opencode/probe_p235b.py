import json, urllib.request, urllib.error
BASE = "https://velvety-olivedrab-narwhal-24.hostingersite.com"
OID = "8dc6239a-e2c0-461f-8765-1ff43407a403"
def call(path, token=None):
    req = urllib.request.Request(BASE + path, headers={"Authorization": f"Bearer {token}"} if token else {})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")
login = urllib.request.Request(BASE + "/api/v1/auth/login/", method="POST",
    data=json.dumps({"email": "demo@ledgersg.sg", "password": "demo1234pass"}).encode(),
    headers={"Content-Type": "application/json"})
with urllib.request.urlopen(login, timeout=25) as r:
    token = json.loads(r.read().decode())["tokens"]["access"]
code, body = call(f"/api/v1/{OID}/gst/returns/", token)
d = json.loads(body)
rows = d.get("results", d.get("data", d))
n = len(rows) if isinstance(rows, list) else "?"
print("gst returns list:", code, "| rows:", n)
if isinstance(rows, list) and rows:
    r0 = rows[0]
    print("first return keys sample:", {k: r0.get(k) for k in ("id", "status", "period_type", "return_type") if k in r0})
