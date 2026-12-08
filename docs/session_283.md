# Session 283 / P136 — the MFA/TOTP core (audit 2's H-02's first leg)

Continuing the standing sprint — **session 283 / P136**, executing
the P135 forward register's head: audit 2's H-02's first leg, the
opt-in TOTP core. The prior session (the one the truncation cut
mid-Leg-B) had landed the whole backend A-leg + the RED web pair in
the working tree; this session completes the GREEN (the mfa-card
component + the mount), the full verification matrix, the docs
corpus batch, and the commit + push.

The walk, as it happened:

The workspace survived with all four services up (PG 5432, Redis
6379, backend :8000 health 200, web :3000); `origin/main` in sync at
`f06ceb2f` (P135 complete + pushed). The working tree carried the
P136 sprint's uncommitted work: the schema rung v1.2.31 applied to
both databases (the totp tables + triggers verified live in PG), the
backend MFA suite already **48/48 GREEN**, the login page's
second-factor step green (5/5), and the mfa-card pair still RED at
the import (the component did not exist).

First live catch, before any code: reading `login/page.tsx` through
the terminal showed `const faStep, setMfaStep] = …` — a *seeming*
syntax error that tsc, vitest AND esbuild all passed. The hex dump
was ground truth: the file's real bytes are `const [mfaStep,
setMfaStep]` — the terminal display layer EATS the two-byte
sequence `[m` (the ANSI-escape processor) from every textual read
(grep / sed / git-diff / even Python's repr *output*). The §9
display-mangling trap, now proven to bite in reads, not only in the
write path the earlier sessions documented.

The card's GREEN, TDD-first: the mfa-card test contract drove the
component. Second live catch: a scratch RTL probe (two sibling `<p>`
elements — the raw secret + the full provisioning URI) proved
`findByText(/secret/)` **throws on multiple matches** (getNodeText
matches any element whose direct text contains the substring — and
the URI contains the secret). The honest DOM shape: the full
provisioning URI is the ONE text surface, the secret rides a
readonly input (the GitHub manual-entry pattern) — both test
assertions pass exactly once each. Then the mock-shape catch: the
test's rejected values are plain `Error`s carrying `code`, not
`ApiError` instances — the `refusalMessage` seam renders the typed
message either way. The card mounts in the settings client; the
login-step pair had been green already.

The gates, in the canonical order: vitest full **961/961** · tsc
**0** · eslint **0/0** (three `_args` unused warnings in the RED
test file fixed — `()` is assignable to the typed behaviour) ·
backend full **2346 + 4 doc-truth RED** (the expected mid-sprint
state — the docs still carried the v1.2.30-era counts) · ruff
**0** (the E098 gate's `_F` alias, the test file's import order /
nested-with / long-line) · mypy ratchet **698** — the growth triage:
the stash-diff against the clean P135 tree isolated the NEW errors
to the sprint's own files; fixed in-tree (the service's typing + the
None-guard on `verify_login_code`, the serializers' type params, the
views' DRF-union narrowing via `_mfa_caller` — the members.py P133
pattern) — the ratchet back at **683≤823, ZERO growth**. Then
e2e:full **81/81 ×2 both first-run clean** · rls_smoke **13/13** ·
the Docker static gates **14/14** · env sweep **zero drift** (27
reads / 28 keys — the two new MFA keys templated) · the
mobile-nav-audit script **17/17** — the NINETY-EIGHTH consecutive
verdict: NO TailwindCSS v4 bug.

The docs corpus batch: the manifest bumped FIRST (backend 2350 /
web 961 / badge 3392), then the pinned surfaces (the README badge +
intro + Backend row + expected-count; CLAUDE 2.133.0 + the Frontend
row; PAD's Test Coverage row; DEPLOYMENT's §7) · DEPLOYMENT (the
P136 revision preamble + §4's 36-tables/37-objects + §12.9 the MFA
enrollment runbook + the E098 rotation note + §13's v1.2.31 ladder
rung) · the API guide 3.70.0 (the P136 Addendum — the login
envelope's `totp_code`/`mfa_required` semantics + the four
`/auth/mfa/` curl journeys) · CHANGELOG · AGENTS/CLAUDE heads · both
posters · the sandbox skill (§0's convention 7, §3's verify
comments, §8's numbers). The doc-truth gates re-ran **8/8 GREEN**
and the full backend suite closed at **2350 passed, 0 failed, 0
skipped** — the exact manifest number.

The screenshots: the 8 standing surfaces incl. the sprint's own (the
settings MFA card + the enrollment step — the QR + the manual-entry
secret + the code field) captured through the real UI login path,
**1336-1343**, all pixel-verified (the dark-theme density trap
caught live: the surfaces are ~99.7% non-white — the probe's
upper-bound was wrong for the palette; the gray-level spread is the
honest uniformity check).

The push: the whole changeset (minus the one-shot rung/pin helper
scripts — the standing convention) committed to `main` and pushed
through the SSH wrapper; the key destroyed after.

**The delivered register:** the P136 plan · the schema rung
v1.2.31 · the backend TOTP core + the E098 gate + the three
`/auth/mfa/` endpoints · the login second factor · the settings MFA
card · the DEPLOYMENT §12.9 runbook · the API guide 3.70.0 · both
posters · the screenshots · this worklog entry + this log.

**Next (the P137 register):** H-02's second sprint — the
WebAuthn/passkey half + the per-operation step-up + the
breach-corpus screening + the security-alert emails; then the MFA
e2e journey, the H-01 live half, F-05's deeper half, I-03's
cash-discount half, the live Docker proof, the IRAS API filing.
