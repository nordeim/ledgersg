# LedgerSG P261 — Session 528 Completion Report (2026-12-19)

**Status: COMPLETE — the full certification green.** backend pytest **4487/4487** (the first run's single reminder-outbox flake passes 12/12 in isolation and in the full re-run) · vitest **1343/1343 (165 files)** · e2e **86/86** (the re-run; the first run's 13 failures were the stale-web-server death mid-run, not code) · tsc/eslint **0** · the tests mypy ratchet **3432** · the product ratchet **0/0** · ruff clean (the bare + lint-scripts gates) · badge **5916** · schema HOLDS v1.2.87 · census HOLDS 48/157. Committed & pushed to `main`.

## The wave (the P260 plan's REGISTERED forward item closed, per [docs/REMEDIATION_PLAN_2026-12-19_P261.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P261.md))

The upstream pull was the owner's push of the session-526 log (docs-only). The P260 lesson — the P259 survey's short-lookahead classifier mis-called three real insertions as prose — demanded the same honest re-verification of the *immune* claims before the register closed:

1. **The signature-slice family ADMITS live**: the `journal.prevent_mutation` slice (3,325 chars), the `gst.compute_f5_return` slice (26,807 chars), and the p249 `append_event` companion (10,722 chars) — zero column-0 foreign headers inside their self-`$$;` fences.
2. **The inline family extracts no span**: p229, p231, p232, p233, p235, p236, p239, p253 extract no schema text at all (p229/p231 define a `SCHEMA` path they never use; p253 reads the schema only as checksum-bytes for its seed stamp).

The claims were honest — so the wave is their promotion to a **machine-checked oracle** (3 rows, `tests/security/test_class_map_closure_p261.py`): the live admissions, the inline no-extraction invariant (the source-scan row naming the sanctioned p253 exception), and the sabotage row — a synthetic signature-slice carrying a column-0 foreign rung header REFUSES (the immune class is guarded by detection, not trusted by construction). **No code remediation this wave; the class map is now closed:** marker-pair (guarded + admitted) · signature-slice (immune + oracle-pinned) · inline (no-extraction + oracle-pinned).

## The standing register after

- **REGISTERED**: the NEXT z-mirror refresh (standing — Docker unavailable in the authoring sandbox).
- **IGNORED**: the dev/demo-posture family per the owner's standing instruction (the z_sandbox dev environment unchanged).
