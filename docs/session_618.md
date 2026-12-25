# Session 618 — P306 (2026-12-26): the writer's own doctrine + the era's own gate

The sandbox was FULLY reset again — the sixth recycle (the repo, the
venv, node_modules, and Redis all wiped; the PG data dir alone
survived, partially: the same empty-subdirectory loss
`pg_notify/pg_stat/pg_tblspc/pg_logical/{snapshots,mappings}`,
re-created the established way) PLUS a NEW recycle-damage class: the
`usr/share/postgresql/17/timezonesets/` tree was PARTIALLY dropped —
the alphabetically-first files survived but `Default` (the file the
server's own default `timezone_abbreviations` parameter reads) was
gone, and `pg_ctl` answered `FATAL: invalid value for parameter
"timezone_abbreviations": "Default"`. The setup script's P63/M2 guard
checks the timezonesets DIRECTORY'S EXISTENCE, so the partial file
loss within it never triggered the re-extraction — the recovery
re-extracted the four debs over the root tree, and the server started
(REGISTERED: the guard's one-line hardening probes the `Default` file
itself — a register for the next environment-side pass). The rebuild
ran the repo scripts' four legs + the `.env` contract +
`manage.py migrate` + both dev servers (API health `healthy`; login
200 — the substrate's 137 users survived). The census re-observed
**48/158 on BOTH databases BEFORE any change** — the P305 baseline
intact. git fetch answered ZERO commits behind: HEAD `056fd023` WAS
the owner's latest — no new audit landing this round; the wave's
audit inputs were the standing mandate's own (the P305 changeset
self-audit) plus the P305-registered CON-M2 FROM-version residual.

The wave's inputs (the standing mandate over commits `ac3d15be` +
`056fd023`, the three channels): the fresh-eyes subagent register —
the P305 capture-side change verified behaviorally exact (the subagent
EXECUTED the old and new function bodies side-by-side over all four
pinned shapes: no OLD-caught form missed by NEW, no new false-silent
escape; the t8 pin RED-first verified, not just claimed; the mock
targets correct; the archive redaction complete 27/27; the corpus
re-pin consistent across all 17 named surfaces) — with the residue:
**F1 the WRITER-side truncation escape** (the family's seventh
surface: `scripts/_stamp_schema_rung.py:32`'s `_header_version()`
still carried the P305-era truncating regex `Version:\s+(\d+\.\d+\.\d+)`
— a hand-edited 4-part file header `'1.2.101.1'` truncated to
`'1.2.101'`, PASSED `_is_canonical_triplet` [the truncated prefix IS
canonical], and the ledger row was UPSERTed with the phantom value —
the writer-side twin of the exact truncation class the P305 commit
message declared completed on the check side; reproduced at source by
the session's own probe); **F2** the widened regex's first-match
anchoring (latent, no live impact — the live file carries exactly ONE
canonical `Version:` site; a hypothetical dual-site probe confirmed
the semantic difference); **F3** the "mobile-nav 17/17" stale-era
label on the three re-pinned status lines (the current-era probe is
the 11-point one — the 72nd/73rd consecutive); **F4** the CHANGELOG
3.127.0 entry's trailing-dot mechanism prose imprecision (the
`len==3` short-circuit is the mechanism; the empty-`isdigit` path
belongs to the `'1.2.'` shape); F5/F6 informational (the
pre-existing-stale-cells N-3 class; the `.abc`-shape capture naming).
The owner's landing: none (no new commits after P305's session_617
transcript) — the register re-validation held the standing rows
unchanged (the GitHub API branch-protection probe RATE-LIMITED from
this sandbox this session — the unauthenticated quota; the
eleventh-consecutive posture assumed HELD, no action either way).

The plan (validated before writing — every row re-checked at HEAD
first): `docs/REMEDIATION_PLAN_2026-12-26_P306.md` — the finding
register, the two waves, the gate matrix, the open decisions (the
fresh-eyes F1 dispositioned FIXED this wave; the CON-M2 doctrine
pass honored with the P305-documented adoption trap as the design
constraint).

