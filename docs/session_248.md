# Session 248 — P112: the typed-handler narrowing batch

**The task:** the standing template — refresh (pulled `983b323e`: P111
complete + the session-247 log), review the core docs + the session
logs + the P111 plan + the worklog, confirm the stack (the workspace
survived WITH its processes — only the web server needed one restart),
reproduce the baselines, audit with the repo skills, the mobile-nav
check, validate the two audit reports' open register, create +
validate + execute the remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The register (R2-M-01, re-validated):** the audits' largest open
hygiene item. The prod assert + print were already fixed (P95/P107);
the live residue: **44 unannotated broad excepts** + one REAL defect
inside them — the auth refresh path interpolated SimpleJWT's own
error text into the API response body.

**The sprint (P112, TDD RED-first, 9 backend tests):** A — the auth
error-text leak fixed (TokenError-typed seams, FIXED client messages,
the blacklisted case distinguished by its reason); B — the 44 sites
treated per the failure domain (typed where knowable: TokenError,
lxml's XMLSyntaxError/XMLSchemaParseError/XSLTApplyError,
UnicodeDecodeError, DoesNotExist; annotated `noqa: BLE001` with the
WHY where genuinely never-fail-the-caller; the f-string log
interpolation → the %s discipline); C — the standing tree-wide gate
(zero unannotated + the 44-freeze, shrink-only).

**The honest recount:** (1) the test DB was found WIPED mid-session
(`test_ledgersg_dev` with zero domain schemas + a malformed
django_content_type — the sandbox skill documents the exact signature
at its §-table); recovered per the documented remedy (DROP CASCADE +
the schema reload, 35/117 verified) and the suites re-ran green. (2)
The blacklisted-token flow surfaced a nuance: SimpleJWT's constructor
itself raises TokenError for blacklisted tokens (check_blacklist
fires inside verify), so the typed handler distinguishes the
blacklist reason to keep the platform's explicit "revoked" message.
(3) The freeze count was set at the honest post-sweep tally (44), not
my planned 11 — the sweep annotated more never-fail seams than the
plan estimated, and the gate freezes shrink-only.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1904 ×2** (45.79s / 88.39s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full | **81/81** (5.1m, zero flakes) |
| Mobile-nav probe | **17/17 — the 52nd consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus / Docker static / schema drift | 4/4 · 57/57 · green |
| DB schema | v1.2.19 unchanged (NO schema change this sprint); 35 objects / 117 policies |
| tsc / eslint / ruff / mypy / env sweep | 0 / 0 errors (1 pre-existing warning) / 0 / 682≤ratchet / zero drift |
| Screenshots | **1088-1095 pixel-verified** |

**The docs batch:** the P112 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P112.md`); the manifest + the six
surfaces (1904 / badge 2905); the README/AGENTS/CLAUDE heads + the
README row (v0.7.7); the DEPLOYMENT revision preamble; the API guide
3.46.0 + the P112 addendum; both posters; the sandbox skill's §8
numbers; the .env.example P112 re-verification entry; the worklog
entry above.

**The forward register (P113 candidates):** the live Docker
build-and-boot proof · the PINT-SG official artefact vendoring + the
live AP round-trip (R1-M-06) · MFA (R2-M-03) · the repo-wide query
budget (R2-L-02) · L-06 hermetic posture · the PAD/doc-corpus archival
refactor · the P109 apportionment residuals · the F7
annual-consolidation mode · the F8 straddling-supplies computation.
