# LedgerSG — Project Architecture Document (PAD)

> **Single Source of Truth for Developers and Coding Agents**
> **Version**: 3.167.0
> **Last Updated**: 2026-12-31
> **Current status**: see `CHANGELOG.md` (the top entry) and
> `scripts/status_manifest.json` — the ONLY current-status surfaces
> (the N-3 head-drift doctrine: this header no longer carries a
> per-wave status note that goes stale; the changelog's top entry is
> the live truth). At P346: pytest 6084 · vitest 1554 (195 files) · tsc 0 · eslint 0 · npm audit 0 (the P339 dev-chain advisory closure: js-yaml + minimatch updated through the package manager) · ruff ×3 0 · mypy 0/0 + 3425/3425 (tests) · warnings-ratchet 0 · rls_smoke 17/17 · e2e 94 · mobile-nav 19/19 — no Tailwind-v4 bug (the standing proof) · make schema-parity green (the 11 dimensions + the app-role battery) · the populated-upgrade drill PARITY (the chain never trails the rungs) · badge 7732 · schema v1.2.109 · census 48/158.
> **P89 note**: the email-token invitations pass (the P87 invite model's
> registered boundary, closed) + the N+1 perf batch (the P87 sweep's
> registered notes): schema §20 (v1.2.5) — core.email_invitation
> [the sha256 token-hash capability row, +7-day expiry, the partial
> unique index keeping ONE outstanding invitation per (org, email),
> the §17b RLS policy set] + the EmailInvitation unmanaged mirror +
> email_invitation_service.py [invite_unregistered / claim / withdraw /
> list_outstanding — the claim's security model: BOTH the token (proof
> the email was received — no email verification exists on registration)
> AND the authenticated user's email match (the identity binding); the
> claim creates the ACCEPTED membership carrying the P85 invalidation
> seam] + the endpoints [the members POST dispatch (existing user ->
> the P87 path byte-identical; unregistered email -> the discriminated
> 201; user_not_found retired by design), the roster envelope's
> pending_invitations, the withdraw surface, the auth-namespace claim
> endpoint] + the N+1 closures [the payment-void recompute — ONE
> grouped allocation aggregate; the cash-position — three org-wide
> aggregates; the DocumentSummaryView — grouped counts + the DB-side
> outstanding SUM; each with a RED-first query-count gate: 4/6/18
> walks -> ≤2/≤2/≤5] + the frontend [the use-members withdrawals +
> claim hooks, the Members card's Emailed rows + the Withdraw flow,
> the register page's invite-link claim journey (the claim fires after
> registration; a typed failure surfaces inline + falls back to the
> org-creation route)] + the e2e email-invitations.spec.ts [the full
> claim journey reads the token from the DELIVERED email — the console
> backend's log, the real channel]; backend 1376 -> 1405, vitest
> 831 -> 845, e2e 60 -> 63 [15 + 48]; the mypy ratchet SHRANK
> 630 -> 596 (the TenantModel.save annotation at the source); the
> corpus gate 4/4 [1405 · 845 · 63 · badge 2313]; two deliberate new
> env knobs (DEFAULT_FROM_EMAIL + INVITATION_WEB_URL, both templated).
> **P88 note (prior)**: the members-management UI pass (the P87 register's first
> item, the P87 six endpoints' first frontend consumer, plus one NEW
> API seam and one LIVE security find): the Settings Members card
> [members-card.tsx — the roster table with Active/Pending states; the
> can_manage_users-gated invite form (the typed backend errors surface
> inline: user_not_found / already_member / role_not_in_org) +
> role-change dialog + revoke/withdraw confirm] + the dashboard
> InvitationsCard [invitations-card.tsx — the invited member's accept
> surface on BOTH dashboard branches; a PENDING member cannot reach
> org-scoped routes, so this is the only place their invite can land;
> accepting refreshes the org list] + use-members.ts hooks + the
> api-client members/roles/invitations seams + the auth-provider fix
> [refreshOrganisations selects the default/first org for an org-less
> user — the accept journey previously left currentOrg null] + the NEW
> roles list endpoint [GET /api/v1/{org_id}/roles/ — the org's own
> roles + the system roles; the invite/role-change dropdowns' data
> source] + THE SPRINT'S LIVE FIND: the tenant contextvar leak
> [TenantContextMiddleware set _current_org_id and NEVER reset it —
> the contextvar leaked past request end into the executing context,
> and TenantModel.save() auto-fills org_id from it: a tenant row
> saved with org unset after ANY org-scoped request inherited the
> PREVIOUS request's org — a cross-tenant corruption vector, first
> observed live as the P88 system-role FK violation; fixed with the
> token/finally contextvar reset, RED-first pinned] + the e2e
> members.spec.ts [4 live round-trips incl. the invited user's
> journey and the Viewer's read-only roster]; backend 1367 -> 1376,
> vitest 800 -> 831, e2e 56 -> 60 [15 + 45]; the corpus gate 4/4
> [1376 · 831 · 60 · badge 2267].
> **P86 note (prior)**: the BCRS UI-affordance + hygiene pass (audit report 2's
> F-12 + F-13's safe subset, re-verified live): the per-line BCRS
> deposit toggle [invoice-line-row.tsx — an accessible real checkbox +
> the GST-exempt hint; checking it drives the engine's existing
> statutory exemption in the live preview, reversible; RED-first: 4
> vitest tests + a 3-spec e2e file against the live stack incl. the
> keyboard-operable Space toggle] closes the gap between the
> fully-supported API-side flag [the model, the serializers, the GST
> engine, the F5 exclusion, the quote conversion, the Peppol mapping]
> and the form [the plumbing reached the row but no toggle existed];
> the F-13 safe subset: docker/'s 13 numbered
> hugging_face_space_dockerfile_* variants deleted [grep-zero-references
> first; the real 5 kept] + 112 per-session capture scripts pruned
> [the last 2 sprint pairs kept as templates + the canonical arg-driven
> capture/verify pair proven live by this sprint's 640-647 set]; F-11
> verified already-fixed [the Quick Start sequences role/DB creation];
> the lfs/archive-branch/submodule items registered as the standing
> remainder [a history rewrite on a live public main — the third
> rail]. vitest 795 -> 799; e2e 53 -> 56 [15 always + 41 gated]; the
> backend suite 1333 unchanged [no backend byte]; the badge 2188.

> **P85 note**: the membership-cache-invalidation pass (audit report 2's
> F-07 cache seam + the F-08/09 claim-precision remainder): the library
> seam common/membership_cache.py [verify_membership — the middleware's
> own dance lifted out, positive-only caching preserved] + the
> invalidation trio [invalidate / invalidate_user / invalidate_org —
> the B-9 revocation window closed by construction: the future
> membership-management surfaces call the trio instead of
> re-discovering the cache dance; the Redis SCAN walk is
> prefix-normalized against Django's :1: version+db key prefix]; the
> org-creation site carries the seam [a grant also invalidates —
> belt-and-braces]; the middleware delegates. The claims reworded:
> the README multi-tenancy row scoped to its real semantics [RLS
> defends against app query bugs; the app role is trusted — the
> registered architectural limit], the §5 JWT wording [above], the
> pyproject classifier kept at 5 - Production/Stable [the honest one:
> the suite green + the audit's closed register + the SQL-first
> production path; the audit had flagged the mismatch when the
> classifier read 4 - Beta]. The SECURITY DEFINER read functions stay
> registered for a later SQL sprint [P67's own long-term scoping —
> building them now, with no revoke surface to defend against, is
> speculative surface area]. +5 backend tests [1328 → 1333].

> **P84 note**: the corpus-truth pass (audit report 2's F-06 closed:
> the standing corpus-truth gate — tests/security/
> test_no_status_corpus_drift_p84.py [4 tests, RED on the stale
> surfaces → GREEN after the corrections] + scripts/
> status_manifest.json [the single source: backend 1328 · web 795 ·
> e2e 53 = 15+38 · badge 2176] + scripts/status_block.py [the
> generator] — the six CURRENT-status surfaces [the README test-suite
> intro + backend row + expected-output comment + badge, the CLAUDE
> frontend row, this PAD's Test Coverage row, DEPLOYMENT §7's comment]
> are PINNED to the manifest; a future suite-count change without a
> manifest bump fails the suite — the "headers current, bodies stale"
> drift class is structurally impossible; the historical changelog
> lines carry their era's numbers verbatim by doctrine, deliberately
> outside the walk; the sprint's live finding: the P83 overdue-sweep
> test's date-line window defect [date.today() = server-local UTC+8
> vs the task's timezone.now().date() = UTC — disagreeing between
> 16:00 UTC and midnight; the fixtures now derive from the task's own
> clock, date-line-independent]; +4 backend tests [1324 → 1328]).

> **P83 note**: the live-e2e-in-CI pass (audit report 2's F-05
> closed: the new e2e-live CI lane owns the full live stack — PG 16
> + Redis 7 service containers, the SQL-First schema into
> ledgersg_dev, the framework-table migrate, the Django backend on
> :8000 with a health-endpoint readiness wait, the canonical
> bootstrap substrate, E2E_API_URL at the test-step env + the
> --workers=1 serial contract restated at the invocation — wired
> into the ci-summary needs so the lane gates the pipeline's
> overall status; the no-backend subset stays the fast lane;
> guarded by scripts/p83-probe-ci-live-e2e.py [9/9, the
> p63/p72f3 REAL-YAML-walk idiom]; the F-10 residue closed —
> mark_overdue_documents_task's own 4-test unit batch [past-due
> flips OVERDUE, future-dated stays, DRAFT untouched, the org
> iteration + the {"marked": n} shape]; the claim-precision
> register [the security badge scoped to the closed findings
> register, the WCAG bullet AA, the Quick Start's host-agnostic
> verification, the roadmap E2E/CI-CD items checked off]; +4
> backend tests [1320 → 1324]).

> **P82 note**: the FX posting-basis pass (the rate-resolution
> service — core.exchange_rate's first consumer; the document/
> line base_* stamping at posting; the journal lines' currency/
> rate/base columns now written — entries balance in both
> dimensions; the payment seam's realized gain/loss into the
> seeded 7500/8100 FX accounts, recognized only against POSTED
> documents; SGD inertness byte-identical; fail-closed on a
> missing rate: a typed 400 naming the currency and date;
> +14 backend tests [1306 → 1320]; the exception base typed —
> the mypy ratchet shrank 819 → 631).

> **P81 note**: the Storecove contract-truth pass (the AP adapter's
> payload rewritten to the real DocumentSubmission contract; the
> transmission lifecycle's premature DELIVERED closed [TRANSMITTING
> after 201-acceptance, DELIVERED only from a confirmed poll — the
> poll now dispatched +60s after every acceptance and swept every
> 15m by the seeded beat task]; the new column
> gst.organisation_peppol_settings.access_point_legal_entity_id
> [SQL-first, additive]; the TenantModel org-guard fix [the
> confirmed-live H-01]; the audit-model on_delete + contact-type
> model defaults aligned to the DDL; scripts/seed_beat_tasks.py;
> +16 backend tests [1286 → 1302]; no API-surface change beyond the
> Peppol payload's truthful shape).

> **P80 note**: the canonical-marker backfill (a scripts-gate change
> only — scripts/reset_substrate.py find-or-creates the three e2e
> marker contacts before counting, making the RESET-OK line
> deterministic on every host state; plus the docs/ runbook skill
> file + the tests/security/test_sandbox_runbook_truth_p80.py truth
> gate; no schema change, no API-surface change, no web source
> change, no new env var; the backend suite 1281 → 1286 [+5 the
> gate], the web suite unchanged — the inertness proof).

> **P79 note**: the dead-test-runner deletion (no behavior change, no
> API-surface change, no schema change, no web source change — the
> sprint's diffs: common/test_runner.py deleted + the TEST_RUNNER key
> in config/settings/testing.py + the AGENTS.md "Alternative" block +
> the new standing gate tests/security/test_no_dead_test_runner_p79.py;
> the backend suite 1279 → 1281 [+2 the gate], the web suite unchanged
> — the inertness proof).

> **P78 note**: the audit-orphan pass (no behavior change, no
> API-surface change, no schema change, no backend source change, no
> web source change, no e2e spec change — the sprint's diffs: the
> GC's post-delete audit-orphan SWEEP + the reset gate's orphan
> ASSERTION + the RESET OK audit-orphan segment + the --gate-only
> FAIL-path proof flag + the p55 regex segment; the backend suite
> 1279P/0S x2 and the web suite 795/795 x2 unchanged — the inertness
> proofs).

> **P77 note**: the canonical-profile pass (no behavior change, no
> API-surface change, no schema change, no backend source change, no
> web source change, no e2e spec change — the sprint's diffs: the
> compactor's canonical-profile RESTORE + the reset gate's profile
> ASSERTION; the backend suite 1279P/0S x2 and the web suite 795/795
> x2 unchanged — the inertness proofs).

> **P76 note**: the e2e mint-convention pass (no behavior change, no
> API-surface change, no schema change, no backend source change, no
> web source change — the sprint's diffs: the p10 e2e SPEC's mint
> address + the GC's third collection criterion [the e2e-p10- prefix +
> @ledgersg.sg pair] + the compactor's stray-contact collection + the
> reset gate's canonical-contact assertion + the p55 probe's tolerant
> regex; the backend suite 1279P/0S x2 and the web suite 795/795 x2
> unchanged — the inertness proofs).

> **P75 note**: the scratch-substrate completeness pass (no behavior
> change, no API-surface change, no schema change, no backend source
> change, no web source change — the sprint is scripts/-tooling only:
> the rls_smoke's mint domain, the GC's collection criterion + explicit
> delete order, the bootstrap's canonical "Demo Operating" bank account
> [step 3b], the compactor's non-canonical bank-account collection, the
> reset gate's canonical-world assertions; the backend suite 1279P/0S x2
> and the web suite 795/795 x2 unchanged — the inertness proofs).

> **P74 note**: the e2e run-stability pass (no behavior change, no
> API-surface change, no schema change, no backend source change — the
> backend tree is untouched by the sprint, 1279P/0S x2 the inertness
> proof): the banking statement-import e2e spec's strict-mode locator
> scoped to the section-header CTA (the twin-button empty-transactions
> state can never collide again; e2e:full 53/53 from a TRUE canonical
> reset) + the substrate compactor's bank-transaction collection gap
> closed (the reset gate asserts bank transactions = 0; the RESET OK
> line names the count).

> **P73 note**: the web dead-surface pass (no behavior change, no
> API-surface change, no schema change, no backend source change — the
> backend tree is untouched by the sprint, 1279P/0S x2 the inertness
> proof): the five create-next-app scaffold SVGs in apps/web/public/
> (zero references repo-wide) deleted RED-first + the no-dead-public-
> assets standing gate src/__tests__/no-dead-public-assets.test.ts
> (the public/ folder leaves the tree — the build + the prod-CSP smoke
> + e2e:full all green without it); the web manifest's own
> no-dead-dependencies standing gate (the P69 hand-walk
> institutionalized — the frontend §numbered sections' test-count
> lines brought to the measured 795/97 with it); vitest 786 (95 files)
> -> 795 (97 files), the coverage ratchet exit 0.

> **P72 note**: the CI-health + dead-manifest pass (no behavior change, no
> API-surface change, no schema change — the v1.2.4 §19 surface is untouched):
> the CI pipeline's own RED status closed (the e2e job's chromium-install
> step failed on the drifting ubuntu-latest image — the runner pinned to
> ubuntu-24.04 + one bounded retry; the security-scan job's safety check
> self-defeating [safety 3.8.1 itself requires filelock<4.0 while its own
> DB flags every filelock >=3.20.4] — the gating auditor is now pip-audit,
> the PyPA auditor over the authoritative PyPI advisory DB), and THREE
> never-referenced production pins deleted from pyproject.toml's
> [project.dependencies] (pydantic==2.12.5 — zero references repo-wide,
> carrying the safety-DB advisory SFTY-20261029-23230; structlog==25.5.0 —
> the never-wired "Structured logging" pretense; argon2-cffi==25.1.0 — the
> hasher never selected) + the NEW no-dead-dependencies standing gate
> tests/security/test_no_dead_dependencies_p72.py (RED the 3-pin register ->
> GREEN 9/9) + the dev-chain close (pre-commit retired — no
> .pre-commit-config.yaml exists; pyyaml==6.0.4 the explicit dev pin for
> the p63 wiring probe). The suite 1270P/0S -> 1279P/0S (+9 the gate); the
> mypy ratchet 823/823; the mobile-nav verdict NINTH consecutive sprint.

> **P71 note**: the dependency-health + dead-migration-surface pass (no behavior
> change, no API-surface change, no schema change — the v1.2.4 §19 surface is
> untouched): the pytest advisory PYSEC-2026-1845 (CVE-2026-57845, CVSS 6.8 — the
> /tmp/pytest-of-{user} local-access pattern; a dev-group pin, never shipped in
> production) closed in-range (pyproject.toml pytest==9.0.2 → 9.0.3 — the pip-audit
> walk's first finding, its audit lane opened this sprint as the Python-side analog
> of the P70 npm-audit walk; RED 2 findings → GREEN 0; the inertness proof the suite
> ×2 consecutive runs), and the dead MIGRATION surface — the P70 report's own
> suggested-next class — closed RED-first: common/migrations/ (the tree's last
> migrations directory: the 0001_create_schemas.py Django migration never executed
> by any documented flow — its SQL carried GRANT USAGE TO PUBLIC, a
> posture-inconsistent artifact; the 0009_fiscal_period_label.sql orphan note
> duplicating columns already in the shipped database_schema.sql) DELETED + the
> pre_migrate signal handler + wiring in common/apps.py DELETED (the event never
> fires — migrations are never run; the documented mechanism is psql -f
> database_schema.sql per the Developer Handbook) + the NEW no-dead-migrations
> standing gate tests/security/test_no_dead_migrations_p71.py (no LOCAL app may
> ship a migrations/ directory + no LOCAL app-config may register a
> pre/post-migrate handler — RED the register → GREEN 13/13). The URL/route-table
> seam walked + closed EMPTY with evidence (scripts/p71-probe-url-table.py —
> 85/85 routes enumerated; every routed view alive by construction; the names the
> deliberate documentation convention, zero reverse() consumers by design). The
> suite 1257P/0S → 1270P/0S (+13 the gate, two consecutive runs); the mypy ratchet
> re-pinned DOWNWARD 825 → 823; vitest 786/786 unchanged; npm audit 0 + pip-audit
> 0; the schema-vs-live drift re-check zero drift; the mobile-nav verdict holds for
> the EIGHTH consecutive sprint.
> **P70 note**: the gate-health pass — the standing matrix's own drift closed (no behavior
> change, no API-surface change, no schema change — the v1.2.4 §19 surface is untouched):
> the shipped P69 gate file's E501 line wrapped to the tests-tree floor (the ruff gate
> repaired RED 1 → GREEN 0, not suppressed; the P69 gate re-run 9/9 unchanged), the new
> cross-spawn critical advisory (GHSA-ghv9-86vm-4v8m) closed in-range on the dev-only
> eslint chain (cross-spawn 7.0.6 → 7.1.2 via npm audit fix — the patched release inside
> eslint's semver spec, no override forcing, no engine-floor conflict; prod exposure
> verified 0 via npm audit --omit=dev; the bump proven inert across the web gates), and
> the dead SETTINGS tier — the P69 report's own suggested-next seam — closed RED-first:
> four zero-reader module-level assignments in config/settings DELETED (the scaffold-era
> MONEY_PRECISION/DISPLAY_PRECISION/DEFAULT_CURRENCY decimal/financial trio + the no-op
> MIGRATE flag whose real mechanism was always the pytest.ini --no-migrations addopt;
> the misleading pytest.ini narrative corrected with it) + the NEW settings-tier standing
> gate tests/security/test_no_dead_contract_classes_p70_settings.py (the reference walk
> over config/settings with the Django/Celery/CORS/ratelimit/DRF framework-contract skip
> set — RED the 4-key register → GREEN 0; the walk caught the 3 scaffold-era keys the
> session's first hand-probe had missed — the gate's walk is the authoritative register).
> The suite 1247P/0S → 1257P/0S (+10 the gate, two consecutive runs); vitest 786/786
> unchanged; the e2e fixture surface closed empty with evidence; npm audit 0; the
> schema-vs-live drift re-check zero drift; the mobile-nav verdict holds for the SEVENTH
> consecutive sprint.
> **P69 note**: the dead contract layer closed — the seams the P68 gate never walked: 27
> zero-reference defs DELETED (every one proven dead by the session's own live reference
> sweeps; no behavior change, no API-surface change, no schema change — the v1.2.4 §19
> surface is untouched): 12 never-routed DRF serializer classes (+ the TrialBalanceEntrySerializer
> cascade), 4 never-applied permission classes, 4 never-raised exception classes, 6 dead model
> members (the abstract SequenceModel no concrete model inherits, AppUser.get_organisations,
> Role.get_system_roles, the is_locked/is_pending/gst_filing_periods_per_year properties, the
> InvoiceDocument.generate_sequence cascade), the flat-service AccountService.get_account_by_code
> (in the single apps/coa/services.py module the P68 gate's directory-only glob never walked —
> the seam hole), and the never-read get_current_user_id contextvar getter + its dead store.
> The web mirror: 28 fully-dead exported symbols deleted (the dead helpers/factories/type
> aliases + SkeletonStat/SkeletonList + the format.ts pair + the barrel re-export + the
> PaymentMethod/bankTransactionInputSchema cascades). Two new standing gates pin the class:
> tests/security/test_no_dead_contract_classes_p69.py (the whole-tree reference walk over the
> contract seams — the P68 gate's flat-module hole closed) + src/__tests__/dead-exports.test.ts
> (the web symbol tier under the P68 file tier). The suite 1238P/0S → 1247P/0S; vitest
> 783 → 786; the mypy ratchet re-pinned DOWNWARD 849 → 825. The mobile-nav verdict holds for
> the SIXTH consecutive sprint (NO TailwindCSS v4 bug); the schema-vs-live drift re-check
> re-run: all 99 RLS policies + the pg_dump surface identical.
>
> **P68 note**: the dead seam closed — the P0 audit's L-06 dead-code register executed after 47
> sprints, on BOTH stacks, DELETION-ONLY (no behavior change, no API-surface change, no schema
> change; the v1.2.4 §19 surface is untouched): 8 zero-reference service-layer methods
> (`GSTCalculationService.calculate_tax_inclusive_gst` + `validate_gst_precision`,
> `GSTReturnService.get_f5_json`, `TaxCodeService.validate_tax_code_for_invoice` +
> `get_current_gst_rate`, the three private `TransmissionService._get_*_service` helpers), the
> test-only `Money` class in `common/decimal_utils.py` (+ its 7 tests), the never-imported
> `py-moneyed==3.0` + `next-themes` dependencies, and the never-rendered `match-suggestions.tsx`
> banking component (+ its test). Two new standing gates pin the class:
> `tests/security/test_no_dead_service_methods_p68.py` (the whole-tree reference walk) +
> `src/__tests__/orphan-graph.test.ts` (the import-graph reachability walk). The suite
> 1236P/0S → 1238P/0S; vitest 786 → 783; the mypy ratchet re-pinned DOWNWARD 859 → 849; the
> coverage src/app/** floor re-measured at the shrunk surface. The mobile-nav verdict holds for
> the FIFTH consecutive sprint (NO TailwindCSS v4 bug); the schema-vs-live drift check (new):
> all 99 RLS policies + the pg_dump surface byte-identical against a fresh schema load.
>
> **P67 note**: the last dead skip closed — the suite reaches ZERO SKIPS. Test-layer only, no production
> code, no schema change (the v1.2.4 §19 surface is untouched). The suite's ONLY remaining skip — the
> registered H-08 send_invoicenow deferral — was a VACUOUS test (a docstring plus a sole unconditional
> `pytest.skip`, ZERO assertions) over functionality shipped in P5/C-2 the same day the deferral was
> registered (`DocumentService.send_invoicenow` creates the real `PeppolTransmissionLog` row, queues the
> real Celery task and returns the real log id — proven by a probe executed BEFORE the plan was written).
> The test body is now written to its documented contract (queue the real task · return the real
> transmission log id · the log row at PENDING) and the new standing gate
> `tests/security/test_no_vacuous_skips_p67.py` (an AST walk: no test function may be a docstring + a
> sole unconditional `pytest.skip` call; the sanctioned shapes proven tolerated by the gate's own
> self-tests) pins the class — RED 1-finding → GREEN 6/6. The suite moves **1229P/1S → 1236P/0S**, two
> consecutive runs. The audit-log read-side review (the register's suggested next) concluded with live
> evidence: a self-set tenant context as `ledgersg_app` exposes any org's rows (1,333 audit rows · 27
> documents · 18 journal entries measured under a rolled-back probe) — the caller-settable-GUC ground
> truth every tenant table's SELECT policy carries; registered as the reviewed architectural limit (no
> API endpoint reads `audit.event_log`; a DB-layer closure would need per-table SECURITY DEFINER read
> functions — a migration-weight change with no current consumer). Zero API/frontend/schema changes.
> See `docs/REMEDIATION_PLAN_2026-12-01_P67.md`.
> **P66 note**: the dead rate-limit security matrix — test-layer only, no production code, no schema
> change (the v1.2.4 §19 surface is untouched). The suite's `5 skipped` hid 4 never-executing tests
> (all dead-skipped since their writing, every defect proven live in session 152): the register 5/hour
> and login 10/min rate-limit tests were hard-skipped "Requires Redis" while Redis is the testing
> cache backend itself AND the CI redis:7 service — both PASS once actually run; the DRF
> banking-throttle test was NEVER-runnable (a nonexistent URL, a pre-constraint-era BankAccount
> payload, and the never-could-pass root cause: DRF binds BOTH `throttle_classes` [views.py:111]
> and `THROTTLE_RATES` [throttling.py] as IMPORT-TIME class attributes, so
> `override_settings(REST_FRAMEWORK=...)` can never rebind them — the fix monkeypatches BOTH via
> pytest.MonkeyPatch + flushes the counters, which persist in the shared Redis db1 with TTL = the
> window, measured 3586s for the register 5/hour key); the trial-balance contract test carried a
> STALE skip (its documented `coa.account_balance` view dependency was retired in P0/A-3; the
> body passes unchanged). Standing gate `tests/security/test_no_dead_skips_p66.py` (the AST walk:
> no unconditional `@pytest.mark.skip` may land again — RED 4-finding → GREEN 6/6). The suite
> moves 1219P/5S → 1229P/1S (the only remaining skip is the registered H-08 deferral), two
> consecutive runs — the cross-run isolation proof. M2: the registered auth-provider-session flake
> closed (the six `waitFor` calls moved to the file's own `{timeout: 3000}` convention).
> M3: the corpus truth pass + the screenshots 480–487. Zero API/frontend/schema changes. See
> `docs/REMEDIATION_PLAN_2026-12-01_P66.md`.
> **P65 note**: the audit-log write surface FULLY closed — the schema v1.2.4 §19 SECURITY DEFINER writer.
> Two app-role-reachable shapes remained open under the v1.2.3 §18 scoping (both proven live as
> ledgersg_app, session 150): the NULL-org noise forgery (a direct INSERT with an arbitrary
> action/entity/payload landed, row id 716) and the context-setting bypass (set_config + a
> matching INSERT satisfied the scoped policy itself — its ground truth is caller-controllable).
> The fix: `audit.append_event` (SECURITY DEFINER, the log_change search_path discipline) is the
> ONLY INSERT path, with the org DERIVED from a live whitelisted subject row — the audited entity
> itself (or the bank_account/payment anchor for the import-batch and post-delete shapes), the
> acting user's default membership for the LOGIN/LOGOUT auth shape — never a caller-supplied
> parameter, never the tenant context; the INSERT policy is DROPPED (direct INSERT denied for
> every non-superuser shape); the emission layer migrates to the `AuditEventLog.emit` helper (the
> 11 ORM sites; `_emit_auth_audit` sheds the P64 SET LOCAL machinery). Standing gate
> `tests/security/test_audit_log_secdef_writers_p65.py` (RED 9/11 → GREEN 11/11) + the live
> proofs (both forgeries REJECTED as ledgersg_app; a live login on :8001 lands its LOGIN row
> with the org through the definer path; rls_smoke 13/13; the suite 1219P/5S). Zero API/frontend
> changes. See `docs/REMEDIATION_PLAN_2026-12-01_P65.md`.
> **P64 note**: the audit-log INSERT forgery surface — the schema v1.2.3 §18 scoping.
> The audit.event_log INSERT policy was WITH CHECK (TRUE) — the runtime role could
> fabricate audit rows for ANY org (proven live as ledgersg_app, session 148); and
> the ORM's INSERT ... RETURNING read is governed by the SELECT policy, so pre-org
> LOGIN/LOGOUT rows never landed in production under the app role (silently
> swallowed — the suite ran as the superuser and never saw it). The fix: the §18
> idempotent block (the scoped INSERT + SELECT policies preserving the two
> legitimate shapes) + the _emit_auth_audit tenant-context fix + the standing
> pytest gate (tests/security/test_audit_log_insert_policy_p64.py, RED 4/7 →
> GREEN 7/7) + the live proofs (forgery rejected; a live login on :8001 lands
> its row; rls_smoke 13/13). Zero API/frontend changes. See
> `docs/REMEDIATION_PLAN_2026-12-01_P64.md`.
> **P63 note**: the gates that never ran in CI + the installer's partial-survival hole.
> `scripts/p62-probe-test-db-contract.py` (the P62 "standing probe" — the test-DB contract
> pin) was referenced by ci.yml's version comment and DEPLOYMENT §7 but executed by NO CI
> job — the exact P59 class; the `backend-tests` job now RUNS it after the install step
> (it needs no database), pinned by the new wiring probe `scripts/p63-probe-gate-wiring.py`
> (a REAL YAML walk — RED 1/4 pre-fix → 4/4). And `docs/setup_pg_z.sh`'s extraction guard
> checked only the initdb binary — a partially-survived `pg/root` (initdb present, share
> tree gone — the fifth recycle's actual shape) skipped the idempotent re-extraction and
> died at `pg_ctl start` (`FATAL: could not open directory .../timezonesets`, proven live);
> the guard now requires BOTH sides (the binary AND the `timezonesets` share sentinel —
> proven by staged simulation: sentinel aside → re-extract → ready → stop/start cycle
> green). DEPLOYMENT §3 documents the partial-root recovery. Zero API/schema/frontend
> changes. See `docs/REMEDIATION_PLAN_2026-11-30_P63.md`.
> **P62 note**: the bare-pytest dev-DB destruction — the `.env` DB_NAME leak into the testing
> settings + the guard that lived only in the Makefile. A bare `pytest` (no flags) on any host
> with `apps/backend/.env` present: decouple's `AutoConfig` walk (up from `config/settings/`,
> stopping at the FIRST `.env`) leaked the dev `DB_NAME=ledgersg_dev` into
> `config/settings/testing.py`'s `TEST.NAME` — pytest-django's default `create_test_db` then
> DROPPED and recreated the dev database empty, and without `--no-migrations` migrated a
> 2-table shell (`django_migrations` + `django_content_type` into `core`) — proven by
> execution twice (7F/189P/1022E; the dev DB at 2 tables; every auth endpoint 500ing). The
> local suite had ALSO silently run against `ledgersg_dev` through the same leak for 60+
> sessions (green only because the dev DB carries the same schema). The fix:
> `testing.py` reads `DB_NAME` from the environment ONLY (`os.environ.get` — the CI env-var
> contract honored identically; the suite targets `test_ledgersg_dev` locally and in CI —
> the documented contract now true everywhere) + `pytest.ini` `addopts` carry
> `--reuse-db --no-migrations` (a bare `pytest` is byte-equivalent to `make test`;
> `--create-db` is the explicit fresh-DB path after a schema change). The probe
> `scripts/p62-probe-test-db-contract.py` (RED → 5/5). DEPLOYMENT §6 gained the ensurepip
> venv prerequisite (the other fresh-host gap). Zero API/schema changes. See
> `docs/REMEDIATION_PLAN_2026-11-30_P62.md`.
> **P57 note**: the typing gate + the cross-universe cache truth: the mypy ratchet (`scripts/mypy_ratchet.py` + `make lint-mypy` + the CI step) pins the strict-mode production-scope mass at **860** (measured 898 this sprint; the config/ tree annotation-clean — the first slice; the pin may only move DOWN), with the documented `pyproject.toml` suppressions carrying the two contract-shaped classes (the un-stubbed imports; the split-settings star-import pass-through). The compactor's dashboard-cache invalidation now sweeps **both dev Redis universes** (db 0 and db 1 — the runserver convention vs the settings default) so the post-compaction mirror holds regardless of which REDIS_URL the server runs under. Zero API/schema changes.
> **P56 note**: the cold-reload silence (the registered INFO-45-1, closed eleven sprints after its registration): the boot's cold-reload sequence is now **refresh-first** — when the session_hint evidence exists but the in-memory access token is gone (every full page reload — the token is never persisted, the zero-JWT-exposure mandate: zero exposure at rest; the honest blast radius — a 15-minute in-memory window for the access token vs the 7-day revocable refresh session — is stated in docs/TOKEN_THEFT_RUNBOOK.md, the P117 token-theft runbook), `fetchWithAuth` pre-refreshes before firing, so `/auth/me/` carries a fresh token instead of eating a 401 (measured: 2 noisy 401s per StrictMode double-mounted boot → 0; 38 requests → 35). The `sessionKnownDead` flag (reset by `setAccessToken` AND `clearAuth`) keeps the dead-session path at exactly one refresh POST. The first production `src/` change since P44 — exactly one file, `src/lib/api-client.ts`; the tests moved with the contract (vitest 783/93 files, e2e 49). Zero production source files beyond it — see `docs/REMEDIATION_PLAN_2026-11-30_P56.md`.
> **P61 note**: the ratchet's last false green — the no-mypy interpreter. Running the mypy
> ratchet under an interpreter that cannot import mypy printed "RATCHET OK — 0/859" and exited 0
> (`python -m mypy` with no module: rc=1, "No module named mypy" on stderr, ZERO stdout — the
> P58-C2 crash guard `rc not in (0,1)` does not catch it; 0 error lines <= the pin passed). The
> fix: an rc=1 run with ZERO ` error: ` lines is a hard FAIL (a real rc=1 from this strict
> config ALWAYS carries findings — the pin is 859 of them) + the latent NameError (the
> unbound `exc`) closed + the probe's S4 (the no-mypy interpreter fails loud — 4/4). Plus the
> scripts-tree E501 register to 0 (~27 genuine lines; the wrap scripts' data pairs noqa'd),
> `make lint-scripts` now gating E501/S110/SIM105/F541, and the N818 decision (keep
> `LedgerSGException` — the documented noqa; **ruff production 0**). See
> `docs/REMEDIATION_PLAN_2026-11-30_P61.md`.
>
> **P60 note**: the truth-completion sprint — P59's own shipped tsc regression caught (the unused
> `@ts-expect-error` in the vitest compiled-CSS companion — Tailwind 4.2.1 DOES ship types for
> `compile()`, so the directive was unused and `tsc --noEmit` failed TS2578; the P59 session ran
> vitest + eslint on the new file but never re-ran the tsc gate after the diff — the CI frontend
> job would have failed on the next push; deleted, tsc 0 restored) + the missing P59 report written
> + the tests-tree E501 register closed (76 → 0 — ruff E501 is 0 across the WHOLE tree: production
> 37 by P59, tests 76 by P60) + the docs truth pass (README/CLAUDE/AGENTS/PAD/SKILL/ci.yml/
> DEPLOYMENT/API guide). Zero production source files in the diff — see
> `docs/REMEDIATION_PLAN_2026-11-30_P60.md`.
>
> **P59 note**: the CI blind spot — the mobile-nav contract (the Tailwind v4 `translate` transition,
> the visibility trap, the overlay, Escape, the desktop band) only ever ran against a live dev
> stack (`mobile-nav.spec.ts` skips without E2E_API_URL; the CI e2e subset ran the 11 no-backend
> files only). The new `e2e/mobile-nav-ci.spec.ts` route-mocks the auth trio (the faithful
> fixtures + the `session_hint` cookie + the real metrics shape), logs in through the REAL UI with
> NO backend, and asserts the compiled CSS — **the no-backend CI set is now 15 tests; the live
> e2e:full 53/53**. Plus the vitest compiled-CSS companion (the real Tailwind `compile()` engine),
> `make lint-scripts` (scripts/ joins the lint gates — 43 findings → 0), the E501 production batch
> (37 → 0), the S110 polish (4 → 0, fail-closed postures unchanged), and the mypy shrink
> (860 → **859**). Zero production source files in the diff — see
> `docs/REMEDIATION_PLAN_2026-11-30_P59.md` + `docs/REMEDIATION_2026-11-30_P59_REPORT.md`.
>
> **P55 note**: the substrate-reset entry point (the registered INFO-54-1, closed one sprint after its registration): the compactor + the GC + the session-40 bootstrap composed into ONE GATED command — the repo's first root `Makefile` (`make substrate-reset` / `-full`) + `scripts/reset_substrate.py` (the GC → the compactor → the VERIFICATION: the canonical 12 with exact numbers, 0 payments, raw 1635.00 / netted 1417.00, the probe set at 0 — exit 1 on any mismatch; `--full` prepends the idempotent bootstrap, the full path idempotent over its own recovery). The standing gate `scripts/p55-probe-substrate-reset.js` pins the cycle (S1 the deterministic drift via the p47 probe → one command → the canonical + zero; S2 the full-path idempotence + the p53 compacted-substrate journeys + the final reset). Zero production source files in the diff — see `docs/REMEDIATION_PLAN_2026-11-30_P55.md`.
> **P54 note**: the probe-org GC — the scratch substrate's own compaction (the registered INFO-53-1, closed one sprint after its registration): the p50/p51/p52 standing-gate probes mint per-run users+orgs (`@ledgersg.example.sg`, the self-announcing signature), measured at 33 users / 33 orgs / 1234 documents / 300 journal entries (67% of the DB's users); the new `scripts/gc_probe_orgs.py` collects it (the signature-based, transaction-wrapped, idempotent reset, 15,597 rows on the first collection), and the new standing gate `scripts/p54-probe-probe-org-gc.js` pins the cycle (S1 measure/collect/assert/idempotence/demo-intact; S2 the REAL p52 probe re-run green on the GC'd DB; run twice, the second collecting the first's fresh mints). The GC speaks the DB's own guards: the PROTECT web (memberships → roles → orgs → users), `chk_reversal_consistency` (the two-phase JE delete), and the line-immutability trigger (bypassed surgically inside the atomic block, re-armed before commit) — zero production source files in the diff — see `docs/REMEDIATION_PLAN_2026-11-30_P54.md`.
> **P53 note**: the substrate-compaction contract — the demo book's canonical story is a named, restorable state, pinned by the new standing gate `scripts/p53-probe-substrate-compaction.js` + the new compactor `scripts/compact_demo_substrate.py` (the signature-based, FK-safe, idempotent reset: the e2e journeys' documents carry e2e-prefixed line descriptions, the canonical rows carry the bootstrap's "Demo substrate" descriptions; the ledger's line-immutability trigger surgically bypassed inside the atomic block and re-armed before commit; the dashboard cache invalidated post-delete). The canonical contract: 12 documents, 1635.00 raw / 1417.00 netted outstanding, 0 payments — the drift measured at 45 documents / 26 payments on the base tree (the registered INFO-46-2, closed after 7 sprints); the self-healing proof: the marker journeys re-run green on the compacted substrate; `e2e:full` green on it too (the fresh-substrate proof) — zero production source files in the diff — see `docs/REMEDIATION_PLAN_2026-11-30_P53.md`.
> **P52 note**: the full-set contract — every contract-bearing pick now sees the COMPLETE state, never a bounded subset, execution-proven by the new standing gate `scripts/p52-probe-full-set-contract.js` (2 beyond-the-bound scratch-org states, both broken on the base tree, both green on the unbounded queries): the p11 e2e helper's credit-note query dropped its `limit=200` (a 210-CN org's oldest invoice — its credits beyond row 200 — passed the bounded map and the CN creation died the cumulative-cap 400), the bootstrap script's two pick queries dropped their `limit=100` (a 101-CN org's border-credited invoice passed the map at exactly 218.00 of fake headroom → the 400 → exit 1 — the recovery contract broken), and the p47/p48 standing probes' reads went unbounded (the sibling seams — a probe that verifies over a subset can pass green over a broken state); the fix is the additive full-set mode (no `limit` param — the COMPLETE filtered set, the API's own documented back-compat shape); the GREEN gate is the probe 2/2 + e2e:full 48/48 — zero production source files in the diff — see `docs/REMEDIATION_PLAN_2026-11-30_P52.md`.
> **P51 note**: the e2e-helper contract completion — the p11 ensureDemoActivity helper now speaks the contracts the P49/P50 sprints taught the bootstrap script, execution-proven by the new standing gate `scripts/p51-probe-e2e-helper-contracts.js` (2 scratch-org states, both broken on the base tree for distinct named reasons, both green on the remediated helper): the `postedInv` pick subtracts each candidate invoice's non-VOID credited total (DRAFT credit notes count against the P14/H-4 cumulative cap's headroom — executed: a fully-credited 1090.00 invoice passed the amount_paid-only predicate and the helper's 272.50 CN creation died 400 "Cumulative credit (1362.50) exceeds the original invoice total (1090.00)"; the P50/M2 cap-aware pick mirrored, the registered INFO-50-1 closed); the F5 return-creation id rides the P21/BE-M6 LIST envelope's `results[0]` (the pre-P51 extraction read `data[0]` — a key the response never carried — and THREW TypeError on any fresh-database run, masked since P21 only because the §9 bootstrap pre-creates the return; the P50/M6 mask class closed at its last known sibling, now loud); plus M3 — the run-stability pair caught mid-sprint by the sprint's own two-run methodology: the banking settle test's first-outstanding-row picker settled the quotes journey's SGT-dated converted marker invoice on the second consecutive run (the convert flow stamps timezone.localdate() — one day ahead of the UTC-stamped helper invoice in the 16:00-24:00 UTC window, so it sorts first by -issue_date), breaking the quotes P44 receive-dialog block in the same run; fixed by pinning the banking row to its own helper invoice (through the list's server-side search) + the quotes marker-substrate no-outstanding self-healing; the GREEN gate is TWO consecutive e2e:full runs at 48/48 — the multi-run stability the single-run cold-start gate structurally never exercised — zero production source files in the diff — see `docs/REMEDIATION_PLAN_2026-11-30_P51.md`.
> **P50 note**: the substrate-contract completion — the bootstrap's guards now speak the substrate contract on every re-run state, execution-proven by the new standing gate `scripts/p50-probe-substrate-contract.js` (3 scratch-org recovery states, all 3 broken on the base tree for distinct named reasons, all 3 green on the remediated script): the step-4b guard counts APPROVED credit notes (never \"any row\" — executed: a VOID-only-CN org re-ran the script to a GREEN \"reused: 1 existing\" echo while ZERO APPROVED CNs existed), the step-4a pick is cap-aware (total_incl − Σ non-VOID CN total_incl ≥ 218.00 — the backend's own P14/H-4 formula; the registered INFO-49-1 closed), and the CN's contact derives from the picked invoice's own contact_id (the E2E-P49-M2 fix mirrored); the M4 loud-failure completion caught two latent defects on its first executed run — the contact-profile PATCH's Peppol ID was never valid (019234 → 0195:519234567K — the §9 step-3 truthful profile never landed on any fresh host) and the F5 return-creation id extraction read the wrong envelope (the LIST envelope — the §9 step-5 compute never ran; the return stayed DRAFT forever; now results[0].id + the COMPUTED assertion); plus M7 — the P47 probe's UTC `today` lagged the server's org-local date (TIME_ZONE Asia/Singapore) in the 16:00-24:00 UTC window (the probe now computes the SGT date) — the GREEN gate is the cold-start path re-walked (the dev DB wiped → the schema reloaded → the FIXED bootstrap with every echo a proven state → the substrate asserted: CN-00001 APPROVED 218.00, the truthful profile landed, the F5 return COMPUTED → e2e:full 48/48 first-run) — zero production source files in the diff — see `docs/REMEDIATION_PLAN_2026-11-30_P50.md`.\n"
> **P49 note**: the fresh-host substrate truth — the demo-substrate bootstrap script's documents queries spoke a filter param the API does not read (`?document_type=` where the documents view reads `type` — the API guide's documented contract), so on a fresh host the CN_COUNT guard counted ALL documents (13 ≠ 0), the CN-creation block was skipped entirely (its success echo masking the skip), and the substrate shipped WITHOUT its APPROVED credit note — the p11 e2e trio failed 45/48 on every cold start while every accumulated-substrate run stayed green (the INFO-46-2 mask, 25+ sessions); fixed: the 4 script sites speak `?type=` + the CN creation/approve fail LOUD (the P25 convention) + the p11 e2e helper derives the CN's contact from its original invoice's own contact_id (the P14/H-4 same-contact rule); the GREEN gate is the cold-start path re-walked end to end (the dev DB wiped → the v1.2.2 schema reloaded → the FIXED bootstrap → the substrate asserted through the API → e2e:full 48/48 first-run) — zero production source files in the diff; the DEPLOYMENT §11 checklist gains the substrate assertion one-liner — see `docs/REMEDIATION_PLAN_2026-11-29_P49.md`.
> **P48 note**: the posting-basis truth — the creation-recognition double-post fixed (a payment created WITH partial allocations posts its allocated slice's AR/AP leg exactly ONCE: the create-payload allocations' leg is posted at creation, and the follow-on allocate() call inside create_*_with_allocations no longer posts a spurious clearing for the same slice — execution-proven on the base tree: a 100.00 payment with 40.00 allocated posted 2 entries, AR net −80.00 (should be −40.00), 2510 net +20.00 (should be +60.00), silently, on the receive/make-payment forms' own inline-allocation path; live-proven fixed by scripts/p48-probe-posting-basis.js) + the FX-basis consistency (every posting leg in the BASE currency — the initial-allocated total, the allocate clearing bound, and the unallocate released slice all convert through the PaymentAllocation.base_allocated_amount formula; at exchange_rate != 1 the pre-P48 code posted cross-currency amounts) + the unallocate recognition (the release path returns the creation-backed slice — the return bound derives from the entry identity R + S = base_amount; the old-model shape keeps returning 0, the P47 compat contract preserved) — see `docs/REMEDIATION_PLAN_2026-11-29_P48.md`.
> **P47 note**: the AR-reconciliation truth — the credit-note netting (the P8 allocation-model decision shipped as per-document netting: each approved CN's unapplied amount nets against ITS original invoice in the aged AR/AP + the dashboard's outstanding figures, the original's own bucket, floored at 0 per invoice, as-at-bounded, both sides symmetric — the control account and the per-invoice subledger finally agree) + the deposit-based payment posting (an unallocated payment's remainder posts to 2510 Deposits Received / 1410 Deposits Paid, never the AR/AP control account; allocate() posts the deposit clearing, unallocate() the return, void() reverses the whole entry set; an old-model payment derives deposit balance 0 and keeps its old semantics) + the e2e self-sufficiency fix (the credit-notes journey's own find-or-create DRAFT CN pinned through the list's search — robust against the accumulated VOID rows) — see `docs/REMEDIATION_PLAN_2026-11-29_P47.md`.
> **P46 note**: the green-gate-over-a-broken-state truth — the e2e marker-reuse contract fixed (both marker lookups — the P41 quotes journey + the P45 credit-notes journey — keyed on `reference`, a field the documents-list rows never return, so every e2e:full run minted a new APPROVED marker invoice + quote pair forever; now keyed on a dedicated marker contact + the list's own documented filters, provable by `scripts/p46-probe-marker-reuse.js` across two consecutive journey runs) + the credit-line pre-copy (the credit-note form's opt-in "Copy lines from {original}" button — the P45 register's own "suggested next": the normalized Decimal.toString() mapping, the live total via useWatch, the disabled-after-copy contract) — see `docs/REMEDIATION_PLAN_2026-11-29_P46.md`.
> **P44 note**: the visible-list-is-the-allocator truth — the receive-payment form's URL `?document=` prefill no longer seeds an INVISIBLE allocation that rides the submit (the banking deep link seeded the allocation straight into the form's state, bypassing the only surface a user can see or edit allocations through — the AllocationSection's visible rows; live-proven: a crafted URL carrying an APPROVED quote id flipped the quote PAID through an allocation invisible in a list rendering only the contact's outstanding invoices; now the AllocationSection guard prunes allocations its own visible open-documents list does not carry — one seam closing the non-invoice, non-outstanding, and cross-contact classes for both payment forms, the valid deep-link prefill untouched) — see `docs/REMEDIATION_PLAN_2026-11-29_P44.md`.
> **P43 note**: the route-is-not-the-type truth — the document detail's quote branch derives from the RESPONSE's own `document_type`, not the route `variant` (the P40 `isCreditNote` pattern applied to the oldest branch; a quote pasted under `/invoices/{id}` previously rendered INVOICE framing with the P42 Send gate, the P38 InvoiceNow gate, and the P41 Record-Payment invisible-allocation chain all re-opened at once — live-proven incl. the executed money chain that flipped the quote PAID while its converted invoice stayed un-netted; now the wrong route self-corrects: the document's own type drives the framing, the gates, and the badges on every route) — see `docs/REMEDIATION_PLAN_2026-11-29_P43.md`.
> **P42 note**: the send-affordance truth — the email Send button's UI gate now mirrors the P39 backend contract exactly (`canSend`: `!isQuote && ["APPROVED", "PARTIALLY_PAID", "PAID"].includes(status) && contact.email` — the pre-P42 gate had rendered the button ENABLED on every quote [the convert flow marks every converted quote APPROVED — the exact status the button enabled] and on the SENT/OVERDUE statuses the backend refuses with a 400; the P39 plan's inline quote of the line claimed a `!isQuote` that never existed, a transcription error the register carried as fact for three sprints), the send-email success toast renders the response's own type-true `message` (the `SendEmailResponse` envelope — the pre-P42 `Invoice` annotation was a type lie), and the quote variant carries the PDF's own "Quote To" label — see `docs/REMEDIATION_PLAN_2026-11-29_P42.md`.
> **P41 note**: the workflow-affordance truth — the Record Payment CTA retired from credit notes (the receive-payment form's allocation list shows only invoices, so the CN prefill rode the submit as an invisible allocation), the quote detail's linked "Invoice INV-…" converted-invoice badge (aria-label "Converted invoice …"), and the quote variant's loading/guard noun costumes.
> **P40 note**: the credit-note web presentation truth — the document detail response now carries the nested `related_document` {id, document_number, issue_date} (the operator surface finally sees the original-invoice reference the customer-facing PDF has carried since P37; `get_document` select_relateds the FK so the reference rides the detail SELECT), the credit-note payment state carries its own vocabulary (Amount Applied / Amount Unapplied, neutral styling — the invoice path byte-identical), the invoices list carries a type filter (the credit-note entry path that never existed — the default view byte-identical to the P9/C-2 lockout), and the void dialog's noun derives from the document type — see `docs/REMEDIATION_PLAN_2026-11-29_P40.md`.
> **P38 note**: the credit-note InvoiceNow gates — both workflow entry points (send-invoicenow's type gate + approve_document's auto-transmit condition) widened to the outbound transmittable set {SALES_INVOICE, SALES_CREDIT_NOTE} while the quotes + inbound PURCHASE_* types stay refused; verified live: the real demo credit note queues 200/QUEUED. + the Celery web-process wiring — the canonical `from .celery import app as celery_app` import in `config/__init__.py` (the pre-P38 empty package left every WSGI-process @shared_task on Celery's DEFAULT amqp app: the first real queue_task dispatch 500'd) — see `docs/REMEDIATION_PLAN_2026-11-28_P38.md`.
>
> **P37 note**: the credit-note reference truth — the original-invoice reference (the IBG-03 group) wired through every presentation layer: the mapper threads the DB's related_document (guaranteed since P14), the generator emits cac:BillingReference/cac:InvoiceDocumentReference (number + issue date) in the UBL position, the XSDs declare the shape, BR-SG-07 pins the presence floor on every CreditNote root, the PDF renders the reference block under a CREDIT NOTE heading, and the reason note rides as cbc:Note (the BR-111-GST-SG surface) — see `docs/REMEDIATION_PLAN_2026-11-28_P37.md`.
>
> **P36 note**: the Peppol arithmetic truth — the BR-CO calculation rules wired into the Schematron layer above the P35 currency rules (a tampered-total document previously validated clean: the XSD checks structure, the P35 rules check currency consistency, but nothing checked that the totals agree with the lines; now BR-CO-10 [Σ lines == LineExtensionAmount], BR-CO-13 [TaxExclusive == LineExtension], BR-CO-15 [TaxInclusive == TaxExclusive + TaxAmount], BR-CO-16 [Payable == TaxInclusive − Prepaid], BR-CO-14 [TaxTotal == Σ subtotals], BR-CO-17 [the rate math with the per-line-rounding-sound bound]) + the tax-currency truth (the TaxCurrencyCode hardcode retired — the mapper carries the document currency, the element emitted only when different) + the Percent truth (the Decimal-formatted tax rate) — see `docs/REMEDIATION_PLAN_2026-11-28_P36.md`.
>
> **P35 note**: the Peppol business-rule truth — the Schematron layer above the now-real XSD wired for real (the .sch corrected to the true ISO dsdl namespace + the xslt binding with a five-rule deterministic XPath 1.0 set — the BR-SG-06 amount-currencyID consistency rule pinning the P33 truth — plus the fail-closed load posture; `is_valid` folds both error lists) + the transmission failure-path truth (the shape-tolerant error join: a schema-invalid document now reports VALIDATION_ERROR with the real messages, not an INTERNAL_ERROR TypeError) — see `docs/REMEDIATION_PLAN_2026-11-28_P35.md`.
>
> **P33 note**: the currency-truth closure — the Peppol amount-currencyID thread (every amount element in the InvoiceNow UBL now carries the document currency; a non-SGD document previously transmitted a header that disagreed with its own amounts), the financial-reports denomination (the three report responses read org.base_currency), and the account-balance currency (the account's own field) — see `docs/REMEDIATION_PLAN_2026-11-28_P33.md`.
>
> **P30 note**: the ruff mechanical closure + the fourth-surface walk completion — the registered 928-finding production batch's mechanical classes closed 650 → 0 (whitespace ×378, import order ×122, unused imports ×121 across 51 files, the Django split-settings star imports ×29 documented via per-file-ignores — the pass-through contract; `ruff check --fix` now SAFE); the reconcile/unreconcile responses now JOIN bank_account instead of walking it (byte-identical payloads, 2 new query-count gates + the live round-trip); the mechanical-class lint ratchet (`make lint-mechanical` + the CI step) — see `docs/REMEDIATION_PLAN_2026-11-28_P30.md`.
> **P29 note**: the detail-view N+1 closure — the three detail seams (document detail, journal entry detail, payment detail) fetched their row with a plain `.get()` while the serializers walked the related FKs per line / per related object (a 5-line invoice detail paid 14 queries where 3 would do, across 8 serialising call sites incl. the PDF context); now the contact rides the document SELECT, the lines arrive in ONE joined SELECT carrying account + tax_code, the payment joins its related rows — byte-identical payloads, pinned by 3 new query-count gates; plus the per-glob coverage-ratchet raise (all five tiers at their measured floors — the hooks branches floor sat 15 points below the truth — and the NEW src/shared tier, closing the P20 blind spot) — see `docs/REMEDIATION_PLAN_2026-11-28_P29.md`.
> **P28 note**: the SQL-level push-down for the service-driven lists — the four services (contacts, documents [invoices AND quotes], payments, bank transactions) returned materialised Python lists and the views Python-sliced + `len()`-counted, so every 20-row page fetched the ENTIRE filtered set (the P24 envelope paged the response, not the query); now lazy querysets + SQL COUNT(*) + SQL LIMIT/OFFSET, byte-identical envelopes, pinned by 4 new query-level gates; plus the honest coverage-ratchet raise (71/60/68/71 → 73/62/70/73 at the measured floor) and the dev-tier dependency closure (npm audit 0 across dev+prod) — see `docs/REMEDIATION_PLAN_2026-11-28_P28.md`.
> **P27 note**: the pagination state-machine truth — the search-debounce MOUNT-run reset race closed (a page change clicked inside the ~600ms window silently reverted to the cached page 1 — no refetch, no feedback; proven by e2e trace; the page restart now fires only on a debounced VALUE CHANGE), the org-switch offset reset extended to all five P26-paginated surfaces (the P25/FE-L3 render-time pattern), and the banking filter-change offset reset (the filters-prop identity compare + the stable NO_FILTERS default) — 12 new real-hook vitest gates; no backend changes — see `docs/REMEDIATION_PLAN_2026-11-28_P27.md`.
> **P21 note**: the list-envelope unification ({results, count} on every list surface — the pagination prerequisite; the vacuous RLS-isolation assert fixed with it), the InvoiceNow invoicenow_sent_at evidence stamp, the on-commit cache truth (the dashboard + balance invalidations wait for the commit; void_document + manual journal entries now invalidate the dashboard), the bank-account default-flag locks, the ValidateBalance typed-400 body, and the banking a11y batch (the Make-Payment Reference name, the keyboard-reachable CSV import, the loader live regions, the payment-card keyboard contract, the reconcile aria-pressed) + the timezone-safe date helpers — see `docs/REMEDIATION_PLAN_2026-11-27_P21.md`. Carries the P20 state forward:
> **P20 note**: the void/transition/allocate lock completion (void locks its affected documents sorted; transition_status locks + update_fields; allocate pre-locks documents sorted), the CSV import savepoint + magnitude bound, the posting-side balance-cache invalidation, the two a11y Highs (invoice-form Notes/Terms names, the new-page back links), the ContactPicker blur dismissal, the timezone-safe date formatter, the coverage ratchet expanded to the app/providers tiers + raised, the playwright port/locale/timezone/trace pins, and the e2e first-run truth fix (the banking helper is contact-self-sufficient; the one-command §9 bootstrap script ships) — see `docs/REMEDIATION_PLAN_2026-11-27_P20.md`. Carries the P19 state forward:
> **P19 note**: the remove_line truth-gap fix + the contrast debt + the Celery coverage completion — generate_f5/review_return locked with file_return; unallocate/unreconcile/convert/credit-cap/add_line locked; header/archived account posting refused; the three remaining Peppol task bodies under the RLS tenant context + the on-commit dispatch covered + terminal classification for deleted-org tasks; the email status gate (APPROVED invoices only); the bg-success/bg-alert contrast fixes at WCAG AA; `tw-animate-css` imported (the Radix animate utilities that silently compiled to nothing in v4); the genuinely-shared `uenSchema`; schema **v1.2.2** (§15c completion: the ENABLE_ADMIN opt-in tables) — see `docs/REMEDIATION_PLAN_2026-11-27_P19.md`. Carries the P17 state forward: double-reversal / double-void / double-reconcile refused under row locks; tasks dispatch on-commit; the 400-contract sweep; `/admin/` gated; the `STORAGES` manifest migration; the `--color-success` token — see `docs/REMEDIATION_PLAN_2026-11-27_P17.md`
>
> **P16 note**: production truth — the shipped production app could not hydrate under its own static `script-src 'self'` CSP (every page ships non-nonced Next bootstrap scripts); the CSP is now per-request nonce-based via `src/proxy.ts` with the app opted into dynamic rendering, gated by a standalone-build smoke (`scripts/prod-csp-smoke.js`). The Docker/script API entrypoint (`config/settings/service.py`) had silently dropped the tenant/audit/CSP/WhiteNoise middleware — now derived from base and settings-gated. The dedicated allocate endpoint accepts instalments (the shared ALLOCATABLE_STATUSES), the payment row is locked for the cap check, payment create+allocate is one transaction, NaN/Infinity box overrides are refused, the line-total product is bounded to NUMERIC(19,4), the dashboard invalidation key is fixed, org-creation selects the new org (selectOrgById), and the frontend accepts all three ACRA UEN forms. See `docs/REMEDIATION_PLAN_2026-11-26_P16.md`.
>
> **P15 note**: tree repair + P14 completion + the runtime-role gate — the corrupted `2bcb43f0` commit (Payment model destroyed, P14 fixes misplaced) repaired; FILED F5 returns immutable (409), the GST period lock blocks back-posting, credit notes require+cap against the original invoice, allocations capped at the outstanding balance, RLS complete on every tenant table (schema v1.2.0 §17 — the audit log is append-only; `audit.log_change` pins search_path), the full onboarding path verified live as the non-superuser `ledgersg_app` role (13/13 smoke steps), honest ACRA/IRAS identity validators, the line-item 400 contract, NRIC PayNow masking (PDPA), Viewer read-only, XXE-hardened XML, zero known dependency advisories (Django 6.0.10 / DRF 3.18.3 / Next 16.4.6), single-flight token refresh; see `docs/REMEDIATION_PLAN_2026-11-26_P15.md`.
>
> **P14 note**: the statutory + runtime-role sprint (planned 2026-11-25, completed by P15 after the interrupted commit) — see the P15 note above for the shipped state.
>
> **P12 note**: mobile-nav truth & a11y floor — the mobile navigation verified working live at 375/800/1280 with rule-by-rule cascade traces (the `display:flex` computed style is flex-item blockification, NOT a Tailwind v4 bug; the v4 setup is clean), the open menu now behaves as a modal overlay (Escape closes, body scroll locks, focus moves in on open and returns to the trigger on close, Tab cycles within), `data-scroll-behavior=smooth` on `<html>`, the eslint whole-tree register made truthful (79→45; every mechanical class cleared), and `API_CLI_Usage_Guide.md` re-verified live (all documented contracts exercised against the running stack); see `docs/REMEDIATION_2026-11-23_P12_REPORT.md`.
>
> **P11 note**: accounting truth & config honesty — credit notes post REVERSED GL entries and NET in the F5 computation (quotes excluded; pre-P11 a credit note debited the customer's AR), production settings boot (builtin Redis cache, the LOG_DIR env knob, debug_toolbar with one gate), the contacts edit dialog prefills from the DETAIL endpoint and a save persists uen/gst_reg_number/peppol_id, the F5 boxes panel renders computed values (real box keys), the dashboard GST payable equals the F5 net GST (raw chart inputs, single prefixes), typed org-settings PATCH, routing-layer UUID 404s, the audit trail carries request context + LOGIN/LOGOUT emission, CI runs coverage, the Docker path boots, CSP unsafe-* dev-only; see `docs/REMEDIATION_2026-11-23_P11_REPORT.md`.
> **P10 note**: self-serve loop & compliance truth — the registration page ships (org-less accounts route to org creation; the anonymous-401 bounce fixed), the invoice form picks real contacts (no duplicate rows), the GST F5 tab ships the full lifecycle (periods, compute, review, file, amend, deadlines), contacts management, bank-account edit/deactivate, payment allocations visible, fiscal-period open, change password, InvoiceNow settings; the export build retired (standalone only), the coverage gate at the honest floor; rate-limited requests return the 429 contract, UEN collisions are clean 400s; see `docs/REMEDIATION_2026-11-22_P10_REPORT.md`.
> **P9 note**: onboarding & banking truth — organisation creation ships, the payment workflow is real end to end (multipart import, rendered reconciliation matches, contact picker, allocations, Record Payment deep link, bank-account dialog, void/unreconcile corrections), dashboard truth (no invented figures), invoices list typed, seeded accounts filterable, InvoiceNow invoice-only, aged as-at bounded; see `docs/REMEDIATION_2026-11-22_P9_REPORT.md`.
> **P8 note**: reporting truth & quote lifecycle — real financial reports (TB/P&L/BS tie-out), aged AR/AP, real reports + quotes pages, persisted quote conversion, fiscal close preconditions; see `docs/REMEDIATION_2026-11-22_P8_REPORT.md`.
> **P7 note**: API truth & permission hardening — status-transition authorization, routed fiscal endpoints, fail-closed payments, real error messages, working void/send actions; see `docs/REMEDIATION_2026-11-22_P7_REPORT.md`.
> **P5 note**: truth restoration sprint — real InvoiceNow transmission wiring, `amount_paid`/void-reversal accounting integrity, fail-closed control accounts, real dashboard alerts + cache invalidation, repo hygiene; test metrics below reflect the P5 verified counts.
> **Status**: Production Ready ✅
> **Security Score**: 100% (SEC-001/002/003 Remediated)
> **Compliance**: IRAS 2026 (GST F5, InvoiceNow, BCRS)

---

## 📋 Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architectural Principles](#architectural-principles)
3. [System Architecture](#system-architecture)
4. [File Hierarchy & Key Files](#file-hierarchy--key-files)
5. [Frontend Architecture](#frontend-architecture)
6. [Backend Architecture](#backend-architecture)
7. [Database Architecture](#database-architecture)
8. [Security Architecture](#security-architecture)
9. [Developer Handbook](#developer-handbook)
10. [Troubleshooting](#troubleshooting)

---

## Executive Summary

**LedgerSG** is a production-grade, double-entry accounting platform purpose-built for Singapore SMBs. It eliminates the complexity of IRAS compliance through a "SQL-First" design philosophy and a distinctive "Illuminated Carbon" neo-brutalist UI.

### Key Metrics (manifest-pinned)
| Metric | Value | Details |
|--------|-------|---------|
| **Test Coverage** | **7,732 Tests Passing** | 6084 Backend + 1554 Frontend unit + 94 e2e (22 always + 72 backend-gated; 94/94 live-green, deterministic, incl. the fresh-DB first-run proof + the P51 two-consecutive-runs run-stability proof + the P52 full-set pick contract (pinned by the p52 probe) + the P53 compacted-substrate first-run proof (pinned by the p53 probe) + the P54 GC'd-DB proof (pinned by the p54 probe) + the P55 reset-substrate proof (pinned by the p55 probe) + the P40 credit-notes journey with the P45 credit-note creation block + the P46 copy-lines pre-fill block + the P41 converted-link journey with the P43 wrong-route block + the P44 URL-prefill guard block + the P107 breach-clock journeys: the notifiable clock round-trip, the not-notifiable boundary, the settings chip walk + the P108 F5 statutory-notes journeys: the quiet-month flags round-trip + the review gate, the reports-page chip walk) + the 13-step runtime-role smoke |
| **API Surface** | **~86 Leaf Endpoints** | RESTful, JSON-API compliant (mount-counting yields "90+"); every LIST endpoint returns the unified `{results, count}` envelope (P21) with the additive `?limit=&offset=` pagination + next/previous + total-count (P24) |
| **Security** | **Defense-in-Depth** | CSP (env-aware, P13-consolidated), Rate Limiting, RLS, 4-Layer Auth |
| **Database** | **7 Schemas** | 48 domain objects (47 tables + 1 view — the §4 verification census; P286-re-pinned from the stale 45-objects row), Row-Level Security Enforced (158 policies) |
| **Lint Register** | **ESLint 0 errors / 0 warnings (src+e2e) · ruff closed classes 0 (whole tree)** | ESLint clean since P19; the P30 production closure (650 mechanical) + the P31 extension (B904 ×66 chained + the tests tree 221 closed — production 277 → 211, tests 379 → 157) + the P32 dead-code/shadow/suppress closure + the tests-tree residual (production 211 → 148, tests 158 → 73; `make lint-mechanical` + the CI step gate the extended class set over production + tests); the residual semantic findings stay registered; npm audit **0 across dev+prod** |

### Key Metrics correction note (corrected 2026-12-11, P159)
The Key Metrics row and the Test Breakdown table were reconciled to the
corpus manifest this sprint (audit 1's I-01): the pre-P159 Key Metrics row
carried the P145-era **2,753** (2685 backend + 1013 web) while the Test
Breakdown table carried the P57-era **2,026** (779 / 1199 / 48) — two stale
snapshots, neither matching the live manifest. Both now carry the
manifest's numbers, pinned by the `tests/security/test_pad_metric_truth_p159.py`
suite and the standing p84 corpus gate.

### Test Breakdown (corrected 2026-12-11, P159 — the pre-P159 block carried the P57-era 2,026: 779 web / 1199 backend / 48 e2e)
| Suite | Tests | Pass Rate | Framework | Status |
|-------|-------|-----------|-----------|--------|
| **Frontend Unit** | 1554 (195 files) | 100% | Vitest + RTL | ✅ Passing |
| **Backend (pytest)** | 6084 passed / 0 skipped | 100% of run | pytest (the ZERO-SKIP suite) | ✅ Passing |
| **E2E (Playwright)** | 94 (22 always + 72 backend-gated) | 100% live | Playwright | ✅ Passing |
| **Total Passing** | **7,732** | — | Mixed | ✅ Verified |

---

## Architectural Principles

These mandates are non-negotiable. They define the "Soul" of the system.

### 1. SQL-First & Unmanaged Models
*   **The Rule**: The `database_schema.sql` file is the **absolute source of truth**.
*   **The Mechanism**: All Django models are `managed = False`.
*   **The Prohibition**: NEVER run `makemigrations`. Schema changes are manual SQL patches.
*   **Why?**: Ensures strict data integrity, optimal indexing, and prevents ORM-induced performance degradation.

### 2. Service Layer Supremacy
*   **The Rule**: Views are thin controllers; Logic lives in `services/`.
*   **The Pattern**: 
    *   **View**: Deserializes input -> Calls Service -> Serializes output.
    *   **Service**: Validates business rules -> Executes DB atomic transaction -> Returns Domain Object.
*   **Why?**: Decouples business logic from the HTTP transport layer, enabling easy testing and CLI usage.
*   **The ATOMIC_REQUESTS typed-error commit rule** (P159, audit 1's L-10): `ATOMIC_REQUESTS=True` opens ONE transaction per request and the custom exception handler returns a NORMAL `Response` for every handled `LedgerSGException` — so the request transaction **COMMITS** on every typed domain error (the refusal is a 4xx, not a rollback). That is intentional for the lockout counters (the failed-attempt stamp MUST survive the 401), but it means a service that WRITES and then raises a typed refusal OUTSIDE its own `transaction.atomic()` leaves the caller's partial state committed behind the refusal. The obligation: wrap the write+raise pair in its own `transaction.atomic()` (the pair dies together), or — when the commit IS the intent (the lockout-counter class) — mark the write line with `# atomic-commit-intent: <why>` (the documented escape hatch). The standing regression gate: `python3 scripts/atomic_error_lint_p159.py --check` (walks every service module; the tests/security/test_atomic_request_typed_error_rule_p159.py suite pins it).

### 3. Financial Precision
*   **The Rule**: `NUMERIC(19,4)` for everything (schema v1.1.0 — widened from the original 10,4 so ≥ S$1M amounts, above the GST registration threshold, cannot overflow).
*   **The Prohibition**: **NO FLOATS.** All Python math must use `common.decimal_utils.money()`.
*   **Why?**: Floating point errors are unacceptable in accounting.

### 4. Defense-in-Depth Security
* **The Rule**: Security at every layer.
* **Layers**:
1. **Frontend**: AuthProvider Redirects.
2. **Network**: CSP Headers & Rate Limiting.
3. **Application**: JWT Validation.
4. **Database**: Row-Level Security (RLS) policies.

### 5. JWT Handling (the precise invariant)
* **The Rule** (P85/F-09 rewording — the audit's claim-precision fix): **no
  persistent token storage; the refresh token is never handled by JavaScript.**
  The access token lives in the api-client module's memory by design
  (ephemeral, lost on reload — the trade for never persisting it);
  login/refresh response bodies carry the token pair because API clients
  (the CLI, integrations) need it — browser JS receives it transiently and
  never stores it. The earlier "Browser JavaScript must NEVER have access
  to JWT tokens" wording overstated the invariant the implementation
  actually provides.
* **Implementation** (P4-verified):
  * Access token held in **api-client module memory only** — never localStorage/sessionStorage — and attached as `Authorization: Bearer <token>`
  * Refresh token set by the backend as an **HttpOnly cookie** (`Path=/api/v1/auth/`, SameSite=Lax, Secure=!DEBUG) — login/register set it, refresh rotates it (with blacklist), logout/change-password expire it
  * A non-secret, JS-readable `session_hint` marker cookie gates client refresh attempts; the refresh token itself is never touched by JavaScript
* **Why?**: Prevents XSS attacks from stealing authentication tokens.

### 6. Multi-Tenancy via RLS
* **The Rule**: Every request must set PostgreSQL session variables.
* **Implementation**: `TenantContextMiddleware` executes:
```sql
SET LOCAL app.current_org_id = '<org_uuid>';
SET LOCAL app.current_user_id = '<user_uuid>';
```
* **Why?**: All queries automatically filtered to current organisation, preventing cross-tenant data access.

### 7. TDD Culture
* **The Rule**: All new features follow RED → GREEN → REFACTOR.
* **Process**:
1. **RED**: Write failing test first
2. **GREEN**: Implement minimal code to pass test
3. **REFACTOR**: Optimize code while keeping tests green
* **Why?**: Ensures comprehensive test coverage, prevents regressions, and documents expected behavior.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client ["Client Layer (Next.js 16)"]
        UI[React 19 UI]
        Zustand[Zustand Store]
        Query[TanStack Query]
        NextServer[Next.js Server Components]
    end

    subgraph Security ["Security Perimeter"]
        CSP[CSP Headers]
        RL[Rate Limiting]
        WAF[WAF / Proxy]
    end

    subgraph Backend ["Backend Layer (Django 6)"]
        DRF[DRF Views]
        Auth[JWT Auth]
        Service[Service Layer]
        Celery[Celery Workers]
    end

    subgraph Data ["Data Layer (PostgreSQL 17)"]
        Schemas[(7 Domain Schemas)]
        RLS[Row-Level Security]
        Redis[Redis Cache]
    end

    UI -->|Interactivity| Zustand
    UI -->|Data Fetch| Query
    Query -->|API Calls| NextServer
    NextServer -->|HTTPS + JWT| WAF
    WAF --> RL
    RL --> DRF
    DRF -->|Auth| Auth
    DRF -->|Logic| Service
    Service -->|Async| Celery
    Service -->|SQL| Schemas
    Schemas -->|Enforce| RLS
    Service -->|Cache| Redis
    Celery -->|Write| Schemas

    style Client fill:#1a1a1a,stroke:#00E585,stroke-width:2px,color:#fff
    style Backend fill:#1a1a1a,stroke:#3b82f6,stroke-width:2px,color:#fff
    style Data fill:#1a1a1a,stroke:#f59e0b,stroke-width:2px,color:#fff
```

---

## File Hierarchy & Key Files

```text
ledgersg/   (repo root — clone anywhere; the P13-era absolute path is retired)
├── apps/
│   ├── backend/                  # Django 6.0.11 Project
│   │   ├── apps/                 # Domain Modules
│   │   │   ├── banking/          # Bank Accounts, Payments, Recon
│   │   │   ├── coa/              # Chart of Accounts
│   │   │   ├── core/             # Org, User, Auth, RLS Middleware
│   │   │   ├── gst/              # Tax Codes, F5 Returns
│   │   │   ├── invoicing/        # Invoices, Credit Notes
│   │   │   ├── journal/          # General Ledger (Double Entry)
│   │   │   ├── peppol/           # InvoiceNow Integration
│   │   │   └── reporting/        # Dashboard & Financial Reports
│   │   ├── common/               # Shared Utilities (Money, Base Models)
│   │   │   ├── middleware/       # CRITICAL: tenant_context.py
│   │   │   └── decimal_utils.py  # CRITICAL: money() function
│   │   ├── config/               # Settings (Base, Dev, Prod)
│   │   ├── database_schema.sql   # ★ SOURCE OF TRUTH ★
│   │   └── manage.py
│   └── web/                      # Next.js 16.4.6 Project
│       ├── src/
│       │   ├── app/              # App Router (Pages & Layouts)
│       │   ├── components/       # Shadcn/Radix UI Components
│       │   ├── hooks/            # Custom React Hooks
│ │ ├── lib/ # Utilities
│ │ │ ├── api-client.ts # Typed API Client (client-side)
│ │ │ ├── gst-engine.ts # GST calculation engine
│ │ │ ├── utils.ts # Utility functions
│ │ ├── providers/ # Context Providers (Auth, Theme)
│       │   └── shared/           # Zod Schemas & Types
│       ├── public/
│       ├── next.config.ts
│       └── proxy.ts              # Per-request nonce CSP (Next 16 proxy,
                                    # ex-middleware; static headers in next.config.ts)
├── docker/                       # Container Configuration
├── docs/                         # Documentation
├── ACCOMPLISHMENTS.md            # Progress Tracker (ARCHIVED 2026-03)
├── AGENT_BRIEF.md                # Developer Guidelines (ARCHIVED 2026-03)
└── GEMINI.md                     # AI Persona & Mandates
```

---

## Frontend Architecture

**Stack**: Next.js 16.4.6 (App Router), React 19, Tailwind 4, Shadcn/Radix UI.

### Authentication Flow
1.  **Initial Load**: `AuthProvider` calls `/api/v1/auth/me/`.
    *   Success: Sets `user` and `organisations` context.
    *   Failure (401): Redirects to `/login`.
2.  **Protected Routes**: `DashboardLayout` checks `isAuthenticated`.
    *   False: Returns `null` (prevents flash) and redirects.
3.  **API Requests**: `api-client.ts` handles JWT.
    *   Attaches `Authorization: Bearer <token>` (module memory).
    *   On 401 **with session evidence** (in-memory token or the `session_hint` marker cookie): attempts silent refresh through the HttpOnly refresh cookie (`/api/v1/auth/refresh/` via `credentials: "include"`) and retries the original request — this is what makes sessions survive full page reloads (P4/E-1).
    *   On an anonymous 401 (no evidence — e.g. bad login credentials): propagates the error to the caller untouched.
    *   On Refresh Fail: Logs out and redirects.

### Data Fetching Strategy
*   **Server Components**: Fetch initial data.
*   **Client Components**: Use **TanStack Query v5** for dynamic data and mutations.
    *   **Pattern**: `useQuery({ queryKey: ['entity', orgId], queryFn: ... })`.
    *   **Mutations**: Use `isPending` (not `isLoading`) for loading state.

### Page Data Truth (P6/C-5 — all pages render real backend data)
Every dashboard page is wired to the real API — mock fixtures are deleted:
*   **Invoices list** (P5): `useInvoices` → `{results, count}` list contract.
*   **Invoice detail** (P6): `useInvoice` → detail serializer incl. `amount_paid`/`amount_due` (F-11) + the nested `related_document` {id, document_number, issue_date} (P40 — the linked Original badge on credit notes); the credit-note payment state renders Amount Applied/Amount Unapplied (P40); approve/void/send mutations; `await params` in the page component (route params are a Promise in this Next.js version).
*   **General ledger** (P6): `useLedger` → the flat line-level `journal-entries/ledger/` endpoint (one row per journal line; the aggregated entries list cannot drive a line-level table).
*   **Settings** (P6): `useOrganisation` → org detail + allowlisted PATCH updates + GST register/deregister (the GST endpoints seed the GST control accounts).
*   **Invoice actions** (P7): the detail page exposes Approve / Void (REQUIRED-reason dialog) / Send email / Send via InvoiceNow (with live status badge) / PDF download / Print; error toasts surface the backend's real messages (`{error:{message}}` envelope parsed by the api-client).
*   **Reports** (P8): the tabbed reports page reads the real financial endpoints — trial balance (as-at, balanced badge), P&L (per-account lines), balance sheet (retained earnings + tie-out), GST F5 (compute/file lifecycle), aged AR/AP (bucket tables); 403 renders a permission state, never fake data.
*   **Quotes** (P8): the quotes pages are real — list via `?type=SALES_QUOTE` (the filter key the backend reads), new via the shared form with `document_type: SALES_QUOTE` (QT- numbering), detail in quote mode (QUOTATION framing, invoice-only surfaces gated), Convert-to-invoice on DRAFT/SENT (the backend persists `related_document`).
*   **Banking** (P9): the payment workflow is real — statement import sends true multipart (`api.postForm`; the JSON helper stringified FormData into `"{}"`), reconciliation match suggestions render from the real `{results, count}` envelope with field mapping, payment forms pick contacts through a searchable picker (`?search=&is_customer=`), allocations settle the contact's open invoices inline, the invoice detail's Record Payment deep-links into Banking prefilled (`?receive=1&contact=&document=&amount=` — the tab defaults to Payments), the bank-account dialog validates via the shared zod schema with a bank-type GL picker (`?is_bank=true`), and payment Void (reason required) / transaction Unreconcile expose the correction engine.
*   **Organisation creation** (P9): `/settings/organisations/new` — the route the dashboard's empty state always targeted — posts `OrganisationCreateSerializer` (GST-number validation mirrored client-side) and lands the user in the new org (list refreshed, org selected, dashboard).
*   **Dashboard** (P9): only real figures render — the GST F5 chart shows the real Net GST (the invented Box 1/2 bars and default output/input figures are gone), no static trend claims, and the File F5 / compliance CTAs route to `/reports`.

---

## Backend Architecture

**Stack**: Django 6.0.11, DRF 3.18.3, Celery 5.4+, Redis 7+.

### Middleware Chain (Request Lifecycle)
The order is critical for security and RLS.

1.  `SecurityMiddleware`: Basic security headers.
2.  `CSPMiddleware`: Enforces Content Security Policy (SEC-003).
3.  `SessionMiddleware` / `CommonMiddleware`: Standard Django.
4.  `CorsMiddleware`: Handles Cross-Origin requests.
5.  `AuthenticationMiddleware`: DRF JWT Auth (Sets `request.user`).
    *   *Note*: `CORSJWTAuthentication` skips auth for `OPTIONS` requests.
6.  **`TenantContextMiddleware` (CRITICAL)**:
    *   Extracts `org_id` from URL.
    *   Verifies `UserOrganisation` membership.
    *   **Opens the request transaction itself** (C-03 remediation, 2026-11-21): `SET LOCAL` is transaction-scoped and Django's `make_view_atomic` opens the view transaction strictly INSIDE the view, so the middleware wraps `get_response()` in `transaction.atomic()` after setting:
        ```python
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SET LOCAL app.current_org_id = %s", [str(org_id)])
                cursor.execute("SET LOCAL app.current_user_id = %s", [str(user_id)])
            response = self.get_response(request)  # same transaction
        ```
    *   Sets `''` (empty string) for unauthenticated requests (fail-closed) in the same transactional pattern.
    *   `AuditContextMiddleware` follows the same pattern for `app.client_ip/user_agent/request_path`.

### Service Layer Pattern
**Location**: `apps/<module>/services.py`

```python
# Example: Creating an Invoice
class InvoiceService:
    @staticmethod
    def create_invoice(org_id: UUID, data: dict) -> InvoiceDocument:
        # 1. Validation & Data Prep (Use money()!)
        total_excl = money(data['total_excl'])
        
        with transaction.atomic():
            # 2. DB Operation
            invoice = InvoiceDocument.objects.create(...)
            
            # 3. Cross-Domain Logic (Journal Posting)
            JournalService.post_invoice(org_id, invoice)
            
        return invoice
```

---

## Database Architecture

**Engine**: PostgreSQL 17 (the dev-verified major — README's own badge; 16+ was the pre-P91 floor, corrected 2026-12-11, P159).

### Schemas
| Schema | Purpose | Key Tables | Table Count |
|--------|---------|------------|-------------|
| `core` | Multi-tenancy, users, roles | `organisation`, `app_user`, `user_organisation`, `fiscal_year`, `fiscal_period`, `document_sequence`, `currency`, `exchange_rate`, `organisation_setting`, `role` | 10 |
| `coa` | Chart of Accounts | `account`, `account_type`, `account_sub_type` | 3 |
| `gst` | GST compliance, tax codes, F5 returns | `tax_code`, `gst_return`, `threshold_snapshot`, `peppol_transmission_log`, `contact` | 5 |
| `journal` | General Ledger (immutable) | `entry`, `line` | 2 |
| `invoicing` | Sales/purchases, contacts | `document`, `document_line`, `document_attachment` | 3 |
| `banking` | Cash management | `bank_account`, `payment`, `payment_allocation`, `bank_transaction` | 4 |
| `audit` | Immutable audit trail | `event_log`, `org_event_log` (view) | 2 |
| **Total** | | | **48 domain objects** (47 tables + 1 view — the §4 verification query counts both; re-pinned to the live census 2026-12-22, P286) |

### RLS Policies
Every tenant-data table has RLS enabled (schema v1.2.0 §17 completed the
last six — `core.organisation`, `user_organisation`, `role`,
`gst.organisation_peppol_settings`, `gst.tax_code`, `audit.event_log`;
the documented globals `app_user`/`currency`/`account_type`/
`account_sub_type` are correctly un-scoped). The audit log is append-only
(UPDATE/DELETE refused at the policy layer). Policies look like this:

```sql
CREATE POLICY tenant_isolation ON invoicing.document
    USING (org_id = core.current_org_id());
```

### GST F5 Box Model (IRAS convention — matches `gst.return` CHECK constraints)

| Box | Meaning | Source |
|-----|---------|--------|
| 1 | Standard-rated supplies (net) | `tax_code.f5_supply_box = 1` on sales lines |
| 2 | Zero-rated supplies | `f5_supply_box = 2` |
| 3 | Exempt supplies | `f5_supply_box = 3` |
| 4 | Total supplies = 1+2+3 | derived (`chk_box4_total`) |
| 5 | Total taxable purchases | `f5_purchase_box = 5` on purchase lines |
| 6 | Output tax due | `f5_tax_box = 6` |
| 7 | Input tax claimed | `f5_tax_box = 7` AND `is_claimable` |
| 8 | Net GST = 6 − 7 | derived (`chk_box8_net`) |
| 9–12 | MES/3PL imports, tourist refunds, bad-debt relief, pre-registration | manual numeric boxes (override evidence + the review gate) |
| 13 | Total revenue | the P&L operating revenue — the GL journal read on REVENUE-typed accounts (P183 / ADR-P183: `base_credit − base_debit`, `entry_date` within the window; the pre-P183 document-sum disclosed as `box13_document_basis` + the variance WARNed; **the ONLY non-negative box — P179: the minus sign is legal on every other box, the IRAS primary-source rule**) |
| 14 | RC imported services / low-value goods declarations | `is_reverse_charge` |
| 15–17 | Electronic marketplace / LVG declarations | manual numeric boxes |
| 18 | Net GST = Box 8 copy | derived (`chk_box18_net`) |
| 19 | Deferred import GST | manual (IGDS) |
| 20 | Total tax = 18 + 19 | derived (`chk_box20_total`) |
| 21 | Imports under scheme (IGDS) | manual |

**P179 (audit report 2's H-01 + audit report 1's AUD-12):** the
21-box model above is the CODE and schema's own shape (all boxes
1–21); the negative-box rule is Box-13-ONLY (the IRAS "Completing
GST returns" guidance, re-verified against the official page).

---

## Security Architecture

*   **Defense-in-depth security posture** (the self-asserted perfect-score security line retired 2026-12-11, P159 — the p118 claims-registry doctrine: the verifiable four-layer claim replaces the unverifiable percentage) via:
    *   **SEC-001**: Full validation of Banking endpoints.
    *   **SEC-002**: `django-ratelimit` on all Auth endpoints (Login: 10/min).
    *   **SEC-003**: Strict CSP (`default-src 'none'`, `script-src 'self'`).
*   **CORS**: Custom `CORSJWTAuthentication` allows unauthenticated Preflight (`OPTIONS`) but strictly enforces JWT for all others.

---

## Developer Handbook

### 1. Environment Setup

**Backend**:
```bash
cd apps/backend
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
# Initialize DB (Manual!)
export PGPASSWORD=ledgersg_secret_to_change
dropdb -h localhost -U ledgersg ledgersg_dev || true
createdb -h localhost -U ledgersg ledgersg_dev
psql -h localhost -U ledgersg -d ledgersg_dev -f database_schema.sql
python manage.py runserver
```

**Frontend**:
```bash
cd apps/web
npm install
npm run dev
```

**The contained backend alternative (P154 — the Docker route)**: no local
PostgreSQL/Redis/venv needed — `cd apps/backend && ./backend_api_service_docker.sh`
(orchestrator v2.38.0 — **P295 adds the v1.2.101 recovery-completion probe
to the health contract** (the partial unique index
uq_event_log_recovery_completes: unique + partial on the recovery
action, on BOTH databases — an index changes neither the object nor
the policy count, so the census pair is blind to it; the rung to
apply on held volumes: scripts/apply_p295_rung.py); **P294 added the
v1.2.100 payment-retention probe** [banking.payment's org FK reads ON DELETE RESTRICT on
BOTH databases — an FK action move changes neither the object nor the
policy count, so the census pair is blind to it; the steady-state twin
lands in docker-initdb/02-test-db.sh's fail-closed first-boot chain, and
the rung-history arming value becomes the honest 'initdb-apply', never
'manual' — the provenance-honesty doctrine]; P290 makes the health check's apply-path-stamp probe DERIVE the schema banner's version dynamically (the pre-P290 literal '1.2.96' would have failed every fresh volume booted at v1.2.97+); P286 landed the registered rung family as schema v1.2.98; P267 rides the F7 filing-window gate on the service seam; P266 rode the E112 boot check; P263 armed the apply-path stamp at first boot; P236 added the journal-invariant backstop rung
to the health contract: check_docker_health.py asserts the v1.2.77
trigger bodies [validate_balance's base-vs-transaction arm + the
per-currency transaction arm, the enforce_period_date_window period
backstop, the force_posting_txid INSERT force] on BOTH databases,
mirrored at first boot through docker-initdb/02-test-db.sh — a stale
volume surfaces UNHEALTHY naming scripts/apply_p236_rung.py; P243 added the five v1.2.82 rider probes to the health contract [the token_version epoch column, the settlement request_hash column + the uq_settlement_allocation_reverses partial unique index, the journal min-lines deferred trigger, the UEN sweeper's SKIP LOCKED body — all five asserted on BOTH databases; the census HOLDS 45/150 [P306: the cell corrected against the schema file's own rung comment — the P243 rung holds at 45/150, never 47/151]; a stale v1.2.82 volume surfaces UNHEALTHY naming scripts/apply_p243_rung.py]; P230
repaired the compose scripts mounts to ../../scripts [the host-side
rung scripts reach the api container again]; P223 added the
audit-writer truth pair to the
health contract: the merged-audit-vocabulary census [the P221/P222
missing-comma class, 0 merged words on both databases] + the append_event
bogus-organisation refusal [LSG8-M09 — a stale volume still carrying the
P221 bare assignment surfaces UNHEALTHY; the same pair verifies at FIRST
BOOT through docker-initdb/02-test-db.sh, both probes validated against
the live v1.2.67 stack]. P179 moved the db image to `postgres:17-trixie`,
the same live-verified digest the docker/ z-sandbox mirror pins: the PG 17
family across the dev sandbox, the contained stack and the mirror; a
pre-P179 postgres:16-alpine volume must `reinit` or dump/restore — the 17
binaries refuse the 16 data directory) boots db + redis + api + celery + beat with both dev
databases and the fail-closed census (48 domain objects / 158 RLS policies —
the census HOLDS through v1.2.77, the pair unchanged). The agent path:
`onboard` (up + seed + smoke + health --json in ONE call), `reset` (the
canonical-book restore — the compactor executes INSIDE the api container via
the read-only `/repo-scripts` mount), `test` (the whole backend suite in a
throw-away container), `db [name]` (psql exec), `query 'SELECT 1'` (the
TTY-agnostic probe), `update` (the ff-only upgrade). The frontend apps/web
is deliberately excluded (run it natively per docs/DEPLOYMENT.md §9). See
README.md §Deployment and docs/DEPLOYMENT.md §the Docker route.
**P339 (2026-12-31):** both Docker families re-validated statically on a sandbox with no Docker daemon (`bash -n`, the YAML load, `py_compile`, the health checker's self-test); the orchestrator's `test` lane inherits the suite's NEW owner-credential seam (P339/A1 — the suite takes the `ledgersg` password from its own `settings.DATABASES`, so the lane no longer depends on whatever `PGPASSWORD` the compose environment exports; the z-sandbox runner's header figures corrected). **P336/F5 (2026-12-31):** the api/celery/beat trio runs the
**`config.settings.service`** profile (the Docker/script API entrypoint:
DEBUG off by the profile, the env-sourced `SECRET_KEY` consumed and
gated — a weak key stops the api at boot and `up` prints the remedy; the
anchor named the development profile before, which pinned DEBUG on and
signed JWTs with a repo-public throwaway key regardless of the compose's
knobs). `health` runs its own authenticated Redis `PING` and probes the
test database's existence by name, and
`tests/security/test_backend_docker_compose_truth_p336.py` pins the
compose structure. Statically verified only (no Docker daemon in the
authoring sandbox).

**The z-dev-sandbox mirror (P166 — a SECOND Docker route)**:
`docker/docker-compose-z-dev-sandbox.yml` reproduces the dev sandbox
itself — FOUR services (PostgreSQL **17-trixie** [the sandbox's own
Debian 13 generation, digest live-verified] + Redis + the backend venv
with the dev extras, code COPIED at build + the web dev server on the
sandbox's own Node 24), the full
initdb chain with the both-databases verification (step 04), so an
independent host can run the same suites and validate the same
results, with or without the frontend: `cd docker && docker compose -f
docker-compose-z-dev-sandbox.yml up --build --wait`. See
docker/README.md (the static-validation honesty note). **P333
(2026-12-30):** both Docker routes document the v1.2.108 posture — the
reload guard, the stale-volume refusal with its remedy
(`scripts/apply_p332_rung.py` or a volume rebuild), the framework-
excluding census, and manifest-driven suite counts (no count is
hard-coded in the docker docs any more); the contained stack's `seed`
reads the verify token from the api container's log and its `test`
lane runs from the repo mount. Verified statically only in the P333
sandbox (no Docker daemon): `bash -n`, YAML load, `py_compile`, the
health self-test and the 367 artefact-pinning tests; the owner runs the
mirror rehearsal.
**P312 (the P311 register executed — the backend family's P312 in-step rows):** the contained stack's first-boot + steady-state probes carry the statutory-evidence rung — `docker-initdb/02-test-db.sh`'s `verify_p312_rung_or_die` (both `gst.threshold_snapshot` + `banking.bank_transaction` org FKs ON DELETE RESTRICT; a pre-v1.2.103 volume aborts the first boot with the named posture — the FK-action move is census-blind, the P110 count pair blind to it) + `tests/check_docker_health.py`'s `P312_RESTRICT_SQL` probe (expected 2, every health sweep). NEW: `scripts/populated_upgrade_parity.py` — the populated-upgrade parity drill (a populated volume at the PREVIOUS rung + the representative statutory rows upgrades through the applier chain to the fresh schema's shape; executed live this session: PARITY, exit 0) + the `populated-upgrade-parity` CI job (full-history checkout — the baseline ref extracts the previous rung's schema from git history; statically validated). The two Docker routes stay as documented: the contained backend stack (`apps/backend/docker-compose.yml` + the orchestrator — the agent-consumable backend services WITHOUT the frontend, `LEDGERSG_DOCKER_DB_BIND`/`_API_BIND` deliberately opening the DB/API ports for cloud agents) and the z-dev-sandbox mirror (`docker/docker-compose-z-dev-sandbox.yml` — the sandbox's own 4-service shape for independent validation).

**P193 (the 2026-12-12 audit pair's deployment rows):** the mirror now
plumbs the four before-you-expose knobs the audits named —
`Z_SANDBOX_TRUSTED_PROXIES`, `Z_SANDBOX_CORS_ORIGINS`,
`Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` (passkeys stay DEAD on any public
hostname with the localhost defaults) and the health-detail gate's
`Z_SANDBOX_HEALTH_DETAIL_TOKEN` (the public `/api/v1/health/` shrinks
to status/connectivity/version when set; the in-network probes send
`X-Health-Token`). The before-you-expose checklist (Cloudflare Access
gating, edge HTTPS/HSTS, the single-hostname topology preference, the
demo-credential rotation doctrine) lives in
`docker/readme_cloudflare_tunnel_config.md`'s P193 addendum.

### 2. Testing (The "Meticulous" Way)
Backend tests **MUST** use the following command to avoid migration errors:

```bash
# Initialize Test DB first!
dropdb -h localhost -U ledgersg test_ledgersg_dev
createdb -h localhost -U ledgersg test_ledgersg_dev
psql -h localhost -U ledgersg -d test_ledgersg_dev -f database_schema.sql

# Run Tests
pytest --reuse-db --no-migrations

# Expected Output (post-2026-12-23 P296, manifest-pinned — the canonical
# count lives in scripts/status_manifest.json):
# ======================== 5238 passed, 0 failed, 0 skipped (P309) =========================
# (P1 fixed the 26 documented fixture failures; the suite has been fully green since)
```

**Frontend Tests**: `npm test` (Vitest).

```bash
# Run frontend tests
cd apps/web
npm test

# Expected Output (post-P297, manifest-pinned):
# Test Files: 169 passed (169)
# Tests: 1394 passed (1394)
# Duration: ~250s
```

---

## Performance Metrics

### Cache Performance (Redis)
| Metric | Value | Notes |
|--------|-------|-------|
| Cache Hit Rate | 95%+ | Dashboard metrics cached 5 min |
| Avg Response Time | <50ms | Cached endpoints |
| P95 Response Time | <100ms | All endpoints |

### Database Performance
| Metric | Value | Notes |
|--------|-------|-------|
| Avg Query Time | <20ms | Optimized indexes |
| Connection Pool | 20 connections | pgBouncer in production |
| RLS Overhead | <5ms | Session variable setting |

### API Response Times
| Endpoint Type | Avg Time | P95 Time |
|---------------|----------|----------|
| Auth endpoints | 50ms | 100ms |
| List endpoints | 80ms | 150ms |
| Detail endpoints | 30ms | 60ms |
| Mutation endpoints | 100ms | 200ms |

---

## Troubleshooting

### "Relation does not exist" in Tests
* **Cause**: You didn't initialize the test database with SQL. `pytest-django` cannot create tables for `managed=False` models.
* **Fix**: Run the `psql ... -f database_schema.sql` command against `test_ledgersg_dev`.

### "UUID object has no attribute 'replace'" (500 Error)
* **Cause**: Django URL dispatcher already converted the ID to a UUID object.
* **Fix**: Remove `UUID(org_id)` from your view. Use `org_id` directly.

### Dashboard Stuck on "Loading..."
* **Cause**: CORS Preflight failure.
* **Fix**: Ensure `CORSJWTAuthentication` is in `DEFAULT_AUTHENTICATION_CLASSES` and `CorsMiddleware` is before `CommonMiddleware`.

### "Permission Denied" (403) despite valid token
* **Cause**: The RLS context isn't set.
* **Fix**: Ensure `TenantContextMiddleware` is active and the user has an accepted `UserOrganisation` record.

### "pytest_plugins in non-root conftest" (Collection Error)
* **Cause**: `pytest_plugins` defined in non-top-level conftest file.
* **Fix**: Remove `pytest_plugins` from `apps/peppol/tests/conftest.py`. Use pytest's automatic conftest inheritance instead.

---

**End of Document**
