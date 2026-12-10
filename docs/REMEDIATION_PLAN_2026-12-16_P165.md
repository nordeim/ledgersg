# REMEDIATION PLAN — P165 (2026-12-16, session 339)
## The auth-view typing sprint — core/views/auth.py (16 raw) + the _refresh_cookie chain (8) — the typing-sprint family's fourth rung: the MFA/auth surface's own sprint

| Item | Value |
|---|---|
| Input | The P164 plan's §6 forward register (the headline row: "core/views/auth.py 14 — the biggest single file; its own sprint (the MFA/auth surface — highest blast radius)") + the session-339 record (the owner's saved P164 log at `a7f96333`, pushed and verified). No new owner file this pull; the poster ask resolves to the P164-alignment check (the poster is P164-aligned — verify the sprint line survives, no re-edit expected) |
| Base | `5c719d37` (the owner's session-339 commit over the pushed `a7f96333`) |
| Doctrine | The P162/P163/P164 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite is the proof, and it polices the sprint live (the P120 counter, the P159 atomic-commit lint, the P164 instance-param trap were the catches). All fixes at the source, never `# type: ignore`; the honest guard over the fabricated sentinel; the assert-narrow convention where a typed raise would trip the P159 lint. The ratchet's own rule: shrink-only, re-pin AFTER via the script's `--update-baseline`. `skills/` excluded. NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** (138 files) · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 353 / normalized 304** (the P164 bases) · mobile-nav **17/17 (verdict #130: NO TailwindCSS v4 bug)** · e2e:full 86/86 (the P164 record) · rls_smoke 13/13 (the P164 record) |

---

## 0. The slice's honest scope (measured at `5c719d37`)

`core/views/auth.py` reads **16 raw** at this base (the register grew by
two since the P164 census — the rate-limit decorator rows). Three
families:

**(a) The django_ratelimit stub-less family — 9 raw.** The library
(4.1.0) ships **no py.typed marker and no stubs** — verified live at
planning time (`find` over the installed package: zero py.typed, zero
.pyi; the decorator's own def is untyped: `def ratelimit(group=None,
key=None, rate=None, method=ALL, block=True)`). This is exactly the
celery/1b precedent: the import-untyped at line 7 → the pyproject
section-1 list (decouple, celery, celery.signals, debug_toolbar,
weasyprint, lxml + **django_ratelimit**), and the eight
untyped-decorator sites (register, login ×2, refresh,
password_reset_request, password_reset_confirm, verify_email_request,
verify_email_confirm) → the section-1b list (config.celery,
apps.peppol.tasks, apps.gst.tasks + **apps.core.views.auth**). The
honest disposition, the established one — the decorator's Any-typed
signature is the library's own shape, not our defect.

**(b) The AnonymousUser narrow family — 5 raw.** django-stubs types
`request.user` as `AppUser | AnonymousUser` on AllowAny views; the
callers demand `AppUser`. The codebase's OWN convention already exists
(members.py: `request.user if isinstance(request.user, AppUser) else
None`) — but the auth surface's five sites sit INSIDE
IsAuthenticated-or-branch-guarded flows (change_password,
get_user_organisations, the two session-list lookups), where the
runtime truth is: an anonymous user never reaches the call. The honest
shape: the isinstance-narrow at the top of each guarded branch
(`if not isinstance(request.user, AppUser): return 401`), which is a
REAL branch, not a cast — it keeps the AnonymousUser-refusal explicit
and satisfies mypy. **But the branch must not change behavior**: the
current code returns 401 via permission_classes already; the added
narrow is defense-in-depth at zero behavioral delta. Verify each
site's guard context before writing it (the MFA surface's blast
radius — this is the highest-risk leg).

**(c) The _refresh_cookie chain — 8 raw.** The module (7 defs + 1
no-any-return) feeds auth.py's 579 chain
(`get_refresh_cookie` → `RefreshToken(raw)["jti"]`). The honest defs:
`response: HttpResponse` for the setters, `request: HttpRequest` for
the getter — django-stubs' `response.cookies`/`request.COOKIES`
contracts resolve. The 99 no-any-return: `request.COOKIES.get(...)`
returns Any under the stubs — the honest narrow is `str(cook)`... no:
the honest fix is the explicit `str | None` annotation on a local, or
the `cast` the module already imports in auth.py — prefer the local
variable annotation (the codebase's established local-first style).
Line 579's pair (auth.py): `RefreshToken(raw)` — the stubs type the
`raw` param as `Token | None` (the jwt-stubs' shape) — check the
actual installed stubs' signature at planning time; the honest fix is
the isinstance-narrow (`if not isinstance(raw, str): return None`) or
the str-coercion the cookie getter already guarantees. The line-86
`_emit_auth_audit(user, ...)` def: `user: AppUser` — its two callers
pass `user` (post-login, typed) and `request.user` (line 237 — the
same narrow needed there).

## 1. Leg A — apps/core/views/_refresh_cookie.py (8)

The seven defs' `response`/`request` params + the no-any-return at 99.
Import `HttpResponse` from django.http / `HttpRequest` from
django.http. The `set_session_cookies`/`delete_session_cookies`
composites type transitively once their callees do. **The chain test
first (TDD)**: the cookie family's tests must pass before and after —
the suite that polices this module (search the auth tests for the
cookie surface).

## 2. Leg B — apps/core/views/auth.py (16)

Order: (1) the pyproject sections 1 + 1b (the ratelimit rows) — kills
9; (2) the AnonymousUser narrows at the five sites — kills 5 (and the
237 caller into `_emit_auth_audit`); (3) the 579 RefreshToken pair —
kills 2 (the isinstance-narrow on `raw`); (4) the line-86 def — kills
1. Each narrow lands with its surrounding suite re-run (the
auth/MFA family: the login/logout/refresh/lockout tests).

## 3. The ratchet re-pin + the register

After the legs: the full raw + normalized counts re-measured; the
`scripts/.mypy_baseline` re-pin at the raw count via the script's own
`--update-baseline` (after, never before); the skill §8 line carries
both bases with the P165 note. Expected shrink: raw 353 → ~320 (the
auth 16 + the cookie 8 = 24, minus the config-disposed 9 = ~15 honest
def-fixes); normalized 304 → ~289.

## 4. Forward (registered, not executed)

1. **The core/views tail** (pdpa 5 · organisations 4 · the remaining
   views files) — the views rung continues.
2. **The test-file remainder** (peppol test_ap_adapter 9 · payment
   truth 6 · dashboard tdd 5 · the lxml-importing test family).
3. **The standing product decisions** (the OVR catalogue + myTax ADR
   rows — unchanged).

## 5. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0 ·
eslint 0 · ruff 0 both gates · mypy raw + normalized **re-pinned at
the measured counts** · e2e:full **86/86** · rls_smoke 13/13 ·
translate PASS · env sweep zero drift · mobile-nav 17/17 (verdict
#131) · the corpus gate 8/8 (the manifest + badge **4092 unchanged**
— the typing slice adds zero tests by design) · the Docker batch
gates PASS · the fresh-load honest (NO schema rung — v1.2.44 HOLDS,
the census 39/129/34).
