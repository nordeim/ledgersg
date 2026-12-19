Session 528 — the P261 wave (the class-map closure: the
immunity oracle).

The upstream pull (`f193361b`) was the owner's push of the
session-526 log — docs only, no new audits, no code changes. The
wave is the **P260 plan's REGISTERED forward item**: the
signature-slice + inline families' "immune by construction" claims,
promoted from a documented assertion to a machine-checked oracle.

**The live re-verification (before planning):** the signature-slice
family ADMITS live — the `journal.prevent_mutation` slice (3,325
chars), the `gst.compute_f5_return` slice (26,807 chars), and the
p249 `append_event` companion (10,722 chars) all carry zero
column-0 foreign headers inside their self-`$$;` fences. The inline
family extracts no span — p229, p231, p232, p233, p235, p236,
p239, p253 extract no schema text at all (p229/p231 define a
`SCHEMA` path they never use; p253 reads the schema only as
checksum-bytes).

The claims were honest — so the wave is their promotion to a
**3-row oracle** (`tests/security/test_class_map_closure_p261.py`):
the live admissions, the inline no-extraction invariant, and the
sabotage row (a synthetic signature-slice carrying a column-0
foreign rung header REFUSES — the immune class is guarded by
detection, not trusted by construction). No code remediation this
wave; the class map is closed.

**The certification:** backend 4487/4487 (the first run's
reminder-outbox flake: 12/12 in isolation and in the full re-run —
the delivery-timing class) · vitest 1343/1343 · e2e 86/86 on the
re-run (the first run's 13 failures were the stale-web-server death
mid-run — the session-start attach problem; the healthy restart ran
green) · tsc/eslint 0 · both mypy ratchets at their pins · ruff
clean (bare + lint-scripts gates) · badge 5916 · schema HOLDS
v1.2.87 · census HOLDS 48/157 · the mobile-nav discipline
live-verified at 375px again · 5 screenshots PIL-verified · the
.env.example sweep zero-drift.

The corpus re-pin to P261 landed across every surface; the
completion report carries the final counts.
