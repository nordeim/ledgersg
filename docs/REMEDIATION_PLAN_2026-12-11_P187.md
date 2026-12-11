# REMEDIATION PLAN — P187 (2026-12-11, session 384)

## M-06 completed — the ambient-rounding completion (audit 2's M-06, the standing register's head: "Document preview summaries inherit ambient Decimal rounding … Summary `quantize(Decimal("0.01"))` calls omit the rounding mode after accepting 4dp line amounts. Under normal ROUND_HALF_EVEN, `1.005` summarizes to `1.00`; the project's HALF_UP convention gives `1.01`." + the mandated re-validation batch (the audit pair's landed P179–P186 state, the mobile-nav verdict, the vitest/playwright config review, the owner's `853b87b4` session-log update against the static gates) — DATA-ONLY + PRESENTATION-ONLY (NO schema rung, NO API contract change, the guide stays 3.98.0; every value that moves was already 2dp-storage or already-2dp display — the boundary the audit named is closed, the arithmetic beneath the storage never changes)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → the audit pair's standing register → the mobile-nav verdict → the vitest/playwright config review → the remediation plan saved under docs/ with the P183–P186 naming convention → TDD execution → the session screenshots → .env.example → the DEPLOYMENT/API-guide/poster/SKILL/docs batch → the backend Docker + docker/ z-sandbox families re-verified → the corpus bump → worklog → commit + push through the SSH wrapper, main only). The workspace pulled to `853b87b4` (the owner's session-log update carrying `docs/session_384.md` — the raw capture of the owner's own P186 session over the pushed `f98e720d`). The environment survived the recycle whole AGAIN — the 4th consecutive full-survival cycle (PG 17 :5432 both DBs at the v1.2.51 rung, Redis PONG, backend :8000, web :3000, the venv, node_modules, the substrate — the §8a probe alone sufficed) |
| Base | `853b87b4` (HEAD at pull; the session-384 handover log commit over the pushed P186 state) |
| Doctrine | The P10/M-13 honest-ratchet doctrine and the P65/CFG-M1 floor(measured) convention. The P179 Leg M precedent (M-06's named core — the calculation_service summary quantizes gained the explicit HALF_UP). The house `money()` HALF_UP convention (common/decimal_utils.py — the statutory basis). The audit's own fix text: "Specify rounding explicitly and define whether public line nets are 4dp internal values or 2dp statutory bases. Add raw 4dp exact-half fixtures under default and altered Decimal contexts." |
| Standing gate at base | The full matrix green at base (re-verified by execution: static families 249 rows, the Docker family 78 rows, mobile-nav verdict #161 **17/17** — no TailwindCSS v4 bug, the full pytest **3130/3130 ×2** after the `.pytest_cache` root-artifact repair [the cycle's own live find — see §0]) |
| The decision (the open questions this cycle answers) | **(1) THE FIX IS `rounding=ROUND_HALF_UP` AT EVERY UNGUARDED PRODUCTION `quantize` SITE — the 2dp presentation/summary quantizes AND the decimal_utils helpers alike** (the P179 core was the summary block; the residual 60 production sites are the same defect class at every money surface). The alternative — a process-wide `decimal.getcontext().rounding = HALF_UP` at settings-import — is REJECTED: it mutates global interpreter state that every thread inherits invisibly, and the audit's own doctrine (every seam names its mode) is defeated rather than served by a hidden global. **(2) THE PUBLIC CONTRACT ANSWER: public line nets ARE 2dp statutory bases at every read surface** (the serializers' presentation quantizes ARE the boundary; the P146/F-14 "the raw 4dp storage figure never leaks" doctrine already says this — this rung makes its rounding mode explicit so the boundary cannot drift under an altered context). **(3) THE AST GATE: a new invariant pins "every production `quantize(` call carries `rounding=`"** so the class cannot regress (the P159/audit-1 pattern: a drift gate on the artefact shape itself). **(4) TESTS' OWN unguarded quantizes (8 sites) are left as-is** — test fixtures may legitimately assert floor behaviour under the default context; the production class is the boundary. The alternatives are minuted in §1 |

---

## 0. The mandated review batch (this cycle's re-validation at `853b87b4`, all verified by code read or execution)

1. **The audit pair's standing state** — the actionable register waves landed: P179 (AUD-01/02/05/07 + H-01/H-04/H-05 + M-06's core [Leg M] + M-04 + L-01), P182 (H-02), P183 (H-03/AUD-06), P184 (M-01), P185 (M-02+M-03), P186 (M-05). The register's head is **M-06's residual** (the P186 plan's own forward-register line: "M-06 (the 4dp summary rounding context)").
2. **M-06 validated at source** — P179's Leg M fixed the NAMED sites (`calculation_service.py:179-183,418` — the summary + box-check block), but the audit's class-defect sentence reaches further: an AST scan counts **82 total `quantize` calls, 68 unguarded, 60 in production** — serializers (20), return_service's report/recomputation blocks (18), decimal_utils' own helpers (10: sum_money/multiply/divide/calculate_percentage/extract_gst_from_inclusive), turnover_monitor (4), gst views (3), payment_service (1), aged_service (1), invoice_line (1), tax_code_service (1), invoicing views (1). The live probe: `Decimal("1.005").quantize(Decimal("0.01"))` answers `1.00` under the ambient default — the audit's exact scenario, still open at every residual site.
3. **The cycle's own live find (the baseline's detector role)** — the full-suite pytest run tripped `test_root_artefact_census_p159` on `dir:.pytest_cache`: my own earlier erroneous ROOT-level pytest invocation (collecting `skills/` and losing pytest.ini's rootdir) created the root cache dir, which the P186 `git add -A` then tracked into the commit. Repaired in-cycle: untracked, removed, `.gitignore` gains `.pytest_cache/`, and the census re-verified green. The lesson is now the SKILL §8 note: **run pytest from `apps/backend/` only; a root-level run collects the excluded `skills/` tree and poisons the root artefact census**.
4. **The mobile navigation menu** — verdict #161 by execution on the survived stack: **17/17**, no TailwindCSS v4 bug (the report + the `nextjs16-tailwind4`/`tailwind-patterns` skills stand).
5. **The vitest + playwright configs** — reviewed at the pulled HEAD: both wired, floors unchanged (a backend-only cycle again; web 1234 / e2e 86 ride the corpus unchanged).
6. **The env survival** — the 4th consecutive full-survival cycle: the §8a probe alone sufficed (PG v1.2.51 both DBs, Redis PONG, backend :8000 login 200, web :3000 307).

**The surfaces this rung moves (the complete measured map):**

- **60 production `quantize` sites** gain `rounding=ROUND_HALF_UP` (the AST list in §0.2 — every one named by file:line in the plan's working notes).
- **NO new tables, NO policy moves, NO census changes** (the census stays 40/133/35 — DATA-ONLY + PRESENTATION-ONLY).
- **NO API contract change** — every touched serializer field was already a `str(...quantize("0.01"))` presentation surface; adding the explicit mode changes only the tie-break at the exact half (a behaviour the audit itself defines as the correct one), never the stored 4dp values.
- **The new invariant gate** — `tests/invariants/test_quantize_rounding_p187.py`: the AST scan itself, pinned ("every production `.quantize(` call carries `rounding=`"), + the boundary fixtures the audit asked for (raw 4dp exact-half under the default context AND under an altered HALF_EVEN context), + the helpers' contract rows (sum/multiply/divide/percentage/extract answer HALF_UP at the half).

## 1. The classification minute (the decision record, minuted FIRST)

- **Why per-site explicit rounding and NOT a global context flip:** the `decimal` module's context is thread-local interpreter state; a settings-import `getcontext().rounding = HALF_UP` fixes the symptom while creating three new defects: (a) an invisible global every future module inherits (the audit's "specify explicitly" doctrine inverted), (b) a behaviour fork between the deployed settings path and any other entrypoint (management commands, celery worker boots, tests) that imports differently, (c) the tie-break silently changes for any third-party library that reasoned about the default. The house already rejected this class once (the P179 fix was per-site explicit). Per-site explicit is also the only shape the AST gate can pin.
- **Why fix decimal_utils' own helpers when they mostly wrap in `localcontext` already:** the probe shows `money()`/`rate()`/`round_half_up()` are safe (their `localcontext` arms set HALF_UP before the quantize). But `sum_money`, `multiply`, `divide`, `calculate_percentage`, `extract_gst_from_inclusive` bare-quantize with NO context arm — they are the arithmetic the OTHER modules call, so the ambient leaks through them. Fixing the helpers closes the leak for every current and future caller.
- **Why the serializers' presentation sites are in-scope (the API-boundary minute):** the audit's "public API boundary defect" sentence names exactly these. `get_net_gst` (P146/F-14) says "the raw 4dp storage figure never leaks" — the presentation quantize IS the statutory boundary, and a boundary whose tie-break depends on the caller's ambient context is not a boundary. `rounding=ROUND_HALF_UP` makes it permanent. The moved values: ONLY exact-half 4dp storage figures change presentation (1.005 → "1.01" instead of "1.00") — the direction the audit itself prescribes, and the fixture rows pin it.
- **Why return_service's 18 sites are in-scope:** they are the partial-exemption report/recomputation presentation blocks (`quantize(two_dp)` on already-computed amounts) — the same display boundary as the serializers.
- **Why tests' own quantizes are NOT touched (the honest residue):** 8 test sites bare-quantize fixture values; a test asserting an exact expectation under the default context is legitimate. The gate excludes `tests/` from the production scan. If a future test intends HALF_UP it should call `round_half_up()` — noted in the gate's docstring.
- **The Box-13 whole-dollar truncation (`ROUND_DOWN`) and the F5 `_WHOLE_DOLLAR_BOXES` truncations are ALREADY explicit** — untouched (they are the deliberate truncate-toward-zero, not the HALF_UP class).

## 2. The legs (TDD — the RED evidence is the new module's rows run against the CURRENT tree)

### Leg A — the invariant gate module (RED-first)

**NEW `apps/backend/tests/invariants/test_quantize_rounding_p187.py`** — 12 rows:

1. **3 AST-gate rows:** every production `.quantize(` call under `apps/` + `common/` carries `rounding=` (the scan excludes `tests/` — the production boundary); the count is pinned (60 pre-fix — the RED row proves the scan sees the defect); the gate fails LOUD on the first regression with the file:line list.
2. **3 boundary rows (the audit's own fixtures):** a raw 4dp exact-half storage figure (1.005) presented through `get_net_gst` answers "1.01" (HALF_UP) under the DEFAULT ambient context; the same under a deliberately-polluted ROUND_HALF_EVEN context (the ambient-inheritance probe — the presentation must not follow the caller's context); the decimal_utils helpers (sum_money/multiply/divide/calculate_percentage/extract_gst_from_inclusive) each answer HALF_UP at the half under the polluted context.
3. **2 helper-contract rows:** `money()` and `rate()` keep their existing localcontext arms (the regression pin — they were already safe); `round_half_up()` unchanged.
4. **2 serializer rows:** the GSTReturn box presentation (`box8_net_gst = 1.005` storage → "1.01" read); the partial-exemption report block (return_service) presents the half up.
5. **2 doctrine rows:** the module docstring names the contract (public line nets ARE 2dp statutory bases at every read surface — the audit's second ask, answered in prose and pinned by the rows above); the truncation class (ROUND_DOWN sites) stays explicit and untouched (the scan admits it).

Expected at base: **9 RED / 3 PASS** → after Legs B+C: **12/12**. The backend corpus 3130 → **3142** (+12), the badge 4450 → **4462**.

### Leg B — the production sites (the explicit-mode completion)

- `common/decimal_utils.py` — the five helper bodies (`sum_money` 167, `multiply` 186, `divide` 211, `calculate_percentage` 232, `extract_gst_from_inclusive` 316/317) + `display` 145 + the `quantize` in `money` 72 / `rate` 108 are already guarded (their localcontext arms set HALF_UP) — verified, untouched.
- `apps/gst/serializers.py` — 20 sites (the box presentations, the F5 preview, the myTax amount map, the validation-error messages).
- `apps/gst/services/return_service.py` — 18 sites (the partial-exemption quarterly/annual report blocks).
- `apps/gst/services/turnover_monitor_service.py` — 4 sites (the statutory-cy/rolling/pct display blocks).
- `apps/gst/views.py` (3), `apps/gst/services/tax_code_service.py` (1), `apps/invoicing/views.py` (1), `apps/reporting/services/aged_service.py` (163), `apps/core/models/invoice_line.py` (61), `apps/banking/services/payment_service.py` (423).
- The edit is mechanical per site: `quantize(Decimal("0.01"))` → `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` (+ the ROUND_HALF_UP import where the module lacks it). No logic, no signature, no API change.

### Leg C — the corpus + docs batch

- The corpus bump: `scripts/bump_status_corpus_p187.py` (the p186 derivation, OLD 3130/4450 → 3142/4462) across the CURRENT-status surfaces.
- CHANGELOG 3.99.20 · DEPLOYMENT §16 (the P187 history row; §13 unchanged — no rung) · the API guide stays 3.98.0 + the P187 addendum (presentation-only, the exact-half tie-break at the read boundary) · the poster badge re-aligned by the bump script · the SKILL §8 counts + the pytest-rootdir lesson (§0.3's own find) · worklog + `docs/session_385.md` + the plan's TODO ticks + the docs-index gate.

## 3. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright configs** — re-verified aligned (zero changes; no frontend surface moves); the matrix re-run on the remediated tree.
2. **Screenshots** — the session-385 block (the capture script's own formula: 640 + (385−192)×8 = **2184–2191**).
3. **`.env.example`** — re-verified by the sweep gate (no new env surface).
4. **`docs/DEPLOYMENT.md`** — §16 row; §7's expected count re-pinned by the bump script.
5. **`API_CLI_Usage_Guide.md`** — stays 3.98.0 (presentation-only, no surface change) + the P187 addendum.
6. **`docs/ledgersg_poster.html`** — the badge re-aligned by the bump script.
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + the pytest-rootdir lesson.
8. **The Docker four files + the `docker/` z-sandbox family** — re-verified by the static gates (the census unchanged at 40/133/35 — no schema pin moves).
9. **The docs batch** — CHANGELOG 3.99.20, the census surfaces in the status docs (README/AGENTS/PAD rows), the manifest, worklog + `docs/session_385.md` + the plan's TODO ticks + the docs-index gate.

## 4. Forward register (registered, not executed)

M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule + the Box-13 entity rules) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder · the reverse-charge/overseas-vendor registration regimes (the P182 ADR's own out-of-scope note) · the hooks-tier thin siblings (use-reports 51.42%, use-policies 62.96%, use-toast 53.84%) · the generic-email-outbox dispatcher (if the reminder family grows — the P186 §1's own forward row).

## 5. The cycle's TODO list (execution order)

- [x] 0. Refresh (the pull to `853b87b4`) + the mandated doc reviews (session_384, the P186 plan, the worklog, the audit register)
- [x] 0a. Environment verified ALIVE (the 4th full-survival cycle — the probe, not the walk)
- [x] 0b. The baseline: static 249 + Docker 78 rows · mobile-nav verdict #161 17/17 · pytest **3130/3130 ×2** (after the `.pytest_cache` root-artifact repair — §0.3's own find; the dir's mid-cycle REAPPEARANCE forced the strong form: pytest.ini pins `-p no:cacheprovider`, the z-sandbox runner's own line-217 convergence) · M-06's residual measured (60 production sites, the live exact-half probe)
- [x] 1. The classification minute (§1) — this document
- [x] 2. Leg A first (TDD): the invariant module written, the RED evidence measured (4 RED / 8 PASS after the test-shape corrections: the tests/ exclusion, the real symbols, the 4dp fixture class — MONEY_PLACES is 4dp, so the half probes need 5dp inputs)
- [x] 3. Leg B: the 60 production sites across 10 files (the paren-matching patcher + the multiline-call arm + the import arms + the 12 E501 wraps + the I001 pass — ruff 0 after)
- [x] 4. The GREEN: the module 12/12; the affected suites green (gst 369 · invariants 234 · banking 33 · core 149 · integration 527)
- [x] 5. The gate proof: pytest ×2 measured (**3142 ×2**) · vitest **1234** · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav verdict #162 POST-change (17/17) · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump
- [x] 6. The deliverables batch (§3, items 1–9: the configs re-verified, the screenshots 2184–2191, .env zero-drift, DEPLOYMENT §16, the API addendum, the poster, the SKILL rootdir lesson, the corpus bump 3142/4462)
- [x] 7. worklog + session_385 log + the corpus bump (3142/4462) + the final commit + the SSH-wrapper push (main only, the key destroyed after)
