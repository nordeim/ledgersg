# REMEDIATION PLAN — P304 (2026-12-25, session 614): the file-side's own doctrine + the audit's own honesty

The wave's shape: a **small-counts wave** (backend 5140 → 5142; the
family's last unaligned surface joins the canonical doctrine) over the
standing mandate's two inputs: the **P303 changeset self-audit** over
commit `c408efb4` (the three channels — a fresh-eyes subagent pass + a
personal source verification of every finding + the register
re-validation) **and the owner's post-P303 landing** (owner commit
`e91e06e0` — `docs/session_613.md` + the consolidation register's
wave-4 re-validation §14, all validated at HEAD this session).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P303 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **F1 the manifest note's Wave C sentence misdescribes the wave's own mechanism** | `scripts/status_manifest.json` (the note's "Wave C:" clause) says "the z-sandbox SKILL's P302 upstream brief's parenthetical re-aimed to the P302 changeset's actual content (the off-by-one-wave lag closed)" — the committed end state did something else: the brief was REPLACED wholesale with a P303-labeled brief ("the **P303** upstream brief … the target HOLDS at **5140 / 1394 / 86** at **v1.2.101**", `docker/z-sandbox-tests-execution_SKILL.md:42-54`) by the re-pin; the P302 changeset's actual content appears nowhere in the file (the ladder reads P303 → P296 → P295 …); the intermediate state the note describes was never the committed end state | **Confirmed at source** (the note quoted; the committed brief quoted) — the CHANGELOG/worklog phrasing ("then re-aimed again by the re-pin") is the accurate two-step; the manifest note presents the intermediate as the end state | **ACTIONABLE — rides this wave's re-pin** (the manifest note is a LIVING canonical surface; this wave's note describes THIS wave's actual changes; the F1 class — a note that narrates an intermediate state as the end state — is recorded here so the next note does not repeat it) |
| **F2 four "no test bytes" / "byte-identical" overstatements** | `apps/backend/backend_api_service_docker.sh:14` ("no test bytes"), `worklog.md:7` ("no test bytes" in the comment-only clause — the same entry's lead admits "plus ONE corpus pin re-aimed in-step"), the P303 plan `:184` ("the wave adds no test bytes"), `API_CLI_Usage_Guide.md:7630-7631` ("the guard, its pins, and the E111 verdicts are byte-identical") — test bytes DID change: the p234 pin's regex + its docstring, the t5 module docstring, the base.py guard comment (the canonical surfaces — session_612, CHANGELOG 3.125.0 — carry the accurate qualifier "except ONE corpus pin re-aim"; these four omit it) | **Confirmed at source** (all four sites read; the diff's test-byte changes enumerated) | **ACTIONABLE — the living sites**: the docker script's header (rides the 2.44.0 bump — this wave's header carries the accurate "plus the two file-side pins"); the API guide's sentence qualified at the P304 Addendum. The era-locked sites (worklog's P303 entry, the P303 plan, session_612) stay immutable — the correction documented in THIS wave's log |
| **F3 the P303 log's "the two comment-touched files re-run green 12/12" is a mislabeled count** | the two P303-touched test files carry **8** test functions (t3/t4/t5 = 3; p234 = 5) — re-run this session: **8 passed**; 12/12 is the **p233+p234 corpus-pin pair** (7+5 — re-run this session: **12 passed**), a set p233 of which P303 never touched | **Confirmed live this session** (both runs executed; the counts reproduced) | **Documented** (era-locked history; the honest count rides this wave's log — the F3 class: a re-run count must name the set it ran) |
| **F4 the P303 plan's ".env.example sweep (… the 44 settings reads)" carries the stale P302-era figure** | the live settings reads = **48** (the session log's own 48 is correct; the plan's 44 was born at the P302 era) | **Confirmed** (the plan `:166` vs session_612 `:82`) | **Documented** (the plan is pre-implementation history; every living surface carries 48; this wave's sweep re-observes the count) |
| **F5 the dev-sandbox SKILL's P303 session-notes block sits ONE position too low in the ladder** | `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` — the convention (newest-first, verified against the P302 insertion at `eb7d3617`) reads **P302 (`:2873`) → P303 (`:2885`) → P301 (`:2896`)** — P303 belongs ABOVE P302 | **Confirmed at source** (the three headers enumerated) | **ACTIONABLE — Wave B** (the P303 block moved above the P302 block; the P304 notes block this wave inserts at the top, the convention restored) |
| **F6 DEPLOYMENT.md:1238 carries a duplicated clause on a line P303 touched but did not collapse** | `docs/DEPLOYMENT.md:1238` — "[+23 the P293 rows **(+23 the P293 rows** [the argv seam's completeness 5 + …" — the clause is doubled (the exact F5-class the P302/P303 waves policed); pre-existing at `42c5931e`; P303's edit on the line was the P302→P303 label swap only; README's analog line is NOT duplicated | **Confirmed at source** (the line quoted verbatim) | **ACTIONABLE — Wave B** (the duplicated clause collapsed to one; the lineage chain unchanged) |
| F7 the poster's 41-vs-40 audit-covered-cells split (header vs foot-prov) | pre-existing, the registered N-3 stale-cell class | Confirmed (registered in the P303 plan's standing rows) | REGISTERED (unchanged disposition) |

**The fresh-eyes pass's clean dimensions, recorded**: Wave A's name
correction complete (every living surface verified; the era-locked
reference set intentional); the two .py files genuinely
comment/docstring-only (no behavior bytes); the p234 pin re-aim sound
(both alternation branches verified, no lookahead traps); DEPLOYMENT's
census expects 48/73 with the full rung chain, the four auth_-filtered
query sites; the TROUBLESHOOT_HF_SPACE sibling sites filtered; the
refresh summary's duplicated clause collapsed; the manifest arithmetic
5140+1394+86 = 6620 coherent; the 5 screenshots PIL-verified md5-unique;
no `apps/web` file in the changeset (the web/e2e counts hold by
construction); the register's wave-4 bullets (verified by the owner's
own §14 probes, re-observed here: the durable eyJ sweep tree-wide →
zero live literals — the three matches are the detection-pattern
documentation strings, not credentials; census 48/158 both DBs;
`protected: False` re-observed at `e91e06e0`).

### The owner's post-P303 landing (`e91e06e0`) — validated at HEAD this session

| The owner's change | This session's validation | Disposition |
|---|---|---|
| **`docs/session_613.md`** — the P303 session's continuation narrative (the transcript-style log of the session that produced `c408efb4`) | read in full; the narrative's claims match the P303 changeset and the standing surfaces | closed (owner-side) |
| **the consolidation register's wave-4 §14** — the re-validation evidence log (the loop-closure protocol's second completed round: rows 20/21/22 all actioned by P301/P302 and verified; the corrections register at 26 rows; CON-C3's archive tier fully closed; CON-M2's guard clause-for-clause verdict; the tunnel-hang operational note recorded-and-closed) | read in full; the register's own probes re-observed where cheap (the eyJ sweep, the census, branch protection); the register's 14 open rows all owner-side or ruling-bound — HELD | closed (owner-side; the standing rows' dispositions unchanged) |

### The register re-validation (the standing rows, all HELD)

The owner-side immediate actions (the PAT + lineage revocations, the
git-history scrub decision, branch protection — re-observed
`protected: False` at `e91e06e0`, the tenth consecutive round — the
dev-mirror posture family ignored by design per the standing
instruction, the z_sandbox env settings unchanged); the tax-owner
ruling family, FIN-01 netting, OPS-01 pagination, BCRS, SB-I, S-L2,
the step-up sid alignment, the org-FK family, the p243 family's raw
env-honour + the CON-M2 FROM-version residual (the pre-P244 apply
scripts' DDL-before-census ordering — the named residual, REGISTERED:
the scripts are era-locked apply paths whose rungs are applied
everywhere live; the defense-in-depth re-ordering stays the next
doctrine-class pass's row, not this wave's), the parity gate's fixed
scratch name + hardcoded census ratchet + the D3 views-dimension
latent, A2 status-blind membership, the dropped VERBOSITY belt, the
CI-lane follow-ups, D1's ledger COMMENT row (rung-bound), D2's mint
family boundary, the t3 header coupling, the certification-copy
phrasing note, the pre-existing stale cells (the N-3 doctrine class:
the poster's 41-vs-40 split), the loose `isdigit()` sites outside the
version family (no int() consumer), the `.before` hygiene file
(owner-bound to the CON-C1 remediation). Django 6.1 stays skipped (the
standing instruction). The z-mirror rebuild stays the owner's (the
next cycle re-aims at this wave's 5142 through the manifest-driven
runner). The AgentMail credentials stay staged by design (no SMTP
surface in this wave's scope).

### The environment + the baseline gates (all observed first-hand BEFORE any change)

The recycle kept the services alive for the fourth consecutive time:
rootless **PG 17.12** up (census re-observed **48 tables / 158 RLS
policies on BOTH databases** — the canonical 7-schema filtered form),
**Redis 7.2.5** up (the TCP PING via the venv's redis client), the
backend **.venv** intact (Django 6.0.11, Python 3.12.16), the web
node_modules intact, both dev servers live (the API health `healthy` +
database `connected`; the web dev server answering 307 on `/`). The
baseline gates: pytest **5140/5140** zero-skip (537s) · vitest
1394/1394 (in flight at planning time; the definitive rides Wave C) ·
e2e 86/86 (in flight; the canonical `npm run test:e2e:full`
minted-credentials runner — the definitive rides Wave C) · tsc 0 ·
eslint 0 · `npm audit` 0 (both modes) · `make lint` ×3 0 · `make
lint-mypy` 0/0 · (the mypy-tests + warnings-ratchet lanes in flight at
planning time — the definitive matrix rides §2) · `make schema-parity`
**PARITY ×11** (the direct invocation with the PG env contract) ·
census 48/158 both DBs.

## §1 The waves (every change validated against the codebase first)

### Wave A — the file-side header read joins the canonical doctrine (the P303-registered F6 row, now dispositioned by the doctrine pass)

The registered row (P303's plan, the "next doctrine pass's row"):
the FILE-side header read at `base.py:811-817` — the regex
`Version:\s+(\d+\.\d+\.\d+)` + the naive `int()` parse — accepts the
exact shapes the ledger-side guard has rejected since P301/P302:
a leading-zero header `'1.2.0101'` parses `int('0101')` → 101 → the
tuple EQUATES a canonical ledger — the FALSE SILENT; an Arabic-Indic
(Nd) header `'1.2.١٠١'` parses `int('١٠١')` → 101 → the same
numeric-equal mask. **Both reproduced live this session** (the probe:
the regex matches both shapes; both parse to `(1, 2, 101)`).

The fix (the family's clause-for-clause symmetry on its last
unaligned surface — the guard function's own file-side read): the
parsed header triplet passes through the SAME canonical doctrine guard
(`len(parts) == 3 and all(part.isascii() and part.isdigit() and not
(len(part) > 1 and part.startswith("0")) for part in parts)`); a
malformed header answers a NEW warning arm (id `ledgersg.E111`) —
"the schema file's own header version … is not the canonical triplet
shape — the rung-drift gate refuses to equate a non-canonical header
(a hand-edit past the stamper's gate)" — instead of the false-silent
`[]`. The threat-model note stands in the warning's own prose (the
file is repo-controlled and stamper-gated; the arm surfaces the
hand-edit — the defense-in-depth the family's own never-false-silent
doctrine demands). The existing clean shapes unchanged: a canonical
header over a canonical ledger still answers `[]`.

**TDD (RED-first)**: `tests/security/test_e111_file_header_p304.py`
— t6 the leading-zero FILE header over a canonical ledger answers
the malformed-header warning, never the equated silent `[]` (RED on
the pre-fix tree: reproduced live this session — the header parses
`(1,2,101)`, the stubbed ledger holds `'1.2.101'`, the check answers
`[]`); t7 the Arabic-Indic FILE header answers the same warning arm
(RED: the same equated-silent shape). The file-side stubbing: the
schema read mocked (`pathlib.Path.read_text`) with the malformed
header text; the ledger stubbed canonical (the t3/t4/t5 pattern's
`mock.patch("django.db.connection")` ceremony). Backend **5140 →
5142**.

### Wave B — the P303 changeset self-audit's doc-honesty residue (F1 + F2 + F5 + F6; F3/F4 documented)

- **F1** — the manifest note: THIS wave's re-pin writes the note
  honestly (the mechanism as committed, the F1 class recorded in this
  plan + the session log).
- **F2** — the living overstated sites qualified: the docker script's
  header (the 2.44.0 bump carries the accurate "plus the two
  file-side pins"); the API guide's "byte-identical" sentence
  qualified at the P304 Addendum. The era-locked sites stay — the
  correction documented in this wave's log.
- **F5** — `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`:
  the P303 session-notes block moved ABOVE the P302 block (the
  newest-first ladder restored; the P304 block this wave inserts at
  the top).
- **F6** — `docs/DEPLOYMENT.md:1238`: the duplicated "[+23 the P293
  rows" clause collapsed to one (the lineage chain unchanged).

### Wave C — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **71st consecutive**
  no-Tailwind-v4-bug proof, live at 375×812 through the real UI login
  on a freshly minted pair — the register + verify-email ceremony with
  the outbox-INSERT token extraction);
- the five-shot screenshot set under `docs/screenshots/`
  (PIL-verified, md5-unique; the login shot after cookies clear +
  reload);
- the `.env.example` sweep (zero drift re-observed — the 48 backend
  settings reads; the web's keys; the root index);
- the vitest + playwright suites re-verified green via the established
  lanes (no config churn — the P295+ settled shape);
- the corpus re-pin AFTER the definitive runs — a COUNT-CHANGING
  wave: pytest **5142**, vitest **1394**, e2e **86**, badge
  **5142+1394+86 = 6622**; the manifest note re-aimed to the P304
  narrative + `session_614`; the runner expect-lines 5140 → 5142 (the
  p178 manifest↔runner parity law); the version cells 3.125.0 →
  3.126.0; the orchestration script 2.44.0; ledgersg_SKILL 2.80.0;
  the API guide's P304 Addendum; the dev-sandbox SKILL's P304 session
  notes (at the ladder's top); the poster's count cells re-aimed; the
  docker family's count rows; the z-sandbox SKILL brief ("moves the
  target to **5142 / 1394 / 86**" — the count-changing verb);
- `worklog.md` + `docs/session_614.md` + the CHANGELOG 3.126.0 entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — **5142/5142
zero-skip** (5140 + the t6/t7 pins, both RED-first); vitest **1394**
(no web surface change); e2e **86/86** (the canonical full runner);
`tsc --noEmit` 0; `eslint` 0; `npm audit` 0 (both modes); `make lint`
×3 0; `make lint-mypy` (0/0) + `make lint-mypy-tests` (3428/3428) +
`make warnings-ratchet` (0/0); census **48/158 both DBs** (no rung —
v1.2.101 HOLDS); `make schema-parity` PARITY ×11 (the direct
invocation with the PG env contract); the durable credential sweep
`eyJ[A-Za-z0-9_.-]{20,}` tree-wide → zero live literals; screenshots
PIL-verified; the badge recomputed from the observed trio —
**6622**.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The P303-registered file-side row is FIXED this wave, not
   re-registered** — the doctrine pass's disposition: the fix is 6
   lines + 2 RED-first pins, the family's own symmetry argument (the
   check's docstring promises no false silents; the file-side read is
   the last surface that can still answer one), and the
   defense-in-depth posture (the warning names the hand-edit path it
   surfaces). The counter-argument (repo-controlled, stamper-gated)
   stands in the warning's own prose — the row closes with both
   arguments on record.
2. **The CON-M2 FROM-version residual stays REGISTERED** — the
   pre-P244 apply scripts are era-locked apply paths (their rungs are
   applied everywhere live; re-runs are the no-op class); re-ordering
   15 scripts' census-probe-vs-DDL sequence is a separate
   doctrine-class pass, not a rider on this wave's file-side fix.
3. **The manifest note's Wave C sentence (F1) is corrected by THIS
   wave's own re-pin** — the note is rewritten wholesale each wave
   (the re-pin doctrine); the F1 class is recorded in the plan + the
   session log so the next note narrates the committed end state,
   not an intermediate.
4. **The F3/F4 miscounts stay era-locked history** — the corrections
   are documented in this wave's log (the certification-copy
   doctrine); no history file is edited.
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine) — a count-changing wave: the runner expect-lines and
   every count cell move WITH the manifest (the p178 parity law),
   AFTER the definitive 5142 observation.
6. **The z-mirror stays the owner's** — the next mirror cycle re-aims
   at 5142 through the manifest-driven runner (NO rung to apply;
   v1.2.101 holds; this wave's code-level change is the file-side
   warning arm — the mirror's full-suite re-validation carries it).
