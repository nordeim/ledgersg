# LedgerSG — Remediation Report P67: The Last Dead Skip (the H-08 Vacuous Deferral — the Zero-Skip Suite)

**Date executed:** 2026-12-01 (session 154) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-12-01_P67.md` · **Base:** `861bd152` (the user's session-153 log commit over the P66 pushes)
**Sandbox path:** a FULL-SURVIVAL recycle — the lightest class ever: the repo, PG (binaries + data dir + socket), Redis, the backend venv, node_modules AND the entire daemonised stack (:8000, :8001, :3000) all SURVIVED; nothing needed re-daemonisation. The substrate was reset to canonical and every P66 baseline number reproduced exactly BEFORE any change.

---

## 1. The executed fixes (all TDD, RED-first)

### P67-M1 (the headline): the H-08 vacuous deferral — closed (the suite reaches ZERO SKIPS)

**The finding (the audit's own live probes):** the suite's `1229 passed, 1 skipped` — and every P6x report's sentence "the only remaining skip is the registered H-08 send_invoicenow deferral (the sanctioned shape)" — hid a test that was dead weight of a DISTINCT, worse class than the P66 dead skips:

- The skip's own text claimed the stub: `tests/integration/test_invoice_operations.py` — `pytest.skip("H-08 deferred: send_invoicenow returns fabricated success until wired to TransmissionService")`.
- **The premise was stale by 40+ sprints:** `DocumentService.send_invoicenow` (`apps/invoicing/services/document_service.py:1257`) has created the real `PeppolTransmissionLog` row (status `PENDING`), queued the real Celery task (`transmit_peppol_invoice_task` through `queue_task`) and returned the REAL log id (`transmission_log_id`) since P5/C-2 — which ran the same day the P0 audit registered the H-08 deferral. The production docstring itself records the history ("P5/C-2: this was a TODO stub returning fabricated uuid4s").
- **The test body was VACUOUS:** a docstring plus a sole unconditional `pytest.skip(...)` — ZERO assertions, ZERO conditionals. Even unskipped it would have tested nothing (a distinct class from the P66 dead skips, whose bodies carried real assertions). A fresh AST sweep of the whole tests tree for exactly this shape found **ONE instance in 100+ test files** — this test.
- **Proven by execution BEFORE the plan was written:** a probe test with the H-08 documented contract (queue the real task · return the real log id · the log row at PENDING), on the proven fixture shapes (a Peppol-ready approved invoice + a configured `OrganisationPeppolSettings`, the task queued under the `.delay` mock) — **PASSED** (1 passed in 0.64s).

**The fix (RED-first, the standing gate):**
- **RED:** the new standing gate `tests/security/test_no_vacuous_skips_p67.py` — an AST walk of the tests tree asserting NO test function's body may be a docstring plus a sole UNconditional `pytest.skip(...)` call. Its parametrized self-tests prove the sanctioned shapes stay tolerated (the `skipif` decorator; the p16 conditional runtime skip with assertions after the guard; a runtime skip in a body that also pins contract) and the dead shape gets flagged. **RED on the base tree: the walk found `test_invoice_operations.py:231 test_invoicenow_queuing` → FAILED for exactly the right reason** (one flag-shape self-test needed its example corrected to the true H-08 shape — the import at module level, the function body being the docstring + the skip call alone — and then the module's only red was the walk itself).
- **GREEN:** the H-08 test body WRITTEN to its documented contract — the real Celery task queued (`mock_delay.called`), the response's `transmission_log_id` belongs to a real `PeppolTransmissionLog` row (`document_id` + `org_id` + `status == "PENDING"`), and the response `"status" == "QUEUED"` — with the provenance note in the docstring (the deferral's premise closed by P5/C-2 the day it was registered; the standing gate pins the class). The gate passes 6/6 with zero findings.
- **The suite: 1229P/1S → 1236P/0S — the ZERO-SKIP suite** (1229 + 1 the H-08 test now executing + 6 the gate's own tests: the walk + 4 parametrized tolerance cases + the flag self-test), **two consecutive full-suite runs**.

### P67-M2: the audit-log read-side review — concluded with live evidence (the register's suggested next)

The P66 report's suggested next: "the read-side shape of the audit-log SELECT policy … a candidate for the next SECURITY DEFINER-style review". The review, executed with live probes:

- **The shape (live schema read):** `rls_select_event_log ON audit.event_log FOR SELECT USING (org_id = core.current_org_id() OR (org_id IS NULL AND core.current_org_id() IS NULL))` — the read gate is the tenant-context GUC, the same form every tenant table's SELECT policy carries.
- **The live probe (rolled back, as `ledgersg_app`):** with a self-set context (`set_config('app.current_org_id', <the canonical Ledger Demo org>, false)`), the role sees that org's **audit rows (1,333)**, **invoicing documents (27)** and **journal entries (18)** — the read-side ground truth is caller-controllable for audit.event_log AND every tenant table alike (the same GUC trick). Without the context, the same queries return 0 rows (RLS holds; the org list's NULL-context visibility is the intentional §17 bootstrap-aware shape for pre-context routes).
- **The verdict (reasoned, evidence-backed):** the read side CANNOT be closed at the policy layer alone — any SELECT policy scoping on a GUC is settable by the role itself, and binding reads to a membership subquery still relies on the GUC-settable user id (the same hole). The only DB-layer closure is per-table SECURITY DEFINER read functions with membership checks — a migration-weight architecture change whose sole current consumer would be raw SQL as the app role (**no API endpoint reads audit.event_log — re-verified this session**: only the auth emission writes, no view reads). The write side stays fully closed (P64/P65 — the org derived from whitelisted subjects, the INSERT policy dropped). **Registered as the reviewed architectural limit with the live numbers, not actioned.**

### P67-M3: the corpus truth pass + the docs batch

DEPLOYMENT.md: §7's expected count **1229P/1S → 1236P/0S** with the zero-skip genealogy; §16's revision history records the P67 walk. The API guide's P67 addendum (no API-surface change; the send-invoicenow contract the guide documents now pinned by an executing test — re-validated live by the probe). The `.env.example` zero-drift sweep re-executed live (the backend template's 18-key set exactly covering the settings reads; the web's live variables unchanged) + the P67 entry. The corpus: README (the badge **2075 = 1236 + 786 + 53**, recomputed truthfully end-to-end; the Backend row 1229 → 1236 + the P67 note; the Overall row P0–P66 → P0–P67 — the zero-skip suite; the P67 milestone section), CLAUDE.md 2.64.0 → 2.65.0 + the status prepend, AGENTS.md's status header (the P67 story prepended; the P65/P66 stories preserved), `ledgersg_SKILL.md` 2.48.0 → 2.49.0 + project_state, PAD 3.53.0 → 3.54.0 + the P67 note.

## 2. The P67 gate (measured on the remediated tree, every number executed)

pytest **1236P/0F/0S** (two consecutive runs — the zero-skip suite) · the p62 probe **5/5** · the p63 probe **4/4** · the no-dead-skips gate (P66, in-suite) · the **no-vacuous-skips gate (NEW, in-suite, 6/6)** · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** · ruff production 0 · ruff tests E501 0 · vitest **786/786 (94 files)** + `test:coverage` exit 0 at the P65 per-glob ratchet · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15P/38S** with both backends stopped (then re-daemonised) · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** (the standing concern: working as expected, NO TailwindCSS v4 bug — the FOURTH consecutive sprint of live proof) · `make substrate-reset` **RESET OK (canonical 12/0/1417.00)** · 8 screenshots (488–495) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (the P67 entry logged) · the p46 marker-reuse probe re-PASS.

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/488-495_*_session154.png`): the standing set — the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted at 1,417.00, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-DOM before capture and the pixel content verified (1280×800 / 375×667, non-blank, unique md5 per file).

