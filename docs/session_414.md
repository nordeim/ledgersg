# Session 414 — the P207 MFA-policy resolver wave (2026-12-14)

The owner's continuation session: the environment survived intact from
session 413 (PG 17.12 with the census re-measured 42/141 on both DBs,
Redis PONG, the backend :8000 healthy, the web :3000 live, the venv,
the vitest/playwright configs intact, the mobile-nav P23/FE-M1 fix
intact at `shell.tsx:290`). The four 2026-12-13 audit reports'
remaining rows were taken from the P206 §2 forward register,
cross-validated at THIS tree (`70dd2b60`), and the remediation executed
TDD-first — every RED measured before its fix.

**The plan:** `docs/REMEDIATION_PLAN_2026-12-14_P207.md` (the §0a
source-validation ledger, every row measured at THIS tree).

**The wave's legs (all RED measured → GREEN):**

- **Leg A — R8-H3, report 4's HIGH (the P206 forward register's own
  named head): the org-policy MFA consult's RLS invisibility CLOSED.**
  `enforced_mfa_bindings` read `core.organisation_setting` for the
  `require_mfa_for_roles` knob rows — on the auth routes the middleware
  sets ONLY `app.current_user_id` (no org GUC), and the table's generic
  SELECT policy is `org_id = core.current_org_id()`, so under the
  documented `ledgersg_app` serving role the policy query returned NO
  rows → `bindings` empty → the login/refresh gates passed a factor-less
  knob-listed member past the 14-day window (the fail-open the audit
  traced). The fix is the audit's own named shape: **schema rung
  v1.2.62 — `core.resolve_enforced_mfa_bindings(p_user_id)`, the
  SECURITY DEFINER resolver** (FUNCTION ONLY — the census HOLDS at
  42/141, the P134 role-rung precedent; the pinned search_path + STABLE
  — the `audit.append_event` M-6a discipline; returns ONLY the
  caller's own binding rows — no cross-tenant disclosure; the RLS
  policy untouched). RED measured 5F/6P (A1 — the fail-open re-proven
  live under the app-role connection: the ORM knob read returns 0 rows
  while the superuser sees the row). GREEN 12/12 after the rung + the
  service rewire. The version pins swept v1.2.61 → v1.2.62 (33 files,
  43 assertions, the P204 in-step convention).
- **Leg B — F-02 (report 1's Medium): the IGDS onboarding write
  surface.** `PATCH /{org_id}/settings/` now accepts `igds_approved`
  (under the `gst_settings` step-up scope); the approval REQUIRES GST
  registration (the `chk_igds_requires_gst` mirror), FORCES
  `gst_filing_frequency=MONTHLY` (IRAS: IGDS businesses file monthly),
  and refuses a non-monthly frequency payload while IGDS stands; the
  settings GET + the org payload carry `igds_approved` (+
  `gst_filing_frequency` — F-07's visibility row). RED 9F/1P → GREEN
  10/10.
- **Leg C — F-07's date half: the registration-date bound.** The
  create + settings-PATCH paths refuse a `gst_reg_date` more than 30
  days in the future (the audit's `2099-01-01` repro). RED 2F/3P →
  GREEN 5/5.
- **Leg D — R9-L5: the API-guide route sweep + the doc-test.** The
  dead `/generate/` family + fifteen other dead route families swept to
  the real registered routes; the incidental-exempt response message's
  dead route fixed at the code level (`apps/gst/views.py`); the new
  standing gate `tests/test_api_guide_routes_p207.py` greps every
  documented absolute route against the live URL registry. RED 3F/2P →
  GREEN 5/5. The guide's version: 3.99.13 → 3.99.14.

**The live cross-family lessons (the wave's own mid-matrix catches):**
(1) the naive-today gates caught `date.today()` in the new serializer
bound — the `timezone.localdate()` doctrine (P13/B-6); (2) the
None-actor contract: the resolver's raw-SQL consult turned the ORM's
implicit None-tolerance into a `psycopg` DataError (the p149 payment
family's 3-failure signature) — the explicit `if user_id is None:
return []` guard + its own regression row; (3) the BARE ruff gate
caught the new test files' TC002/UP037/E501 (the targeted `ruff check
apps/` is not enough); (4) the mypy tests pin measured PRE-EXISTINGLY
drifted (+1, proven by stashing the whole change set) — closed by the
honest one-row shrink, the pin NEVER raised (3441 holds).

**The app-role HTTP regression (the audit's own named row — R8-H3's
fix verification):** the new `scripts/mfa_app_role_regression.py` ran
**10/10 green** against a live `:8001` `DB_USER=ledgersg_app` server —
register → verify → org → the policy knob listing the Owner role → the
within-window grandfather passes → the back-dated window → **the
expired-window login REFUSES with the typed `mfa_enrolment_required`**
AND **the refresh refuses the same way** — under the app role, the
posture the audit's fail-open lived in. The rls_smoke itself re-ran
**17/17 as ledgersg_app**.

**The final matrix:** pytest **3647/3647** (+32) · vitest **1312/1312**
(160 files) · e2e:full **86/86** (6.2m foreground — the mobile-nav 17/17,
the standing TailwindCSS v4 verdict re-proven: no v4 bug at this tree)
· tsc 0 · eslint 0E/0W · ruff ×2 0 + the bare gate clean · mypy 0/0
(product) + the tests pin **3441** (the one-row shrink) · the corpus
badge **5045** (`scripts/bump_status_corpus_p207.py` — the ten
surfaces) · the docker four-piece gates green (66 rows) · the
corpus-drift gate 4/4 · `.env.example` zero-drift verified · 9
screenshots (2321–2329, session 414). The dev-posture family (the
tunnel, the demo credentials, DEBUG) stayed IGNORED per the owner's
standing instruction.

The forward register (P208 candidates): R9-M2 (the four-eyes filing
seam), the journal control-account half of R9-M1, the envelope
unification family (F-08/R9-L1), F-06, F-09, R9-L2, R9-L6, R9-L8,
R8-L2 — registered in the plan's §2. Suggested next head: R9-M2 (the
maker≠filer toggle) or the envelope unification (its own wave).
