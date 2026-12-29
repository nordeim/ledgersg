# REMEDIATION PLAN 2026-12-29 P325 — the populated-upgrade chain completion (M-7, this session's LIVE-verified DRIFT) + the residual-acknowledgment gate (L-3) + the CASCADE retention classification (L-4, THE RUNG v1.2.106) + the file-time computed-label re-sourcing (the fresh-eyes find)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip (the user's own instruction: focus on functionality/
code-quality/correctness/robustness via rigorous audit of the last
remediation waves); z_sandbox dev/demo warnings ignored BY DESIGN —
`https://ledgersg.jesspete.shop` + `https://ledgersg-api.jesspete.shop`
are the intentional dev/demo mirror (do not change the z_sandbox dev
env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all re-validated at source this session (2026-12-29)
against the P324 tree (`3b2d5192`, pushed and remote-verified; the
owner's follow-up `62378dfd` carries only `docs/session_656.md` — no
new audit reports landed):**
- `docs/session_655.md` + `docs/session_656.md` re-read — P324 fully
  closed and pushed (the wave's own gates: pytest 5356/0/0 · vitest
  1452/1452 · e2e 86/86 · badge 6894 · schema v1.2.105);
- the FIVE independent audit reports (2026-12-28 `_1.md` … `_5.md`)
  re-read row-by-row — every row P324 closed is CLOSED at source; the
  three actionable pre-registered rows (M-7, L-3, L-4) re-validated
  THIS session (the M-7 row now LIVE-verified as a real DRIFT — §1 A);
- the P324 plan's §3 standing rows re-read — unchanged (L-06 pillow
  watch re-checked live: PyPI latest stays 13.0.0 — the fix STILL not
  shipped);
