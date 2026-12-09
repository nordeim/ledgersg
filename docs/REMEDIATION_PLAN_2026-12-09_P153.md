# REMEDIATION PLAN — P153 (2026-12-09, session 316)
## M-04 — the F7 assistance view + M-06 — the breach-corpus gauge (NO schema rung: read-only proposal + a JSONB key + a health surface)

| Item | Value |
|---|---|
| Input | The P152 plan's §3 forward register (the top two lanes) + audit report 2; this session's fresh source validation below |
| Base | `8b6876a8` (the user's session-315 record; P152 landed at `70ebbe7d`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2672** · vitest **1035/1035** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (692/823) · e2e:full **86/86** · rls_smoke 13/13 · mobile-nav 17/17 (verdict #112: no TailwindCSS v4 bug) · translate PASS · the corpus gate 4/4 (manifest 2672/1035/86, badge 3793) |

---

## 0. The validation ledger (this session's source-verified status)

| ID | Sev | Status | The evidence (re-read at `8b6876a8`) |
|---|---|---|---|
| **M-04** — F7 revised figures are entirely operator-supplied | Med | **OPEN — this sprint (Leg A)** | The audit's fix: *"add an F7 assistance view (pre-fill proposed revised figures from the subledger as explicitly-labelled drafts the operator must confirm box-by-box, with the same delta-trail as M-02); keep refusal-to-invent as the default."* The seams: `request_f7` (return_service.py:881 — the F7 DRAFT with NO copied figures, the refusal-to-invent doctrine) · the M-02 declaration (`filing_declaration` at :795 — `{filer, filed_at, boxes, computed_snapshot, snapshot_sha256, overrides[{box, computed, filed, reason, filer, at}], filing_reference, amendments[]}`) · the compute (`get_f5_box_amounts` — the 21-box subledger aggregation, "the F7's compute/filing paths are the F5's own") · the web (the generic returns table renders F7 rows with View boxes / Compute / Review / File — NO proposal surface). **The design (READ-ONLY proposal + the confirm trail — NO schema rung): (1) `propose_f7_figures(org, f7_id)` — a DRAFT F7's source FILED return located (same period, return_type F5, status FILED/AMENDED) → the 21-box side-by-side `{box, name, filed, proposed, delta}` (the filed figures from the source row; the proposed from the LIVE `get_f5_box_amounts` — the subledger NOW, the honest current truth) + `draft: true` semantics; (2) `GET /gst/returns/{f7_id}/f7-proposal/` (any org member — a read); (3) the confirm trail: filing an F7 lands the additive `f7_proposal` JSONB key on the declaration ({source_return, source_filed_at, confirmed: [{box, source_filed, filed_value, delta}], at, by}) — the M-02 delta-trail shape, the refusal-to-invent UNCHANGED (the proposal is never auto-applied); (4) the web: the F7 DRAFT row gains the "Proposed figures" dialog — the side-by-side with the delta chips + the "Compute with the proposed figures" action (the existing compute endpoint — the F5's own path) → then the existing file flow.** |
| **M-06** — Breach-corpus screening fails open silently when the corpus file is absent | Med | **OPEN — this sprint (Leg B)** | The audit's fix: *"emit a startup check + Prometheus/health-gauge (`breach_corpus_loaded{purpose}`) and fail the production boot gate (or page) when the corpus knobs are empty; keep fail-open at request time."* The seam: `breach_screening_service._read_corpus` (missing/unset → the empty set + a log line) + the health endpoint. **The design: (1) the gauge service — `breach_corpus_status(purpose)` → `{loaded, corpus_entries, corpus_path, checked_at}` cached at first read; (2) the health payload gains `breach_corpus: {breach_passwords: {...}}` (the gauge block — the p103 health shape extended, additive); (3) the boot gate: the production boot check (the E096-style guard family) WARNS loudly (a logged startup check listing the corpus state) but does NOT fail the boot — the availability doctrine (never block login on infra failure) stays; the health surface makes the silent-off state visible to a page/monitor; (4) the tests: the loaded path (a real corpus row), the absent path (the empty gauge, visible), the health payload's shape.** |
| **M-01** — Recovery codes carry ~40 bits each | Med | FORWARD (§3) | The 128-bit mint + the next-enrolment migration — the auth pair with M-03. |
| **M-03** — Registration lacks email verification | Med | FORWARD (§3) | The `email_verified_at` claim gate — needs the deeper claim-function validation first (the audit's own "Reasoned" confidence). |
| The myTax integration ADR | — | FORWARD (§3) | The H-02 medium-term evaluation. |

---

## 1. Leg A — the F7 assistance view (M-04; NO schema rung)

1. **The service (`propose_f7_figures`)**: the validation ladder (the row IS an F7; the status IS DRAFT; the source FILED/AMENDED F5 exists for the same period) → the 21 boxes via `F5_DECLARATION_BOX_KEYS`: `{box, name, filed (the source row's value), proposed (the live compute), delta (proposed − filed)}` — every figure `_declaration_value`-formatted; `draft: true` + the `never_applied_automatically: true` semantics in the payload.
2. **The endpoint**: `GET /api/v1/{org}/gst/returns/{f7_id}/f7-proposal/` (any org member — the read) — the serializer: the boxes list + the source return's id/period/status.
3. **The confirm trail (the file path)**: `file_return` on an F7 lands the additive `f7_proposal` declaration key — {source_return, source_filed_at, confirmed: the 21 {box, source_filed, filed_value, delta} rows, at, by} — captured from the source return at file time (the M-02 delta-trail; the refusal-to-invent unchanged: the figures on the row are the operator's own compute-or-override, the trail records what was confirmed against what was originally filed).
4. **The web**: the F7 DRAFT row in the returns table gains the "Proposed figures" button → the dialog (the side-by-side table with the delta chips + the source period header + the draft semantics note) → "Compute with the proposed figures" (the existing compute mutation) → the existing file flow (the P145 checklist).
5. **The tests (RED first)**: (1) the proposal shape (a DRAFT F7 + a FILED source → the 21 boxes with the deltas); (2) the refusal cases (not an F7 / not DRAFT / no source — the typed errors); (3) the liveness (a new posted document in the period changes the proposed figure — the subledger NOW, not a copy); (4) the file trail (filing the F7 lands `f7_proposal` with the source figures + the confirmed values); (5) the endpoint (the org scope + the 200 shape); (6) the vitest dialog suite (the render + the delta chips + the compute action).

## 2. Leg B — the breach-corpus gauge (M-06)

1. **The gauge**: `breach_screening_service` gains `corpus_status(purpose)` — `{loaded, corpus_entries, corpus_path, checked_at}` (the first read caches; the loaded flag = the corpus set is non-empty).
2. **The health surface**: the health payload's block gains `breach_corpus: {breach_passwords: <the gauge>}` — additive, the existing shape extended.
3. **The startup check**: the boot-gate family's logged check — the corpus state at boot (loaded/absent + the path + the entry count); the boot NEVER fails (the availability doctrine); the health surface is the pager's view.
4. **The tests (RED first)**: (1) the loaded path (a seeded corpus row → loaded: true + the count); (2) the absent path (no corpus → loaded: false — VISIBLE, not silent); (3) the health payload carries the block; (4) the fail-open-at-request-time doctrine unchanged (`is_breached_password` still never raises on a missing corpus).

## 3. Forward (registered, not executed)

1. **M-01** (the 128-bit recovery codes) · **M-03** (the email-verification gate) — the auth pair.
2. The myTax integration ADR (the H-02 medium-term evaluation).

## 4. The verification matrix (the sprint's standing gate)

pytest green (2672 + ~10 the Leg A suite + ~4 the Leg B suite ≈ **2686**) · vitest green (1035 + ~4 the dialog suite ≈ **1039**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · the corpus gate 4/4 (the manifest + badge surfaces — computed by Python) · e2e:full 86/86 · rls_smoke 13/13 · the mobile-nav 17/17 + translate probes · the screenshots (session 316: the canonical 8 at **1632-1639** + the sprint's own surface **1640** the F7 proposal dialog) · the API guide **3.86.0** (the f7-proposal endpoint + the declaration's new key + the health block) · both posters · `docs/session_316.md` + the worklog entry.
