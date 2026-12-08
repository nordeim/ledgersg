# Session 275 / P132 — the AP-secret rotation runbook + the CSV companion disclosure + the emit classification table + the audit-coverage core/gst rung

Continuing the standing sprint — **session 275 / P132**, executing the
P131 forward register's first item whole (audit 2's M-06 + M-07 +
M-02 + M-01's second ladder rung — the M-01 leg rides the ONE schema
rung **v1.2.28**; TDD RED-first). The workspace survived the recycle
(the servers were already up; the health endpoint green against the
intact canonical substrate); all baselines were reproduced before any
change (pytest 2192 · vitest 932 · tsc 0 · eslint 0/0 · ruff 0 ·
mypy 682≤823 · env sweep zero drift · mobile-nav 17/17 — the 89th
verdict).

**M-06 (audit 2, Medium)** — the AP-secret rotation: RED first (11
failures — the dual-read window, the boot gate, the env key, the
runbook, the base knob all absent). The GREEN: the DUAL-READ window
(`AP_ENCRYPTION_KEY_PREVIOUS`, decrypt-only — a token sealed under
the OLD key keeps transmitting while rows re-seal under the new
primary; seal always uses the primary; both-stale raises the typed
`ap_credential_undecryptable`) + the `ledgersg.E097` production boot
gate (the E095/E096 system-check convention: an invalid key,
sealed-rows-but-no-key, or a rotation-drift row each fail the boot —
the census probes every sealed row with the key pair) + the
DEPLOYMENT §12.6 rotation runbook (key generation, the per-env
separation rule, the four-step dual-read procedure, the failure
modes) + the env-template key. +14 tests.

**M-07 (audit 2, Medium)** — the CSV companion disclosure: RED first
(2 failures). The GREEN: the audit-log CSV export carries the
companion response header `X-LedgerSG-Changed-Fields-From` (the
host's changed_fields cutoff; absent = full coverage) — the
machine-readable companion a strict CSV consumer reads with `curl
-D`; the CSV BODY stays byte-identical (the digest-identity gate
pins it across the cutoff). The API guide 3.66.0 documents the
envelope-query convention. +4 tests.

**M-02 (audit 2, Medium)** — the emit classification: RED first (7
failures — the four flips + the doc table). The GREEN: the four
critical flips (the PDPA consent/erasure, breach-log, and
email-invitation emissions ride `critical=True` — the §0
re-validation found the grant/withdraw/erase emits OUTSIDE their
atomic blocks, so the flip carried the restructure INTO the blocks;
the helpers' swallows are gone) + DEPLOYMENT §12.7, the published
18-site classification table (the classes, the default rule for NEW
emissions, the log-keyed alerting convention on the `"audit emission
failed"` marker — the tree carries no metrics seam; the documented
log pattern is the honest implementation). +11 tests.

**M-01's second ladder rung (audit 2, Medium)** — the six core/gst
audit triggers (app_user, exchange_rate, document_sequence,
organisation_setting, threshold_snapshot,
organisation_peppol_settings — the P126/P131 DROP+CREATE pattern):
the DB audit coverage **18 → 24 tables**; core.currency EXCLUDED by
design (the CHAR(3) PK vs the entity_id UUID NOT NULL invariant —
registered forward). Two shared-writer extensions ride the same rung:
the org-less fallback is now NAME-GUARDED (only core.organisation
anchors its own id; app_user anchors NULL — the honest pre-org
shape) and the app_user payload is REDACTED (to_jsonb -
'password': the change FACT rides changed_fields, the hash never
lands in the immutable trail — the P97 envelope doctrine). **THE
LIVE CATCH:** the rung's first application dropped the function's
search_path proconfig pin — the CREATE OR REPLACE text lives in
§11a but the ALTER pin lives at §17g, outside the rung extraction;
the rls_conformance gate caught it, both DBs re-pinned, the rung now
carries the ALTER inline (a new §9 row in the sandbox skill).
+14 tests.

**The Docker-stack review round:** the four deployment files
re-reviewed against the P93–P131 posture — INTACT (58/58 static
gates; the 35/117 counts hold; the p110 schema-header pin moved to
v1.2.28 in-step).

**The verification matrix (all green):** backend **2235 ×2** (2192 +
43) · vitest **932/932** (the web tree untouched) · tsc 0 · eslint
0/0 · ruff 0 · mypy ratchet **682≤823 — ZERO growth** (two mypy-type
fixes in the boot gate; the mangled pre-existing `# type: ignoreisc]`
decorator comment was NOT copied — a fresh copy breaks mypy's
type-comment parser) · e2e:full **81/81 ×2** (the runs re-learned
the §9 inode trap live: `rm` on a live daemon log kills the
email-token specs — TRUNCATE, never rm) · rls_smoke **13/13** ·
corpus gate green (badge **3248**) · the Docker static gates 58/58 ·
the doc-truth gates green · env sweep zero drift (the ONE new key:
`AP_ENCRYPTION_KEY_PREVIOUS`) · mobile-nav **17/17 — the NINETIETH
consecutive verdict: NO TailwindCSS v4 bug** · schema **v1.2.28**
(the header + the changelog + the §13 ladder rung; 35 domain objects
/ 117 policies UNCHANGED).

**The docs batch:** the P132 plan · CHANGELOG · the manifest + the
corpus surfaces · the AGENTS/CLAUDE heads (CLAUDE 2.129.0) ·
DEPLOYMENT (the P132 revision preamble + the §13 ladder rung
v1.2.27 → v1.2.28 + **§12.6 the AP-secret rotation runbook** +
**§12.7 the emit classification**) · the API guide 3.66.0 (the
companion-header convention — no endpoint change) · both posters
(2235/932/3248, 121 remediation sprints) · the sandbox skill (§8
numbers + the new §9 row) · the worklog + this session_275 log.

**The forward register (P133 candidates):** audit 2's **M-01's
remaining rungs** (the transient security artifacts +
core.currency's PK-shape design call) · audit 1's **F-01 option (2)**
— the stronger blocking semantics · **F-05** (the request-transaction
I/O deferral) · **F-08** (CI permissions + SHA pins) · **F-09** (the
demo-image hardening) · the **M-03 surface rider** (the GST-UI
override panel) · the dev host-split cookie alignment · the M-02
rider (a true metrics seam) · the **H-01 live half** (the sandbox
DELIVERED receipt — needs a daemon/network-equipped host) · the
**H-02 MFA register** · the live Docker build proof · IRAS API
filing.
