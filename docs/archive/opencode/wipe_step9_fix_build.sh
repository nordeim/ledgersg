#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg
python3 - <<'PY'
import pathlib
f = pathlib.Path("apps/web/src/app/(dashboard)/reports/__tests__/coverage-dialog-review.test.tsx")
t = f.read_text()
old = '''      <CoverageDialog
        open
        organisationId="org-1"
        returnId="ret-1"
      />'''
new = '''      <CoverageDialog
        open
        onClose={() => {}}
        orgId="org-1"
        returnId="ret-1"
      />'''
assert old in t, "pattern not found"
f.write_text(t.replace(old, new))
print("review-test prop fix applied (VPS-local, upstream defect at HEAD)")
PY
git diff --stat
echo "=== relaunch web build ==="
cd ~/ledgersg/apps/web
rm -rf .next/standalone
nohup env CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack > /tmp/webbuild2.log 2>&1 &
echo "build pid=$!"
sleep 5
tail -3 /tmp/webbuild2.log
echo "RELAUNCHED"
