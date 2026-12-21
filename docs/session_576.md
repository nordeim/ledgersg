# Session 576 — P285: the evidence's own honesty — the six-report convergence wave (2026-12-22)

## The inputs and the scoping pass

The owner's brief: refresh the workspace, review the six NEW independent audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-21_1..6.md`), validate every finding against the codebase, group the validated items into remediation waves, and execute TDD-first. The standing exemptions re-confirmed: the z-mirror rebuild stays the owner's (act on feedback only); the Django 6.1 upgrade stays skipped; the dev/demo-posture family stays ignored (the z_sandbox environment unchanged); `skills/` stays outside code checking/testing/compilation.

The environment survived intact (PG 17 rootless at v1.2.96 both DBs, Redis, the venv, the web toolchain); the services re-started cleanly after the sandbox recycle.

## The validation pass (§0 of the plan — every row re-checked at head)

The six reports converge on one theme: surfaces that present certainty the evidence does not carry. The validation verdicts, at source:

- **The window-rejection claims (reports 5/6's R5/R6 class) did NOT reproduce** — the live re-runs of the cited specs pass; the honest verdict is a false positive, documented in the plan rather than "fixed" blind.
- **The build-gate defect is REAL**: the P281 review-row vitest lane passed `organisationId` where the component takes `orgId` + `onClose`, and `tsc --noEmit` exits TS2322 — the standing "tsc 0" claim was false at head.
- **The DialogTitle warnings are REAL** (four dialogs mount Radix Dialog without a title — the a11y warning fires on every banking-lane render).
- The substantive seams all verified at source: the Peppol settings round-trip wipe, the totals' late/timing-unknown vocabulary gap, the BCRS deposit misclassification, the supersession race + the SUPERSEDED shadowing, the replay-survives-family doctrine, the deactivated-org mutation reach, the default-org double-membership, the archive's field census gap (the C02 critical), the RLS DELETE no-op + the one-line GUC tamper switch, and the migration machinery's held-volume gaps.

## The waves (TDD; 43 backend rows + 3 web rows)

- **Wave A — the release gate (frontend):** the lane renders with the component's real props (tsc exits 0 again); the coverage dialog gains the violet review banner (before the green all-clear) + the effective deadline on the row (`effective_deadline ?? deadline`; `CoveragePosition` carries the field); the badge grid holds six members at the small tier; the AP settings Save disables on an invalid URL shape; the four title-less dialogs carry sr-only DialogTitle (the 157-row banking lane runs warning-free). Vitest 1381 → **1384** (168 files).
- **Wave B — the Peppol coverage engine:** the settings GET returns the non-secret AP pair (the round-trip no longer wipes the credentials); `totals["submitted"]` counts LATE_SUBMITTED/TIMING_UNKNOWN with the additive `late_submitted`/`timing_unknown` disclosure counters; `_component_amounts` skips BCRS deposit lines (the F5 engine's own exclusion); `supersede_declaration` reads the original under `select_for_update()` (the double-POST becomes the typed refusal) with the CRITICAL audit row; `submit_manual_evidence` + `count_unmaterialised_source_documents` filter ACTIVE declarations only.
- **Wave C — the session integrity:** a replayed (blacklisted) refresh token revokes the whole `sid` lineage + the CRITICAL audit row (the cookie-era family-survives pin re-aimed to the stricter reuse-detection doctrine); org-scoped mutations on a deactivated org refuse the typed `organisation_inactive` at the middleware chokepoint + the default-org claim never embeds an inactive org; `_assign_owner_role` demotes the prior `is_default` memberships in the same transaction.
- **Wave D — the archive's field census (the critical):** `_serialize_return` carries every statutory field (Boxes 9–17/19/21, the filing declaration + digest, the retained-asset declaration, the amendment lineage, the review/file/pay stamps, the IRAS confirmation fields); the coverage children gain the submission evidence; the allocations gain the reversal state; `archive_version` bumps to 2; the field-census drift-gate walks the model's own field list (a future field addition fails the census until the archive carries it).
- **Wave E — the RLS purge rung (schema v1.2.96 → v1.2.97, `scripts/apply_p285_rung.py`):** the coverage DELETE policy `rls_delete_invoicenow_coverage` (the rebuild sweep becomes real under FORCE RLS; manual rows stay append-only); the three AUTHORISED-PURGE guards require `pg_has_role(session_user, 'ledgersg_retention', 'member')` alongside the GUC + the floor/hold checks on every child guard + the SGT civil date basis; the `ledgersg_retention` operator role with narrow DELETE grants. Census **48/157 → 48/158**.
- **Wave F — the migration machinery:** the missing `apply_p274_rung.py` (v1.2.90) + `apply_p275_rung.py` (v1.2.91) restored (a held-volume v1.2.89→v1.2.97 walk has every rung); `apply_p279_rung.py` preflights and skips its historical trigger DDL when the installed body already carries the v1.2.96 vocabulary; `_stamp_schema_rung` returns typed per-database outcomes (a history-read failure is a refusal, never permission-to-continue); the standalone upgrade blocks stamp `STANDALONE-UPGRADE` provenance.

## The finds along the way

- The corpus re-pin drill: the bulk sed's appended comments broke E501 and swallowed assert messages — repaired with the comment on its own line (the P251 block convention).
- The p103/p216/p18/breach-clock in-step pins each carry their own version row — the v1.2.97 re-pin touches each one.
- The API-guide route gate catches addendum routes written without the `{org_id}` prefix — the guide's real route forms are org-scoped throughout.
- One settlement row flaked mid-run and passed standalone (the known concurrency-artifact class, documented at P279).

## The gates

pytest **4850** (4807 + 43; 0 failed 0 skipped) · vitest **1384** (168 files) · tsc **0** (the claim is true again) · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.96 → v1.2.97** · census **48/158** · e2e:full **86/86** (the 50th consecutive mobile-nav no-Tailwind-v4-bug proof) · badge **6320**.

## The corpus re-pin

The manifest (backend 4850 · web 1384 · badge 6320 · the P285 note · session_576) · CHANGELOG 3.107.0 · AGENTS 3.107.0 + PAD 3.107.0 + CLAUDE 2.192.0 (the version cells) · README (badge, status rows, standing gate, expected-output comment) · TESTING.md · the backend README's schema line · the PAD/AGENTS stack rows · the poster (the census tile 158, the P285 plan link, the counts) · the API guide's P285 Addendum (org-scoped route forms) · DEPLOYMENT §7 + the v1.2.97 ladder row · the sandbox-setup SKILL + the hostinger SKILL · the docker runner's expect-lines (4850/1384/86) + docker/README's totals row + the z-summary's P285 upstream row + session pointer · the z-sandbox SKILL's target sentence (the mirror-not-yet-re-verified note — the first mirror run at this tree must run apply_p285_rung.py) · screenshots under docs/screenshots/.