## 4. What P67 deliberately did not do (the carry-forward)

- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the migration-weight product decisions, registered and carried again.
- The read-side architectural limit (P67-M2) — documented with evidence, not actioned (no consumer exists for a closure; the per-table SECURITY DEFINER read-function redesign is migration-weight).
- The inherent app-witness residual (the P65 honest limit) — unchanged, now recorded alongside the read-side evidence.
- The backend's outdated-package register (Django 6.0.10 → 6.1.3 etc.) — deliberately conservative for a financial codebase; npm audit 0 (re-run this session).
- The standing P21–P66 carry-forward register otherwise unchanged.

## 5. Confidence labels

- The H-08 finding and every claim about the implemented feature: **proven by execution** (the probe PASSED before the plan was written; the suite's only skip located; the AST sweep found exactly one vacuous shape).
- The remediation: **proven by execution** (the gate RED 1-finding → GREEN 6/6; the suite 1236P/0S twice; the test executing in the suite).
- The read-side evidence: **proven by execution** (the rolled-back probe measured 1,333/27/18 rows under a self-set context and 0 without it).
- The verdict that no API endpoint reads audit.event_log: **reasoned with direct evidence** (the views grep: only emission writes; no read surface).
- The corpus counts: **proven by execution** (the suite/vitest/e2e numbers re-measured this session; the badge arithmetic recomputed: 1236 + 786 + 53 = 2075).
