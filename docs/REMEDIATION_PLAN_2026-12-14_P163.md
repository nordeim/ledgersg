# REMEDIATION PLAN — P163 (2026-12-14, session 335)
## The services-layer typing slice — document_service + transmission_service (the P162 forward register's registered row, 22 normalized classes) + the small services tail (payment_service 7 · xml_validation_service 6 · calculation_service 6 · return_service 5 · dashboard_service 5) — the typing-sprint family's second rung

| Item | Value |
|---|---|
| Input | The P162 plan's §6 forward register (row 1: "the next typing slice — the services layer, document_service 13 + transmission_service 9, needs per-site reading") + the session-335 record (the owner's saved P162 log at `3fadf550`, pushed and verified). This cycle's first deliverable, executed before the plan: **the new canonical poster `docs/ledgersg_poster.html` aligned to the P162 truth** — 8 claim edits (P161→P162, the manifest date, the plan links, the mypy-ratchet terminal line), the mechanical claims check (15/15 PASS vs `scripts/status_manifest.json`), the responsive fixes (the hero CTA stack + the 620px clone row + the `minmax(0,1fr)` grid-blowout fix + the ledger table's own scroll box — the 375px overflow 513→0), the copy-button + reveal smoke, the JS-off render (10.7k chars), and the 1760/1761 screenshots. The poster's doctrine held: every figure maps to the manifest or a named gate |
| Base | `fa711690` (the owner's poster + session-335 commits over the pushed-and-verified `3fadf550`) |
| Doctrine | The P162 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite is the proof. All fixes at the source, never `# type: ignore`; every parsed/derived name bound UNCONDITIONALLY (the year_parsed NameError lesson); the parsed-name shape for every re-binding; the honest guard over the fabricated sentinel. The ratchet's own rule: the count may shrink, never grow; re-pin only AFTER the fix, via the script's own `--update-baseline`. `skills/` excluded from checking/testing/compilation. NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** (138 files) · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 534 / normalized 412** (both reproduced exactly this session) · mobile-nav **17/17 (verdict #126: NO TailwindCSS v4 bug)** · e2e:full 86/86 (the P162 record) · rls_smoke 13/13 (the P162 record) |

---

## 0. The slice's honest scope (measured at `fa711690`)

The 412-class census's services rows: **document_service 13** (the union-attr
family on `PeppolTransmissionLog | None` ×4, the untyped `_iso`/`_queue_peppol_transmission`/`queue_task`
chain, the `lines: list[...] = None` default lie, the `weasyprint` import-untyped,
a `date > None` operator) + **transmission_service 9** (the `dict.get` str|None, the
untyped XMLGenerator/XMLValidation constructors — the chain INTO
xml_validation_service's own 6, the org_id str-vs-UUID lookup, the
`str | Combinable` assignment family ×2, a no-any-return). The tail:
payment_service 7 · xml_validation_service 6 · calculation_service 6 ·
return_service 5 · dashboard_service 5 — each small, each genuine
per-site reading (the P162 lesson: the services layer is NOT a
mechanical pass; forcing it is how wrong annotations get written).

## 1. Leg A — apps/invoicing/services/document_service.py (13)

The union-attr family: the transmission-log reads get honest None guards
(the transmission just failed → the log row's fields are absent — the
refusal, not a crash or a cast). The `lines=None` default: `list[...] | None`
— the honest signature. `_iso`/`_queue_peppol_transmission`/`queue_task`:
typed at their defs (this module's own). The weasyprint import: the
module is genuinely untyped — the scoped `import-untyped` note in the
module docstring, never an ignore. The `date > None`: the guard first.

## 2. Leg B — apps/peppol/services/transmission_service.py (9)

The org_id coercion at the queryset lookup (the P162 convention); the
`dict.get` str|None reads get the or-default; the `str | Combinable`
assignments get parsed names; the XML* constructors: typed at THEIR defs
(the chain into xml_validation_service — Leg D covers its own 6).

## 3. Leg C — apps/banking/services/payment_service.py (7) + Leg E — apps/gst/services/{calculation_service (6), return_service (5)}

The per-site reads; the same shapes as the views slice (the UUID
coercions, the parsed names, the honest Optionals).

## 4. Leg D — apps/peppol/services/xml_validation_service.py (6)

The constructor typing (Leg B's chain lands here) + its own residuals.

## 5. Leg F — apps/reporting/services/dashboard_service.py (5)

The smallest; closes the slice.

## 6. The ratchet re-pin + the register

After the legs: the full raw + normalized counts re-measured; the
normalized-class diff (comm) proves the shrink is real and nothing
regressed elsewhere; `scripts/.mypy_baseline` re-pins at the raw count
via the script's own `--update-baseline` (after, never before); the
skill §8 line carries both bases with the P163 note.

## 7. Forward (registered, not executed)

1. **The serializers slice** (invoicing 7 · journal 6 + the tail) — the
   next typing rung if the services slice lands clean.
2. **The core/views/auth.py 14** — the biggest single file left; needs
   its own sprint (the MFA/auth surface — highest blast radius).
3. **The OVR catalogue + myTax ADR product rows** (the standing
   decisions, unchanged).
4. **The test-file remainder** (peppol test_ap_adapter 9 · payment
   truth 6 · dashboard tdd 5 — the test corpus files; typing them
   changes no production surface, deferred by design).

## 8. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0 ·
eslint 0 · ruff 0 both gates · mypy raw + normalized **re-pinned at the
measured counts** · e2e:full **86/86** · rls_smoke 13/13 · translate
PASS · env sweep zero drift · mobile-nav 17/17 (verdict #127) · the
corpus gate 8/8 (the manifest + badge **4092 unchanged** — the typing
slice adds zero tests by design) · the Docker batch gates PASS (no
Docker file touched) · the fresh-load honest (NO schema rung — v1.2.44
HOLDS, the census 39/129/34).
