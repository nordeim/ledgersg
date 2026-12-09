# Session 272 / P129 — the Peppol identity single-sourcing + the full tax-invoice completeness gate

Continuing the standing sprint — **session 272 / P129**. The workspace
survived the recycle (PG data + redis binary + venv + node_modules +
chromium intact; only the servers restarted); the git pull brought the
user's session-log commits (`aaa37b3d`: session_271/272 + the four
`setup_leg_*.sh` scripts).

**The environment legs re-verified against the repo's own setup
scripts** (`docs/setup_pg_z.sh` + the four `docs/setup_leg_*.sh`):
PG 17 accepting connections with both databases verified at
35/117+Django-framework tables, Redis PONG, the backend :8000 login
200 against the intact canonical substrate, the web :3000 probe 307.

**The baselines reproduced before any change:** pytest 2099 · vitest
930/930 · tsc 0 · eslint 0/0 · mobile-nav 17/17 (the 84th verdict)
· mypy 684≤823 · env sweep zero drift.

**The sprint executed the P128 forward register's first item — the
two strongest remaining single-sprint legs (TDD RED-first):**

- **H-01's code half (audit 2, High)** — the Peppol identity
  single-sourcing: `apps/peppol/peppol_profiles.py` is the ONE shared
  constant module (ProfileID `urn:peppol:bis:billing` +
  CustomizationID `urn:peppol:pint:billing-1@sg-1` — the values
  confirmed live against IRAS's e-Tax guide, IRAS's API spec, and
  IMDA's TX2 annex); both services import it; the 9 fixtures'
  profile_id slots flipped to the canonical value; the P129 identity
  suite gates single-sourcing by IDENTITY + PARSED-XML element
  equality (Invoice + CreditNote legs) + the fixture sweep. The live
  sandbox DELIVERED receipt stays registered forward (needs a
  daemon/network host).
- **F-03 (audit 1, Medium)** — the full tax-invoice completeness
  gate: the approval of a GST-registered org's SALES_INVOICE above
  S$1,000 incl. GST now requires the customer's name AND address
  (typed 400, inside the atomic block, before the number allocation;
  the simplified ≤ S$1,000 carve-out holds; the 1000.00/1000.01
  boundary rows). The canonical substrates (conftest contact,
  bootstrap POST+PATCH, compactor profile, the two e2e spec contacts)
  now mint the address.
- **The Docker review round:** the four deployment files re-reviewed
  against the P93–P128 posture — intact, byte-verified, 58/58 static
  gates green, no new defect.

**The verification matrix (all green):** backend **2112 ×2** (+13) ·
vitest **930/930** · tsc 0 · eslint 0/0 · ruff 0 · mypy 684≤823 ·
e2e:full **81/81 ×2** (both runs post-fix, first-run clean) ·
rls_smoke **13/13** · corpus gate green (badge **3123**) · Docker
static gates **58/58** · doc-truth gates green (re-run AFTER the doc
batch) · env sweep zero drift · mobile-nav **17/17 — the 85th
consecutive verdict: NO TailwindCSS v4 bug** · screenshots
**1280-1287 — all pixel-verified**.

**The docs batch:** the P129 plan · CHANGELOG · the manifest + the
corpus surfaces (README badge/suites/Backend Suite row + the
Component-status Backend row v0.9.3 · PAD Test Coverage row ·
DEPLOYMENT expected-count · the sandbox skill §8) · the AGENTS/CLAUDE
heads (CLAUDE 2.126.0) · DEPLOYMENT (the P129 revision preamble) ·
the API guide 3.63.0 · both posters (2112/3123) · the Docker
review-round note in README/AGENTS/CLAUDE · the worklog + this
session_272 log.

**The forward register (P130 candidates):** audit 1's F-04 · F-01 ·
F-06 (schema v1.2.27) · audit 2's M-04 · M-03 · M-01's ladder ·
H-01's live half (the sandbox DELIVERED receipt) · the long-term H-02
MFA register.
