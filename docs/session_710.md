The z-mirror env doc covers the mirror family only — no P351 drift. Now the fresh audit's deeper question: the register's one remaining **High** without a baseline is GSTA-02 (the P156 disclosure-only doctrine vs the delegated audit's 7.1(d)(ii) recommendation). Following the P348/P349 pattern (facts-for-ruling baselines), establish its baseline. First, the blast radius — which tests pin the current numerator:
The disclosure-only doctrine is pinned by test_p157 (`"DISCLOSURE-ONLY: the classification never moves the compute"`) — a doctrine change is precisely an owner ruling. Read the test fixture's concrete figures to compute the option-(b) delta for the baseline:
The fixture gives the concrete delta: standard+reg35 → numerator 110k/113k = **97%**; the 7.1(d)(ii) branch → 100k/113k = **88%** — a 9-point recovery-rate reduction on the same figures. That's the materiality. Check the reg35 interplay and the `reinit` path for the P351 append, then write the plan:
`reinit` keeps `.docker.env` (volumes only) — the P351 append covers every path. The fresh audit is complete: P350/P351 sound, the standing loop green, and the register's one remaining **High** without a baseline is GSTA-02. The wave: establish its ruling baseline (the P348/P349 facts-for-ruling pattern) with a small freeze-pin gate. Verify the pin sites:
Two reg35/numerator sites (the compute at :1569 and the annual LPA at :4300) — both in the blast radius. Writing the P352 plan:
B1 — the freeze-pin gate:
The intended RED shape (3 freeze pins green, the baseline row red). Now B2 — the baseline document:
Path bug — `BACKEND.parent` is `apps/`, not the repo root. Fix:
**4/4 GREEN** and the p156/p157/LPA regression families all green (40 passed). Ruff + mypy + the ratchet, then launch the full suite:
Suite running. The corpus re-pin — manifest (6124 → 6127, badge 7785 → 7788):
The surfaces sweep (`grep -E`, one pass):
CHANGELOG 3.173.0 head:
Boot the local stack for the screenshots while the suite runs:
Write the session log and worklog while the stack boots:
Screenshots **7/7**. Stop the servers and update the plan statuses while waiting for the suite:
**6123/4/1 of 6127** — the count lands exactly (+3). Verify the four are the standing rows:
The exact standing four (3 environment + 1 timing). The corpus battery:
**Corpus battery 134/134 GREEN — one pass.** Finalize the session log, update the plan, commit:
Prose false-positives only. Commit:
The push — shim, key, dry-run, push:
**Pushed and verified: `refs/heads/main @ 103b1a7 == local HEAD`.** Cleanup, scan, and the notification:
Email delivered (HTTP 200). Record the wave's durable lessons:
The tree is clean; everything is pushed and verified. The wave is complete.

## P352 — complete, committed, and pushed

**Push.** Commit `103b1a7a` on `main` (32 files, no new branch), pushed through `docs/ssh_git_wrapper_v3.py`: `remote verified: refs/heads/main @ 103b1a7 == local HEAD` — independently confirmed via `ls-remote`. The deploy key and shim are shredded/removed; the pushed diff carries zero key material (the 7 tree hits are the pre-existing wrapper/skill detection strings, none touched). The completion summary was emailed to your AgentMail inbox (HTTP 200).

**The wave — the GSTA-02 ruling baseline.** The register's engineering rows are exhausted; every remaining row is an owner ruling. Following the register's own P348/P349 pattern (facts-for-ruling), the one remaining **High** without a baseline now has one — [GSTA02_REG34_NUMERATOR_BASELINE_P352.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md):

- **The verified mechanics** — `generate_f5` never reads the classification (the p157 doctrine pin holds); the reg35 branch adds ES33 to the numerator; **plus a second site the delegated audit's fix note never named** — the annual LPA branch at `return_service.py:4300` mirrors the same split, so any change must move both in-step.
- **The concrete delta** — the P156 fixture computes **97%** recovery under the standard branch vs **88%** under 7.1(d)(ii): a 9-point over-claim for a regulation-34 business on the same figures, reachable review-free on the plain-filed path.
- **The three options with tradeoffs** — recommendation (b), the 7.1(d)(ii) branch. **The ruling stays the tax owner's.**
- **The freeze gate** (`test_gsta02_ruling_freeze_p352.py`, 4 rows) pins the pending state — three characterization pins GREEN-on-arrival by design plus the baseline-existence row — so your ruling, when made, is a deliberate in-step change, never drift.

**Gates.** Backend **6123/4/1 of 6127** — the count lands exactly (+3); the four are the exact standing set. The corpus battery **134/134 GREEN — the second consecutive one-pass**. Vitest 195/1565 with the coverage ratchet green; tsc/eslint 0; mypy 3425/3425; ruff clean. The standing loop on the mirror: zero-filing **20/20**, browser probe **8/8**, live harness **46/1/47** (the one failure the registered F-05 row), mobile nav **12/12** — no Tailwind v4 bug, the fifteenth consecutive sprint. Screenshots **7/7** under `docs/screenshots/*-p352*`. Corpus re-pinned **6127 / 1565 / 96 / 7788**; CHANGELOG 3.173.0; schema v1.2.109 holds.

**Registered (owner rulings — baselines now landed for GSTA-01 @ P349, MFAA-05 @ P348, GSTA-02 @ P352):** F-05 mirror-side; GSTA-01/02/03/06/07; F-04/GSTA-04/05/08; MFAA-05; MFAA-08/10/11; F-06…F-12 (+ the z-sandbox env's two MFA keys for your rebuild checklist); the v1.2.110 family; M-01b; a live Docker boot.

Key documents: [REMEDIATION_PLAN_2027-01-02_P352.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/REMEDIATION_PLAN_2027-01-02_P352.md) · [GSTA02_REG34_NUMERATOR_BASELINE_P352.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md) · [session_709.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/session_709.md) · [worklog.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/worklog.md).
