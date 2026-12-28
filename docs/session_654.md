# Session 654 — 2026-12-28 (P323: the box-lane NUMERIC(19,4) bound closure — the magnitude + precision riders — + the dialog family's shared decimal-gate module, the five-dialog same-class sweep)

The session opened mid-wave (the prior context stopped after the plan
`docs/REMEDIATION_PLAN_2026-12-28_P323.md` was saved, the RED families
were written and measured RED, and the GREEN implementation was nearly
complete in the working tree — the resumption discipline: this session
re-verified the GREEN state in THIS sandbox before trusting it — the
P323 backend family re-run 5/5 green, the decimal-gate + dialog
families re-run 27/27 green, the live probes re-fired on the running
stack). The environment survived whole (PG 17 rootless, Redis, the
backend at :8000 bound 127.0.0.1 with /tmp/backend.log, next dev at
:3000). The register assembled by the plan's own validation pass: the
8-report family all closed, the P322 plan's §3 standing rows unchanged
(owner-side + standing watches), the live pillow check (PyPI latest
13.0.0 — the fix release STILL not shipped, L-06 stands), and the
prior session's own fresh-eyes audit on NEW angles (the systematic
same-class sweep over EVERY numeric input surface that POSTs a bounded
value — the wave's own A row, LIVE-verified twice on the running stack
BEFORE the fix: the magnitude rider answered the UNTYPED HTTP 500
`internal_error` on a `1e15` box tender; the precision rider SILENTLY
ROUNDED a `1.00001` write while the response + the notes' delta trail
echoed the un-rounded figure — the certified-vs-stored divergence on
a statutory record, and the divergence derived a filing loop the
re-review could never close).

**Wave A (the backend bound closure, TDD — re-verified GREEN this
session)**: `_validate_override_box_value` gains the two gates the
coverage service's `_amount` has carried since P274 — the magnitude
bound (`abs(box_value) >= Decimal("1000000000000000")` → the typed
ValidationError, the plain-value P206 message convention) and the
precision bound (`-exponent > 4` → the typed refusal, the same
as-tuple exponent arithmetic), the at-bound control
`999999999999999.9999` legal. The 5-row pytest family (the magnitude
refusal, the precision refusal, the at-bound control, the parse +
finite controls) re-run 5/5 green this session. The LIVE re-probes
through the real running stack: both riders answer the TYPED 400s
(`Invalid value for 'box1_std_rated_supplies': 1e15 — box values must
be less than 10^15 (the column's own NUMERIC(19,4) magnitude
bound).` + the precision twin), the row's reviewed state untouched
(still COMPUTED, box1 None) — the dev-server autoreload seam verified
(the running process serves the new code).

**Wave B (the web-tier closure, TDD — re-verified GREEN this session)**:
the shared `src/lib/decimal-gate.ts` module (`isParseableDecimal` — the
P322 dialog-local helper PROMOTED to the canonical seam, the
DECIMAL_GRAMMAR gate keeping JS's looser `Number()` from accepting forms
Decimal refuses ("0x50") — plus `decimalPlacesOf`,
`significantDecimalPlacesOf`, `integerDigitsOf`, the expanded-form
counters riding the STRING never the float, so float64's 17-digit
precision loss cannot misjudge the at-bound value) now backs FIVE
dialogs' input gates: the review-figures exemplar EXTENDED with the
wave's two new bounds; the coverage dialog (previously NO numeric gate
at all); the payment dialog (the finite/2dp/10^13 mirrors —
`Number("Infinity") > 0` passed the positive-only refine); the
declare-final + retained-assets dialogs (the finite/4dp/10^15
mirrors). The 27-row vitest family (13 unit + 14 dialog rows) re-run
27/27 green. The LIVE UI walk through the REAL dialogs (agent-browser):
the coverage dialog's malformed ("abc") + over-precision ("1.00001")
+ over-magnitude ("1e15") probes rendered the inline errors + the
Declare submit stayed disabled (the round-trip NEVER fired); the
review-figures dialog's magnitude + precision probes into the real
Certify-figures dialog rendered the per-box inline errors + the Certify
submit stayed disabled.

**Mobile nav (the standing check)**: the 89th consecutive
no-Tailwind-v4-bug proof — the live 11-point agent-browser cycle
re-probed GREEN this session at 375×812 (the open posture, the compiled
`transition-property: transform, translate, visibility` — the
Tailwind-v4-safe shape, the Escape close, the link-navigation
auto-close + the path navigation, the body lock/unlock) + the canonical
e2e full runner carrying the proof (86/86, 6.6m).

**The definitive close-out gates (this session, sequential per the
4.1GB discipline)**: pytest first run 5329+3 (the 3 pin rows the corpus
machinery detecting the new P323 plan file against the not-yet-re-pinned
poster cells — the working machinery, the re-pin the remedy) → after
the re-pin the pin families green; vitest **1451/1451 (177 files)**;
tsc 0; eslint 0; ruff 0; the mypy ratchets 0/0 (product) + 3428/3428
(tests); e2e **86/86**; the hooks-tier coverage pair recorded at cutoff
(the pin NOT lowered); the `.env.example` zero-drift sweep re-executed
live (backend 47 reads ⊆ 48 keys, web 1 ⊆ 2). 4 P323 screenshots
PIL-verified under docs/screenshots/ (the two gate inline-error states
among them — the wave's own product surfaces).

**The corpus re-pin**: the manifest P323/session_654 — 5332/1451/86/6869
(backend +5; vitest +27); CHANGELOG 3.144.0; the version cells 3.144.0
(AGENTS/PAD) + ledgersg_SKILL 2.97.0 + CLAUDE 2.207.0 + the API guide
3.110.0's P323 addendum (THE API-VISIBLE change this wave: the two new
typed 400s on the review lane's box tender; the p207 guide-head window
widened 74000 → 80000 per its own documented in-step convention); the
poster's P323 family (the wave label, the census note, the prov line's
sprint, the plan links, the sprint tile, the register line, the
foot-prov, the stat-note, the badge cell 6869, the meta description);
the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells + expect-lines; the
docker family (the z-summary's wave label, the z-sandbox skill's §0.1
target, the env-note's wave range, the runner's web expectation, the
docker/README totals row); the hostinger skill's figure rows + the
summand; the dev-sandbox skill's P323 lessons ((a) the resumption
discipline, (b) the corpus-pin first-run signature, (c) the dev-server
autoreload seam, (d) the As-at date-input discipline); worklog + this
log; the commit + the push via the SSH wrapper.

**Standing rows (unchanged)**: z-mirror 镜像重建 owner-side (no mirror
feedback landed), the Django 6.1 standing skip, the C-01/C-02/C-03/H-01/
H-02/H-03 owner-side production blockers, M-04/r3's-M-05 branch
protection (owner-side), L-02's demo-tenant hygiene + L-03's
Cloudflare beacon (deployment-side), **L-06 pillow (the fix release
verified NOT shipped today: PyPI's latest is 13.0.0; upgrade when
13.1.0 ships)**, the hooks-tier coverage pin NOT lowered.
