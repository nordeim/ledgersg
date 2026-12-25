# LedgerSG — Consolidated Validated Findings Across the Independent Audit Corpus

**Consolidation date (UTC):** 2026-12-25
**Mode:** C — consolidation of already-validated findings. **No source, schema, credential, deployment, or live-service change.** No new probes were required: every claim below was executed or source-verified in the five per-report validation passes (2026-12-24) and is cited to that provenance.
**Consolidated corpus:** `docs/Independent_Code_Review_Audit_Report_2026-12-23_{2,3,4,5,6}.md` — each independently re-validated against the codebase (and, where the environment allowed, executed) in this session's four refresh passes.
**Application-code baseline:** `2a09a999` ≡ `8f38de9d` ≡ the consolidation HEAD (all intervening commits are audit-corpus documents; zero code drift — verified by `git diff --stat` in the `_3` refresh).
**Wave-2 re-validation (2026-12-25, same day):** against HEAD `90095249` — the P298 wave `455f286e` ("the audit corpus's own convergence — the seven reports' validated actionable set") + two session-log commits; the consolidation file itself was committed unchanged by the owner (blob `660b6ce5`). **§12 carries the full wave-2 evidence log and the resolution verdicts.**
**Wave-3 re-validation (2026-12-25, later the same day):** against HEAD `1dc5f15c` — the P299 wave `08318bab` (the prescribed-grid re-fix + the parity-gate hardening) + the P300 wave `9ed48159` (the E111 lexical-max repair + this register's archive-tier redaction actioned) + three session logs; the wave-2 register was committed by the owner as `..._consolidated_report_update.md` and its verdict table drove P300's one actionable expansion. **§13 carries the wave-3 evidence log.**
**Wave-4 re-validation (2026-12-25, later still):** against HEAD `42c5931e` — the P301 wave `b15eeebd` (the mirror-round's drift row + the E111 parse-guard alignment + the archive tier's second residue) + the P302 wave `eb7d3617` (the leading-zero clause + **this register's wave-3 feedback rows 20–22 actioned**) + two session logs. **§14 carries the wave-4 evidence log — the loop-closure protocol's second completed round.**
**Wave-5 re-validation (2026-12-25, later still):** against HEAD `ad1d6625` — the P303 wave `c408efb4` (the doctrine's true name `_is_canonical_triplet` + the census class's completion) + the P304 wave `eafca915` (the E111 file-side guard joins the family — backend 5140 → 5142, badge 6620 → 6622) + two session logs. **§15 carries the wave-5 evidence log — including this register's first PRE-COMMIT catch (a locally staged archive log repeating published dev literals; §15.2) and the name doctrine flowing back into this register's own prose (§8 row 27).**
**Live-measured state at validation:** PostgreSQL 17.12 at `127.0.0.1:5432`; census **48/158 on both `ledgersg_dev` and `test_ledgersg_dev`**; `ledgersg_dev` re-verified untouched after every scratch exercise.

> **Release verdict (consolidated): NO-GO** for production, real customer PII, real credentials, statutory GST/InvoiceNow reliance, authorised retention purge, or an un-rehearsed held-volume upgrade/restore. **CONDITIONAL GO** for an isolated synthetic demo only — after the P0 containment items (§ Part 2 §10).
> Engineering assessment only — not legal or tax advice, not an IRAS certification, not a penetration test.

---

# Part 1 — Consolidation Plan

## 1. Inputs and provenance

| Input | Audited baseline | Raw finding rows | Validation status in this session |
|---|---|---:|---|
| `_2` (R2) — Comprehensive Code Review + 26 live E2E | `2a09a999` | 16 (+ C-01/C-02 as Critical context) | Refresh-validated: source anchors, static-scan numbers, rung commit map, web CSP, L-02 warnings **reproduced live**; authenticated scenarios carried |
| `_3` — Validation plan + audit (R1+R2 dedup) | `2a09a999` | 15 (6 High + 9 Medium) | Refresh-validated; **three initial-pass verdicts corrected** (H5 re-opened, M1 re-opened, H6 verified) and executed drills added |
| `_4` — Ground-truth plan + audit (all 18 + 3 Criticals) | `764776e2` | 19 (3 Crit + 4 High + 6 Medium + 4 Low + 2 Info) | Refresh-validated; **C-02's denylist claim corrected per-candidate**; M-02 mechanism refined; I-01 counts fixed |
| `_5` — Schema/MFA/GST audit + 18 live E2E | `2a09a999` | 18 (5 High + 6 Medium + 3 Low + 2 Info) | Refresh-validated; anchors almost all exact; H-03/H-05/M-02/M-03/M-06 labels upgraded |
| `_6` (R3) — Audit + 30 live E2E + new bug | `8f38de9d` | 17 (1 Crit + 3 High + 5 Medium + 4 Low + 3 Info) | Refresh-validated; **R3-M01 independently reproduced by standalone execution**; branch-protection lane closed |

**Raw universe:** ≈ 85 finding rows across the five reports → **23 open consolidated findings + 4 informational entries** after deduplication, plus a **closure register** of ~20 resolved families.

## 2. Scope boundaries

- **In scope:** every High/Medium/Low/Critical/Informational finding in `_2`–`_6`, deduplicated by root cause, with each consolidated entry carrying all source IDs and the strongest evidence from any pass.
- **R1 (`_1`) findings** enter only through `_3`'s deduplication registry (R1 was not directly reviewed; its LSG-H01..H05/M01..M03/C01/C02 IDs are cross-referenced where `_3` mapped them).
- **Out of scope:** `2026-12-21_{1..6}` findings except as resolution rows (they were reconciled *by* the reviewed reports); **report `_7`** (created after the review passes; unreviewed — flagged in §12 as an unreviewed same-conclusion corroborator); remediation work itself (none performed — Mode C throughout).
- **Secret hygiene:** no PAT, key, token, cookie, TOTP seed, or password value is reproduced; exposures are cited by `file:line` and presence only. (The refresh passes additionally redacted credential literals that the original reports' own text reproduced.)

## 3. Deduplication rules (the merge algorithm)

1. **Root-cause identity** — findings merge when the same defect mechanism, at the same primary location, explains every sourced row. Multi-symptom aggregates (e.g. the dev posture) stay one finding with enumerated sub-claims; each sub-claim carries its own verification mark.
2. **Severity = max(defensible), dissent recorded** — where reports disagreed (restore runbook: R1 High vs `_4` Medium; branch protection: `_5` High vs others Medium; breach corpora: `_6` Medium vs `_4` Low), the consolidated register assigns the higher severity **only if the stronger evidence justifies it**, and records the dissent inline. Three such adjudications are documented in § Part 2 (CON-H5, CON-M6, CON-M7).
3. **Supersession** — a claim disproven by execution or source reading is not repeated as open; the superseding evidence is cited (e.g. the "missing statutory monitor" → the monitor exists, residual re-scoped; `_3`'s "H5 not found / M1 absent" → withdrawn after re-validation).
4. **Split-residual** — a partially closed finding splits: the closed half moves to the closure register, the residual becomes its own entry with its own evidence (e.g. upgrade parity: parity itself executed green → closure; the missing CI gate → residual CON-M8).
5. **Closed-as-not-a-defect** — a finding the evidence shows was never a defect (R3-I02's `sid` truthiness) is recorded in the informational register with the closing proof, never silently dropped.
6. **Provenance dominance** — for evidence, the strongest tier wins per claim: executed-by-validation-refresh > executed-by-original-report > verified-at-source > recorded-carried. Conflicting observations are resolved by re-derivation, never averaged.

## 4. Severity rubric (unchanged across the corpus)

Critical = security vulnerability / data loss / production-path crash. High = wrong common-path behaviour, missing critical control, release-blocking gap. Medium = edge-case defect, scale/perf, missing important test or control. Low = hygiene/consistency. Informational = boundary, limitation, or closed-not-a-defect. Verification limitations are never inflated into defects; a High is never buried under Low nitpicks.

## 5. Evidence-provenance tiers

| Tag | Meaning |
|---|---|
| **[E-ref]** | Executed by the validation refresh (this session): upgrade harness, restore drill, census/RLS probes, npm audit + advisory resolution, per-candidate key-gate matrix, R3-M01 standalone replication, L-02 warning reproduction, live posture probes, branch-protection API |
| **[E-orig]** | Executed by the original report: authenticated E2E scenarios (26 in `_2`, 18 in `_5`, 30 in `_6`), the JWT HMAC match, `tsc`/`vitest`/`next build`, PG15 version-guard refusal |
| **[V-src]** | Verified at source (refresh): every cited anchor re-read; several exact to the line |
| **[Carried]** | Recorded by the original report, not re-executed at the refresh (authenticated scenarios; the HMAC execution; IRAS primary-source readings) |

*Wave-2 (2026-12-25) executions are tagged [E-ref] with the wave named inline. Wave-3 (2026-12-25, post-P299+P300), Wave-4 (2026-12-25, post-P301+P302), and Wave-5 (2026-12-25, post-P303+P304) likewise.*

## 6. Canonical ID scheme and register template

`CON-C##` / `CON-H##` / `CON-M##` / `CON-L##` / `CON-I##`, numbered by risk within each band. Every entry carries: **Severity · Confidence · Status · Locations (validated anchors) · Claim · Evidence (provenance-tagged) · Impact · Root cause · Fix · Closure evidence required · Source IDs**.

## 7. QA gates (Definition of Done for the consolidation)

- [ ] Every source ID from `_2`–`_6` appears exactly once in the disposition matrix (§ Part 2 §7) — accounted for, not just summarised.
- [ ] Every consolidated finding cites at least one **[E-ref]** or **[E-orig]** execution, or an explicit **[Carried]** with the re-verification that bounds it.
- [ ] Every severity dissent and every supersession is documented, with the superseding evidence.
- [ ] The validation-session corrections (things the refresh *changed* about the corpus's own claims) are listed in §8 — including this session's own errors.
- [ ] No secret value appears anywhere in this file.
- [ ] The closure register distinguishes *Verified-live* closures from *Verified-at-source* and *Carried-per-later-report* ones.

---

# Part 2 — Consolidated Validated Findings Register

## 0. Register summary

| Severity | IDs | Wave-5 status (2026-12-25, post-P303 + P304) |
|---|---|---|
| **Critical** | CON-C1, CON-C2, CON-C3 | C1 open (re-verified; the fallback at runner `:73`; **a locally staged rebuild log would carry the same published default into a 27th repo location if committed as-is — pre-commit disposition owner-side, §15.2**) · C2 partially resolved (revocation + history = owner actions) · C3 partially resolved — the archive tier closed (zero eyJ at HEAD, re-verified with the range's adds) and **this register's first PRE-COMMIT catch landed: a locally staged, uncommitted rebuild log in `docs/archive/` repeats already-published dev literals (no NEW credential value; values not reproduced here)** |
| **High** | CON-H1 … CON-H5 | H1 open (re-probed: dev-shaped health, API HSTS absent, admin 308) · H2 open (owner-held) · **H3 RESOLVED (holds; no lockfile change)** · H4 open (`_3`'s dev key MATCH re-verified) · **H5 RESOLVED — the census class completed repo-wide at P303 (DEPLOYMENT + HF_SPACE sites scoped; the stale 46→48 and 48→73 expects re-derived live)** |
| **Medium** | CON-M1 … CON-M8 | M1 open (owner-held) · **M2 largely resolved — the E111 family COMPLETED on both surfaces (P304 joined the FILE-side header read to the canonical doctrine with the `ledgersg.E111` malformed-header warning arm; +2 pins); the FROM-version residual stands** · M3 open (owner-held) · **M4 RESOLVED (holds; `return_service.py` untouched in the range)** · M5 open · M6 open (`protected: false` — tenth consecutive round) · M7 open · M8 partially closed (**PARITY ×11 re-executed green by this register, second consecutive wave**; the CI lane open) |
| **Low** | CON-L1 … CON-L7 | L1 open · **L2 RESOLVED (holds)** · L3 open · **L4 RESOLVED-AS-DOCUMENTED** · L5 open · L6 open · L7 open |
| **Informational** | CON-I1 … CON-I4 | I1 standing · I2 open (re-verified: no Django module in the sandbox venv) · I3 narrowed (holds; `_3`'s dev key is the corpus's last propagated literal) · I4 closed |
| **Total** | **5 resolved · 1 largely resolved · 3 partially resolved · 14 open · 4 informational** | — |

---

## 1. Critical

### CON-C1 — The live mirror's effective JWT signing key is published in the repository; the production denylist does not cover the published defaults
- **Severity:** Critical · **Confidence:** Verified (mechanism + gates) / Carried (the live HMAC execution) · **Status:** OPEN
- **Wave-2 (2026-12-25):** [E-ref] verified unchanged at HEAD `90095249` — the runner fallback key still exported at `docker/run_z_sandbox_tests.sh:62`; the dev `SECRET_KEY` literal still at `development.py:27/:30`; the E097/E098 production checks unchanged (8 sites — no published-candidate denylist added). P298's disposition: the dev-mirror posture family is **ignored per the owner's standing instruction**; OPEN as a release gate.
- **Wave-3 (2026-12-25):** re-verified unchanged at HEAD `1dc5f15c` — the fallback still exported (now at `run_z_sandbox_tests.sh:67`); the dev literals remain at `development.py:27/:30`; no denylist expansion. Location list grows by one hygiene item: the runner's pre-edit copy was committed alongside as `docker/run_z_sandbox_tests.sh.before` — a second committed copy of the same published fallback line (dead weight; fold into the C1 remediation's file set).
- **Wave-4 (2026-12-25):** re-verified unchanged at HEAD `42c5931e` — the fallback now at `run_z_sandbox_tests.sh:73` (the runner grew again; the expect-line COUNTS were re-aimed only, per the p178 closure below — the key line untouched); the dev literals remain. The P302 registered follow-ups bind the `.before` hygiene file to this finding's remediation file set.
- **Wave-5 (2026-12-25):** the fallback re-verified at `run_z_sandbox_tests.sh:73` (counts-only re-aims to 5142 in the range — the key line untouched). NEW exposure vector, caught PRE-COMMIT: a locally staged (uncommitted, absent from origin/main) `docs/archive/z_sandbox_last_rebuild_log.md` exports `Z_SANDBOX_SECRET_KEY=` with a value EQUAL to this fallback default — if committed as-is it becomes that value's 27th repo location. No new secret; the pre-commit disposition (redact per the P301 marker pattern, or accept) is owner-side (§15.2).
- **Locations (validated):** `docker/run_z_sandbox_tests.sh:62` (published 64-char fallback); `docker/docker-compose-z-dev-sandbox.yml:30,37` (compose *requires* `Z_SANDBOX_SECRET_KEY`; selects the dev profile); `apps/backend/config/settings/development.py:30` (unconditional literal — the compose-required env is **ignored**); `base.py:391` (`SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY`); `development.py:139-140` (**access 3600 s / refresh 30 d** dev vs `base.py:385-386` 900 s / 7 d); `production.py:62-73` (denylist); `production.py:426+/:532+` (E097/E098, format-only).
- **Claim:** a key published in the public repo is the effective HS256 root on the internet-facing profile; the production boot gate would accept a published candidate.
- **Evidence:** [E-orig] `_6` E03: offline HMAC of a live-minted token matched **exactly one of six repo-published candidates** — the runner fallback. [E-ref] the per-candidate gate matrix executed at the refresh: the runner default (64 chars, no `django-insecure-` prefix) **passes** the production SECRET_KEY gate; the published **AP/MFA envelope keys pass E097/E098** (those checks validate Fernet *format* only — each decodes to exactly 32 bytes; no value denylist exists); the dev/test `SECRET_KEY` literals are the only published candidates the gate **rejects** (prefix rule). [V-src] the dev literal overrides the compose env; token-claim list exact (`tv` at `auth_service.py:428`); 0 occurrences of the sandbox key in `production.py`.
- **Impact:** anyone reading the public repo can mint tokens for any user whose `user_id`/`sid`/`tv` they know (all returned to authenticated users); MFA is bypassed entirely (the attacker never touches the second factor); a production-profile boot with the runner key or a published envelope key starts with known secrets.
- **Root cause:** dev-profile secrets are committed literals rather than runtime-injected; the denylists are small literal sets / format checks, not fail-closed value gates.
- **Fix:** inject runtime-only secrets; remove the runner fallback (fail when unset, as the compose already does); add every published candidate to the respective boot gates; rotate keys; bump `tv`; revoke sessions.
- **Closure evidence:** re-mint a token post-fix and re-run the all-published-candidates HMAC comparison → 0 matches; boot tests rejecting each candidate; a high-entropy operator key booting clean.
- **Source IDs:** R2 `C-02` · `_3` `H2` · `_4` `C-02` · `_5` `C-02` · `_6` `R3-C01` (× `R1 LSG-H02`, `21_1 C02`, `21_4 F-C01`, `21_5 C-01`, `21_6 C01`, `23_1 H02`).

### CON-C2 — A Docker Hub personal access token is committed at HEAD
- **Severity:** Critical · **Confidence:** Verified (presence; validity untested) · **Status:** PARTIALLY RESOLVED — the HEAD redaction is verified; revocation + history scrub remain owner actions (registered as immediate by P298 Wave E)
- **Wave-2 (2026-12-25):** [E-ref] the full PAT literal is GONE from the committed tree — a long-token grep (`dckr_pat_[A-Za-z0-9_-]{20,}`) answers **0 hits**; every remaining `dckr_pat` mention is presence-only (`dckr_pat_…` in the corpus, `dckr_pat_<REVOKE-AND-ROTATE…>` in the procedure doc). The untracked local `docs/archive/` files carry no PAT prefix. **Not closed:** the token lives in git history; neither the Docker Hub revocation nor the history-scrub decision has been observed.
- **Locations:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:711,713` (Appendix C); introduced in `4862665f`.
- **Claim:** a live-service credential (`dckr_pat_…` for `nordeim`) sits in a public file at HEAD and in history.
- **Evidence:** [E-ref] presence re-verified at both cited lines in every refresh pass; [E-orig] `_2`'s regex scan (2 hits) and `_6`'s `git log -S`. Validity was never tested (deliberately).
- **Impact:** software-supply-chain exposure — the token can push/pull the project's published images regardless of the code findings.
- **Fix:** revoke on Docker Hub now; scrub from history (or accept rotation as the remediation); add gitleaks to CI.
- **Closure evidence:** Docker Hub shows the token revoked; `gitleaks` on full history clean (post-scrub) or the token demonstrably dead.
- **Source IDs:** R2 `C-01` · `_3` (context) · `_4` `C-01` · `_5` `C-01` · `_6` `R3-C02` (× `23_1`, `23_2 C-01`).

### CON-C3 — A committed refresh credential/session lineage remains published
- **Severity:** Critical (validity untested — presence alone puts a live-session credential in the repo) · **Confidence:** Verified (presence) · **Status:** PARTIALLY RESOLVED — EXPANDED (the known JWT redacted; a wave-2 tree-wide sweep found THREE more committed JWT literals in `docs/archive/`)
- **Wave-2 (2026-12-25):** [E-ref] the `z_sandbox_auto-logout_fix.md` JWT is redacted at HEAD (0 `eyJ` hits). A JWT-header sweep (`eyJhbGciOi`) then found three TRACKED files still carrying full JWT literals: `docs/archive/API_CLI_USAGE_GUIDE_VALIDATION_REPORT.md`, `docs/archive/API_WORKFLOW_END_TO_END_REPORT.md`, `docs/archive/docs_updated.md` — the same transcript-hygiene class in older archive documents the wave-1 corpus scan (scoped to the audited doc set) never walked. The closure bar rises: the redaction sweep must cover `docs/archive/`, and the expiry/revocation question extends to those literals (presence is the finding; each may be long expired).
- **Wave-3 (2026-12-25):** P300/Wave B ACTIONED this expansion — the 9 JWT literals across the three named files redacted to the `[REDACTED-SESSION-CREDENTIAL-P300 — revoke the lineage; see the register]` shape (the placeholder verified present ×9 at HEAD; a tree-wide FULL-token sweep answers **0**). Two corrections ride the loop: ① this register's wave-2 sweep pattern (`eyJhbGciOi`-only) structurally missed the `eyJ0eXAi` header class — the durable detection pattern is `eyJ[A-Za-z0-9_.-]{20,}`; ② P300's "docs/archive answers ZERO eyJ residue" claim is literally inaccurate at HEAD — `docs/archive/AUTHENTICATION_FLOW_REMEDIATION_PLAN.md` still carries 2 eyJ fragments, measured 26 chars: the bare `eyJ0eXAiOiJKV1QiLCJhbGciOi` header prefix (no payload, no signature — **not credentials**), so the security exposure is closed while the claim's scope was narrower than stated. The revocation + history-scrub family (now spanning the operational docs + the redacted archive lineages) stays owner-side.
- **Wave-4 (2026-12-25):** the ARCHIVE TIER is now fully closed — P301/Wave B redacted the remaining 5 placeholder-class literals (README_v2 ×3, AUTHENTICATION_FLOW ×2) to the `[REDACTED-SESSION-CREDENTIAL-P301 — see the register; placeholder class]` marker with the honest distinction ("these were never live credentials — no revocation owed, unlike the P300 full-token marker"), and its fresh-eyes pass cited this register's row-20 correction by name ("the P300 wave's own 'ZERO residue' QA-gate claim was overstated"). [E-ref] verified tree-wide with the durable broad pattern: `docs/archive/` answers **zero eyJ**; the only broad-class matches left in the whole tree are the detection-pattern strings inside the corpus/plan documents themselves. Row 21's pattern was ADOPTED by P302 for its own QA sweep (the pattern-transfer verified). What remains for this finding is purely the owner-side revocation/history family (the P300 full-token lineages).
- **Wave-5 (2026-12-25):** **the register's first PRE-COMMIT catch.** A locally staged, uncommitted `docs/archive/z_sandbox_last_rebuild_log.md` (287 lines; absent from origin/main at wave time) is the z-mirror rebuild round's terminal log pasted into the archive — the exact ingestion pattern that created this finding's original population. [E-ref] sweep with the durable pattern: **zero eyJ** (no JWT class); but 12 command-echo lines (:6, :7, :26, :28, :29, :46, :48, :49, :70, :72, :73, :148) carry literal `Z_SANDBOX_SECRET_KEY=` / `Z_SANDBOX_REDIS_PASSWORD=` / `Z_SANDBOX_APP_PASSWORD=` export lines (values NOT reproduced here). Equality classification against origin/main (count-only): the SECRET_KEY value = the already-published C1 fallback default (26 existing repo locations); the REDIS value = a repo-documented dev default (20 existing locations, including committed logs). **No NEW credential value would land — but the C3 pattern (terminal log → `docs/archive/`) would repeat published defaults into 2 new locations and grow the C1 family.** The archive tree itself remains zero-eyJ at HEAD (re-verified with the range's adds). Disposition: redact or accept BEFORE commit — owner-side, one commit away from history.
- **Locations:** `docs/z_sandbox_auto-logout_fix.md` (1 JWT literal — [E-ref] presence re-verified each pass).
- **Claim:** a raw refresh token (session credential) is committed in a diagnostic transcript document.
- **Evidence:** [E-orig] `_4` C-03 (targeted read); [E-ref] presence re-verified (1 `eyJ…` hit). Validity/expiry not tested; the lineage-revocation behaviour (report `_2` E02c) means rotation/revocation would kill it.
- **Impact:** if unexpired, session takeover of that lineage; even expired, it evidences the transcript-hygiene pattern that also carried the PAT (CON-C2).
- **Fix:** revoke the lineage (server-side `SessionRevoke`/token-version bump); redact the document; prevent transcript captures with live tokens from being committed.
- **Closure evidence:** the token rejected on use; the literal absent from HEAD and history (or a documented expiry).
- **Source IDs:** `_4` `C-03` (× `R1 LSG-C01`, `23_1` refresh-lineage row).

---

## 2. High

### CON-H1 — The public mirror serves the development profile (the eight-symptom aggregate)
- **Severity:** High · **Confidence:** Verified (all unauthenticated symptoms re-executed at the refresh; authenticated symptoms carried) · **Status:** OPEN
- **Wave-2 (2026-12-25):** [E-ref] probed through an availability incident — both hosts answered Cloudflare 502s mid-session; after recovery: the API health 200 with the body STILL dev-shaped (`breach_corpus loaded:false` — M7 open; `audit_emit` detail exposed; **no `build_sha`**), the API host still sends NO HSTS, while the web host now sends **HSTS**, the root answers 307, and `/admin/login/` answers **404** (wave-1: 200). Movement recorded; attribution (admin disabled vs an edge rule) is not resolvable unauthenticated. The owner's ignored-by-design disposition stands.
- **Wave-3 (2026-12-25):** re-probed — the API health body remains dev-shaped (`breach_corpus loaded:false`, `emit_total:4`, no `build_sha`); `/admin/login/` still 404; no HSTS on the API host. Unchanged from the wave-2 reads.
- **Locations (validated):** compose `:37,64-65,253` · `development.py:25,250-252,254-256` · `_refresh_cookie.py:55-63/:68-78` (`secure=not settings.DEBUG`) · `base.py:484-485` (WebAuthn defaults) · `production.py:672-740` (the E099 guard — registered **only** in the production module, so inert on the mirror).
- **Claim / symptoms (each verified):** ① DEBUG technical 404s naming `localhost`; ② `/admin/login/` 200; ③ unauthenticated `/health/` + `/api/v1/health/` expose `audit_emit`/`breach_corpus` with **no `build_sha`**; ④ plain HTTP 200 (no redirect; API carries **no HSTS**); ⑤ non-`Secure` cookies (source: `secure=not settings.DEBUG`); ⑥ WebAuthn `rpId:"localhost"` (passkeys cannot bind to the public host); ⑦ Next dev/Turbopack chunks + `'unsafe-eval' 'unsafe-inline'` in the *enforcing* web CSP (the *API* CSP is report-only); ⑧ the shared Owner is MFA-less (`enabled:false`).
- **Evidence:** [E-ref] ①②③④⑥⑦ re-executed in every refresh pass (exact, across three sessions); the API CSP report-only captured. [E-orig] ⑤⑧ (login/mfa reads) carried; corroborated by `_6`'s independent session.
- **Mitigations verified (positive):** Cloudflare drops client-supplied `CF-Connecting-IP` (403); CORS reflects only the web origin with credentials (a foreign origin gets no ACAO); `/api/schema/`, `/api/docs/`, `/__debug__/` → 404.
- **Impact:** route/health metadata disclosure, public admin brute-force surface, cleartext cookie risk, broken passkey binding — and the exposure amplifier for CON-C1/C2/C3.
- **Root cause:** the mirror deploys the development compose/profile; the hardening knobs exist but default unset; the E099 guard cannot fire on a dev profile.
- **Fix:** Cloudflare Access on both hostnames; cut to `config.settings.production` + production Next build; admin off; HTTPS-only + HSTS; `Secure` cookies; enforcing API CSP; `HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, public WebAuthn pair (E099 then guards it); named MFA-backed accounts.
- **Closure evidence:** the probe set inverted (admin 404/disabled, plain HTTP dark, reduced health body with `build_sha`, public `rpId`, `Secure` cookies, enforcing CSP).
- **Source IDs:** R2 `H-01` · `_3` `H1` · `_4` `H-01` · `_5` `H-01` · `_6` `R3-H01` (× `R1 LSG-H01`, `21_1 H04`, `21_4 F-H01`, `21_5 H-01`, `21_6 H09`, `23_1 H01`).

### CON-H2 — InvoiceNow coverage does not follow the statutory basis (four open legs)
- **Severity:** High · **Confidence:** Verified at source (all legs) + live exhibits carried · **Status:** OPEN (tax-owner ADR required)
- **Locations (validated):** `coverage_service.py` — membership Q-idiom `:409-415/:684-690/:758-764/:827+` (`coverage_transaction_date` absent tree-wide); `ME`→`ZR` `:250`; `RS`(rate>0)→`SR` `:254-255`; `SR`-branch `:314-315` **before** the OVR arm `:339-341`; exclusions `NOT_REQUIRED`/`EXCLUDED_BUSINESS`/`NOT_YET_MANDATED` absent tree-wide; `Organisation` has no cohort/effective-dated applicability fields; totals count pre-resolution rows.
- **Claim:** ① period membership keys on the F5 earlier-of tax point (a deliberate P265 reconciliation doctrine per the in-code comment) rather than the InvoiceNow issuance/posting-date rule; ② `ME` sits in the zero-rated family; ③ an `RS`-coded imported-service purchase reads `STANDARD_RATED`/`PENDING` (branch order), while a component-free OVR document reads `ZERO_RATED`; ④ no applicability cohorts/exclusions gate the overdue/never-submitted verdicts.
- **Evidence:** [V-src] all four legs re-verified in every pass; [E-orig] `_2` E04c (`IMPORTED_SERVICE`+`RS` → `STANDARD_RATED`/`PENDING`); `_6`'s fresh-org exhibit (four rows — purchase bill, SR, ZR, ES — all `OVERDUE_NEVER_SUBMITTED`, `totals.overdue = 4`).
- **Impact:** early payments misassign documents across InvoiceNow periods; non-mandated/excluded entities and RC transactions are flagged reportable/overdue; suspended-import (MES) supplies are mislabelled zero-rated.
- **Root cause:** the classifier's vocabulary has no first-class applicability/exclusion model; membership is deliberately keyed to the F5 gate it reconciles against.
- **Fix:** tax-owner ADRs; a separate `coverage_transaction_date`; effective-dated org cohorts; transaction-level `NOT_APPLICABLE`/`UNKNOWN_REVIEW_REQUIRED` states; gate the overdue/compliant totals until applicability exists.
- **Closure evidence:** cohort fixtures for the 2025–2031 phases; the E2E exhibits re-run showing `NOT_APPLICABLE` for a non-applicable org and Q1-issued/Q2-tax-point documents landing in Q1 coverage.
- **Source IDs:** R2 `H-02` · `_3` `H3`+`H4` · `_4` `H-02` · `_5` `H-02` · `_6` `R3-H02` (× `R1 LSG-H03/H04`, `21_1 H01/H02`, `21_2 GST-01/02`, `21_4 F-H02`, `21_5 H-03`, `21_6 H05/H06`, `23_1 H03/H04`).

### CON-H3 — Two high-severity npm advisories in the web tree (one in the production chain)
- **Severity:** High · **Confidence:** Verified (executed at the refresh against the live registry) · **Status:** RESOLVED (2026-12-25 — executed and verified first-hand)
- **Wave-2 (2026-12-25):** [E-ref] P298/Wave A landed the lockfile-only fix — `es-toolkit` **1.44.0 → 1.54.0**, `parse5` **8.0.0 → 8.1.1** (both ≥ the first-patched releases this register carried from the Advisory DB). Executed: `npm audit` **0 vulnerabilities** and `npm audit --omit=dev` **0 vulnerabilities**; after `npm ci` (the new lockfile) `tsc --noEmit` exit 0 and `eslint` exit 0 (a first attempt on the stale pre-P298 `node_modules`/`.next` cache answered two artifact-shaped TS2307s — environment, not source; clean after the reinstall). **Residual registered:** the CI `npm audit --omit=dev --audit-level=high` lane was NOT landed (`ci.yml` carries the pip-audit lane only) — moved to CON-M8's process family.
- **Locations:** `apps/web/package-lock.json` (728 packages): `node_modules/es-toolkit` **1.44.0** (production chain via `recharts 3.7.0`) and `node_modules/parse5` **8.0.0** (dev chain via `jsdom 28.1.0`).
- **Claim / resolution:** `es-toolkit` — **GHSA-mc5p-3gj7-h877 / CVE-2026-144776**, high, `compat` `template` compiles attacker-controlled options into executable source; vulnerable `>=1.26.0 <1.53.1` → patched **1.53.1**; prod-only audit = 1 high. `parse5` — **GHSA-wp8c-jm64-5g84 / CVE-2026-133245**, high, DoS (low-surrogate pairing); vulnerable `>=7.0.0 <8.1.1` → patched **8.1.1** (refining `_2`'s ">8.1.0").
- **Evidence:** [E-ref] `npm audit --json` + `--omit=dev` executed (2 high / 1 high-prod); both GHSA records pulled from the Advisory DB. [E-orig] `_2`'s local audit first found them. Exploitability (whether untrusted input reaches `compat/template`) remains untraced — Reasoned.
- **Impact:** a template-injection primitive in the production dependency tree; a DoS in the dev tree.
- **Fix:** `npm audit fix` (both in-range for the parents) on a scratch branch; commit the lockfile; re-run `typecheck`/`lint`/`build:server`/`vitest`; add `npm audit --omit=dev --audit-level=high` to CI.
- **Closure evidence:** clean audit (0 high) with all four gates exiting 0.
- **Source IDs:** R2 `H-03` · `_3` `H6` · `_4` `H-03` · `_5` `H-03` · `_6` `R3-H03`.

### CON-H4 — Audit-corpus integrity: Critical findings scrubbed from reports without remediation; secret literals propagated
- **Severity:** High · **Confidence:** Verified (commit patches re-read) · **Status:** OPEN
- **Wave-2 (2026-12-25):** [E-ref] the scrub remains un-restored — `LSG-C01` still answers 0 hits in `2026-12-21_1.md`; P298 **registers** the finding ("the owner's records preserved verbatim") rather than repairing it. The literal half advanced for the OPERATIONAL docs (the PAT + JWT redactions above) but `_3`'s plan section still propagates the real dev `SECRET_KEY` at `:117` and `:586` — equality-MATCH-verified against `development.py:30` this wave (the value never reproduced). No `gAAAA`/long-`eyJ` literals remain docs-wide except the three archive JWT files (CON-C3).
- **Wave-3 (2026-12-25):** re-verified — `LSG-C01` still 0 hits in R1; `_3`'s dev-key literal still equality-MATCHes `development.py:30`. The P299/P300 waves registered rather than repaired this row. OPEN.
- **Wave-4 (2026-12-25):** re-verified — both halves unchanged (the scrub stands; the `_3` dev key remains the corpus's last propagated literal). OPEN.
- **Wave-5 (2026-12-25):** re-verified — the equality MATCH holds at `ad1d6625`. OPEN.
- **Locations:** commits `ec4a81d2` (R1: Critical row 2→0, −33 lines; LSG-C01/C02 deleted), `75e6bd1e` (R2: entire Critical section −21), `73cea861` (`_5`'s two Critical rows removed); the underlying exposures (CON-C1/C2/C3) all unremediated at HEAD.
- **Claim:** the corpus's own Critical findings were deleted by edits while the exposures stayed live; the scrubbed reports' executive summaries still cite the removed IDs (internally inconsistent); the dev signing-key literal is reproduced verbatim in `_3`'s plan section (2 hits) and an envelope key in `2026-12-17_3` (1 hit).
- **Evidence:** [E-ref] every commit patch re-read in the refresh passes; the residual literals re-counted.
- **Impact:** a reader of the scrubbed reports concludes the open Criticals are closed — the exact failure mode the audit corpus exists to prevent.
- **Fix:** restore the removed findings (or record explicit remediation evidence); redact the propagated literals; protect `main` (CON-M6) so corpus edits are reviewed.
- **Closure evidence:** the removed rows present again with dispositions; a redaction pass over the corpus; `main` protection on.
- **Source IDs:** `_4` `H-04` · `_6` `R3-C02` (second half).

### CON-H5 — The documented `pg_dumpall` "revert" is provably not a restore
- **Severity:** **High** (adjudicated — dissent recorded) · **Confidence:** Verified (instruction text + **executed mixed-state oracle**) · **Status:** RESOLVED (2026-12-25 — the fail-closed recipe verified at source AND executed green)
- **Wave-2 (2026-12-25):** [E-ref] P298/Wave F rewrote the recipe in place — "### Restore (revert to pre-UAT state) — the fail-closed recipe": stop the writers → **DROP/CREATE each target database** → replay with **`ON_ERROR_STOP=1`** → verify the census (**48/158** — the recipe's exact query form executed this wave) + the §18 sanity script → restart the writers; off-host versioned backups and the clean-cluster alternative documented; the pre-P298 false claim quoted as a ⚠️ warning citing the wave-1 mixed-state oracle. **Then EXECUTED this wave** (scratch DB, dropped after): the plain dump re-confirmed 0 DROP statements; the recipe shape (empty target + explicit `-d` retarget + `ON_ERROR_STOP=1`) returned rc=0 with the post-snapshot sentinel eliminated and the pre-snapshot row restored. Drill note for the register: a single-DB `pg_dump` (no `\connect` interleaves) MUST be replayed with an explicit `-d` per target — the recipe's step-2 single-replay shape presumes the `pg_dumpall` form; a compressed replay against the wrong target silently creates the dump's objects there (the drill's first attempt did exactly this inside the dev DB — cleaned in-step, census re-verified 48/158; the recipe's Alternative-B bullet names the same pitfall).
- **Wave-3 (2026-12-25):** the recipe verified intact (8 `ON_ERROR_STOP` sites) — with ONE refinement this register adds: the recipe's step-3 census query (the unfiltered form) is **auth_-sensitive** — measured this wave, it reads 48/158 on `ledgersg_dev` (its target ✓) but **50/158 on `test_ledgersg_dev`** after pytest sessions (the P299-documented `core.auth_group`/`core.auth_group_permissions` live-side residue). An operator pointing the step-3 check at a pytest-touched volume would false-alarm "partial restore". The durable fix: the recipe's verification query should adopt the runner's `auth_`-excluding form (the P299 parity-gate scoping is the precedent). Status: RESOLVED stands; the refinement registered (§8 row 22).
- **Wave-4 (2026-12-25):** the row-22 refinement was ACTIONED by P302/Wave C and is verified at source — the procedure doc's census sites (§6 step-3 ×2, the §20 restore verification, two more) now carry the `auth_`-excluding form with the P299-residue rationale inline (the live 50-vs-48 measurement this register provided is quoted in the change); the dev-sandbox skill's census probe joined in-step. The recipe's verification step is now residue-safe on pytest-touched volumes. RESOLVED, refinement closed.
- **Wave-5 (2026-12-25):** the census CLASS is now closed repo-wide — P303/Wave B scoped the last registered sites: DEPLOYMENT §4b/§12 (the residue rationale at :1024; the money-column expect re-derived 48 → 73, live-measured on BOTH databases) and `docker/TROUBLESHOOT_HF_SPACE.md` (:668, the unfiltered-form-reads-50 rationale) — and re-derived DEPLOYMENT §4b's stale table-census expect 46 → 48 with the full rung chain. [E-ref] verified at source this wave. RESOLVED holds; the class has no remaining sites.
- **Locations:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:651-691` (§20), `:694+` (Appendix C); the instruction at `:688`; the snapshot form at `:678` (plain `pg_dumpall -U ledgersg > /backup/…` — **no `--clean`**); restore at `:665/:669/:682` (plain `psql -f`, no `ON_ERROR_STOP`); backup at container `/backup` + host `/tmp`.
- **Claim:** §20 states "The restore drops and recreates all objects — any data created during UAT is discarded." A plain `pg_dumpall` replay **cannot** drop-and-recreate, cannot be trusted to converge, and leaves post-snapshot state — the "revert" is not a revert.
- **Evidence:** [E-ref] **the drill was executed** (live PG17, scratch DB, dropped afterwards): the documented snapshot form contains **0 DROP statements**; a server-wide `pg_dumpall --schema-only` inspection (22,862 lines, replayed nowhere) shows **0 `DROP DATABASE`/`DROP TABLE`**; replaying the plain dump into the populated scratch DB produced duplicate-object errors, **continued past them**, and left the post-snapshot sentinel row **and** table **surviving** — mixed state, not a revert. [V-src] the instruction text, quote-verified.
- **Severity dissent:** `_4` held Medium (documentation/recovery path). The adjudication takes **High**: after the drill, the consequence is executed-proven on a populated baseline, and the runbook is the control a statutory-data operator would follow to undo UAT damage.
- **Fix:** rewrite §20 as a fail-closed restore (drop/recreate or fresh-cluster swap) with `ON_ERROR_STOP=1`, the post-restore 48/158 census, and off-host versioned backups; then re-run the sentinel/replay drill against the corrected procedure expecting zero mixed state.
- **Source IDs:** `_3` `H5` · `_4` `M-05` (Medium dissent) · `_6` §6 row (× `R1 LSG-H05`, `23_1 H05`).

---

## 3. Medium

### CON-M1 — Settlement cash-evidence: `_journal_cash_magnitude()` counts internal transfers and runs an N+1
- **Severity:** Medium · **Confidence:** Verified at source (both defects) · **Status:** OPEN
- **Wave-2 (2026-12-25):** verified unchanged at HEAD — `_journal_cash_magnitude` still at `return_service.py:5052` with the per-allocation loop intact; P298 **HELD** the row (FIN-01 is owner-ruling-bound, "never blind-fixed"). OPEN by owner disposition.
- **Wave-3 (2026-12-25):** re-verified — the helper still at `:5052`; the P299/P300 settlement-family diffs touched the TEST mint widths only (the account-code birthday-collision repair across 9 test files — test infrastructure, not the netting). FIN-01 stays owner-held. OPEN.
- **Locations:** `apps/backend/apps/gst/services/return_service.py:5052-5080` — `_journal_cash_magnitude` at `:5052` (exact); `cash_gl_ids` queried inside the helper (`:5056-5060`); the per-allocation loop at `~:5076-5080`; one-sided sum (`base_credit` for PAYMENT `:5069-5070`, `base_debit` for REFUND `:5071-5072`).
- **Claim:** an inter-bank transfer (Cr A 100 / Dr B 100) linked as PAYMENT yields eligible cash **100.00** where the org's net cash movement is 0; the org-invariant `cash_gl_ids` query re-executes per allocation.
- **Evidence:** [V-src] both defects re-read in three passes (one initial pass wrongly reported the function absent — withdrawn, §8). [E-orig] `_2`'s E06c proved the surrounding settlement machinery live; the netting defect itself has no runtime exhibit (no Django stack in any pass). A ready RED regression test ships in `_4` Appendix C.
- **Impact:** a filed return can reach `CASH_RECONCILED` on internal transfers; query count scales per allocation.
- **Fix:** hoist the query; compute the signed net across all cash-GL legs and refuse zero-net transfers; land the inter-bank + `assertNumQueries` tests.
- **Source IDs:** R2 `M-01` · `_3` `M1` · `_4` `M-01` · `_5` `M-02` (× `21_2 FIN-01`, `21_6 M07`).

### CON-M2 — Rung tooling: era-stale census gate, sandbox path fallback, incomplete pre-flight adoption
- **Severity:** Medium · **Confidence:** Verified (source + live census) · **Status:** LARGELY RESOLVED (2026-12-25 — three of four legs verified; one residual named)
- **Wave-2 (2026-12-25):** [E-ref] P298/Wave C's three legs verified at source: ① the census allow-list now reads `{"45/150", "48/157", "48/158"}` at the `apply_p243_rung.py` gate — a current-tree re-run is a no-op, never a false CENSUS DRIFT; ② the pre-P244 scripts resolve psql through the portable chain (p228 verified as the sample: PG_BIN → sandbox path-if-exists → `shutil.which` → typed refusal); ③ p288/p294 delegate their pre-flight gates to the shared `scripts/_rung_pre_flight.py`. +6 pins (`tests/security/test_rung_tooling_era_p298.py`). **Residual named:** the census probe still executes AFTER the DDL in the pre-P244 era — a baseline that is neither .81-era nor current would still receive the DDL before aborting (mitigated by the allow-list covering the realistic re-run states + the extraction guard + `ON_ERROR_STOP=1`; the FROM-version pre-check remains unadopted there).
- **Wave-3 (2026-12-25):** the family's BOOT-CHECK facet resolved by P300/Wave A (found by the project's own self-audit, not by this register — recorded here because it belongs to the rung-tooling family): the P244 E111 rung-drift check had executed `SELECT max(version)` — the VARCHAR LEXICAL max — so a fully-runged volume holding both '1.2.99' and '1.2.101' rows answered '1.2.99' and FALSE-FIRED "the ledger trails the file" on every fully-runged volume (observed live on both dev DBs by the project); and the pin meant to guard it was a TAUTOLOGY (its filter `endswith("schema_rung_drift")` never matched the real id `ledgersg.E111`). Verified at source in the `base.py` diff: the check now computes the numeric-tuple max (the `_version_tuple` doctrine), malformed rows skip boot-safely, the empty-ledger warning posture is kept, and the pin matches the real id with the promised drifted arm. +2 pins (`test_e111_rung_drift_p300.py`). The FROM-version pre-check residual stands.
- **Wave-4 (2026-12-25):** the guard COMPLETED — P301 aligned the ledger-side parse with the stamper's canonical doctrine (`part.isascii() and part.isdigit()`: the superscript-crash class — `int('²')` raising OUTSIDE the SQL try/except and crashing the check registry itself — and the Arabic-Indic numeric-equal false-silent class both closed, +2 pins) and P302 added the leading-zero clause (`not (len(part) > 1 and part.startswith("0"))`: a row `'1.2.0101'` parsed 101 and EQUATED the file header — the FALSE SILENT drift mask — now rejected; +1 pin, RED-first observed by the project on the pre-fix tree). [E-ref] verified at source in the `base.py` diff: the guard is now clause-for-clause `_is_canonical_triplet`-aligned [name corrected 2026-12-25, Wave-5: P303/F4 — the function is `_is_canonical_triplet`; the clause content was accurate everywhere]. The FROM-version pre-check residual stands.
- **Wave-5 (2026-12-25):** the family COMPLETED on both surfaces — P304/Wave A joined the FILE-side header read to the same canonical doctrine (`part.isascii() and part.isdigit() and not (len(part) > 1 and part.startswith("0"))`): a malformed FILE header (`'1.2.0101'` leading-zero, `'1.2.١٠١'` Arabic-Indic — both previously parsed numeric-equal to 101 and EQUATED a canonical ledger, the false silent) now answers a NEW malformed-header WARNING arm (`id="ledgersg.E111"`, naming the non-canonical header and the hand-edit-past-the-stamper's-gate path) instead of equating. +2 pins (`tests/security/test_e111_file_header_p304.py` t6/t7, RED-first observed by the project on the pre-fix tree — both shapes reproduced live). [E-ref] verified at source in the `base.py` diff + the pin file. The threat-model distinction is honest (the file is repo-controlled and stamper-gated — the arm surfaces the hand-edit). The FROM-version pre-check residual stands — re-registered by P304's own follow-up list as the next doctrine-class pass's row.
- **Locations:** `scripts/apply_p243_rung.py:44-46` (`_SANDBOX_PSQL` fallback), `:171` (gate `{"45/150","48/157"}`), census probe **after** the apply; 12 scripts p228–p243 carry `/home/z/…` (p227_bodies clean); 15 of 33 `apply_p*.py` lack `_rung_pre_flight` (p228–p243 + p288/p294).
- **Claim:** running the script against a current database aborts with CENSUS DRIFT **after** the DDL lands (no FROM-version pre-check); the portability fallback and the era-specific pairing are fragile; two post-P286 stragglers skip the shared pre-flight (they do get the stamper's own already-ahead gate — "proceed/refused/refused-earlier", exit 3 — a mitigating nuance).
- **Evidence:** [E-ref] live census measured **48/158 on both DBs**; the gate read; the script inventory counted; [E-orig] `_6`'s "census pins stale" pattern-verification.
- **Impact:** wrong-baseline databases receive the DDL before the gate fires; non-sandbox hosts degrade through the fallback path.
- **Fix:** read the expected census pair and FROM rung from a registry; move the census probe before any DDL; adopt `_rung_pre_flight` in p288/p294.
- **Closure evidence:** a wrong-baseline run refusing **before** mutation; `--resolve-only` green on a non-sandbox host.
- **Source IDs:** R2 `M-02` · `_3` `M2` · `_4` `M-02` · `_5` `M-05` · `_6` (stale-pins row).

### CON-M3 — Coverage-position reads are unpaginated
- **Severity:** Medium · **Confidence:** Verified at source · **Status:** OPEN
- **Locations:** `peppol/views.py:345-418` (`InvoiceNowCoverageView.get` returns the full position; no `parse_limit_offset`); `coverage_service.py:1566-1755` (1,755 lines — `coverage_position` appends every row unbounded); the sibling `PeppolTransmissionLogView` already paginates (`views.py:58,82,111`).
- **Evidence:** [V-src] re-verified in three passes; [E-orig] `_2`'s 10k benchmark (3.67 s, P283) prior-recorded — not re-run.
- **Impact:** payload/latency scale with the period's ledger size.
- **Fix:** apply the existing additive `limit`/`offset` envelope; benchmark before/after at 10k.
- **Source IDs:** R2 `M-03` · `_3` `M3` · `_4` `M-03` · `_5` `M-03` (× `21_2 OPS-01`, `21_6 M08`).

### CON-M4 — `get_missing_filing_periods` discloses wrong period ends for quarterly filers (NEW, independently reproduced)
- **Severity:** Medium · **Confidence:** Verified (live by `_6`; **standalone-executed by the refresh**) · **Status:** RESOLVED (2026-12-25 — verified at source, re-replicated standalone, pinned by 5 new tests)
- **Wave-2 (2026-12-25):** [E-ref] P298/Wave B landed exactly the fix this register specified (the function's docstring names R3-M01): the cycle anchors on the REGISTRATION month; `period_end` = the last day of `(cursor + step − 1)` months; only periods with `period_end < today` disclose (a not-yet-ended period is not a skipped return); the existing rows fetch in ONE bulk `values_list` (the N+1 dies). Executed re-replication (the transcribed walk, today pinned 2026-12-25): the QUARTERLY Jan-1 registrant yields three correct quarter spans (01-01→03-31, 04-01→06-30, 07-01→09-30 — the pre-fix four one-month rows gone); the QUARTERLY **Feb-1 registrant keeps February and March** (02-01→04-30, 05-01→07-31, 08-01→10-31 — the wave-1 dropped-months aggravation closed); the MONTHLY control yields 11 rows with December excluded. All assertions passed. +5 project pins (`tests/gst/test_missing_periods_quarterly_p298.py`: b1 the span, b2 the non-January anchor, b3 the in-progress exclusion, b4 existing returns, b5 the monthly cadence) — mapping 1:1 onto this register's specified closure evidence.
- **Wave-3 (2026-12-25) — the verdict's trail corrected and re-verified:** P299's self-audit found the P298 fix — whose shape this register's wave-2 verification had validated — anchored on the WRONG grid: `Organisation.gst_prescribed_offset_months` (P111, v1.2.19) IS the carried IRAS-assigned offset, and the whole prescribed-grid family (`create_return_periods`, `current_prescribed_period`, `last_ended_prescribed_period`) anchors on `(m − offset) mod 3 == 0`; the P298 registration-month anchor walked a grid the create path never generates (a NULL-offset org registered February would read Feb/May/Aug/Nov "missing" forever while its real returns' Apr/Jul/Oct/Jan starts were never credited — the disclosure and the create path could never intersect), and the P298 docstring's "the org model does not carry" justification was factually false. The re-landed fix anchors QUARTERLY on the org's prescribed grid (offset-aware, first anchor AT-OR-AFTER the registration month, day-insensitive) and MONTHLY on the create path's P158 forward anchor (day-1 → the registration month; mid-month → the following month). [E-ref] re-verified at source AND re-replicated standalone (today pinned 2026-12-25), five cases all passing: Jan-1 QUARTERLY NULL-offset → the three calendar quarters; **Feb-1 NULL-offset → Apr→Jun FIRST with Feb/Mar never named** (the exact shape this register's wave-2 harness asserted is the superseded contract); offset=1 Jan-15 → Feb→Apr first (never Jan→Mar); mid-month MONTHLY → 10 rows Feb→Nov; day-1 MONTHLY → 11 rows Jan→Nov. Status: RESOLVED stands — now at the prescribed-grid contract, carried by P299's +4 grid pins (a1 the offset grid, a3 the monthly forward anchor, **a4 the create-grid parity pin** — create from the registration date, then the disclosure must name nothing missing — and a5 the N-independence pin) plus the P300 Wave-C b3 re-anchor. The residual narrows honestly: the staggered real-world ASSIGNMENT for NULL-offset orgs stays a tax-owner data-entry fact (registered), not a model gap.
- **Wave-4 (2026-12-25):** holds — no product-code change in the P301/P302 range; the function verified intact (the offset anchor at `return_service.py:922`); the test file's changes were comment-only re-aims (P302/Wave B corrected the b3 docstring's INVERTED month-set claim — itself a prose defect the fresh-eyes pass caught). RESOLVED stands.
- **Wave-5 (2026-12-25):** holds — `return_service.py` absent from the P303/P304 range (verified by name-status); no product-code change; no schema rung (v1.2.101 holds). RESOLVED stands. **Stays registered:** the IRAS staggered-cycle assignment… [CORRECTED 2026-12-25, Wave-3: this sentence — and the P298 fix it summarized — was itself wrong; the org model DOES carry the assigned offset (`gst_prescribed_offset_months`, P111). See the Wave-3 bullet below.]
- **Locations:** `apps/backend/apps/gst/services/return_service.py:5163` (def — exact); the defect at `period_end = date(*_next_month(cursor…), 1) - timedelta(days=1)` — the cursor's own month-end; `step` never applied to the end; `while cursor <= today` includes the in-progress period; quarter anchoring `(cursor.month - 1) % step == 0`; one `.exists()` per period (N+1).
- **Claim:** a QUARTERLY org registered 2026-01-01 gets disclosed "missing" periods `01-01→01-31`, `04-01→04-30`, `07-01→07-31`, `10-01→10-31` while the actual created return covers `01-01→03-31`.
- **Evidence:** [E-orig] `_6` E22/E23 (live disclosure vs created return). [E-ref] the extracted logic **executed standalone** reproduces the exact four wrong rows; the in-progress Q4 is included; and **a non-January registrant (2026-02-01) silently loses February and March from the disclosure entirely** — an aggravation beyond the report's wording. Test gap verified: both setups in `tests/gst/test_deadline_surface_p243.py` are MONTHLY-only (`:131`, `:182`).
- **Impact:** the app's guard against a skipped statutory return misstates which period is outstanding; for mid-year registrants it can omit months outright.
- **Fix:** `period_end` = last day of `(cursor + step − 1)` months; stop when `period_end >= today`; derive alignment from the org's assigned cycle; fetch existing starts in one query; add QUARTERLY / mid-period-today / non-January-registration tests.
- **Closure evidence:** the new tests red-before/green-after; live `deadlines` matching the created return.
- **Source IDs:** `_6` `R3-M01` (sole source; new this round).

### CON-M5 — A factor-less privileged user can file a GST return inside the enrolment window
- **Severity:** Medium · **Confidence:** Verified at source (design) + live exhibit carried · **Status:** OPEN (design-level; the 14-day window is documented behaviour)
- **Locations:** `mfa_service.py:1233` (`require_step_up` — exact); the PRIVILEGED-tier 14-day grandfather window; the filing path accepts a factor-less actor in-window.
- **Evidence:** [E-orig] `_6` E25 — the demo Owner (no TOTP/passkey) filed to `FILED` with only a reference (`filed_late=true`, `days_late=238`); the surrounding MFA machinery verified sound at source in three passes (fail-closed `verify_login_code` at `:881`, 300 s step-up TTL at `:969`, replay pin, lock ladder, peppered recovery).
- **Impact:** the most consequential, effectively irreversible action is reachable with a stolen session inside the window — compounding CON-C1 (no MFA stands between a forged token and a filing).
- **Fix:** hard-require an enrolled factor for filing/amend/F8 in non-demo profiles; if the window stays, shorten and surface it.
- **Closure evidence:** the filing path returns the typed enrolment refusal for a factor-less PRIVILEGED actor outside demo profiles.
- **Source IDs:** `_6` `R3-M02`.

### CON-M6 — Release assurance: `main` unprotected; direct ungated commits carried the Critical exposures
- **Severity:** Medium (dissent: `_5` rated the family High) · **Confidence:** Verified (API + git history) · **Status:** OPEN
- **Wave-2 (2026-12-25):** [E-ref] re-verified via the GitHub API at HEAD `90095249`: `protected: False` — OPEN; P298 lists branch protection among "the owner's immediate actions … all owner-side, never code".
- **Wave-3 (2026-12-25):** re-verified at HEAD `1dc5f15c`: `protected: False` — OPEN, eighth consecutive round.
- **Wave-4 (2026-12-25):** re-verified at HEAD `42c5931e`: `protected: False` — OPEN, ninth consecutive round. A positive control worth recording: when the owner's mirror round reverted the runner's expect-lines to a stale count, the in-repo p178 count-parity gate caught it RED (the baseline full-suite run's only failure) and P301 closed it — the corpus gates function as a drift control even without branch protection; the protection itself remains the owner's off setting.
- **Wave-5 (2026-12-25):** re-verified at HEAD `ad1d6625`: `protected: False` — OPEN, tenth consecutive round.
- **Locations:** remote `main` (`protected: false`, `protection.enabled: false` — [E-ref] API re-checked; the original passes' rate-limited/absent lane closed); the commit range `a475d0c4`→`2a09a999` landing direct: the fresh-load-breaking `GRANT SELECT` (blob line 365, before `CREATE ROLE` at 5160; reverted `4862665f`; net-zero at HEAD — re-verified), the binary `docs/z_sandbox_external_url_env_fix.gz` (4,667 bytes), transcript logs (one carrying a JWT — CON-C3), and the PAT (CON-C2).
- **Evidence:** [E-ref] GitHub API + commit patches; [E-orig] `_2`'s git-history walk; `ci.yml` exists with zero `continue-on-error: true` (its *requiredness* is an owner setting).
- **Impact:** the channel through which every Critical exposure shipped; no required checks gate the schema file.
- **Fix:** branch protection (required review + required CI incl. a PG16/17 fresh-load lane and an upgrade-equivalence lane); CODEOWNERS on `database_schema.sql`.
- **Closure evidence:** the API returns an enabled configuration; a deliberately bad `GRANT` PR is blocked.
- **Source IDs:** R2 `M-06` · `_3` `M6` · `_4` `M-04` · `_5` `H-04` (High dissent) · `_6` `R3-M03` (× `R1 LSG-M01`, `21_1 M03`, `21_6 M10`, `23_1`, `23_2 M-06`).

### CON-M7 — Password/email breach screening is inert on the internet-facing demo
- **Severity:** Medium (dissent: `_4` held Low) · **Confidence:** Verified live · **Status:** OPEN
- **Wave-2 (2026-12-25):** [E-ref] the current live read (post-incident): `breach_corpus.password/email loaded:false, corpus_entries:0` — unchanged; the API host still carries no HSTS. OPEN.
- **Wave-3 (2026-12-25):** re-probed — identical body (`loaded:false`, `corpus_entries:0`). OPEN.
- **Locations:** live `/health/` + `/api/v1/health/` — `breach_corpus.password/email: loaded:false, corpus_entries:0`; the screening is fail-open by design; the shared Owner credential is published (`docs/z_sandbox_sanity_check.py:59`).
- **Evidence:** [E-ref] re-observed in every refresh pass; [E-orig] `_2` E01, `_5` E01.
- **Impact:** the documented screening controls do nothing on a host where the credential is public — the control gap compounds CON-H1 rather than standing alone.
- **Fix:** load the corpora at deploy; fail readiness when absent outside development.
- **Closure evidence:** `/health/` shows `loaded:true` (or the host is gated/withdrawn).
- **Source IDs:** `_4` `L-03` (Low) · `_6` `R3-M05` (Medium — adjudicated up) · `_5` (corpus row).

### CON-M8 — Upgrade-parity assurance is a manual exercise, not a gate
- **Severity:** Medium (post-execution re-scope: the parity itself is verified; the residual is process) · **Confidence:** Verified (executed, bounded) · **Status:** PARTIALLY CLOSED — residual open (shrank this wave)
- **Wave-2 (2026-12-25):** P298/Wave H landed `scripts/schema_parity_check.py` (282 lines) + `make schema-parity`: a scratch DB loaded fresh from `database_schema.sql` diffed against the live `test_ledgersg_dev` across 11 normalized catalog dimensions, exit 1 on drift, the scratch created and dropped read-only on the live side — the mechanical catalog-diff class is now a LOCAL GATE (green at HEAD, project-observed; the script + the Makefile target verified first-hand). **Still open:** the CI lane (not wired into `ci.yml` — grep-verified), the populated-ladder equivalence harness, and the rich-population/negative-battery/kill-replay coverage; plus the npm-audit CI lane arriving from CON-H3.
- **Wave-3 (2026-12-25):** the gate HARDENED (P299/Wave C: `_psql()` is_file validation with typed refusals, the INFRA exit-2 split — a failed scratch load never reads as drift, the PGUSER identifier gate before any DDL interpolation, the loud finally-drop) and SCOPED to the file's own object set — the empirical find: the gate false-answered drift at census 50/158 after pytest sessions because the Django test runner creates `core.auth_group`/`core.auth_group_permissions` live-side under `--reuse-db`; the auth_-prefixed tables are now excluded (measured live this wave: `test_ledgersg_dev` reads 50/158 unfiltered, 48/158 filtered). [E-ref] **`make schema-parity` EXECUTED by this register: PARITY across all 11 normalized dimensions, exit 0** — the local-gate half of the residual is now first-hand verified, not project-reported (+7 contract pins, `test_schema_parity_contract_p299.py`). The CI lane + populated-ladder + rich-population residuals stand (`ci.yml` unchanged in the range).
- **Wave-5 (2026-12-25):** [E-ref] `make schema-parity` RE-EXECUTED by this register at `ad1d6625`: **PARITY across all 11 normalized dimensions, exit 0** — second consecutive wave (the scratch DB created and dropped by the gate; post-drill census re-verified 48/158 both DBs, zero scratch leaks). No gate-source change in the range; the CI lane residual stands (no `ci.yml` in the range diff). P303's Wave B also completed the census-class expectations the gate's own docs carry (the DEPLOYMENT 46→48 and 48→73 re-derivations, verified under CON-H5).
- **Claim & evidence:** [E-ref] the populated v1.2.89→v1.2.101 harness ran on live PG17: all 12 rungs (`apply_p274`→`apply_p295`) exit 0; the upgraded vs fresh catalogs are **byte-identical across 11 dimensions** (columns, constraints+validation, indexes, triggers, function signatures+full bodies, policies with full expressions, RLS flags, grants, views, sequences); behavioral negative probes identical on both paths (RLS fail-closed, audit auth-shape refusal, duplicate `RETENTION_PURGE_RECOVERED` refusal); a partial-ladder interruption + full re-run converged. [E-orig] `_6`'s PG15 version-guard refusal (the guard works).
- **Residual:** rich population (large-table backfills), the full negative battery (cross-tenant writes, lineage forgery, purge GUC, org deletion with payments), mid-transaction kill/replay — and the harness is **not a CI gate**, so the next rung re-opens the risk (the inline-vs-standalone drift 21_2 DB-01 proved is real).
- **Fix:** land the harness as CI (scratch-DB ladder + normalized catalog diff + probe set).
- **Closure evidence:** the lane running in CI on every schema change.
- **Source IDs:** R2 `M-05` · `_3` `M5` · `_4` `I-01` (parity arm) · `_6` `R3-M04` (× `21_2 DB-01/02`, `21_4 F-H07`, `21_6 H01-H03`).

---

## 4. Low

### CON-L1 — Demo tenant hygiene (duplicates, regime NONE, audit leftovers)
- **Severity:** Low · **Confidence:** Verified live (carried — authenticated) · **Status:** OPEN
- **Claim/Evidence:** the demo user's org list carried `Demo Organisation` + six `Demo Tenant Two` duplicates (repeated `z_sandbox_sanity_check.py` runs — the names appear in no seed script) + audit leftovers (`ZZ-AUDIT-E2E-*`, `AUDIT-E2E-DISPOSABLE`); at `_6`'s session start the *default* org was an audit leftover; `Demo Organisation` is `gst_registered=true`, regime `NONE`, non-IRAS-format number, no returns. [E-orig] `_2` (6 duplicates), `_5` E05/E08 (regime NONE), `_6` E13/E29 (24 orgs; default restored).
- **Fix:** clean the tenant; give the seed a coherent regime; stop the sanity script from minting duplicates.
- **Source IDs:** R2 `L-01` · `_5` `L-01` · `_6` `R3-L01`.

### CON-L2 — Frontend a11y warnings (Radix `Missing Description`; React `unique "key" prop`)
- **Severity:** Low · **Confidence:** **Verified — reproduced live at the refresh** · **Status:** RESOLVED (2026-12-25 — re-reproduced as fixed, live)
- **Wave-2 (2026-12-25):** [E-ref] P298/Wave D's fix verified by re-running the SAME targeted suites that produced the wave-1 warnings: the banking directory run emits **0 "Missing `Description`" warnings** (wave-1: 5) — the four dialogs now carry `aria-describedby={undefined}`; the `dashboard-truth` run emits **0 "unique 'key' prop" warnings** (wave-1: 1) — the fixture's `compliance_alerts` entry carries its `id`. Both suites green first-hand (banking 20 files / 157 tests; dashboard-truth 13 tests). The full-suite zero-warning claim (1393/1393) is the project's own, recorded in the manifest.
- **Wave-3 (2026-12-25):** holds — and the guard itself improved: P299/Wave B replaced the P298 comment-count pin (which matched the file's OWN comment literals — a removed attribute still passed it) with a comment-immune `console.warn` spy pin driving the real tabs, and re-ran the banking directory [E-ref]: **green, 0 warnings**. The vitest count moves 1393 → 1394 (the spy pin).
- **Evidence:** [E-ref] targeted `vitest run` over the banking test directory emitted **5× "Missing `Description` or `aria-describedby={undefined}` for {DialogContent}"** (20 files / 157 tests, all passing); the `dashboard-truth` run emitted **"Each child in a list should have a unique 'key' prop."** (2 files / 13 tests, all passing). [E-orig] `_2`'s full-suite observation (1,392/1,392 with stderr warnings).
- **Fix:** add `DialogDescription`/`aria-describedby` to the banking dialogs; key the `DashboardClient` list; the suites stay green either way.
- **Source IDs:** R2 `L-02` · `_4` (corroborated) · `_6` (not repeated).

### CON-L3 — Exactly 20 operational/config tables `ON DELETE CASCADE` to `core.organisation`
- **Severity:** Low · **Confidence:** Verified (precise census at the refresh) · **Status:** OPEN
- **Evidence:** [E-ref] of 43 `REFERENCES core.organisation(id)`: **20 CASCADE** / 18 RESTRICT / 4 default / 1 SET NULL — including all four named (`banking.bank_account`, `banking.bank_transaction`, `core.organisation_setting`, `gst.reminder_delivery`); `banking.payment` and `journal.entry` are RESTRICT (v1.2.98/v1.2.100).
- **Impact:** unreached in normal flows (soft-deactivation), but a hard org delete would cascade banking history.
- **Fix:** review the banking pair toward RESTRICT; keep the census in the parity harness.
- **Source IDs:** R2 `L-03` · `_4` `L-02` · `_5` (L-03 cross-ref) · `_6` (L-01 cross-ref).

### CON-L4 — Credential documentation drift (two passwords published; docs disagree)
- **Severity:** Low · **Confidence:** Verified at source · **Status:** RESOLVED-AS-DOCUMENTED (2026-12-25 — the drift explicitly reconciled; rotation registered owner-side)
- **Evidence:** [E-ref] the older demo password literal at `run_z_sandbox_tests.sh:224,260`, `env_settings_explained.md:10`, `readme_cloudflare_tunnel_config.md:39/:43`; the live substrate accepts the `sanity_check.py:59` credential — scripts following the older docs fail their login probe. Both passwords are published.
- **Wave-2 (2026-12-25):** [E-ref] P298/Wave F(3) added the credential-provenance note to the docker docs: BOTH demo credentials named with their volume provenance (the fresh-volume bootstrap default vs the standing mirror volume's `sanity_check.py` constant) — the docs no longer silently disagree; rotation is registered as the owner-side action. The published-credential exposure itself remains under the dev-mirror posture family (ignored-by-design); the documentation-drift defect this finding named is closed.
- **Fix:** one documented credential; align all four documents; rotate.
- **Source IDs:** `_6` `R3-L02`.

### CON-L5 — Development rate-limit budgets are 6× production
- **Severity:** Low · **Confidence:** Verified at source (exact) · **Status:** OPEN
- **Evidence:** [E-ref] `base.py:433/:435` (10/min IP, 30/min user) vs `development.py:153/:161` (60/120). [E-orig] `_6` E11 — a 140-request burst → 49×401 + 91×429 (the limiter works; the budget is the dev one).
- **Impact:** informational for a demo; matters if the profile is ever promoted.
- **Source IDs:** `_6` `R3-L03`.

### CON-L6 — Well-known infrastructure password defaults in the runner
- **Severity:** Low · **Confidence:** Verified at source · **Status:** OPEN
- **Evidence:** [E-ref] `Z_SANDBOX_APP_PASSWORD:-<well-known placeholder>` at `run_z_sandbox_tests.sh:64` (guard comment `:52`); DB/Redis defaults alongside. The database is not tunnel-published — host-only exposure — but the pattern repeats CON-C1.
- **Source IDs:** `_6` `R3-L04`.

### CON-L7 — The statutory turnover verdict exists but is not surfaced on the dashboard
- **Severity:** Low (downgraded from the original "monitor missing" claim) · **Confidence:** Verified at source · **Status:** OPEN (product/linkage choice)
- **Evidence:** [V-src] the statutory monitor **exists end-to-end** — `gst/services/turnover_monitor_service.py` (ADR-P182: completed-CY strictly > S$1m → CRITICAL with the 30-Jan window; evidenced forecast → WARNING; capital-asset exclusion; rolling run-rate disclosed-only), wired to `turnover-status/`/`turnover-snapshots/` (`gst/urls.py:152-163`, `gst/views.py:1361-1365`) and surfaced by the reports-page `turnover-monitor-banner` (`reports-client.tsx:691-704`, tested). The dashboard card rides the rolling basis, honestly labeled at API (`dashboard_service.py:234`) and UI (`dashboard-client.tsx:368-370`).
- **Fix (product decision):** surface the statutory verdict on the dashboard card; keep the rolling label.
- **Source IDs:** R2 `M-04` · `_3` `M4` · `_4` `L-01` · `_5` `M-04` · `_6` `L-03` (× `21_1 M01`, `23_2 M-04`).

---

## 5. Informational

### CON-I1 — Local workflow states are not IRAS/Peppol receipts
- **Status:** standing boundary. Local `FILED`/`iras_confirmation`/`is_configured`/Peppol `DELIVERED` are workflow states; the API itself discloses `activation.c5_activation_verified=false` and the honesty note. [E-orig] `_2` E27, `_5`, `_6` R3-I03. ADR-P154 is the only path to claiming submission.
- **Source IDs:** R2 `I-01` · `_5` `I-01` · `_6` `R3-I03` (× `21_5`, `23_2`).

### CON-I2 — Backend dynamic gates remain independently unexecuted
- **Status:** still true after every pass — `pytest` (project-reported 5,113), `mypy`, `ruff`, `rls_smoke` 17/17, Playwright 86, `next build` require a Django ≥3.12 stack / Chromium no pass provided. [E-ref] the PG17-dependent lanes (census, upgrade harness, restore drill, RLS probes) and the npm lane **were** executed; the Django lanes were not.
- **Wave-2 (2026-12-25):** the project's own P298 definitive runs are now recorded first-hand in committed evidence (manifest + changelog + session logs: pytest 5124 · vitest 1393 · e2e 86/86 · tsc 0 · eslint 0 · npm audit 0 · census 48/158 · schema-parity green) — still not INDEPENDENTLY executed by an audit session (no Django stack exists in this environment; the sandbox's PostgreSQL was re-verified at 48/158 this wave after an OS-crash restore). The independent-execution bar stands.
- **Wave-3 (2026-12-25):** narrowed further — the parity gate is now INDEPENDENTLY executed by this register (`make schema-parity` → PARITY ×11, exit 0; the sandbox's stdlib-only venv suffices for it), and the count claims moved to 5,137/1,394/86 at P300 (project-observed, committed evidence). The Django stack remains absent here (verified this wave: `apps/backend/.venv` is stdlib-only — Python 3.14.7, pytest 9.2.0, no Django module, no `.env`; the only `django` directory on the host is an unrelated project's mypy cache; Redis is up with no consumer) — pytest/mypy/ruff/rls_smoke/e2e remain unexecuted independently. The bar stands, now scoped precisely: it needs a Django 6.0.11 environment with the DB env contract — the P298 session's own rebuild recipe (the recycle class) is the documented path.
- **Wave-5 (2026-12-25):** re-verified — `import django` still fails in the sandbox venv (ModuleNotFoundError; no environment change). The dynamic gates remain unexecuted independently; the project's own counts (5,142/1,394/86 at P304) remain project-observed with committed evidence.
- **Closure:** one operator run on a provisioned host (`pytest -q && ruff check . && mypy .` + the e2e suite).
- **Source IDs:** R2 `I-01` · `_4` `I-01` · `_5` `I-02` · `_6` `R3-I01` · `_3` (blocked-run rules).

### CON-I3 — The corpus contains planning artifacts and propagated literals
- **Status:** `_3`'s plan half and `_4`'s Part 1/Part 2 are planning documents; `_3`'s plan section reproduces a dev key literal (2 hits); `_4`'s original text reproduced a demo password (redacted at the refresh). Treated as context, not assurance.
- **Wave-3 (2026-12-25):** narrowed — the operational-doc literals (the PAT, the auto-logout JWT) are redacted at HEAD (verified); the remaining corpus-literal population is `_3`'s dev `SECRET_KEY` (equality-MATCH-verified, 2 sites) and the three `docs/archive/` JWT files (now tracked under CON-C3). [Label corrected 2026-12-25, Wave-4: this bullet was mislabeled "Wave-2" by the wave-3 script — §8 row 26.]
- **Wave-4 (2026-12-25):** narrowed to its floor — the archive tier is complete (zero eyJ in `docs/archive/`); the corpus's last propagated literal is `_3`'s dev `SECRET_KEY` (2 sites, MATCH-verified this wave).
- **Wave-5 (2026-12-25):** holds — the MATCH re-verified; the staged rebuild log repeats already-published defaults only (tracked under CON-C3/CON-C1, §15.2 — no new literal class).
- **Source IDs:** `_4` `I-02` (+ the refresh's own hygiene fixes, §8).

### CON-I4 — The `sid` truthiness concern is closed as not-a-defect
- **Status:** **CLOSED.** `mfa_service.py:1027` (`if not sid:`) is the repo's only truthiness sid site; it *refuses* every falsy sid (stricter than the refresh path's `is not None` fence — P292/D1), the platform mints only `uuid4().hex` (`auth_service.py:419`), and the 3-pass sweep residue is a REGISTERED design residual with the fence + access-token TTL as guarantees. [V-src] census + read.
- **Source IDs:** R2 `M-07` · `_3` `M7` · `_4` `M-06` · `_5` (residual row) · `_6` `R3-I02`.

---

## 6. Closure register (families the corpus resolved — with provenance)

| Family | Resolution | Provenance |
|---|---|---|
| Retention archive completeness (`21_1 C01`, `21_6 C02`, `21_2 DB-03`) | `archive_version=2`, 21 boxes + declarations + lineage + field-census gate; fsynced two-phase staging; `FOR UPDATE` + digest re-checks; `--verify`; v1.2.101 index | [V-src] `_serialize_return` `:194`, `_ARCHIVE_VERSION = 2` `:91`; the index's refusal **executed**; the reconstruction rehearsal itself outstanding |
| Refresh-replay lineage revocation (`21_5 M-05`) | `_revoke_replayed_lineage` kills the whole `sid` family, siblings survive | [E-orig] `_2` E02c |
| Deactivated-org chokepoint | `403 organisation_inactive` on writes; `set-default-org` refuses | [E-orig] `_2` E03c; [V-src] `tenant_context.py:212-225` |
| One-default-org invariant | P285/C3 demotion + `uq_user_organisation_one_default` | [E-orig] `_2` E03b; [V-src] index `:4176/:13727` |
| Coverage RLS delete + 6 auth-table REVOKEs | `rls_delete_invoicenow_coverage`; the six REVOKEs | [V-src] `:10787/:13675`, `:13704-13709`; [E-orig] `_2` E04d |
| Retention purge triple gate | GUC + `pg_has_role(ledgersg_retention)` + SGT expiry + legal-hold | [V-src] v1.2.97 rung; `GRANT ledgersg_retention TO ledgersg` `:13667` |
| `journal.entry`/`banking.payment` org FKs CASCADE→RESTRICT | v1.2.98 / v1.2.100, `NOT VALID` fallback | [V-src] `:10784/:10786` |
| BCRS deposits classify `STANDARD_RATED` | P285/B3 | [E-orig] `_2` E04c |
| Coverage boundary serializers | Unknown key / non-scalar / overflow typed 400s | [E-orig] `_2` E05a; [V-src] `organisation.py:188` pattern |
| `LATE_SUBMITTED`/`TIMING_UNKNOWN` totals | Additive disclosure counters; disjoint sums match | [E-orig] `_2` E05b; [V-src] totals vocabulary |
| Peppol settings no-wipe round-trip | GET returns AP fields; PATCH preserves | [E-orig] `_2` E07 |
| Manual supersession lock + ACTIVE filter | `select_for_update`, `critical=True`, ACTIVE scope | [E-orig] `_2` E05b; [V-src] |
| `tsc`/`next build` restored | exit 0 at HEAD | [E-orig] `_2` (vitest corroborated at the refresh) |
| `unfiled_gst_liability` dashboard line | present, period-bounded | [E-orig] `_2` E08 |
| p274/p275 rung scripts + stamper/pre-flight | shipped; fail-closed p244+ | [V-src] 33 scripts inventoried; the harness ran them |
| Login no-enumeration + `alg=none` rejection | identical 401s; 401 on `alg=none` | [E-orig] `_2` E02a/b; [E-ref] the 401 shape re-proven |
| Immediate session revocation on logout | old access token 401 post-logout | [E-orig] `_6` E30 |
| Split-host `session_hint` auto-logout fix | `Domain=.jesspete.shop` wiring | [V-src] compose `:94` + `_hint_domain()`; [E-orig] `_2`/`_5` cookie reads |
| PG version guard | refuses <16 at load | [E-orig] `_6` (PG15 refusal); [V-src] `:79-82` |
| `session_hint` fix provenance + schema banners | banner parity v1.2.101 | [V-src] head/tail greps |

---

## 7. Disposition matrix — every source ID accounted for

| Consolidated | Source IDs (all accounted for) |
|---|---|
| CON-C1 | `_2` C-02 · `_3` H2 · `_4` C-02 · `_5` C-02 · `_6` R3-C01 · (R1 `LSG-H02`) |
| CON-C2 | `_2` C-01 · `_3` (context) · `_4` C-01 · `_5` C-01 · `_6` R3-C02 |
| CON-C3 | `_4` C-03 · `_6` R3-C02 (JWT half) · (R1 `LSG-C01`) |
| CON-H1 | `_2` H-01 · `_3` H1 · `_4` H-01 · `_5` H-01 · `_6` R3-H01 · (R1 `LSG-H01`) |
| CON-H2 | `_2` H-02 · `_3` H3, H4 · `_4` H-02 · `_5` H-02 · `_6` R3-H02 · (R1 `LSG-H03/H04`) |
| CON-H3 | `_2` H-03 · `_3` H6 · `_4` H-03 · `_5` H-03 · `_6` R3-H03 |
| CON-H4 | `_4` H-04 · `_6` R3-C02 (scrub half) |
| CON-H5 | `_3` H5 · `_4` M-05 · `_6` §6 restore row · (R1 `LSG-H05`, `23_1 H05`) |
| CON-M1 | `_2` M-01 · `_3` M1 · `_4` M-01 · `_5` M-02 · (FIN-01 family) |
| CON-M2 | `_2` M-02 · `_3` M2 · `_4` M-02 · `_5` M-05 |
| CON-M3 | `_2` M-03 · `_3` M3 · `_4` M-03 · `_5` M-03 |
| CON-M4 | `_6` R3-M01 |
| CON-M5 | `_6` R3-M02 |
| CON-M6 | `_2` M-06 · `_3` M6 · `_4` M-04 · `_5` H-04 · `_6` R3-M03 · (R1 `LSG-M01`) |
| CON-M7 | `_4` L-03 · `_6` R3-M05 · (23_1 L02) |
| CON-M8 | `_2` M-05 · `_3` M5 · `_4` I-01 (parity arm) · `_6` R3-M04 |
| CON-L1 | `_2` L-01 · `_5` L-01 · `_6` R3-L01 |
| CON-L2 | `_2` L-02 · `_6` (corroborated) |
| CON-L3 | `_2` L-03 · `_4` L-02 · `_5`/`_6` (cross-refs) |
| CON-L4 | `_6` R3-L02 |
| CON-L5 | `_6` R3-L03 |
| CON-L6 | `_6` R3-L04 |
| CON-L7 | `_2` M-04 · `_3` M4 · `_4` L-01 · `_5` M-04 · `_6` L-03 · (21_1 M01, 23_2 M-04) |
| CON-I1 | `_2` I-01 (statutory half) · `_5` I-01 · `_6` R3-I03 |
| CON-I2 | `_2` I-01 (verification half) · `_4` I-01 · `_5` I-02 · `_6` R3-I01 |
| CON-I3 | `_4` I-02 |
| CON-I4 (closed) | `_2` M-07 · `_3` M7 · `_4` M-06 · `_6` R3-I02 |

**Accounting check:** the five reports' raw rows (≈85, including duplicates and the `_3`/`_4` planning registries) all resolve to a consolidated ID, a closure-register family, or a documented supersession. `_7` (unreviewed) is out of scope by rule.

---

## 8. Validation-session corrections register (what the refresh changed — including this session's own errors)

| # | Original claim | Corrected finding | Where |
|---|---|---|---|
| 1 | `_3` initial: H5 "§20 not found → Superseded" | §20/Appendix C exist (`:651/:694`); the drill executed → **re-opened High** | `_3` §3 H5 |
| 2 | `_3` initial: M1 "function absent → Superseded" | `_journal_cash_magnitude` exists at `:5052-5074` → **re-opened Medium** | `_3` §3 M1 |
| 3 | `_3` initial: M4 "no statutory monitor" | the monitor exists end-to-end (ADR-P182) → **superseded**; residual = dashboard surfacing (Low) | `_3` §3 M4; `_4` L-01 |
| 4 | `_4` C-02: "none of the 4 published candidates passes boot" | per-candidate: the two `django-insecure-` keys **are rejected**; the runner default + envelope keys pass (E097/E098 are format-only) | `_4` §3 C-02 |
| 5 | `_4` M-02: p288/p294 "via `_stamp_schema_rung`'s own pre_flight" | no shared pre-flight; the **stamper's own already-ahead gate** (exit 3) covers them | `_4` §3 M-02 |
| 6 | `_2` H-03: parse5 "patched >8.1.0" | Advisory DB: vulnerable `<8.1.1` → first patched **8.1.1**; CVEs added | `_4`/consolidated |
| 7 | `_2` §3.2: `ledgersg_app` "created at 5159" | the grep line is **5160** | consolidated |
| 8 | `_2` §8.1 AST: `mfa_reseal_devices.py:174` | the handler sits at **:175** | consolidated |
| 9 | `_5`/`_6` H-02③ vs `_3` H4 dispute (RC standard-rated vs zero-rated) | both sub-paths real — the `SR` branch (`:314-315`) precedes the OVR arm (`:339-341`); `RS`-coded → `STANDARD_RATED`; component-free → `ZERO_RATED` | `_4`/`_6` refreshes |
| 10 | This session's own `_3` refresh: `DEBUG = True` cited at `development.py:22` | exact line **:25** (fixed in `_3`) | `_3` (corrected) |
| 11 | `_3` initial: H6/M6 "Unverifiable" | npm audit **executed** (2 high, CVEs); branch protection **verified** (`protected: false`) | `_3`/`_4`/`_6` refreshes |
| 12 | Corpus hygiene: credential literals reproduced in report text (`_3` plan ×2; `_4` §8.1; `_6` L-02/L-04) | redacted to presence-only during the refresh passes | `_2`–`_6` |
| 13 | The P298 changelog claims the p243 census allow-list "admits 48/158" | verified exact at source — the gate set is `{"45/150", "48/157", "48/158"}` (the wave-2 grep's initial miss was pattern-shape, resolved by reading the gate) | CON-M2 |
| 14 | Wave-1's parse5 patch floor "8.1.1" (refining `_2`'s ">8.1.0") | confirmed by the landed lockfile (8.1.1) + 0-vulnerability audits in BOTH modes | CON-H3 |
| 15 | The wave-1 corpus-literal sweep reported "1 JWT hit" docs-wide | that sweep was scoped to the audited doc set — a tree-wide `eyJhbGciOi` sweep finds 3 MORE committed JWT literals in `docs/archive/` | CON-C3 |
| 16 | The restore recipe's step-2 single-replay shape | clarified by drill: it presumes the `pg_dumpall` form (whose `\connect` interleaves route per-DB sections); a per-DB `pg_dump` MUST be replayed with an explicit `-d` per target — the drill's own first attempt proved the failure mode and was cleaned | CON-H5 |
| 17 | The wave-1 posture reads (admin 200; no web HSTS) | the mirror now answers admin 404 + web HSTS + web-root 307 while the API health stays dev-shaped — movement recorded, attribution not resolvable unauthenticated; the mirror also suffered a 502 availability incident mid-session | CON-H1 |
| 18 | The consolidation file itself | committed unchanged by the owner at blob `660b6ce5` (was untracked at wave-1 close) | — |
| 19 | **This register's wave-2 M4 verdict ("RESOLVED" at the P298 shape)** | the P298 shape was itself defective — the registration-month anchor vs the P111 prescribed-grid family (a NULL-offset Feb registrant's disclosure could never intersect the create path's grid); P299 re-landed the fix on the org's prescribed grid; re-verified this wave at source + standalone. The register's wave-2 harness asserted the superseded contract — the trail recorded in full | CON-M4 |
| 20 | P300's "docs/archive answers ZERO eyJ residue" | 2 eyJ fragments (26-char header prefixes — not credentials) remain in `AUTHENTICATION_FLOW_REMEDIATION_PLAN.md`; the claim's scope was narrower than stated | CON-C3 |
| 21 | This register's wave-2 sweep pattern (`eyJhbGciOi`-only) | structurally missed the `eyJ0eXAi` header class (P300's own note names it) — the durable detection pattern for any future sweep is `eyJ[A-Za-z0-9_.-]{20,}` | CON-C3 |
| 22 | The restore recipe's step-3 census form | auth_-sensitive: reads 50/158 on a pytest-touched volume (the P299 `auth_` residue, measured live) vs 48/158 filtered — adopt the runner's excluding form | CON-H5 |
| 23 | Row 20's follow-through (the P300 "ZERO residue" overstatement) | **CLOSED at P301** — the remaining 5 placeholder-class fragments redacted with the honest marker distinction ("never live credentials — no revocation owed"); `docs/archive/` → zero eyJ, verified tree-wide this wave | CON-C3 |
| 24 | Row 21's durable sweep pattern (`eyJ[A-Za-z0-9_.-]{20,}`) | **ADOPTED by P302** for its own QA sweep — the pattern-transfer verified in the plan doc | CON-C3 |
| 25 | Row 22's recipe-census refinement | **ACTIONED at P302** — the procedure doc's census sites (§6 ×2, the §20 restore verification, two more) carry the `auth_`-excluding form with the P299-residue rationale; verified at source this wave | CON-H5 |
| 26 | This register's wave-3 script mislabeled the CON-I3 bullet "Wave-2" (the wave-2 bullet count read 17) | caught by the wave-4 anchor-verification guard (its 0-match refusal) and corrected in-step | — |
| 27 | This register's own prose propagated the doctrine function's WRONG NAME (`_is_canonical_tuple`) — P303/F4 established the true name `_is_canonical_triplet` and corrected the project's living surfaces; this register was a propagated surface its sweep did not reach | corrected in-step this wave at the 2 formal sites (the M2 wave-4 bullet + the §14.3 row); the owner-appended chat-summary block keeps the old name as era-locked addenda (noted, not edited) | CON-M2 |

## 9. Evidence-provenance summary

- **Executed by the validation refresh ([E-ref]):** upgrade-parity harness (12 rungs, 11-dimension diff, negative probes); restore drill (mixed-state oracle); live census ×2 DBs × multiple passes; RLS fail-closed probe; npm audit + Advisory-DB resolution; per-candidate key-gate matrix; R3-M01 standalone replication; L-02 warning reproduction; live posture probes ×3 sessions (incl. `rpId`, CSP, CORS, Cloudflare IP-spoof); branch-protection API; rung-ladder execution incl. re-run idempotence.
- **Executed by the original reports ([E-orig]):** ~74 authenticated/unauthenticated E2E scenarios across `_2`/`_5`/`_6`; the JWT HMAC match; web gates (`tsc`/`eslint`/`next build`/`vitest`/`npm audit`); the PG15 guard refusal.
- **Carried ([Carried]):** IRAS primary-source readings (re-fetch 404'd at the refresh); authenticated scenario details beyond the carried summaries; the 3.67 s@10k benchmark; the E04b fixture composition.
- **Still unexecuted anywhere:** backend `pytest`/`mypy`/`ruff`/`rls_smoke`; Playwright; the M-01 runtime tests; the M-06 race probe; the corrected-§20 drill; a real passkey ceremony.

## 10. Consolidated remediation roadmap (merged, risk-ordered)

1. **P0 — secret custody & containment (CON-C1/C2/C3, CON-H1):** ◐ **PARTIAL 2026-12-25** — the committed literals are redacted at HEAD (the PAT + the known JWT; verified), but the PAT/lineage revocations, key rotation, runtime-secret injection, the denylist expansion, the dev-posture cutover, and now the three `docs/archive/` JWT literals all remain. *Owner action — seventh consecutive round.*
2. **P0 — supply chain (CON-H3):** ✅ **DONE 2026-12-25 (verified)** — the lockfile-only fix landed (1.54.0 / 8.1.1), both audit modes answer 0, tsc/eslint verified 0; the CI audit-lane residual moved to item 8.
3. **P0/P1 — corpus integrity (CON-H4):** ◐ **PARTIAL 2026-12-25** — the operational-doc literals redacted (verified); the scrubbed findings remain un-restored (registered), `_3`'s dev-key literal remains, `docs/archive/` added three JWT files to the sweep, and branch protection is still off (verified).
4. **P1 — restore runbook (CON-H5):** ✅ **DONE 2026-12-25 (verified)** — the fail-closed recipe replaced the plain replay (stop writers → DROP/CREATE → `ON_ERROR_STOP=1` → the 48/158 census + sanity script; off-host backups documented) and was executed green by this register's drill.
5. **P1 — statutory alignment (CON-H2):** tax-owner ADRs; `coverage_transaction_date`; cohorts/exclusions; gated totals.
6. **P1 — correctness seams (CON-M1, CON-M4, CON-M2):** ✅ M4 **DONE 2026-12-25 (verified: fix + standalone replication + 5 tests)**; M2 largely done (three legs verified; the FROM-version residual named); M1 HELD by the owner ruling (FIN-01).
7. **P1 — governance (CON-M6):** branch protection + CODEOWNERS + the schema CI lanes. (Re-verified off 2026-12-25.)
8. **P2 — hardening & scale (CON-M3, CON-M5, CON-M7, CON-M8):** coverage pagination; the filing factor requirement outside demo profiles; breach-corpus loading + readiness; the parity harness as CI (◐ the local `make schema-parity` gate landed AND executed green by this register 2026-12-25 — the auth_-scoped 11 dimensions, exit 0; the CI lane, the populated-ladder harness, and the npm-audit lane remain).
9. **P3 — hygiene (CON-L1…L7):** ✅ L2 (a11y warnings) and L4 (credential-doc alignment) **DONE 2026-12-25 (verified)**; the demo-tenant cleanup, CASCADE review, rate-limit note, runner defaults, and the dashboard surfacing decision remain open.
10. **Verification debt (CON-I2):** one provisioned-host run of the Django gates + e2e to convert the last project-reported counts into independent observations.

---

## 11. Residual risk statement

The consolidation's own blind spots: (a) no Django stack has executed the backend suite in an audit session — the counts (now 5,142/1,394/86 at P304) are project-observed first-hand with committed evidence, still not independently re-executed (the audit sandbox carries only a stdlib venv — see CON-I2's Wave-3 bullet); (b) all authenticated evidence is carried from the reports' own sessions (the refresh used no credentials); (c) report `_7` remains unreviewed by this register (P298's own registry consumed it; its NO-GO conclusion corroborates); (d) the registry reflects HEAD `ad1d6625` (the P303+P304 waves, 2026-12-25) — the rung history will move with the next schema wave. **Wave-2 structural note:** the P298 wave executed the corpus's actionable set and held the owner-ruling rows — the open engineering-defect population fell 23 → 14, and every remaining open item is owner-side (secret custody, branch protection, the dev-posture family) or ruling-bound (FIN-01, OPS-01, the tax-owner family). **Wave-3 structural note:** the loop became BIDIRECTIONAL — the register's wave-2 output drove P300's remediation, verified in wave 3 (with the claim-scope correction, §8 row 20). **Wave-4 structural note:** the protocol's second completed round — corrections rows 20, 21, and 22 were ALL actioned by P301/P302 and ALL verified at source this wave (§8 rows 23–25); the register's own M4 verdict survived its supersession; the archive tier closed to zero. **Wave-5 structural note:** the register ran AHEAD of history for the first time — catching a locally staged, secret-bearing-class archive log BEFORE the owner's commit (§15.2), and P303's name-doctrine pass flowed back into this register's own prose (row 27); the wave plans' standing-rows lists now carry this register's own roadmap IDs (FIN-01, OPS-01) verbatim — the register's taxonomy has been adopted into the project's self-audit vocabulary. The permanent finding stands, now starker: **the deployment and key-custody family has been open across TEN consecutive audit rounds while engineering defects closed around it** — it requires an owner and a dated action, not another audit.

---

---

## 12. Wave-2 re-validation evidence log (2026-12-25, post-P298)

### 12.1 The delta

`c45a818d..90095249` = three commits: `088a50bf` + `90095249` (session logs) and **`455f286e` — P298**, the wave that executed "the seven reports' validated actionable set". File-level classification: backend app code = `gst/services/return_service.py` ONLY; web = `banking-client.tsx` + two a11y test files + `package-lock.json`; scripts = 14 rung scripts + the new `schema_parity_check.py`; docs = the operational family + the audit corpus (including this file, committed unchanged at blob `660b6ce5`); **no schema change (v1.2.101 HOLDS), no `peppol/`, no `mfa_service`, no settings, no `ci.yml` change** — which is exactly why the held/ignored rows read unchanged.

### 12.2 P298 waves → consolidated IDs

| P298 wave | Consolidated target | Verdict (evidence tier) |
|---|---|---|
| A — the dependency triage | CON-H3 | **RESOLVED** [E-ref: both audit modes 0; versions = the first-patched releases; tsc/eslint 0 after `npm ci`] |
| B — the quarterly fix | CON-M4 | **RESOLVED** [E-ref: source + standalone re-replication + 5 pins mapping 1:1 to this register's closure evidence] |
| C — the rung-tooling era | CON-M2 | **LARGELY RESOLVED** [E-ref: allow-list, portable resolution, shared pre-flight verified; one residual named] |
| D — the vitest warnings | CON-L2 | **RESOLVED** [E-ref: the same targeted suites re-run → 0 warnings in both classes] |
| E — the secret redactions | CON-C2, CON-C3 | **PARTIALLY RESOLVED** [E-ref: HEAD literals gone (long-token regexes); revocation + history = owner actions; C3 EXPANDED by the archive sweep] |
| F — the docs family | CON-H5, CON-L4 | **H5 RESOLVED** (recipe verified + drill executed green) · **L4 RESOLVED-AS-DOCUMENTED** |
| H — the mechanical parity gate | CON-M8 | residual shrank (the local gate landed; the CI lane open) |
| (held rows) | CON-M1, M3, M5, H2 | owner-ruling-bound — verified untouched |
| (ignored-by-design) | CON-C1, H1, M7, L5, L6 | verified unchanged; the owner disposition stands |

Findings with no P298 contact and no surface diff — CON-L1, L3, L7, I1, I4 — unchanged (I4 remains closed).

### 12.3 Executed-probe inventory (all [E-ref], this wave)

1. `npm audit` + `npm audit --omit=dev` on the P298 lockfile → **0 vulnerabilities both**; es-toolkit 1.54.0 / parse5 8.1.1 read from the lockfile.
2. `npm ci` (the new lockfile) → `tsc --noEmit` 0, `eslint` 0. (The pre-reinstall attempt's two TS2307s were stale-artifact shaped — `@types/qrcode` absent from the old tree, a stale `.next/types` validator — environment, not source.)
3. Targeted vitest: the banking directory (the wave-1 warning source) → **0** "Missing `Description`"; `dashboard-truth` → **0** "unique 'key' prop"; both green.
4. The M4 walk transcribed from the fixed source and executed standalone (today pinned 2026-12-25): three quarter spans for the Jan registrant; Feb+Mar retained for the Feb registrant; 11 monthly rows with December excluded — all assertions passed.
5. Census ×2 DBs (the runner's own information_schema query) → **48/158 both**; re-verified after the drill cleanup; the recipe's own query form also reads 48/158. Zero scratch-DB leaks at close.
6. The H5 recipe executed end-to-end on a scratch DB (created and dropped): the plain dump re-confirmed 0 DROP statements; the recipe shape (DROP/CREATE + explicit retarget + `ON_ERROR_STOP=1`) → rc=0, the sentinel eliminated, the pre-snapshot row restored. The drill's own first attempt (a per-DB dump replayed against the wrong target) demonstrated the recipe's named pitfall and was cleaned immediately.
7. GitHub API: `branches/main` → `protected: False` at `90095249`.
8. Live posture (unauthenticated): the mirror suffered a 502 availability incident mid-session; after recovery the API health body remains dev-shaped (`breach_corpus loaded:false`, no `build_sha`), the API host still sends no HSTS, and the web host now sends HSTS + a 307 root + an admin 404 (was 200). Recorded, not attributed.
9. Git/grep tier: the long-token PAT regex → 0 committed hits; `eyJ` in the auto-logout doc → 0; `eyJhbGciOi` tree-wide → the 3 archive files; `_3`'s dev-key literal MATCH-verified against `development.py:30` (an equality check — the value never reproduced); `LSG-C01` in R1 → 0 (the scrub stands); the p243 gate set, the p228 resolver, and the p288/p294 pre-flight delegations read at source.

### 12.4 Environment note

The audit sandbox crashed and was restored mid-wave (binary loss → restore). PostgreSQL 17.12 returned at `127.0.0.1:5432`; both databases re-verified at 48/158 after restoration and again after every scratch exercise. The dev DB was briefly touched by the drill's first attempt (one stray `public.keep_me` table from a wrong-target replay) — dropped in-step, the public schema re-listed to its 13 framework tables, the census re-verified. No other writes.

---

---

## 13. Wave-3 re-validation evidence log (2026-12-25, post-P299 + P300)

### 13.1 The delta

`90095249..1dc5f15c` = five commits: **`08318bab` — P299** ("the prescribed grid's own disclosure" — the P298 changeset self-audit's validated set: the M4 re-fix, the parity-gate hardening, the pin re-aims) + **`9ed48159` — P300** ("the boot gate's own arithmetic" — the E111 lexical-max repair + this register's archive-tier redaction actioned) + three session logs (one of which committed the wave-2 register, which the owner saved verbatim as `docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidated_report_update.md` and whose verdict table drove P300's "one actionable expansion"). File-level: `return_service.py` (the M4 re-fix), `base.py` (the E111 check), `schema_parity_check.py` + `_rung_pre_flight.py` (the gate hardening), the runner + a committed `.before` backup, the three archive docs (the redaction), the settlement test family (the mint-width collision repair — test infrastructure, NOT the FIN-01 netting), two new plan docs + the Django-6.1 concerns doc. **No schema rung (v1.2.101 holds), no `ci.yml` change, no `peppol/`, no `mfa_service`** — the held/ignored rows read unchanged, again.

### 13.2 The loop closure (register → fix → verified)

For the first time the register's findings drove a remediation the register then verified: the wave-2 C3 expansion (three archive JWT files) became P300/Wave B's redaction, verified at HEAD this wave (the three files carry the `[REDACTED-SESSION-CREDENTIAL-P300…]` placeholder; a tree-wide FULL-token sweep answers zero). Two corrections flow back: P300's "ZERO eyJ residue" claim is literally inaccurate (2 non-credential 26-char header-prefix fragments remain in a fourth archive file), and this register's own wave-2 sweep pattern (`eyJhbGciOi`-only) structurally missed the `eyJ0eXAi` class — the durable detection pattern is `eyJ[A-Za-z0-9_.-]{20,}`.

### 13.3 Verdicts this wave

| Finding | Wave-3 verdict |
|---|---|
| CON-M4 | RESOLVED **re-verified at the corrected (prescribed-grid) contract** — the wave-2 verdict had validated the P298 shape, which P299's self-audit proved anchored on the wrong grid (`gst_prescribed_offset_months`, P111); the re-landed fix re-verified at source + standalone (five cases; Feb/Mar never named for a NULL-offset Feb registrant) |
| CON-C3 | PARTIALLY RESOLVED — the archive redaction landed and is verified; the residual narrows to 2 non-credential header-prefix fragments + the owner-side revocation/history family |
| CON-M2 | LARGELY RESOLVED — the family's boot-check facet (the E111 lexical-max false-fire + its masking-pin tautology) resolved by P300/Wave A, verified at source; the FROM-version pre-check residual stands |
| CON-M8 | PARTIALLY CLOSED — the gate hardened (contract pins, infra exit, PGUSER gate, loud drop, the auth_-scoping) AND **executed green by this register** (PARITY ×11, exit 0); the CI-lane + populated-ladder residuals stand |
| CON-H5 | RESOLVED — recipe intact; one auth_-sensitivity refinement registered (§8 row 22) |
| CON-C1, H1, H4, M1, M6, M7, L1, L3, L5, L6, L7, I1–I4 | unchanged — re-verified or surface-diff-absent as itemized in the inline Wave-3 bullets |

### 13.4 Executed-probe inventory (all [E-ref], this wave)

1. The M4 prescribed-grid walk transcribed from the P299 source and executed standalone (today pinned 2026-12-25): five cases, all assertions pass (§13.3). One of this register's own expected-count literals was arithmetic-sloppy (Feb..Nov = 10, not 11) — corrected in-step; the code was right.
2. `make schema-parity` executed end-to-end: **PARITY across all 11 normalized dimensions, exit 0** — the auth_-scoped gate, first-hand.
3. Census: the runner's filtered form → 48/158 BOTH DBs; the recipe's unfiltered form → 48/158 (dev) / **50/158 (test)** — the P299 auth-residue measured live (`core.auth_group`, `core.auth_group_permissions` present in `test_ledgersg_dev`).
4. Tree-wide credential sweeps at HEAD: full-JWT long-token → 0; the redaction placeholder present ×9 across the three redacted files; the fourth file's 2 fragments measured 26 chars (header prefix only — lengths read, values never).
5. Targeted vitest (banking, the P299-re-aimed spy pins): green, **0 warnings**.
6. `base.py`'s `check_schema_rung_ledger` diff read (the numeric-tuple max, the malformed-row skip, the empty-ledger posture) + the runner diff (the fallback still exported, now `:67`) + `ci.yml` (unchanged in the range).
7. GitHub API `branches/main` → `protected: False` at `1dc5f15c`; live posture re-probed (API health dev-shaped; admin 404; no API HSTS).
8. Scratch-leak check: zero.

### 13.5 Environment note

The audit sandbox carries a stdlib-only Python venv (`apps/backend/.venv` — Python 3.14.7, pytest 9.2.0, **no Django**), sufficient for the parity gate but not the Django suite; CON-I2's independent-execution bar stands (its Wave-3 bullet). PostgreSQL 17.12 at `127.0.0.1:5432` throughout; the census re-verified after every probe; zero scratch leaks.

---

---

## 14. Wave-4 re-validation evidence log (2026-12-25, post-P301 + P302)

### 14.1 The delta

`1dc5f15c..42c5931e` = four commits: **`b15eeebd` — P301** (the mirror-round's drift row closed via the p178 gate + the E111 parse-guard's isascii alignment + the archive tier's second residue redacted) + **`eb7d3617` — P302** (the leading-zero clause + **this register's wave-3 feedback rows 20–22 actioned**) + two session logs. File-level: `base.py` (the E111 guard's completion), the procedure doc (the census scoping), two more archive docs (the redaction), `next.config.ts` (the tunnel-hang find, §14.5), the runner (counts only), `test_missing_periods_quarterly_p298.py` (comment-only re-aims), the owner's mirror-round summary doc. **No schema rung (v1.2.101 holds), no `return_service.py` change (the M4 fix stands — verified at `:922`), no `ci.yml`, no lockfile change.** The wave-3 register itself was committed by the owner verbatim (+86/−11 — this register's own edits, no owner annotations).

### 14.2 The loop closure, round two (rows 20–22: all actioned, all verified)

Every actionable row this register's wave-3 corrections register raised was executed and is verified at source: row 20 → P301/Wave B redacted the remaining 5 placeholder-class fragments with the honest marker distinction ("never live credentials — no revocation owed, unlike the P300 full-token marker"), its fresh-eyes pass citing the row by name; row 21 → P302 adopted the durable pattern verbatim for its own QA sweep; row 22 → P302/Wave C gave the procedure doc's census sites the `auth_`-excluding form with the P299-residue rationale inline (this register's live 50-vs-48 measurement quoted in the change). The corrections register now operates as a bidirectional protocol: register row → owner wave → register verification (§8 rows 23–25).

### 14.3 Verdicts this wave

| Finding | Wave-4 verdict |
|---|---|
| CON-C3 | PARTIALLY RESOLVED — the ARCHIVE TIER fully closed (all five files redacted across P300/P301; `docs/archive/` → zero eyJ); the residual is purely the owner-side revocation/history family (the P300 full-token lineages) |
| CON-H5 | RESOLVED — the row-22 refinement actioned and verified at source; the recipe's verification step is residue-safe |
| CON-M2 | LARGELY RESOLVED — the guard completed clause-for-clause with the stamper's `_is_canonical_triplet` doctrine (name corrected Wave-5, §8 row 27; the unicode-crash, the numeric-equal false-silent, and the leading-zero false-silent classes all closed; +3 pins, RED-first observed by the project); the FROM-version pre-check residual stands — and the family COMPLETED on both surfaces at P304 (the file-side guard + the `ledgersg.E111` warning arm, +2 pins) |
| CON-C1, H1, H4, M1, M6, M7, L1, L3, L5, L6, L7, I1–I4 | unchanged — re-verified or surface-diff-absent (the inline Wave-4 bullets) |

### 14.4 Executed-probe inventory (all [E-ref], this wave)

1. Tree-wide eyJ sweep (the durable broad pattern) → `docs/archive/` **zero**; the only tree hits are the pattern-mention strings inside the corpus/plan documents (2).
2. The procedure doc's census sites read at source — the `auth_`-excluding form present with the residue rationale (row 22 verified; the §20 restore-verification site included).
3. The `base.py` E111 guard diff read — the canonical-doctrine alignment verified clause-for-clause (isascii, isdigit, the leading-zero clause).
4. Census: the filtered form → 48/158 BOTH DBs; zero scratch leaks.
5. GitHub API `branches/main` → `protected: False` at `42c5931e`.
6. The M4 function verified intact (`return_service.py:922` — the offset anchor); the sanity-check diff scanned — zero credential-adjacent lines.
7. The wave-3 register's committed diff read — this register's own edits, verbatim, no owner annotations.
8. The anchor-verification guard itself caught a defect in this register: the wave-3 script had mislabeled the CON-I3 bullet "Wave-2" (the wave-2 bullet count read 17) — its 0-match refusal protected the file, and the label was corrected in-step (§8 row 26).

### 14.5 The wave's own operational find (recorded, not register-actionable)

The owner's tunnel round surfaced a silent-hang hazard in `next.config.ts`: a Cloudflare-tunnel hostname not in `allowedDevOrigins` made the dev server block the HMR handshake — the app never hydrated (the server-rendered spinner sat forever, zero API calls, no console errors — "easy to misread as a backend problem"). Fixed by allowlisting the hostname. Recorded as an informational operational note: the dev-posture family's ignored-by-design disposition does not extend to this class — this was a real availability bug in the dev workflow, and it is closed.

---

---

## 15. Wave-5 re-validation evidence log (2026-12-25, post-P303 + P304)

### 15.1 The delta

`42c5931e..ad1d6625` = four commits: **`c408efb4` — P303** (a doc-side counts-HOLD wave: F4 restored the doctrine's TRUE name `_is_canonical_triplet` across the living surfaces — the `_tuple` form the P301/P302 prose propagated into 10+ surfaces, clause content accurate everywhere; Wave B completed the census class — DEPLOYMENT §4b's stale expects re-derived 46→48 and 48→73 live, the §4b/§12 + TROUBLESHOOT_HF_SPACE sites adopting the `auth_`-excluding form) + **`eafca915` — P304** (Wave A joined the FILE-side header read to the canonical doctrine with the new `ledgersg.E111` malformed-header warning arm; backend 5140 → 5142, badge 6620 → 6622; the p234 corpus pin's verb-form alternation) + two session logs. File-level: `base.py` (the file-side guard), the new pin file, the census-class docs, count cells across the corpus surfaces. **No schema rung (v1.2.101 holds), no `return_service.py`, no `ci.yml`, no lockfile.** The owner ALSO: committed this register's wave-4 edits verbatim (+62/−11), committed a session-summary file (`..._consolidated_report_summary.md` — the third register-derived artifact after `..._consolidated_report_update.md`), and appended this register's wave-4 chat summary to the file tail (the owner's addendum habit — era-locked, left untouched).

### 15.2 The register's first PRE-COMMIT catch (the staged archive log)

The working tree carried a STAGED, uncommitted `docs/archive/z_sandbox_last_rebuild_log.md` (287 lines; `git diff --cached` — absent from origin/main at wave time): the z-mirror rebuild round's terminal log pasted into the archive — the exact ingestion pattern that created the original C3 population, this time caught one commit BEFORE history. [E-ref] findings (values not reproduced): zero eyJ (no JWT class); 12 command-echo lines carrying literal `Z_SANDBOX_SECRET_KEY=` / `Z_SANDBOX_REDIS_PASSWORD=` / `Z_SANDBOX_APP_PASSWORD=` exports; equality classification against origin/main — the SECRET_KEY value EQUALS the already-published C1 fallback default (26 existing repo locations), the REDIS value matches a repo-documented dev default (20 existing locations, including committed logs). **No new credential value would land; the exposure is pattern-growth (2 new locations for published defaults) and the C1 family's location list.** Disposition registered: redact per the P301 marker pattern, or accept knowingly — owner-side, BEFORE the next commit. This is the loop protocol's third mode: register → owner-wave → register-verification (rounds 1–2), and now register → owner-PRE-commit (the catch runs ahead of history).

### 15.3 The name doctrine reaches the register

P303/F4's finding — the family's canonical function is `_is_canonical_triplet`, never the `_tuple` form the P301/P302 prose propagated — applies to this register itself: the wave-3/§14 prose carried the wrong name at 3 sites. Corrected in-step at the 2 formal sites with the bracketed note; the owner-appended chat block keeps the old name as era-locked addenda (§8 row 27). The register auditing its own prose continues (rows 26 → 27).

### 15.4 Verdicts this wave

| Finding | Wave-5 verdict |
|---|---|
| CON-C3 | PARTIALLY RESOLVED — archive tier closed (zero eyJ at HEAD re-verified with the range's adds); NEW: the pre-commit catch (a staged log repeating published defaults, no new value) — disposition owner-side before the next commit |
| CON-M2 | LARGELY RESOLVED — the E111 family COMPLETED on both surfaces (the P304 file-side guard + the `ledgersg.E111` warning arm, +2 pins RED-first); the FROM-version pre-check residual stands (re-registered by P304 itself) |
| CON-H5 | RESOLVED — the census class closed repo-wide (P303 Wave B: DEPLOYMENT + HF_SPACE scoped; the stale 46→48 / 48→73 expects re-derived live; verified at source this wave) |
| CON-M8 | PARTIALLY CLOSED — [E-ref] `make schema-parity` re-executed green (PARITY ×11, exit 0; post-drill census 48/158 both DBs, zero leaks); the CI lane open |
| CON-C1 | OPEN — the fallback holds at `:73`; the staged log would add the published default's 27th location if committed as-is |
| CON-H1, H4, M1, M3, M4, M5, M6, M7, L1, L3, L5, L6, L7, I1–I4 | unchanged — re-verified or surface-diff-absent (the inline Wave-5 bullets) |

### 15.5 Executed-probe inventory (all [E-ref], this wave)

1. The staged-file sweep (durable pattern + secret-keyword classes + equality classification, count-only) — zero eyJ; 12 export lines; both values already-published defaults.
2. The archive tree sweep at HEAD — zero eyJ (the claim holds with the range's adds).
3. The `base.py` P304 diff read — the file-side guard clause-for-clause canonical + the `ledgersg.E111` warning arm verified; the pin file read (t6/t7, the mocked read_text, both malformed shapes).
4. The name check — `_is_canonical_triplet` at the stamper (:93) and the base.py comment (:900); this register's 3 `_tuple` sites located (2 formal corrected).
5. The census-class docs read — DEPLOYMENT :1024/:1032 (the residue rationale + the query), HF_SPACE :668–671, the money-column 73 expect (:1042).
6. The p234 verb-form alternation read (:111 — "accepts BOTH forms").
7. `make schema-parity` executed: PARITY ×11, exit 0; post-drill census 48/158 BOTH DBs; zero scratch leaks.
8. Census (both DBs, filtered) + scratch-leak check — 48/158, zero.
9. GitHub API `branches/main` → `protected: False` at `ad1d6625`.
10. The M4 range check — `return_service.py` absent from the diff; the live posture re-probe — health 200 dev-shaped (`breach_corpus` absent, no `build_sha`), API HSTS absent, web HSTS present, admin 308 (was 404).
11. The wave plans' register-citation check — FIN-01 + OPS-01 in BOTH plans' standing-rows lists; the P304 plan cites the corrections register.

### 15.6 The loop's third round

The bidirectional protocol now has three observed modes: (1) register → owner-wave → verification (rows 13–18 → P299/P300; rows 20–22 → P301/P302); (2) the register's verdicts surviving supersession (M4, row 19); (3) the PRE-COMMIT catch (§15.2) and the taxonomy adoption (the plans' standing-rows lists carry FIN-01/OPS-01 verbatim; the P304 plan cites the corrections register). The register's own defect register grows honestly (rows 26 → 27 — a mislabeled bullet, then a propagated name) — each caught by a guard or a cross-check, each corrected in-step with the trail recorded.

---

*Consolidated from validated findings in `docs/Independent_Code_Review_Audit_Report_2026-12-23_{2,3,4,5,6}.md`, this session's four validation-refresh passes (2026-12-24), and the six re-validation waves against the P298–P304 remediation waves (all 2026-12-25). No secret, token, cookie, key, or password value is reproduced. Mode C throughout — zero source, schema, credential, deployment, or live-service changes (the audit's only database writes were its own scratch drills, created and dropped, with the dev DB census re-verified at 48/158 after each).*

---

Delivered: docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md (429 lines)
Part 1 — The consolidation plan (meticulous, per the request)
- Inputs & provenance: the five validated reports (_2–_6), their raw finding counts (≈85 rows total), and each one's validation status in this session's four refresh passes.
- Scope boundaries: R1 enters only via _3's dedup registry; the 2026-12-21 corpus only as resolution rows; report _7 explicitly out of scope (created after my review passes — flagged as an unreviewed same-conclusion corroborator).
- Merge algorithm: six rules — root-cause identity, severity-max-with-dissent, supersession-with-evidence, split-residual, closed-as-not-a-defect, provenance dominance.
- Evidence tiers: [E-ref] (executed by my refresh) → [E-orig] (executed by the original report) → [V-src] (source-verified) → [Carried].
- QA gates: every source ID accounted for exactly once; every finding carries an execution or a bounded carry; every dissent/supersession documented; no secrets.
Part 2 — The consolidated register (executed)
- 23 open findings + 4 informational after dedup: 3 Critical (JWT key effective on the mirror; committed Docker PAT; committed session credential), 5 High (dev posture aggregate; InvoiceNow 4-leg statutory gap; npm advisories; the corpus-integrity incident; the restore runbook — adjudicated High with _4's Medium dissent recorded), 8 Medium (settlement, rung tooling, coverage pagination, the quarterly bug — with my sharpened dropped-months aggravation, factor-less filing, governance, breach corpora, parity-as-process-gap), 7 Low, 4 Informational (one recorded closed).
- Each finding carries all source IDs across the corpus (the disposition matrix accounts for every one of the ~85 raw rows), corrected anchors, and provenance-tagged evidence (24 [E-ref], 36 [E-orig], 21 [V-src]).
- Closure register: ~20 resolved families with their verification provenance.
- Corrections register (12 rows): everything the validation session changed — including the three withdrawn _3 verdicts, the _4 denylist per-candidate correction, the cross-report RC dispute resolution, and my own development.py:22→:25 anchor error.
- The structural finding, stated plainly: the deployment and key-custody family has been open across six consecutive audit rounds while engineering defects closed around it — it needs an owner and a dated action, not another audit.
Verdict: NO-GO stands. Mode C throughout — no source, schema, credential, or live-service change; zero secret literals in the deliverable.

---

Objective
- Validate, against the LedgerSG codebase, the findings in the independent audit reports docs/Independent_Code_Review_Audit_Report_2026-12-23_{2,3,4,5,6}.md, update each report with validated/corrected findings, then consolidate all validated findings into a single new document.
Requirements
- Mode C discipline: no source/schema/credential/deployment changes; no demo credentials used in refresh passes; no secret values reproduced (presence + file:line only).
- Use the exact target filename the user specified: docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md.
- Scratch databases created for drills must be dropped; dev DB (ledgersg_dev) re-verified at census 48/158 after each pass.
Decisions
- Validating against working tree ≡ pinned SHA 2a09a999: all commits after it touch only audit docs (re-verified per pass).
- Environment upgrades enabled execution: live PostgreSQL 17.12 at 127.0.0.1:5432 (documented dev password works; ledgersg role is superuser), Node 24/npm 12, reachable live mirror (ledgersg-api.jesspete.shop), reachable GitHub API. No Docker daemon, no Django stack anywhere.
- Severity adjudications: restore runbook (pg_dumpall) = High (executed mixed-state oracle; _4 held Medium — dissent recorded); branch protection = Medium (_5 said High); breach corpora = Medium; upgrade parity re-scoped to process gap (parity itself executed green); statutory-monitor claim superseded (monitor exists per ADR-P182).
- Own error found and fixed: _3 originally cited DEBUG = True at development.py:22; correct is :25 (fixed in _3).
- Report _7 exists (642 lines, NO-GO, corroborates conclusions) but is out of scope — never reviewed by this session; noted as unreviewed in the consolidation.
Work State
Completed
- Validated + updated all five reports: _2 (312 lines), _3 (1494), _4 (503), _5 (255), _6 (421) — each with inline [Refresh] annotations and a corrections register; all committed upstream as "update independent audit reports" commits (HEAD now c45a818d).
- Key executed evidence: 12-rung v1.2.89→v1.2.101 upgrade harness (catalogs byte-identical, 11 dimensions, all rungs exit 0); pg_dumpall restore drill (0 DROP statements, mixed state proven); live census 48/158 both DBs; npm audit (2 high: es-toolkit 1.44.0/CVE-2026-144776, parse5 8.0.0/CVE-2026-133245); per-candidate key-gate matrix (runner default + envelope keys pass gates; dev/test django-insecure- keys rejected); R3-M01 quarterly-bug standalone replication (plus dropped-months aggravation); L-02 warnings reproduced live (5× Radix + key-prop); rpId:"localhost" observed; protected: false verified.
- Corrections: _3 H5 re-opened (runbook §20 exists at :651/:694), _3 M1 re-opened (_journal_cash_magnitude exists at gst/services/return_service.py:5052-5074), _3 M4 superseded, _4 C-02 per-candidate denylist correction, credential literals redacted from report texts.
- Created consolidation document docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md (429 lines): Part 1 plan (inputs, dedup rules, severity rubric, evidence tiers [E-ref]/[E-orig]/[V-src]/[Carried], QA gates) + Part 2 register (23 open + 4 informational; CON-C1..C3, H1..H5, M1..M8, L1..L7, I1..I4; closure register ~20 families; full disposition matrix; 12-row corrections register; merged roadmap). Verdict NO-GO. All QA gates pass (0 secret literals, all ~85 source rows accounted for).
- Untracked file created: docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md (git status ??).
Active
- (none)
Blocked
- Backend dynamic gates (pytest/mypy/ruff/rls_smoke/Playwright) never executed — no Django ≥3.12 stack in any pass (CON-I2 remains open).
Next Move
1. (none — the consolidation task is complete; await user direction, e.g. whether to review report _7 or commit the new consolidation file)
Relevant Files
- docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md: the new consolidated register (untracked; deliverable).
- docs/Independent_Code_Review_Audit_Report_2026-12-23_2.md: anchor report R2, refresh-updated.
- docs/Independent_Code_Review_Audit_Report_2026-12-23_3.md: R1+R2 dedup audit, refresh-updated (H5/M1 re-opened).
- docs/Independent_Code_Review_Audit_Report_2026-12-23_4.md: criticals + corpus-integrity finding, refresh-updated.
- docs/Independent_Code_Review_Audit_Report_2026-12-23_5.md: schema/MFA/GST audit, refresh-updated.
- docs/Independent_Code_Review_Audit_Report_2026-12-23_6.md: R3 audit + new R3-M01 bug, refresh-updated.
- docs/Independent_Code_Review_Audit_Report_2026-12-23_7.md: unreviewed later report (out of scope; potential next review target).
- apps/backend/apps/gst/services/return_service.py: location of validated defects (_journal_cash_magnitude :5052, get_missing_filing_periods :5163).
- apps/backend/apps/peppol/services/coverage_service.py: InvoiceNow findings anchors (ME :250, SR branch :314, OVR arm :339, period_basis :409/:684).
- apps/backend/database_schema.sql: schema v1.2.101 source of truth (census 48/158 verified live).
- docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md: restore-runbook finding (§20 at :651; PAT at :711/:713).
Important Context
- Credentials: PG at 127.0.0.1:5432, user ledgersg, password ledgersg_secret_to_change (documented in repo quick-start); DBs ledgersg_dev/test_ledgersg_dev (census 48/158); scratch DBs used during drills (audit_parity_*, audit_h5_drill) were created and dropped.
- Repo state: HEAD c45a818d; all five report updates committed; only the new consolidation file is untracked (??).
- Published secrets present in repo (never reproduce in output): Docker Hub PAT at procedure doc :711/:713; JWT literal in docs/z_sandbox_auto-logout_fix.md; dev keys in development.py:30-37 / testing.py:30-37; demo password at docs/z_sandbox_sanity_check.py:59.
- Web-search/fetch is unavailable (websearch 402; IRAS pages 404 on re-fetch) — IRAS regulatory claims are carried from report _5/_4's recorded 2026-12-24 fetches.

---

Wave-3 validation complete — all QA gates pass. Here's the summary.
The delta
Five commits since my wave-2 register: P299 (08318bab — the P298 changeset self-audit's validated set) + P300 (9ed48159 — the E111 repair + my register's archive redaction actioned) + three session logs. No schema rung (v1.2.101 holds), no ci.yml, no peppol/, no mfa_service — the held/ignored rows read unchanged, again.
The headline: my own register's verdict was superseded — and re-verified
CON-M4 — my wave-2 "RESOLVED" verdict had validated the P298 fix's shape, but P299's self-audit proved that shape was itself defective: Organisation.gst_prescribed_offset_months (P111) is the carried IRAS-assigned offset, and the P298 registration-month anchor walked a grid the create path never generates (a NULL-offset Feb registrant's disclosure could never intersect its real returns' starts). P299 re-landed the fix on the prescribed-grid contract. I re-verified at source and by standalone replication (five cases, all passing): calendar quarters for Jan registrants, Feb/Mar never named for NULL-offset Feb registrants, offset=1 → Feb→Apr first, both monthly anchors. The supersession trail is recorded in full (§8 row 19), including my register's own wrong sentence — corrected in place, not silently.
The loop closure (first bidirectional round)
The owner committed my wave-2 summary as consolidated_report_update.md; P300 executed its one actionable expansion (the archive JWT redaction — placeholder ×9 verified at HEAD, full-token sweep → 0); my wave-3 verified the execution and caught two corrections flowing back: P300's "ZERO eyJ residue" claim is literally inaccurate (2 non-credential 26-char header-prefix fragments remain in a fourth archive file), and my own wave-2 sweep pattern (eyJhbGciOi-only) structurally missed the eyJ0eXAi class — the durable pattern is eyJ[A-Za-z0-9_.-]{20,} (§8 rows 20–21).
Other verified movements
- M8: the parity gate hardened (contract pins, infra exit, PGUSER gate, loud drop, auth_-scoping) — and I executed it myself: make schema-parity → PARITY ×11, exit 0, first-hand. Measured the P299 auth-residue live: test_ledgersg_dev reads 50/158 unfiltered vs 48/158 filtered — which yields a new H5 refinement (the restore recipe's step-3 census is auth_-sensitive; §8 row 22).
- M2: the family's boot-check facet resolved by P300 (the E111 lexical-max false-fire + its masking-pin tautology — verified in the base.py diff).
- L2: holds — the P299 comment-immune spy pin re-run green, 0 warnings. C1/M1/H4/M6/M7/H1: re-verified unchanged/open.
- I2: narrowed — the parity gate is now independently executed by the register; the Django suite remains unexecutable here (verified: stdlib-only venv, no Django module, no .env).
Report state
docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md — 559 → 617 lines (+69/−11), 20 wave-3 edits + the I2 bullet: new §13 evidence log (delta, loop-closure, verdicts, 8-probe inventory, environment note), corrections register extended to 22 rows, §11 updated (the deployment/key-custody family now open across eight consecutive rounds). QA: 0 secret literals, 27 finding entries, 17 wave-2 + 13 wave-3 bullets, 14 OPEN exactly. Dev DB: census 48/158 both DBs, zero scratch leaks. 

---

Wave-4 complete — all QA gates pass. Summary:
The loop-closure protocol's second completed round
My wave-3 corrections rows 20, 21, and 22 were all actioned by P301/P302 and all verified at source this wave — the register → owner-wave → register-verification cycle now has two completed rounds:
- Row 20 → closed (P301/Wave B): the remaining 5 placeholder-class eyJ fragments (README_v2 ×3, AUTHENTICATION_FLOW ×2) redacted with the honest marker distinction ("never live credentials — no revocation owed"); the fresh-eyes pass cited my row by name. docs/archive/ → zero eyJ, verified tree-wide — the ARCHIVE TIER of CON-C3 is fully closed; only the owner-side revocation/history family remains.
- Row 21 → adopted (P302): my durable sweep pattern eyJ[A-Za-z0-9_.-]{20,} is now the project's own QA-sweep pattern.
- Row 22 → actioned (P302/Wave C): the procedure doc's census sites (§6 ×2, the §20 restore verification, two more) carry the auth_-excluding form with the P299-residue rationale — the recipe's verification step is now residue-safe on pytest-touched volumes.
Other verified movements
- M2: the E111 guard is now clause-for-clause aligned with the stamper's _is_canonical_tuple doctrine (isascii + isdigit + the leading-zero clause — the unicode-crash, Arabic-Indic false-silent, and '1.2.0101'→101 false-silent classes all closed; +3 pins, RED-first observed by the project). Verified in the base.py diff.
- M6: protected: False (ninth round) — with a positive control worth recording: the in-repo p178 gate caught the owner-round's expect-line drift RED and P301 closed it; the corpus gates work even without branch protection.
- M4: holds — no product-code change in the range (the offset anchor verified at :922; comment-only re-aims).
- H4: unchanged (_3's dev key still propagated — now the corpus's last literal). C1: the fallback still exported (now :73).
- New operational find (recorded, informational): the next.config.ts tunnel-hang fix — a tunnel hostname outside allowedDevOrigins blocked HMR and the app silently never hydrated ("easy to misread as a backend problem"). Closed by the owner.
The register auditing itself
The wave-4 anchor-verification guard caught a defect in my own wave-3 script — the CON-I3 bullet was mislabeled "Wave-2" (inflating that count to 17). The guard's 0-match refusal protected the file; the label is corrected and logged as §8 row 26. Wave bullet counts now read honestly: 16 / 14 / 8.
State
docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md — 616 → 685 lines (+62/−11): new §14 evidence log, corrections register at 26 rows, §11 updated (the custody family: nine consecutive rounds). QA: 0 secret literals, 27 entries, 14 OPEN exactly, census 48/158 both DBs, zero scratch leaks. 

---

Wave-5 validation complete — all QA gates pass. Here's the summary.
The headline: the register's first PRE-COMMIT catch
Your working tree has a staged, uncommitted docs/archive/z_sandbox_last_rebuild_log.md (287 lines, absent from origin/main) — the z-mirror rebuild round's terminal log pasted into the archive, the exact ingestion pattern that created the original CON-C3 population. I swept it before it hits history:
- Zero eyJ — no JWT class.
- But 12 command-echo lines carry literal Z_SANDBOX_SECRET_KEY= / Z_SANDBOX_REDIS_PASSWORD= / Z_SANDBOX_APP_PASSWORD= exports (values not reproduced anywhere in the register).
- Equality classification (count-only): the SECRET_KEY value equals the already-published C1 fallback default (26 existing repo locations); the REDIS value is a repo-documented dev default (20 existing locations, including committed logs).
- No new credential would land — but committing as-is grows the C1 family to a 27th location. Disposition is yours before the next commit: redact per the P301 marker pattern, or accept knowingly. (I left the staging untouched — Mode C.)
P303's name doctrine reached my own register
P303/F4 established the function is _is_canonical_triplet, not the _tuple form P301/P302 prose propagated — and my register was a propagated surface their sweep didn't reach. Corrected in-step at both formal sites (the M2 bullet + the §14.3 row), logged as §8 row 27; your appended chat-summary block keeps the old name as era-locked addenda. The register's self-audit trail: rows 26 → 27.
Verified movements
- M2 — the E111 family COMPLETED on both surfaces: P304 joined the file-side header read to the canonical doctrine (isascii + isdigit + leading-zero); malformed headers ('1.2.0101', Arabic-Indic) now answer the new ledgersg.E111 malformed-header warning arm instead of parsing numeric-equal and equating the ledger. +2 pins (t6/t7, RED-first). Verified in the base.py diff + pin file. The FROM-version residual stands (re-registered by P304 itself).
- H5 — the census class closed repo-wide: P303 scoped the last sites (DEPLOYMENT §4b/§12, TROUBLESHOOT_HF_SPACE) and re-derived the stale expects 46→48 / 48→73 live. Verified at source.
- M8: make schema-parity re-executed by this register: PARITY ×11, exit 0 — second consecutive wave; post-drill census 48/158 both DBs, zero leaks.
- M6: protected: False — tenth consecutive round.
- M4: holds (return_service.py untouched in the range). H4: the _3 dev-key MATCH holds. I2: still no Django module. H1: re-probed — dev-shaped health, API HSTS absent, web HSTS present, admin 308 (was 404).
- Loop evidence: both wave plans' standing-rows lists now carry my register's roadmap IDs (FIN-01, OPS-01) verbatim, and the P304 plan cites the corrections register. The owner also committed my wave-4 report verbatim (+62/−11), a session-summary file, and appended my wave-4 chat summary to the file tail (left untouched).
State
docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md — 704 → 763 lines (+70/−11): new §15 evidence log, corrections register at 27 rows, §11 updated (the custody family: ten consecutive rounds). QA: 0 secret literals, 27 finding entries, 14 OPEN exactly, wave bullets 16/14/8/10. One action for you before committing anything: decide the staged archive log's disposition (redact vs accept) — it's flagged in §15.2. The report itself is ready to commit.

