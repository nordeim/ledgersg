# REMEDIATION PLAN 2026-12-29 P326 — the container-lane v1.2.106 parity mirror (the P325 statutory-retention rung's missing container probes) + the web file lane's residual-acknowledgment affordance (the P325 API lane's own UI half)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip (the user's own instruction: focus on functionality/
code-quality/correctness/robustness via rigorous audit of the last
remediation waves); z_sandbox dev/demo warnings ignored BY DESIGN —
`https://ledersg.jesspete.shop` / `https://ledersg-api.jesspete.shop`
are the intentional dev/demo mirror (do not change the z_sandbox dev
env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all re-validated at source this session (2026-12-29)
against the P325 tree (`02244603` + `998c21fe`, pushed and
remote-verified; the owner's follow-up carries only
`docs/session_657.md` — no new audit reports landed):**
- `docs/session_656.md` + `docs/session_657.md` re-read in full —
  P324 and P325 fully closed and pushed (P325's gates: pytest
  5375/0/0 · vitest 1452/1452 · e2e 86/86 · badge 6913 · schema
  v1.2.106);
- the FIVE independent audit reports (2026-12-28 `_1.md` … `_5.md`)
  register re-read row-by-row — every P324/P325-closed row CLOSED at
  source (N-1/N-2/M-1..M-5/L-01/L-1/L-2 at P324; M-7/L-3/L-4 at
  P325; L-5 rejected); the standing rows unchanged (C-01/C-02/H-01
  owner-side; H-02/H-03 registered for their own waves; M-6
  owner-side);
- the P325 plan's §3 standing rows re-read — unchanged; the L-06
  pillow watch re-checked live THIS session (PyPI latest stays
  13.0.0 — the fix STILL not shipped);
- the fresh-eyes audit on the P324/P325 seams (the user's own
  instruction): the three new appliers (`apply_p318/p324/p325_rung.py`
  — the extraction guards + postconditions re-read), THE_CHAIN + the
  drill re-run LIVE this session (PARITY, exit 0 — all 11 dimensions +
  the RESTRICT refusal + the RLS probes), the L-3 gate + the
  declaration attestation + the serializer/view lane re-read at
  source, the five ORM PROTECT mirrors verified against the live
  `pg_constraint` (all five statutory org FKs RESTRICT on
  `test_ledgersg_dev`), the label_baseline re-sourcing re-read, the
  F7 confirm-trail labels (honest — `source_filed` reads the FILED
  row in-row), the mobile-nav live cycle at BOTH states (the
  compiled `transitionProperty: "transform, translate, visibility"`
  + `translate: -100%` closed / identity + visible open — the v4-safe
  shape, the 92nd consecutive no-Tailwind-v4-bug proof), `npm audit`
  re-run live (0 vulnerabilities), vitest + playwright configs
  re-read (intact) — TWO new finds (§1 A and §1 B).

## §1 the validated register

### A (MEDIUM — this session's fresh-eyes find 1: the container-lane v1.2.106 parity mirror trails the P325 rung)

Validated at source: the backend-Docker 4-file family's rung-verification
ladder stops at v1.2.105 — `tests/check_docker_health.py`'s steady-state
probe set carries `P294_PAYMENT_RESTRICT_SQL` (v1.2.100) +
`P312_RESTRICT_SQL` (v1.2.103) + `P324_EVIDENCE_COLUMNS_SQL` (v1.2.105)
and NOTHING for the v1.2.106 statutory-retention rung;
`docker-initdb/02-test-db.sh` carries `verify_p324_rung_or_die` as its
last rung mirror (no `verify_p325_rung_or_die`); the orchestrator
`backend_api_service_docker.sh` version entry stays at 2.48.0 (the P324
row); the README's container-alternative note pins the orchestrator at
v2.48.0 with the probe ladder ending at the P324 row. The class is
exactly the P324 container-lane precedent: a STALE pre-v1.2.106 volume
booting on the current image passes every existing check silently while
the five statutory-evidence org FKs still read CASCADE — the container
lane's own drift detector (the steady-state probe + the first-boot
refusal mirror) trails the rung the bare-metal lane landed.

**Fix (the P324 container-lane precedent extended, no compose change —
both databases take the rung at initdb from the schema file itself):**
- `tests/check_docker_health.py` — the `P325_RESTRICT_SQL` probe (the
  five statutory org FKs `core.consent_record`,
  `core.pdpa_breach_log`, `core.filing_break_glass`, `core.uen_claim`,
  `gst.reminder_delivery` — the count reading `ON DELETE RESTRICT`,
  expected `5` on BOTH databases; a stale volume surfaces UNHEALTHY
  naming `scripts/apply_p325_rung.py`);
- `docker-initdb/02-test-db.sh` — the `verify_p325_rung_or_die`
  first-boot mirror + refusal posture (a stale volume predating the
  rung aborts the first boot rather than silently carrying the
  CASCADE org FKs the ORM PROTECT mirrors would then fight at
  runtime);
- `backend_api_service_docker.sh` — the orchestrator's version entry
  2.48.0 → **2.49.0** (the P325 statutory-retention probe row named);
- `README.md`'s container-alternative note re-pinned (the orchestrator
  at v2.49.0 — the P325 probe + mirror named);
