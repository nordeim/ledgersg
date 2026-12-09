# LedgerSG — Remediation Report P85: The Membership-Cache Invalidation Pass (The B-9 Revocation Window Closed by Construction) + The Claim-Precision Remainder

**Date executed:** 2026-12-03 (session 189/190) · **Base:** `6f31f2e5` (main)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-03_P85.md` · **Session log:** `docs/session_190.md`
**The finding:** audit report 2's **F-07 (MEDIUM, VERIFIED+REGISTERED)** — the RLS trust-boundary + revocation-window cache seam — re-verified live this session, PLUS the F-08/F-09 claim-precision remainder.

## 1. The verified findings

### Finding A — the membership cache had NO invalidation surface (F-07's cache seam)

`common/middleware/tenant_context.py`'s `_verify_org_membership` cached POSITIVE lookups 300s under `user_org:{user.id}:{org_id}` — the comment itself registering the B-9 deferral: *"a cached True after revocation... the full design rides the deferred register."* Verified live: the only production `UserOrganisation` mutation sites repo-wide are the org-creation create (`organisation_service.py:293`) and the default-flag update (`views/auth.py:377`) — **no invite/revoke/role-change surface exists yet**, which is exactly why the finding sat registered: the invalidation fix had nothing to hook.

### Finding B — the trust-boundary claim overstated (F-07's doc seam)

The README differentiator row `Database-enforced isolation ✅` overstates: RLS defends against *app query bugs*, NOT a compromised app role (the P67-registered architectural limit — the app role must set the GUC per-request, so it is trusted by design).

### Finding C — the claim-precision remainder (F-08/F-09)

- The PAD §5 rule *"Browser JavaScript must NEVER have access to JWT tokens"* vs the implementation (the access token in JS memory by design; the token pair in response bodies for API clients). The true invariant: **no persistent token storage; the refresh token never handled by JS**.
- The pyproject classifier `5 - Production/Stable` (moved from 4 - Beta since the audit; verified as the honest one — kept, rationale documented).

## 2. The executed remediation (TDD RED-first, +5 tests, all GREEN)

- **T1 — the library seam** `common/membership_cache.py`: `verify_membership` (the middleware's own dance lifted out; the P17 positive-only caching preserved; fail-open on Redis down) + **the invalidation trio** — `invalidate(user, org)` (single revoke), `invalidate_user(user)` (user-wide sweep), `invalidate_org(org)` (org-wide sweep), all idempotent. The 5-test batch (`tests/core/test_membership_cache_p85.py`) pinned the contract RED-first — including the cached-True-survives-delete window as the pre-fix behavior. **The live engineering discovery:** Django's RedisCache prefixes keys with its `:1:` version+db prefix — the SCAN walk (`scan_iter` via `cache._cache.get_client(key, write=True)`, never KEYS) normalizes the prefix away; the walk degrades to the TTL bound on a non-Redis backend (logged, never raised).
- **The delegation**: the middleware's `_verify_org_membership` now calls the seam (byte-equal behavior; the inline dance + the unused cache import retired).
- **The hook**: the org-creation site carries the seam — every future membership mutation copies the one-liner instead of re-discovering the cache dance; the B-9 window closes **by construction**.
- **T2 — the trust-boundary rewording**: the README multi-tenancy row scoped to its real semantics.
- **T3 — the claim-precision remainder**: the PAD §5 reworded to the true JWT invariant; the classifier rationale documented; the PAD §6's middleware wording untouched (accurate).

## 3. The gate (post-change, every number executed)

pytest **1333P/0F/0S ×2** (1328 + the batch's 5; the second run after the mypy-driven normalization fix) · vitest **795/795** (inertness — zero web source change) · tsc 0 · eslint 0 · ruff 0 (all touched files) · **mypy 630/823 — the ratchet SHRANK** (631 → 630: the module typed clean + the middleware's inline-dance removal retired a finding; the P82 constructor-typing precedent honored — fixed at source, not suppressed) · **e2e:full 53/53** · mobile-nav **17/17** + translate **PASS** — the TWENTY-SECOND consecutive sprint, NO TailwindCSS v4 bug (first-run PASS) · the corpus-truth gate 4/4 (the manifest + the six surfaces moved together — the P84 doctrine enforced by its own gate) · the probes PASS · 8 screenshots (632-639) DOM-truth asserted + pixel-verified · npm audit 0 · pip-audit 0 · the `.env.example` sweep holds (zero drift, seventeenth consecutive re-verification).

## 4. The deferred register (honest, unchanged)

**P86** — the BCRS per-line UI affordance + the Quick Start/archive/LFS/skills-submodule hygiene (F-11/12/13). **The SECURITY DEFINER read functions** (F-07's long-term item) — deliberately deferred to a later SQL sprint: no revoke surface to defend against exists yet; building the read functions now is speculative surface area (the P67 note's own "long-term" scoping). Period-end FX revaluation remains the roadmap item (P82's documented non-goal). The invite/revoke/role-change endpoints themselves are product features (P86+).
