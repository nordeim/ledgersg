# REMEDIATION PLAN — P167 (2026-12-18, session 343)
## The invoicing/views typing sprint — 32 raw (26 defs + 4 misc + 2 arg-types) + the gst service's Decimal|bool family (3) + the docker/ mirror's Trixie re-base — the typing-sprint family's sixth rung

| Item | Value |
|---|---|
| Input | The P166 plan's §9 forward register ("the app-level views tail — invoicing/views.py 32 (its own sprint: the biggest remaining file) · gst 3 (the service's Decimal\|bool return — the service rung)") + the session-343 record (the owner's saved P166 log at `c074c2d2`, over the pushed `63a9a6ac`). The cycle prompt carries ONE new standing ask: the `docker/` mirror's base image becomes **`postgres:17-trixie`** (the owner's digest `sha256:0fcd3693...c121`) for BOTH `docker-compose-z-dev-sandbox.yml` AND `z-sandbox-backend.Dockerfile` — mirroring this sandbox, which the live check confirmed is itself **Debian 13 (trixie)**, Node **v24.23.0**, Python 3.12.16. `skills/` excluded. NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Base | `c074c2d2` (the owner's session-343 commit over the pushed `63a9a6ac`) |
| Doctrine | The P162–P166 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite polices live. All fixes at the source, never `# type: ignore`; the honest guard over the fabricated sentinel. The ratchet's rule: shrink-only, re-pin AFTER via `--update-baseline`. **The P165/P166 lessons live: the bare ruff gate re-runs IMMEDIATELY after every import edit, and stub-only symbols live under TYPE_CHECKING with `from __future__ import annotations` AT THE FILE HEAD** |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 251 / normalized 262** (the P166 bases) · mobile-nav 17/17 (verdict #133) · e2e:full 86/86 · rls_smoke 13/13 (both P166 records) |

---

## 0. The slice's honest scope (measured at `c074c2d2`)

The register's two rows measured live: **invoicing/views.py 32 raw** (26
`no-untyped-def` + 4 `misc` + 2 `arg-type`) and **gst/views.py 3**
(union-attr: `Decimal | bool` has no `quantize`). peppol measured **0**
(P166 already cleared it). Three families:

**(a) The str→UUID residue — 4 `misc` + the 21 `org_id: str` signatures.**
The P166 live find's own family: invoicing's view methods still read
`org_id: str` (21 signatures; the 4 `misc` rows are the
`.filter(org_id=org_id)` sites mypy flags where the annotation feeds
the lookup). The URL layer binds `<uuid:org_id>` — the same converter
truth P166 proved live (`resolve()` returns UUID instances). The honest
fix: the same signature truth pass, plus the sibling path params
(`contact_id`, `document_id`, `payment_id`, `allocation_id` — the file's
own set, every one a `<uuid:>` converter; verify each in urls.py
before flipping).

**(b) The ReturnDict-vs-list envelope — 2 `arg-type`.**
`page_envelope(request, limit, offset, serializer.data, total)` — with
`many=True` the DRF stubs type `.data` as `ReturnDict` (the stub cannot
switch classes on the `many` flag), but the LIVE runtime returns
`ReturnList` (a `list` subclass — proven live this session). The
codebase's own established honest form, at journal.py:108 and
banking.py:240/511: **`list(serializer.data)`** — the wrap both
satisfies the annotation and matches what the caller actually receives.
Both invoicing sites take the same fix (zero behavior change: `list()`
of a list-subclass preserves the value; the suite is the proof).

**(c) The gst service's `Decimal | bool` — 3 `union-attr` downstream.**
`GSTCalculationService.calculate_line_gst` annotates its return
`dict[str, Decimal | bool]` — the union exists ONLY to accommodate the
`is_bcrs_exempt` flag riding in the same dict. The three monetary keys
are ALWAYS `Decimal` at runtime (read the body: `money(amount)`,
`Decimal("0.00")`, `amount + gst_amount`). The lazy annotation makes
every downstream `.quantize()` a union-attr error. The honest fix AT
THE SERVICE: a **TypedDict** (`LineGstResult` — the repo's first;
net/gst/total: `Decimal`, is_bcrs_exempt: `bool`) — the annotation
stops conflating three always-Decimal values with one flag. The
`calculate_document_gst` sibling's `dict[str, Any]` and its own
consumers read the ripple; measure before touching.

