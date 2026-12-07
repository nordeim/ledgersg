# Remediation Plan — P128: the HALF_UP line-rounding alignment (audit 1's F-02/F-07)

> **Date:** 2026-12-08 · **Sprint:** P128 · **Session:** 270
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`: `docs/Independent_Code_Review_Audit_Report_2026-12-08_1.md`
> + `_2.md`, both auditing HEAD `314620ed` = the P127 tree). Audit 1's
> **F-02 (Medium)** — "Server line rounding is banker's rounding
> (HALF_EVEN), the client and GST engine use HALF_UP … A 1-cent
> difference between the preview the user approves and the persisted tax
> invoice, plus a statutory base (`line_amount`, hence GST and F5 Box
> 1/6) that depends on a rounding mode the rest of the system doesn't
> use" — with its bundled **F-07 (Low)** ("the client GST preview
> disagrees with the server contract … `gst-engine.ts` carries 4-dp line
> subtotal and GST, while the server stores 2-dp"; subsumed by F-02's
> fix). Two secondary single-line legs ride the same sprint: audit 1's
> **F-10 (Low)** — `money()`'s type hint admits the `float` its body
> rejects (mypy cannot catch float callers of the NO-FLOATS primitive) —
> and audit 1's **F-11 (Low)** — the tree's ONE lint warning
> (`e2e/pdpa.spec.ts:1:16` unused `expect`), the only contradiction of
> the PAD's "ESLint 0 errors / 0 warnings (src+e2e)" register row.
> Severity-first over audit 2's register: audit 2's H-01 (Peppol
> identity) needs a live sandbox `DELIVERED` receipt this sandbox cannot
> produce (registered forward with its code-level half), H-02 (MFA) is
> the explicitly long-term register, and H-03's filing path was already
> gated at P125 — F-02 is the only remaining Medium that is BOTH
> fully-verifiable in this sandbox AND deterministic (executed evidence
> at both boundaries).
>
> **Baseline reproduced before any change (this session, fresh-wipe
> rebuild):** backend **2092** (run 1, 58.81s) · vitest **924/924** ·
> tsc **0** · eslint **0 errors / 1 warning** (the F-11 warning,
> reproduced exactly as the audit measured it) · mobile-nav **17/17 —
> the EIGHTY-SECOND consecutive verdict: NO TailwindCSS v4 bug** ·
> mypy ratchet **684≤823** · env sweep **zero drift** · translate probe
> **PASS**. The full stack (rootless PostgreSQL 17, Redis 7.2.5,
> backend :8000, web :3000, canonical substrate) rebuilt from the
> runbook and all readiness gates green BEFORE this plan was executed.

## 0. The validation ledger (both audits, re-validated at the P127 tree)

Every finding below was re-checked against the codebase this session
(before any change). Findings from the P118-era register that the two
new audits re-list as already-remediated (P119–P127: audit 1's prior
H-02/H-04/H-05, audit 2's F-01/F-02/F-03/F-04) are NOT re-litigated —
the new audits' own §"Remediated since P118" is confirmed by the P125/
P126/P127 commits + this session's green baselines.

### Audit 1 (`Independent_Code_Review_Audit_Report_2026-12-08_1.md`)

| ID | Sev | Status at P127 | This session's re-validation |
|---|---|---|---|
| F-01 | Medium | **OPEN** | payment_service.py:739–750 moves `document.tax_point_date` back to the payment date on allocation; the ONLY signal is `_warn_tax_point_crosses_filed_return`'s `logging.warning` (:1435–1470). No response field, no audit row, no UI surface. Confirmed. |
| F-02 | Medium | **OPEN** | document_service.py:448 `discount_amount = (gross × pct / 100).quantize(Decimal("0.0001"))` and :451 `amount = (gross − discount).quantize(Decimal("0.01"))` are BARE `.quantize()` — the ambient context default is `ROUND_HALF_EVEN` (zero `getcontext/setcontext` tree-wide). `calculate_line_gst` (calculation_service.py:64) and `money()` are explicit `ROUND_HALF_UP`. The divergence is real at the exact-half/even-kept boundary. Confirmed (the audit's executed probe `3 × 33.335` → 100.00 vs 100.01 re-derives). |
| F-03 | Medium | **OPEN** | `_validate_gst_registration` (:760–800) checks ONLY the supplier's registration window; `approve_document` (:983+) has NO customer name/address completeness gate for full tax invoices > S$1,000 (IRAS "Invoicing Customers": full tax invoice must carry customer name AND address; simplified only ≤ S$1,000). `Contact.name` is model-required but `address_line_1` is `blank=True`. Confirmed. |
| F-04 | Medium | **OPEN** | `_hard_delete` (pdpa_service.py:439–516) checks document allocations + the retention floor but NOT `Payment.objects.filter(contact=contact)`; `Payment.contact` is `on_delete=RESTRICT` (models/payment.py:35) and `RestrictedError` is handled NOWHERE in `apps/`+`common/` (grep: zero hits) → an unallocated deposit on the contact becomes an HTTP 500, not the designed 409. Secondary: the inline comment "journal entries SET_NULL" is inaccurate (schema L985 `source_id UUID` — a plain UUID, no FK). Confirmed. |
| F-05 | Medium | **OPEN (architectural)** | common/middleware/tenant_context.py wraps the whole request (`with transaction.atomic(): response = self.get_response(request)`). Correct for `SET LOCAL` RLS doctrine; holds the pooled connection across PDF/email/AP I/O. Multi-sprint; registered forward. |
| F-06 | Low | **OPEN** | database_schema.sql:3584–3615 — the 8% (2023) and 7% (≤2022) historical bands exist ONLY for `SR` and `TX`; the other positive-rate codes seed 9% from 2024-01-01 only. Confirmed. Needs a schema v1.2.27 rung (§13 ladder) — NOT this sprint. |
| F-07 | Low | **OPEN (subsumed by F-02)** | gst-engine.ts:100–121 computes a 4-dp `line_subtotal` then 4-dp GST (`toDecimalPlaces(4, ROUND_HALF_UP)`); the server persists 2-dp `line_amount` + 2-dp GST. The preview ≠ the persisted invoice at 3rd-4th decimals. Confirmed. |
| F-08 | Low | **OPEN** | `.github/workflows/ci.yml` has no `permissions:` block (grep: zero) and pins actions to mutable tags. Registered forward (CI surface; one-cell fix + SHA pins need the upstream SHAs). |
| F-09 | Low | **OPEN (demo image)** | docker/Dockerfile L44 default `DB_PASSWORD`, L420 local trust, L536 ALLOWED_HOSTS, entrypoint SQL interpolation. The demo-image hardening is registered forward; the BACKEND compose stack (this repo's `apps/backend/docker-compose.yml` — a different artefact) already carries the P122 `:?`-required posture. |
| F-10 | Low | **OPEN — this sprint** | common/decimal_utils.py: `money()`'s signature is `str | int | float | Decimal` while its body raises `TypeError` for float (display_money identical). Dropping `float` from the annotation lets mypy catch float callers. Confirmed. |
| F-11 | Low | **OPEN — this sprint** | `apps/web/e2e/pdpa.spec.ts:1:16` — `'expect' is defined but never used` — the tree's ONLY eslint warning, reproduced in this session's baseline; contradicts the PAD Lint Register row. Removing the unused import makes the documented claim true again. Confirmed. |
| I-01 | Info | **OPEN (partial this sprint)** | README.md:112 Backend row says **2069** while `scripts/status_manifest.json` + README:1225 say **2092** (the cell the corpus gate does not pin). The row is re-bumped as part of this sprint's corpus batch. The other I-01 rows (F7/F8 prose, the Zero-JWT rows, PAD table contradictions, the ~100 root markdown sprawl) are registered forward. |
| I-02 | Info | Disclosed register | The honest limitations register (PII encryption SEC-005, no MFA = audit 2's H-02, PINT-SG subset, input-tax true-up, Boxes 18–21 scoping). Unchanged by this sprint. |
| I-03 | Info | **OPEN** | 30-day tax-invoice issuance + cash-disclosure display unverified. Registered forward. |
| I-04 | Info | Decision item | AGPL-3.0 network-copyleft intent — the repo's deliberate choice (LICENSE + pyproject + README agree). No action this sprint. |
| I-05 | Info | **OPEN (house decision: keep)** | The root `requirements.txt` is a comment-only stub that self-documents WHY it exists (P9/S-4) and points at `pyproject.toml`. The house decision stands: it is a routing signpost, not drift — keep, note in the plan. |

### Audit 2 (`Independent_Code_Review_Audit_Report_2026-12-08_2.md`)

| ID | Sev | Status at P127 | This session's re-validation |
|---|---|---|---|
| H-01 | High | **OPEN (code half feasible; live half not)** | xml_generator_service.py:48 + xml_mapping_service.py:69 both pin `PROFILE_ID = "urn:peppol:bis:billing"` while fixtures feed `urn:peppol:pint:billing-1@sg-1`. The code-level reconcile (ONE shared constant + the generator honouring it + an XML-element equality gate) is a clean single-sprint leg — but the audit's release gate also demands a live sandbox `DELIVERED` receipt, which this sandbox cannot produce. Registered forward as P129's primary candidate with the live receipt explicitly deferred to a daemon/network-equipped host. |
| H-02 | High | **OPEN (long-term register)** | Zero non-test `mfa|totp|webauthn|passkey` hits tree-wide (re-grepped this session). The explicitly long-term register (1–2 sprints of work + security-review surface). |
| H-03 | High | **OPEN (residual, disclosed)** | The P120/P124/P125 arc closed count + surface + REVIEWED gate + SGD backfill; the FX residual is deliberately governed (audit 2's own §4: "DISCLOSED"). The export-consumer propagation + recompute-time hard warning legs are registered forward. |
| M-01 | Medium | OPEN (ladder) | 14/61 DB audit triggers; the ladder continuation (documents → journals → payments → banking) each need RED-first direct-SQL tests + schema rungs. Registered forward. |
| M-02 | Medium | OPEN | The emit classification table + default-critical posture. Registered forward. |
| M-03 | Medium | OPEN | The period-lock override GUC has no dedicated audit/alert seam (the application never sets the GUC — P121's own posture). Registered forward. |
| M-04 | Medium | OPEN | The rate-limit key derives from the proxy chain; no boot fail-closed on missing TRUSTED_PROXIES. Registered forward. |
| M-05 | Medium | OPEN (dev-only) | The host-split cookie quirk (the P127 live lesson — `127.0.0.1:3000` page vs `localhost:8000` API drops the SameSite=Lax cookie). Production single-origin unaffected. The dev-host alignment is registered forward. |
| M-06 | Medium | OPEN | The AP-secret rotation runbook. Registered forward. |
| M-07 | Medium | OPEN | The CSV companion disclosure (P127's deliberate byte-stability choice). Registered forward. |
| L-01/L-02/L-03 | Low | OPEN | AGPL intent (house decision, see I-04) · `.env.example` sprawl (the sweep gate holds) · the corpus ceremony (the P84 gate holds — this sprint's README-row fix narrows its blind spot). |

## 1. The design (the legs, TDD RED-first)

**A. The backend rounding legs (F-02).** The three bare `.quantize()`
sites in `DocumentService.add_line` become explicitly
`ROUND_HALF_UP`, through the house helper (a two-quantize call keeps
the existing arithmetic order — discount 4dp, then the line amount
2dp, then the total — byte-identical at every non-boundary input):

- `discount_amount = (gross_amount * discount_pct / Decimal("100")).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)`
- `amount = (gross_amount - discount_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`
- `total_amount = (line_amount + gst_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`

The server becomes the single-rounding-mode system it already
claimed to be (money(), rate(), display_money(), calculate_line_gst,
the P109 apportionment and the P125 backfill are all HALF_UP — the
P16/L1 comment in payment_service.py already names this class of bug).

**B. The client alignment leg (F-07).** `calculateLineGST` in
`apps/web/src/lib/gst-engine.ts` mirrors the server's EXACT arithmetic
order instead of the 4-dp preview: `gross = qty × price` →
`discount_amount = gross × pct / 100` at 4dp HALF_UP →
`line_subtotal = gross − discount_amount` at **2dp HALF_UP** →
`gst_amount = line_subtotal × rate` at **2dp HALF_UP** →
`line_total = line_subtotal + gst_amount` (exact). The returned string
fields keep their shapes (`toFixed(4)` — the values are now the
server's 2-dp figures), the `display_*` fields become trivial
roundings of the same numbers, and `calculateInvoiceTotals` sums
server-aligned 2-dp values — the preview the user approves IS the
persisted tax invoice, to the cent, at every boundary.

**C. The shared boundary table (the regression evidence).** ONE
table of boundary rows, executed by BOTH suites (the audit's own
"table-driven test over the boundary values shared by the backend and
vitest suites"): the discriminating rows (3 × 33.335 = 100.005 →
line 100.01 not 100.00; 1 × 100.005 → 100.01) and the exactness rows
(33.335 → 33.34 — odd-kept rounds up in BOTH modes; 3 × 33.335 with
10% discount → discount 10.0005, line 90.00, GST 8.10, total 98.10 —
the P5-era pin, unchanged under the explicit mode). Backend RED:
`tests/invariants/test_half_up_line_rounding_p128.py`; web RED: the
boundary describe-block in the engine's existing test file.

**D. The type-hint leg (F-10).** `money()` and `display_money()`
drop `float` from their annotations — the body already rejects floats;
the annotation now agrees, and mypy can catch float callers. No
runtime change (the TypeError was already raised); the mypy ratchet
re-run gates it.

**E. The lint leg (F-11).** `e2e/pdpa.spec.ts` drops the unused
`expect` import — the tree's eslint warning count returns to the
documented 0/0 and the PAD Lint Register row becomes true again.

**F. The docs + corpus batch.** CHANGELOG P128 entry; the manifest
bump (backend 2092 → 2092+N, web 924 → 924+M, badge recompute) + the
six corpus surfaces; the README Backend row's stale **2069** cell
(audit 1's I-01 — the cell the corpus gate does not pin) re-bumped to
the live count with the P128 note; the AGENTS/CLAUDE heads (CLAUDE
2.125.0); DEPLOYMENT's revision preamble + expected-count; the API
guide's line-calculation semantics (the HALF_UP statement); both
posters' counts; the sandbox skill's §8 numbers; the worklog + the
session_270 log + this plan's own file.

## 2. The work items (TDD, RED-first)

- **A1 —** the RED backend suite
  (`tests/invariants/test_half_up_line_rounding_p128.py`): the
  boundary table through `DocumentService.add_line` (the two
  discriminating rows FAIL under HALF_EVEN — the RED proof), the
  explicit-mode pin (the discount 4-dp HALF_UP boundary), and the
  client-server contract pin (the persisted line equals the
  documented preview values).
- **A2 —** the GREEN: the three explicit `ROUND_HALF_UP` quantize
  sites (§1.A).
- **B1 —** the RED web tests (the boundary describe-block in
  `src/lib/__tests__/gst-engine.test.ts`): the same table through
  `calculateLineGST` — line_subtotal/gst/total at the 2-dp
  server-aligned values; the old "rounds correctly to 4 decimal
  places internally" test updated to the new contract (the 33.33 row:
  GST now 3.00 exactly, not 2.9997 displayed as 3.00).
- **B2 —** the GREEN: the engine's arithmetic reorder (§1.B) + the
  `LineGSTResult` field-comment truth-up.
- **C —** the F-10 annotation edit + the mypy ratchet re-run.
- **D —** the F-11 import removal + the eslint re-run (0/0).
- **E —** the docs batch (§1.F) + the corpus surfaces (manifest
  bumped FIRST) + the verification matrix.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2092+N**) · vitest (**924+M**) · tsc 0 · eslint
**0 errors / 0 warnings** (the F-11 closure) · ruff 0 tree-wide ·
mypy ratchet ≤823 (re-measured post-F-10 — the count may move, the
ceiling may not) · **e2e:full 81/81 ×2** (the invoice-form specs'
displayed values are 2-dp roundings — unchanged at every
non-boundary input; the suite is the regression net for anything the
boundary table misses) · rls_smoke 13/13 · the corpus gate (manifest
bumped FIRST — README badge/suites, CLAUDE/PAD rows, the sandbox
skill §8) · the Docker static gates 14/14 · the doc-truth gates
27/27 · the env sweep (no new variables — zero drift unchanged) ·
the mobile-nav probe (the EIGHTY-THIRD verdict) · the screenshots
(the session-270 standing set) · NO schema change (the app-level
fix — the schema stays v1.2.26; the F-06 historical-bands rung stays
a future v1.2.27 candidate).

## 4. Registered forward (deliberately not executed — the prioritized register)

Severity-first, single-sprint-sized next:

1. **Audit 2's H-01 code half + audit 1's F-03** (the two strongest
   remaining single-sprint legs): the Peppol identity reconcile (ONE
   shared ProfileID constant + the generator honouring it + the
   XML-element equality gate; the live sandbox `DELIVERED` receipt
   explicitly needs a daemon-equipped host) · the full tax-invoice
   completeness gate (customer name + address > S$1,000 at
   approval, typed 400, threshold-boundary tests).
2. **Audit 1's F-04** (the PDPA hard-erase payments pre-check + the
   typed 409 + the stale-comment fix + the unallocated-deposit test).
3. **Audit 1's F-01** (the tax-point filed-period typed warning:
   response field + audit row + the payment-UI surface).
4. **Audit 1's F-06** (the historical rate bands for every
   positive-rate system code — schema v1.2.27 §13 rung + the parity
   test).
5. **Audit 2's M-04** (the rate-limit proxy fail-closed boot check)
   · **M-03** (the period-lock override audit/alert seam) · **M-01's
   ladder** (the next four tables) · **M-06** (the AP-secret rotation
   runbook) · **M-07** (the CSV companion disclosure) · **M-02** (the
   emit classification table).
6. **Audit 1's F-05** (the request-transaction I/O deferral —
   architectural, `transaction.on_commit`/Celery seams + the
   statement/idle timeouts) · **F-08** (CI `permissions` + SHA pins)
   · **F-09** (the demo-image hardening) · **I-01's remainder** (the
   F7/F8 prose rows, the Zero-JWT rows, the PAD table
   reconciliation) · **I-03** · the dev host-split cookie alignment
   (audit 2's M-05) · the stamp-before-status reorder (the §11e
   full-freeze enabler) · the M-06/L-06 doc archival.
7. **The long-term register** (unchanged): audit 2's **H-02** MFA/
   TOTP/WebAuthn + step-up + breach-corpus screening · **H-03's**
   export-consumer propagation legs · the live Docker build proof ·
   the live InvoiceNow AP round-trip · IRAS API filing.
