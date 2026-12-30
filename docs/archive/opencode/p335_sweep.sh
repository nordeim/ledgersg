#!/usr/bin/env bash
set -u
D="https://velvety-olivedrab-narwhal-24.hostingersite.com"
J="Content-Type: application/json"

echo "=== root -> 307? ==="
curl -s -o /dev/null -w "%{http_code}\n" "$D/"
echo "=== the user's exact login URL -> 200? ==="
curl -s -o /dev/null -w "%{http_code}\n" "$D/login/?redirect=%2Fdashboard%2F"
echo "=== health -> 200? ==="
curl -s -o /dev/null -w "%{http_code}\n" "$D/api/v1/health/"
echo "=== unauth orgs -> 401? ==="
curl -s -o /dev/null -w "%{http_code}\n" "$D/api/v1/organisations/"
echo "=== demo login -> 200 + token? ==="
LOGIN=$(curl -s -w "\n%{http_code}" -H "$J" -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' "$D/api/v1/auth/login/")
CODE=$(echo "$LOGIN" | tail -1)
BODY=$(echo "$LOGIN" | head -1)
echo "login code=$CODE"
TOKEN=$(echo "$BODY" | python3 -c "import sys,json;print(json.load(sys.stdin)['tokens']['access'])" 2>/dev/null)
[ -n "$TOKEN" ] && echo "token: acquired (${#TOKEN} chars)" || echo "TOKEN MISSING"
echo "=== authenticated org list (same-origin) ==="
ORGS=$(curl -s -H "Authorization: Bearer $TOKEN" "$D/api/v1/organisations/")
echo "$ORGS" | python3 -c "import sys,json;d=json.load(sys.stdin);print('orgs:',[(o['id'],o.get('name')) for o in d['results']])" 2>/dev/null || echo "$ORGS" | head -c 300
ORG=$(echo "$ORGS" | python3 -c "import sys,json;print(json.load(sys.stdin)['results'][0]['id'])" 2>/dev/null)
echo "=== org settings -> 200? ==="
curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/settings/"
echo "=== filing-break-glass -> NONE? ==="
curl -s -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/filing-break-glass/" | head -c 120; echo
echo "=== uen-claim -> PENDING? ==="
curl -s -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/uen-claim/" | head -c 120; echo
echo "=== gst returns -> 200? ==="
curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/gst/returns/"
echo "=== login page carries redirect target? ==="
curl -s "$D/login/?redirect=%2Fdashboard%2F" | grep -o "dashboard" | head -1
echo "=== proxy marker? ==="
curl -s -I "$D/api/v1/health/" | grep -i "x-ledgerproxy" || echo "(no marker header)"
echo "SWEEP_DONE"
