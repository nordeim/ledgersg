# LedgerSG P262 — Session 530 Completion Report (2026-12-19)

**Status: COMPLETE — the full certification green.** backend pytest **4489/4489** (run 1's two failures were the session's own edit fallout — the +4 mypy annotations and the z-summary pointer — both fixed before the re-run; the honest count is 4489: the wave added 2 new rows + 1 updated-in-place row) · vitest **1343/1343 (165 files)** · e2e **86/86** · tsc/eslint **0** · the tests mypy ratchet **3432** · the product ratchet **0/0** · ruff clean (the bare + lint-scripts gates) · badge **5918** · schema HOLDS v1.2.87 · census HOLDS 48/157. Committed & pushed to `main`.

## The wave (the session-528 certification's own disclosed flake, root-caused at source, per [docs/REMEDIATION_PLAN_2026-12-19_P262.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P262.md))

The upstream pull was the owner's push of the session-528 log (docs-only). The wave is the reminder-outbox full-suite flake's mechanism, read at source:

1. **The bug:** the sweep iterated orgs in `core.list_organisation_ids(FALSE)`'s order — a `SETOF uuid` SQL function with **no ORDER BY** (heap-scan order, non-deterministic in a `--reuse-db` full-suite DB with hundreds of org rows) — and on a delivery failure the per-claim `except` block **re-raised**, killing the whole sweep mid-loop. When the scan order put org B before org A, org B's simulated SMTP failure aborted the sweep before org A was ever swept — org A's `sent_at` evidence never landed, and the P186 module's "the per-org isolation the audit asked for" was only ever order-luck. The P186 plan's decision (3) intended the sweep to keep iterating orgs with the failure counted; the shipped `raise` delivered abort-without-completion.
2. **The fix (TDD, RED 3/11 → GREEN 14/14 — 2 new rows + the 1 updated row):** the raise dropped — the failure is counted + logged (the exception stack rides the beat log), the failed claim stays unstamped (the 15-minute lease recovers it on the next run), the sweep continues to the next org; the `_list_org_ids` seam (the named helper over the cursor call) lets the order-independence rows force the adversarial B-before-A order.
3. **The 3 rows:** the B-before-A determinism row (org A stamped even when B is swept first) · the every-org-failing no-raise row (the sweep cannot die mid-loop, ever — `failed == n`, zero exceptions) · the updated partial-failure row (its `pytest.raises(RuntimeError)` harness was asserting the bug's own shape; it now asserts the completed-sweep contract: no raise, `failed >= 1`, A stamped, B unstamped).

The sweep-family regression: 50/50 (the P186 + P176 + P179 + P177 + P197 modules). The task-seam docstring aligned (the counts are the surface, never a mid-loop raise).

**The environment lesson earned twice:** this session's own e2e first run hit the same stale-web-server attach class (port 3000 held by a recycled PID, zero checks executed, exit 1) — killed the stale PID, clean restart, the re-run green. The lesson is pinned in the sandbox skill's P262 rebuild lessons.

## The standing register after

- **REGISTERED**: the NEXT z-mirror refresh (standing — Docker unavailable in the authoring sandbox).
- **IGNORED**: the dev/demo-posture family per the owner's standing instruction (the z_sandbox dev environment unchanged).
