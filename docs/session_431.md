# Session 431 — the P216 truth-corpus + payment-evidence-bounds wave (2026-12-14)

The owner's continuation session: the sandbox was FULLY-RECYCLED —
the `git clone` was fresh (`7c6fe15e`, the P215 head + the six audit
reports' landing commits), and the §1–§7 rebuild path ran in full:
rootless PG 17 via `docs/setup_pg_z.sh`, the `ledgersg` role + both
databases + the SQL-First schema load (42/141, the `--set
app_password` seam applied at load — the P206 first-baseline
signature avoided by construction), the grants + the P199 statutory
REVOKEs, Redis 7.2.5 built from source (PONG), the venv (Python
3.12.16 / Django 6.0.11), `npm install` + the matching chromium-1208,
the `.env` files verbatim from `.env.example`, the framework migrate,
the canonical substrate bootstrap, both dev servers up (backend
healthy, login 200, web 307).

## The head (the six 2026-12-14 round-10 audit reports — validated, then their four actionable residuals closed)

The six `docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md`
reports were validated against the live tree with the full baseline
matrix green FIRST (pytest 3777/3777 · vitest 1314/1314 · the
mobile-nav family 11/11 + navigation 6/6 live under per-run
credentials — the P23/FE-M1 translate contract, the P13/H-2
visibility contract, the axe scan: **NO TailwindCSS v4 bug at this
tree**). The validation verdict: every code-level row the P206–P215
waves claim closed is genuinely closed (the closure gates green
inside the baseline; the seams re-read at source: the P206 IGDS
refusal, the P206 payment-date persistence, the P207 resolver, the
P208 four-eyes knob, the P209 envelope handlers, the P211
notifications, the P212 Django pin, the P215 host-adaptation seams);
the dev/demo posture family IGNORED per the owner's standing
instruction (the z_sandbox dev env + the demo credentials are the
intentional testing/demo deployment); R9-L6 parked per the P16
doctrine.

The four actionable residuals (each named by ≥3 of the six reports,
each validated at source this session), closed TDD-first — RED
measured 10F/4P on the new module before any fix:

1. **The truth-corpus drift family** — the CURRENT-status surfaces
   the p84 corpus gate did NOT pin: the AGENTS.md + PAD headers'
   P201-era sentence ("pytest 3504 · vitest 1287 · badge 4877 ·
   v1.2.58"), the PAD's Total-Passing row (4,110 vs the manifest's
   5,177) + its Django 6.0.10 stack row + its 39-objects row, the
   CLAUDE backend row (1642 tests / v1.2.11) + the database row, and
   the README roadmap's unchecked `[ ] 2FA/MFA` row (the MFA family
   shipped since P136 — checked + annotated DONE P136→P211). All
   re-aimed at the manifest truth source; the standing gate pins
   them shut.
2. **The three `{value!r}` repr-leak sites** (R10-L2) —
   `return_service.py` 2641/2727/2887 → the plain `{value!s}`
   rendering.
3. **The IGDS whole-dollar presentation tail** (report-4 L-05) —
   boxes 18/19/20 join `_WHOLE_DOLLAR_BOXES` (IRAS: only Boxes 6/7
   carry cents; the exact figures stay in `boxes`).
4. **The payment-date upper bound** (report-6 R10-M3's date half) —
   the serializer bound + the `pay_return` parity seam (the typed
   `future_dated_payment` refusal). The reconciliation redesign
   stays REGISTERED (a schema rung + its own ADR + a dedicated wave).

## The legs

- **Leg A** — the standing gate
  `tests/security/test_truth_corpus_payment_bounds_p216.py` (14
  rows: the five truth-corpus rows reading the manifest directly, the
  repr-leak row, the two IGDS rows, the three payment-bound rows, the
  P215 seam-parity controls). RED 10F/4P → GREEN 14/14.
- **Leg B** — the corrections: the five doc surfaces re-aimed; the
  three repr sites; the whole-dollar set; the two payment bounds.
- **Leg C** — the docs batch: CHANGELOG 3.99.49; the API guide
  3.99.23 (the p207 pin re-aimed in-step); the corpus bump
  `scripts/bump_status_corpus_p216.py` (backend 3777 → 3791, badge
  5177 → 5191: the manifest + README badge/intro/Backend row/expected
  comment + AGENTS/PAD headers + CLAUDE row + DEPLOYMENT §7 + the
  poster's tiles/sprint/prov/plan links + the Hostinger skill's
  figure rows + the TESTING tail + the docker summary + the runner's
  expect-lines); the docker-family P216 addenda (README + the
  z-sandbox SKILL + the env-settings note); the sandbox SKILL §8
  count; this session log + the worklog entry.
- **Leg D** — the full matrix + the live proofs + the screenshots
  (the canonical 8 + the 375px drawer pair).

## The matrix (this session's own runs)

pytest **3791/3791** (exactly 3777 + the module's own 14 rows; ZERO
existing tests moved — the GST family re-proven 572/572 in-step) ·
vitest **1314/1314** (160 files — no web-code change) · ruff ×2 0
(product + the new module clean) · mypy pins hold (product 0/0 +
tests **3441/3441**) · the standing gates green through the bump
(p84 corpus 4/4 · p213 9/9 · p214 13/13 · p215 13/13) · the
mobile-nav family **11/11 + navigation 6/6 live** under per-run
credentials (the standing TailwindCSS v4 verdict re-proven: no v4 bug
at this tree) · the live proofs on :8000 (the health + the login 200
+ the P210 read-posture surfaces).

## The fallout (the honest count)

Three authoring-path lessons closed in-step (the repo-root
`parents[]` depth for the gate's repo-relative reads, the multi-line
blockquote status sentence needing the joined-line matcher, the
era-stamped P15 narrative's historical Django 6.0.10 sentence staying
era-stamped per the P64 doctrine — the gate narrowed to the LIVING
rows). The corpus bump's own in-step re-aim convention fired five
times (the poster tiles + sprint + prov + plan links; the Hostinger
skill's four figure rows; the TESTING tail; the p84 corpus surfaces;
the runner's expect-lines) — all closed in the same step, the
standing convention working as designed.

## Next

The P217 register: the payment-reconciliation redesign (the audits'
M-01/M-03 full form — a schema rung + an ADR); the F7 supersession
chain (report-4's M-01 — the UNIQUE constraint + lifecycle change);
the four-eyes default flip (the owner's policy decision, registered
since P209); the resolver's caller-binding hardening (report-6
R10-L1's SQL-level form); the 14-day privileged MFA window (the owner
decision); the dev-posture family (IGNORED per the standing
instruction); the next audit's findings as the owner directs.
