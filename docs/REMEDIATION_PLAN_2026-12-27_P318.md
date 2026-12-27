# REMEDIATION PLAN 2026-12-27 P318 — the four 2026-12-27 audit reports' register

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (the
mirror env commits `c33dad27`/`14f68ce0` landed with the owner's own
log_16 — the mirror's own env repairs SECRET_KEY/GIT_CONFIG validated
at source, the mirror's own 5293/0 run verified in log_16, no action
this wave); Django 6.1 the standing skip; z_sandbox dev/demo warnings
ignored by design; `skills/` excluded from code checking, testing,
compilation.

**Register:** 4 NEW independent audit reports
(`2026-12-27_{1,2,3,4}`) landed, all reconciled against the 9 prior
reports. All 4 validated this wave against the current tree. The
cross-report consensus (all 4 reports): C-01/C-02/C-03 (key
custody/history/runbook) + H-01 (the public dev mirror) + H-02/H-03
(InvoiceNow) are owner-side/production-release blockers that
DELIBERATELY do not apply to the intentional dev/demo mirror (the
user's standing instruction: do not change the z_sandbox dev env).
The CODEBASE-side findings this wave remediates:

## §1 the validated register (validated at source this session)

**A (HIGH — R3's H-01 + R1/R2/R4's H-04: the F7 supersession never
reverses the source's apportionment journal).** `return_service.py`'s
supersession block (F7 + source_return_id: marks the source AMENDED,
stamps notes/declaration) never calls
`reverse_apportionment_adjustment` — only `amend_return` does (line
~2960). The F7's own filing posts a NEW GST_APPORTIONMENT entry
(apportionment keyed on the F7's own boxes) → ledger 1600 counts BOTH
the source's and the F7's entries (R3's live exhibit: Box 7 27.00,
ledger 1600 net 36.00, 2×9.00 journals; F5→F7→F7 would triple-post).
Validated at source: the supersession block (lines 2725-2775) has zero
reversal calls; `post_apportionment_adjustment`'s idempotence guard
keys on the F7's own id (never the source's), so nothing prevents the
double count. R3's own control case (amend-then-F7) is correct
(23.49/23.49) because the AMENDED source's entry was already
reversed by the amend.
**Fix (Wave A, TDD):** in the supersession block, reverse the source's
apportionment journal INSIDE the filing transaction, riding the SAME
§11e override-pair + disarm shape the amend seam carries (the P316
disarm pattern), disclosing the outcome on the F7's declaration
(`apportionment_gl` block, the skip lane typed). The F7 filing itself
proceeds on every reversal outcome (the statutory act is the F7's
filing — the same never-block doctrine the filing seam carries).
**Tests (new family `test_f7_supersession_reversal_p318.py`):**
a1 RED→GREEN: F5 (with apportionment entry) → request F7 → file F7 →
ledger 1600 == the F7's Box 7 (the source's entry `is_reversed=True`,
its reversal linked); a2: F7→F7 (the second supersession reverses the
first F7's entry — no triple-post); a3: the disclosure (the F7's
declaration carries the reversal's entry_id or the typed skip reason);
a4: the no-apportionment source (skip lane `no_apportionment_entry`,
never a failure).

**B (HIGH — all 4 reports' H-04/H-05: the ORM mirror deletes
statutory evidence the DB RESTRICTs).** `threshold_snapshot.py:81`
carries `on_delete=models.CASCADE` while the v1.2.103 DDL moved the
FK to `ON DELETE RESTRICT` — Django's collector deletes the snapshot
BEFORE the org delete reaches the DB, so the restriction never fires
(R1's dynamic proof: threshold-only org delete → both rows gone). The
same family: `BankTransaction` + the `JournalEntry`/`TenantModel`
mirrors named by R4. Validated at source.
**Fix (Wave B, TDD):** the mirror moves to `on_delete=models.PROTECT`
(the ORM refusal matching the DB's RESTRICT intent) for
`ThresholdSnapshot` + `BankTransaction`; the direct ORM negative
tests (threshold-only org + bank-graph org) are added
(`test_orm_retention_p318.py`), which R1 demanded and the v1.2.103
rung test never covered.

**C (MEDIUM — R3's M-01: box overrides bypass the second-person
review).** `file_return`'s override branch (`if boxes and status !=
"REVIEWED"`) lets user B file figures user A never reviewed (R3's
live exhibit: reviewed Box 6 90.00 → filed 0.00). The override trail
is recorded (detectable, not prevented). R3's fix (store overrides
pre-review + attest hash) is a product-shape change — this wave
lands the honest DISCLOSURE lane instead: the filed declaration
records the review-divergence (which boxes changed vs the last
REVIEWED figures + who filed), keeping the audit trail
operator-visible. The full segregation-of-duties shape is
registered for the next wave (owner decision on the product shape).
**Fix (Wave C, TDD):** the override branch computes the delta vs the
row's last REVIEWED box figures and stamps it into the declaration
(`override_divergence` block) — a test pins the disclosure; the
refusal lane stays owner-side.

**D (LOW — R3's L-01: the fresh-boot seed misses the 1.2.102 rung
row).** `database_schema.sql:13858-13861`: the block commented "the
v1.2.102 fresh-boot seed" INSERTs `1.2.103` — a fresh boot's ledger
jumps 1.2.101 → 1.2.103 (validated live on this session's own fresh
load: rows present 1.2.100/1.2.101/1.2.103, 1.2.102 absent). The E111
gate stays silent (numeric-tuple MAX == header) but the ledger's own
per-rung history is wrong — the parity drill's `schema_rungs`
comparison (fresh vs upgraded) would flag it once it compares
beyond the 102→103 chain.
**Fix (Wave D):** insert the 1.2.102 FRESH-BOOT row (the
convention's own shape) + the `test_e111` family extension pinning
the seed's full chain (fresh load holds BOTH 1.2.102 and 1.2.103
rows). Schema version cell → v1.2.104 (a rung: the census HOLDS
48/158 — a seed-row insert moves neither).

**E (MEDIUM — R1's M-02/R4's M-02: the vitest unawaited
checkSession race).** `providers-index.test.tsx` mounts `<Providers>`
without mocking `@/lib/api-client` and without awaiting the
mount-time checkSession — on hosts where the effect settles
post-teardown, vitest exits 1 on unhandled
`window is not defined` rejections (R1's verified full-suite
exit-1; OUR sandbox's run exits 0 — the scheduling dependence is
itself the defect). Validated at source: the test file has zero
api mocks (its sibling session/completion tests carry the
deterministic `vi.mock("@/lib/api-client")` pattern).
**Fix (Wave E):** the composition test gains the sibling family's
own mock shape (the api mock + `await waitFor(settled)` before
teardown) — deterministic on every host, zero unhandled rejections.
NOT a suppression: the unhandled-rejection failure stays armed.

**F (MEDIUM — R1's M-03/R4's M-03 + this session's own a3
reproduction: the drill/portability seams).** Validated on this
session's own rebuild: (i) the a3 drill test fails on any host
without psql on PATH/PG_BIN (this sandbox's own baseline: 5292/1F
until PG_BIN exported — the drill's `_psql` knows only PG_BIN/PATH,
never the tests' own PGBIN_PSQL seam); (ii) `test_d2c`'s sanitized
`PATH=/usr/bin:/bin` assumes no psql there (fails on hosts with the
client installed — R1's exact reproduction); (iii) the DSN parity
loader clears TEST_PG_HOST but never TEST_PG_PORT (R1's
non-default-port premise). All three are the same class: tests whose
environment premises are host-shaped.
**Fix (Wave F, TDD):** (i) the drill's `_psql` joins the family's own
PGBIN_PSQL precedence (the `_pg_seams.psql_binary` order — knob
first, PATH last) — a RED test pins the drill resolving via
PGBIN_PSQL with PATH empty; (ii) d2c's sanitized PATH uses a
guaranteed-empty temp dir (never `/usr/bin:/bin`); (iii) the DSN
loader pops TEST_PG_PORT alongside TEST_PG_HOST (its own
default-parity control row pins the pair).

**G (the mirror-env commits' own validation — c33dad27's
period_lock.py rename).** `locked` → `is_locked` +
`run_z_sandbox_tests.sh`'s container env repairs (SECRET_KEY
strong-override + GIT_CONFIG safe.directory for the
uid-65534 dubious-ownership class). Validated at source: the rename
is cosmetic (no behaviour change — the a2b/p235 rows still pass);
the env repairs match the log_16 mirror run (5293/0 container-side).
No action needed — carried in the record.

## §2 Execution order (TDD, RED→GREEN)

1. **Wave A** — the F7 supersession reversal (A) + the new
   `test_f7_supersession_reversal_p318.py` family.
2. **Wave B** — the ORM PROTECT mirrors (B) +
   `test_orm_retention_p318.py`.
3. **Wave C** — the override-divergence disclosure (C).
4. **Wave D** — the 1.2.102 seed row (D) + schema v1.2.104 + the
   E111 seed-chain pin.
5. **Wave E** — the vitest composition mock (E).
6. **Wave F** — the portability trio (F).
7. **Wave G** — the final gates + corpus re-pin + screenshots +
   `.env.example` sweep + worklog + session_644 + commit + push.

## §3 Standing rows (unchanged)

z-mirror (owner-side, the log_16 outcome stands), Django 6.1 (the
standing skip), the C-01/C-02/C-03/H-01/H-02/H-03 owner-side
production blockers (the intentional dev/demo mirror posture),
M-01's parity-drill breadth (registered, the negative-probe battery
is the next wave's candidate), the .env.example zero-drift sweep at
cutoff.
