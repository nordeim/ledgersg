#!/usr/bin/env bash
set -u
D="https://velvety-olivedrab-narwhal-24.hostingersite.com"
J="Content-Type: application/json"

echo "root:"; curl -s -o /dev/null -w "%{http_code}\n" "$D/"
echo "user login URL:"; curl -s -o /dev/null -w "%{http_code}\n" "$D/login/?redirect=%2Fdashboard%2F"
echo "health:"; curl -s -o /dev/null -w "%{http_code}\n" "$D/api/v1/health/"
echo "unauth:"; curl -s -o /dev/null -w "%{http_code}\n" "$D/api/v1/organisations/"
LOGIN=$(curl -s -w "\n%{http_code}" -H "$J" -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' "$D/api/v1/auth/login/")
echo "login code=$(echo "$LOGIN" | tail -1)"
TOKEN=$(echo "$LOGIN" | head -1 | python3 -c "import sys,json;print(json.load(sys.stdin)['tokens']['access'])" 2>/dev/null)
ORGS=$(curl -s -H "Authorization: Bearer $TOKEN" "$D/api/v1/organisations/")
echo "$ORGS" | python3 -c "import sys,json;d=json.load(sys.stdin);print('orgs:',[(o['id'][:8],o.get('name')) for o in d['results']])" 2>/dev/null
ORG=$(echo "$ORGS" | python3 -c "import sys,json;print(json.load(sys.stdin)['results'][0]['id'])" 2>/dev/null)
echo "settings:"; curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/settings/"
echo "break-glass:"; curl -s -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/filing-break-glass/" | head -c 90; echo
echo "uen-claim:"; curl -s -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/uen-claim/" | head -c 90; echo
echo "gst returns:"; curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $TOKEN" "$D/api/v1/$ORG/gst/returns/"
curl -s -I "$D/api/v1/health/" | grep -i x-ledgerproxy | head -1
echo SWEEP_DONE
