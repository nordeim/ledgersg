# REMEDIATION PLAN — P221 — 2026-12-15 (session 447)

## The IGDS evidence-model wave — the register's A3-M05/LSG-04 row (report 3's `Open` finding, registered since P217) validated a fifth time against the P220 remediated tree (`608a3638`, pushed; the smoke matrix green on it: the standing gates 26/26 · ruff 0 · the mobile-nav family 17/17 live — the NINTH consecutive live proof, NO TailwindCSS v4 bug), closed TDD-first with schema rung v1.2.67 (ADD COLUMN ONLY — the census HOLDS at 42/141) + the serializer/service/label batch

The head: this session's directive (the owner's 2026-12-15 continuation
instruction, the session-446 prompt) re-validated the project state
against the P220 tree at `28db9274` (the P220 commit + the owner's own
session-445 log preserved; the code tree byte-identical to the pushed
P220 state). The fifth-order validation verdict:

- **The dev/demo posture family stays IGNORED** per the owner's
  standing instruction — no dev-env change.
- **The four 2026-12-15 reports' rows: all closed, ignored, or
  registered** (verified in the smoke — the P217/P218/P219/P220
  standing gates all green).
- **The register's five redesign rows, assessed at source:**
  F7 supersession (LSG-M01) — a multi-table state-machine redesign;
  payment reconciliation (LSG-M04) — a new-table allocation design;
  the F8 public route (LSG-M02) — a whole API surface; the UEN
  entity-claim (LSG-M05) — an onboarding workflow redesign. Each
  remains REGISTERED (its own ADR + dedicated wave).
- **This wave's material: the IGDS evidence model (A3-M05 / LSG-04 /
  report-2's M-03)** — the one register row that fits a single
  additive rung, validated open at source THIS session:
  `OrganisationSettingsSerializer.igds_approved` is still a bare
  `BooleanField` (`serializers/organisation.py:422`); the model
  column is a bare BOOLEAN (`models/organisation.py:134`); the
  settings PATCH writes it with NO approval reference, NO effective
  date, NO attestation, NO audit emission, and every read surface
  reports the approval as a plain boolean — nothing labels the
  declaration "declared, not IRAS-verified" as the report demands.

