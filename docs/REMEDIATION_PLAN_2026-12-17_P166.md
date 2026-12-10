# REMEDIATION PLAN — P166 (2026-12-17, session 341)
## The core/views-tail typing sprint — pdpa 15 · organisations 18 · members 7 · audit_log 5 · fiscal 8 (53 raw) + the same-family str→UUID correction in peppol 8 — the typing-sprint family's fifth rung

| Item | Value |
|---|---|
| Input | The P165 plan's §4 forward register ("the core/views tail — pdpa 5 · organisations 4 · the remaining views files") + the session-341 record (the owner's saved P165 log at `f91c08eb`, pushed and verified). The cycle prompt also names ONE new deliverable: **`docker/docker-compose-z-dev-sandbox.yml` + config under a new `docker/` folder** — a second Docker setup mirroring the sandbox (PG17 + Redis + venv + web, code + schemas auto-deployed at build time) so test results can be validated independently. This plan's §6 covers it; it is a config deliverable, NOT a typing matter, and it lands after the code legs. `skills/` excluded. NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Base | `2a7687a2` (the owner's session-341 commit over the pushed `f91c08eb`) |
| Doctrine | The P162–P165 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite polices live. All fixes at the source, never `# type: ignore`; the honest guard over the fabricated sentinel; the assert/isinstance-narrow convention. The ratchet's rule: shrink-only, re-pin AFTER via `--update-baseline`. **The P165 lesson live: every import edit re-runs the bare ruff gate IMMEDIATELY, not at matrix time.** NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** (138 files) · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 314 / normalized 281** (the P165 bases) · mobile-nav **17/17 (verdict #132: NO TailwindCSS v4 bug)** · e2e:full 86/86 (the P165 record) · rls_smoke 13/13 (the P165 record) |

---

## 0. The slice's honest scope (measured at `2a7687a2`)

The register's five core/views files read **53 raw** — the register
numbers (pdpa 5 · organisations 4) had grown: the P164/P165 sprints'
pyproject work re-surfaced rows in files the register had counted at
the older, narrower basis. Three families dominate, and one of them
is a **lie at the annotation level** discovered live:

**(a) The str→UUID org_id lie — 11 raw across fiscal 4 · organisations 5 · peppol 2.**
Every view method reads `def get(self, request, org_id: str)`. But the
URL layer binds `path("api/v1/<uuid:org_id>/", ...)` — and Django's
uuid converter produces a **`UUID` instance at runtime**, proven live
(`resolve()` on the real URLConf: `{'org_id': 'UUID'}`). The `str`
annotation is the lie; the ORM lookup then works only because
Django coerces. The honest fix: the signature reads
`org_id: UUID` (with `from uuid import UUID`), matching the runtime
truth — NOT a cast, NOT a coercion; the annotation stops lying.
The same correction at peppol's two sites and, where present in
these five files, `membership_id`/`year_id`/`period_id`/`contact_id`
path params read the same fix. **Blast-radius check first**: the
tests that call these views directly (not via client) must be
re-checked; a direct-call test passing a raw str would now be a
type-error at mypy-time but still run (annotations don't police
runtime) — the suite is the proof.

**(b) The audit_read_service chain — 2 raw in audit_log (5 total: 3 defs + 2 iter).**
`list_events` returns `tuple[object, int]` — the `object` made every
`for row in rows` an `attr-defined` error downstream. The honest fix
AT THE SERVICE: `tuple[QuerySet[AuditEvent], int]` (django-stubs
resolves the model's fields; the serializer/dict rows read cleanly).
The module also has 3 `no-untyped-def` rows of its own consumed by
the same chain.

**(c) members.py — 7 raw: 5 stale ignores + 2 arg-types.**
The 5 stale `# type: ignore[no-untyped-call]` comments sit on
`CanManageUsers().has_permission(request, self)` calls — the P82
exception-constructor sprint typed `has_permission`... verify: the
signature NOW reads `has_permission(self, request: Request, view:
APIView) -> bool` (typed at P133-ish era) — so the ignores are
genuinely dead config, remove them. The 2 arg-types: `withdraw`'s
`invitation_id: UUID` vs the str param (the same str→UUID family,
one site) and `unlock_member_account`'s `AppUser | AnonymousUser`
(the P165 narrow doctrine, one site).

**(d) pdpa.py — 15 raw: 3 ratelimit imports + 8 defs + 222's ValidationError call + 3 more.**
The 3 `django_ratelimit` import rows are the P165 family exactly:
the pyproject section-1 list gains `django_ratelimit`,
`django_ratelimit.core`, `django_ratelimit.exceptions` (the import
sites stay, the imports resolve). The 222 call
`ValidationError({"mode": ...})` passes a dict where the typed
signature reads `message: str | None, code: str | None, details:
dict | None` — the honest fix: `ValidationError(details={"mode":
"..."})` (or the message form if the details envelope isn't
rendered). **Check the renderer first**: does the API error envelope
serialize `details`? If yes, `details=` preserves the response
byte-for-byte; the suite is the proof.

**(e) The mechanical defs — 31 raw across the five files.**
`no-untyped-def`: the `(self, request)` / `(self, request, org_id)`
method params. The honest types: `request: Request`, `org_id: UUID`
(the (a) fix rides along), `-> Response`. Where a def wraps
`@wrap_response`, the return stays `Response` (the decorator's own
contract). The P165 forward rule: after the pass, the bare ruff gate
re-runs immediately.

**Out of this sprint's scope (registered forward):** the app-level
views tail — invoicing 32 · peppol's remaining 6 defs · gst 3 (the
service's `Decimal | bool` return: `net_amount`/`gst_amount`/
`total_amount` come back as `Decimal | bool` because the service
returns a dict whose values read as the union — a service-layer
typing rung, not a views fix; measured, registered, left for the
invoicing/service sprint). The gst rows are the same
`Decimal|bool` family — NOT fixed here; the register carries them.

