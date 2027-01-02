# REMEDIATION PLAN — P353 (session 711, 2027-01-02): the GSTA-03 ruling-baseline wave

The owner's `docs/session_710.md` is the verbatim capture of the P352 completion —
no new code, no new reports, no new rulings. The register's engineering rows stay
exhausted; this wave continues the register's own facts-for-ruling pattern
(P348 MFAA-05 → P349 GSTA-01 → P352 GSTA-02), landing the next baseline:
**GSTA-03** — the De Minimis Box-7 treatment + the longer-period adjustment's
coverage gaps (the register's remaining Medium statutory row without a baseline).

## 1. The validation ledger (Wave A — the fresh audit)

| Row | Verdict |
|---|---|
| The P350/P351/P352 changes | **Re-verified sound** at HEAD (mfa_service ×3 sites, the settings trio, the orchestrator/compose MFA pair, the docstring; the freeze gate 4/4) |
| The standing loop (the mirror) | **Verified green**: zero-filing 20/20 exit 0; the live harness 46/1/47 (the one failure the registered F-05 row); the browser probe 8/8 zero page errors; the mobile nav 12/12 — no Tailwind v4 bug, the sixteenth consecutive sprint |
| The web gates | vitest 195/1565 with the coverage ratchet green; tsc 0; eslint 0 (the web tree untouched since P347) |
| GSTA-01 (facts @ P349) / GSTA-02 (baseline @ P352) / MFAA-05 (triage @ P348) | REGISTERED — the baselines stand for their rulings |
| **GSTA-03 (Medium — the De Minimis + LPA coverage)** | **THE WAVE'S TARGET** — the mechanics verified at HEAD: (1) `compute_de_minimis` is "DISCLOSURE ONLY, never an auto-claim" (`calculation_service.py:613`-); the computed Box 7 grows by the apportioned residual only (`return_service.py:1637`) — the IRAS Appendix-3 worked example claims the residual in FULL in a satisfied quarter; (2) `propose_lpa` rides only the Apr-Jun quarter (`lpa_not_first_period`) — monthly filers and the 1 May/1 Jun tax-year registrants (para 8.4 rows 2-3) have no LPA surface; (3) the annual "claimed" sums the stored `apportioned_input_tax` (`:4263`), misstating the delta whenever Box 7 was filed with an override; (4) no para-8.6(a) arm (the no-adjustment case when exempt supplies arose only in the last period). **The baseline lands this wave (Wave B); the ruling stays the tax owner's.** |
| GSTA-06 / GSTA-07 / F-04 / GSTA-04/05/08 / GSTA-01 / GSTA-02 / F-05 / F-06…F-12 / MFAA-05 / MFAA-08/10/11 / the v1.2.110 family / M-01b / a live Docker boot | REGISTERED (unchanged) |

## 2. The waves

**Wave B — the GSTA-03 baseline:**

- **B1 — the freeze-pin gate** (`tests/security/test_gsta03_ruling_freeze_p353.py`,
  ~4 rows, characterization pins — GREEN on arrival by design): (1) the
  disclosure-only pin (`compute_de_minimis`'s docstring contract + the
  Box-7-grows-by-apportioned site); (2) the Apr-Jun-only LPA guard (both typed
  refusals); (3) the claimed-derivation site (`q.apportioned_input_tax` — the
  override-blind sum); (4) the baseline-existence row.
- **B2 — the baseline document**
  (`docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md`): the verified mechanics; the
  concrete figures (the delegated audit's Appendix-3 pair: computed 9,708.25 vs
  the guide's 10,112.76 in a satisfied quarter — the under-claim shape, no
  penalty exposure, recoverable by override or within five years); the blast
  radius (the p156 LPA test family's pinned verdicts, the Box-7 derivation
  chain, the GL posting, the `provisional` constant); the options with
  tradeoffs; the recommendation; **the ruling stays the tax owner's**.

**Wave C — corpus re-pin + documents + delivery:** the manifest to P353 /
session_711 / backend 6127 → 6131 (+4 the freeze gate), badge 7788 → 7792; web
1565 / e2e 96 hold; the surfaces the gates name (`grep -E`, one pass); the
CHANGELOG 3.174.0 head; `docs/session_711.md`; the `worklog.md` entry; the
dev-sandbox skill addendum; the local-stack screenshot set; the commit + push
+ email.

## 3. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Wave A — the fresh audit | DONE (§1) |
| 2 | B1 — the freeze-pin gate (~4 rows) | DONE (3 characterization pins + the baseline-existence row; 4/4 GREEN) |
| 3 | B2 — the GSTA-03 baseline document | DONE |
| 4 | The full backend suite + the corpus battery | DONE (6127/4/1 of 6131 — the exact standing four; the battery 138/138 one-pass) |
| 5 | Wave C — the re-pin, the documents, the screenshots, the commit + push + email | DONE |
| 6 | The register (unchanged): GSTA-03 (baseline this wave); GSTA-01/02; GSTA-06/07; F-04/GSTA-04/05/08; F-05; MFAA-05; MFAA-08/10/11; F-06…F-12; the v1.2.110 family; M-01b; a live Docker boot | REGISTERED — owner rulings |

## 4. Gates recorded this wave

In `docs/session_711.md`: the backend zero-skip run, the vitest run with the
coverage ratchet, the mirror standing loop, the mobile-nav 12/12, the corpus
battery after the re-pin.