**Out of this sprint's scope (registered forward):** the invoicing
services/serializers layer beneath the views (its own file-family
sprint); the test-file remainder (peppol test_ap_adapter 9 · payment
truth 6 · dashboard tdd 5 · the lxml-importing test family); the
standing product decisions (the OVR catalogue + the myTax ADR rows).

## 1. Leg A — invoicing's str→UUID signature truth (21 signatures + 4 misc)

TDD: the invoicing suite green BEFORE (the contract), then the
signature pass (the P166 method: verify every path param's converter in
apps/invoicing/urls.py first, flip `str` → `UUID`, the module import
under the established convention), then green AFTER. The
`UUID(str(org_id))` coercions inside the bodies stay — they are the
defense-in-depth the P166 sprint left in place (a str arriving from a
non-converter path still works); only the annotations stop lying.

## 2. Leg B — the envelope wrap (2 sites)

`serializer.data` → `list(serializer.data)` at 120 and 265 — the
journal/banking precedent form. The invoicing suite green before and
after.

## 3. Leg C — the gst service's TypedDict (3 downstream)

`LineGstResult(TypedDict)` in calculation_service.py; the return
annotation flips; the views' three `.quantize()` sites resolve WITHOUT
touching the views (the service's own honest shape kills the union).
The gst suite green before and after. Check `calculate_document_gst`
and the tasks/turnover consumers for the ripple — measure, then fix at
the source if the ripple is real.

## 4. Leg D — the docker/ mirror's Trixie re-base (the cycle's standing ask)

The live-verified sandbox truth drives it: **Debian 13 (trixie) · Node
v24.23.0 · Python 3.12.16**. Three changes:
1. `docker-compose-z-dev-sandbox.yml`: the db service's image becomes
   `postgres:17-trixie@sha256:0fcd36932bfbfeb1bbb52633179f12086f9f2a2bd8dca2ef39e60929b642c121`
   (the owner's digest) — the alpine 17 pin retires.
2. `z-sandbox-backend.Dockerfile`: the base becomes the same
   `postgres:17-trixie` image per the prompt's explicit ask ("use
   'postgres:17-trixie' as the base Docker image for the compose and
   the backend Dockerfile") — the postgres image carries PG 17 client
   + server libs on trixie; the venv leg still installs Python via the
   image's own toolchain. **Verify live first**: the postgres image's
   Python availability (it ships python3 for its own entrypoint hooks —
   the initdb chain runs python-free, but pip/venv need the dev
   headers; if the stock image lacks pip, the Dockerfile adds the
   trixie `python3-venv`/`python3-pip` apt packages — the honest
   mirror of setup_leg_venv.sh).
3. `z-sandbox-web.Dockerfile`: **node:20-slim → the trixie-era Node 24**
   (the sandbox runs v24.23.0; the P166 placeholder digest retires for
   a real pinned digest — resolve it live from Docker Hub if
   reachable, else the tag + the honest note).

The static validation re-runs (yaml parse + the 4-service contract +
the digest forms); `docker/README.md` and the P166 doc references
update (the trixie base + Node 24; the placeholder-digest note
retires where the real digest lands).

## 5. The ratchet re-pin + the register

After the legs: the raw + normalized counts re-measured; the baseline
re-pinned via `--update-baseline` (after, never before). Expected
shrink: raw 251 → ~219 (the 32-file slice + the gst 3 → ~35 honest
fixes; the invoicing services layer registered forward). Normalized
262 → ~230.

## 6. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0 ·
eslint 0 · ruff 0 both gates · mypy raw + normalized **re-pinned at
the measured counts** · e2e:full **86/86** · rls_smoke 13/13 ·
translate PASS · env sweep zero drift · mobile-nav 17/17 (verdict
#134) · the corpus gate 8/8 (the manifest + badge **4092 unchanged**
— the typing sprint adds zero tests by design) · the Docker batch
gates PASS (P110 suite + the mirror's static contract) · the
fresh-load honest (NO schema rung — v1.2.44 HOLDS, the census
39/129/34).

## 7. Forward (registered, not executed)

1. **The invoicing services/serializers layer** (the views' own
   upstream — its own file-family sprint).
2. **The test-file remainder** (peppol test_ap_adapter 9 · payment
   truth 6 · dashboard tdd 5 · the lxml-importing test family).
3. **The standing product decisions** (the OVR catalogue + the myTax
   ADR rows — unchanged).