- the RED-first pytest family
  `tests/security/test_docker_statutory_restrict_p326.py` (the p119
  text-assertion class — the probe in the health script, the mirror
  in the initdb script, the version entry in the orchestrator, the
  README note) before the GREEN edits.

### B (MEDIUM — this session's fresh-eyes find 2: the web file lane cannot acknowledge the residual state — the P325 API lane's own UI half)

Validated at source: the P325/L-3 closure wired `residual_acknowledged`
through the API lane (the `GSTReturnFileSerializer` boolean + the view's
tender + the service gate + the declaration attestation) but the FRONTEND
file lane never learned it — `useFileGSTReturn`'s payload carries only
`returnId` + `filing_reference`, and the filing-confirmation dialog
collects only the myTax reference. A web filer on the zero-basis state
(residual input tax > 0, `apportionment_rate` None) hits the typed 400
`residual_input_tax_unacknowledged` whose remedy copy names
`residual_acknowledged = true` — a flag the UI provides NO control to
send: the operator's only lane is the raw API. The dialog's own
disclosure surface already renders the residual figure (the detail
drawer's apportionment card), and the detail serializer's
`recovery_rate` (L970) mirrors `obj.apportionment_rate` exactly — the
zero-basis state is detectable client-side without a serializer change.

**Fix (the P176 required-reference precedent's own shape):**
- `useFileGSTReturn`'s payload gains `residual_acknowledged?: boolean`
  (rides the body verbatim);
- the filing dialog rides `useGSTReturn(orgId, filingConfirm?.id)` —
  when the detail carries the zero-basis state
  (`apportionment.residual_input_tax > 0` and
  `apportionment.recovery_rate == null`), render the residual
  disclosure + the acknowledgment checkbox (the filer's attestation —
  the same remedy copy the typed 400 carries);
- the client-side gate (the P176 precedent — never waste the round
  trip): the zero-basis state with the checkbox unchecked refuses the
  submit with the inline alert (dialog stays open);
- the typed 400 `residual_input_tax_unacknowledged` handler surfaces
  the same alert inline (the belt-and-braces server lane — the
  dialog never closes on it);
- the step-up pending payload capture carries the flag (the P175
  full-payload-capture doctrine — the verified retry re-fires the
  acknowledged filing);
- the vitest family: the checkbox renders ONLY on the zero-basis
  state (the quiet controls stay quiet); the unacknowledged submit
  never reaches the mutation; the acknowledged submit's payload
  carries the flag; the typed 400 renders the inline alert; the
  hook's payload type row.

### The standing riders

The corpus re-pin (the manifest P326/session_658 — the counts move by
the wave's own families); the CHANGELOG 3.147.0 + the version cells
(AGENTS/PAD 3.147.0, ledgersg_SKILL 2.100.0, CLAUDE 2.210.0) + the API
guide's P326 addendum (THE API-VISIBLE change: none — the L-3 API lane
landed at P325; the P326 addendum documents the web lane's closure)
+ the poster's P326 family; the 4 P326 screenshots under
`docs/screenshots/`; the `.env.example` zero-drift sweep; the DEPLOYMENT
lane (§13 carries no new applier — no schema rung this wave); the
docker/ z-sandbox family's wave-label refresh; the worklog + this
plan's own closure; the commit + the SSH-wrapper push to main.

## §2 Execution order

1. **Wave A (the container-lane mirror)** — RED family first (the
   probe/mirror/version/readme rows fail on the current tree), then
   the `P325_RESTRICT_SQL` probe + the `verify_p325_rung_or_die`
   mirror + the orchestrator's v2.49.0 entry + the README note.
2. **Wave B (the web affordance)** — RED vitest family (the checkbox
   lane rows fail), then the hook payload + the dialog checkbox +
   gate + the typed-400 handler + the step-up capture.
3. **The gates** — the full pytest baseline (the canonical bare
   invocation, the PATH/psql knob carried for the drill family), the
   vitest full suite (FOREGROUND — the OOM lesson), tsc + eslint,
   ruff ×3, the mypy ratchets, the e2e full runner (the canonical
   `test:e2e:full`, the mobile-nav proof riding inside).
4. **The riders** — the screenshots (the dev server live: the login,
   the dashboard, the reports/F5 surface, the mobile-nav open), the
   `.env.example` sweep, the docs (the API guide's addendum + the
   poster's P326 family + the README/AGENTS/CLAUDE/PAD count cells +
   the docker-family wave labels), the worklog entry, the CHANGELOG
   row, the manifest, the commit, the SSH-wrapper push.

## §3 Standing rows (unchanged)

- z-mirror 镜像重建 — owner-side; act only on feedback.
- Django 6.1 — the standing skip (the user's instruction).
- C-01/C-02/C-03/H-01 — owner-side/deployment-side (the intentionally
  dev/demo mirror posture per the user's instruction; the git-history
  credential incident + the restore runbook rehearsal are owner-side
  containment actions).
- H-02/H-03 (InvoiceNow transaction-date seam + the mandate cohort/
  exclusion taxonomy) — registered for their own waves (tax-advice
  dependent).
- M-6 (branch protection) — owner-side (GitHub settings).
- L-06 pillow (CVE-2026-137940) — the fix release still not shipped
  (PyPI latest stays 13.0.0, re-verified this session); upgrade when
  13.1.0 ships.
- The hooks-tier coverage pin — never lowered.
- L-5 (demo-password claim) — rejected as not-reproducing at P324;
  unchanged.
