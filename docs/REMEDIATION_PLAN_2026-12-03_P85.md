# LedgerSG — Remediation Plan P85: The Membership-Cache Invalidation Pass (F-07's cache seam) + The Claim-Precision Remainder (F-08/09)

**Date:** 2026-12-03 (session 189/190)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-03_P84.md` (executed at `faea6913`, pushed; the user's `6f31f2e5` added session_189 — the P84 transcript)
**Inputs validated this session:** the P84 deferred register's first item — audit report 2's **F-07 (MEDIUM, VERIFIED+REGISTERED)**: *"RLS trust boundary + revocation window"* — re-verified against the live tree this session, PLUS the F-08/F-09 claim-precision remainder (the two surfaces P84's claim pass did not reach).

## 1. The findings (verified live, this session)

### Finding A — the membership cache has NO invalidation surface (F-07's cache seam)

`common/middleware/tenant_context.py:219-242` (`_verify_org_membership`):
- POSITIVE lookups cached 300s under `user_org:{user.id}:{org_id}`.
- The comment registers the B-9 deferral verbatim: *"a cached True after revocation... the full design rides the deferred register"* — the revoked member keeps access up to 5 minutes.
- **Verified live this session: there is no invalidate surface anywhere.** Repo-wide `UserOrganisation` mutation sites (non-test): exactly TWO — `organisation_service.py:293` (create at org-creation) and `views/auth.py:377` (the `is_default` flag update). There is NO invite/revoke/role-change surface at all — the audit's invalidation fix has nothing to hook yet, which is exactly why the finding sat registered.
- **The design decision (documented, this plan's own recommendation):** build the invalidation as a *library seam* now — a `common.membership_cache` module owning set/invalidate/clear-user/clear-org — and call it at every CURRENT and FUTURE mutation surface. The future invite/revoke views (the P86+ roadmap) then call one line, never re-implementing the cache dance. This makes the deferred window closable-by-construction rather than re-discoverable.

### Finding B — the trust-boundary claim overstates (F-07's doc seam)

README's differentiator row `Database-enforced isolation ✅ vs Application-layer only ⚠️` overstates: RLS defends against *app query bugs*, NOT a compromised app role (the P67-registered architectural limit: a self-set GUC under `ledgersg_app` exposes any org's rows — `app.current_org_id` is caller-settable by design because the app role must set it per-request). The claim needs scoping, not removal — the enforcement is real, the trust model is "the app is trusted; RLS catches app bugs".

### Finding C — the claim-precision remainder (F-08/F-09, the two surfaces P84 didn't reach)

- **F-09 (the bigger of the two): the PAD's "Zero JWT Exposure" rule** (`Project_Architecture_Document.md:497-498` — *"Browser JavaScript must NEVER have access to JWT tokens"*) vs the implementation reality: the access token lives in JS memory **by design**; login/refresh response BODIES carry the token pair (incl. refresh) to API clients — browser JS receives them. The audit's fix: reword to "no persistent token storage; refresh never handled by JS" (which IS the true invariant: no localStorage/cookie on the access token; the refresh cookie is HttpOnly so JS never reads it; JS memory is by-design ephemeral).
- **F-08 residue: the pyproject classifier** says `Development Status :: 5 - Production/Stable` — the audit found `4 - Beta` and flagged the *mismatch with the README's production-ready claims*; P84 scoped the claims, and the classifier was since moved to 5. Verified this session: 5 is now the honest one (the suite green + the audit's closed register + the SQL-first production path). Decision: keep 5, document the reasoning in the PAD's status note.

## 2. The plan (TDD, RED-first)

### T1 — the membership-cache library seam (the F-07 cache fix, RED-first)

`common/membership_cache.py` — a small, typed, fail-open-on-Redis-down module:
- `verify_membership(user_id, org_id) -> bool` — the current DB check, lifted verbatim from the middleware (the middleware becomes a consumer).
- `invalidate(user_id, org_id)` / `invalidate_user(user_id)` / `invalidate_org(org_id)` — the missing surfaces, delete the exact keys.
- The middleware's `_verify_org_membership` delegates to the module (byte-equal behavior for positive lookups; the negative-lookup non-caching stays).
- **RED-first test batch** (`tests/core/test_membership_cache_p85.py`): a member's positive cache entry, then `UserOrganisation.delete()` + `invalidate()` → the next `verify_membership` is a DB re-read that returns False (the pre-P85 behavior asserted RED first: without invalidation the cached True survives). Plus: the invalidation is idempotent, the Redis-down path fails open with a warning log (the middleware's own fail-secure posture preserved — cache failure never denies a member, DB failure never grants).
- **The hook sites** (verified, the only two production mutation surfaces): `organisation_service.py`'s create (invalidate the new member's key — belt-and-braces, the create is a grant not a revoke), and a signals module is deliberately NOT used (no model-level signal fires on the raw `.update()` the default-flag view uses — the seam is explicit-call, documented).

### T2 — the trust-boundary claim rewording (F-07's doc seam)

The README differentiator row + the PAD's trust-model note: scope the claim to its real semantics — *"Database-enforced isolation (RLS): every query is org-scoped at the SQL layer — defends against app query bugs; the app role itself is trusted (the registered architectural limit: per-request GUC setting requires it)"*. The standing corpus gate's surface list does not cover this row (verified: the row is prose, not a count surface) — no manifest interplay.

### T3 — the claim-precision remainder (F-08/09)

- The PAD's §5 rewording: "Zero JWT Exposure" → the true invariant, stated as the audit prescribes (no persistent token storage; refresh never handled by JS; the token pair in response bodies is API-client shape, JS-held access token is by-design ephemeral in-memory).
- The PAD's status note records the classifier decision (5 - Production/Stable kept, the reasoning).

### T4 — the full gate matrix (post-change)

pytest (expect 1328 + N new) · vitest 795/795 (inertness — zero web source change expected) · tsc 0 · eslint 0 · mypy (the new module is typed; the ratchet may shrink — the constructor-typing precedent) · e2e:full 53/53 · mobile-nav 17/17 + translate (the TWENTY-SECOND consecutive sprint) · the probes + the corpus gate · screenshots (the session-190 set) · the docs batch (the eight governing docs' status headers + the posters + the sandbox-setup skill + `.env.example`'s sweep) · **the corpus-truth gate interplay**: the suite count moves → bump `scripts/status_manifest.json` WITH the six surface edits in the SAME commit (the P84 doctrine's own discipline — the gate enforces it now).

## 3. What this plan deliberately does NOT do (the honest scope)

- **The SECURITY DEFINER read functions** (F-07's long-term item): a per-table read-function migration is a multi-sprint SQL surface change (the P67 note's own "long-term" scoping) — it stays registered for a P87+ SQL sprint, AFTER the membership surface exists to motivate it. Building it now, with no revoke surface to defend against, is speculative surface area.
- **The invite/revoke/role-change UI + endpoints themselves** (the actual membership-management feature): a product feature, not a remediation — P86's register (the BCRS UI sprint may fold it if the user prioritizes it).
- **F-11/12/13** (Quick Start / BCRS UI / repo hygiene) — P86 as sequenced.

## 4. The validation record (pre-execution, this session)

- The baseline matrix reproduced on the untouched tree: pytest **1328/1328** · mobile-nav **17/17** + translate **PASS** (first-run) · mypy **631/823 ratchet OK** · the p83 probe **9/9** · the status block renders (1328 · 795 · 53 · 2176). Vitest/tsc/eslint re-run in-flight (the P84 numbers expected).
- The F-07 cache seam verified verbatim (`tenant_context.py:219-242`, the B-9 comment).
- The mutation-site census verified (exactly two production `UserOrganisation` writes repo-wide).
- The F-08/09 surfaces located verbatim (PAD:497-498; pyproject:13; README's differentiator row).
- The idiom precedents verified in-tree: the P20 posting-side cache invalidation (the same fail-open doctrine), the P17 cache-interim comment (the seam being closed), the P66 definer-writer gates (the read-function successor's shape).
