# REMEDIATION PLAN — P352 (session 709, 2027-01-02): the GSTA-02 ruling-baseline wave

The owner's `docs/session_708.md` is the verbatim capture of the P351 completion —
no new code, no new reports, no new rulings. The register's engineering rows are
exhausted: every remaining row is an owner ruling. This wave follows the
P348/P349 pattern the register established — **land the facts baseline for the
next pending ruling** — targeting the register's one remaining **High** without
a baseline: **GSTA-02** (the regulation-34 numerator doctrine).

## 1. The validation ledger (Wave A — the fresh audit)

| Row | Verdict |
|---|---|
| The P350 changes (the confirm rowcount; the pepper gate at both mint tops; the three settings literals) | **Re-verified sound** at HEAD |
| The P351 changes (the orchestrator mint + the idempotent append — `reinit` keeps `.docker.env`, so every path is covered; the compose REQUIRED rows; MFAA-09's docstring) | **Re-verified sound** at HEAD (the append re-proven live in P351) |
| The standing loop (the mirror) | **Verified green**: zero-filing 20/20 exit 0; the live harness 46/1/47 (the one failure the registered F-05 row); the browser probe 8/8 zero page errors; the mobile nav 12/12 — no Tailwind v4 bug, the fifteenth consecutive sprint |
| The web gates | vitest 195/1565 with the coverage ratchet green; tsc 0; eslint 0 (the web tree untouched since P347) |
| MFAA-08/10/11; MFAA-02 (design); MFAA-05; MFAA-07 (proposal annexed) | REGISTERED (unchanged) |
| F-06…F-12 (+ the z-sandbox env's two MFA keys — the rebuild checklist); F-05; M-01b; a live Docker boot; the v1.2.110 family | REGISTERED (unchanged) |
| GSTA-01 (relabel) / GSTA-03/06/07 / F-04/GSTA-04/05/08 | REGISTERED — the tax/accounting-owner rulings (GSTA-01's facts landed at P349) |
| **GSTA-02 (High — the register's one remaining High without a baseline)** | **THE WAVE'S TARGET** — the P156 disclosure-only doctrine vs the delegated audit's 7.1(d)(ii) recommendation. The mechanics verified at HEAD: `generate_f5` never reads the classification (the p157 doctrine pin holds); the reg35-satisfied branch adds ES33 to the numerator at `return_service.py:1569`; the LPA annual branch mirrors the same split at `:4300`; the serializer discloses `org_classification` + `reg34_caveat`. **The baseline lands this wave (Wave B); the ruling stays the tax owner's.** |

## 2. The waves

**Wave B — the GSTA-02 baseline (facts → options → recommendation):**

- **B1 — the freeze-pin gate** (`tests/security/test_gsta02_ruling_freeze_p352.py`,
  3 rows, characterization pins — GREEN on arrival by design, the Mode-D
  contract): (1) `generate_f5`'s source does not read the classification — the
  pending-ruling freeze, the failure message naming the baseline doc and the
  deliberate flip option (b) would make; (2) the LPA annual branch carries the
  same reg33 split — the second site any option-(b) change must move in-step;
  (3) the serializer's disclosure keys (`org_classification`, `reg34_caveat`)
  — the disclosure contract that survives every option.
- **B2 — the baseline document** (`docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md`):
  the verified mechanics; the concrete fixture delta (the P156 substrate —
  taxable 100k + ES33 10k + non-reg33 3k + residual 450 — computes **97%**
  recovery under the standard+reg35 branch and would compute **88%** under
  7.1(d)(ii), a 9-point reduction on the same figures); the blast radius (the
  p157 doctrine pin, the two numerator sites, the caveat copy, the harness/e2e
  unaffected — a standard org with no ES33); the reg35 interplay note; the
  three options with tradeoffs; the recommendation (b); **the ruling stays the
  tax owner's**.

**Wave C — corpus re-pin + documents + delivery:** the manifest to P352 /
session_709 / backend 6124 → 6127 (+3 the freeze gate), badge 7785 → 7788;
web 1565 / e2e 96 hold; the surfaces the gates name (`grep -E`, one pass);
the CHANGELOG 3.173.0 head; `docs/session_709.md`; the `worklog.md` entry; the
dev-sandbox skill addendum; the local-stack screenshot set; the commit + push
+ email.

## 3. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Wave A — the fresh audit | DONE (§1) |
| 2 | B1 — the freeze-pin gate (3 rows + the baseline-existence row = 4; 3 GREEN-on-arrival + 1 RED until the doc landed) | DONE |
| 3 | B2 — the GSTA-02 baseline document | DONE |
| 4 | The full backend suite + the corpus battery | DONE (6123/4/1 of 6127 — the exact standing four; the battery 134/134 one-pass) |
| 5 | Wave C — the re-pin, the documents, the screenshots, the commit + push + email | DONE |
| 6 | The register (unchanged): F-05; GSTA-01/02/03/06/07; F-04/GSTA-04/05/08; MFAA-05; MFAA-08/10/11; F-06…F-12 (+ the z-sandbox env's two MFA keys); the v1.2.110 family; M-01b; a live Docker boot | REGISTERED — owner rulings |

## 4. Gates recorded this wave

In `docs/session_709.md`: the backend zero-skip run, the vitest run with the
coverage ratchet, the mirror standing loop, the mobile-nav 12/12, the corpus
battery after the re-pin.