- the fresh-eyes audit on the P323/P324 seams (the user's own
  instruction): the snapshot write seam, the review-evidence write,
  the declaration build, the N-1 apportionment closure, the M-1
  supersession relocation (the in-place `declaration` dict mutates
  BEFORE the row's own save at L3011→L3248 — holds), the M-3 PATCH
  gate, the box-lane riders, the decimal-gate exponent rewrite (every
  expansion edge traced by hand: `0.0000001e0` → 7dp, `0.001e2` →
  1dp, `1e-5` → 5dp, `1.2345e2` → 2dp, `0.1e5` → 5 integer digits —
  all correct), and the mobile-nav live cycle (the compiled
  `transition-[transform,translate,visibility]` + `translate-x-0`
  identity + visibility — the v4-safe shape, the 91st consecutive
  no-Tailwind-v4-bug proof) — ONE new find (§1 D).

## §1 the validated register

### A (HIGH — r5's M-7 row + this session's live-verified DRIFT — the wave's headline)

**The populated-upgrade drill DRIFTS, live-verified this session:** the
drill (`scripts/populated_upgrade_parity.py`, the P312-era family) ran
live over the current tree and answered **DRIFT (exit 1)** —
`fresh-only: gst.return:computed_boxes_snapshot:jsonb` +
`fresh-only: gst.return:review_evidence:jsonb`. The applier chain
(`THE_CHAIN`) still ends at `apply_p311_rung.py` (the v1.2.102 →
v1.2.103 lane) while the schema header reads v1.2.105 — a populated
volume that upgrades through the current applier family **misses the
two evidence columns the P324 code itself writes** (the rung landed
without an applier: the dev DB got it via an inline rung apply — the
DEPLOYMENT §13 live-upgrade lane has no scripted path for it either).
This is exactly the M-7 class the r5 audit registered ("Populated
upgrade drill covers only v1.2.102 to v1.2.103 — extend to the full
chain"), now grown one rung wider and LIVE-verified as a real drift,
not a Reasoned finding.

**Fix (the chain completion, the p311/p310 applier convention):**
- `scripts/apply_p318_rung.py` — the v1.2.104 applier (the fresh-boot
  1.2.102 ledger-seed row arm; the extraction guard pins the DDL to
  the schema file's own block; the postcondition: the 1.2.102 row
  exists; the stamp: `--rung-version 1.2.104`);
- `scripts/apply_p324_rung.py` — the v1.2.105 applier (the two
  `ADD COLUMN IF NOT EXISTS` + the rung-row insert; the postconditions:
  both columns present in `information_schema.columns`; the stamp:
  `--rung-version 1.2.105`);
- `scripts/apply_p325_rung.py` — the v1.2.106 applier (the L-4 rung
  below — joins the chain the same session it lands, the chain never
  trails the rungs again);
- `THE_CHAIN` extended to the four appliers; the docstring's
  comparison target re-aimed (v1.2.104 → v1.2.106); the drill re-run
  live → **PARITY (exit 0)**;
- the DEPLOYMENT §13 lane documents the three new appliers (the
  live-database upgrade path for the v1.2.105/v1.2.106 rungs).

### B (MEDIUM — r5's L-3 row: the residual-input-tax acknowledgment)

Validated at source: the P319/C zero-basis warning lives at the
serializer (the disclosure — `residual_input_tax > 0 and
apportionment_rate is None` → the "NO attribution basis this period"
warning naming the operator's remedies), but the FILING seam neither
blocks nor records an acknowledgment — the filer can file the
un-attributed residual state with the warning never surfaced in the
filing evidence. **Fix (the acknowledged lane, never a hard block —
the statutory act proceeds with the filer's attestation):**
`file_return` gains the `residual_acknowledged: bool = False` tender;
when the return carries `residual_input_tax > 0 and
apportionment_rate is None` and the flag is False → the typed 400
`residual_input_tax_unacknowledged` (the same warning copy's remedy
lane — the longer-period rate via the box override with workings, or
the residual waits for a period with supplies); with the flag → the
filing proceeds and the declaration carries
`residual_acknowledged: true` (the attestation record: who, when).
The view/serializer lane surfaces the flag (the API guide row). Quiet
when the residual is zero or a real rate exists (the warning pair's
own quiet conditions mirrored exactly).

### C (MEDIUM — r5's L-4 row: the 18-CASCADE retention classification, THE RUNG v1.2.106)

Validated live against the test DB: 18 org FKs still `CASCADE`. The
classification (the retention doctrine the P282/P318/P324-M5 family
carries — statutory-evidence rows never read as org-delete-cascadable):

**The 5 STATUTORY-EVIDENCE tables → RESTRICT (the rung + the ORM
PROTECT mirrors):**
- `core.consent_record` — the PDPA consent evidence (statutory
  retention: consent records are their own evidence class);
- `core.pdpa_breach_log` — the PDPA breach log (statutory: the breach
  assessment records);
- `core.filing_break_glass` — the break-glass audit trail (statutory
  audit evidence);
- `core.uen_claim` — the UEN identity-claim evidence (the self-serve
  onboarding's own proof chain);
- `gst.reminder_delivery` — the statutory reminder delivery log (the
  notification evidence the P186 family carries).

**The 13 cascade-intended config/workspace tables (the classification
comment lands in the schema beside the FKs):** `banking.bank_account`,
`coa.account`, `core.document_sequence`, `core.email_invitation`,
`core.exchange_rate`, `core.fiscal_period`, `core.fiscal_year`,
`core.organisation_setting`, `core.role`, `core.user_organisation`,
`gst.organisation_peppol_settings`, `gst.tax_code`,
`invoicing.contact` — operational/config/membership data whose cascade
is the intended org-teardown shape, and the downstream NO ACTION web
(`journal.line → coa.account`, `journal.entry → fiscal_period/
fiscal_year`, the RESTRICT role references) already refuses the
deletion for any org with history — the cascade is the EMPTY-org lane
only.

**The rung v1.2.106:** the five FK-action moves (the idempotent
DO-block shape the p311 rung set — census-blind, 48/158 HOLDS), the
fresh-boot seed row, the schema classification comment for all 18, the
ORM `on_delete=PROTECT` mirrors on the five models, the alignment
sweep row extending (the P324 M-5 detector's table list grows five).

### D (LOW — this session's fresh-eyes find: the file-time computed-label re-sourcing)

Validated at source: the file-time `structured_overrides` record's
`"computed"` key (`return_service.py` L2835–L2839) and the notes'
delta trail (`OVERRIDE REASON: … computed=X filed=Y`, L2723–L2735)
read `computed_snapshot` — the IN-ROW pre-override figures (L2678–
L2680) — which for a REVIEWED row are the REVIEWED figures, not the
compute's word. The declaration's 21-box baseline block re-sourced to
the persisted snapshot at P324 (N-2); the per-box file-time records
keep the mislabel — a filing that overrides a reviewed box carries
`computed: <the reviewed figure>` under the "computed" word (the same
class r5's exhibit closed on the baseline; the review-stage records
disclose the true pair, so the aggregate receipt is honest, but the
label is wrong on a statutory evidence surface). **Fix:** both readers
re-source from the persisted snapshot (the same baseline the
declaration's `computed_snapshot` uses — the snapshot's box value when
present, the in-row figure for the legacy pre-rung row); the
divergence block's own "reviewed" fields stay in-row by design (the
P318/C contract compares filed vs REVIEWED — that block's labels are
honest).

### The standing riders

The corpus re-pin (the manifest P325/session_657 — the counts move by
the wave's own families); the CHANGELOG 3.146.0 + the version cells;
the 4 P325 screenshots under `docs/screenshots/`; the `.env.example`
zero-drift sweep; the docs (DEPLOYMENT §13's applier lane + the API
guide's L-3 acknowledgment row + the poster's P325 family); the
worklog + this plan's own closure; the commit + the SSH-wrapper push
to main.

## §2 Execution order

1. **Wave A (the drill chain + the appliers)** — RED family first
   (the chain-membership row + the appliers' existence/postcondition
   rows fail on the current tree), then the two appliers + the
   chain + the docstring, then the LIVE drill re-run → PARITY.
   The `apply_p325_rung.py` joins after Wave C's rung lands.
2. **Wave B (L-3)** — RED family (the unacknowledged filing must
   refuse; it currently files), then the gate + the flag + the
   declaration attestation.
3. **Wave C (L-4, the rung v1.2.106)** — RED family (the five
   statutory org-deletes must refuse; they currently cascade), then
   the rung (schema edit + the seed + the classification comment +
   the ORM mirrors) + the test-DB reload + the dev-DB applier run +
   `apply_p325_rung.py` + THE_CHAIN grows it; the census check.
4. **Wave D (the computed-label re-sourcing)** — RED family (the
   file-time record's computed key must read the persisted snapshot
   value; it currently reads the reviewed figure), then the
   re-source on both readers.
5. **The gates** — the full pytest baseline (the canonical bare
   invocation, the PATH/psql knob carried for the drill family), the
   vitest full suite, tsc + eslint, ruff ×3, the mypy ratchets; the
   corpus re-pin + the re-pin pass's own honest attempt-measures.
6. **The riders** — the screenshots (the dev server live: the login,
   the dashboard, the reports/F5 surface, the mobile-nav open), the
   `.env.example` sweep, the docs (DEPLOYMENT §13 + the API guide +
   the poster), the worklog entry, the CHANGELOG row, the commit,
   the SSH-wrapper push.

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