## 1. Leg A — the str→UUID signature truth (fiscal 4 + organisations 5 + peppol 2 = 11)

TDD: the fiscal/organisation/peppol suites green BEFORE (the
contract), then the signature change, then green AFTER. The
`UUID` import lands; each def's `org_id: str` becomes `org_id: UUID`
(and the sibling path params: `year_id`, `period_id`,
`membership_id`, `invitation_id` — each file's own set). The
lookup bodies stay byte-identical (Django's coercion already
handled the str at runtime; the annotation now tells the truth).

## 2. Leg B — the audit chain (service 3 + audit_log 2+3 = 8)

The service's `list_events` return becomes
`tuple[QuerySet[AuditEvent], int]`; its own 3 untyped defs gain
`Request`/UUID params. audit_log's two `for row in rows` blocks
then resolve; its 3 untyped defs gain the same. The audit suite
(list + CSV export digest) green before and after.

## 3. Leg C — members.py (7)

5 dead ignores removed (verify `has_permission` is typed first —
read its def; if the ignore is NOT dead, the row stays and the
plan's Leg C readjusts to type `has_permission` at ITS source —
the permission file is the same surface). The withdraw site:
`invitation_id: UUID` param (the (a) family). The unlock site:
the P165 `_require_user`-style narrow (`request.user if
isinstance...`). Members suite green before and after.

## 4. Leg D — pdpa.py (15)

The pyproject section-1 list gains the three django_ratelimit
modules (the P165 disposition, verified live at P165: no py.typed,
no stubs). The 222 call becomes `ValidationError(details={...})`
after the renderer check. The 8 mechanical defs (the (e) family).
PDPA suite green before and after.

## 5. Leg E — the remaining mechanical defs (members/organisations/fiscal/audit_log remainder)

The (e) family pass: `request: Request`, path params per (a),
`-> Response`. **The P165 lesson: the bare ruff gate runs
immediately after this leg's import edits.**

## 6. The docker/ deliverable (the cycle's standing ask)

**`docker/docker-compose-z-dev-sandbox.yml`** + the supporting files
under `docker/` — a SECOND, self-contained compose that mirrors
this sandbox: four services (PG 17, Redis, the backend venv, the
web dev server) with the code baked at build time and the complete
dev + test schemas deployed automatically (migrate + the RLS/census
gates re-runnable inside). Design notes: the PG service reuses the
P110 image's init scripts (the `docker-initdb/` family: the
`ledgersg`/`ledgersg_app` roles + the dev/test DBs); the backend
image builds the venv from pyproject (mirroring
`docs/setup_leg_venv.sh`) and runs migrate at container start; the
web image mirrors `docs/setup_leg_web.sh` (node_modules install at
build, dev server on :3000); the compose wires the same env vars
the `.env.example` documents. A README in `docker/` states the
start-up order and the honest boundaries (what the mirror does
NOT reproduce: the rootless-PG socket path, the sandbox's own
`/home/z` layout). The P110 Docker gate suite stays green; the new
compose is validated by `docker compose config` (no live docker in
this sandbox — stated plainly, not faked).

## 7. The ratchet re-pin + the register

After the legs: the full raw + normalized counts re-measured; the
baseline re-pinned via the script's own `--update-baseline` (after,
never before). Expected shrink: raw 314 → ~275 (the 53-file slice
+ the peppol 11 → ~39 honest fixes; the 8 peppol defs registered
forward, the gst 3 registered forward). Normalized 281 → ~255.

## 8. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0
· eslint 0 · ruff 0 both gates · mypy raw + normalized **re-pinned
at the measured counts** · e2e:full **86/86** · rls_smoke 13/13 ·
translate PASS · env sweep zero drift · mobile-nav 17/17 (verdict
#133) · the corpus gate 8/8 (the manifest + badge **4092
unchanged** — the typing slice adds zero tests by design) · the
Docker batch gates PASS (P110 suite + the new compose's `docker
compose config` validation) · the fresh-load honest (NO schema
rung — v1.2.44 HOLDS, the census 39/129/34).

## 9. Forward (registered, not executed)

1. **The app-level views tail** — invoicing/views.py 32 (its own
   sprint: the biggest remaining file) · peppol's remaining 6 defs
   · gst 3 (the service's Decimal|bool return — the service rung).
2. **The test-file remainder** (peppol test_ap_adapter 9 · payment
   truth 6 · dashboard tdd 5 · the lxml-importing test family).
3. **The standing product decisions** (the OVR catalogue + the
   myTax ADR rows — unchanged).
