# Session 192 — the P86 sprint log

**The brief:** the standard six-phase prompt (the corpus now includes
session_191 — the P85 transcript the user committed at `c54bbb86`).

**The environment:** the SURVIVED host, third consecutive session — the
repo, PG 17 with its data, Redis, the venv, node_modules +
chromium-1208 all intact; the stack up (backend 200 · web 307). The full
P85 baseline reproduced BEFORE any change, no live defect this time:
pytest **1333/1333** · vitest 795/795 · tsc/eslint 0 · mypy 630/823 ·
mobile-nav 17/17 + translate PASS first-run · the p83 probe 9/9 · the
status block rendering.

**The audit (audit report 2's F-11/12/13, re-verified live):** F-11
audited first and found **already fixed** — the README Quick Start now
sequences role/DB creation before the schema load (the fix landed in an
earlier sprint; this session records the verification). F-12 **live**:
`is_bcrs_deposit` fully supported API-side (the model, the serializers,
the GST engine's statutory exemption, the F5 exclusion, the quote
conversion, the Peppol mapping) and the form's plumbing reaches the row
(the schema default + `calculateLineGST` + the memo deps) — but ZERO UI
affordance: no toggle anywhere, the flag only reachable by API clients.
F-13 **live**: docker/'s 13 numbered HuggingFace dockerfile variants
(grep-zero-references verified), 120 per-session capture script files,
639 screenshots.

**The execution (TDD RED-first):** (1) the 4-test vitest batch RED (no
checkbox) → the per-line BCRS toggle in `invoice-line-row.tsx` (an
accessible real checkbox + label + the GST-exempt hint in the tax-code
column; checking it drives the engine's EXISTING exemption — the live
preview drops the tax slice, 109.00 → 100.00 at SR 9%, reversible; zero
engine/form changes — the plumbing was already wired) → 8/8 GREEN; (2)
the 3-spec e2e file against the live stack (the accessible render, the
statutory exemption round-trip incl. the reversible uncheck, the
keyboard-operable Space toggle) — the first run failed on MY navigation
helper (the wrong link scoping — the invoices.spec.ts doctrine: the New
Invoice link is scoped to the main region because the shell header also
carries one since P7/F-17), fixed to the working helper → 3/3 GREEN,
and the full e2e:full **56/56**; (3) the docker/ prune (13
zero-referenced variants deleted; the real 5 kept); (4) the
capture-script consolidation (112 per-session scripts pruned, the
188/190 pairs kept as templates, the canonical arg-driven pair written —
three iterations to strip the template's header constants into the
arg-derived preamble: the chromium require, BASE, OUT), then **proven
live by this sprint's own captures** — 8/8, DOM-truth asserted,
pixel-verified, the md5s byte-identical to the 190 set (the surfaces
unchanged).

**The gate (post-change, every number executed):** pytest **1333 ×2**
(no backend byte — the inertness proof) · vitest **799/799** (795 + 4)
· tsc 0 · eslint 0 · mypy 630/823 · e2e:full **56/56** (15 always +
41 backend-gated) · mobile-nav 17/17 + translate — the TWENTY-THIRD
consecutive sprint, NO TailwindCSS v4 bug · the corpus-truth gate 4/4
(the manifest + the six surfaces moved together: 1333 · 799 · 56 = 15+41
· badge 2188 — the gate itself caught the PAD row I missed, exactly its
job) · the probes PASS · 8 screenshots (640-647) pixel-verified via the
canonical script · the `.env.example` sweep holds (eighteenth
consecutive).

**The docs batch:** the four governing headers (CLAUDE 2.84.0 / SKILL
2.68.0 / PAD 3.73.0 / AGENTS P86 status block), the API guide 3.20.0 +
the P86 addendum (no API-surface change — the guide's own `-bcrs` CLI
flag unchanged, the form now sends what API clients always could),
DEPLOYMENT's §16 P86 revision (incl. the canonical capture convention
for fresh operators), both posters (the qw4 BCRS line flipped from
"the backend already supports it" to **SHIPPED P86**), the
sandbox-setup runbook skill (the §9b canonical-capture doctrine + the
troubleshooting row + the frontmatter read_when), `.env.example`'s P86
entry, worklog + this session log + the P86 report.