- Wave A (the writer's own doctrine — the fresh-eyes F1 row): the
  E111 family's WRITER-side completion — `_header_version()`'s
  capture widens to the SAME full dotted-digit run the check side
  carries (`Version:\s+(\d+(?:\.\d+)*\.?)`) AND the read boundary
  gains the canonical refusal: a NON-canonical capture answers the
  typed SystemExit naming the raw value and the expected form (the
  P292/C2 + P293/A2 refusal family the boundary already answers for
  the unparseable shape). The 4-part header, the trailing-dot shape,
  the 2-part shape, the Nd header, and the leading-zero header all
  land in the typed refusal — never a truncated canonical prefix
  stamped as the phantom current version. The canonical capture is
  byte-identical — `'1.2.101'` stamps exactly as before (the live
  file's single header site verified). **t1 RED-first observed on the
  pre-fix tree** (the current function answered the truncated prefix
  `'1.2.101'` silently — the phantom-stamp path; the probe verified
  the old pattern captures `'1.2.101'` from `'1.2.101.1'` at source)
  + t2 the trailing-dot + t3 the canonical control + **t4 the F2
  anchoring rider** (the live schema file's header census pinned:
  exactly ONE `Version:` site, canonical — the latent dual-site
  class surfaced at pin time) + t5 the loose shapes. The E111 family
  slice 8 → 13 across its four files. Backend **5143 → 5148**.
- Wave B (the era's own gate — the CON-M2 FROM-version residual's
  closure, the P305-registered doctrine-class row): the shared module
  `scripts/_rung_pre_flight.py` gains `era_pre_flight_gate` +
  `era_gated_databases` — the FROM-aware verdict vocabulary
  (LEDGER-AHEAD: the ledger's presence proves ≥ v1.2.83 > any era
  rung; CENSUS-AHEAD: strictly above the rung's era on BOTH dims —
  MIXED pairings refused fail-closed; fresh-boot: no core schema;
  proceed: the census ∈ the script's FROM_PAIRS; refused: the typed
  CENSUS DRIFT exit BEFORE the DDL), the strict `^\d+/\d+$` parser
  (fail-closed on any other shape), the explicit host/user parameters
  (never the shared gate's os.environ seams — the era scripts' auth
  is heterogeneous), and the empty-FROM_PAIRS typed refusal. **The 13
  pre-P244 era scripts adopt the gate before their DDL**
  (`apply_p227_bodies.py` + `apply_p228`–`apply_p243`, rungs
  v1.2.70–v1.2.82 — each script's `RUNG_VERSION` + `FROM_PAIRS`
  derived from the schema file's OWN rung-comment chain: the 42/141
  HOLD era through v1.2.77; p239 42/141→43/144 [ONE table + THREE
  policies]; p240 →44/147; p241 →45/150; p242/p243 HOLD 45/150 — the
  chain arithmetic verified: 3 rungs × (1 table + 3 policies) =
  42→45 tables, 141→150 policies) — with the p244/p245
  `sys.path.insert` bootstrap idiom carried into all 13 (the
  changeset audit's F1: the bare top-level sibling import broke
  `runpy.run_path` from a foreign cwd — the pinned portability test
  went RED until the bootstrap landed). The adoption trap honored:
  a ledger-bearing volume answers the typed already-ahead skip — **the
  live drill observed the typed exit 3 on ALL 13 scripts against the
  current volumes** (the era scripts' current-tree re-run posture is
  now the typed no-op; the census re-verified 48/158 after — the DDL
  never ran); a pre-ledger volume (core present + the ledger absent —
  the exact state the shared gate REFUSES as damaged) proceeds with
  its census FROM-pair pre-checked BEFORE the DDL — a genuine pre-.83
  baseline is NEVER refused, and a wrong-baseline volume aborts
  BEFORE mutation (the register's own demand, closed).
  `apply_p241_rung`'s own census allow-list widened to the p243
  treatment (`{"45/150","48/157","48/158"}` — the design audit's HIGH
  finding #1: the pre-P306 shape demanded `48/157` strictly, the
  CON-M2 class live at p241 on the current tree). +36 pins RED-first
  (`tests/security/test_era_pre_flight_p306.py`: t1–t8 the verdict
  matrix [t4 THE trap-honoring pin — a genuine pre-ledger FROM-pair
  volume PROCEEDS, never the damaged-volume refusal; t6b the mixed-
  pairing fail-closed pin; t7 the live exit-3 pin; t8 the strict
  parser pin], t9/t10 the 13-script source pins ×13 each [the gate
  call + the constants + the gate-precedes-the-DDL runtime ordering +
  the raw-DBS-loop ban], t11 the p241 allow-list pin). Backend
  **5148 → 5184**. The doctrine-class row's own fresh-eyes audits
  (the P304 decision-#2 principle): the DESIGN audited BEFORE
  implementation (the verdict matrix, the trap-honoring, the
  FROM-pair chain verified against the schema's own rung comments —
  never DEPLOYMENT's drifted ladder; the audit's own find: **the
  7-cell "47/151" census-drift family** across DEPLOYMENT/AGENTS/
  CLAUDE contradicting the schema's own chain [the P241/P242/P243/
  P244/P245/P249 ladder rows] — corrected this wave; the HIGH
  findings shaped the implementation: p241's widening + the explicit
  host/user wiring) AND the CHANGESET audited before the commit (the
  F1 run-path portability regression, the F2 I001 form, the F3 mypy
  annotations on the new pins, the F5 empty-FROM_PAIRS guard — all
  fixed in-step).
- Wave C (the standing deliverables): the mobile-nav 11-point probe —
  the **73rd consecutive** no-Tailwind-v4-bug proof (live at 375×812
  through the real UI login on a freshly minted pair — the register +
  verify-email/confirm ceremony with the token extracted from the
  `core.email_outbox` row; the 11 points: the hamburger
  aria-expanded flip, the 8-link drawer, the computed
  `transition-property: transform, translate, visibility`, the live
  drawer contract, the link navigation with auto-close to `/reports/`,
  Escape, the backdrop coordinate click at edge coords, the X button,
  the backdrop unmounted-after-close, zero console/page errors) —
  **executed BEFORE the wave's changes**; the five-shot screenshot set
  PIL-verified 5/5 md5-unique (the login shot after storage clear +
  reload; the reports shot via the in-app nav anchor); the .env.example
  zero-drift sweep (the 48-row backend file covering every code-read
  variable — the comm-sweep answered zero drift; the web's keys
  covered — the commented rows + the framework built-ins; the root
  index intact); the vitest + playwright suites re-verified green via
  the established lanes (no config churn; **the e2e runner's
  backend-log seam found this session**: the substrate bootstrap reads
  the backend console log for the verification token —
  `E2E_BACKEND_LOG` defaults to `/tmp/backend.log`, and the dev
  server launched with its own log path answered nothing there; the
  export to the dev server's actual log path fixed the bootstrap);
  the F3 label re-aim ("mobile-nav 17/17" → "11/11" on the three
  status lines — the current probe form; `rls_smoke 17/17` is a
  different real gate and stays); the F4 CHANGELOG mechanism-clause
  correction (in-step, the living-truth surface — the current-era
  entry); the corpus re-pin AFTER the definitive observation — a
  COUNT-CHANGING wave: pytest **5184**, vitest **1394**, e2e **86**,
  badge **5184+1394+86 = 6664** (the manifest note re-aimed to the
  P306 narrative + `session_618`; the runner expect-lines 5143 → 5184
  ×3 sites — the p178 parity law; the version cells 3.127.0 →
  3.128.0; the orchestration script 2.46.0; ledgersg_SKILL 2.82.0;
  the API guide's P306 Addendum; the poster's count cells + the
  sprint label + the plan links + the meta description; the docker
  family's count rows; the Hostinger rows + the arithmetic label
  `P245→P306`; the PAD's Test Coverage rows; the CLAUDE backend row;
  the dev-sandbox SKILL's P306 session notes at the ladder top).

The definitive gates (all observed first-hand): pytest **5184/5184
zero-skip** (the definitive clean run AFTER the full corpus re-pin;
the pre-re-pin run answered 5181 + the 3 re-pin-owed poster-era pins
— the same class as P305's baseline, resolved by the re-pin) ·
vitest **1394/1394** (169 files) · e2e **86/86** (the canonical
`npm run test:e2e:full` minted-credentials runner — the isolated run,
the P305 contention lesson honored; the logout-blacklist teardown
green) · tsc 0 · eslint 0 · npm audit 0 high (both modes) · ruff ×3
0 · mypy 0/0 + tests 3428/3428 · warnings-ratchet 0/0 · census
**48/158 both DBs** (re-verified after the 13-script live drill — no
rung, v1.2.101 HOLDS; the DDL never ran) · `make schema-parity`
PARITY across the 11 dimensions (the direct invocation with the PG
env contract) · mobile-nav **11/11** (the 73rd consecutive, executed
pre-change) · screenshots PIL-verified 5/5 · the durable eyJ sweep
tree-wide → zero live literals (the 3 surviving matches are the
corpus narrative's own detection-pattern documentation strings) ·
badge **6664** (5184+1394+86, recomputed from the observed trio).

The REGISTERED items after P306: the standing rows unchanged (the
owner-side revocation family — the branch-protection probe
rate-limited this session, the posture assumed HELD; the tax-owner
ruling family, FIN-01 netting, OPS-01 pagination, BCRS, SB-I, S-L2,
the step-up sid alignment, the org-FK family, the p243 family's raw
env-honour, the parity gate's fixed scratch name + hardcoded census
ratchet + the D3 views-dimension latent, A2 status-blind membership,
the dropped VERBOSITY belt, the CI-lane follow-ups, D1's ledger
COMMENT [rung-bound], D2's mint family boundary, the t3 header
coupling, the certification-copy phrasing note, the pre-existing
stale cells [the N-3 doctrine class], the loose `isdigit()` sites,
the `.before` hygiene file [owner-bound to CON-C1], Django 6.1 [the
standing skip], z-mirror [owner-side — the next mirror cycle re-aims
at 5184 through the manifest-driven runner]) + the NEW registrations:
the `setup_pg_z.sh` partial-tree guard hardening (the one-line
`Default`-file probe — this session's new recycle-damage class; the
next environment-side pass) and the `apply_p244` fresh-re-load
posture (the design audit's coherence note: the ledger's own rung
rides the SHARED gate, so a genuine held v1.2.82 volume still cannot
reach .83 through the apply family — the fresh-file re-load is the
only path; the adoption trap's one-rung-later instance, registered).

The suggested next step: the next authoring wave's first input is the
P306 changeset self-audit over the same three channels + whatever the
owner's next audit landing carries + the registered environment-side
row (the setup_pg_z.sh guard hardening) if the next recycle repeats
the partial-tree damage class.
