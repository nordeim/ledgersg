# Session 190 — the P85 sprint log

**The brief:** the standard six-phase prompt (the corpus now includes
session_189 — the P84 transcript the user committed at `6f31f2e5`).

**The environment:** the SURVIVED host, second consecutive session —
the repo, PG 17 with its data, Redis, the venv, node_modules +
chromium-1208 all intact; the stack up (backend 200 · web 307). The
full P84 baseline reproduced BEFORE any change, no live defect this
time: pytest **1328/1328** · vitest 795/795 · tsc/eslint 0 · mypy
631/823 · mobile-nav 17/17 + translate PASS first-run · the p83 probe
9/9 · the status block rendering.

**The sprint (audit report 2's F-07 cache seam, re-verified live):**
the tenant-context middleware cached POSITIVE membership 300s with NO
invalidation surface anywhere — the registered B-9 window (a revoked
member keeps access up to the TTL). The mutation-site census (live):
exactly two production `UserOrganisation` writes repo-wide (the
org-creation create + the default-flag update) — no revoke surface
exists yet, which is why the finding sat registered. The design
decision: build the invalidation as a **library seam** now, so the
future membership-management surfaces call one line instead of
re-discovering the cache dance — the window closes by construction.

**The execution (TDD RED-first):** (1) the 5-test batch RED (no
module) → (2) `common/membership_cache.py` — `verify_membership`
(the middleware's dance lifted out, positive-only caching preserved)
+ the invalidation trio (`invalidate` / `invalidate_user` /
`invalidate_org`); (3) the live engineering discovery — **Django's
RedisCache prefixes keys with `:1:`** (the version+db prefix), so the
SCAN walk normalizes the prefix away (`scan_iter` via
`cache._cache.get_client(key, write=True)`; the first two test
iterations found the org-sweep failing on exactly this); (4) the
middleware delegates (the inline dance retired); (5) the
org-creation site carries the seam. Mid-sprint mypy hygiene: the
ratchet flagged the new module (634) — fixed at source (the UUID
normalization for the FK lookups + the getattr-guarded raw-client
access), landing the ratchet **631 → 630 — a shrink** (the P82
precedent honored).

**The claims reworded (F-07 doc seam + F-08/09 remainder):** the
README multi-tenancy row scoped (RLS defends against app query bugs;
the app role itself is trusted — the registered architectural limit);
the PAD §5 JWT wording now states the true invariant (**no persistent
token storage; the refresh token never handled by JS**) instead of the
overbroad NEVER-access claim; the classifier kept at 5 -
Production/Stable with the rationale documented.

**The gate (post-change, every number executed):** pytest
**1333P/0F/0S ×2** (1328 + 5) · vitest 795/795 (inertness) · tsc 0 ·
eslint 0 · ruff 0 · **mypy 630/823 (the ratchet shrank)** ·
**e2e:full 53/53** · mobile-nav 17/17 + translate — the TWENTY-SECOND
consecutive sprint, NO TailwindCSS v4 bug · the corpus-truth gate 4/4
(the manifest + the six surfaces moved together — the P84 doctrine
enforced by its own gate) · the probes PASS · 8 screenshots (632-639)
DOM-truth asserted + pixel-verified · npm audit 0 + pip-audit 0 · the
`.env.example` sweep holds (seventeenth consecutive).

**The docs batch:** the four governing headers (CLAUDE 2.83.0 / SKILL
2.67.0 / PAD 3.72.0 / AGENTS P85 status block), the API guide 3.19.0
+ the P85 addendum (no API-surface change), DEPLOYMENT's §16 P85
revision, both posters, the sandbox-setup runbook skill (the §9b
membership-cache doctrine — the `:1:` prefix + the raw-client path,
the troubleshooting row, the frontmatter read_when), `.env.example`'s
P85 entry, worklog + this session log + the P85 report.
