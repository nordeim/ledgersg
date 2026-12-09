# Session 316 — P153: The F7 Assistance View + the Breach-Corpus Gauge

**Date:** 2026-12-09 · **Base:** `8b6876a8` (the user's session-315 record; P152 landed at `70ebbe7d`)
**Inputs:** the P152 plan's §3 forward register (the top two lanes) + audit report 2; the user's standing cycle (no new directive)
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P153.md`

## 1. What this session was

The standing cycle: refresh (the user's `8b6876a8` carried `docs/session_315.md` — the record of my session-314/P152 work), baselines exact (pytest 2672, vitest 1035, mobile-nav 17/17 — verdict #112: no TailwindCSS v4 bug, translate PASS), then the register's top two lanes as P153 — **M-04** (the F7 assistance view) + **M-06** (the breach-corpus gauge). NO schema rung: a read-only proposal + a JSONB declaration key + a health surface.

## 2. The two legs (TDD RED-first)

- **Leg A — the F7 assistance view (M-04):** `propose_f7_figures` — a DRAFT F7's source FILED return sided against the LIVE `get_f5_box_amounts` compute, per box (`filed` / `proposed` / `delta`; the operator-supplied class — Boxes 9-12, 15-17, 19, 21 — carries `null` proposed, never invented), via the new `GET /gst/returns/{id}/f7-proposal/`. The refusal-to-invent doctrine UNCHANGED (the proposal is a read; the test pins the row's figures identical before and after). The confirm trail: filing an F7 lands the declaration's additive `f7_proposal` key (the M-02 delta-trail shape — `{source_return, source_filed_at, confirmed: [{box, source_filed, filed_value, delta}], at, by}`; the sha256 snapshot untouched — the key is outside it). The web: the F7 DRAFT row's "Proposed figures" dialog (the side-by-side with the delta chips + the compute action). **A live find fixed on the way: `POST /gst/returns/{id}/request-f7/` was DOCUMENTED in the API guide but UNROUTED** (the service seam existed at P111, no view/URL — the unrouted-seam class, the same as the P10 review edge) — the endpoint now exists (CanFileGST-gated, idempotent).
- **Leg B — the breach-corpus gauge (M-06):** `corpus_status(purpose)` — `{loaded, corpus_entries}` (the booleans-and-integers-only unauthenticated hygiene), surfaced on BOTH health bodies' additive `breach_corpus` block (the P134 audit_emit precedent) + the boot-time `ledgersg.W097` WARNING system check (the E095/E096 convention's warning class — the boot NEVER fails, the availability doctrine; fail-open at request time stays). The off-state is visible at boot and on `/api/v1/health/` forever.

## 3. The live finds + the notes

- **The unrouted request-f7:** the API guide's line 3949 documents `POST .../request-f7/`; grep found NO view, NO URL — only the service method + its service-level tests. The M-04 dialog needs the F7 to exist, so the routing fix rode along (the honest scope: the documented contract is now real).
- **The short↔long box keys:** the compute returns SHORT keys (`box1`), the declaration + the model columns carry LONG names (`box1_std_rated_supplies`) — the mapping is the explicit assignments in `generate_f5`; the proposal derives short = `long.split("_")[0]`.
- **The column defaults are zeros, not NULL:** the GSTReturn box columns default `0.0000` — the "never applied" assertion captures the BEFORE state and asserts identity (not `is None`).
- **The declaration's canonical form is the exact 4dp string** (`_declaration_value` — never Decimal repr quirks): the tests assert `"10000.0000"`, not `"10000.00"`.
- **The production-settings import needs the P122 fixture** (the strong SECRET_KEY patch + the module reload) — the module-level guards raise otherwise.
- **The ruff S324 line:** the corpus export shape is sha1 BY DESIGN (the HIBP k-anonymity convention) — the service's own `# noqa: S324` pattern carries into the tests.
- **The eslint OOM is real:** the sandbox reaped the lint run after the full vitest; the retry with `--cache` (and a settled memory state) passes. The standing gate stays `--max-warnings 0`.
- **A P152 leftover found by the lint:** the data-subject dialog's "channels'" unescaped apostrophe (react/no-unescaped-entities) — escaped; the P152 session's eslint claim was evidently not re-run after the last text edit.
- **The comma-form README total (the third time):** the corpus-truth gate's README surface carries `3,793` with the comma — the docs batch must replace BOTH forms; a note for the batch script's next generation.

## 4. The verification matrix

pytest **2685** (2672 + 6 the F7 proposal suite + 7 the corpus gauge suite; ruff 0; mypy ratchet OK — 702/823) · vitest **1039/1039** (1035 + 4 the dialog suite) · tsc 0 · eslint 0 · e2e:full **86/86** · rls_smoke **13/13** · the corpus gate 4/4 (the manifest 2685/1039/86, badge **3810** — computed by Python, never hand-typed) · the mobile-nav 17/17 (verdict #112: NO TailwindCSS v4 bug) · translate PASS · the health payload's `breach_corpus` block LIVE (verified on the restarted server) · the screenshots (session 316: the canonical 8 at **1632-1639** + the sprint's own surface **1640** the F7 proposal dialog — with a real API-minted DRAFT F7 via the newly-routed request-f7) · the API guide **3.86.0** + the P153 addendum (the proposal endpoint + the request-f7 routing fix + the declaration key + the health block) · both posters · the CHANGELOG 3.86.0 · `docs/session_316.md` + the worklog entry. `.env.example` unchanged (no new config knobs).

## 5. The forward register (P154 candidates)

The P153 plan's §3: **M-01** (the 128-bit recovery codes) · **M-03** (the email-verification gate on invitation claims — needs the deeper claim-function validation first, the audit's own "Reasoned" confidence); the myTax integration ADR (the H-02 medium-term evaluation).