**The fix (the report's own recommended shape):**

1. **The evidence columns (schema rung v1.2.67 — ADD COLUMN ONLY
   x3, the census HOLDS at 42/141, the P111/P203 precedent):**
   `core.organisation` gains `igds_approval_reference
   VARCHAR(100)`, `igds_approval_date DATE`, and
   `igds_attestation_text VARCHAR(500)` — the approval's own
   evidence triple alongside the existing boolean. A CHECK keeps
   the evidence consistent with the flag (evidence columns NULL
   when the approval is off, the reference required when on).
2. **The write surface (the P207 seam's own extension):** the
   settings PATCH accepts the evidence triple TOGETHER with the
   flag — `igds_approved: true` requires `igds_approval_reference`
   (the Comptroller's approval reference; IRAS requires
   Comptroller approval for IGDS) + `igds_approval_date` (bounded:
   not in the future); the attestation text is optional free-form
   operator evidence. Un-approving (`igds_approved: false`)
   clears the evidence triple with the flag (the row's own
   coherence). The existing gst-registered + monthly-force
   validations ride unchanged.
3. **The audit emission (the report's "+ audit" arm):** the
   approval toggle emits the typed
   `IGDS_APPROVAL_DECLARED`/`IGDS_APPROVAL_WITHDRAWN`
   audit-event rows on the P126 critical doctrine (the privileged
   mutation + its evidence commit atomically — the same
   emit-critical convention the unlock/membership family uses);
   the payload carries the evidence triple.
4. **The honest label (the report's labelling arm):** every read
   surface that reports the approval (`OrganisationSettingsGET`'s
   `igds_approved`, the org payload's pair, the serializer's
   read-back) gains the sibling `igds_verification: "declared"`
   key — the declaration is the OPERATOR's own claim, labelled as
   such ("declared, not IRAS-verified"); a future IRAS-verified
   state (the Comptroller's own channel) has its vocabulary slot
   without inventing one now.

**The shape (the standing house style):** one additive schema rung
(ADD COLUMN ONLY x3 + one CHECK — no table, no policy, no trigger,
no index; **the census HOLDS at 42/141**) + the ORM's matching
model fields + the serializer's evidence validation + the view's
audit emission + the read labels + the standing gate that pins it
all. NO API-breaking change: every existing field keeps its name
and type; the additions are additive keys on reads and optional
inputs on writes.

## Leg A — the RED-first gate (the module that fails on the P220 tree)

`tests/core/test_igds_evidence_p221.py` — 14 rows:

1. **The evidence-required rows (2):** a PATCH carrying
   `igds_approved: true` WITHOUT the reference is REFUSED (400,
   the typed field error naming the missing evidence); the
   same PATCH WITH reference + date lands (200, `updated_fields`
   names all three).
2. **The date-bound row (1):** a future `igds_approval_date` is
   refused (the P206 org-today convention).
3. **The CHECK-coherence rows (2):** the DB-level CHECK — evidence
   NULL when off; reference present when on.
4. **The un-approve row (1):** `igds_approved: false` clears the
   triple (the read-back answers false + NULL/NULL/NULL).
5. **The audit rows (2):** the approve PATCH emits the typed
   critical audit row (the evidence payload carried); the
   un-approve PATCH emits its own.
6. **The label rows (2):** the settings GET carries
   `igds_verification: "declared"` beside the boolean; the org
   payload carries it too.
7. **The schema-file pin (1):** the rung's columns + CHECK ride in
   `database_schema.sql` under the v1.2.67 rung header.
8. **The existing-contract controls (3):** the monthly-force, the
   gst-registered requirement, and the hard-monthly refusal all
   keep their exact P207 behaviour (the p207 family stays green).

RED expectation on the P220 tree: rows 1-8 FAIL (no evidence
surface exists); the 3 controls PASS.

## Leg B — the code + schema seam

The `database_schema.sql` rung (the v1.2.67 header + the three
ALTER TABLE ... ADD COLUMN statements + the CHECK constraint,
inside the version-gated block) + the model's three fields (the
P203 ADD COLUMN precedent's own shape) + the serializer's
validation arms + the view's emission + the read labels + the
live-DB apply (the three ALTERs + the CHECK, idempotent) + the
ORM-model parity (Django migrations NOT used — the SQL-First
doctrine; the model's `db_column` matches the DDL).

## Leg C — the fallout forecast

- `tests/core/test_igds_write_surface_p207.py` — its rows PATCH
  `igds_approved: true` WITHOUT evidence: the B1 approval row and
  the B3b un-approval row will meet the new requirement (the
  plan's own contract change — the p207 gate re-aimed in-step:
  the fixtures gain the evidence triple; the assertions stay).
- The corpus-truth surfaces (the schema version v1.2.66 → v1.2.67
  pins; the backend count 3829 → 3829 + 14 = 3843; the badge
  5229 → 5243) — re-aimed in-step by the honest bump script (the
  P220 lesson: `collected-count before + gate rows = collected
  count after`, never manifest-plus-rows).
- The `.env.example` — no new env row (no new knob).
- The API guide — the register row (the IGDS evidence seam's
  additive keys documented).

## Leg D — the verification + docs batch

The full matrix re-run (pytest [3829 + 14] · vitest 1314 ·
e2e:full 86) · the honest corpus bump · CHANGELOG 3.99.54 · the
API guide 3.99.28 register row · `docs/session_447.md` · the
worklog entry · the sandbox SKILL's P221 notes (the
ADD-COLUMN-rung live-DB apply step) · the canonical screenshot set
· the commit + the wrapper push.

## The open decisions (this session's own calls, made and recorded)

1. **`igds_verification: "declared"`** — a single vocabulary
   value, not a boolean: the label the report asks for ("declared,
   not IRAS-verified") rides one additive read key; the
   IRAS-verified state stays a future vocabulary slot (no
   invented channel — the same honesty the report's own fix text
   demands).
2. **The evidence triple is REQUIRED on approval, not on read** —
   the reference + date are mandatory inputs when flipping the
   flag on (IRAS requires Comptroller approval; an approval
   without a reference is exactly the evidence-free
   self-declaration the finding names); existing rows (the flag
   already on, pre-rung) carry NULL evidence and stay valid reads
   (the grandfather posture — no back-dated invention).
3. **The CHECK is on the write path, not the read path** — the DB
   CHECK keeps future rows coherent (evidence NULL when off,
   reference present when on); the existing live rows are
   grandfathered (the CHECK's NOT VALID posture on the rung —
   the P134 house shape for additive CHECKs).
4. **The attestation text is optional free-form** — the
   reference + date are the statutory evidence; the attestation
   is the operator's own note (max 500 chars, the column's own
   bound) — optional by design so the approval surface never
   demands free-form prose to operate.

## The standing register after this wave

The P216 register's four remaining rows (F7 supersession, the
payment reconciliation, the F8 public route, the UEN
entity-claim) — each its own schema rung + ADR + dedicated wave.
The IGDS evidence row is CLOSED by this wave.

---

## The execution record (session 447 — the plan validated, then executed)

Executed as written, with two measured deviations recorded: the gate
module landed 13 rows (not 14 — the CHECK-coherence row pair
collapsed into the schema-file pin + the ORM-columns row), and the
schema riders grew beyond the plan's three columns: the emission
required the `append_event` whitelist to gain `('core','organisation')`
with the org-anchor special-case (the org's own id IS the org_id —
the derivation's org_id SELECT needed the branch), and the
`chk_event_log_action` vocabulary widened at all seven sites (the
single-source doctrine the p103 gate enforces). The RED-first gate
measured **11 RED / 2 controls** on the P220 tree; after the rung
landed and was applied live to both DBs: **GREEN 13/13.** The
fallout re-aimed in-step: the IGDS-family fixtures (p207/p208/p193/
p109/p99/p111/p201/p206 — the evidence-required contract), the p65
whitelist class-proof (core.role carries the non-whitelisted proof),
the p103 single-source gate, the version-pin families, the poster's
era surfaces, DEPLOYMENT §13's ladder row, the Hostinger p110
arithmetic. The final matrix: pytest **3842/3842** (the honest
arithmetic: 3829 + 13) · vitest 1314/1314 · e2e 86/86 · ruff 0 ·
the census HOLDS at 42/141 · the corpus gates green on the honest
figures (badge 5242). Leg D's artifacts (the docs batch, the
canonical screenshot set, the wrapper push) executed in full.
