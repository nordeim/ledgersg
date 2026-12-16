rp = "/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md"
r = open(rp).read()
old_head = "- **Date:** 2026-12-13 (UTC)"
assert r.count(old_head) == 1, r.count(old_head)
r = r.replace(
    old_head,
    "- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-14 (P214, Addendum 7)\n"
    "- **Current status:** see the latest Addendum (Addendum 8) — the body below is the original P205-era deployment record, kept verbatim per the historical-lines doctrine.",
    1,
)
if "Addendum 8" not in r:
    r = r.rstrip() + """

---

## Addendum 8 (2026-12-14) — Docs refresh (SKILL + this report) and upstream merge-request evaluation

**SKILL updated** (`docs/ledgersg-hostinger-vps-deployment_SKILL.md`,
the gate-pinned copy): provenance line now records the P214 refresh;
end-state census/web-form lines corrected (dev 42/141 with the test
DB's +2 framework tables; web is the production standalone behind
the PHP proxy, not the dev server); §8 carries the upstream-merge
pointer; §11.1 records the identical e2e cage signature re-measured
at P214; §14 gains lessons 24-28 (ladder COMMENT-extraction
semicolon trap, wholesale `.bak` restore anti-pattern, the residual
watchdog-pidfile clobber race, substrate counting by org id not
name, test-DB census 44≠42 explained); new **Appendix A.13**
codifies the refresh procedure (backup -> diff-merge -> marker
probes -> ladder -> rebuild/restart -> battery -> external/RBAC
spot-check). All four P213 gate-pinned rows verified intact after
the edits (framework pin set, end-state figures, §11 manifest row,
p110 arithmetic) — including the discipline that the SKILL must
never carry a second version number for the framework anywhere in
prose, or the pin gate fails.

**Host-adaptation merge evaluation** — full analysis in the new
`docs/changes_merge_request_with_justifications.md` (CR-1..CR-4,
with before/after snippets and per-change safety proofs):

- CR-4 (Playwright `webServer.url` env) and CR-2 (`TEST_REDIS_URL`):
  **merge as-is** — defaults byte-identical when env unset.
- CR-1 (`ALLOWED_HOSTS` in development.py): **merge in the base
  profile's own `Csv()` idiom** (the VPS manual-split form is
  equivalent but non-idiomatic beside base.py:97).
- CR-3 (five DSN test files): **do NOT merge the literal socket
  path** — it breaks every non-CageFS host. Merge instead as a
  `TEST_PG_HOST` env seam (concatenation form; byte-identical DSN
  when unset), which the VPS then uses with the socket directory.
- Explicitly not proposed: site `.env` values, the watchdog /
  socket-bridge / PHP-proxy host artifacts (live outside the repo
  tree by design), and the `.bak` patch copies.

**Current state**: VPS on `f6cf0da4` / schema v1.2.65 (Addendum 7);
7/7 UP; docs synced local <-> VPS (hash-verified); the CR document
is the pending upstream decision — no VPS-side change until merged
upstream, at which point the VPS patches should be dropped in its
favour (CR-3's seam keeps the socket working via env).
"""
    open(rp, "w").write(r)
    print("status header + Addendum 8 applied; lines:", r.count(chr(10)))
else:
    open(rp, "w").write(r)
    print("header applied; Addendum 8 already present")
