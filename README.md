# LedgerSG — Enterprise Accounting Platform for Singapore SMBs

[![Tests](https://img.shields.io/badge/tests-3147%20passing%20(backend%202134%20%C2%B7%20web%20932%20%C2%B7%20e2e%2081)-success)]()
[![Security](https://img.shields.io/badge/security-audit%20findings%20closed-brightgreen)]()
[![IRAS](https://img.shields.io/badge/IRAS-2026%20Compliant-red)]()
[![WCAG](https://img.shields.io/badge/WCAG-AA-success)]()
[![Django](https://img.shields.io/badge/Django-6.0.10-092E20)]()
[![Next.js](https://img.shields.io/badge/Next.js-16.4.6-000000)]()
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-336791)]()
[![License](https://img.shields.io/badge/license-AGPL--3.0-blue)]()

**Production-Grade Double-Entry Accounting for Singapore SMBs**

SQL-First • Service-Oriented • RLS-Enforced • Illuminated Carbon UI • IRAS Compliant

> *Unlike traditional accounting software designed for human clicks, LedgerSG is designed for **AI agent automation** - making it the first accounting platform built for the AI-first era.*

---

## 📋 Table of Contents

- [🎯 Project Overview](#-project-overview)
- [✨ Key Features](#-key-features)
- [📊 Current Status](#-current-status)
- [🧪 Test Suites & Execution](#-test-suites--execution)
- [🏗 System Architecture](#-system-architecture)
- [📁 Project Structure](#-project-structure)
- [💻 Technology Stack](#-technology-stack)
- [🚀 Quick Start](#-quick-start)
- [⚙️ Configuration](#️-configuration)
- [🔐 Security Posture](#-security-posture)
- [📜 Compliance](#-compliance)
- [🐳 Deployment](#-deployment)
- [🔧 Troubleshooting](#-troubleshooting)
- [🤝 Contributing](#-contributing)
- [📚 Documentation](#-documentation)
- [📈 Roadmap](#-roadmap)
- [📄 License](#-license)

---

## 🎯 Project Overview

**LedgerSG** is a high-integrity, double-entry accounting platform purpose-built for Singapore small and medium businesses (SMBs). It transforms IRAS 2026 compliance from a regulatory burden into a seamless, automated experience while delivering a distinctive **"Illuminated Carbon"** neo-brutalist user interface.

### Core Mission

> Transform IRAS compliance from a burden into a seamless, automated experience while delivering a distinctive, anti-generic user interface that makes financial data approachable yet authoritative.

### Target Audience

- Singapore SMBs (Sole Proprietorships, Partnerships, Pte Ltd)
- Accounting Firms managing multiple client organisations
- GST-Registered Businesses requiring F5 return automation
- Non-GST Businesses tracking threshold compliance

### Key Differentiators

| Feature | LedgerSG | Generic Solutions |
|---------|----------|-------------------|
| IRAS Compliance | ✅ Native (GST F5, InvoiceNow, BCRS) | ⚠️ Add-ons required |
| Database Security | ✅ PostgreSQL RLS at schema level | ⚠️ Application-layer only |
| Financial Precision | ✅ NUMERIC(19,4), no floats | ⚠️ Often uses floats |
| Multi-Tenancy | ✅ Database-enforced isolation (RLS at the SQL layer — defends against app query bugs; the app role itself is trusted, the registered architectural limit) | ⚠️ Shared tables |
| Audit Trail | ✅ Immutable 5-year retention | ⚠️ Configurable |
| UI Design | ✅ Distinctive "Illuminated Carbon" | ❌ Generic templates |

---

## ✨ Key Features

### Compliance Features

> Every ✅ below is machine-checked: the claim→proof map lives in
> **[docs/CLAIMS_REGISTRY.md](docs/CLAIMS_REGISTRY.md)** (P118) —
> each row links the test file that re-executes it, and the gate
> (`test_claims_registry_p118.py`) fails if a proof is deleted or
> a new claim ships unregistered. Sprint notes:
> **[CHANGELOG.md](CHANGELOG.md)**.

| Feature | GST-Registered | Non-Registered | Status |
|---------|----------------|----------------|--------|
| Standard-rated (SR 9%) invoicing | ✅ | ❌ (OS only) | ✅ Complete |
| Zero-rated (ZR) export invoicing | ✅ | ❌ | ✅ Complete |
| Tax Invoice label (IRAS Reg 11) | ✅ | ❌ | ✅ Complete |
| GST Registration Number on invoices | ✅ | ❌ | ✅ Complete |
| Input tax claim tracking | ✅ | ❌ | ✅ Complete |
| GST F5 return auto-generation | ✅ | ❌ | ✅ Complete |
| GST threshold monitoring ($1M) | ❌ | ✅ (critical) | ✅ Complete |
| InvoiceNow/Peppol transmission | ✅ (mandatory) | Optional | ✅ Complete (Phases 1-4) |
| BCRS deposit handling | ✅ | ✅ | ✅ Complete |
| 5-year document retention | ✅ | ✅ | ✅ Complete |

### Technical Features

- **Double-Entry Integrity** — Every transaction produces balanced debits/credits enforced at database level
- **NUMERIC(19,4) Monetary Precision** — No floating-point arithmetic; all amounts stored as DECIMAL in PostgreSQL (capacity above the S$1M GST registration threshold — schema v1.1.0)
- **Real-Time GST Calculation** — Client-side preview with Decimal.js, server-side authoritative calculation
- **Immutable Audit Trail** — All financial mutations logged with before/after values, user, timestamp, IP
- **PDF Document Generation** — IRAS-compliant tax invoices via WeasyPrint 70.0
- **Email Delivery Service** — Asynchronous invoice distribution with attachments via Celery
- **WCAG AA Accessibility** — Screen reader support, keyboard navigation, reduced motion respect (the design-token pairs verified ≥ 4.5:1; the globals.css header's own claim)
- **Multi-Tenant Isolation** — PostgreSQL Row-Level Security (RLS) with session variables

---

## 📊 Current Status

| Component | Version | Status | Key Metrics |
|-----------|---------|--------|-------------|
| **Frontend** | v0.4.1 | ✅ Production Ready | 16 pages, **924 unit tests + 81 e2e** (15 always-green no-backend + 66 backend-gated; green on the first run of a fresh DB — the P20 bootstrap fix, re-proven by the P25 substrate top-up, the P26 self-sufficient fodder spec and the P49 fresh-host substrate truth [the bootstrap's `document_type=` filter-param break fixed: the demo substrate's APPROVED credit note now actually lands on a cold start — 48/48 first-run re-proven on a wiped-and-rebootstrapped database through the exact §2→§11 path]), typecheck clean, whole-tree eslint 0 errors, WCAG axe-clean login flow, cross-reload session persistence, the P73 web dead-surface closure (the five create-next-app scaffold SVGs in public/ — zero references repo-wide — deleted RED-first + the no-dead-public-assets standing gate; the web manifest's own no-dead-dependencies standing gate — the P69 hand-walk institutionalized, 39/39 alive; the public/ folder leaves the tree entirely, build + prod-CSP + e2e all green without it) (P73), the P74 e2e run-stability closure (the banking statement-import spec's strict-mode locator scoped to the header CTA — the twin-button empty state can never collide again; the substrate compactor's bank-transaction collection gap closed, the canonical reset now restores the truthful-empty transactions surface) (P74), the P75 scratch-substrate completeness closure on the tooling side (the canonical 'Demo Operating' bank account minted by the bootstrap — the banking accounts surface now carries its canonical row; the rls_smoke's mint under the probe convention domain; zero web-source changes) (P75), the P76 e2e mint-convention closure on the spec side (the p10 self-serve register mint moved to the probe convention domain — every e2e:full run's scratch universe is now GC-collectable by construction; the canonical contact world asserted by the reset gate — zero web-source changes, the one diff is the e2e spec's mint address) (P76), the P69 dead-export closure (28 fully-dead exported symbols — dead helpers, dead type aliases and the two never-rendered skeleton components — deleted + the symbol-tier no-dead-exports standing gate, RED 24→GREEN 0) (P69), the P70 gate-health closure (the cross-spawn critical advisory closed in-range: the dev-only eslint-chain dependency patched 7.0.6 → 7.1.2 via npm audit fix, verified inert — prod exposure 0 via npm audit --omit=dev both before and after; eslint/tsc/vitest/build/e2e all unchanged) (P70), the P71 dep-health pass (the web tree UNCHANGED — the sprint's only dependency movement is the backend dev-group pytest pin bump, proven inert; vitest 786/786 + tsc/eslint 0 + build:server + e2e 53/53 all re-proven unchanged; the mobile-nav verdict holds for the EIGHTH consecutive sprint — no TailwindCSS v4 bug) (P71), the P72 CI-health pass (the web tree UNCHANGED again — the remediation is backend-manifest + CI-workflow only; vitest 786/786 + tsc/eslint 0 + build:server + e2e 53/53 all re-proven; the mobile-nav verdict holds for the NINTH consecutive sprint — no TailwindCSS v4 bug) (P72), real invoices list/detail + ledger + settings pages (P5/P6), working void-reason dialog + real error messages + PDF/InvoiceNow actions (P7), real reports page (statements, GST F5, aged AR/AP) + real quotes pages with convert flow (P8), organisation creation + the full payment workflow (bank accounts, contact picking, allocations, import, reconciliation, corrections) + a truthful dashboard (P9), registration + contacts management + the invoice-form contact picker + the full GST F5 lifecycle + bank-account edit/deactivate + fiscal open + change password + InvoiceNow settings (P10), the truthful edit dialog prefill + F5 box labels + dashboard GST/chart/prefix truth + permission-gated row actions + dev-only CSP unsafe (P11), the mobile-nav overlay a11y floor (P12), the closed-drawer visibility fix + X hit-target fix + axe-scanned overlay (P13), single-flight token refresh (P15), the nonce-CSP proxy + mobile-nav probe green (P16), the `--color-success` token + unsaved-changes guard + org-selector Radix menu contract + shared UEN schema + lint-error zero (P17), the contrast-pairing/token gates + the genuinely-shared uenSchema + nested-Escape fix + tw-animate-css restore (P18), the Radix-ified banking modals + the keyboard-operable transaction row + the WAI-ARIA ContactPicker combobox + the in-app unsaved-work route guard (P19), the named Notes/Terms fields + the named back links + the combobox blur dismissal + the timezone-safe dates + the raised coverage ratchet (P20), the banking a11y batch (the Reference name, the keyboard-reachable CSV import, the unique dialog ids, the loader live regions, the payment-card keyboard contract, the reconcile aria-pressed) + the timezone-safe date helpers + the visible-label ContactPicker (P21), the mobile-nav drawer-slide transition truth (the v4 standalone `translate` property pinned by its own compiled-CSS gate + the vitest critical-advisory closure at 4.1.12) (P23), the server-side list pagination on the general ledger (the shared TablePagination control + the page-identity queryKey + the live paging e2e) (P24), the pagination a11y/truth hardening (the WCAG 2.5.3 Label-in-Name buttons + the beyond-end page keeps its controls + the render-time org-switch reset) (P25), the frontend pagination wiring on every list surface (invoices/contacts/payments/transactions/quotes server-side paged at size 20 + the server-side search migration + the envelope-returning useContacts) (P26), the pagination state-machine truth (the debounce mount-run race closed — a page change clicked inside the window can no longer silently revert to the cached page 1; the org-switch + filter-change offset resets on every list surface) (P27), the SQL-level push-down on the service-driven lists (every page now fetches only its own rows — SQL LIMIT/OFFSET + COUNT(*), byte-identical envelopes) (P28), the per-glob coverage ratchet raised at the measured floors + the NEW src/shared tier (P29), the credit-note web presentation truth (the invoices page's type filter — the credit-note entry path that never existed; the credit-note detail's Applied/Unapplied payment-state vocabulary + the linked Original-Invoice badge; the void dialog's type-true noun) (P40), the workflow-affordance truth (the Record Payment CTA retired from credit notes — the receive-payment form's allocation list shows only invoices, so the CN prefill rode the submit as an invisible allocation; the quote detail's linked converted-invoice badge — the P40 register's own deferred candidate; the quote variant's Loading-quote/nouns costumes) (P41), the send-affordance truth (the email Send button's type + status gates aligned to the P39 backend contract — the pre-P42 gate rendered the button ENABLED on every APPROVED quote, the exact status every converted quote carries, and on the SENT/OVERDUE statuses, while the backend refused every one with a 400; the success toast now renders the response's own type-true message; the quote variant's "Quote To" label — the PDF's own noun) (P42), the route-is-not-the-type truth (the document detail's quote branch derives from the response's own `document_type`, not the route variant — a quote opened under `/invoices/{id}` (a pasted id or a stale pre-P8 bookmark) previously rendered INVOICE framing with the P42 Send gate, the P38 InvoiceNow gate, and the P41 Record-Payment invisible-allocation chain all re-opened at once — live-proven end to end, incl. the executed money chain that flipped the quote PAID while its converted invoice stayed un-netted; now the wrong route self-corrects: the document's own type drives the framing, the gates, and the badges on every route) (P43), the visible-list-is-the-allocator truth (the receive-payment form's URL `?document=` prefill guard — the banking deep link seeded an allocation straight into the form's state, bypassing the only surface a user can see or edit allocations through; live-proven: a crafted URL carrying an APPROVED quote id flipped the quote PAID through an allocation invisible in a list that only renders the contact's outstanding invoices; the AllocationSection guard now prunes allocations its own visible list does not carry — one seam closing the non-invoice, non-outstanding, and cross-contact classes for both payment forms) (P44), the follow-through truth (the credit-note creation UI — the void dialog's own instruction "paid invoices require a credit note instead" finally has an in-app producer: the Issue-credit-note CTA on issued invoices, the locked-contact form against a specific original with the line editor reusing the invoice form's money path, the remaining-creditable display mirroring the backend's locked cumulative cap with a pre-flight warning, and the additive `related_document_id` list filter the already-credited query needs) (P45), the green-gate-over-a-broken-state truth (the e2e marker-reuse contract fixed — the quotes + credit-notes journeys' check-then-create lookups keyed on `reference`, a field the documents list NEVER returns, so every e2e run minted a new APPROVED marker invoice + quote pair forever; now keyed on a dedicated marker contact + the list's own documented filters, provable by the marker-reuse probe) + the credit-line pre-copy (the opt-in "Copy lines from {original}" button — the P45 register's own "suggested next": one click pre-fills the editor with the original's lines at the normalized schema-valid values, the sidebar total updates live, the button then disables to never clobber user edits) (P46), the e2e self-sufficiency truth (the credit-notes journey's own non-void row — a find-or-create DRAFT credit note pinned through the list's search, robust against the 31 accumulated VOID rows that had filled page 1) (P47), the F5-panel FX-fallback note (audit 2's H-02 'count + surface' — the surface half; the count landed backend-side in P120: GSTReturnDetail gains legacy_fallback_rows and the F5 boxes panel renders a warning-class note with the row count + the misstatement consequence + the re-stamp/recompute action when the count > 0 — quiet at 0) (P124) |
| **Backend** | v0.9.3 | ✅ Suite Fully Green (zero skips) | 90+ endpoints, **2134 tests passing** (0 failed, 0 skipped — the ZERO-SKIP suite holds; +13 the P129 Peppol identity single-sourcing + the full tax-invoice completeness gate [audit 2's H-01 code half + audit 1's F-03: apps/peppol/peppol_profiles.py is the ONE shared constant both generator and mapper import — the two-file duplication is structurally gone, pinned by the P129 identity gate's PARSED-XML element assertions on both the Invoice and CreditNote legs; the 9 fixture files' profile_id slots flipped from the CustomizationID value to the canonical ProfileID; the approval gate requires the customer's name + address above S$1,000 incl. GST (IRAS full tax invoice; simplified ≤ S$1,000) with the typed 400 and the 1000.00/1000.01 boundary rows; NO schema change, v1.2.26 holds]; +7 the P128 HALF_UP line-rounding alignment [audit 1's F-02/F-07: add_line's three bare .quantize() sites are now explicitly ROUND_HALF_UP — the ambient-context default was banker's rounding, so an exact-half amount with an even kept digit (3 x 33.335 = 100.005) persisted 100.00 while the preview, money() and calculate_line_gst all said 100.01 — a statutory base that depended on the rounding mode the rest of the system does not use; the client gst-engine now mirrors the server's 2-dp arithmetic, the shared boundary table executed by BOTH suites; +money()/display_money() drop the float their bodies reject (F-10)]; +28 the P123 tax-code catalogue [audit 1's M-01, schema v1.2.24: the SQL seed is the SINGLE source — the IRAS_TAX_CODES constant retired, the reserved guard/org-seed/IRAS-info read the system rows; the seed INSERTs set is_gst_charged + name explicitly (the blind DEFAULT TRUE had landed on every system row — the ?is_gst_charged=false filter now works) + the idempotent correction UPDATE; IM joins the system catalogue; DS/ES33/ESN33/ME join as vendor-verified additions — NG not added, unsourceable; the 18-code parity gate]; +12 the P122 known-role-password hardening [audit 1's M-05, schema v1.2.23: the §15 roles are created NOLOGIN — the published placeholder is GONE from the schema file — and the passwords arrive ONLY from the bootstrap seam (psql --set=app_password=… / docker-initdb/03-app-role.sh from the required POSTGRES_APP_PASSWORD — absent variables leave the roles NOLOGIN, fail-closed); docker-compose.yml's POSTGRES_APP_PASSWORD is :?-required (the DB side no longer falls back to the published one); the orchestrator mints a RANDOM app password into .docker.env; and the ledgersg.E096 production boot guard (the E095 precedent) refuses to serve when the placeholder still authenticates — a login probe is the operational test of 'rolpassword matches the placeholder' (pg_authid is superuser-only); the dev-parity sandbox convention is documented and gated (P80), unchanged]; +10 the P121 period-lock DB trigger [audit 2's H-04, the registered P15 hardening item, schema v1.2.22: core.enforce_gst_period_lock() + two trigger attachments — journal.line BEFORE INSERT OR UPDATE (every posting fact) and journal.entry BEFORE INSERT OR UPDATE OF entry_date/org_id (the earliest refusal, no orphan headers) — so a writer that skips the service guard (a shell, a migration, a future service that forgets the guard) can no longer back-post into a FILED/AMENDED period: the filed F5's statutory figures keep matching its ledger basis; the privileged override seam is the session GUC ledgersg.period_lock_override='on' (the §11e bypass pattern — the application layer never sets it); zero behavioral fallout across the whole suite — the three guarded service paths still raise their typed 409 first]; +12 the P120 F5 statutory-correctness completion [audit 1 H-01, the roadmap's top remaining item, schema v1.2.21: the RS reverse-charge attribution — the seed flips is_claimable FALSE + is_residual_input_tax TRUE via the idempotent P120 UPDATE (the system row + every org-scoped RS copy), so the RC input tax is NEVER claimable by code and rides the P109 residual pool, apportioned at compute by the standard method — the audit's own example pinned: rate 70 % → Box 7 = 315, never the raw 450 (a real RC business no longer under-declares Box 8); the self-charge Boxes 14/1/6 unchanged; + audit 2 H-02: the FX-fallback disclosure — gst.return.legacy_fallback_rows (the count of unstamped rows read via the transaction-currency COALESCE fallback), stored at compute, WARNed on the operator channel, surfaced in the detail serializer's apportionment block — the silent FX-history misstatement risk is now a visible figure (disclosure only; the arithmetic unchanged)]; +36 the P119 statutory-record DB-immutability layer [audit 1 H-02, the roadmap's #1 item, schema v1.2.20: a FILED/AMENDED gst.return row is DB-immutable except the amendment transition (FILED→AMENDED + the notes trail, byte-identical otherwise) and refuses direct DELETEs while org-level FK cascades still pass (the pg_trigger_depth seam, verified live on PG 17); journal.entry headers join their lines in the delete-refusal; posted document lines are frozen (the FX base-stamp trio stays the legitimate writer); the legal number is frozen after approval (the DRAFT/SENT→APPROVED allocation transition passes); the serving role's DELETE privilege on gst.return + journal.entry is REVOKED; the gst.return audit trigger gains DELETE coverage]; +5 the PINT-SG identity reconciliation [audit 2 H-01: the p34 fixture's ProfileID aligned to the primary-source pair — ProfileID urn:peppol:bis:billing + CustomizationID urn:peppol:pint:billing-1@sg-1 per the OpenPeppol PINT-SG rulebook + IMDA's TX2 annex, fetched live — with the three-surface equality gate + the citations]; +3 the Singapore date-line fixes [audit 1 L-01: timezone.localdate() at the overdue sweep + the PDPA retention floor — the 00:00–08:00 SGT window where the UTC date is yesterday, frozen-clock pinned]; +3 the members-view defensive branch [audit 1 L-03: the two production asserts → the explicit 403 envelope — no more AssertionError-under-python -O]; +2 the lazy WeasyPrint import [audit 1 M-06: a Pango-less host imports the service tree clean — the 32-module collection failure class closed]; +9 the Docker cloud-ergonomics gate [the orchestrator's API_CONTAINER/DB_CONTAINER were referenced but NEVER DEFINED — the shell/version entries died with 'unbound variable' under set -u on every daemon host; the DB/Redis bind knobs join the P106 API pair; the health check's --json output; the standing gate pins the undefined-reference census]; +9 the P118 claims-registry drift gate [R2-M-06's extend-the-gate leg: docs/CLAIMS_REGISTRY.md — the Complete-markers→proof map, 21 claim rows across BOTH claims tables (§Compliance Features + §IRAS 2026), every proof path a live repo file verified by the census gate — a deleted test file or an unregistered new claim FAILS the suite; the CHANGELOG.md seed (P110-P118) — the sprint-notes landing surface; the authoritative-sources precedence note (the live suites > the manifest > the registry > the audit reports > the plans)]; +9 the P117 token-theft runbook + honest blast-radius mandate [R2-M-03's two executable legs: docs/TOKEN_THEFT_RUNBOOK.md — the operator's triage table + response ladder wired to the live P105 session-revocation endpoints (sessions list / per-jti revoke / logout-all / password-change revocation) + the Trusted-Types tripwire — and the mandate reword: the zero-JWT-exposure mandate is zero exposure AT REST; the in-memory access token is readable for its 15-minute life — the honest refresh-vs-access blast-radius statement at the claim sites (README + the Architecture doc); the 9-pin doc-truth suite pins the runbook's endpoints against the urlconf + the 'at rest' scope + the runbook link]; +8 the P116 CI test-evidence artifact [M-07's logs-attached leg: both CI test jobs now emit junit + the teed console, uploaded if:always() — release-time confidence provable from the artifact record; pipefail keeps the tee fail-closed; the 8-pin gate suite pins the artifact shape + the zero-continue-on-error posture — the vacuous-PASS drift-breaker]; +8 the P115 hermetic test posture [L-06 — the audit's own remedy 'skip-with-reason when the interpreter/service is absent, or document prerequisites in TESTING.md': every test helper now spawns via sys.executable — the five .venv/bin/python spawn expressions across the four docker-stack suites (p93/p94/p98/p110) replaced, any venv name / system / container Python works; TESTING.md's prerequisites truth-up — Redis's run-vs-skip doctrine (the P66 guard), the native-PG path (docs/setup_pg_z.sh), the no-Pango note (every PDF test mocks at the render_to_string seam — pinned), the --self-test exit-2 degradation contract; the doc-truth + drift-breaker pin suite]; +13 the P114 PDPA erasure fail-closed gate [R2-M-04 — the audit's exact remedy '409 + retention-until date on blocked erase; anonymise-in-place alternative; RED-first tests': POST contacts/{id}/erase/ now carries mode=anonymise (the default, the P102 behavior unchanged, now also reporting retention_until) + mode=delete (the hard-erase request — fail-closed: 409 naming the blocking documents + the retention-until date derived from the matrix's own 5-years-after-year-of-transaction rule [tax_point_date basis, P108]; the allocation RESTRICT hazard mapped to the same 409; only a fully past-floor contact is hard-deleted, with the append-only DELETE audit row as the surviving evidence trail]); +10 the P113 repo-wide query budget [R2-L-02, the audit's own remedy 'top-10 endpoint query-count smoke with ratcheting budgets': tests/performance/test_top_endpoint_query_budgets_p113.py — the top-10 org-scoped list endpoints (mapped from the e2e suite's own hit counts: documents 62 · contacts 46 · returns 32 · accounts 24 · tax-codes 18 · members 16 · breach-log 14 · roles · bank-accounts · fiscal-years) each pinned to an absolute SELECT budget on a FIXED substrate, SHRINK-ONLY, +1 headroom; the MAIDEN MEASUREMENT caught a live N+1 — accounts/ issued a per-account child-existence SELECT through the serializer's has_children method field (18 SELECTs at 15 rows, scaling with N); FIXED by the correlated-EXISTS annotation in AccountService.list_accounts (18 → 5 fixed, the response byte-identical, all 99 COA tests unchanged)]); +9 the P112 typed-handler narrowing batch [R2-M-01: the auth error-text leak FIXED — the refresh path's four catch sites narrowed to SimpleJWT's TokenError with a FIXED client message ("Invalid or expired refresh token." / "Refresh token has been revoked." for the blacklist case) — the raw library text ("Token is invalid", structure hints) never reaches the API response; the 44 unannotated broad excepts TREATED — typed to the real failure domain where knowable (TokenError at the token seams, etree's XMLSyntaxError/XMLSchemaParseError/XSLTApplyError at the lxml seams, UnicodeDecodeError at the CSV decode seam, DoesNotExist at the role seam) or annotated `noqa: BLE001` with the WHY where the seam is genuinely never-fail-the-caller (the auth audit/email/logout trio, the cache seams, the middleware fail-secure/fail-open paths, the peppol FAILED/RETRY state machine's terminal catches, the CSV row guards, the health probe, the CSP sink, the URLconf loader); the f-string log interpolation moved to the %s discipline; the tree-wide zero-unannotated GATE + the 44-freeze now standing]; +35 the P111 prescribed-periods + F7/F8 + IGDS batch [R1-M-08, the audits' open statutory register: schema v1.2.19 — core.organisation gains gst_prescribed_offset_months (the IRAS-assigned quarter anchor, CHECK 0-11) + igds_approved (the Import GST Deferment Scheme flag, CHECK → gst_registered); the gst.return box18/20 CHECKs IGDS-aware (a NON-IGDS filer leaves Boxes 18-21 blank — the fifteen-box general-filer shape per the e-Tax Guide's Appendix D); create_return_periods' offset arithmetic (the Dec–Feb class modelled); generate_f5's IGDS gate; the F7 request path (the $3,000/5% concession thresholds + the 5-year window + the 14-day issue window, disclosure only); the F8 final-return path (the last-registration segment + the $10,000 assets-on-hand rule, disclosure only); the R2-M-02 parallel-approval proof (4 concurrent approvals, unique contiguous legal numbers — the missing M-02 test)]; +14 the P110 contained-stack reliability batch [schema v1.2.18: the P107 upgrade block's pdpa ALTER pair to_regclass-guarded — the unguarded pair was a FORWARD REFERENCE that aborted a fresh Docker volume boot under the entrypoint's ON_ERROR_STOP contract, reproduced live (exit 3, 30/35 objects, the initdb chain dead); the LIVE ON_ERROR_STOP fresh-boot gate; the initdb count verification (both databases, fail-closed); the compose marker-gated db healthcheck (the initdb temp-server race); the health check's env-driven POSTGRES_TEST_DB pair; the orchestrator v2.6.0 — the TTY-agnostic exec seam (db/manage/shell without a TTY, the AI-agent contract), the query one-shot, the update entry, the version drift extensions]; +39 the P109 partial-exemption apportionment batch [schema v1.2.17: gst.tax_code.is_residual_input_tax + the TX-RE system seed + the gst.return attribution block (residual_input_tax, apportionment_rate — the WHOLE percent per IRAS para 7.2 — apportioned_input_tax, de_minimis_satisfied); the standard method (taxable/total supplies) in BOTH F5 implementations + the reg-28 De Minimis flag disclosed; the date-line residue closed (the gst views' SGT-aligned local date) + the no-bare-today standing gate]; +28 the P108 F5 statutory-truth batch [the IRAS earlier-of tax-point: schema v1.2.16's invoicing.document.tax_point_date, stamped at approval, moved back at allocation for pre-invoice deposits, BOTH F5 implementations aggregating on COALESCE(tax_point_date, document_date); the TX-E Box 5 exclusion — the seed's Input Tax Denied code leaves Box 5 per the IRAS completing guide; the filing review gate — box overrides require the REVIEWED transition first; the de-minimis + apportionment-warning read surfaces]; +31 the P107 breach-clock + audit-export + hygiene batch [the s26D notification clock: schema v1.2.15's assessed_notifiable_at + pdpc_due_at pair, the first-notifiable-wins service stamp, the clock_status read surface, the pdpa-breach-clock-sweep beat row; the audit-log CSV export with the SHA-256 digest trailer; the 2-print hygiene cut + the no-print standing gate]; +44 the P106 GL-truth + Peppol-identity + audit-diff + hardening batch [the GL↔F5 reconciliation invariants x14, the participant-identity pins x5, the audit changed_fields contract x5, the hardening set x9, the rotation soak x4, the Docker cloud gates x7, with the F-0 env-coupling failure closed]; at P105 the count was 1704 [the DPO console + audit-read + sessions batch]; the same lineage carried the P83 overdue-sweep unit batch [mark_overdue_documents_task's own contract] and the e2e-live CI lane [the full live suite against a real PG+Redis+Django stack gating every push — audit report 2's F-05]; at P82 the count was 1320; +9 the P72 no-dead-dependencies standing gate [the manifest surface: no production pin may be zero-referenced — the 3-pin dead register deleted with it: pydantic==2.12.5 (zero imports/settings/references repo-wide; the pin carried the live safety-DB advisory SFTY-20261029-23230, its only appearance in the tree), structlog==25.5.0 (the never-wired 'Structured logging' pretense), argon2-cffi==25.1.0 (the stronger hasher never selected — PASSWORD_HASHERS never overridden; the security-shaped capability protecting nothing, the P69 never-applied-permissions precedent); the deletions remove zero tests; the same sprint closed the dev-chain (pre-commit retired — no .pre-commit-config.yaml exists; its only living function was transitively supplying PyYAML to the p63 wiring probe — now the explicit pyyaml==6.0.4 dev pin — with the filelock chain's 13 safety-DB advisories leaving the tree) and the CI pipeline's RED-on-main (the chromium-install infra drift + the safety catch-22: pip-audit now the CI gating auditor); at P71 the count was 1270; +13 the P71 no-dead-migrations standing gate [the SQL-First posture's own seam: no LOCAL app may ship a migrations/ directory + no LOCAL app-config may register a pre/post-migrate signal handler — the register deleted with it: common/migrations/ (the tree's last migrations directory, never executed by any documented flow, its 0001 SQL carrying GRANT USAGE TO PUBLIC) + the pre_migrate handler wiring in common/apps.py — the P70 report's suggested-next class, closed RED-first]; the deletions remove zero tests; the same sprint closed the pytest advisory PYSEC-2026-1845 in-range on the dev-group pin [9.0.2 → 9.0.3, the pip-audit walk's first finding, proven inert]; the mypy ratchet re-pinned DOWNWARD 825 → 823 [the dead register carried 2 errors]; at P70 the count was 1257; +10 the P70 no-dead-settings-keys standing gate [the reference walk over the config/settings seam: no non-contract settings key may be zero-referenced — the 4-key dead register deleted with it: the scaffold-era MONEY_PRECISION/DISPLAY_PRECISION/DEFAULT_CURRENCY trio never read by any code + the no-op MIGRATE flag whose real mechanism was always the pytest.ini --no-migrations addopt; the P69 gate file's E501 line wrapped to the tests-tree floor] — the deletions remove zero tests; the cross-spawn critical advisory closed in-range on the web dev chain; at P69 the count was 1247; +9 the P69 no-dead-contract-classes standing gate [the whole-tree reference walk over the serializer/permission/exception/model/flat-service/middleware seams — the 27-name dead register deleted with it: 12 never-routed serializers + the cascade, 4 never-applied permissions, 4 never-raised exceptions, 6 dead model members, the flat-service method the P68 gate's directory-only glob missed, the never-read contextvar getter; the P68 gate's flat-module hole closed] — the deletions remove zero tests; at P68 the count was 1238; +9 the P68 no-dead-service-methods standing gate [a whole-tree reference walk: no service-layer def may be zero-referenced] − 7 the TestMoneyClass tests deleted WITH the dead Money class; the P68 dead-seam closure [the P0/L-06 register closed after 47 sprints: 8 zero-reference service methods — calculate_tax_inclusive_gst, validate_gst_precision, get_f5_json, validate_tax_code_for_invoice, get_current_gst_rate + the three TransmissionService _get_* helpers; the never-imported py-moneyed dependency retired from pyproject.toml]; at P67 the count was 1236; +7 the P67 H-08 closure [the last dead skip: a VACUOUS test — a docstring + a sole unconditional pytest.skip, zero assertions — over functionality shipped in P5/C-2 the same day the deferral was registered; its real body now runs + the 6-test no-vacuous-skips standing gate tests/security/test_no_vacuous_skips_p67.py, an AST walk: no test function may be a docstring + a sole unconditional pytest.skip call] — 1229P/1S → 1236P/0S; +10 the P66 dead-skip remediation [the 4 never-executing rate-limit/contract tests now run + the 6-test no-dead-skips standing gate — 1219 → 1229, 5 → 1 skipped; the P66 SECURITY-DEFINER-writer gates [the §19 definer path, the closed direct-INSERT shapes — the NULL-org noise row and the self-set-context row, both proven live — the org-derivation, whitelist and auth-shape guards] + the version-gate pin move v1.2.3 → v1.2.4; +7 the P64 audit-policy gates [the §18 scoped INSERT+SELECT policies + the emission contract] + the version-gate split to v1.2.3; +12 the P48 gates: the posting-basis truth [the creation-recognition double-post fixed — a payment created WITH partial allocations posts its allocated slice's AR/AP leg exactly ONCE: the create-payload allocations' leg is posted at creation, and the follow-on allocate() call inside create_*_with_allocations no longer posts a spurious clearing for the same slice] + the FX-basis consistency [every posting leg in the BASE currency — the initial-allocated total, the allocate clearing bound, and the unallocate released slice all convert through the PaymentAllocation.base_allocated_amount formula; at exchange_rate != 1 the pre-P48 code posted cross-currency nonsense] + the unallocate recognition [the release path returns the creation-backed slice — the return bound derives from the entry identity R + S = base_amount, never a clearing-flow-only min]); +16 the P47 gates: the credit-note netting [the aged AR/AP + the dashboard's outstanding figures net each approved credit note's unapplied amount against its original invoice — the P8 allocation-model decision shipped as per-document netting, the original's own bucket, floored at 0] + the deposit-based payment posting [an unallocated payment's remainder posts to 2510 Deposits Received / 1410 Deposits Paid — never the AR/AP control account; the allocate-later clearing + the unallocate/void reversal completion]; +5 the P45 gates: the documents list's `related_document_id` filter — the already-credited query the credit-note creation UI consumes; carries the P40–P44 counts forward), SQL-First, RLS transaction-scoped, HttpOnly refresh-cookie auth, real InvoiceNow wiring + accounting truth, per-status transition permissions + active custom exception handler (P7), real financial reports (TB/P&L/BS with retained earnings), aged AR/AP endpoint, quote lifecycle with persisted conversion links + QT numbering (P8), InvoiceNow invoice-only gate, nullable-PayNow bank-account contract, as-at-bounded aged reports, seeded account_type backfill + is_bank filter (P9), GST F5 review/amend + fiscal-period open + UEN uniqueness + rate-limit 429 truth + org-create duplicate-UEN 400s (P10), credit notes posting reversed GL entries + netting in F5, production settings that boot (builtin Redis cache, LOG_DIR knob), typed org-settings PATCH, routing-layer UUID 404s, audit-trail request context + LOGIN/LOGOUT emission (P11), FILED immutability + the GST period lock (P14), serializer contract fixes (P16), the concurrency guards (double-reversal / double-void / double-reconcile refused under row locks) + the 400-contract sweep + the Celery tenant context + the admin/STORAGES gates (P17), the statutory-record locks (generate/review F5) + the unallocate/unreconcile/convert/credit-cap row locks + the header/archived posting gate + the full Celery tenant-context coverage + the email status gate (P18), the remove_line lock + repair + the unallocate lock re-order + the archive cache bypass + the create_entry account locks + the status-task full context wrap + the uuid route islands + the CSV caps (P19), the void/transition/allocate lock completion + the CSV savepoint + magnitude bound + the posting-side cache invalidation (P20), the list-envelope unification ({results, count} everywhere — the prerequisite for pagination) + the InvoiceNow evidence stamp + the on-commit cache truth + the bank-account default-flag locks + the ValidateBalance typed-400 body (P21), the server-side list pagination (the `?limit=&offset=` additive contract on every core list surface — the ledger at the SQL level, next/previous + total-count envelope, the contacts/payments ordering tiebreakers) (P24), the pagination contract hardening (the int8 offset cap + the offset-requires-limit typed 400s + the transactions surface in the test matrix) (P25), the Peppol transmission-log pagination contract (the last unbounded backend list: limit/offset + the id tiebreaker + the single-query counters, byte-identical unpaginated) (P26), the SQL-level push-down for the service-driven lists (contacts/documents/payments/bank-transactions return lazy querysets; the views count via SQL COUNT(*) and page via LIMIT/OFFSET — the envelope byte-identical, pinned by query-level gates) (P28), the detail-view N+1 closure (document/journal-entry/payment details fetch their related rows in bounded, line-count-independent queries — contact + lines-with-account-tax_code prefetches; the payloads byte-identical, pinned by query-count gates) (P29), the reconcile/unreconcile responses joining bank_account (the fourth-surface walk completion, pinned by query-count gates) + the ruff mechanical closure (650 production findings closed; the mechanical classes pinned at 0 by a CI gate) (P30), the B904 exception-chaining closure (66 raise-inside-except sites chain explicitly — 62 from-exc preserving the cause, 4 from-None where the message embeds the original error string; the response bytes byte-identical, pinned by the __cause__/__suppress_context__ gates) + the tests-tree mechanical extension (221 findings closed; the unified whole-tree closed-class ratchet) (P31), the dead-code/shadow/suppress closure (the dead bindings at the 3 service seams retired, the F402 status shadow renamed, the journal E741/A001 renames, the SIM105 suppress conversions, the S608/E402 documented suppressions; production ruff 211 → 148) + the tests-tree residual closure (the F811 fixture class moved to the integration conftest — pytest's own discovery, gated by the new no-import resolution spec; the mechanical remainder closed; tests 158 → 73) + the extended closed-class ratchet (P32), the currency-truth closure (the Peppol amount currencyID thread — every amount element carries the document currency; the financial reports + the account-balance endpoint carry the org's/account's own currency, retiring the hardcoded SGD) (P33), the credit-note Peppol truth (the full PINT-SG structure on the credit-note generator + the type-aware validator dispatch + the three-namespace XSD restructure that makes the validation layer real for both paths) + the ISO-4217 currency-input vocabulary (the shared active-code allowlist on the five input surfaces) (P34), the Peppol business-rule truth (the Schematron layer wired above the now-real XSD — the amount-currencyID consistency rule pinning the P33 truth, the currency-code shape, the presence floors, the fail-closed load posture) + the transmission failure-path truth (the shape-tolerant error join — a schema-invalid document reports VALIDATION_ERROR with the real messages, not an INTERNAL_ERROR TypeError) (P35), the Peppol arithmetic truth (the BR-CO calculation rules wired into the Schematron layer — BR-CO-10/13/14/15/16/17 with the per-line rounding-sound bound; a document whose totals disagree with its own lines no longer validates clean) + the tax-currency truth (the TaxCurrencyCode hardcode retired — omitted when equal, the UBL semantic) + the Percent truth (the Decimal-formatted tax rate, retiring the float artifact) (P36), the credit-note reference truth (the BillingReference wiring — the original-invoice number + issue date emitted on the credit-note XML [the IBG-03 group], BR-SG-07 pinning its presence on every CreditNote root, the reference block + the CREDIT NOTE heading on the PDF, the cbc:Note reason-note emission with byte-stability for notes-empty documents) (P37), the credit-note InvoiceNow gates (the send-invoicenow + the auto-transmit-on-approval widened to the outbound transmittable set {SALES_INVOICE, SALES_CREDIT_NOTE} — the P34–P37 pipeline the workflow layer had locked out; quotes + inbound types still refused) + the Celery web-process wiring (the canonical config/__init__ app import — the pre-P38 empty package left every web-process dispatch on Celery's default amqp app, 500ing on the first real transmission) (P38), the emailed-PDF credit-note gates (the send-email type gate widened to the emailable set {SALES_INVOICE, SALES_CREDIT_NOTE} — the UI's Send button had rendered enabled on APPROVED credit notes the whole time; the email subject/body/response copy carry the document's own noun — "Credit note CN-…", "your credit note", "Total:" — the P37 PDF pattern applied to the email layer; the guarded Due Date line; quotes + inbound types still refused) (P39) , the fallback-filing REVIEWED gate + the v1.2.25 SGD history backfill (audit 2's H-02 final legs: file_return refuses a plain filing of a fallback-riding return unless REVIEWED — the P108 house pattern; the §13-ladder rung stamps the unstamped SGD lines' provably-correct base amounts, FX rows deliberately left for the count+gate)  , the audit-coverage extension [audit 1's M-03: the six audit triggers extend the DB coverage from 8 to 14 tables — COA, tax codes, fiscal year/period, memberships, roles; AuditEventLog.emit's critical=True makes security-relevant emissions atomic with the mutation; schema v1.2.26] (P126) , the changed_fields window disclosure [audit 2's H-05: the AUDIT_CHANGED_FIELDS_FROM host setting + field_level_deltas_from in both audit-log envelope shapes + the settings card's disclosure banner + the gating pins] |
| **Database** | v1.2.19 | ✅ Complete | 7 schemas + token blacklist, **RLS complete on every tenant table (§17 + §21 — the P102 consent_record's org-scoped policies + the P104 breach-log's §17b pattern)**, **the §19 SECURITY DEFINER audit writer (P65 — the write surface fully closed: audit.append_event is the only INSERT path, the org derived from the audited subject; P106: the changed-field diff computed at the source)**, **the §18 scoped audit-log INSERT/SELECT policies (P64 — the forgery surface closed)**, 34 domain tables + 1 view + §15c Django framework tables (incl. core.pdpa_breach_log, the P104 s26 record; P107: its s26D notification-clock pair — assessed_notifiable_at + pdpc_due_at; P108: invoicing.document's tax_point_date — the IRAS earlier-of time-of-supply basis; P109: gst.tax_code's is_residual_input_tax + the TX-RE system seed + gst.return's apportionment block — the partial-exemption standard method; P110: the P107 upgrade block's ALTER pair to_regclass-guarded — the fresh-boot forward-reference fix, NO object/policy change) (incl. the ENABLE_ADMIN opt-in set), **NUMERIC(19,4) money** |
| **Accounting Engine** | v1.0.0 | ✅ Verified | 3/3 E2E Workflows (Lakshmi, ABC, Meridian) |
| **Banking UI** | v1.3.0 | ✅ Phase 5.5 Complete | 73 TDD tests, all 3 tabs live, reconciliation |
| **Dashboard** | v1.1.0 | ✅ Phase 4 Complete | 36 TDD tests, Redis caching; payables include PARTIALLY_PAID bills (P7/F-9) |
| **InvoiceNow** | v0.7.0 | ✅ Real transmission path (P5/C-2; credit notes P38) | send-invoicenow creates a real transmission log + queues the Celery task; status reports real log rows; retention-safe cleanup (never deletes DELIVERED/REJECTED); the detail page exposes Send-via-InvoiceNow + status badge (P7); the outbound transmittable set {SALES_INVOICE, SALES_CREDIT_NOTE} + the Celery web-process wiring (P38) |
| **Security** | v1.3.0 | ✅ P0 Hardened + P4 Cookie Auth + P7 API gates | Token rotation + blacklist, SECRET_KEY gate, rate limiting default-on, HttpOnly refresh cookie + `session_hint` evidence gate, per-status document permissions, manager-gated settings PATCHes, typed query params (400 not 500) |
| **Overall** | — | 🟢 **P0–P80 Remediated; all gates green (the zero-skip suite + the dead-seam + dead-contract + dead-settings + dead-migrations + dead-dependencies + dead-public-assets + dead-test-runner closures + the canonical-marker-backfill + sandbox-runbook-truth closures + the e2e run-stability + scratch-substrate-completeness + e2e mint-convention + canonical-profile + audit-orphan closures)** | See `docs/REMEDIATION_2026-11-21_REPORT.md`, `_P1…_P9_REPORT.md`, `docs/REMEDIATION_2026-11-22_P10_REPORT.md`, `docs/REMEDIATION_2026-11-23_P11_REPORT.md`, `docs/REMEDIATION_2026-11-23_P12_REPORT.md`, `docs/REMEDIATION_2026-11-24_P13_REPORT.md` and `docs/ledgersg-audit-report.md` |

### Latest Milestone

#### 🎉 P110 Sprint: The Contained-Backend-Stack Reliability Batch (A — the Fresh-Boot Ordering Fix; B — the Fail-Closed Initdb; C — the Marker-Gated Healthcheck; D — the Health-Check Parity; E — the Orchestrator v2.6.0; F — the Standing Gate) — 2026-12-07 (session 244)

- ✅ **P110-A (the headline): the fresh-boot ordering fix (schema v1.2.18).** The P107 upgrade block's ALTER pair on `core.pdpa_breach_log` was a FORWARD REFERENCE — the table is created in the P104 end-of-file section, so a fresh load errored at the ALTER. Invisible on the tolerant paths (plain `psql -f`, CI) but FATAL on the Docker initdb path: the official postgres entrypoint runs every initdb `.sql` through `psql -v ON_ERROR_STOP=1` under `set -Eeo pipefail` (verified against the upstream entrypoint source), and `02-test-db.sh` uses ON_ERROR_STOP itself. **Reproduced live this session on real PG 17**: the load aborts (exit 3) with 30 of 35 domain objects; the abort cascades — the test DB never created, the app-role password never set, the entrypoint dies, the restart loop then SKIPS initdb on the `PG_VERSION`-carrying volume: a silently-broken stack behind a "healthy" `pg_isready`. The fix: the pair is `to_regclass`-guarded in a DO block (fresh loads skip with a NOTICE, existing hosts still get their ALTERs — **35 objects / 117 policies UNCHANGED**). The keystone gate: a LIVE `ON_ERROR_STOP` fresh-boot load test (scratch database, the entrypoint's own contract — runnable on every PG-bearing host including this daemonless sandbox).
- ✅ **P110-B/C/D: the initdb chain fail-closed + the first-boot health race closed.** `02-test-db.sh` now VERIFIES the 35/117 pair on BOTH databases after loading (a partial schema aborts the boot loudly — the container dies instead of serving a broken stack); `03-app-role.sh` (the last init step) touches the completion marker; the compose `db` healthcheck gates on the marker AND `pg_isready` (the initdb temp server answers on its socket DURING initialization — bare `pg_isready` could mark db healthy mid-init and the api crash-looped against a half-provisioned database); `check_docker_health.py`'s database pair is env-driven (`POSTGRES_TEST_DB` parity with `02-test-db.sh` — a renamed test database is probed by name, with the self-test case).
- ✅ **P110-E: the orchestrator v2.6.0 — the AI-agent ergonomics completion.** TTY-AGNOSTIC EXEC: `db`/`manage`/`shell` pass `-it` only when a TTY exists — a piped agent session gets clean stdio instead of "the input device is not a TTY" (the documented "agents interact with the stack" contract made real); the `query [-d DB] "SQL"` one-shot psql probe (no TTY, no session); the `update` entry (ff-only `git pull` + rebuild + `up -d --wait` + the drift report — the cloud agent's one-command upgrade path, volumes KEPT); the `version` probe gains the live policy count + the schema-marker column (`gst.return.apportionment_rate` — a same-count older volume is now named); `test` mints `.docker.env` before reading it.
- ✅ **P110-F: the standing gate + the in-step pins.** `tests/security/test_docker_backend_stack_p110.py` (14 tests, RED-first — the forward-reference guard, the LIVE ON_ERROR_STOP load, the initdb verification, the marker chain, the compose healthcheck, the health-check parity, the orchestrator's six contracts); the four in-step pin updates (p103 version pin → v1.2.18, the p107 local pin, the p104 shell seam, the P108/P109 header pins); the corpus manifest 1846 → **1860** (badge 2847 → **2861**) with the six surfaces.
- ✅ **The gate (post-change)**: backend **1860 ×2** · vitest **920/920** · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy ratchet 680/823 · **e2e:full 81/81** · mobile-nav 17/17 (the FIFTIETH consecutive TailwindCSS-v4 verdict) · rls_smoke 13/13 · the corpus gate 4/4 · the env sweep zero drift. The honest limitation: no Docker daemon exists in this sandbox — the container-path claims are verified by the LIVE PG-level reproduction (the entrypoint's own ON_ERROR_STOP contract), the static gate family, and `bash -n`; the full `up && seed && smoke` on a fresh volume stays registered for a daemon-equipped host.

#### 🎉 P106 Sprint: The GL-Truth + Peppol-Identity + Audit-Diff + Cloud-Completion Batch (A — the GST GL Posting Split; B — the Peppol Participant Identity; C — the Audit-Trail Diff; D — the Small Hardening Set; E — the Docker Cloud Pair) — 2026-12-06 (session 233)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P106.md` (the two NEW independent audits — `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` + `_2.md` — validated finding-by-finding against the codebase BEFORE the plan: R1's H-03/H-02/M-01/M-05/M-06/M-07 confirmed, R2's H-04-part-1/H-05 confirmed, R2's H-03/M-04/L-01 REFUTED with file+line evidence; the baselines reproduced first: backend 1703+1 env-coupled ×2 · vitest 905/905 · the dev stack live at v1.2.13 — 35/117 probed live).

- ✅ **P106-A — the GL↔F5 posting truth (audit 1's H-01 + H-02 + M-01, all Verified-by-execution in the audit's own probe).** `journal_service.post_invoice` stops treating every purchase line's GST identically: the GST legs are split by the tax code's claimability and reverse-charge flags (through `select_related("tax_code")` — one query for the loop, the N+1 discipline). **RC lines post BOTH sides** — Dr 1600 (the claimable portion) / Dr expense (the non-claimable portion) / Cr 2600 (the FULL RC self-charge) — and **AP is credited NET only** (`total_incl − rc_gst`: the overseas supplier never charged the GST; the pre-P106 posting credited the supplier 1,090 for a 1,000-net purchase and posted NOTHING to GST Output while F5 Box 6 carried the 90). **Blocked/denied input GST** (BL/TX-E) **capitalises into the line's expense cost**, never the 1600 asset (it is not a receivable from IRAS). Purchase credit notes keep the reversal symmetry; the sales side is unchanged. **F5 Box 13 stops feeding reverse-charged purchases** (a purchase is not revenue — audit 1's M-01; the RC branch keeps the P95 Box 1/6/14 shape). The standing **GL↔F5 reconciliation invariant** (`tests/invariants/test_gl_f5_reconciliation_p106.py` — the audit's Appendix-A probe made permanent): ∑GL(1600) == Box 7 · ∑GL(2600) == Box 6 · ∑GL(1600)−∑GL(2600) == −Box 8 · AP-net · the blocked GST lands in the expense · the exactly-balanced entry (+14 backend, RED-first: 10 RED + 4 pre-green pins).
- ✅ **P106-B — the Peppol participant identity (audit 1's M-05, both defects).** The derivation is parenthesised — `org.peppol_participant_id or (f"0195:SGUEN{org.uen}" if org.uen else None)` — so an explicit participant ID SURVIVES an empty UEN (the pre-P106 precedence parsed as `(A or B) if org.uen else None` and silently discarded the operator's endpoint), and the UEN fallback renders IMDA's **0195:SGUEN<UEN>** form (re-verified this session against Peppol Directory + the SAP/IMDA guides; the unprefixed `0195:<UEN>` is not an addressable endpoint). The reference sites (the schema comment, the adapter/contact docstrings) aligned; the XML generator's ProfileID is a **server-side pin** — the caller's dict can never downgrade the document to a non-PINT profile (audit 2's H-02 cheap half; the live AP sandbox round-trip registered forward) (+5 backend).
- ✅ **P106-C — the audit-trail diff completion (audit 2's H-05, root-caused).** The SQL trigger ALWAYS computed the diff; the NULL rows came from `audit.append_event` — the SECURITY DEFINER writer every service-level emission rides — whose INSERT omitted `changed_fields` entirely (and the column had no default). **Schema v1.2.14**: the writer computes the diff from its old/new payloads (the trigger's own semantics; single-sided payloads land `'{}'`), the column gains `DEFAULT '{}' NOT NULL` through the idempotent P106c block (backfill → SET DEFAULT → SET NOT NULL — re-runnable), so the NULL class is structurally impossible (the P105 defensive `?? []` render stays as defence-in-depth). NO table/policy change: **35 objects / 117 policies UNCHANGED** (+5 backend).
- ✅ **P106-D — the small hardening set.** The CSP-report view: an 8 KB body cap (over-cap → calm 204, nothing logged) + a whitelisted field subset for the log line (never the raw attacker-controlled payload — the log-flooding/forging surface, L-01) · the org deactivate returns a bodyless 204 (RFC 9110 §9.3.5, L-02) · the invoice PDF heading map (TAX INVOICE / TAX CREDIT NOTE / TAX DEBIT NOTE; the raw enum never renders on a statutory document, L-03) · the journal serializer's EXACT balance contract (the DB boundary has been exact since v1.2.7/P96-A17; the 0.0001 tolerance waved a subquantum imbalance into a 500-class COMMIT failure — audit 2's H-04 part 1) · the rotation soak (audit 2's H-06: the rotation chain tracked end-to-end; the password-change bulk revoke kills every rotated session; revoke-during-rotation is precise) · **the F-0 session find**: the documented "blank = unset" `RATELIMIT_IP_META_KEY` contract now honoured by base.py (`or None`) — a fresh `.env` built from `.env.example` no longer trips the P101 default-keying gate (+13 backend).
- ✅ **P106-E — the Docker cloud completion (audit 1's L-04 + the operator's cloud register).** The compose api port binds **loopback by default** with the `LEDGERSG_DOCKER_API_BIND` cloud knob (the pre-P106 shape published :8000 on every interface while db/redis were loopback-only); `LEDGERSG_API_URL` (default the local stack) drives seed/smoke/health so an off-host agent operates a cloud stack without editing the script; `check_docker_health.py` proves the **ledgersg_app least-privilege posture IN-container** (the role connects; rolsuper=false, so FORCE RLS applies) and pins the **117-policy count** beside the 35 objects; `02-test-db.sh` echoes the policy count (the drift pair); the orchestrator is v2.5.0 (+7 backend the Docker cloud gates).
- ✅ **The gate (post-change)**: backend **1748P/0F/0S ×2** (1704 + 44 the P106 batch, with the F-0 env-coupled failure closed) · vitest **905/905 (113 files)** (unchanged — zero web-code changes) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 · `make lint-scripts` 0 (the P102-P105 screenshot scripts' pre-existing E501/I001 residue closed in passing) · `make format-check` 0 · mypy ratchet **673/823** (measured — the ratchet SHRANK) · **e2e:full 74/74** · mobile-nav 17/17 + translate + the agent-browser live walk (the FORTY-FOURTH consecutive sprint, no TailwindCSS v4 bug — the standalone `translate` property + `transition-property: transform, translate, visibility` probed live on the open AND closed drawer at 375px; the nav link auto-closes) · rls_smoke 13/13 as ledgersg_app · the corpus-truth gate 4/4 (**1748 · 905 · 74 · badge 2727**) · the env sweep zero drift (the two new knobs are orchestrator/compose reads, not Django settings) · the Docker gates 35/35 (static — no daemon) · the schema gates (v1.2.14 — 35/117 UNCHANGED; the §13 ladder row added).

#### 🎉 P105 Sprint: The DPO Web Console + Audit-Log Read + User-Session Read Batch (A — the Breach-Log Card; B — the Audit-Trail Read Surface; C — the User-Session Read Surface) — 2026-12-06 (session 229-follow-on)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P105.md` (validated against the codebase before execution — every finding verified live, RED 21 failed + 1 pre-green pin captured before any change; the baselines reproduced first: backend 1679 ×2 · vitest 887/887 · the dev stack live at v1.2.13 — 35 objects / 117 policies probed live). The P104 forward register's items closed in one batch. NO schema change (v1.2.13 stays — all three surfaces read existing infrastructure).

- ✅ **P105-A — the DPO web console (the breach-log card).** The P104-B breach-log API's first web consumer: the Settings "Data-breach log" card — the records list (the class / status / significant-scale badges, the ≥ 500 PDPC-duty highlight, the member read) + the log form (can_manage_org-gated: discovered_at, the s26A class, the affected count, the minimised description, the containment action) + the s26B assess dialog (the three-outcome select + the two duty stamps; the KEPT-either-way copy — a changed outcome supersedes and re-audits). The honest scope rides the card: the platform records the operator's assessment, it does NOT detect breaches (+7 vitest).
- ✅ **P105-B — the audit-log read surface (the FIRST reader of audit.event_log).** `audit_read_service.list_events` (the org-scoped newest-first read — the `-id` deterministic total order; the action + entity_table filters; the explicit org filter — defense-in-depth alongside the §17 SELECT policy; NULL-org pre-auth rows excluded by construction) + `GET /orgs/{org}/audit-log/` (AuditLogListView — IsOrgMember + can_manage_org, the governance gate: the trail carries user emails / IPs / request paths — the manager-scoped read is the honest cut) with the P24 pagination contract (?limit=N&offset=M → results/count/next/previous; limit absent = the unpaginated envelope) + the `AuditEventSerializer` (the entity triple, the actor email, changed_fields, the request context, old/new data — the trail's substance) + the web "Audit trail" card (manager-gated; the filters, the pager, the immutability copy — corrections are reversals, never edits). The schema's own §17 comment ("no API endpoint reads audit.event_log — verified") corrected in the same batch — the first reader has arrived. The sprint's TWO own findings, fixed in-sprint: (1) the trigger-written rows carry `changed_fields` NULL (246 live rows) — the card's first render crashed the settings page (the e2e proof); the defensive `(row.changed_fields ?? [])` render + the null-fixture regression pin; (2) `refresh_access_token`'s rotation minted a BARE token that stayed UNTRACKED in the outstanding list until the lazy blacklist — the sessions surface could not see the live rotated token (the is_current marker could never match) AND `_blacklist_all_user_tokens` (the password-change bulk revoke, H-05) iterates the outstanding list, so an active rotated session SURVIVED a credential change — fixed at the source with the canonical `outstand()` step (the simplejwt rotation's own registration), RED-first pinned (+10 backend · +6 vitest · +3 backend the rotation contract).
- ✅ **P105-C — the user-session read surface (the "where am I signed in" console).** `auth_service.list_sessions` (the caller's OWN outstanding refresh tokens, only the not-yet-blacklisted rows — is_current marks the live refresh cookie's jti) + `revoke_session` (blacklist exactly ONE token, idempotent-calm; the typed `session_not_found` 404 — the revoke is user-scoped by construction, a forged jti can only name one of the caller's own sessions; the typed `current_session_refused` 400 — the logout endpoint owns the current-session flow, revoking it here would leave a dead cookie + a still-valid access token) + `GET /auth/sessions/` + `DELETE /auth/sessions/{jti}/` (the auth-namespace precedent; the current marker derives from the browser's own HttpOnly refresh cookie the /api/v1/auth/ path already receives) + the web "Sessions" card (the current device marked, no revoke on the current row, the per-device sign-out confirm dialog, the typed refusal surfaces inline) (+12 backend · +5 vitest).
- ✅ **The gate (post-change)**: backend **1704P/0F/0S ×2** (1679 + 25 the P105 batch incl. the rotation contract) · vitest **905/905 (113 files)** (887 + 18 the P105 web batch) · tsc 0 · eslint 0/0 (1 warning, pre-existing) · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet **675/823** (measured; the tier conventions, the P102-P104 precedent) · **e2e:full 74/74** · mobile-nav 17/17 + translate + the agent-browser live walk (the FORTY-THIRD consecutive sprint, no TailwindCSS v4 bug — the standalone `translate` property + `transition-property: transform, translate, visibility` probed live on the open AND closed drawer; the nav link auto-closes) · rls_smoke 13/13 as ledgersg_app · the corpus-truth gate 4/4 (**1704 · 905 · 74 · badge 2683**) · the env sweep zero drift (zero new knobs — all three surfaces are permission-gated reads) · the Docker gates 28/28 (static — no daemon) · the schema gates (v1.2.13 UNCHANGED — 35/117).

#### 🎉 P104 Sprint: The Admin-Unlock + Breach-Log + Re-Send + Docker-Ops Batch (A — the Admin Unlock Console + the Roster Lock State; B — the PDPA s26 Breach-Notification Log; C — the Web Re-Send Surface; D — the Docker Ops Completion) — 2026-12-06 (session 228-follow-on)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P104.md` (validated against the codebase before execution — every finding verified live, RED 30 failed + 1 pre-green pin captured before any change; M-01 verified CLOSED as already-P96, L-01's digest pins verified already-P95). The P103 forward register's items closed in one batch.

- ✅ **P104-A — the admin unlock console.** `auth_service.unlock_member_account()` + `POST /orgs/{org}/members/{membership}/unlock/` (can_manage_users-gated): clears the target's `locked_until` + resets `failed_login_attempts` (a LIVE or EXPIRED lock — idempotent-calm), emits the `ACCOUNT_UNLOCKED` audit row on the core.app_user auth shape (the P101 emission precedent), and REFUSES the self-unlock (the typed `self_unlock_refused` — the lockout is the credential-stuffing defense; a self-unlock through an authenticated session is a lower bar than the login gate). The roster's `MembershipSerializer` gains `user_locked` / `user_locked_until` (the affordance is state-derived), and the web members card renders the Locked badge + the honest Unlock confirm dialog (the credential-stuffing copy) + the state-derived Unlock button (+5 vitest; the e2e journey surface stays API-level like the P103 ack-ingest precedent).
- ✅ **P104-B — the PDPA s26 breach-notification log.** `core.pdpa_breach_log` (schema v1.2.13, the consent_record precedent; §17b-pattern RLS; the discovery clock, the five s26A classes, the significant-scale `affected_count` [the ≥ 500 PDPC test], the three-outcome s26B assessment, the two duty stamps, the OPEN/ASSESSED/CLOSED lifecycle — the record KEPT either way) + `breach_log_service` (`log_breach` mints OPEN + `PDPA_BREACH_LOGGED`; `assess_breach` stamps the outcome — a CHANGED outcome supersedes and re-audits `PDPA_BREACH_UPDATED`, the P103 ack-ingest doctrine) + `POST/GET /orgs/{org}/pdpa/breach-log/` + `PATCH /orgs/{org}/pdpa/breach-log/{id}/` (can_manage_org-gated write — the DPO-operator console; the platform records the operator's assessment, it does NOT detect breaches — the honest scope) + the entity whitelist admits `('core','pdpa_breach_log')` + the retention matrix's §1 inventory row + row 7b + the standing p104 gate. The DPO web console is registered forward (the ack-ingest precedent: operator/API surface first).
- ✅ **P104-C — the web re-send surface.** The verify-email landing's failed state RETIRES the false "Sign in and request one from your profile" affordance (the profile has no such control) for the honest inline re-send form: the email input + the Re-send button → `POST /auth/verify-email/` → the always-calm 200 copy rendered verbatim — no registered/unregistered distinction in ANY state (success, typed error, network error; +5 vitest).
- ✅ **P104-D — the Docker ops completion (the agent-consumable verification path).** The orchestrator's NEW `test` subcommand: the contained pytest suite — a throw-away api container (`docker compose run --rm` auto-starts db+redis), the dev group installed in the throw-away layer (the lean production image stays dev-dep-free), `DB_NAME=test_ledgersg_dev` (the P62 doctrine — the anchor's dev DB is never the pytest target) + `DB_USER=ledgersg` (the suite's own posture; the app role force-RLSes every write). The NEW `shell` subcommand: the interactive bash path into the running api container. `check_docker_health.py`'s expected count moves 34 → 35 (the stale-volume drift detector rides the same constant) + the standing p104 gate pins both entries. Compose/02-test-db.sh unchanged (the P98 shape is the purpose-built one — frontend apps/web deliberately excluded).
- ✅ **The gate (post-change)**: backend **1679P/0F/0S ×2** (1642 + 31 the P104 batch + 6 the Docker gate) · vitest **887/887 (110 files)** (877 + 10 the P104 web batch) · tsc 0 · eslint 0/0 (1 warning, pre-existing) · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet **665/823** (measured; the new service/views follow their tiers' existing untyped conventions) · **e2e:full 74/74** · mobile-nav 17/17 + translate + the agent-browser live walk (the FORTY-SECOND consecutive sprint, no TailwindCSS v4 bug — the standalone `translate` property + `transition-property: transform, translate, visibility` probed live on the open AND closed drawer) · rls_smoke 13/13 as ledgersg_app · the corpus-truth gate 4/4 (**1679 · 887 · 74 · badge 2640**) · the env sweep zero drift (zero new knobs — the PDPC significant-scale floor is a service constant) · the schema gates (v1.2.13 header + changelog + the DEPLOYMENT §13 ladder row + the §4 count 35/117).

#### 🎉 P103 Sprint: The IRAS-Ack Reconciliation + Retention-Completion + Schema-Hygiene Batch (M-08 — the Ack Ingest, the Exception Queue, the SLA Sweep; M-07 — the Matrix's Financial Rows + the Hash-Anchored Export; M-06 — the Dead-DDL Removal + the Single-Source Drift Gate) — 2026-12-06 (session 226-follow-on)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P103.md` (validated against the codebase before execution — every finding verified live, RED 23 failed + 4 pre-green pins captured before any change). The audits' forward register's top three M-class items closed in one batch + the F-13 third-rail re-registered.

- ✅ **P103-M1 (M-06) — the schema single-source hygiene.** The two dead duplicate policy blocks REMOVED: §12's organisation special-case (the unhardened four-policy set §17 always dropped-and-recreated in the P95/A04 hardened form — dead weight on every fresh load) and §18's byte-identical re-creation of §17f's event_log SELECT+INSERT pair (the section stays as the scoping rationale; §19's writer lifecycle unchanged). The end-state on a fresh load is IDENTICAL — 34 domain objects / 113 policies, verified by reload before and after. The NEW standing single-source gate `tests/security/test_schema_rls_generator_drift_p103.py` (8 tests): one `CREATE POLICY` per (name, table) across the whole file (the dead-duplicate class structurally impossible), the §12 generator's VALUES list disjoint from the hand-written policy targets (a table is either generated or hand-written), every live org_id table RLS-enabled+forced+policed (the "missed both sources" class fails the suite), and the two action-CHECK word lists (§9's fresh-load form + the accumulated re-add block) pinned EQUAL — vocabulary drift fails the suite.
- ✅ **P103-M2 (M-07) — the retention completion + the hash-anchored export.** The matrix's NEW §2b: the platform-wide financial schedule (the journal/GST/banking/document/Peppol-evidence classes under the IRAS 5-year floor, the framework tables as transient machinery, the operator's ack-SLA reconciliation duty row) — pinned by the extended pdpa-doc truth gate. The subject-access export's NEW integrity block: the SHA-256 digest of the canonical `subjects` JSON rides the response AND the append-only `DATA_EXPORT` audit row (the 5-year immutable trail IS the tamper evidence); the public `verify_subject_access_export()` is the later-dispute check; the stranger's export digests its empty list (the always-calm shape holds). The web PrivacyCard shows the digest line (+2 vitest).
- ✅ **P103-M3 (M-08) — the IRAS ack reconciliation (the operational half).** `POST /orgs/{org}/peppol/acks/` (manager-gated, typed serializer): the reference is `peppol_message_id` OR `iras_submission_id` (both may ride one payload — the message id is the lookup, the IRAS reference the stamp; cross-wired pairs resolving to different logs are the typed `ack_reference_conflict`); ACCEPTED lands DELIVERED / REJECTED lands REJECTED; `mlr_status` + `mlr_received_at` + `iras_submission_id` stamped (the column's first-ever writer); the re-ingest is idempotent-calm (`idempotent: true`, no second audit row); a changed decision supersedes; the unknown reference is the calm 404 `ack_not_found`. `GET /orgs/{org}/peppol/exception-queue/`: the live-derived three classes — `ACK_OVERDUE` (DELIVERED un-acked past the 3-day SLA), `STUCK_TRANSMITTING` (in-flight past 24h), `REJECTED_UNACTIONED` — every entry with `age_days`, the reconciled row leaves the queue. The `sweep_ack_overdue` beat task — the FIFTH seed (`peppol-ack-sla-sweep`), the daily per-org SLA alert; the `PEPPOL_ACK` audit word admitted on the transmission log's own org-bearing row (append_event's entity whitelist gains `('gst','peppol_transmission_log')`).
- ✅ **P103-M4 (F-13) — re-registered.** The git-lfs / archive-branch / skills-submodule decisions stay the operator's own (the P81 doctrine, unchanged).
- ✅ **The gate (post-change)**: backend **1642P/0F/0S ×2** (1611 + 31 the P103 batch) · vitest **877/877 (108 files)** (875 + 2 the digest pair) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet **651/823** (measured; the new service/views/serializers follow their tiers' existing untyped conventions) · **e2e:full 74/74** · mobile-nav 17/17 + translate (the FORTY-FIRST consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4 (**1642 · 877 · 74 · badge 2593**) · the env sweep zero drift (the SLA floors are service constants, deliberately NOT env knobs) · the schema gates (v1.2.12 header + changelog + the DEPLOYMENT §13 ladder row; the §4 count 34/113 UNCHANGED — the DDL is pure hygiene).

#### 🎉 P102 Sprint: The PDPA Batch (M-03 — Consent Records, the DNC Clearance Seam, the Subject-Access Export, the Retention-Floor-Aware Erasure, the Role-Based PII Masking, the Retention Matrix + the Token Purge) — 2026-12-06 (session 225)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P102.md` (validated against the codebase before execution — the audit finding re-verified at every layer [the word "PDPA" appeared in exactly ONE production file pre-sprint: the bank serializer's NRIC-masking docstring], the blast radius measured BEFORE the change [no existing test pins the contact email/phone read shape; the e2e Viewer flows are members-surface, not contacts; the per-run credentials are the substrate Owner], TDD RED-first — 28 RED + 1 pre-green pin → 29 GREEN). This sprint ran on the **surviving-stack re-entry** (the baseline pytest 1575 ×2 reproduced exactly before any change).

- ✅ **P102-M1 (the headline): the PDPA surface — schema v1.2.11.** `core.consent_record` lands (one live MARKETING consent per (contact, purpose, channel) — a fresh grant supersedes the predecessor, a withdrawal stamps the row; the partial unique index backstops the race; §21 org-scoped RLS). `invoicing.contact` gains `do_not_contact` (the org-side DNC suppression list); `core.role` gains `can_view_contact_pii` (FALSE for the Viewer system seed — the read-only reports role reads masked email/phone/fax, the write path rejects masked echoes [the H-04b doctrine]); the audit vocabulary admits `CONSENT_GRANT` / `CONSENT_WITHDRAW` / `DATA_EXPORT` / `DATA_ERASE` on the two new whitelisted entities. The M-03 gap — no consent/DNC records, no subject-access export, no masking policy, no retention schedule while contacts hold names, emails, addresses, UENs — is closed at every layer.
- ✅ **P102-M2: the subject-rights endpoints.** `POST /contacts/{id}/consents/` (+ the withdraw + the list) — the consent-obligation seam; `GET /contacts/{id}/marketing-clearance/?channel=` — the DNC clearance probe (cleared ONLY with a live consent AND the suppression flag unset; the typed reasons `consent_missing` / `do_not_contact` name the blocking gate); `POST /pdpa/subject-access/` — the always-calm export (can_export_data-gated; POST never GET so the identifier never lands in a URL; a stranger's email returns the same 200 with an empty subject set — no enumeration); `POST /contacts/{id}/erase/` — the retention-floor-aware erasure (the PII redacted, name → `Anonymised <id8>`, consents withdrawn en bloc; the IRAS 5-year floor keeps uen/gst_reg/peppol_id and every anchored financial row; the DATA_ERASE audit row carries the redacted field LIST, never the values).
- ✅ **P102-M3: the retention matrix + the first enforced row.** `docs/PDPA_RETENTION_MATRIX.md` (the inventory + the retention/erasure schedule + the operator's DNC/DPO/breach duties) — pinned to the schema by the NEW standing gate `tests/security/test_pdpa_doc_truth_p102.py`. The first enforced purpose-expiry row: `core.purge_expired_pdpa_tokens` (the SECURITY DEFINER purge + the daily `pdpa-token-purge` beat task) deletes capability-token rows expired more than 30 days past — the P101 tables retained dead rows forever pre-P102.
- ✅ **P102-M4: the web surface.** The contacts page's data-subject dialog (the consent channel toggles, the do-not-contact switch, the two-step erasure with the IRAS-floor disclosure); the Settings "Data & privacy" card (the subject-access export with the JSON download); `common/masking.py` centralises the H-04b NRIC mask + `mask_email`/`mask_phone`.
- ✅ **The gate (post-change)**: backend **1611P/0F/0S ×2** (1575 + 29 the PDPA batch + 7 the pdpa-doc truth gate) · vitest **875/875 (108 files)** (865 + 10 the P102 web batch) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet **639/823** (+35 measured after the in-sprint views fix — the new service/views/serializers follow their tiers' existing untyped conventions) · **e2e:full 74/74 under the per-run generated credentials** (70 + the pdpa spec's 4 journeys) · mobile-nav 17/17 + translate (the FORTIETH consecutive sprint, no TailwindCSS v4 bug) · rls_smoke 13/13 as `ledgersg_app` · the corpus-truth gate 4/4 (**1611 · 875 · 74 · badge 2560**) · the env sweep zero drift (NO new knobs — the PDPA budgets are settings values, the purge grace a service constant) · the Docker four-piece (check_docker_health 33 → 34 + the 02-test-db.sh version echo + the orchestrator's `version` subcommand — the stale-volume drift detector) · the schema gates (v1.2.11 header + changelog + the DEPLOYMENT §13 ladder row + the §4 count 33 → 34) · screenshots (the session block) pixel-verified.

#### 🎉 P101 Sprint: The Account-Security Batch (A14 — Password Reset, Email Verification, Account Lockout, the Rate-Limit Keying Fix) — 2026-12-06 (session 223)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P101.md` (validated against the codebase before execution — the audit finding re-verified at every layer, the blast radius measured BEFORE the change [zero pytest failed-login loops; the e2e wrong-password spec does ONE attempt against the demo user; the register-page pin is a pin-share], TDD RED-first — 26 RED + 2 pre-green pins → 28 GREEN). This sprint ran on the **surviving-stack re-entry** (the baseline pytest 1547 ×2 reproduced exactly before any change).

- ✅ **P101-M1 (the headline): the password-reset flow — schema v1.2.10.** `POST /api/v1/auth/password-reset/` is ALWAYS-CALM (the identical 200 for registered and unregistered emails — no user enumeration); the single-use 30-minute token is the P89 email_invitation pattern exactly (the sha256-hashed capability row in `core.password_reset_token`, the raw token delivered by email ONLY — never in any API payload, one live token per user — a fresh request revokes the predecessor). The confirm changes the password, stamps `password_changed_at`, **revokes every outstanding refresh token** (the H-05 doctrine — a reset after suspected compromise leaves no attacker session alive) and clears the lockout state. The login page's "Forgot password?" link — removed truthfully by P10/H-2 while no reset endpoint existed — is RESTORED, with the `/forgot-password` + `/reset-password` pages closing the registered frontend debt.
- ✅ **P101-M2: the email-verification soft-flag + the account lockout.** Registration mints the first verification email (the response shape unchanged — ADDITIVE value only); the confirm stamps `core.app_user.email_verified_at`; `/me` carries `email_verified` (login and register-returns-tokens unchanged by design). The lockout: five consecutive failed logins lock the account for fifteen minutes (the typed `account_locked` error carrying the minutes); a success or a lock expiry resets the window; the lock emits the `ACCOUNT_LOCKED` audit row. The audit vocabulary extends (the P11 LOGIN/LOGOUT precedent): `PASSWORD_RESET` / `EMAIL_VERIFIED` / `ACCOUNT_LOCKED` on the append_event auth shape.
- ✅ **P101-M3: the rate-limit keying fix.** `RATELIMIT_IP_META_KEY` is the documented knob (django-ratelimit consults it natively) with the rightmost-XFF trusted-proxy resolver (`common/ratelimit.py` — the entry YOUR proxy observed, never the client-supplied first element); the default stays REMOTE_ADDR (spoof-resistant — pinned by test: an XFF header is ignored). The three new endpoints carry their own rate knobs (production 5/hour reset, 10/hour confirm, 5/hour verify; development raised for the e2e budget).
- ✅ **The gate (post-change)**: backend **1575P/0F/0S ×2** (1547 + 28 the account-security batch) · vitest **865/865** (849 + 16 the P101 auth-page batch) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet **604/823** (+9 measured — the new serializers follow the file's own untyped convention) · **e2e:full 70/70 under the per-run generated credentials** (63 + the password-reset spec's 7 journeys: the link, the calm copy, the full reset round-trip through the browser login, the replay refusal, the supersede contract, the verify-email journey, the lockout alert) · mobile-nav 17/17 + translate (the THIRTY-NINTH consecutive sprint, no TailwindCSS v4 bug) · rls_smoke 13/13 as `ledgersg_app` · the corpus-truth gate 4/4 (**1575 · 865 · 70 · badge 2510**) · the env sweep zero drift · build:server + prod-CSP 5/5 · screenshots (the session block) pixel-verified.

#### 🎉 P100 Sprint: The Number-at-Approval Batch (A18 — the Legal Number Lands at APPROVAL) — 2026-12-06 (session 220/221)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P100.md` (validated against the codebase before execution — the audit finding re-verified at every layer, the blast radius measured BEFORE the change [the quote pins sit on the non-fiscal carve-out; the converted-invoice/credit-note-original pins sit on APPROVED documents], TDD RED-first). This sprint ran on the **surviving-stack re-entry** (PG 17, Redis, both dev servers — the baseline pytest 1536 ×2 reproduced exactly before any change).

- ✅ **P100-M1 (the headline): the legal document number moves from DRAFT creation to APPROVAL — schema v1.2.9.** Pre-P100, `create_document` consumed a legal sequence number for a DRAFT row — an abandoned draft left a permanent, unexplainable gap in the issued series (IRAS expects tax invoices serially numbered with gaps explainable; the audit's own fix: "allocate the legal number on approval; keep a draft reference separate"). Now: the six FISCAL types (invoices/credit notes/debit notes, sales + purchase) carry a non-legal `DRAFT-<hex12>` reference at creation (derived from the document's own id, consuming NOTHING from the sequence), and the approval transition (`approve_document` + the generic status transition) allocates the legal number under the row lock, BEFORE the journal posting — the entry narration carries it. QUOTES and PURCHASE ORDERS keep creation-time numbering (their number IS the customer-facing identifier by design — `QT-00001` arrives at creation, as before). The DB enforces it: `chk_document_number_allocation` on `invoicing.document` (type-aware, status-gated; SENT/VOID accept both histories — the pre-approval reference population and the post-approval InvoiceNow-transmitted population); the existing-database ALTER path renumbers legacy DRAFT rows to references (their old numbers were never LEGALLY issued) and never rewinds the sequence counters.
- ✅ **P100-M2: the payment allocator's honest gate.** A SENT document still carrying its pre-approval reference is refused with the typed "not yet issued" error — money settles only against issued documents (the pre-P100 world held this by construction; every SENT then carried its creation-time number). The gap thesis pinned end-to-end: two drafts, one abandoned, one approved → the issued series is gap-free.
- ✅ **The gate (post-change)**: backend **1547P/0F/0S ×2** (1536 + 11) · vitest **849/849** (unchanged — zero web-code changes: the number renders as a string on every existing surface) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet **595/823 flat** · **e2e:full 63/63 under the per-run generated credentials** (the INV/QT pins held exactly as the blast-radius measurement predicted; the measurement's blind spot — the credit-notes spec's `CN-\d+` journey pins — was found by the first run and corrected to the reference contract in four places) · mobile-nav 17/17 + translate (the THIRTY-EIGHTH consecutive sprint, no TailwindCSS v4 bug) · rls_smoke 13/13 as `ledgersg_app` · the corpus-truth gate 4/4 (**1547 · 849 · 63 · badge 2459**) · the env sweep zero drift · build:server + prod-CSP 5/5 · 8 screenshots (856-863) pixel-verified.

#### 🎉 P99 Sprint: The F5 Completion Batch (A11 — the Boxes 16–21 + the Whole-Dollar Filing Presentation; L-04 — the Per-Run E2E Credentials) — 2026-12-06 (session 218/219)

Source: `docs/REMEDIATION_PLAN_2026-12-06_P99.md` (validated against the codebase before execution — the register items re-verified in code, the statutory box semantics corroborated against the IRAS myTax F5 help surface + the ABSS/NetSuite/Xero box tables, TDD RED-first). This sprint ran on the **surviving-stack re-entry** (PG 17, Redis, both dev servers, the venv, node_modules — the demo substrate reloaded after the recycle; pytest 1526 ×2 reproduced exactly before any change).

- ✅ **P99-M1 (the headline): the current IRAS F5 form's Boxes 16–21 — schema v1.2.8.** `gst.return` gains six typed columns (the LVG pair 16/17, the derived pair 18=box8 / 20=box18+box19, the manual deferred-import pair 19/21), the status-gated CHECKs `chk_box18_net`/`chk_box20_total` beside the box4/box8 pair, the existing-database ALTER path, and the `gst.compute_f5_return` INSERT extended to write the derived pair. The compute/filing contracts: `generate_f5` WRITES box18/box20 (leaving them at the column default violates the CHECKs at COMPUTED); `file_return` recomputes them after any box19 override; the four manual boxes (16/17/19/21) join the H-12 filing allow-list — the A11 evidence capture — while the derived pair stays filer-unsettable (400 invalid box name). The serializer's `boxes` payload carries all 21 keys (ADDITIVE) plus the NEW `filing_amounts` — the whole-dollar FILING presentation (the IRAS F7-concession practice: non-tax value boxes 1,2,3,5,13,14,15,16,17,21 drop cents toward zero; tax boxes keep exact figures). The web reports panel renders the full 21-box form. Pinned RED-first by `tests/invariants/test_f5_boxes_16_21_p99.py` (10 tests: the schema shape, the compute contract, the SQL function's INSERT, the CHECK bite, the filing path with evidence, the allow-list refusal, the 21-key payload, the whole-dollar edges).
- ✅ **P99-M2: L-04 closed — the per-run E2E credentials.** `npm run test:e2e:full` runs through the runner (`apps/web/scripts/e2e-full-runner.mjs`): a per-run email/password/UEN minted (never written anywhere), the §9 substrate bootstrapped under them (a fresh user + org + full data per run — the org-UEN collision the runner's unique-UEN mint solves), the suite run serially, and the session's refresh token BLACKLISTED at teardown (`auth/logout/`). The specs' hardcoded demo fallback is RETIRED through the `e2e/creds.ts` seam — a missing pair is a visible error, never a silent demo login; the vitest trio pins the seam.
- ✅ **The gate (post-change)**: backend **1536P/0F/0S ×2** (1526 + 10) · vitest **849/849 (102 files)** (845 + 4) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 (the P98 Docker-gate file's pre-existing drift found and fixed) · mypy ratchet **595/823 flat** (the +1 the new serializer method introduced — the missing type parameter — fixed in-sprint) · **e2e:full 63/63 under the per-run generated credentials** · mobile-nav 17/17 + translate (the THIRTY-SEVENTH consecutive sprint, no TailwindCSS v4 bug) · rls_smoke 13/13 as `ledgersg_app` · the corpus-truth gate 4/4 (**1536 · 849 · 63 = 15+48 · badge 2448**) · the env sweep zero drift · build:server + prod-CSP 5/5 · 8 screenshots (848-855) pixel-verified.
- ✅ **The substrate's false-OK class closed**: step 5's count guard now COMPUTES a pre-existing DRAFT return (the interrupted-run residue the P50 comment itself names — "F5 return OK" over an uncomputed substrate) instead of skipping it.

#### 🎉 P94 Sprint: The Contained Backend Stack, Completed (Worker + Beat, the Anchors, the Restart Policies, the Agent Ergonomics) — 2026-12-04 (session 207/208)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P94.md` (validated against the codebase before execution — the four P93 surfaces re-audited, the RED preconditions verified, TDD RED-first). This sprint ran on the **surviving-stack path** with every P93 baseline number reproduced before any change — ZERO drift (pytest 1418 ×2 · vitest 845 · tsc 0 · eslint 0/0 · ruff 0 · mypy 596 · the p83 probe 9/9 · the env sweep zero-drift · mobile-nav 17/17) — no live product defect. NO Docker daemon exists in the authoring sandbox: the P93 honesty continues.

- ✅ **P94-M1 (the headline): the celery serving pair completed.** `CELERY_BEAT_SCHEDULER` pins the DatabaseScheduler and DEPLOYMENT §10 documents worker + beat — the P93 compose shipped the worker only. The compose gains the **beat** service (the scheduler inherited, never overridden; depends_on db healthy) — the contained stack now matches the documented deployment shape.
- ✅ **P94-M2: the env defined ONCE.** The P93 api/celery env blocks were line-identical copies (a third would have arrived with beat). The `x-backend-env` YAML anchor carries them; the P94 gate pins the deduplication statically (no literal credential lines in the service blocks) AND proves the anchor resolves (the parsed env carries the full contract for all three services).
- ✅ **P94-M3: restart policies.** `restart: unless-stopped` on every service — a crash or host reboot no longer leaves the stack down; a deliberate `down` still sticks.
- ✅ **P94-M4: the orchestrator's agent ergonomics.** `backend_api_service_docker.sh` v2.1.0: `reinit` (the down -v re-provision footgun made deliberate — one named command), `db [database]` (the psql exec into ledgersg_db the docs teach), and `SMOKE_EMAIL`/`SMOKE_PASSWORD` env overrides with the canonical demo defaults (no hardcoded credential literal).
- ✅ **P94-M5: the initdb guard.** `docker-initdb/02-test-db.sh` fails fast with a clear message when the schema file is not mounted, and echoes the both-database landing (visible in `docker compose logs db`).
- ✅ **P97-M6: the P97 suite + the manifest move.** 15 new tests across 3 files (TDD RED-first — the AP egress seam, the import dedupe, the CSP enforcing flip) + the registered `ruff format` sweep as its own mechanical commit. The corpus manifest MOVES (backend **1496 → 1511**, badge **2404 → 2419**; the six surfaces in the same batch; `make format-check` **213 → 0**).
- ✅ **P97-M5: the CSP enforcing flip (A20).** The production profile ENFORCES the same directive set base ships report-only (`CONTENT_SECURITY_POLICY` — the report-only era is over); dev/testing keep the migration posture; the `prod-csp-smoke.js` gate stands.
- ✅ **P97-M4: the import dedupe (H-03's remainder).** The CSV row identity is (account, date, amount, **reference**) — the bank's own reference (the pre-P97 description key wrongly skipped same-day same-amount rows with distinct references and wrongly imported re-exports with edited narratives); reference-less exports keep the description fallback; every skipped duplicate is REPORTED (`duplicates[]`), never silently absorbed.
- ✅ **P97-M3: the AP URL allow-list (H-02's egress half).** The transmission egress only ever contacts the documented Access Point hosts (`AP_URL_ALLOWLIST`, settings-driven) — a stored wrong or hostile URL is refused at the adapter construction (fail closed).
- ✅ **P97-M2: the AP-secret envelope (A15).** `access_point_api_key` is SEALED at every write (a Fernet envelope, `enc:`-prefixed — the schema's own "should be encrypted at application level" comment finally honored) and UNSEALED at the egress moment; legacy plaintext rows keep transmitting (the passthrough); a rotated key fails closed. `cryptography==51.0.1` joins the pins (mapped in the no-dead-dependencies convention).
- ✅ **P97-M1 (the registered mechanical batch): the `ruff format` sweep.** 220 files at line-length 100 as its OWN commit (`b0314e10`) — never mixed with semantic work (the P96 register's own rule); the full suite re-run green proving neutrality; `make format-check` goes 213-pending → 0.
- ✅ **P96-M7: the P96 suite + the manifest move.** 29 new tests across 7 files (TDD RED-first — the resolve_rate seam, the exact balance + the rounding line, the role hierarchy, the membership audit trail, the PDF line rate, the settings hygiene, the sequence concurrency proof). The corpus manifest MOVES (backend **1467 → 1496**, badge **2375 → 2404**; the six surfaces in the same commit).
- ✅ **P96-M6: the settings hygiene trio (M-01/L-02/L-05).** Base settings carry NO SECRET_KEY default (fail fast; the dev/testing profiles set their own explicit throwaway keys); the testing CORS is an explicit localhost origin list (never allow-all); the dev ALLOWED_HOSTS wildcard is gone.
- ✅ **P96-M5: the document-sequence concurrency proof (M-05).** `core.get_next_document_number` was traced as ALREADY atomic (SELECT … FOR UPDATE + the increment in one plpgsql call); the new stress test PINS it — 8 threads × 25 allocations produce 200 unique, contiguous numbers.
- ✅ **P96-M4: the per-line GST rate on the tax-invoice PDF (A16).** The line table's Tax cell renders the code AND the rate (`SR (9%)` / `ZR (0%)`) plus the per-line GST amount column — Reg 11 mixed-rate evidence.
- ✅ **P96-M3: the membership audit trail (A13).** Every invite/accept/revoke/role-change (and the email-invitation grant/claim) lands in the immutable `audit.event_log` through the SECURITY DEFINER writer — schema v1.2.7 whitelists `core.user_organisation` + `core.email_invitation` (the audited rows carry org_id).
- ✅ **P96-M2: the actor-hierarchy guards (A09).** The membership mutations receive the acting member and enforce the rank contract — only an Owner assigns/revokes the Owner role, nobody assigns above their own rank, nobody changes a member who outranks them (the hostile-takeover scenario closed; 400 `role_hierarchy`).
- ✅ **P96-M1 (the headline): the historical-rate truth (A10/H-01) + the exact balance (A17).** `TaxCodeService.resolve_rate(org, code_row, date)` is the ONE `(code, date) → rate` seam (the dated row is the only rate source — mirrors `gst.calculate`'s SQL semantics); the gst calculate endpoint resolves code-carrying lines server-side (a client rate disagreeing with the resolution is 400 `rate_mismatch`; an out-of-force code is 400 `tax_code_not_effective`); the credit-note cap estimator routes through the same seam. Schema **v1.2.7**: `journal.validate_balance` goes EXACT — the 0.0001 tolerance (which waved a 100.0001/100.0000 entry through, and REJECTED bigger multi-line FX residues at commit) is replaced by the explicit rounding line on the seeded **6990 Rounding Difference** account.
- ✅ **P95-M1 (the headline): the least-privilege contained stack (audit A05).** The api/celery/beat services connect as **`ledgersg_app`** (the §15 least-privilege role — the superuser never serves; FORCE RLS is live inside the container path), infrastructure ports (5432/6379) bind **loopback-only**, **Redis requires authentication**, `DEBUG` defaults to off and `SECRET_KEY` is env-required (the orchestrator's `up` mints a git-ignored `.docker.env`), and every image is **digest-pinned** (L-01). New `docker-initdb/03-app-role.sh` provisions the serving role's password on first boot; the orchestrator is v2.2.0.
- ✅ **P95-M2: the beat container can actually boot (this session's own finding).** The schema's §15c deliberately omitted the `django_celery_beat` tables — but the P94 compose added the beat service with the pinned DatabaseScheduler, which reads its models at boot: the beat container crash-looped on a fresh volume. Schema **v1.2.6** §15c provisions the full table set (rendered from the pinned package's own migrations via `sqlmigrate` + `pg_dump`), granted to `ledgersg_app`.
- ✅ **P95-M3: the statutory-currency truth (audits A01/A02).** `get_f5_box_amounts` aggregates the SGD base columns — never the document-currency amounts; reverse-charge purchases now feed **Boxes 1/6/14** (IRAS: the Box 14 value is included in Box 1; the RC output tax is accounted in Box 6).
- ✅ **P95-M4: the PINT-SG identity (audit A03).** `ProfileID = urn:peppol:bis:billing`; the tax-category map carries the Singapore code list (SR/ZR/ESN33/OS/SRRC…), `RS → SRRC` (never the EU intra-community `K`); unknown codes fail closed; the rate stays a Decimal (A19).
- ✅ **P95-M5: the RLS fail-closed repair (audit A04) + the immutability completion (A08).** The three tenant-root NULL-context read-all policies became membership/org-context based, and the middleware sets `app.current_user_id` early (before the membership verification, on every authenticated request); behavioral tests connect as `ledgersg_app` and prove NULL-context reads return ZERO rows. `journal.prevent_mutation` pins the FULL header and the is_reversed/reversed_by pair may only transition through the entry's OWN reversal (the `reversal_of` linkage, previously never written, now is).
- ✅ **P95-M6: the FX pair + the guard + the dereg column (A06/A07/A05-code/A12/A19).** The journal-line rate keeps SIX decimals (`rate()`); the FX invoice PDF shows the document-currency total + the SGD GST + the exchange rate; the production settings refuse to boot on a superuser/BYPASSRLS runtime role (`check_runtime_db_role` — the compose's own pre-runserver gate); `core.organisation.gst_dereg_date` makes the dead post-deregistration guard live.
- ✅ **P95-M7: the standing P95 gate + the audit-remediation suite.** `test_docker_backend_stack_p95.py` (6 tests, RED-first) + 44 new tests across 8 files. The corpus manifest MOVES (backend **1423 → 1467**, badge **2331 → 2375**).
- ✅ **P94-M6: the standing P94 gate** (`test_docker_backend_stack_p94.py` — 5 tests RED-first; the P93 gate's service-set constant moves with the truth — the living-contract convention). The corpus manifest MOVES (backend **1418 → 1423**, badge **2326 → 2331**; the six surfaces in the same commit).
- ✅ **The register (the ninth sweep):** the SECURITY DEFINER read functions still honestly unmotivated; F-13 third-rail untouched; the live Docker build-and-boot proof registered for a daemon-equipped host.
- ✅ **The gate (post-change)**: backend **1423P/0F/0S ×2** · vitest **845/845 (101 files)** (unchanged) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy **596/823** (the ratchet holds) · **e2e:full 63/63** (unchanged) · mobile-nav 17/17 + translate (the THIRTY-FIRST consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4 (**1423 · 845 · 63 = 15+48 · badge 2331**) · the P94 gate 5/5 · the P93 gate 5/5 · the brief gate 4/4 · the schema-doc gate 4/4 · the p83 probe 9/9 · the env sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots (768-775) pixel-verified via the canonical pair.

#### 🎉 P93 Sprint: The Contained Backend Stack (the Docker Path Made Whole) — 2026-12-04 (session 205/206)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P93.md` (validated against the codebase before execution — the four Docker surfaces read in full, the RED preconditions verified, TDD RED-first). This sprint ran on the **surviving-stack path** with every P92 baseline number reproduced before any change — ZERO drift (pytest 1413 ×2 · vitest 845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0 · mypy 596 · the p83 probe 9/9 · the env sweep zero-drift · mobile-nav 17/17) — no live product defect. NO Docker daemon exists in the authoring sandbox: the verification is the standing static/stack gate (the P11 honesty, updated).

- ✅ **P93-M1 (the headline): the contained backend stack.** `apps/backend/docker-compose.yml` now serves PostgreSQL with **BOTH dev databases** (`ledgersg_dev` AND `test_ledgersg_dev` — the schema loads via the initdb hook and the NEW `docker-initdb/02-test-db.sh` bootstraps the test database with the SAME `database_schema.sql`, the P62 both-databases doctrine restored on the container path), Redis, the Django API and the celery worker — the frontend `apps/web` excluded by design.
- ✅ **P93-M2: the orchestration script is the compose wrapper it was named to be.** `backend_api_service_docker.sh` v2.0.0 (the v1.0.0 file managed a bare-metal `/opt/venv` service without invoking docker once): `up` (`docker compose up -d --wait`), `down`, `restart`, `status`, `logs`, `health` (delegates to the health check), `smoke` (health 200 + the demo-credential login roundtrip), `help`; the same 0/1/2 exit contract (2 = daemonless SKIP).
- ✅ **P93-M3: the health check is a real four-service sweep.** `tests/check_docker_health.py` verifies the db + redis + api + celery containers AND the API's own `/api/v1/health/` over HTTP, degrades to exit 2 with a clear message (never a traceback) without a Docker SDK/daemon, and carries a `--self-test` mode (pure logic against a fake client) the stack gate asserts.
- ✅ **P93-M4: the standing stack gate.** `tests/security/test_docker_backend_stack_p93.py` — 5 tests RED-first pinning the service set (no frontend), the both-database bootstrap, the Dockerfile/.dockerignore contracts, the health check's behavior, and the orchestrator's compose wrapping — the Docker path is a first-class deployment surface, structurally protected against drift.
- ✅ **P93-M5: the docs.** README's Docker section rewritten (the contained path first, the HF kitchen-sink demoted to its honest status); DEPLOYMENT's route block expanded to the full walkthrough; AGENTS/CLAUDE now carry the path (the first CLAUDE.md mention); the corpus manifest MOVES (backend **1413 → 1418**, badge **2321 → 2326**; the six surfaces in the same commit).
- ✅ **The register (the eighth sweep):** the SECURITY DEFINER read functions still honestly unmotivated; F-13 third-rail untouched; the live Docker build-and-boot proof registered for a daemon-equipped host.
- ✅ **The gate (post-change)**: backend **1418P/0F/0S ×2** · vitest **845/845 (101 files)** (unchanged) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy **596/823** (the ratchet holds) · **e2e:full 63/63** (unchanged) · mobile-nav 17/17 + translate (the THIRTIETH consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4 (**1418 · 845 · 63 = 15+48 · badge 2326**) · the stack gate 5/5 · the brief gate 4/4 · the schema-doc gate 4/4 · the p83 probe 9/9 · the env sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots (752-759) pixel-verified via the canonical pair.

#### 🎉 P92 Sprint: The Stale-Brief Misleading-Landing Closure (the March-2026 Brief Family Presented as Current) — 2026-12-04 (session 203/204)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P92.md` (validated against the codebase before execution — both findings verified live, RED proven). This sprint ran on the **surviving-stack path** (PG/Redis/both dev servers/venv/node_modules/chromium-1208 all up, both databases at the full P91 state) with every P91 baseline number reproduced before any change — ZERO drift (pytest 1409 ×2 · vitest 845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0 · mypy 596 · the p83 probe 9/9 · the env sweep zero-drift) — no live product defect.

- ✅ **P92-M1 (the headline): the stale-brief misleading-landing closure.** The repo-root brief family presented March-2026 state as CURRENT — `AGENT_BRIEF.md` (v2.4.0, 2026-03-15: "321 tests / 94 API endpoints / 714+ tests"), `ACCOMPLISHMENTS.md` (the same vintage: "Frontend v0.1.2 — 321 Tests / Database v1.0.3 — 30 Tables"), `apps/backend/BACKEND_STATUS.md` (2026-02-25: "Phase 1 - Core Module (In Progress)") — and the README's Documentation Map actively directed "Coding agents, AI assistants" and "Project managers, stakeholders" to them, the PAD directory tree labelling them "Progress Tracker"/"Developer Guidelines" with no historical marker: any agent landing there read numbers off by thousands. The fix per the P64 **mark-never-rewrite** doctrine: dated ARCHIVED banners on all four files (the brief pair + the backend status + the never-executed `AGENT_BRIEF_UPDATE_PLAN`) each pointing at the live surfaces (CLAUDE.md + the README status table + `scripts/status_manifest.json`), history preserved verbatim — no other line changed — plus the README map rows/tree lines and the PAD tree annotated "(historical snapshot (2026-03)" / "(ARCHIVED 2026-03)".
- ✅ **P92-M2: the new standing gate.** `tests/security/test_no_misleading_briefs_p92.py` — 4 tests RED-first pinning BOTH halves (the banners AND the map annotations): a future brief that sheds its banner — or a map row that re-claims currency — fails the suite naming the drift. The P84 corpus-truth doctrine's stale half, closed structurally.
- ✅ **P92-M3: the corpus manifest MOVES again.** Backend **1409 → 1413** (the new gate's 4 tests), badge **2317 → 2321**; the six pinned surfaces moved in the same commit per the P84 doctrine.
- ✅ **The register (the seventh sweep):** the SECURITY DEFINER read functions still honestly unmotivated (no endpoint reads `audit.event_log`; all membership reads are org-scoped RLS reads); F-13 third-rail untouched.
- ✅ **The gate (post-change)**: backend **1413P/0F/0S ×2** · vitest **845/845 (101 files)** (unchanged) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy **596/823** (the ratchet holds) · **e2e:full 63/63** (unchanged) · mobile-nav 17/17 + translate (the TWENTY-NINTH consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4 (**1413 · 845 · 63 = 15+48 · badge 2321**) · the brief gate 4/4 · the schema-doc gate 4/4 · the p83 probe 9/9 · the env sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots (736-743) pixel-verified via the canonical pair.

#### 🎉 P91 Sprint: The Schema-Version Ladder Repair (the P89 Version-Gate Move That Never Happened) + the Schema-Doc-Truth Standing Gate — 2026-12-04 (session 201/202)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P91.md` (validated against the codebase before execution — every finding verified live, RED proven). This sprint ran on a **FULL-WIPE rebuild** (every layer from DEPLOYMENT §2-§11: PG 17 via `setup_pg_z.sh`, roles + both databases + the schema [measured live: 31 objects / 103 policies on a fresh v1.2.5 load], Redis 7.2.5 from source, the venv, node_modules, chromium-1208, both dev servers, the canonical bootstrap substrate) with every P90 baseline number reproduced before any change — ZERO drift (pytest 1405 ×2 · vitest 845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0 · mypy 596 · the p83 probe 9/9 · the env sweep zero-drift) — no live product defect.

- ✅ **P91-M1 (the headline): the schema-version ladder repair.** The P89 sprint added the schema §20 block and stamped the changelog + banner **v1.2.5** but never moved the P65 version-gate pin — the header box stayed at `Version: 1.2.4`, the version-gate test **asserted 1.2.4 itself** (the gate was structurally preventing the header from catching up with the changelog — the suite green while the ladder was broken), and DEPLOYMENT §13's upgrade ladder stopped at v1.2.4: a production host following §13 verbatim had **no documented path** to the `core.email_invitation` table (the P89 invitations feature would 500 on the first invite after upgrade). The fix, TDD RED-first: the version-gate test rewritten to **derive** the expected header version from the file's own changelog (the drift class made structurally impossible — the P82 fix-at-source precedent); RED proven (header 1.2.4 vs changelog v1.2.5), the header fixed to **1.2.5**, GREEN 7/7; §13's ladder gains the `v1.2.4 → apply §20 (v1.2.5)` row.
- ✅ **P91-M2: the schema-doc-truth standing gate.** `tests/security/test_no_schema_doc_drift_p91.py` — 4 tests RED-first, the P84 corpus-truth doctrine applied to the schema-count class: DEPLOYMENT §4's verify comment pinned to the DERIVED fresh-load count (the prose said 31, the code-block comment said 30; measured live: 31), §13's ladder pinned to the changelog's latest version, the sandbox runbook's §3 verify comments + §0 convention 6 pinned to the live counts (the stale **30-tables/99-policies** pair → the measured **31 objects / 103 policies** — the P89 §17b policy set had aged the 99 by one sprint), the policy count read LIVE from `pg_policies`.
- ✅ **P91-M3: the runbook race-row extension.** The sequential-probe row gains the translate probe — the session's own live observation (the mid-flight interpolation check FAILED under a concurrent pytest+vitest load, PASSED sequential with mid-flight 7): the documented race shape, one probe the row didn't name.
- ✅ **P91-M4: the corpus manifest MOVES** (the first movement since P89): backend **1405 → 1409** (the new gate's 4 tests), badge **2313 → 2317**, the six surfaces moved in the same commit per the P84 doctrine; the standing docs batch (CLAUDE 2.89.0 / AGENTS P91 status / the API guide 3.25.0 addendum [the honest statement: NO API-surface change] / both posters / DEPLOYMENT §16's P91 entry / worklog / session_202 / the `.env.example` sweep re-verification — zero drift).
- ✅ **The gate (post-change)**: backend **1409P/0F/0S ×2** · vitest **845/845 (101 files)** (unchanged) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy **596/823** (the ratchet holds) · **e2e:full 63/63** (unchanged) · mobile-nav 17/17 + translate (the TWENTY-EIGHTH consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4 (**1409 · 845 · 63 = 15+48 · badge 2317 — the manifest moved WITH the surfaces**) · the schema-doc gate 4/4 · the p83 probe 9/9 · the env sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots (720-727) pixel-verified via the canonical pair.

#### 🎉 P90 Sprint: The E2e Row-Scoping Hardening (the P89 Spec Family's Latent Order-Dependence, Reproduced Deterministically with a Seeded Decoy) + the Dead-Var/Scaffold-Drift/Docs-Truth Hygiene Batch — 2026-12-04 (session 199/200)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P90.md` (validated against the codebase before execution — all four finds verified live, RED reproduced deterministically). This sprint ran on the **surviving-data recovery path**: the recycle kept the PG data (recovered non-destructively — the runbook's new §9 row: recreate the missing empty housekeeping dirs, restart, both databases intact at the full P89 state) while wiping the repo/venv/node_modules; the stack rebuilt per DEPLOYMENT §2-§11 with every P89 baseline number reproduced exactly before any change — ZERO drift (pytest 1405 ×2 · vitest 845 · e2e:full 63/63 · tsc 0 · eslint 0E/4W · mypy 596 · the p83 probe 9/9 · the env sweep zero-drift).

- ✅ **P90-M1 (the headline): the e2e row-scoping hardening.** The P89 session's own live full-run observation (the revoked-token spec failing order-dependently at 62/63) reproduced **deterministically** this session — a seeded decoy invitation in the demo org trips the unscoped `getByText(/no account yet/i)` under strict mode (`resolved to 2 elements`) and exposes the first-row `find((i) => i.id)` grab that can withdraw the **wrong** invitation. The fix (per the P74/P47 run-stability doctrine, made structural): every row assertion scoped to the row carrying the test's OWN email + the withdraw keyed by the invitation's `email` (the serializer exposes it). **GREEN proven with the decoy still present** — 3/3, cruft-insensitivity live — then the decoy withdrawn per the substrate self-cleaning doctrine.
- ✅ **P90-M2: the dead-var closure.** The P88/P89 e2e tree's 4 eslint warnings → **0** (`members.spec.ts`'s `orgId` + its `ownerToken` cascade, `context`, `memberToken`; `email-invitations.spec.ts`'s `emailField`) — the P69 no-dead-code doctrine's e2e-tree extension; behavior-freedom proven live (`members.spec` 4/4, `eslint 0/0`, `tsc 0`).
- ✅ **P90-M3: the backend scaffold ruff drift.** `conftest.py` I001 + `manage.py` W293 ×2 → **ruff 0 tree-wide** (all cosmetic `--fix`, the P30 whole-tree posture restored); inertness proven by the full POST-change pytest re-run.
- ✅ **P90-M4: the docs-truth batch.** DEPLOYMENT §9's stale `795 vitest tests (97 files)` corrected to the live **845/101** (the corpus gate pins §7, not §9 — the blind spot noted, the count fixed, no new pin per the P84 doctrine); the sandbox runbook's §9 gains the **non-destructive PG recovery row** (the P39-class half-alive `pg/data` with both databases fully intact — walked live this session, zero data loss) + the **e2e row-scoping convention** row for future spec authors; the standing sprint docs batch (CLAUDE 2.88.0 / AGENTS P90 status / the API guide 3.24.0 addendum [the honest statement: NO API-surface change this sprint] / both posters / worklog / session_199+200 / the `.env.example` sweep re-verification — zero drift, no new keys).
- ✅ **The gate (post-change)**: backend **1405P/0F/0S ×2** (unchanged — the scaffold fix inert) · vitest **845/845 (101 files)** (unchanged) · tsc 0 · **eslint 0/0 (4 warnings → 0)** · **ruff 0 tree-wide (3 → 0)** · mypy **596/823** (the ratchet holds) · **e2e:full 63/63** (unchanged) · mobile-nav 17/17 + translate (the TWENTY-SEVENTH consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4 (**1405 · 845 · 63 = 15+48 · badge 2313 — the manifest does NOT move: no suite-count change, the P84 doctrine's exact no-change case**) · the p83 probe 9/9 · the env sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots (704-711) pixel-verified via the canonical pair.

#### 🎉 P89 Sprint: The Email-Token Invitations for Unregistered Users (the P87 Invite Model's Registered Boundary, Closed) + The N+1 Perf Batch (the P87 Sweep's Registered Notes) — 2026-12-04 (session 197/198)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P89.md` (validated against the codebase before execution; the register item re-verified live — the P87 invite service raised typed `user_not_found` for any email without an account, the exact contract this sprint replaces). This sprint ran on the **surviving-environment path** (PG 17 + Redis + both dev servers up through the recycle) with every P88 baseline number reproduced exactly before any change — ZERO drift (pytest 1376 ×2 · vitest 831 · e2e:full 60/60 · mobile-nav 17/17 + translate · mypy 630 · the p83 probe 9/9 · the env sweep zero-drift).

- ✅ **P89-M1 (the headline): the email-token invitations.** `database_schema.sql` §20 (v1.2.5) — `core.email_invitation` (the sha256 token-hash capability row; the raw token is **delivered by email only, never returned to the inviter**; a 7-day expiry; the partial unique index keeping ONE outstanding invitation per (org, email) — a claim or a withdraw frees the pair; the §17b RLS policy set with the NULL-context SELECT branch for the auth-namespace claim read) + the `EmailInvitation` unmanaged mirror + `apps/core/services/email_invitation_service.py` — `invite_unregistered` (the delivery: the console backend in dev, the claim link `{INVITATION_WEB_URL}/register?email=…&token=…`) / `claim` (the security model: the claim requires **BOTH the token** — proof the invitation email was received; registration carries no email verification, so email-match alone would be claimable by a squatter — **AND the authenticated user's email matching the invitation's email** — the identity binding; the claim creates the ACCEPTED membership carrying the P85 invalidation seam at the grant site) / `withdraw` / `list_outstanding`.
- ✅ **P89-M2: the endpoints.** The members POST **dispatch** — an existing user's email takes the P87 membership path byte-identical; an unregistered email takes the email-token path (201 with the discriminated payload; **the typed `user_not_found` code is retired by design** — the P88 e2e test that pinned the 404 is replaced by the new contract). The roster envelope gains `pending_invitations` (additive). The withdraw surface `DELETE members/invitations/{id}/`. The claim surface `POST /api/v1/auth/email-invitations/claim/` (the auth namespace — the claimer has no accepted membership yet).
- ✅ **P89-M3: the N+1 perf batch (the P87 sweep's registered notes, RED-first query-count gates).** The payment-void recompute (one grouped allocation aggregate — was one SUM per document: **4 walks on a 3-document void**), the dashboard cash-position (three org-wide aggregates — was two per bank account: **6 walks on 3 accounts**), the invoicing status counts (grouped `values()`+`annotate()` counts + the DB-side outstanding `Sum` — was one COUNT per enum value + a Python-side row-materialisation walk: **18 document SELECTs**). All three gates GREEN: ≤2 / ≤2 / ≤5, with byte-identical response/value counter-pins.
- ✅ **P89-M4: the frontend + e2e.** The Members card's **Emailed rows** (the invited email, the role, the expiry, the `can_manage_users`-gated Withdraw-invitation confirm flow) + the register page's **invite-link claim journey** (`/register?email=…&token=…` — the email prefills, the claim fires after the registration, the claimed org lands in the switcher, a typed claim failure surfaces inline + falls back to the org-creation route) + `e2e/email-invitations.spec.ts` (3 backend-gated specs incl. the **full claim journey** — the token read from the DELIVERED email, the dev server's console-backend log, the real channel).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the TWENTY-SIXTH consecutive sprint** (17/17 audit + translate probe, re-proven POST-change); the vitest + playwright suites present + CI-wired; the `.env.example` sweep holds (zero drift — two deliberate new keys, `DEFAULT_FROM_EMAIL` + `INVITATION_WEB_URL`, both templated); npm audit 0 + pip-audit 0; **the mypy ratchet SHRANK 630 → 596** (the `TenantModel.save` `**kwargs` annotation at the source retired 30+ `no-untyped-call` findings tree-wide — the P82 fix-at-source precedent).
- ✅ **The gate (post-change)**: backend **1405P/0F/0S × 2** (1376 + 30: 14 service + 13 endpoint + 3 query-count gates, minus the retired P87 404 test) · vitest **845/845 (101 files)** · tsc 0 · eslint 0 · ruff 0 on touched files · mypy **596/823 (the ratchet SHRANK)** · **e2e:full 63/63** (60 + 3; 15 always + 48 backend-gated) · mobile-nav 17/17 + translate · the corpus-truth gate 4/4 (**1405 · 845 · 63 = 15+48 · badge 2313**) · the probes PASS · 8 screenshots (688-695) pixel-verified via the canonical script.

#### 🎉 P88 Sprint: The Members-Management UI (the P87 Endpoints' First Frontend Consumer + the Roles List Endpoint + the Tenant-Contextvar Leak Fix) — 2026-12-04 (session 195/196)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P88.md` (validated against the codebase before execution; the register's primary item re-verified live — the P87 six endpoints had ZERO frontend consumers). This sprint ran on the **surviving-environment path** (PG 17 + Redis + both dev servers still up after the sandbox recycle) with every P87 baseline number reproduced exactly before any change — ZERO drift (pytest 1367 · vitest 800 · e2e:full 56/56 · mobile-nav 17/17 + translate first-run · mypy 630 · the p83 probe 9/9 · the env sweep zero-drift).

- ✅ **P88-M1 (the headline): the members-management UI.** `apps/web/src/hooks/use-members.ts` (useMembers / useRoles / useInviteMember / useChangeMemberRole / useRevokeMember + the auth-surface pair useMyInvitations / useAcceptInvitation — the accept refreshes the org list so the switcher picks the org up) + the api-client `members`/`roles`/`invitations` endpoint seams + the **Settings Members card** (`settings/components/members-card.tsx` — the roster table with Active/Pending states; the `can_manage_users`-gated invite form with the typed backend errors surfaced inline [user_not_found / already_member / role_not_in_org], the role-change dialog, the revoke/withdraw confirm) + the **dashboard InvitationsCard** (`dashboard/components/invitations-card.tsx` — the invited member's accept surface on BOTH dashboard branches; a PENDING member cannot reach org-scoped routes, so this is the only place their invite can land) + the auth-provider fix (`refreshOrganisations` selects the default/first org for an org-less user — the accept journey previously left `currentOrg` null, so the newly accepted org never became active without a reload).
- ✅ **P88-M2 (the missing API seam): the roles list endpoint.** `GET /api/v1/{org_id}/roles/` (`RoleListView` — the org's own roles + the system roles, the `{results, count}` envelope) — the invite form's and the role-change dropdown's data source (no roles surface existed; the UI would otherwise have hardcoded role names — an unvalidated client-side fabrication).
- ✅ **P88-M3 (the sprint's live find, Verified): the tenant contextvar leak.** `TenantContextMiddleware` set `_current_org_id` and **never reset it** — the contextvar leaked past request end into the executing context, and `TenantModel.save()` auto-fills `org_id` from it: **a tenant row saved with org unset after ANY org-scoped request inherited the PREVIOUS request's org** (a cross-tenant corruption vector; first observed live as the P88 system-role FK violation — the roles-endpoint test batch exposed it). Fixed with the token/`finally` contextvar reset; RED-first pinned by `tests/middleware/test_tenant_context_leak_p88.py`.
- ✅ **The e2e round-trips (4 new, backend-gated):** the roster renders; the typed `user_not_found` error surfaces inline (zero writes); the invite → pending row → withdraw self-cleaning round-trip; and the invited user's journey — the dashboard card → accept → the switcher lists the org → the Viewer's read-only roster (the `can_manage_users` gate, e2e-level; register/invite/membership surfaces only, the p10 doctrine).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the TWENTY-FIFTH consecutive sprint** (17/17 audit + translate probe, re-proven POST-change); the vitest + playwright suites present + CI-wired; the `.env.example` sweep holds (zero drift — no new env vars); npm audit 0 + pip-audit 0.
- ✅ **The gate (post-change)**: backend **1376P/0F/0S × 2** (1367 + 9) · vitest **831/831 (100 files)** · tsc 0 · eslint 0 · ruff 0 on touched files · mypy **630/823 (the ratchet HELD — the new files typed clean, zero net growth)** · **e2e:full 60/60** (56 + 4; 15 always + 45 backend-gated) · mobile-nav 17/17 + translate · the corpus-truth gate 4/4 (**1376 · 831 · 60 = 15+45 · badge 2267**) · the probes PASS · 8 screenshots (672-679) pixel-verified via the canonical script.

#### 🎉 P87 Sprint: The Membership-Management Endpoints (invite / accept / revoke / role-change — the P85 Invalidation Seam's First Real Consumers + the B-9 Window Closed at the Revoke Site) — 2026-12-04 (session 193/194)

Source: `docs/REMEDIATION_PLAN_2026-12-04_P87.md` (validated against the codebase before execution; the primary finding re-verified live — the P85 mutation-site census still held). This sprint ran on a **FULLY-REBUILT host** (the sandbox wiped: git clone → rootless PG 17 via `docs/setup_pg_z.sh` → the role + BOTH databases → the SQL-First schema [30 tables · 99 policies, zero errors] → Redis built from source [PONG] → the backend venv → node_modules + the matching chromium-1208 → both dev servers via the repo's own `scripts/daemonize.py` [the P87 environment lesson: a bare `nohup ... & disown` is reaped between tool calls on this host class; the double-fork daemonizer survives] → the canonical substrate) and every P86 baseline number reproduced exactly before any change — ZERO drift.

- ✅ **P87-M1 (the headline): the invite/revoke membership-management surface — the deferred register's own first item.** The P85 seam (`common/membership_cache.py`'s invalidation trio) had ZERO real consumers (the only production `UserOrganisation` writes were the org-creation create and the `is_default` flag update), so the registered B-9 window (a revoked member keeping access up to the 300s cache TTL) could not be closed by construction — no revoke surface existed. **The deliverable:** `apps/core/services/membership_service.py` (invite_member — an existing user by email, a PENDING membership with `invited_by` recorded, the typed guards `user_not_found`/`already_member`/`role_not_in_org`; accept_membership — only the invited member, idempotent; **revoke_membership — the last-Owner guard, THE B-9 closer: the cached-True dies at the revoke site**; change_member_role — the same guards) + **six endpoints** (the org-scoped members surface — GET roster incl. pending / POST invite / PATCH role / DELETE revoke, `can_manage_users`-gated via the NEW `CanManageUsers` permission class, the Role model's own flag finally consumed; the member's own NON-org-scoped pair — `GET /api/v1/auth/invitations/` + `POST .../accept/`, the verified design constraint: a PENDING member cannot reach org-scoped routes, so accept lives on the auth namespace) + the `MembershipSerializer` (the roster row with the invitation state).
- ✅ **P87-M2 (the audit finds that rode along, both Verified live):** the `UserOrganisation.is_active` **doubled `@property`** (any instance read raised `TypeError: 'property' object is not callable` — executed RED; zero consumers pre-P87, dead code sitting exactly on this sprint's surface; the new serializer consumes the fixed property) and the **P86 BCRS toggle's `aria-describedby` hint wiring** (the P86 plan's own spec, never implemented — the checkbox now carries the accessible description, `toHaveAccessibleDescription` GREEN).
- ✅ **The 34-test batch RED-first**: 17 service-contract tests (the guards, the idempotence, the invalidation seam at every mutation) + 14 endpoint tests (incl. **the live B-9 round-trip: invite → accept → the org-scoped gate ADMITS the member → revoke → the next lookup is the DB's truth**) + 3 property tests (the `is_active` fix).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the TWENTY-FOURTH consecutive sprint** (17/17 audit + translate probe, re-proven POST-change); the vitest + playwright suites present + CI-wired (the tenth confirmation); the `.env.example` sweep holds (zero drift — no new env vars); npm audit 0 + pip-audit 0.
- ✅ **The gate (post-change)**: backend **1367P/0F/0S × 2** (1333 + 34) · vitest **800/800 (97 files)** · tsc 0 · eslint 0 · ruff 0 on touched files · mypy **630/823 (the ratchet HELD — the new files typed clean, zero net growth)** · **e2e:full 56/56** · mobile-nav 17/17 + translate · the corpus-truth gate 4/4 (**1367 · 800 · 56 = 15+41 · badge 2223**) · the probes PASS · 8 screenshots (656-663) pixel-verified via the canonical script.

 The Canonical-Contact Backfill Pass (the RESET-OK Line's Own Contract Broken on Pre-E2E Hosts + the Sandbox-Setup Runbook Deliverable + Its Standing Truth Gate) — 2026-12-03 (session 179)

Source: `docs/REMEDIATION_PLAN_2026-12-03_P80.md` (validated against the codebase before execution; the finding proven live by the session's own reset runs). This sprint ran on a FULLY-WIPED host (the third full rebuild in five sessions: the repo, the PG data, Redis, the venv, node_modules, the ssh shim and paramiko all gone; the PG deb cache, the extracted PG root and chromium-1200 survived) — and **the rebuild took ZERO detours** (the P79-era deviations — the DB name, the app-role password, the LOG_DIR override — avoided by following the documented conventions). Every P79 baseline number reproduced exactly before any change — ZERO drift.

- ✅ **P80-M1 (the headline): the RESET-OK line's documented contract — "names the full canonical world … 4 contact(s)" — was broken on pre-e2e hosts.** The three e2e marker contacts (`E2E Picked Customer` [p10's picker helper], `E2E-P41-CONVERTED` [quotes], `E2E-P45-ORIGINAL` [credit notes]) are minted by the e2e specs' own `beforeAll`, so a host that never ran e2e (the documented §4→§7 sequence + bootstrap — a legitimate state) printed `RESET OK … 3 contact(s)` (**executed RED on this session's own rebuilt host**). The reset gate asserted the canonical contact set one-sidedly — strays rejected, missing markers ignored — the exact blindness class the P74/P76/P77 closures documented on the adjacent surfaces. **The fix (the markers' own doctrine):** the reset gate find-or-creates the missing canonical marker rows BEFORE counting (name + `contact_type=CUSTOMER` + `is_customer` — the API layer's own shape; the first draft hit the DB's `contact_contact_type_check` live: the constraint forbids blank even though the model's `CharField` does not), making the RESET OK line **byte-identical on every host state**; the specs' `beforeAll` reuses the rows (e2e:full 53/53 re-proven post-fix; the p53/p54/p55 trilogy PASS; idempotence proven over repeated resets).
- ✅ **P80-M2 (the deliverable): the sandbox-setup runbook skill file** — `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` (Agent-Skills-spec compliant: name 42 chars, description 624 ≤ 1024, no reserved words) — the validated rebuild path: the §0 conventions (the eight deviations that cost previous sessions real time), the recycle-survival survey, PG via the repo's own `setup_pg_z.sh`, the roles/databases/schema (30 tables · 99 policies), Redis 7.2.5 from source, the venv/node_modules/chromium trio (chromium AFTER npm install — the version-match trap), the `.env` files verbatim, the dev servers + the substrate bootstrap, the 10-minute readiness gate, and the troubleshooting table (nine observed failure shapes with one-line fixes). **Plus the standing truth gate** `tests/security/test_sandbox_runbook_truth_p80.py` (5 tests) that pins the runbook's constants to the codebase — the test-DB name (`test_ledgersg_dev` ← `config/settings/testing.py`), the app-role password (← the RLS test's direct psycopg connect, line-anchored), `LOG_DIR` (← `.env.example`), every named entry point (← the tree), and the documented suite count as a floor — **TDD-proven: GREEN 5/5 → the §0 line broken → RED → restored → GREEN 5/5**. A runbook whose constants silently drift is worse than no runbook; the gate makes the drift loud.
- ✅ **The examined-but-no-finding surfaces, documented honestly:** the p53 S2 transient (this session's first-run FAIL, clean sequential re-run PASS) did NOT reproduce under three structured attempts (cold dev server + wiped `.next`; tsc load; pre-started mid-run vitest) — classified as an unreproducible transient and recorded in the runbook's §0 (probes run sequentially, never overlapping suites), not manufactured into a finding. The management-command seam (the P79 report's suggested-next): closed EMPTY (zero custom commands). The skills-catalog seam: internally consistent (343+7+22+9=381), and the runbook lives in `docs/`, not `skills/`.
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the SEVENTEENTH consecutive sprint** (17/17 audit + translate probe + the 53/53's mobile-nav specs + the CI shape 15P/38S); the vitest + playwright suites present + CI-wired (ninth confirmation); the `.env.example` sweep holds; npm audit 0 + pip-audit 0.
- ✅ **The gate (post-change)**: backend **1286P/0F/0S × 2** (1281 + the 5 truth-gate tests) · vitest **795/795 (97 files) × 2** (the inertness proof) · tsc 0 · eslint 0 · ruff 0 · mypy 822/823 · `build:server` green + the prod-CSP smoke (report-only posture in production settings — enforcement is a documented operator decision) 5/5 · **e2e:full 53/53 + the deterministic RESET OK (12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0/0 · audit orphan(s) 0 · aged 1417.00)** · the CI shape 15P/38S · rls_smoke 13/13 · the p53/p54/p55 trilogy + the p47/p48/p58 probes PASS · 8 screenshots (592-599) DOM-truth asserted + pixel-verified · npm audit 0 + pip-audit 0.

#### 🎉 P79 Sprint: The Dead-Test-Runner Pass (the SchemaTestRunner Broken by Construction + Documented as a Working Alternative — Deleted with a Standing Gate) — 2026-12-02 (session 177)

Source: `docs/REMEDIATION_PLAN_2026-12-02_P79.md` (validated against the codebase before execution; the finding proven live by this session's own runs + the executed RED). This sprint ran on a REBUILT host (the sandbox recycled mid-session; the full documented §3–§7 recovery re-walked — schema into BOTH DBs, Redis built from source, the venv + node_modules + the matching chromium reinstalled, the stack up, the substrate bootstrapped canonical) and every P78 baseline number reproduced exactly before any change — ZERO drift; the finding was on the test-infrastructure surface, surfaced by the recovery walk itself.

- ✅ **P79-M1 (the headline): `common/test_runner.py`'s `SchemaTestRunner` — wired by `TEST_RUNNER` in `config/settings/testing.py` and documented in AGENTS.md as a working "Alternative" to pytest — had ZERO live consumers and was broken by construction.** The runner's `setup_databases` created the schemas + loaded `database_schema.sql`, THEN called `super()`, which tries to re-create the same test database: on a §4-pre-initialised host that is the `DuplicateDatabase` destroy prompt — **executed RED: `manage.py test` on a real DB test exits 1 (`EOFError` under no stdin)** — and a "yes" at the prompt DROPS the pre-initialised database and re-creates it EMPTY *after* the runner's own load (the load-then-drop ordering wrong by construction). pytest — the repo's only documented runner — never instantiates it (conftest's `django_db_setup` is `pass`); CI never invokes `manage.py test`; the P71 dead-code sweep closed the migrations surface but missed the runner (the same class: scaffold-era pretense that PRESENTS as schema behavior while the real mechanism lives elsewhere). **The fix (the P71 pure-removal + gate pattern):** the runner file + the `TEST_RUNNER` key + the AGENTS.md "Alternative" block deleted (no replacement built — pytest is the single path, per DEPLOYMENT §7); the standing gate `tests/security/test_no_dead_test_runner_p79.py` (the P71 AST-walk shape: no LOCAL module may subclass Django's test runners, no settings module may assign `TEST_RUNNER`) pins the closure. **The suite moves 1279 → 1281 (+2 the gate's own tests); the mypy ratchet shrinks 823 → 822/823 (the runner carried 1 error — the never-grows rule holds with +1 headroom).**
- ✅ **The §4 fresh-host path validated by the recovery walk:** the documented sequence (§3 roles/databases → §4 schema into BOTH DBs → §5 Redis → §6 venv → §7 pytest) reproduces the green suite exactly; the session's three recovery detours (a wrongly-named test DB, a custom app-role password vs the documented `CHANGE_ME_IN_PRODUCTION` default [the DEPLOYMENT.md:440 note], a `LOG_DIR` override vs the documented default) were deviations FROM the docs, repaired BY the docs — which is the validation.
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the SIXTEENTH consecutive sprint** (the 17/17 standalone audit incl. the v4 space-y trap check · the translate probe PASS · the e2e mobile-nav specs inside the 53/53 · the CI shape 15P/38S); the vitest + playwright suites present + CI-wired (no gap — the eighth consecutive confirmation); the `.env.example` sweep holds; npm audit 0 + `--omit=dev` 0 + pip-audit 0.
- ✅ **The gate (post-change)**: backend **1281P/0F/0S × 2** · vitest **795/795 (97 files) × 2** + the coverage ratchet exit 0 · tsc 0 · eslint 0 · `build:server` green + the prod-CSP smoke **5/5** · e2e:full **53/53 from the canonical reset** · the no-backend CI shape **15P/38S** · rls_smoke **13/13** · **mobile-nav 17/17 + the translate probe PASS (re-proven POST-change)** · the p46/p47/p48/p53/p54/p55/p58/p62/p63/p71/p72f3 probes PASS · the mypy ratchet **822/823** · 8 screenshots (584-591) DOM-truth asserted + pixel-verified · npm audit 0 + `--omit=dev` 0 · pip-audit 0.

#### 🎉 P78 Sprint: The Audit-Orphan Pass (the GC's Trigger-Written Audit Rows Escape Every Collection + the Gate's Blindness to the Audit Surface Closed) — 2026-12-02 (session 176)

Source: `docs/REMEDIATION_PLAN_2026-12-02_P78.md` (validated against the codebase before execution; every finding proven live by this session's own runs + executed RED proofs). This sprint ran on a SURVIVED host (the first non-recycled host in four sessions) and every P77 baseline number reproduced exactly before any change — ZERO matrix drift; the finding was on the audit trail's collection contract (the P77 report's carry-forward, examined at the collected-orgs level).

- ✅ **P78-M1 (the headline): the GC's own trigger-written audit rows escape every collection — `audit.event_log` accumulated orphans forever while the GC's docstring claimed "audit rows" collected.** The audit trail is written by DB triggers (`audit.log_change()` on 8 org-scoped tables), NOT the ORM; the GC's Django collector plans its audit-row cascade from the rows that exist BEFORE the deletes run, while the triggers write NEW rows (the DELETE-action records of the collected rows themselves) DURING the delete transaction — after the plan is fixed. The table carries no FK to organisation by design (the append-only trail's independence), so the escapees survive: **executed RED — a fresh p52 universe's collection RAISED the orphan count 2005 → 2670 (the GC was a net PRODUCER of orphans on every run); the measured standing pile was 4000 rows = 72% of the table**, while `RESET OK` printed (the gate never looked at the audit surface). **The fix (all tooling-layer, the P74–P77 accumulation-closure family):** the GC gained the post-delete SWEEP (every dead-org `event_log` row — its own escapees + the accumulated pile; the demo org's own canonical history untouched; GREEN: 4000 collected → 0, the demo org's 1045 rows retained) + the gate ASSERTS zero audit orphans (a VERIFY FAIL names the count) + the RESET OK line gained the `audit orphan(s) 0` segment + the new `--gate-only` flag proves the FAIL path (planted orphan → exit 1 naming the problem; the full reset's sweep then heals it — *the reset heals what it can, the gate catches what it can't*) + the p55 probe's regex parses the new AND every historical shape (one word-order bug in the first draft caught by the probe itself — the TDD loop working as designed).
- ✅ **The examined-but-no-finding surfaces (documented):** the user-orphan class measured ZERO (no separate sweep warranted); the bank-account field-level surface ("Demo Operating"'s fields) and the organisation-settings surface carry NO mutator (the settings spec is read-only; the banking spec only creates its own `E2E Operating <runId>`) — theoretical blindness only, no finding.
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the FIFTEENTH consecutive sprint** (the 17/17 standalone audit incl. the v4 space-y trap check · the translate probe PASS · the e2e mobile-nav specs inside the 53/53 · the CI shape 15P/38S); the vitest + playwright suites present + CI-wired (no gap — the seventh consecutive confirmation); the CI pipeline GREEN on `75ef0b08` (read live from GitHub's actions page); the `.env.example` sweep holds; npm audit 0 + `--omit=dev` 0 + pip-audit 0; the schema drift zero (99 policies).
- ✅ **The gate (post-change)**: backend **1279P/0F/0S × 2** (the backend tree untouched — the inertness proof) · vitest **795/795 (97 files) × 2** + the coverage ratchet exit 0 · tsc 0 · eslint 0 · `build:server` green + the prod-CSP smoke **5/5** · e2e:full **53/53 from the remediated canonical reset + the post-e2e reset leaving 0 audit orphans** · the no-backend CI shape **15P/38S** · rls_smoke **13/13** · **mobile-nav 17/17 + the translate probe PASS (re-proven POST-change)** · the p46/p47/p48/p53/p54/p55/p58/p62/p63/p71/p72f3 probes PASS · `make lint-mechanical` 0 · `make lint-scripts` 0 · mypy **823/823** · RESET OK (**12/0/0/1 bank account/4 contacts/probe set 0/0/audit orphan(s) 0/1417.00**) · 8 screenshots (576-583) DOM-truth asserted + pixel-verified · npm audit 0 + `--omit=dev` 0 · pip-audit 0.

#### 🎉 P77 Sprint: The Canonical-Profile Pass (the p11 Spec's Unconditional Profile PATCH Over the Canonical Contact Closed + the Reset's Profile Restore + the Gate's Profile Assertion) — 2026-12-02 (session 174)

Source: `docs/REMEDIATION_PLAN_2026-12-02_P77.md` (validated against the codebase before execution; every finding proven live by this session's own runs + executed RED proofs). This sprint ran on a FULL-RECYCLE fresh host (the repo re-cloned at `f8cddeb`; PG re-initdb'd after the documented `pg_notify` partial-survival class; the venv + node_modules + chromium rebuilt) and every P76 baseline number reproduced exactly before any change — ZERO matrix drift; the finding was on the canonical-contact PROFILE surface (the P76-M2 follow-on, one level deeper).

- ✅ **P77-M1 (the headline): TWO MINTERS DISAGREED on the canonical contact's profile — and the reset gate was blind to every field.** The bootstrap mints the documented "truthful profile" (P50: uen `519234567K` · gst_reg_number `M9123456X` · peppol_id `0195:519234567K` · email `billing@demotrading.example.sg`), while the p11 e2e helper (`p11.spec.ts:115-129`) UNCONDITIONALLY PATCHes its own round-trip vector over the same row on every run (uen `T08LL1234A` · gst_reg_number `M90333391K` · peppol_id `0195:T08LL1234A` · email `ap@demotrading.sg` · phone/address/postal — asserted at three sites in the spec: the edit-dialog prefill + the DETAIL response). **Executed RED: after a live p11 run, `reset_substrate.py` printed RESET OK (exit 0) while the canonical row still carried p11's mutated profile — the "canonical world" claim was false in fact on the profile surface** (the P76 gate asserted the contact NAME SET only). The fix rides the P75 "Demo Operating" precedent in the RESET layer (the spec's PATCH is the surface under test and stays BY DESIGN — moving it would weaken the prefill round-trip proof): the compactor RESTORES the bootstrap's mint on every reset (idempotent; the non-minted fields reset to blank, the bootstrap's own shape) + the gate ASSERTS the canonical profile (a VERIFY FAIL names the drifted fields). **GREEN: the round trip psql-verified (p11 mutates → the reset restores → RESET OK); a hand-mutated profile is healed by the restore before the assertion runs — the reset heals what it can, the gate catches what it can't.**
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the FOURTEENTH consecutive sprint** (the 17/17 standalone audit incl. the v4 space-y trap check · the translate probe PASS · the e2e mobile-nav specs inside the 53/53 · the CI shape 15P/38S); the vitest + playwright suites present + CI-wired (no gap — the sixth consecutive confirmation); the CI pipeline GREEN on all three P76-era pushes (read live from GitHub's actions page — the rate-limit-proof path); the `.env.example` sweep holds (re-executed live); npm audit 0 + `--omit=dev` 0 + pip-audit 0; the schema drift zero (99 policies on the fresh load).
- ✅ **The gate (post-change)**: backend **1279P/0F/0S × 2** (the backend tree untouched — the inertness proof) · vitest **795/795 (97 files) × 2** + the coverage ratchet exit 0 · tsc 0 · eslint 0 · `build:server` green + the prod-CSP smoke **5/5** · e2e:full **53/53 from the remediated canonical reset + the post-e2e reset restoring the canonical profile (psql-verified)** · the no-backend CI shape **15P/38S** · rls_smoke **13/13** · **mobile-nav 17/17 + the translate probe PASS (re-proven POST-change)** · the p46/p47/p48/p53/p54/p55/p58/p62/p63/p71/p72f3 probes PASS · `make lint-mechanical` 0 · `make lint-scripts` 0 · mypy **823/823** · RESET OK (**12/0/0/1 bank account/the canonical contact set/0/0/1417.00 — with the canonical PROFILE restored and asserted**) · 8 screenshots (568-575) DOM-truth asserted + pixel-verified · npm audit 0 + `--omit=dev` 0 · pip-audit 0.

#### 🎉 P76 Sprint: The E2E Mint-Convention Pass (the p10 Self-Serve Spec's GC-Invisible Register Mint Closed + the Canonical Contact World) — 2026-12-01 (session 172)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P76.md` (validated against the codebase before execution; every finding proven live by this session's own runs + executed RED proofs). This sprint's audit ran on a survived host (every P75 baseline number reproduced exactly before any change — ZERO matrix drift); a mid-session sandbox recycle re-cloned the repo and the sprint was re-executed deterministically with the same findings, every gate re-measured on the re-built host. The finding was on the e2e mint surface (the session-170 "suggested next" register item, investigated to its root).

- ✅ **P76-M1 (the headline): the p10 e2e spec's self-serve register mint was INVISIBLE to the GC — it minted `e2e-p10-<stamp>@ledgersg.sg` (the DEMO user's domain) while the GC collects only `@ledgersg.example.sg` + `rls_smoke_*@example.com`.** Verified live: FOUR "E2E P10 Org" rows (each a full ~125-row universe — user + org + 99-row COA + sequences + roles, minted by the P75/P76 sessions' own e2e:full runs) stood through every `make substrate-reset` while the RESET OK line printed "probe set 0 users / 0 orgs" — false in fact. Fixed on both faces: the spec's mint now carries the probe convention domain (GC-collectable by construction; the register endpoint has no domain restriction — the journey is unchanged, only the address moves), and the GC gained a THIRD criterion for the accumulated pre-P76 universes (the `e2e-p10-` prefix + `@ledgersg.sg` domain pair — never the bare domain, which is the demo account's own and which a real user may legitimately hold). **GREEN: all four universes collected; the reset's probe-set line counts the class; the remediated spec's fresh mint is collected by the post-e2e reset.**
- ✅ **P76-M2: the canonical CONTACT world — the reset gate never looked at `invoicing.contact`.** The demo org's contact set carries the bootstrap's "Demo Trading Pte Ltd" + the e2e journeys' three documented marker contacts (each find-or-create, idempotent — the documented post-e2e state, not drift), but the gate was silent on the surface and the compactor had NO contact collection: **executed RED: a stray "E2E-STRAY" contact survived every RESET OK uncounted.** The fix: the compactor collects every other "E2E"-prefixed contact that no document or payment references (RESTRICT-aware — the collection rides after the docs/payments delete inside the same atomic block), the reset gate asserts the canonical set, and the RESET OK line names it. **GREEN: the stray collected; RESET OK now names the full canonical world — 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0/0 · aged 1417.00.**
- ✅ **P76-M3: the p55 probe's RESET-OK regex gained the contacts segment** (the P74/P75 tolerant-regex precedent extended — it parses every historical output shape, re-PASS live).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the THIRTEENTH consecutive sprint** (the 17/17 standalone audit incl. the v4 space-y trap check · the translate probe PASS · the e2e mobile-nav specs inside the 53/53 · the CI shape 15P/38S); the vitest + playwright suites present + CI-wired (no gap — the fifth consecutive confirmation); the CI pipeline GREEN on all three P75-era pushes (read live from GitHub's actions page — the rate-limit-proof path); the `.env.example` sweep holds (re-executed live); npm audit 0 + pip-audit 0; the schema drift zero (99 policies).
- ✅ **The gate (post-change)**: backend **1279P/0F/0S × 2** (the backend tree untouched — the inertness proof) · vitest **795/795 (97 files) × 2** + the coverage ratchet exit 0 · tsc 0 · eslint 0 · `build:server` green + the prod-CSP smoke **5/5** · e2e:full **53/53 from the remediated canonical reset** · the no-backend CI shape **15P/38S** · rls_smoke **13/13** · **mobile-nav 17/17 + the translate probe PASS (re-proven POST-change)** · the p46/p47/p48/p53/p54/p55/p58/p62/p63/p71/p72f3 probes PASS · `make lint-mechanical` 0 · `make lint-scripts` 0 · mypy **823/823** · RESET OK (**12/0/0/1 bank account/4 contacts/1417.00 — the full canonical world named, the e2e-p10 class counted**) · 8 screenshots (560-567) DOM-truth asserted + pixel-verified · npm audit 0 + `--omit=dev` 0 · pip-audit 0.

#### 🎉 P75 Sprint: The Scratch-Substrate Completeness Pass (the rls_smoke's GC-Invisible Mint Domain Closed + the Compactor's Bank-Account Collection + the Canonical "Demo Operating" Account) — 2026-12-01 (session 170)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P75.md` (validated against the codebase before execution; every finding proven live by this session's own runs + executed RED proofs). This sprint ran on a FULL-RECYCLE fresh host (the repo re-cloned at `b2b62f96`; the PG data dir partially wiped — re-initdb'd; the venv + node_modules + chromium rebuilt) and every P74 baseline number reproduced exactly before any change — ZERO matrix drift; the findings were all on the substrate-tooling surface.

- ✅ **P75-M1 (the headline): the rls_smoke's scratch universe was INVISIBLE to the GC — it minted `@example.com` users while the GC collects only `@ledgersg.example.sg`.** Verified live: an "RLS Smoke Org" (user + org + contact + bank account + F5) survived every `make substrate-reset` forever while the RESET OK line printed "probe set 0 users / 0 orgs" — false in fact. Fixed on both faces: the rls_smoke now mints under the probe convention domain (GC-collectable by construction), and the GC gained a second criterion for the accumulated pre-P75 universes (the `rls_smoke_` prefix + `@example.com` domain pair — never the bare domain, which a real user may legitimately hold). **The fix also surfaced and closed a GC delete-order bug**: the first collection attempt hit `ProtectedError` (BankAccount's PROTECT `gl_account` FK), the second `RestrictedError` (Payment's RESTRICT `bank_account` FK) — the GC's docstring always promised "payments before contacts, bank accounts before accounts" but the code never did it; the order is now explicit (payments → bank accounts → org cascade). **GREEN: the standing universe collected (165 rows incl. cascades, post-state 0/0); the fresh post-fix mint collected cleanly too.**
- ✅ **P75-M2: the p47/p48 probes' bank-account dependency was satisfied only by UN-RESET e2e mints — now DOCUMENTED CANONICAL STATE.** The probes read `bankAccounts.results[0].id` with no existence check; the canonical book carried NO bank account (the bootstrap minted none). **Executed RED: on a bank-account-free canonical substrate both probes exit 1** ("Cannot read properties of undefined"). The fix's three coordinated halves: the bootstrap's NEW step 3b mints (create-or-reuse) the canonical "Demo Operating" account on the 1100 GL; the compactor collects every NON-canonical account in the demo org (the P74-registered accumulation — the e2e specs' per-run mints and the P44-era stray — now collected in the same atomic block); the reset gate asserts exactly ONE canonical account. **GREEN: p47/p48 PASS on the canonical state; e2e:full 53/53 from the remediated reset with the post-run reset returning exactly the canonical world.**
- ✅ **P75-M3: the reset gate's probe-set query gained the same union as the GC** — the RESET OK line's "probe set 0/0" claim is true in fact (the pre-P75 single-suffix query printed 0/0 while a probe-minted org stood in the DB).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the TWELFTH consecutive sprint** (the 17/17 standalone audit incl. the v4 space-y trap check · the translate probe PASS · the e2e mobile-nav specs inside the 53/53 · the CI shape 15P/38S; the stack at the floor: Tailwind 4.2.1 / Next 16.4.6 / React 19.2.3, re-proven POST-change on the remediated tree); the vitest + playwright suites present + CI-wired (no gap — the fourth consecutive confirmation); the CI pipeline GREEN on all three P74 pushes (read live from GitHub's actions page — the rate-limit-proof path); the `.env.example` sweep holds; npm audit 0 + pip-audit 0.
- ✅ **The gate (post-change)**: backend **1279P/0F/0S × 2** (the backend tree untouched — the inertness proof) · vitest **795/795 (97 files) × 2** + the coverage ratchet exit 0 · tsc 0 · eslint 0 · `build:server` green + the prod-CSP smoke **5/5** · e2e:full **53/53 from the remediated canonical reset** · the no-backend CI shape **15P/38S** · rls_smoke **13/13** (on the new mint domain) · **mobile-nav 17/17 + the translate probe PASS** · the p46/p47/p48/p53/p55 probes PASS · `make lint-mechanical` 0 · `make lint-scripts` 0 · mypy **823/823** · RESET OK (**12/0/0 bank transactions/1 bank account/1417.00 — the full canonical world named**) · 8 screenshots (552-559) DOM-truth asserted + pixel-verified (incl. the new canonical bank-account surface) · npm audit 0 + `--omit=dev` 0 · pip-audit 0.

#### 🎉 P74 Sprint: The E2E Run-Stability Pass (the Banking Statement-Import Spec's Substrate-State Strict-Mode Flake Closed + the Substrate Compactor's Bank-Transaction Collection Gap Closed) — 2026-12-01 (session 168)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P74.md` (validated against the codebase before execution; every finding proven live by this session's own runs). This sprint ran on a FULL-RECYCLE fresh host (the repo re-cloned at `20304685`; PG 17 + Redis + the venv + node_modules + playwright chromium all rebuilt from nothing; the substrate bootstrapped + reset to canonical) and every P73 baseline number reproduced exactly before any change — with ONE drift, the sprint's own finding (below).

- ✅ **P74-M1 (the headline): the banking statement-import e2e spec was substrate-state-UNSTABLE — a strict-mode locator resolving to TWO "Import Statement" buttons on an empty-transactions substrate.** The page carries the button in two places: the section-header CTA (always rendered inside the tab) AND the empty-state card's own button (rendered whenever `data.count === 0` — the intentional twin-button UI three unit-test suites document). The spec's bare role locator fails strict mode on any zero-transactions substrate: **executed live — e2e:full 52/53 on the freshly-reset canonical substrate, the strict-mode violation with its own DOM snapshot as the artifact** (every prior live run sat on an already-populated list and never saw the empty state — the P51 run-stability class exactly). The fix: the click scoped to the header CTA (the "Bank Transactions" heading region — exactly one button on EVERY substrate state; never `.first()`, which would silently click the empty-state button on a populated list). **GREEN proven on the SAME substrate (the RED run's own state) + the full e2e:full 53/53.**
- ✅ **P74-M2 (surfaced by the sprint's own screenshot capture): the substrate compactor never collected BANK TRANSACTIONS — the canonical reset left the demo org's imported statements alive.** After the first full e2e run, `banking.bank_transaction` still carried 2 imported statement rows through a `RESET OK` (verified live) — the compactor collects fodder documents/payments/journal entries but not statements, and the reset gate never asserted them (the P58 journal-blindness class, now on the cash side). Fixed RED-first: the reset gate's verification gains the bank-transaction assertion (**RED: "VERIFY FAIL — 2 bank transactions survive"**) + the RESET OK line names the count; the compactor collects and deletes the org's imported statements (the canonical story carries no cash side — the same product decision P53 made for payments); the p55 probe's output regex parses both shapes. **GREEN: RESET OK 12/0/0-bank-transactions/1417.00, verified live; the p53/p55/p46 probes PASS; the FULL e2e:full 53/53 from a TRUE canonical reset (the M1+M2 interaction proven together).**
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the ELEVENTH consecutive sprint**, four independent evidence classes (the 17/17 standalone audit incl. the v4 space-y trap check · the translate probe PASS [7 mid-flight samples] · the e2e mobile-nav specs inside the 53/53 · the CI shape 15P/38S; the stack re-verified at the floor: Tailwind 4.2.1 / Next 16.4.6 / React 19.2.3); the vitest + playwright suites present + CI-wired (no gap — the P72/P73 verdict re-confirmed a third time); the CI pipeline GREEN on all four post-P72 pushes (read live from the public GitHub API); the schema drift re-check zero (100 policy rows + table + column surfaces); npm audit 0 + pip-audit 0; the `.env.example` sweep holds.
- ✅ **The gate (post-change)**: backend **1279P/0F/0S × 2** (the backend tree untouched — the inertness proof) · vitest **795/795 (97 files)** × 2 + the coverage ratchet exit 0 · tsc 0 · eslint 0 · `build:server` green + the prod-CSP smoke **5/5** · e2e:full **53/53 from a TRUE canonical reset** · the no-backend CI shape **15P/38S** · rls_smoke **13/13** · **mobile-nav 17/17 + the translate probe PASS** · the p46/p53/p55/p62/p63/p72f3 probes re-PASS · `make lint-mechanical` 0 · `make lint-scripts` 0 (incl. the edited substrate scripts) · mypy **823/823** · RESET OK (**12/0/0 bank transactions**/1417.00) · 8 screenshots (544-551) DOM-truth asserted + pixel-verified (incl. the new twin-button transactions surface) · npm audit 0 + `--omit=dev` 0 · pip-audit 0 · the schema drift re-check zero.

#### 🎉 P73 Sprint: The Web Dead-Surface Pass (the Five create-next-app Scaffold SVGs Deleted RED-first + the No-Dead-Public-Assets Standing Gate, the Web Manifest's Own No-Dead-Dependencies Gate Institutionalizing the P69 Hand-Walk, and the DEPLOYMENT §9 Truth Pass) — 2026-12-01 (session 166)

- ✅ **P73-M1 (the headline): the web static-asset surface — never walked by any gate until now — carried exactly the five create-next-app scaffold SVGs** (`apps/web/public/{file,globe,next,vercel,window}.svg`), **zero references anywhere in the tracked tree** (the exhaustive walk: src imports, JSX, CSS url(), the e2e specs, every config file, the whole docs corpus — the app's real icon ships at `src/app/favicon.ico`, the App Router convention). The web-side scaffold-artifact register (the P70 settings trio / P71 migrations class), deleted RED-first: the NEW standing gate `apps/web/src/__tests__/no-dead-public-assets.test.ts` **RED the 5-file register → GREEN 4/4** after the deletions — the `public/` folder leaves the tree entirely (Next.js does not require it; the build + the prod-CSP smoke 5/5 + e2e:full 53/53 all green without it).
- ✅ **P73-M2: the web dependency manifest — 39/39 alive (this session's live walk) but UNGATED since P69's hand-walk — institutionalized as the web's own no-dead-dependencies standing gate** `apps/web/src/__tests__/no-dead-dependencies.test.ts` (the backend P72 gate's web sibling: the convention map — the script-invoked tooling, the vitest coverage provider, the @types companions — plus the synthetic-manifest self-tests; the machinery additionally proven by a live injection drill: a fake dep injected → flagged RED → reverted byte-identical).
- ✅ **P73-M3: the DEPLOYMENT §9 truth pass** — the frontend-gates line had sat four sprints stale (779/92; the live count moved to 786/95 at P69 and the line was last touched at P23); brought to the measured truth and the whole §1–§11 fresh-host path re-verified end-to-end (this sprint ran on a FULL-RECYCLE fresh host: PG 17 + Redis + the venv + node_modules all rebuilt from nothing, §4's counts exact).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug — the TENTH consecutive sprint**, now with four independent evidence classes (the 17/17 standalone audit incl. the v4 space-y trap check · the translate probe PASS · the e2e mobile-nav specs inside the 53/53 · the CI shape 15P/38S); the vitest + playwright suites present + CI-wired (no gap); the CI pipeline GREEN and STABLE on all three post-P72 pushes (read live from the public GitHub API); the schema drift re-check zero (99 policies); npm audit 0 + pip-audit 0; the `.env.example` sweep holds.
- ✅ **The gate (post-change)**: backend **1279P/0F/0S × 2** (the backend tree untouched by the sprint — the inertness proof) · vitest **795/795 (97 files — +9 the two new gates)** × 2 + the coverage ratchet exit 0 · tsc 0 · eslint 0 · `build:server` green + the prod-CSP smoke **5/5** · e2e:full **53/53** (on the remediated tree — 18+19+16 in the ordered chunks) · the no-backend CI shape **15P/38S** · rls_smoke **13/13** · **mobile-nav 17/17 + the translate probe PASS** · the p46/p62/p63/p72f3 probes re-PASS · `make lint-mechanical` 0 · `make lint-scripts` 0 · mypy **823/823** · ruff production 0 · ruff tests E501 0 · RESET OK (12/0/1417.00) · 8 screenshots (536-543) DOM-truth asserted + pixel-verified · npm audit 0 + `--omit=dev` 0 · pip-audit 0 · the schema drift re-check zero (99 policies).

#### 🎉 P72 Sprint: The CI-Health Pass (the CI Pipeline RED on Main Closed — the Playwright-Install Infra Drift + the safety Lane's Self-Defeating Catch-22 Retired for the pip-audit CI Step, and the Three Never-Referenced Production Pins Deleted RED-first + the No-Dead-Dependencies Standing Gate) — 2026-12-01 (session 164)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P72.md` (validated against the codebase before execution; every finding proven live by this session's own probes). This sprint ran on a FULL-SURVIVAL recycle (the repo git-pulled to `2528b594`; PG 17, Redis, the backend venv, node_modules + playwright chromium all survived) and every P71 baseline number reproduced exactly before any change (pytest 1270P/0S · vitest 786/786 · e2e:full 53/53 · rls_smoke 13/13 · mobile-nav 17/17 + translate PASS · mypy 823/823 · npm audit 0 + pip-audit 0 — ZERO matrix drift; the findings below are the fresh audit's own).

- ✅ **P72-M1 (Critical): the CI pipeline RED on main — the first sprint to walk the pipeline's own live status (the fresh seam).** The last three pushes (the P70 + P71 batches + the session-log commit) ALL carry failed `LedgerSG Enterprise CI` runs (read live from the public GitHub API this session): the E2E job fails at the Playwright-chromium install step (exit 1 on the drifting ubuntu-latest image — while the same pinned `@playwright/test 1.58.2` + its chromium build download and run green in the dev sandbox, e2e 53/53), which masks the security-scan job (needs-gated skip) whose `safety check` can NEVER pass again: safety 3.8.1 itself requires `filelock<4.0` while its own DB flags every filelock ≥3.20.4 — proven live on the exact CI-shaped tree (exit 64, 14 findings in 2 packages) — the self-defeating catch-22. The repair: the e2e job's runner pinned to `ubuntu-24.04` + one bounded install retry; the security-scan's gating auditor swapped safety → **pip-audit** (the PyPA auditor over the authoritative PyPI advisory DB — the P71 report's suggested-next, institutionalized as the CI step; 0 findings verified live on the exact CI-shaped install); the stale header count brought to the live number.
- ✅ **P72-M2 (the headline dead-weight register): THREE never-referenced production pins deleted RED-first + the no-dead-dependencies standing gate.** `pydantic==2.12.5` (the "Internal validation" pin — zero imports/settings/references repo-wide, and it carried the live safety-DB advisory SFTY-20261029-23230), `structlog==25.5.0` (the "Structured logging" pretense — zero references; the logging config uses Django's standard handlers), `argon2-cffi==25.1.0` (the stronger hasher never wired — PASSWORD_HASHERS never overridden, the default PBKDF2 serves; the security-shaped capability protecting nothing, the exact P69 never-applied-permissions precedent) — all deleted (the P68 py-moneyed class, now with its own gate: `tests/security/test_no_dead_dependencies_p72.py` — RED the 3-pin register → GREEN 9/9). The inertness proof: the suite **1270P/0S → 1279P/0S ×2** (moved by the gate's own 9 tests only, on a venv re-created from the cleaned manifest).
- ✅ **P72-M3: the dev-chain close.** `pre-commit==4.5.1` retired from the dev group (no `.pre-commit-config.yaml` exists anywhere — the tool can never run a hook; its only living function was transitively supplying PyYAML to the p63 wiring probe) + the explicit `pyyaml==6.0.4` dev pin (the probe's real dependency, made explicit) — with the `virtualenv → python-discovery → filelock` chain (13 advisories in the safety DB) leaving the manifest-resolved tree entirely.
- ✅ **A finding raised and RETRACTED within the session (the honesty note): the CI trigger LOOKED byte-corrupted (`branches: ain]` in every tool read — grep, cat -A, even a Python repr) until the hex dump proved the on-disk bytes are literally `branches: [main]`.** The two-character eat lives in the agent-tooling DISPLAY layer (reproduced live on this session's own outputs); the write path is clean. The P10 comment's "display artifact, not file corruption" conclusion CONFIRMED — this time with hex-level evidence; the trigger untouched.
- ✅ **The standing concerns re-proven (NINTH consecutive sprint): mobile-nav 17/17 + the translate probe PASS — NO TailwindCSS v4 bug** (e2e:full 53/53 + the CI shape 15P/38S); the vitest + playwright suites validated present + CI-wired; the schema-vs-live drift re-check zero (99 policies byte-identical); the `.env.example` zero-drift sweep holds; the mypy ratchet 823/823 unchanged; the outdated-package register formally swept (18 pip + 14 npm top-level entries — deliberate conservatism, each its own decision).

#### 🎉 P71 Sprint: The Dependency-Health + Dead-Migration-Surface Pass (the pytest Advisory PYSEC-2026-1845 Closed In-Range, the Dead Migration Surface Deleted RED-first + the Migration-Surface Standing Gate, and the URL/Route-Table Walk Closed Empty) — 2026-12-01 (session 162)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P71.md` (validated against the codebase before execution; every finding proven live by this session's own probes). This sprint ran on a FULL-RECYCLE fresh host (the sandbox was wiped: the repo re-cloned, rootless PG 17 re-installed via `docs/setup_pg_z.sh`, both databases re-created + `database_schema.sql` re-loaded, Redis re-installed rootless, the venv + node_modules + playwright chromium re-created, the substrate bootstrapped + reset to canonical — RESET OK 12/0/1417.00) and every P70 baseline number reproduced exactly before any change (pytest 1257P/0S ×2 · vitest 786/786 ×2 · e2e:full 53/53 · rls_smoke 13/13 · mobile-nav 17/17 + translate PASS · mypy 825/825 · npm audit 0 — ZERO matrix drift this sprint; the two findings are the fresh audit's own, not drift).

- ✅ **P71-M1: the pytest advisory PYSEC-2026-1845 (CVE-2026-57845, CVSS 6.8 — the `/tmp/pytest-of-{user}` local-access pattern), closed in-range.** The sprint's new audit lane (pip-audit, the Python-side analog of the P70 npm-audit walk) found 2 known vulnerabilities in 1 package: `pytest==9.0.2`, the dev-group exact pin — never shipped in the production image. Fixed by the pin edit `pyproject.toml` `pytest==9.0.2 → 9.0.3` (the patched release in the same 9.0.x line; 9.0.3 is the advisory's own recorded fix version). The RED→GREEN proof: pip-audit 2 findings → **0**; the inertness proof: the full suite ×2 consecutive runs moved by the new gate's own 13 tests only.
- ✅ **P71-M2 (the headline dead-code seam): the dead migration surface — the P70 report's own suggested-next class, closed RED-first.** The tree's LAST migrations directory — `common/migrations/` (the `0001_create_schemas.py` Django migration whose SQL carries `GRANT USAGE ... TO PUBLIC` — a posture-inconsistent artifact if it ever ran; the `0009_fiscal_period_label.sql` orphan note duplicating columns already in the shipped `database_schema.sql`) — plus the `pre_migrate` signal handler + wiring in `common/apps.py` (the scaffold-era schema-creation pretense: the event never fires — migrations are never run; the documented mechanism is `psql -f database_schema.sql` per DEPLOYMENT §4, and a migrate-run DB is itself documented as a deviation) — all deleted, zero references repo-wide (verified live). The NEW **no-dead-migrations standing gate** `tests/security/test_no_dead_migrations_p71.py` (no LOCAL app may ship a `migrations/` directory; no LOCAL app-config may register a `pre_migrate`/`post_migrate` handler; synthetic-only self-tests) — **RED the register → GREEN 13/13**.
- ✅ **The URL/route-table seam — walked + closed EMPTY with evidence** (the P70 suggested-next's other class): `scripts/p71-probe-url-table.py` enumerated 85/85 leaf routes through Django's own resolver — every routed view is alive by construction (the dead-view class closed by the P69 gate), and the route NAMES are the deliberate documentation convention (zero `reverse()` consumers by design — the frontend consumes literal paths through `api-client.ts`). A URL name is one-argument metadata, not a dead def: not the deletion class.
- ✅ **The standing concerns re-proven (EIGHTH consecutive sprint): mobile-nav 17/17 + the translate probe PASS — NO TailwindCSS v4 bug** (e2e:full 53/53 + the CI shape 15P/38S); the vitest + playwright suites validated present + CI-wired; the schema-vs-live drift re-check **zero drift** (99 policies byte-identical); the `.env.example` zero-drift sweep holds; the mypy ratchet re-pinned DOWNWARD **825 → 823** (the dead register carried 2 errors).

#### 🎉 P70 Sprint: The Gate-Health Pass (the Standing Matrix's Own Drift — the E501 in the Shipped P69 Gate File, the New cross-spawn Critical Advisory, and the Dead Settings Keys) — 2026-12-01 (session 160)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P70.md` (validated against the codebase before execution; every finding proven live by this session's own probes). This sprint ran
on a FULL-SURVIVAL recycle (the repo, PG, Redis, the venv, node_modules AND the daemonised dev stack [:3000 + both backends] all survived); the substrate was reset to
canonical and every P69 baseline number reproduced exactly before any change (pytest 1247P/0S · vitest 786/786 · e2e:full 53/53 · rls_smoke 13/13 · mobile-nav 17/17 +
translate PASS · mypy 825/825 · RESET OK 12/0/1417.00) — with two matrix drifts standing as the sprint's own findings: the shipped P69 gate file carried an E501 line over
the tests-tree floor, and a new cross-spawn critical advisory had landed on the dev-only eslint chain.

- ✅ **P70-M1 (the headline): the standing matrix's own drift — the shipped P69 gate file violates the E501 gate it ships under.**
`tests/security/test_no_dead_contract_classes_p69.py:115` was 103 characters — over the tests tree's 100-column ruff E501 floor; the standing matrix's documented
"ruff tests E501 0" did not hold on the pushed tree. The irony is the point: the gate file that enforces the dead-code register was itself the live violation of the
mechanical register. Fixed by the surgical wrap (semantics byte-identical); the ruff E501 gate IS the RED test — RED 1 → GREEN 0 (repaired, not suppressed); the P69 gate
re-run 9/9 unchanged through the wrap.
- ✅ **P70-M2: the cross-spawn critical advisory (GHSA-ghv9-86vm-4v8m), closed in-range.** `npm audit` showed 1 critical (cross-spawn 7.0.0–7.0.6, command injection on
Windows when spawning batch files) on the dev-only `eslint@9.39.3 → cross-spawn@7.0.6` chain; the exposure honestly bounded live: `npm audit --omit=dev` → **0**
(the production bundle is clean). Fixed via the package manager's own `npm audit fix`: cross-spawn 7.0.6 → **7.1.2** — the patched release INSIDE eslint's `^7.0.6`
semver range (no override forcing, no engine-floor conflict — the cross-spawn 8 major requires Node ≥ 22.13, incompatible with the web CI's Node 20 runner; the
in-range 7.1.2 is the compatible fix). The diff: 3 lockfile lines. Verified inert on the bumped tree: eslint 0 · tsc 0 · the full vitest 786/786 + build:server +
prod-CSP 5/5 + e2e:full 53/53 re-run.
- ✅ **P70-M3: the dead settings tier — 4 zero-reader keys deleted + the NEW settings-tier standing gate (RED-first).** The P69 report's own suggested-next seam: a
settings-assignment reference walk (module-level `UPPER_CASE` assignments in `config/settings/*.py`, the Django/Celery/CORS/ratelimit/DRF framework-contract keys the
skip set) found four dead keys — `MONEY_PRECISION`, `DISPLAY_PRECISION`, `DEFAULT_CURRENCY` (the scaffold-era decimal/financial trio in base.py — never read by any
code; the live precision handling is the documented `money()` convention and the per-document currency carried since the P33 currency-truth closure) and `MIGRATE =
False` (testing.py — a no-op assignment; Django has no `MIGRATE` settings key, the real test-path migrations block has always been the pytest.ini `--no-migrations`
addopt) — with the misleading pytest.ini narrative corrected alongside. The NEW standing gate
`tests/security/test_no_dead_contract_classes_p70_settings.py` pins the tier (RED the 4-key register → GREEN 0; synthetic-only self-tests; the gate file itself written
within the 100-column floor — M1's lesson encoded from birth; the gate's walk caught the 3 scaffold-era keys the session's first hand-probe had missed in its truncated
output — the gate's walk is the authoritative complete register, the P69 lesson again).
- ✅ **P70-M4: the standing audits + the corpus truth pass** — the mobile-nav verdict: **working as expected, NO TailwindCSS v4 bug — the SEVENTH consecutive sprint
of live proof** (17/17 audit + the translate probe PASS + e2e:full 53/53 + the CI-shape 15P/38S); the vitest/playwright suites validated present + CI-wired (the standing
ask — no gap); the e2e fixture surface closed EMPTY with evidence (14 self-contained specs, zero fixtures/helpers); the schema-vs-live drift re-check (99 RLS policies +
the full pg_dump surface, identical — zero drift); npm audit 0 (repaired); the p46 marker-reuse probe re-PASS; the README badge arithmetic recomputed honestly
(**2096 = 1257 + 786 + 53**); DEPLOYMENT §7 (1257P/0S) + §16 (the P70 walk); the API guide's P70 addendum (no API-surface change; the guide's surfaces re-validated
live: login → organisations → documents → aged → dashboard → contacts → payments byte-stable); the `.env.example` P70 zero-drift entry; the screenshots 512–519 on the
reset canonical substrate (DOM-truth asserted + pixel-verified).

#### 🎉 P69 Sprint: The Dead Contract Layer (the Serializers/Permissions/Exceptions/Model Members the P68 Gate Never Walked — plus the Web Dead-Export Mirror) — 2026-12-01 (session 158)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P69.md` (validated against the codebase before execution; every deletion proven dead by live reference sweeps). This sprint ran on a
FULL-SURVIVAL recycle (the repo, PG, Redis, the venv, node_modules AND the daemonised dev stack [:3000 + both backends] all survived); the substrate was reset to canonical and
every P68 baseline number reproduced exactly before any change (pytest 1238P/0S · vitest 783/783 · e2e:full 53/53 · rls_smoke 13/13 · mobile-nav 17/17 + translate PASS · mypy 849/849 ·
RESET OK 12/0/1417.00).

- ✅ **P69-M1 (the headline, proven live): the dead contract layer — 27 zero-reference defs on the seams the P68 gate never walked.** Twelve never-routed DRF serializer classes (GSTCalculationResponseSerializer, DocumentGSTSummarySerializer, F5BoxDataSerializer, DocumentSummarySerializer, JournalEntryUpdateSerializer, the two same-named TrialBalanceSerializers [journal + coa] + the TrialBalanceEntrySerializer cascade, AccountBalanceSerializer, EntryTypeSerializer, AccountHierarchySerializer, AccountTypeSerializer, TokenResponseSerializer); four never-applied permission classes (CanManageUsers, CanManageCoA, CanExportData, ReadOnly — security-shaped capability protecting nothing); four never-raised exception classes (UnbalancedEntryError, PeriodClosedError, GSTCalculationError, InsufficientFunds); six dead model members (the abstract SequenceModel no concrete model inherits, AppUser.get_organisations, Role.get_system_roles — its OWNER/MANAGER/VIEWER dict duplicated inline by the live _assign_owner_role — FiscalPeriod.is_locked, UserOrganisation.is_pending, Organisation.gst_filing_periods_per_year, the InvoiceDocument.generate_sequence cascade); the flat-service AccountService.get_account_by_code (in apps/coa/services.py — the single-file service module the P68 gate's directory-only glob never walked, the seam hole this sprint's gate closes); and the never-read get_current_user_id contextvar getter + its dead store. Two NEW standing gates pin the class, both RED-first: `tests/security/test_no_dead_contract_classes_p69.py` (the whole-tree reference walk over the contract seams, RED the 27-name register → GREEN 0) and `src/__tests__/dead-exports.test.ts` (the web symbol tier — no fully-dead exported symbol, RED 24 findings → GREEN 0). The suite moves **1238P/0S → 1247P/0S** (+9 the backend gate; the deletions remove zero tests — none of the 27 was ever referenced by any test); vitest **783 → 786** (+3 the web gate, two consecutive runs); the mypy ratchet re-pinned DOWNWARD **849 → 825** (the shrink-only ratchet's own documented convention).
- ✅ **P69-M2 (the web mirror): 28 fully-dead exported symbols deleted** — the runtime helpers (formatNumber, truncateText, sleep, formatBankAccountName, formatTransactionAmount/Date, formatPaymentAmount, getPaymentMethodDisplay), the never-called factories (createEmptyBankTransactionInput, createEmptyReceivePaymentInput, createEmptyMakePaymentInput, createMockDashboardMetrics), the dead type aliases (PayNowType, ImportSource, GSTThresholdStatus, AlertSeverity, ComplianceAlert, GSTPeriod, CustomerInput, PaymentType, PaymentAllocationInput + the PaymentMethod/bankTransactionInputSchema/parseMoney/formatMoneyWithCurrency cascades) and the two never-rendered skeleton components (SkeletonStat, SkeletonList) — with the barrel re-export and the format.ts pair cleaned; every referenced schema/const stays (the 64 export-only symbols — the shadcn vendored surface + the hooks' file-local interfaces — are the kept convention).
- ✅ **P69-M3: the standing audits + the corpus truth pass** — the mobile-nav verdict: **working as expected, NO TailwindCSS v4 bug — the SIXTH consecutive sprint of live proof** (17/17 audit + the translate probe PASS + e2e:full 53/53 + the CI-shape 15P/38S); the vitest/playwright suites validated present + CI-wired (the standing ask — no gap); the schema-vs-live drift re-check re-run (99 RLS policies + the full pg_dump surface, identical — zero drift); npm audit 0; the p46 marker-reuse probe re-PASS; the README badge arithmetic recomputed honestly (**2086 = 1247 + 786 + 53**); DEPLOYMENT §7 (1247P/0S) + §16 (the P69 walk); the API guide's P69 addendum (no API-surface change — the deleted serializers were never routed; the guide's surfaces re-validated live: login → organisations → documents → aged → dashboard → contacts → payments byte-stable); the `.env.example` P69 zero-drift entry; the screenshots 504–511 on the reset canonical substrate (DOM-truth asserted + pixel-verified).

#### 🎉 P68 Sprint: The Dead Seam (the P0/L-06 Residue Closed on Both Stacks) — 2026-12-01 (session 156)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P68.md` (validated against the codebase before execution; every deletion proven dead by live reference sweeps). This sprint ran on a
FULL-SURVIVAL recycle (the repo, PG, Redis, the venv, node_modules and the :3000 web server survived; only the two daemonised backends were re-daemonised); the substrate was
reset to canonical and every P67 baseline number reproduced exactly before any change (pytest 1236P/0S · vitest 786/786 · e2e:full 53/53 · rls_smoke 13/13 · mobile-nav 17/17 +
translate PASS · mypy 859/859 · RESET OK 12/0/1417.00).

- ✅ **P68-M1 (the headline, proven live): the P0 audit's L-06 dead-code register — "Delete; one money type only" — closed after 47 sprints, on BOTH stacks.** Eight zero-reference service-layer methods (GSTCalculationService.calculate_tax_inclusive_gst + validate_gst_precision, GSTReturnService.get_f5_json — the P0 L-06 item itself, de-phantomed in P0 and kept dead ever since, TaxCodeService.validate_tax_code_for_invoice + get_current_gst_rate, and the three private TransmissionService _get_*_service helpers), the test-only `Money` class in common/decimal_utils.py (production code exercised only by its own unit tests — the repo's documented convention is `money()`), the never-imported `py-moneyed==3.0` backend dependency, the never-imported `next-themes` web dependency, and the never-rendered `match-suggestions.tsx` banking component (its only importer was its own test; no backend payment-match endpoint exists; landed in the pre-P0 scaffold era 2026-03-06). Every deletion was proven dead by the session's own reference sweeps before the plan was written. Two NEW standing gates pin the class, both RED-first: `tests/security/test_no_dead_service_methods_p68.py` (a whole-tree reference walk — no service-layer def may be zero-referenced; its self-tests prove the sanctioned shapes tolerated; RED 8 findings → GREEN 0) and `src/__tests__/orphan-graph.test.ts` (an import-graph reachability walk from the Next.js entry surface with dynamic-import resolution — RED 1 finding → GREEN 0). The suite moves **1236P/0S → 1238P/0S** (−7 the Money tests +9 the backend gate); vitest **786 → 783** (−6 the component's tests +3 the web gate); the mypy ratchet re-pinned DOWNWARD **859 → 849** (the deletions shrink the count — the shrink-only ratchet's own documented convention).
- ✅ **P68-M2: the standing audits all re-walked** — the mobile-nav verdict: **working as expected, NO TailwindCSS v4 bug — the FIFTH consecutive sprint of live proof** (17/17 audit + the translate probe PASS + e2e:full 53/53 + the CI-shape 15P/38S); the vitest/playwright suites: validated present and CI-wired (no gap); the schema-vs-live drift check (NEW this session): a scratch DB loaded from the shipped `database_schema.sql` compared against the live dev DB — **all 99 RLS policies byte-identical and the full pg_dump schema-only surfaces identical** (the SQL-First source-of-truth contract holds); the tautology sweep over the backend tests tree + the vacuous-shape sweep over the web suites: 0 findings (the suite-health register holds at the zero-skip state); npm audit 0; the p46 marker-reuse probe re-PASS.
- ✅ **P68-M3: the corpus truth pass** — the README Test Suite Breakdown brought to the live numbers (1238/783/53 — the badge arithmetic recomputed honestly: **2074 = 1238 + 783 + 53**); DEPLOYMENT §7 (1238P/0S) + §16 (the P68 walk); the API guide's P68 addendum (no API-surface change — none of the deleted methods was ever routed; the guide's surfaces re-validated live: login → organisations → documents → aged → dashboard byte-stable); the `.env.example` P68 zero-drift entry; the coverage src/app/** floor re-measured at the shrunk surface (77→76 lines, 76→75 statements — the dead component's test-exercised lines left the tier's denominator, floor(measured)); the screenshots 496–503 on the reset canonical substrate (DOM-truth asserted + pixel-verified).

#### 🎉 P67 Sprint: The Last Dead Skip (the H-08 Vacuous Deferral — the Zero-Skip Suite) — 2026-12-01 (session 154)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P67.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on a
FULL-SURVIVAL recycle — the lightest class ever: the repo, PG, Redis, the venv, node_modules AND the entire daemonised stack (:8000, :8001, :3000)
all survived; the substrate was reset to canonical and every P66 baseline number reproduced exactly before any change.

- ✅ **P67-M1 (the headline, proven live): the suite's ONLY remaining skip was a VACUOUS test — the H-08 deferral's body was a docstring plus a sole unconditional `pytest.skip` (zero assertions) over functionality shipped in P5/C-2 the same day the deferral was registered.** `DocumentService.send_invoicenow` has created the real `PeppolTransmissionLog` row (status PENDING), queued the real Celery task and returned the real log id since P5 — the skip's own text ("send_invoicenow returns fabricated success until wired to TransmissionService") was stale by 40+ sprints, and the body it guarded never contained a single assertion (a distinct, worse class than the P66 dead skips: even unskipped it would have tested nothing). A fresh AST sweep of the whole tests tree found exactly ONE such shape. The fix: the test body WRITTEN to its documented contract (queue the real task · return the real transmission log id · the log row at PENDING) — proven by a probe BEFORE the plan was written, then RED-first via the new standing gate `tests/security/test_no_vacuous_skips_p67.py` (an AST walk: no test function may be a docstring + a sole unconditional `pytest.skip(...)` call — the gate's self-tests prove the sanctioned shapes [skipif, the conditional runtime skip with assertions after the guard] stay tolerated) — RED 1-finding → GREEN 6/6. The suite moves **1229P/1S → 1236P/0S — the ZERO-SKIP suite**, two consecutive full-suite runs.
- ✅ **P67-M2: the audit-log read-side review concluded (the register's suggested next, with live evidence)** — a self-set tenant context as `ledgersg_app` exposes any org's rows (1,333 audit rows · 27 documents · 18 journal entries measured under a rolled-back probe; 0 rows without the context — RLS holds); the caller-settable-GUC ground truth every tenant table's SELECT policy carries. Registered as the reviewed architectural limit: no API endpoint reads `audit.event_log` (re-verified); a DB-layer closure would need per-table SECURITY DEFINER read functions — a migration-weight change with no current consumer. The write side stays fully closed (P64/P65).
- ✅ **P67-M3: the corpus truth pass** — DEPLOYMENT §7 (1236P/0S — the zero-skip suite + the genealogy) + §16 (the P67 walk); the API guide's P67 addendum (no API-surface change; the send-invoicenow contract the guide documents re-validated live); the `.env.example` P67 zero-drift entry; the screenshots 488–495 re-captured on the reset canonical substrate (DOM-truth asserted + pixel-verified). The mobile-nav standing verdict: **working as expected, NO TailwindCSS v4 bug — the FOURTH consecutive sprint of live proof** (17/17 + the translate probe PASS).

#### 🎉 P66 Sprint: The Dead Rate-Limit Security Matrix (4 Never-Executing Tests, 3 Never-Runnable As Written) — 2026-12-01 (session 152)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P66.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on a
SHALLOW recycle — the repo, PG (binaries + data + socket), Redis, the venv, node_modules AND the :3000 web server all survived; only the two
daemonised backends died and were re-daemonised; every P65 baseline number reproduced exactly before any change.

- ✅ **P66-M1 (High — the headline, every defect proven live): the rate-limit security matrix was dead weight — 4 tests permanently skipped, 3 of them never-runnable as written; the 429 truth was unpinned.** The suite's `5 skipped` hid: **(a)** the register 5/hour and **(b)** login 10/min rate-limit tests (hard-skipped "Requires Redis" while Redis is the testing cache backend itself AND the CI redis:7 service — both PASS once actually run, proven by execution); **(c)** the DRF banking-throttle test — never-runnable: a nonexistent URL (`/api/v1/orgs/.../banking/accounts/`, 404 live), a pre-constraint-era `BankAccount` payload (NOT-NULL `gl_account` + the P9 nullable-PayNow `paynow_type=None`), and the never-could-pass root cause — **DRF binds BOTH `throttle_classes` (`views.py:111`) and `THROTTLE_RATES` (`throttling.py`) as IMPORT-TIME class attributes**, so `@override_settings(REST_FRAMEWORK=...)` can never rebind them; the fix monkeypatches BOTH (pytest auto-restores); plus the counter-isolation design — the rate-limit counters persist in the shared Redis db1 with TTL = the window (register's 5/hour → 3600s, measured), so every rate test flushes the `*ratelimit*`/`*throttle*` keys first (the unanchored globs matter: the keys carry the `:1:` db prefix and NO separator after `ratelimit`); **(d)** a STALE skip on the trial-balance contract test (its documented `coa.account_balance` view dependency was retired in P0/A-3 — the body passes unchanged, proven). The standing gate `tests/security/test_no_dead_skips_p66.py` (an AST walk: no unconditional `@pytest.mark.skip` may land again; `skipif` + runtime `pytest.skip` are the sanctioned shapes) — RED 4-finding → GREEN 6/6, CI-wired the day it is born. The suite moves **1219P/5S → 1229P/1S** (the only remaining skip is the registered H-08 deferral), two consecutive full-suite runs (the cross-run isolation proof).
- ✅ **P66-M2: the registered flake closed** — the auth-provider-session `waitFor` calls moved to the file's own explicit `{timeout: 3000}` convention (the 1s default was the margin that produced P65's one transient 2-failure coverage run; the file green in isolation 3× + the full coverage run green twice since).
- ✅ **P66-M3: the corpus truth pass** — DEPLOYMENT §7 (1229P/1S + the P66 walk in §16) + the §9 rate-limit spot-check note (the 429 contracts now pinned by executing tests, CI's redis:7 included); the API guide's P66 addendum (no API-surface change; the counter-persistence operational note); the `.env.example` P66 zero-drift entry; the screenshots 480–487 re-captured on the reset canonical substrate (DOM-truth asserted + pixel-verified). The mobile-nav standing verdict: **working as expected, NO TailwindCSS v4 bug — the THIRD consecutive sprint of live proof** (17/17 + the translate probe PASS).

#### 🎉 P65 Sprint: The Audit-Log SECURITY DEFINER Writer (The Full Closure of the Write Surface) — 2026-12-01 (session 150)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P65.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on a
SHALLOW recycle — the repo, PG (binaries + data + socket), Redis, the venv and node_modules all survived; the stack re-daemonised and every P64
baseline number reproduced exactly before any change.

- ✅ **P65-M1 (High — the headline, both shapes proven live as `ledgersg_app`): the audit-log write surface — fully closed.** Two shapes remained reachable under the §18 scoped policy: **(a) the NULL-org noise forgery** — a direct INSERT with `org_id NULL` and an arbitrary action/entity/payload landed (row id 716, then cleaned); **(b) the context-setting bypass** — `set_config('app.current_org_id', X)` followed by a matching INSERT satisfied the §18 policy's own scoped branch (the ground truth the policy compares against is caller-controllable). The fix is the schema v1.2.4 §19 block: **`audit.append_event` (SECURITY DEFINER, the log_change search_path discipline) is the ONLY INSERT path, with the org DERIVED from a live whitelisted subject row** — the audited entity itself (or, for the import-batch and post-delete shapes, the bank_account/payment anchor), the acting user's default membership for the LOGIN/LOGOUT auth shape — never a caller-supplied parameter, never the tenant context. **The INSERT policy is DROPPED** — direct INSERT is denied for every non-superuser shape. The emission layer migrates to the `AuditEventLog.emit` helper (the 11 ORM sites drop their org_id argument; `_emit_auth_audit` sheds the P64 SET LOCAL machinery — the function derives the org itself). The standing gate `tests/security/test_audit_log_secdef_writers_p65.py` (11 scenarios) — RED 9/11 → GREEN 11/11, CI-wired the day it is born; the P64 gate's now-inverted scenarios updated in place (it rejects strictly more). Live proofs: both forgery shapes now REJECTED as `ledgersg_app`; a live login on the :8001 app-role instance lands its LOGIN row with the org through the definer path; rls_smoke 13/13 re-run; the full suite 1219P/0F/5S.
- ✅ **P65-M2: the vitest per-glob coverage tiers raised at the engine-measured floor** — the registered P64 json-aggregation follow-up, measured by the threshold engine's own probe-run actuals: **lib 75/57/80/75, hooks 57/49/51/58, app 77/66/74/76** (floor(measured), never lowered; components/providers/shared already at their floors). `npm run test:coverage` exit 0 at the raised floors, two consecutive runs, 786/786 unchanged.
- ✅ **P65-M3: the corpus truth pass** — DEPLOYMENT §4's verification queries now expect NO INSERT policy + the pinned `append_event` proconfig + the §19 in-place block for existing v1.2.3 databases; §7's expected count 1219; §13's ladder gains the v1.2.3 → §19 line; §12.3 gains the two REJECTED-forgery live checks; the API guide's P65 addendum (no API-surface change); the `.env.example` P65 zero-drift entry.

#### 🎉 P64 Sprint: The Audit-Log INSERT Forgery Surface (Proven Live) + The Honest Coverage Ratchet — 2026-12-01 (session 148)

Source: `docs/REMEDIATION_PLAN_2026-12-01_P64.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on the SIXTH recycle (the DEEPEST class since P49: the repo, the venv, node_modules, Redis AND the PG binaries + data dir were all taken) — the §1–§11 fresh-host path ran end-to-end from nothing, and every P63 baseline number reproduced exactly BEFORE any change (1199P/5S · vitest 786/786 · e2e:full 53/53 · rls 13/13 · mobile-nav 17/17 + translate PASS · RESET OK 12/0/1417.00).

- ✅ **P64-M1 (High — the headline, proven live as `ledgersg_app`): the audit-log INSERT `WITH CHECK (TRUE)` forgery surface — closed after 46 sprints on the register.** A forged foreign-org audit row landed (id 322) under the v1.2.2 policy; the fix is the schema v1.2.3 §18 block — the scoped INSERT + SELECT policies preserving the two legitimate shapes (the pre-org LOGIN row [P11/M-8] + the org-scoped emission under the tenant context) and rejecting foreign-org forgeries. **The second face, also proven live:** the ORM's `INSERT ... RETURNING` read is governed by the SELECT policy, so pre-org LOGIN/LOGOUT rows never landed in production under the app role (silently swallowed — the suite ran as the superuser and never saw it); the SELECT NULL branch restores them. Coordinated fix: the `_emit_auth_audit` tenant-context set (the middleware's own SET LOCAL pattern). The standing gate `tests/security/test_audit_log_insert_policy_p64.py` — RED 4/7 → GREEN 7/7, CI-wired the day it is born (the P63 class does not recur). Live proofs: the forged insert now REJECTED; a live login on the :8001 app-role instance lands its LOGIN row with the org; rls_smoke 13/13 re-run; the full suite 1207P/0F/5S.
- ✅ **P64-M2: the vitest whole-suite coverage ratchet bumped at the session-measured floor (73/62/70/73 → 74/63/71/74)** — the config's own convention ("bump as coverage improves"), applied for the first time since P28; the measured floor was 74.22/63.57/71.99/74.87. The vitest + playwright test suites (the user's standing ask): validated PRESENT and CI-wired (the coverage ratchet + the no-backend e2e subset) — no gap existed; the honest bump + the validation recorded.
- ✅ **P64-M3: DEPLOYMENT restructured as the step-by-step guide** — the 437-line revision preamble moved verbatim to the §16 appendix at the end; the guide (the §0 one-page production path + §1–§15) now leads the document. §4 gains the v1.2.3 verification query + the §18 in-place block; §13 gains the v1.2.2 → §18 mapping line; §12.3 gains the live login-audit-row check.
- **The mobile-nav verdict (the standing concern): working as expected, no TailwindCSS v4 bug** — re-proven live twice-verified this session (the 17/17 audit incl. the `[v4] space-y explicit-margin trap check` + the translate probe PASS with 7 mid-flight samples + the e2e:full 53/53 incl. the P23/FE-M1 compiled-contract spec + the CI-shape 15P/38S incl. the 4 mobile-nav-ci specs).

#### 🎉 P63 Sprint: The Gates That Never Ran in CI + The Installer's Partial-Survival Hole — 2026-11-30 (session 146)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P63.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on the FIFTH recycle (a SHALLOWER class: only the repo was taken; the PG data dir + root + deb cache SURVIVED — the §3 data-dir repair + the fixed script's re-extraction restored the stack without any initdb, and every P62 baseline number reproduced exactly BEFORE any change). Zero production source changes — the runtime diff is one CI workflow step, the setup script's one-condition guard, the probe's dead-line cleanup, the new wiring probe, and docs.

- ✅ **P63-M1 (Medium — the headline): the P62 gate that never ran in CI.** `scripts/p62-probe-test-db-contract.py` — the "standing probe" of P62-C1 (the `.env` DB_NAME leak + the addopts guard) — was referenced by ci.yml's version comment and DEPLOYMENT §7 but executed by **no CI job** (verified by YAML walk: 8 backend-tests steps, none run it). The exact P59 defect class: a gate that exists, is documented as standing, and gates nothing on any push — a future regression of the env-only `DB_NAME` read or of the `pytest.ini` guard would pass every CI run. The fix: a new `backend-tests` step (after the install step; the probe needs no database — S1 stages its own `.env`, S2 verifies the job's own `DB_NAME` env-var contract) running it exactly as locally (`working-directory: ./apps/backend`, `python ../../scripts/p62-probe-test-db-contract.py`) + the probe's dead double-set cleaned (`config.settings.development` was set then immediately overwritten — confusing in a file about to join CI). **The new wiring probe** `scripts/p63-probe-gate-wiring.py` — RED (S2 no step runs the p62 probe; S3 the setup guard is share-side blind; S4 §3 lacks the note; S1 the YAML-parse control green) → GREEN **4/4**; the p62 probe re-proven **5/5 in the CI shape**.
- ✅ **P63-M2: `docs/setup_pg_z.sh`'s extraction-skip guard checked only the binary — a partially-survived `pg/root` fails confusingly at server start (proven live this session).** The fifth recycle kept `usr/lib/postgresql/17/bin/initdb` but dropped `usr/share/postgresql/17/timezonesets` → the script skipped the idempotent re-extraction → `pg_ctl start` died: `FATAL: could not open directory ".../timezonesets"` (16:06:52, this session's own log). The fix: the guard requires BOTH sides (the initdb binary AND the `timezonesets` share sentinel — re-extraction over a healthy tree costs nothing). GREEN by staged simulation: sentinel moved aside → `bash docs/setup_pg_z.sh` → the fixed guard re-extracts → "[pg] ready" → full stop/start cycle green, both databases intact. DEPLOYMENT §3 gains the partial-root recovery note (the composed shapes: re-run the script, then the P39 mkdir repair if the data-dir shape follows — both walked live this session).
- **The mobile-nav verdict (the standing concern): working as expected, no TailwindCSS v4 bug** — re-proven live on the remediated tree: the 17/17 audit + the translate probe PASS + the compiled-CSS companion (in the 786/786 run) + the CI-shape 15P/38S with both backends stopped + e2e:full 53/53.

#### 🎉 P62 Sprint: The Bare-Pytest Dev-DB Destruction — The .env DB_NAME Leak Into the Testing Settings + The Guard That Lives Only in the Makefile — 2026-11-30 (session 144)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P62.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on the FOURTH (and deepest) full-recycle fresh-host path (this recycle took the repo, venv, node_modules, Redis AND the PG data dir + binaries + deb cache — only the Playwright browser cache survived; the §3 install-from-scratch path walked end-to-end, and every P61 baseline number reproduced exactly BEFORE any change). Zero production source files in the diff — the runtime diff is the test-only settings block + `pytest.ini` + the new probe + docs.

- ✅ **P62-C1 (Critical — the headline, proven by execution TWICE this session): bare `pytest` destroys the DEV database on any host with `apps/backend/.env` present.** Three cooperating seams: (1) **the leak** — `config/settings/testing.py` read `DB_NAME` through decouple, whose `AutoConfig` walk stops at the dev `.env` (`DB_NAME=ledgersg_dev`), so `TEST.NAME` resolved to the DEV database (proven live: `{'NAME': 'ledgersg_dev', …}`); (2) **the drop** — pytest-django's default (no `--reuse-db`) is `create_test_db` on `TEST.NAME`: DROP DATABASE ledgersg_dev, recreated empty; (3) **the migration run** — without `--no-migrations`, pytest-django migrated the empty shell (`django_migrations` + `django_content_type` into `core`, nothing else). The incident: `7 failed, 189 passed, 1022 errors`, `ledgersg_dev` at 2 tables, every auth endpoint 500ing. The fix: **`testing.py` reads `DB_NAME` from the ENVIRONMENT only** (`os.environ.get` — the CI env-var contract honored identically; the `.env` walk can no longer retarget the suite) **+ `pytest.ini` addopts carry `--reuse-db --no-migrations`** (a bare `pytest` is byte-equivalent to `make test`). The probe: `scripts/p62-probe-test-db-contract.py` — RED (S1 the leak resolves `ledgersg_dev`; S3 no addopts guard) → GREEN **5/5**. The purpose-proof by execution: a BARE targeted `pytest` run post-fix leaves `ledgersg_dev` untouched (38 tables + the substrate documents before = after) and the suite is green against `test_ledgersg_dev` — **1199P/0F/5S** (the documented contract, now true locally and in CI).
- ✅ **P62-M2: DEPLOYMENT §6's venv prerequisite documented (hit live on this fresh host).** `python3 -m venv` needs `ensurepip`, which a bare Debian host does not carry; the guide now documents the failure, the apt path, and the two rootless workarounds (a pip-carrying interpreter — this session's verified path — or `uv venv`).
- ✅ **P62-M3: the corpus truth pass** — DEPLOYMENT §4/§7, the backend + root `.env.example` notes, AGENTS §6, ci.yml's banner: "the suite runs against `test_ledgersg_dev`" was CI-true but locally false the whole time (the leak); post-P62 it is true everywhere, and the fresh-DB path after a schema change is the explicit `pytest --create-db`.
- **The mobile-nav verdict (the standing concern): working as expected, no TailwindCSS v4 bug** — re-proven live this session on the deepest rebuild yet: the 17/17 audit + the translate probe PASS + the compiled-CSS companion + the CI-shape 15P/38S with the backend stopped + e2e:full 53/53.

#### 🎉 P61 Sprint: The Ratchet's Last False Green — The No-Mypy Interpreter + The Scripts Register to Zero — 2026-11-30 (session 142)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P61.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on the FULLY-RECYCLED fresh-host path (the THIRD complete loss since P49: the clone, venv, node_modules, Redis and the repo gone; the PG data dir + binaries + the deb cache survived — repaired via the §3 runtime-subdir recreate, including the nested `pg_logical/snapshots`). Zero production source files in the diff except ONE documented noqa line (`common/exceptions.py` — the N818 decision).

- ✅ **P61-C1 (Critical — the headline): the mypy ratchet's no-mypy false green, proven by execution.** Running the ratchet under an interpreter that cannot import mypy printed **"RATCHET OK — 0/859"** and exited 0 — `python -m mypy` with no module exits rc=1 with "No module named mypy" on stderr and NOTHING on stdout; the P58-C2 crash guard (`rc not in (0,1)`) does not catch it, so 0 error lines <= the pin passed. The exact P58-C2 defect class (a gate passing while measuring nothing) surviving one seam deeper — and the MORE LIKELY CI shape (a skipped dev-extras install). Fix: **an rc=1 run with ZERO ` error: ` lines is a hard FAIL** (a real rc=1 from this strict config ALWAYS carries findings — the pin itself is 859 of them). Plus the latent NameError (the handler's `from exc` referenced an unbound name). The probe gains **S4** (the no-mypy interpreter fails loud) — probe now 4/4.
- ✅ **P61-M2: the scripts-tree E501 register CLOSED** — the ~27 genuine lines hand-wrapped (`scripts/p61_wrap_e501_scripts.py`; the three P59/P60/P61 wrap scripts carry file-level `# ruff: noqa: E501` — their long lines ARE the wrap-pair data, 101/128 of the findings); the compactor's best-effort close is `contextlib.suppress`; the p57 probe's placeholder-less f-string de-f'd. Every touched script's own probe re-run green: rls 13/13 · p57 4/4 · p58 5/5 · reset RESET OK.
- ✅ **P61-CFG: `make lint-scripts` now selects E501+S110+SIM105+F541** — the scripts/ closed set is 0 AND GATED (the S603/S606/E702/S108 dev-tooling shapes stay registered as intentional).
- ✅ **P61-M3: the N818 DECISION — keep `LedgerSGException`.** The name is the project's public exception vocabulary (18 usages, every API-guide example); the rename is churn with zero behavioral value. Closed with the documented `# noqa: N818` on the class — **ruff production is now 0**.
- **The mobile-nav verdict (the standing concern): working as expected, no TailwindCSS v4 bug** — re-proven live this session on the rebuilt stack: the 17/17 audit + the translate probe PASS + rls 13/13.

#### 🎉 P60 Sprint: The P59 Truths — The tsc Regression My Own Sprint Shipped + The Truth-Completion Sprint — 2026-11-30 (session 140)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P60.md` (validated against the codebase before execution). This sprint ran on the SURVIVED-workspace path (the repo, PG, venv and node_modules intact; only Redis restarted). Zero production source files in the diff — the code changes are ONE frontend test-file line, tests-tree line-wrapping, and docs.

- ✅ **P60-C1 (Critical — the headline): the P59 sprint shipped a tsc regression.** The P59 vitest companion (`shell-compiled-transition-css.test.ts`) carried `// @ts-expect-error — tailwindcss ships no exported types for compile()` — a FALSE premise on this tree (Tailwind 4.2.1 ships the types), so the directive was UNUSED and `npx tsc --noEmit` failed **TS2578**. The P59 session ran vitest + eslint on the new file but never re-ran the tsc gate after the diff — the CI frontend job would have failed on the next push (the P16 lesson — "a gate not run is a gate not enforced" — repeated at the local level). Fix: delete the directive. RED: tsc exit 1 (proven pre-fix); GREEN: tsc 0 + the companion 3/3 + eslint 0.
- ✅ **P60-T2: the P59 report file written** (`docs/REMEDIATION_2026-11-30_P59_REPORT.md`) — the artifact the P59 session's time budget could not write, recording the sprint's fixes AND its own shipped regression honestly.
- ✅ **P60-T3 (BE-P60-M3): the tests-tree E501 register CLOSED — 76 lines wrapped across 15 files.** `ruff format --line-length 100` cleared 59 (the formatter refuses to break string literals); the 17 string-literal remainder hand-wrapped (`scripts/p60_wrap_e501_tests.py` carries the exact pairs — the two XML fixtures get the long namespace attribute onto its own line, same XML semantics). **ruff E501 is now 0 across the WHOLE tree** (production closed by P59's 37). Verified: pytest 1199P/0F/5S (the XML fixtures still validate), lint-mechanical 0, mypy 859/859, ruff production 1 (the registered N818 only).
- ✅ **P60-T4/T5: the docs truth batch** — README/CLAUDE/AGENTS/PAD/SKILL version bumps; ci.yml's e2e comment (the "11 specs" → the real **15**) + the backend banner's P59/P60 lines + the ruff register comment (the E501/S110 closures); DEPLOYMENT's gate list + mypy 859 refs; the API guide's P59/P60 addendum (no API-surface change — both sprints are test-tree/tooling/docs).

#### 🎉 P59 Sprint: The CI Blind Spot — The Mobile-Nav Contract That Never Ran in CI — 2026-11-30 (session 138)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P59.md` → executed `a088f442` → the report written by P60: `docs/REMEDIATION_2026-11-30_P59_REPORT.md`. No database schema changes (v1.2.2 carries forward); no production source files (the P59 diff is test-tree + tooling + lint + logging-polish).

- ✅ **FE-P59-M1 (the headline): the mobile-nav contract now gates EVERY push.** The contract (the Tailwind v4 `translate` transition, the P13/H-2 visibility trap, the P12 overlay/Escape, the desktop band) only ever ran against a live dev stack — `mobile-nav.spec.ts` skips without E2E_API_URL; the CI e2e subset ran the 11 no-backend files only. The new `e2e/mobile-nav-ci.spec.ts` (4 tests) route-mocks the auth trio with faithful fixtures (the `session_hint` cookie, the real metrics shape), logs in through the REAL UI with NO backend, and asserts the compiled CSS. **CI proof: 15 passed / 38 skipped with the backend STOPPED**; the live e2e:full **53/53**. Two route-mocking lessons encoded in the spec: registration is LIFO (the catch-all goes FIRST), and a parenthesized mock token value breaks the auth flow.
- ✅ **FE-P59-M2: the vitest compiled-CSS companion** (3 tests) — the REAL globals.css + the Shell's REAL class list through the REAL Tailwind 4.2.1 `compile()` engine, asserting `transition-property: transform,translate,visibility`, the standalone `translate` property (not v3's transform matrix), the md: variants. RED-proven (dropping `translate` fails it).
- ✅ **BE-P59-M2: `make lint-scripts` + the CI step** (INFO-P58-1 closed) — the scripts/ tree joins the lint gates; 43 mechanical findings → 0; every touched script's own probe re-run green.
- ✅ **BE-P59-M3: the E501 production batch** — 37 lines wrapped; production E501 37 → 0; the wrap exposed `invoicing/tasks.py`'s missing `list[str]` params — the mypy count SHRANK: **859/860, honestly re-pinned to 859**.
- ✅ **BE-P59-M4: the S110 polish** — the four silent swallows log their root cause at debug; the fail-closed postures unchanged (pytest 1199P/5S).

#### 🎉 P58 Sprint: The Gate's Own Truths — The Ratchet That Could Not Run + The Compactor's Orphaned Reversals — 2026-11-30 (session 136)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P58.md` (validated against the codebase before execution; every fix RED-first). This sprint ran on the **FULLY-RECYCLED fresh-host path** (the SECOND complete loss since P49: the clone, the venv, node_modules, Redis AND the PG binaries AND the PG data directory were all gone — §1-§11 rebuilt end-to-end from nothing: PG 17 install → roles/databases → schema load [30 domain tables + 47 NUMERIC(19,4) columns] → Redis 8.0.2 rootless → venv [django 6.0.10] → npm ci → chromium-1208 → the daemonised :8000/:8001-as-`ledgersg_app`/:3000 stack → the §9 bootstrap → `make substrate-reset` → the canonical 12/0/aged 1417.00 — every documented count reproduced exactly). No database schema changes (v1.2.2 carries forward); no frontend changes (the counts stay 783/93 files + 49 e2e).

- ✅ **BE-P58-C1 (Critical — the headline): the ratchet's hardcoded venv path broke the CI gate it was born for.** `scripts/mypy_ratchet.py` invoked `apps/backend/.venv/bin/mypy` — the CI runner installs with `pip install -e ".[dev]"` into the setup-python interpreter and has NO `.venv`, so the P57 CI mypy step could never run green (FileNotFoundError on every push). Fixed: **`[sys.executable, "-m", "mypy"]`** — the ratchet now runs from ANY interpreter that can import mypy. RED: the venv-shape probe crashed with a FileNotFoundError traceback; GREEN: the same shape runs the gate clean.
- ✅ **BE-P58-C2 (Critical — the gate's own false green): the ratchet ignored mypy's exit code.** A crashed mypy (rc=2: bad config, plugin failure — the error on STDERR, ZERO ` error: ` lines on stdout) counted as "0 errors" and printed **RATCHET OK** — a gate that would pass forever while measuring nothing. Fixed: the returncode check (`rc not in (0,1)` → hard FAIL with the stderr surfaced) + the clean baseline-read guard (a corrupt pin is a gate failure, not a ValueError traceback). The crash shape proven live by the probe's S2: a poisoned plugins line flips the gate to `RATCHET FAIL — mypy itself crashed (rc=2)`.
- ✅ **BE-P58-C3 (Critical — the compactor's reversal-partner contract was dead in the direction it needs): orphaned REVERSAL journal entries survived every compaction.** The closure query `Q(reversed_by_id__in=ids) | Q(reversal_of_entry_id__in=ids)` — `reversal_of_entry` is NEVER populated anywhere (`JournalService.create_reversal` sets only `original.reversed_by`), so the reversal of a collected ORIGINAL was never found: the p47-style drift (a voided payment) left its REVERSAL entry in the "canonical" book forever. RED: mint the drift → compact → **2 orphaned REVERSAL entries survive a clean exit 0**. GREEN: the pointer-following closure (`Q(id__in=...values("reversed_by_id"))`) + the **two-phase JE delete** (phase 1 `is_reversed=True` sources, phase 2 the rest — the GC's proven dance around `chk_reversal_consistency`, which the Django collector's SET_NULL-before-delete semantics would otherwise violate) → **0 orphans, 12 canonical JEs, clean exit**.
- ✅ **E2E-P58-M1 (Medium): the reset gate gains the journal-entry assertions.** The P55 verification never looked at the journal — the exact blindness that hid C3. New: 0 REVERSAL-source entries, exactly 12 JEs (one per canonical document), and no canonical document carries a non-zero `amount_paid` (the H2 stale-allocation check). RED: on the orphaned book the OLD gate printed RESET OK (the false pass); the NEW gate fails with both journal problems named.
- ✅ **BE-P58-H1+H2+H3 (High)**: the compactor docstring's wrong canonical numbers corrected (13/2417 → **12/1635.00 raw/1417.00 netted**); payments deleted against SURVIVING canonical documents now get their `amount_paid`/`status` **recomputed** (the PaymentService.void arithmetic — the P16/L2 status ladder, InvoiceNow-evidence-aware); the Redis sweep hardened — the host/port derive from the parsed `REDIS_URL` (a dev stack whose Redis lives elsewhere gets the CONFIGURED universe swept, not silently neither), `socket_timeout=2` bounds a stalled Redis, the clients are closed, and the coa service's `account_balance:{account_id}` keys (300s TTL) are swept alongside the dashboard key.
- ✅ **BE-P58-M2 (Medium): the GC's blast-radius guards.** The collection was purely user-membership-derived — a probe user invited into a shared org (the demo org included) would take that org wholesale, and the user delete cascades `JournalEntry.posted_by` into OTHER orgs. New: **every collected org must be entirely probe-membered, and no collected user may have posted outside the set — violations ABORT the run before anything is deleted.** Proven live: the guard refuses the demo-org shape, the demo org survives untouched, the isolated world GCs clean.
- ✅ **BE-P58-M3+L-batch (Medium/Low)**: ONE org-resolution convention shared by the compactor and the reset gate (default-membership-first, matching the API — they could previously disagree about which org is "the demo org") + the None-guard (a demo user without a membership is a VERIFY FAIL, not an AttributeError); the mechanical batch (unused `re`/`BankTransaction` imports, the always-empty `total_amount` dry-run print → `total_incl`, the GC's dead counters, the ratchet's honest failure output).
- ✅ **CFG-P58-M5 (Medium): the ruff UP batch, first slice — the register's unblocked item, executed.** `ruff --select UP006,UP007,UP045 --fix` (93 safe-auto-fixes) + the UP035 deprecated-import rewrites (all 12, manual + fixed) + the follow-on unused-import cleanup: **production 148 → 42** (E501×37, S110×4, N818×1 remain registered); tests 73 unchanged. The mypy pin held at **860/860** (the UP rewrites are typing-neutral for mypy's count — measured, not assumed).
- ✅ **DOC-P58-L1+L2 (Low-docs)**: the API guide's stale typeahead path corrected (`/coa/accounts/search/` → **`/api/v1/{org_id}/accounts/search/`** — no version bump, zero API surface changes); DEPLOYMENT.md gains **§0 the production path in one page** (the dev-vs-prod step table an operator previously had to derive by merging §1-§11 with §12) and **the §12 backup/restore procedure** (the tested pg_dump → pg_restore-into-scratch → restore → verify sequence).
- ✅ **The gate (post-change, full matrix on the fresh-host stack)**: backend **1199P/0F/5S** · vitest **783/783 (93 files)** + the coverage ratchet green · live e2e **49/49, run ALONE** · `tsc` 0 · eslint 0E/0W · `make lint-mechanical` exit 0 · **`make lint-mypy` exit 0 at 860** · ruff production **42** / tests **73** · rls_smoke 13/13 · mobile-nav 17/17 (the eighty-fourth + eighty-fifth settlements) + the `translate` probe PASS · npm audit 0 · build:server green + prod-CSP 5/5 · the P46-P57 probes re-PASS · **the P58 probe 5/5** (S1 the CI shape, S2 the crashed-mypy FAIL, S3 the corrupt-baseline FAIL, S4 the orphan-free compaction + the journal-asserting gate, S5 the GC guard) · 8 pixel-verified screenshots (416-423, on the reset canonical state).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS); the vitest + playwright configs in place and current (no changes required — this sprint is scripts/gate-side); the `.env.example` sweep zero-drift (the P58 surfaces read no new env vars).

#### P57 Sprint: The Mypy Gate + The Cross-Universe Cache Fix — The Register's Standing Precondition Closed With a Real Artifact — 2026-11-30 (session 132)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P57.md` (validated against the codebase before execution; the gate's RED proven by execution — the probe's S2 injects a deliberate type error and asserts the ratchet FAILS, then removes it and asserts the pass returns). This sprint ran on the **FULLY-RESET host path** (the sandbox lost the clone, the venv, node_modules, Redis and the PG binaries — but the PG data directory survived and was **repaired**: 12 emptyable runtime subdirectories recreated, the stale `postmaster.pid` removed, the WAL replay clean; the databases, the roles and the demo substrate intact — a new documented recovery sub-path in DEPLOYMENT §3). No database schema changes (v1.2.2 carries forward); no frontend changes (the counts stay 783/93 files + 49 e2e).

- ✅ **E2E-P57-M1 (Medium — the headline): the mypy gate, the register's standing precondition closed.** The tooling existed all along (mypy 1.19.1, strict mode, the django+drf plugins, the Makefile's own `typecheck` target) but `make typecheck` exited 1 at an unmeasured mass. **Measured: 1894 errors in 122 files on the full tree; 898 in 79 files on the PRODUCTION scope** (apps common config, `/tests/` excluded — the two-tree convention: the tests' verification is the pytest suite). The gate: **`scripts/mypy_ratchet.py`** — the shrink-only pin (exit 0 at ≤ baseline, exit 1 naming the growth; `--update-baseline` for shrink commits ONLY, never upward) + **`make lint-mypy`** + **the ci.yml step**. The **first slice: config/ annotation-clean** (the `urls.py` DRF view signatures, the `ratelimits.py` callables, the `celery.py` task signatures, the documented `pyproject.toml` suppressions — the un-stubbed imports [decouple/celery/debug_toolbar], the split-settings star-import contract [the ruff per-file-ignores story's analog], celery's untyped decorators) — **the pin 898 → 860**. The standing gate **`scripts/p57-probe-mypy-gate.py` (3/3)**: S1 the ratchet passes at the pin; S2 the regression-catch **proven by execution** (an injected type error flips the gate to FAIL, the cleanup restores it — a gate that cannot fail is not a gate); S3 the config/ slice stands.
- ✅ **E2E-P57-M2 (Medium — found mid-sprint, the fresh-host discovery): the compactor's dashboard-cache invalidation was a CROSS-UNIVERSE NO-OP.** The CACHES default is `redis://localhost:6379/1` (db 1) while the dev stack's runserver convention runs `REDIS_URL=redis://127.0.0.1:6379/0` (db 0); the compactor's spawn env carries no REDIS_URL — the `DashboardService().invalidate_dashboard_cache(org)` delete landed in **db 1, a universe the server never reads**. The consequence, deterministic on the fresh-empty-Redis host (reproduced 3×): the p53's drift-measurement dashboard read writes the drift-era value (2528.80, TTL 300s); the compaction runs; the "invalidation" misses; the p53's post-compaction mirror assertion reads the stale entry → `mirrorOk: false`. **The recovered hosts of the earlier sessions passed only by TTL timing luck.** Fixed in `scripts/compact_demo_substrate.py`: the raw cross-universe sweep (redis-py deleting the `:1:dashboard:{org}` key in **BOTH db 0 and db 1** after the configured-universe delete, best-effort per universe, logged). Verified: the exact serial sequence that failed 3× now passes end-to-end (the p53's mirror: **dashboard SGD 1,417.00 = the aged 1417.00**).
- ✅ **The gate (post-change, full matrix on the fresh-host stack)**: backend **1199P/0F/5S** (the annotations are signature-only — the suite re-proves the runtime) · vitest **783/783 (93 files)** + the coverage ratchet green · live e2e **49/49, run ALONE** · `tsc` 0 · eslint 0E/0W · `make lint-mechanical` exit 0 · **`make lint-mypy` exit 0 at 860** · ruff production **148** / tests **73** (exact) · rls_smoke 13/13 · mobile-nav 17/17 (the eighty-second + eighty-third settlements) + the `translate` probe PASS · npm audit 0 · build:server green + prod-CSP 5/5 · the P46-P56 probes re-PASS · **the P57 probe 3/3** · 8 pixel-verified screenshots (408-415, on the reset canonical state).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS); the vitest + playwright configs in place and current (no changes required — this sprint is backend-gate-side); the `.env.example` sweep zero-drift (the P57 surfaces read only the same DB_*/REDIS_URL the dev stack always did); the API guide validated with **no version bump** (zero API surface changes).

#### 🎉 P56 Sprint: The Cold-Reload Silence — The INFO-45-1 Closed, Eleven Sprints After Its Registration — 2026-11-30 (session 128)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P56.md` (validated against the codebase before execution; the RED state reproduced by measurement on the base tree — the new standing gate `scripts/p56-probe-cold-reload-silence.js` did a real UI login, then a FULL reload, and measured **2 noisy 401s on `/auth/me/`** on a live session, plus the new unit spec pinning the pre-refresh contract 3/4 red). No database schema changes (v1.2.2 carries forward); no backend changes (the backend's 401 semantics are correct — the defect is purely the client's firing order); **the first production `src/` change since P44 — exactly one file** (`src/lib/api-client.ts`).

- ✅ **The cold-reload 401 console-noise class fixed (E2E-P56-M1, the headline — the registered INFO-45-1, closed eleven sprints after its P45 registration)**: the access token is in-memory ONLY (the zero-JWT-exposure mandate — zero exposure **at rest**, never storage; in flight it is readable for its 15-minute life — the honest blast radius: an XSS-class compromise grants a bounded 15-minute org-scoped window, not the session; see **[docs/TOKEN_THEFT_RUNBOOK.md](docs/TOKEN_THEFT_RUNBOOK.md)**, the token-theft runbook), so every full page reload boots with no token; the boot's first authenticated call (`GET /auth/me/`) fired ANONYMOUS, ate a 401, refreshed through the HttpOnly cookie (the session_hint evidence gate — P4/E-1), and retried — a failed round trip and a red 401 line per cold reload (two, under React StrictMode's double-mounted dev boot — measured). Fixed in `fetchWithAuth`: **when the session_hint evidence exists but the in-memory token does not, PRE-REFRESH first** (the same single-flight promise — concurrent boot calls share ONE refresh); the request then carries the fresh token. **After: 0 noisy 401s, 35 requests where 38, one round trip saved per 401.** A failed pre-refresh sets the `sessionKnownDead` flag (reset by `setAccessToken` AND `clearAuth` — module-level auth state is cross-test state; the suite caught the first version's leak) so the 401 recovery takes the failure path WITHOUT a second refresh POST against the dead cookie — exactly one attempt per dead-session reload (the P4/E-1 no-pointless-refresh principle preserved), and the request still fires so the login/register surfaces never bounce a re-login.
- ✅ **The tests moved with the contract** (the first count change since P49): the new unit spec `src/lib/__tests__/api-client-cold-reload-prerefresh.test.ts` (4 scenarios: the pre-refresh order; the anonymous guard unchanged; the dead-cookie single-attempt + the request-still-fires; the flag reset) · the two mechanism-pinned specs re-pinned (the cold-reload contract 3 calls → 2) · the new e2e test "the cold reload is silent" in `session.spec.ts` (the P4/E-1 file's own continuation) — **vitest 779 → 783 (92 → 93 files), e2e 48 → 49**.
- ✅ **The standing gate** `scripts/p56-probe-cold-reload-silence.js` (**2/2 PASS**): S1 the cold-reload silence (a real UI login → a FULL reload → the session survives AND 0 noisy 401s), S2 the anonymous-reload guard (post-logout: zero refresh POSTs, stays on /login — the no-overreach twin that keeps the fix from flooding the refresh endpoint, the exact P4/E-1 concern).
- ✅ **The gate (post-change, full matrix)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **783/783 (93 files)** · tsc 0 · eslint 0E/0W · live e2e **49/49, run ALONE** (the P54 serial-order lesson honored) · rls_smoke 13/13 · mobile-nav 17/17 (the eightieth + eighty-first settlements) · the `translate` probe PASS · npm audit 0 · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46-P55 probes re-PASS · the P56 probe 2/2 · the coverage ratchet green · 8 pixel-verified screenshots (400-407, on the reset canonical state).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS); the vitest + playwright configs in place and current — **and added to this sprint** (a new spec file + a new e2e test ride the existing configs); the `.env.example` sweep zero-drift (the P56 surface reads no configuration at all); the API guide validated with **no version bump** (the mechanism note: the boot's cold-reload sequence is now refresh-first — same endpoints, same outcomes, no contract change).

#### 🎉 P55 Sprint: The Substrate-Reset Entry Point — The Trilogy Composed, the INFO-54-1 Closed — 2026-11-30 (session 124)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P55.md` (validated against the codebase before execution; the RED state reproduced by execution on the base tree — the new standing gate `scripts/p55-probe-substrate-reset.js` drifted the demo book deterministically via the p47 probe, asserted the drift real, then found `make: *** No rule to make target 'substrate-reset'`). No database schema changes (v1.2.2 carries forward); **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the repo's **first root Makefile**, the new reset script, the new probe, the capture/verify scripts, and the docs).

- ✅ **The substrate tools' missing single entry point fixed (E2E-P55-M1, the headline — the registered INFO-54-1, closed one sprint after its registration)**: the P53 compactor (the demo book's canonical story), the P54 GC (the probes' scratch substrate), and the session-40 bootstrap (the §9 fresh-DB recovery path) were three tools with three invocations and no gate — a half-run left the world half-reset and nothing failed. Fixed with the **repo's first root `Makefile`** (`make substrate-reset` / `make substrate-reset-full`) + `scripts/reset_substrate.py`: the composition **the GC → the compactor → the VERIFICATION** — the reset is a gate, not just an action: exactly 12 documents with the exact numbers (CN-00001 + INV-00001..00011), CN-00001 APPROVED, 0 payments, the arithmetic raw 1635.00 / netted 1417.00, the probe set at 0 — **exit 1 on any mismatch**. `--full` prepends the idempotent bootstrap (register-or-login, reuse-or-create: a no-op reuse on a healthy book — **the full path idempotent over its own recovery**).
- ✅ **The standing gate `scripts/p55-probe-substrate-reset.js` (2/2 PASS)**: S1 drifts the demo book deterministically (the p47 probe: an unallocated payment + its void + the JEs), asserts the drift real, runs `make substrate-reset`, and asserts the canonical contract + the probe set at 0 (live via the API: 12 docs, 0 payments, CN-00001 APPROVED, raw 1635, netted 1417). S2 asserts the full-path idempotence (the same canonical contract), then **the p53 probe's compacted-substrate journeys green on the reset state** (the functional proof), then the final reset leaving the delivered canonical world. A **contract-shape discovery of the first GREEN execution**: the p46 marker-reuse probe's no-growth contract is NOT the functional proof of a reset state (it requires existing markers, which the reset just compacted away — the self-healing mint read as growth); the p53 probe (its S2 is *the marker-journeys-on-the-compacted-substrate gate*) is the right proof.
- ✅ **The gate (post-change)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **779/779** (unchanged — zero `src/` files) · tsc 0 · eslint 0E/0W · live e2e **48/48, run ALONE** on the reset substrate (the P54 serial-order lesson honored in the run order) · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-eighth + seventy-ninth settlements) · the `translate` probe PASS · npm audit 0 · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46-P54 probes re-PASS · **the P55 probe 2/2** · the coverage ratchet green · 8 pixel-verified screenshots (392-399, the standing surfaces on the reset canonical state — prepared by `make substrate-reset` itself).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS); the vitest + playwright configs in place and current (779 specs + 48 e2e through them, all green); the `.env.example` sweep zero-drift both templates; the API guide validated with **no version bump** (no API contract changed — the reset speaks the ORM and subprocesses its siblings; the `--full` path's bootstrap uses the documented public endpoints).

#### 🎉 P54 Sprint: The Probe-Org GC — The Scratch Substrate's Own Compaction, the INFO-53-1 Closed — 2026-11-30 (session 120)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P54.md` (validated against the codebase before execution; the RED state reproduced by execution on the base tree — the new standing gate `scripts/p54-probe-probe-org-gc.js` measured the accumulation, found no collection path, and failed at the tool's absence). No database schema changes (v1.2.2 carries forward); **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the new GC, the new probe, the capture/verify scripts, and the docs).

- ✅ **The probe substrate's accumulation fixed (E2E-P54-M1, the headline — the registered INFO-53-1, closed one sprint after its registration)**: the p50/p51/p52 standing-gate probes mint fresh users + orgs per run to prove their contracts, and that scratch state accumulated forever — measured on the base tree: **33 probe users + 33 probe orgs (67% of the DB's users), carrying 1234 documents, 300 journal entries, 38 contacts**, every one self-signed `p5?-probe-<tag>-<Date.now()>@ledgersg.example.sg` (the orgs "P50/P51/P52 Probe s? Pte Ltd"). Fixed with `scripts/gc_probe_orgs.py`: the signature-based (every `@ledgersg.example.sg` mint, their orgs, and everything org-scoped beneath them — 15,597 rows on the first collection), transaction-wrapped, `--dry-run`/`--report` modes, **idempotent** reset. Two DB-guard truths the GREEN execution surfaced and the GC now speaks: (a) the **PROTECT web** — `UserOrganisation.role` and `Role.org` are PROTECT, so the order is memberships → roles → orgs → users; (b) **`chk_reversal_consistency`** (an entry with `is_reversed = true` must keep `reversed_by`) — the Django collector's SET_NULL phase runs BEFORE its delete phase, so a single JE batch containing both sides of a reversal pair violates the check mid-flight: the JEs fall in TWO phases (the `is_reversed=true` sources first, then the rest). The ledger's line-immutability trigger is bypassed surgically inside the atomic block and re-armed before commit (the P53 convention).
- ✅ **The cycle proof, not just the tool**: the standing gate `scripts/p54-probe-probe-org-gc.js` — S1 measures (`--report`), collects, asserts **0 users / 0 orgs / 0 documents** + the idempotence + the demo org's canonical 12 rows intact (the login, INV-00001..00011 + CN-00001, the aged report answering); S2 re-runs the REAL p52 probe (the biggest scratch-org minter: the 210-CN and 101-CN orgs + the p11 spec × 2) on the GC'd DB — green. **Run twice**: the second run measured 2 users / 2 orgs / 346 documents (the first run's S2 fresh mints) and collected them — the mint → prove → collect cycle pinned.
- ✅ **The gate (post-change)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **779/779** (unchanged — zero `src/` files) · tsc 0 · eslint 0E/0W · live e2e **48/48** on the GC'd DB · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-sixth + seventy-seventh settlements) · the `translate` probe PASS · npm audit 0 · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46-P53 probes re-PASS · **the P54 probe 2/2** · the coverage ratchet green · 8 pixel-verified screenshots (384-391, the standing surfaces on the canonical state).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS); the vitest + playwright configs in place and current (779 specs + 48 e2e through them, all green); the `.env.example` sweep zero-drift both templates; the API guide validated with **no version bump** (no API contract changed — the GC speaks the ORM, not the API).

#### 🎉 P53 Sprint: The Substrate-Compaction Contract — The Demo Book's Canonical Story, Restored and Pinned — 2026-11-30 (session 116)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P53.md` (validated against the codebase before execution; the RED state reproduced by execution on the base tree — the new standing gate `scripts/p53-probe-substrate-compaction.js` measured the drift, found the canonical contract failing, and had no restoration path). No database schema changes (v1.2.2 carries forward); **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the new compactor, the new probe, the capture/verify scripts, and the docs).

- ✅ **The accumulated substrate fixed (E2E-P53-M1, the headline — the registered INFO-46-2, closed after 7 sprints)**: the demo book's story drifted with every CI run — measured on the base tree: **45 documents (26+ fodder — every one carrying an e2e-prefixed line description, the journeys' own self-announcing signatures), 26 payments (every payment in the book a journey/probe mint), 54 journal entries, and a netted outstanding of 2605.10 = 1417.00 canonical + 1188.10 fodder** — the drift even GREW live during the audit (43 → 45 documents while the e2e baseline ran). Fixed with `scripts/compact_demo_substrate.py`: the signature-based (any document with an `e2e`/`E2E` line description + every org payment + their journal entries), FK-safe (payments → documents → JEs; the payment-allocation `document` FK is RESTRICT), transaction-wrapped, **idempotent** reset — with the ledger's line-immutability trigger (`trg_journal_line_immutable` — "Journal lines cannot be deleted. Create a reversal entry instead.", the product invariant for posted books) surgically disabled ONLY inside the atomic block and re-armed before commit, and the dashboard cache invalidated post-delete (the ORM bypasses the API-layer invalidation — the first GREEN run's split mirror, caught by the probe).
- ✅ **The canonical contract, pinned by execution**: 12 documents (INV-00001 + CN-00001 + the aged seed's INV-00002..00011), 1635.00 raw / **1417.00 netted** outstanding (the CN's 218.00 credit nets at the REPORT layer — the aged report's and the dashboard's own rule, both mirroring 1417.00), 0 payments, the substrate CN-00001 APPROVED 218.00 — and the idempotence (a second compactor run deletes 0).
- ✅ **The self-healing proof (S2)**: the REAL credit-notes + quotes specs re-run on the compacted substrate and pass 6/6 — the two marker journeys whose rows the compactor deleted re-create their markers (the contact-if-missing + invoice-if-missing branches). The suite is the load, the compactor is the reset: `e2e:full` runs green on the compacted substrate (the fresh-substrate first-run proof, the P49 class).
- ✅ **The gate (post-change)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **779/779** (unchanged — zero `src/` files) · tsc 0 · eslint 0E/0W · live e2e **48/48** on the compacted substrate · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-fourth + seventy-fifth settlements) · the `translate` probe PASS · npm audit 0 · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46-P52 probes re-PASS · **the P53 probe 2/2** · the coverage ratchet green · 8 pixel-verified screenshots (376-383, the canonical story — incl. the banking payments list in its truthful empty state).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS); the vitest + playwright configs in place and current (779 specs + 48 e2e through them, all green); the `.env.example` sweep zero-drift both templates; the API guide validated with **no version bump** (no API contract changed — the compactor speaks the ORM, not the API).

#### 🎉 P52 Sprint: The Full-Set Contract — Every Contract-Bearing Pick Sees the Complete State, Never a Bounded Subset — 2026-11-30 (session 112)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P52.md` (validated against the codebase before execution; the RED state reproduced by execution on the base tree — the new standing gate `scripts/p52-probe-full-set-contract.js` builds two beyond-the-bound scratch-org states and runs the REAL p11 spec and the REAL bootstrap script against each, both broken pre-P52 for distinct named reasons). No database schema changes (v1.2.2 carries forward); **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the e2e helper's query, the bootstrap script's two queries, two standing probes' reads, the probe, and the docs).

- ✅ **The bounded-list contract fixed (E2E-P52-M1, the headline — the registered INFO-51-1, closed)**: every contract-bearing pick fetched a SUBSET of the state — the p11 e2e helper's credit-note query carried `limit=200` (the P51/M1 pick's own ingredient), the demo-substrate bootstrap's two pick queries carried `limit=100` (the P50/M2 pick's ingredients), and the p47/p48 standing probes' reads carried `limit=100`. A bounded fetch is a guard over a subset of the state: the credited maps miss the oldest rows beyond the bound, the picks overstate headroom, and the P51/M1 cumulative-cap 400 returns through the limit. Executed on the base tree: a 210-CN org's oldest invoice (its 10 credits beyond row 200) passed the helper's map and its 272.50 CN creation died **400 "Cumulative credit (1272.50) exceeds the original invoice total (1090.00)"**; a 101-CN org's border-credited invoice passed the script's map at exactly 218.00 of fake headroom and the script's 218.00 creation died **400 "Cumulative credit (1308.00) exceeds the original invoice total (1090.00)" → exit 1** — the P50 recovery contract broken on that state. The drift direction is the same class: a QUALIFYING row beyond the bound is missed as surely as a credited-out one, and the fresh-invoice fallback mints per run (the P46 mint-forever class). Fixed at all 8 sites with the additive full-set mode (no `limit` param — the COMPLETE filtered set, the API's own documented back-compat shape that the helper's unbounded documents query has spoken since P11).
- ✅ **The sibling seams fixed in the same sprint** (the P51 lesson — audit the siblings of every fixed seam — applied to the fix's own class): `scripts/p47-probe-ar-reconciliation.js` (4 reads — the probe computes its aged-AR EXPECTATION over them; a bounded read silently mis-verifies on an accumulated substrate beyond 100 rows) + `scripts/p48-probe-posting-basis.js` (1 read — the target-invoice pick false-fails beyond 100 APPROVED invoices). The row-bounded intents (`payments/?limit=1`, the ledger COUNT read) stay — they are correct by intent, not state-bounded picks.
- ✅ **The GREEN gate**: the probe **2/2 PASS** on the remediated queries (S1 — the map sees all 210 CNs, the beyond-bound invoice's headroom is correctly 90, nothing qualifies, the fresh-invoice fallback lands the APPROVED CN and the probe's invoice stays untouched; S2 — the map sees all 101, nothing qualifies at the exact border, the fallback lands the substrate CN, the script exits 0) + the full live gate **48/48** on the standing substrate.
- ✅ **The gate (post-change)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **779/779** (unchanged — zero `src/` files) · tsc 0 · eslint 0E/0W · live e2e **48/48** · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-second + seventy-third settlements) · the `translate` probe PASS · npm audit 0 · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46/P47/P48/P50/P51 probes re-PASS · **the P52 probe 2/2** · the coverage ratchet green · 8 pixel-verified screenshots (368-375).
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS); the vitest + playwright configs in place and current (779 specs + 48 e2e through them, all green); the `.env.example` sweep zero-drift both templates; the API guide validated with **no version bump** (no API contract changed — the additive full-set pagination mode was documented and correct all along; the clients were the outliers).

#### 🎉 P51 Sprint: The E2E-Helper Contract Completion — The p11 Helper Speaks the Cap and the Envelope the P49/P50 Sprints Taught the Bootstrap — 2026-11-30 (session 108)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P51.md` (validated against the codebase before execution; the RED state reproduced by execution on the base tree — the new standing gate `scripts/p51-probe-e2e-helper-contracts.js` builds two scratch-org states and runs the REAL p11 spec against each, both broken pre-P51 for distinct named reasons). No database schema changes (v1.2.2 carries forward); **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the e2e helper, the probe, and the docs).

- ✅ **The credited-dimension pick fixed (E2E-P51-M1, the headline — the registered INFO-50-1, closed)**: `ensureDemoActivity`'s `postedInv` predicate was cap-aware in the `amount_paid` dimension only — the backend's P14/H-4 cumulative cap (`document_service.py`) sums the credit notes against the original **excluding only VOID** (a DRAFT credit note counts against the headroom), so an invoice a prior run already credited out still passed the predicate. Executed on the base tree (scratch org S1): an org whose only predicate-passing invoice was fully credited by a DRAFT CN → the helper handed it to its 272.50 credit note → **`400 "Cumulative credit (1362.50) exceeds the original invoice total (1090.00)"`** → the p11 trio failed with **0 APPROVED credit notes landed**. Fixed: the predicate subtracts each row's non-VOID credited total (`total_incl − amount_paid − Σ non-VOID CN total_incl ≥ 272.50`) — the P50/TOOLING-P50-M2 cap-aware pick mirrored into the helper, with the same fresh-invoice fallback. Reachable through the accumulated-substrate drift class (an operator crediting out an invoice through the P45 creation UI leaves exactly this state).
- ✅ **The F5-creation envelope fixed (E2E-P51-M2 — the P50/M6 mask class, in the helper)**: the helper's F5 return-creation extraction read `createdBody.data[0]` while the 201 response has carried the P21/BE-M6 LIST envelope `{message, count, results[]}` since the envelope unification — `data` is undefined, so `data[0]` **THREW** (`TypeError: Cannot read properties of undefined`) on any fresh-database run: the exact scenario the P14-era branch was written for ("on a fresh database NO return exists"), masked since P21 only because the §9 bootstrap pre-creates the return before the suite runs. Executed on the base tree (scratch org S2): the spec crashed at the extraction, leaving the return created-but-uncomputed (the next helper call's existing-return path computed it — the green-gate-over-a-broken-state class in the run's own tail). Fixed: the id rides `results[0]` — the P50/TOOLING-P50-M6 extraction mirrored, with a loud assertion (a 201 without a usable id fails the helper, never silently skips the compute).
- ✅ **The GREEN gate**: the probe **2/2 PASS** on the remediated helper (S1 — the helper skips the credited-out row, creates its own invoice + APPROVED CN, and leaves the probe's row untouched; S2 — the helper's F5-creation branch runs to COMPUTED on the first test, spec exit 0) + the full live gate **48/48** on the standing substrate (the helper's standing-substrate behavior unchanged in effect).
- ✅ **The gate (post-change)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **779/779** (unchanged — zero `src/` files) · tsc 0 · eslint 0E/0W · live e2e **48/48** · rls_smoke 13/13 · mobile-nav 17/17 (the seventieth + seventy-first settlements) · the `translate` probe PASS · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46/P47/P48/P50 probes re-PASS · **the P51 probe 2/2** · the coverage ratchet green · 8 pixel-verified screenshots (360-367)
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS; the trap-4 site statically clean); the vitest + playwright configs in place and current (779 specs + 48 e2e through them, all green); the `.env.example` sweep zero-drift both templates; the API guide validated against the live API with **no version bump** (no API contract changed — the surfaces the fix consumes were documented and correct all along; the helper was the outlier).

#### 🎉 P50 Sprint: The Substrate-Contract Completion — The Bootstrap's Guards Speak the Contract on Every Re-Run State — 2026-11-30 (session 104)

Source: `docs/REMEDIATION_PLAN_2026-11-30_P50.md` (validated against the codebase before execution; the RED state reproduced by execution on the base tree — the new standing gate `scripts/p50-probe-substrate-contract.js` builds three scratch-org recovery states and runs the REAL bootstrap script against each, all 3 broken pre-P50 for distinct named reasons). No database schema changes (v1.2.2 carries forward); **zero production source files in the diff** (the backend services and the web `src/` tree are untouched — the changes are the substrate tooling, the probe, and the docs).

- ✅ **The guard-contract mask fixed (TOOLING-P50-M1, the headline)**: the step-4b `CN_COUNT` guard counted ANY credit note while the substrate contract (DEPLOYMENT §11's own assertion) is "an APPROVED credit note exists" — executed on the base tree: an org whose only credit note was VOID re-ran the script to a GREEN "reused: 1 existing" echo while **zero APPROVED credit notes existed** (the P49 mask class through a different predicate — a guard counting a SUPERSET of the contract's predicate). The guard now queries `?type=SALES_CREDIT_NOTE&status=APPROVED` and a non-numeric count (a failed/malformed list response — the `jsonget || true` empty-string path) exits 1.
- ✅ **The cap-aware invoice pick fixed (TOOLING-P50-M2 — the registered INFO-49-1, closed)**: the step-4a reuse handed the NEWEST APPROVED invoice to the credit note regardless of the P14/H-4 cumulative-cap headroom — executed: with an old 1000.00 invoice and a new 100.00 one, the pick handed the NEW one and the creation died `400 "Cumulative credit (218.00) exceeds the original invoice total (109.00)"` while the old carried 1090.00 of headroom. The pick now walks the APPROVED list and takes the first row with `total_incl − Σ(non-VOID CN total_incl against it) ≥ 218.00` (the backend's own formula), falling back to the fresh-invoice branch when none qualifies — the recovery is total.
- ✅ **The CN's contact derives from the picked invoice (TOOLING-P50-M3)**: the script's CN creation passed `contacts.results[0]` regardless of which invoice was reused — the exact P14/H-4 same-contact gap P49 closed in the p11 helper, executed: `400 "The credit note contact must match the original invoice's contact."` The picked row's own `contact_id` now rides the creation (the E2E-P49-M2 fix mirrored).
- ✅ **The loud-failure completion (TOOLING-P50-M4) — and its two catches (M5/M6)**: the remaining masked calls (the invoice approve, the contact profile PATCH, the fodder create/approve, the F5 compute) now capture their responses and exit 1 on failure. The hardening's FIRST executed run caught two latent defects the masks had hidden for good: **M5** — the profile PATCH's Peppol ID `"019234:Demo Trading Pte Ltd"` was NEVER valid (the schemes are 0195/0088/0060/9901), so the §9 step-3 "truthful profile" (gst_reg_number + peppol_id — the P11 edit-dialog prefill substrate) **never landed on any fresh host** (now `0195:519234567K`, and the contact's DETAIL carries it — verified live); **M6** — the F5 return-creation response is the LIST envelope, so the pre-P50 `d.get("id")` was always empty and the §9 step-5 compute **never ran** (the return stayed DRAFT forever; now `results[0].id` + the compute asserts COMPUTED — verified live, net 117.00).
- ✅ **The P47 probe's timezone-window flaw fixed (TOOLING-P50-M7)**: the probe's UTC `today` lagged the server's org-local date (TIME_ZONE Asia/Singapore) in the 16:00-24:00 UTC window — executed: a converted invoice stamped 2026-11-30 (org-local) while UTC was 11-29 16:45 split the probe's arithmetic across two dates (the aged report's as-at contract correctly excluded it; the probe's unbounded sum included it) and the probe failed by exactly 10.90. The probe now computes the SGT date the way the server does; all three surfaces (aged, dashboard, expectation) agree.
- ✅ **The GREEN gate (the cold-start path re-walked)**: the dev database wiped → the v1.2.2 schema reloaded → the FIXED bootstrap (every step's echo a proven state — invoice APPROVED, CN APPROVED, the truthful profile landed, the F5 return COMPUTED) → the substrate asserted through the API (CN-00001 APPROVED 218.00; uen/gst/peppol on the contact; F5 COMPUTED) → **`npm run test:e2e:full` 48/48 first-run** — plus the probe 3/3 PASS on the three scratch-org recovery states (the standing gate `scripts/p50-probe-substrate-contract.js`).
- ✅ **The gate (post-change)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **779/779** (unchanged) · tsc 0 · eslint 0E/0W · live e2e **48/48 first-run on the fresh substrate** · rls_smoke 13/13 · mobile-nav 17/17 (the sixty-eighth + sixty-ninth settlements) · the `translate` probe PASS · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46/P47/P48 probes re-PASS (P47 with the M7 fix) · the coverage ratchet green · 8 pixel-verified screenshots (352-359)
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS; the trap-4 site statically clean); the vitest + playwright configs in place and current (779 specs + 48 e2e through them, all green); the `.env.example` sweep zero-drift both templates; the API guide validated against the live API with **no version bump** (no API contract changed — the documents-list row fields and filters the pick consumes were documented and correct all along).

#### 🎉 P49 Sprint: The Fresh-Host Substrate Truth — The Bootstrap's Silent Filter-Param Break + The E2E Helper's Contact-Consistency Gap — 2026-11-29 (session 101)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P49.md` (validated against the codebase before execution; the RED state reproduced by execution on the base tree — every number below was printed by a live run, not read from a report). No database schema changes (v1.2.2 carries forward); **zero production source files in the diff** (the backend services and the web `src/` tree are untouched — the fixes are the substrate tooling, the e2e helper, and the docs); no new spec files (the 3 existing p11 specs are the standing gates — they flip 45/48 → 48/48 on the cold-start path).

- ✅ **The bootstrap's filter-param break fixed (TOOLING-P49-M1, the headline)**: `scripts/bootstrap_demo_substrate_session40.sh` queried `?document_type=` in 4 places — a param the documents API does not read (the view reads `type`; the API guide documents `?type=`; every web client and every other e2e spec already speak it). Silently ignored, the break had two faces: the step-4b `CN_COUNT` guard counted ALL documents (13 ≠ 0 on a fresh host) so the CN-creation block was **skipped entirely** — its "credit note OK" echo masking the skip — and the step-4a reuse query could hand back a QUOTE as the CN's original (the list orders by `-issue_date`). Consequence, executed on the fresh host: the demo substrate shipped **without its APPROVED credit note**, the p11 trio's `postedCn` never matched, and `npm run test:e2e:full` returned **45/48** — the documented "48/48 first-run green" baseline was NOT reproducible from a cold start (the accumulated substrate masked it for 25+ sessions; the P25 fodder comment documents the same class). Fixed: all 4 sites speak `?type=`, and the CN creation/approve now **fail LOUD** (the response body captured, exit 1 — the P25 loud-failure convention; the pre-P49 `> /dev/null || true` mask is exactly what hid this).
- ✅ **The p11 e2e helper's contact-consistency gap fixed (E2E-P49-M2)**: `ensureDemoActivity` paired a REUSED posted invoice (found by predicate — on a real substrate the credit-notes spec's 1090.00 marker, contact E2E-P45-ORIGINAL) with `contacts.results[0]` (the bootstrap's Demo Trading contact) for the CN creation — the backend's P14/H-4 same-contact rule rejects the pair (executed: `400 "The credit note contact must match the original invoice's contact."`). Fixed: the CN's contact derives from **its original invoice's own `contact_id`** (`postedInv?.contact_id ?? contactId` — the create branch's fallback is the created invoice's contact by construction) — the P40/P47 e2e self-sufficiency precedent.
- ✅ **The GREEN gate (the cold-start path re-walked)**: the dev database wiped → the v1.2.2 schema reloaded → the FIXED bootstrap run → the substrate asserted through the API (`?type=SALES_CREDIT_NOTE&status=APPROVED` → **CN-00001, APPROVED, 218.00** — the exact one-liner DEPLOYMENT §11 now documents) → **`npm run test:e2e:full` 48/48 first-run** on the re-bootstrapped substrate. The 3 p11 specs (F5 boxes, contacts round-trip, dashboard GST) flipped red→green through the exact §2→§11 path a fresh host walks.
- ✅ **The gate (post-change)**: backend **1199P/0F/5S** (unchanged — zero backend files) · vitest **779/779** (unchanged) · tsc 0 · eslint 0E/0W · live e2e **48/48 first-run on the fresh substrate** · rls_smoke 13/13 · mobile-nav 17/17 (the sixty-sixth + sixty-seventh settlements) · the `translate` probe PASS · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact) · `make lint-mechanical` exit 0 · the P46 marker-reuse + P47 AR-reconciliation + P48 posting-basis probes all re-PASS · the coverage ratchet green · 8 pixel-verified screenshots (344-351)
- ✅ **The standing verdicts re-settled**: mobile nav working as expected, **no TailwindCSS v4 bug** (17/17 + the `translate` probe PASS; the trap-4 site statically clean); the vitest + playwright configs in place and current (779 specs + 48 e2e through them, all green); the `.env.example` sweep zero-drift both templates; the API guide validated against the live API with **no version bump** (no API contract changed — the guide's `?type=` documentation was correct all along; the bootstrap was the outlier).

#### 🎉 P48 Sprint: The Posting-Basis Truth — The Creation-Recognition Double-Post + The FX Basis + The Unallocate Recognition — 2026-11-29 (session 98)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P48.md` (validated against the codebase before execution — every finding first reproduced by execution on the base tree through scratch probes; the probes' scenarios became the RED gates). No database schema changes (v1.2.2 carries forward — the fix reads the existing `PaymentAllocation.base_allocated_amount` column and the entries' own deposit lines; the `initial` recognition flag is a service-seam parameter, not persisted state); **zero frontend source files in the diff** (all three defects are backend posting semantics).

- ✅ **The creation-recognition double-post fixed (BE-P48-M1, the headline — a High-severity regression shipped in P47)**: `create_*_with_allocations` posts the create payload's allocations' AR/AP leg at creation (the P47 allocation-aware posting) and THEN called the follow-on `allocate()` — whose clearing block bounded itself by the deposit standing alone, which cannot see that the slice was already recognized. A 100.00 payment with 40.00 allocated at creation posted **2 entries** with the AR net **−80.00** (should be −40.00) and 2510 net **+20.00** (should be +60.00) — the ledger overstated the receivable reduction by exactly the initially-allocated slice, silently, on the receive/make-payment forms' own inline-allocation path (the common partial-payment case). Fixed: `allocate(initial=True)` skips the clearing for the create payload's own allocations (the allocation rows, document recomputes, audit log, and cache invalidation all still run). Live-proven by `scripts/p48-probe-posting-basis.js`: a 50.00 payment with 20.00 allocated at creation posts AR **−20.00 exactly once**, bank +50.00, 2510 −30.00; the void restores every account.
- ✅ **The FX-basis consistency (BE-P48-M2)**: at `exchange_rate != 1` the P47 arithmetic mixed the payment-currency and base-currency bases in three places — the initial-allocated total (payment-currency) posted as the AR/AP leg against `base_amount`, and both the clearing and return bounds took a `min()` across the two bases (probe: a USD 1,000.00 payment at 1.35 with 600.00 allocated posted AR −1,200.00 / 2510 +150.00 — nonsense on both). Fixed: **every posting leg in the base currency** — the initial total converts through the `base_allocated_amount` formula (allocated × rate), the clearing bound is base-vs-base, and the released slice is its stored base amount. One basis per thread (the P33 precedent).
- ✅ **The unallocate recognition (BE-P48-M3)**: the P47 release path's return bound counted only the CLEARING-recognized flow — the slice recognized AT CREATION was invisible, so releasing an initial allocation left the AR/AP leg credited with no subledger allocation backing it (the control account and the subledger re-diverged through the release path). Fixed: the return bound derives from the entry identity every payment entry set maintains (**R + S = base_amount** — each entry posts its AR/AP leg or its deposit leg against the bank leg): `returning = min(released base, max(recognized − surviving allocations' base, 0))` for payments carrying deposit flows; 0 for the old-model shape (the P47 compat contract preserved byte-for-byte).
- ✅ **The gate (post-change)**: backend **1187 → 1199P/0F/5S** (+12 the P48 gates: 7 RED on the base tree for the right reasons + 5 controls green on both) · vitest **779/779** (unchanged — zero FE source files) · tsc 0 · eslint 0E/0W · live e2e **48/48** · rls_smoke 13/13 · mobile-nav 17/17 (the sixty-fourth + sixty-fifth settlements) · the `translate` probe re-PASS · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact — the new code adds no finding) · `make lint-mechanical` exit 0 · the marker-reuse probe re-PASS · the P47 AR-reconciliation probe re-PASS (the netting contracts unchanged) · **the P48 posting-basis probe PASS** · 8 pixel-verified screenshots (336-343)

#### 🎉 P47 Sprint: The AR-Reconciliation Truth — The Credit-Note Netting + The Deposit-Based Payment Posting — 2026-11-29 (session 95)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P47.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 2 new backend pytest files whose 16 gates failed on the base tree for the right reasons). No database schema changes (v1.2.2 carries forward — the netting reads the existing `related_document_id` pairing; the deposit posting reads the seeded CoA accounts 2510/1410); **zero frontend source files in the diff** (both fixes are backend report/posting semantics — the FE renders whatever the API returns).

- ✅ **The credit-note netting shipped (the P8 allocation-model decision, 39 sprints deferred)** (the headline): an approved credit note posts `Cr AR` on the ledger basis (P11), but the aged AR/AP and the dashboard's outstanding figures counted the invoice's outstanding only — the control account (TB/BS) and the per-invoice subledger permanently disagreed by every approved CN's unapplied amount (on the demo books: aged AR 15,870.40 vs ledger AR 15,390.80; 272.50 of the gap was CN-00001 against INV-00001). Shipped: **per-document netting** — each non-DRAFT/non-VOID CN's unapplied amount nets against ITS original invoice (the P14/H-4 pairing), in the original's own bucket, floored at 0 per invoice, as-at-bounded on the CN's own issue date, both sides symmetric (sales + purchase). The aged report and the dashboard net identically (the mirrored-surfaces contract). Live-proven by `scripts/p47-probe-ar-reconciliation.js`: the aged AR nets 15,870.40 − 272.50 = **15,597.90** and the dashboard's outstanding receivables matches it exactly.
- ✅ **The fresh finding — the unallocated-payment posting**: an unallocated RECEIVED payment posted `Cr AR` for its FULL amount while no receivable was reduced — the AR control account permanently disagreed with the per-invoice subledger (19 × 10.90 = 207.10 standing on the demo books, one e2e guard payment per run). Shipped: the **allocation-aware posting model** — at creation `Cr AR` only for the initially-allocated total, the remainder `Cr 2510 Deposits Received` (the seeded-for-every-org account; the MADE twin `Dr AP` allocated / `Dr 1410 Deposits Paid`); `allocate()` posts the clearing entry bounded by the derived deposit balance; `unallocate()` posts the released slice's return; `void()` reverses ALL the payment's entries. Backward-compatible by construction: an old-model payment (no deposit lines) derives deposit balance 0 and keeps its old semantics. Live-proven: an unallocated 12.34 payment posts bank +12.34 / 2510 −12.34 with **AR net delta 0.00**.
- ✅ **The e2e self-sufficiency fix (FE-P47-M3)**: the P40 credit-notes journeys' row lookup assumed page 1 of the list carries a non-void row — 31 accumulated VOID credit notes (one per e2e run, the P45 journey's cap hygiene) filled page 1 and the lookup found nothing (live-proven). Fixed: find-or-create a DRAFT credit note through the API (non-void, journal-safe, nets nothing) and SEARCH its number in the UI list — robust against any accumulation, created once and reused across runs.
- ✅ **The gate (post-change)**: backend **1171 → 1187P/0F/5S** (+8 the netting gates +8 the deposit-posting gates) · vitest **779/779** (unchanged — zero FE source files) · tsc 0 · eslint 0E/0W · live e2e **48/48** (the P40 journeys self-sufficient) · rls_smoke 13/13 · mobile-nav 17/17 (the sixty-second + sixty-third settlements) · the `translate` probe re-PASS · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (exact — the new code adds no finding) · `make lint-mechanical` exit 0 · the marker-reuse probe re-PASS · **the AR-reconciliation probe PASS** · 8 pixel-verified screenshots (328-335)

#### 🎉 P46 Sprint: The Green-Gate-Over-A-Broken-State Truth — The E2E Marker-Reuse Contract + The Credit-Line Pre-Copy — 2026-11-29 (session 93)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P46.md` (validated against the codebase before execution; every behavioural change TDD — RED first: a live probe that REDs on the base tree by proving the broken reuse contract, + 1 new frontend vitest spec for the credit-line pre-copy + 1 additive e2e block). No database schema changes (v1.2.2 carries forward); **zero backend changes** (test-infrastructure + component-level only; the API contract is byte-stable — the guide carries v3.14.0).

- ✅ **A green gate over a broken state contract, root-caused and closed** (the headline): BOTH e2e marker-reuse lookups (the P41 quotes journey + the P45 credit-notes journey) keyed on `reference` — a field the documents-list rows NEVER return — so the check-then-create never matched and **every `test:e2e:full` run minted a new APPROVED 1,090.00 marker invoice + a converted-quote pair forever** (11 duplicate invoices + 12 duplicate quotes accumulated before the fix, the dashboard/aged-AR money truths drifting ~1,100.00 per run). The assertions stayed green the whole time — each run is self-sufficient, so no single-run test can see a reuse contract that spans runs. Fixed: the lookups key on a **dedicated marker contact** (find-or-create via the contacts endpoint's documented search) + the documents list's OWN documented filters (`type` + `status` + `contact_id`; the quotes journey adds the row's `related_document_id` non-null — the converted marker) — and the contract is now **provable by `scripts/p46-probe-marker-reuse.js`**: two consecutive real-journey runs, the marker counts identical before and after (RED on the base tree: +1/+1 growth printed as the failure evidence).
- ✅ **The credit-line pre-copy** (the P45 register's own "suggested next"): the credit-note form gains the **opt-in "Copy lines from {original}" button** — one click pre-fills the editor with the ORIGINAL's lines (description/quantity/price/discount/account/tax code, normalized through `Decimal.toString()` so the schema's regexes hold), the sidebar total updates live (the `useWatch` path), and the button then **disables** (a re-copy would clobber the user's edits). The empty start stays the default (the P45 safe-start posture — a stray submit on a pre-copied full-value form would credit the original's ENTIRE total). Live-verified through the real browser: the copy lands, the total reads the original's total, the **equality boundary holds** (the copied total EQUALS the remaining creditable — no warning, the `≤` contract's live twin), the button disables.
- ✅ **A retracted finding ships no more as live-proven truth**: the credit-note form's comment asserted "the dead-preview class the production InvoiceForm still carries — live-proven in the real browser" — a claim the P45 session itself had retracted as a false alarm (the probe's own assertion string was the bug). The comment now states the settled truth (the jsdom re-render quirk is why `useWatch` is used; the production form's preview works in the browser).
- ✅ **The gate (post-change)**: backend **1171P/0F/5S (unchanged — zero backend files in the diff)** · vitest 771 → **779** (91 → 92 files, +8 the P46 spec: 5 RED gates + 2 controls + the fallback-coverage gate that keeps the coverage ratchet's lib-tier floor honest — the helper's `??`/`||` branches covered by their own direct gate, not a lowered floor) · tsc 0 · eslint 0E/0W · live e2e **47 → 48/48** (the credit-notes journey gains the P46 copy-lines block; the marker bootstrap shared, the P45 assertions untouched) · rls_smoke 13/13 · mobile-nav 17/17 (the sixtieth + sixty-first settlements) · the `translate` probe re-PASS (both runs) · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no backend file touched) · the marker-reuse probe **PASS** (the executed state proof) · the mobile-nav verdict re-settled: **no TailwindCSS v4 bug** · 8 pixel-verified screenshots (320-327)

---

#### P45 Sprint: The Follow-Through Truth — The Credit-Note Creation UI — 2026-11-29 (session 91)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P45.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 1 new backend pytest file for the additive list filter + 1 new frontend vitest spec for the payload/arithmetic/form + 1 additive e2e block in the existing P40 credit-notes journey). No database schema changes (v1.2.2 carries forward); one additive backend query-param filter (byte-identical responses when the param is absent).

- ✅ **The app's own instruction finally has its follow-through** (the headline): the invoice detail's void dialog tells every paid-invoice user *"paid invoices require a credit note instead"* (the P8/G-3 remediation posture) — but NO UI surface created one; the backend's POST contract (P14/H-4 same-contact + P18/BE-M2/M6 locked cumulative cap) had no producer. Shipped: the **Issue credit note** CTA on issued invoices (SENT/APPROVED/OVERDUE/PARTIALLY_PAID/PAID), the `/invoices/[id]/credit-note` form (the ORIGINAL's context rendered, the contact LOCKED to the original's — the same-contact rule makes a picker a guaranteed 400, the line editor reusing the invoice form's own money path), the **remaining-creditable display** (the advisory mirror of the backend's locked cumulative cap, with a pre-flight warning when the entered total exceeds it), and the dedicated `buildCreditNotePayload`/`remainingCreditable` pure helpers. Live-verified at the executed money layer: a CN created through the real browser form against a real APPROVED invoice — DRAFT, the related_document + contact + totals exact through the API — then voided with the P45 marker (the substrate hygiene).
- ✅ **The already-credited query** (the additive backend filter): the documents list gains `?related_document_id=` (UUID-parsed, the contact_id convention; byte-identical when absent — the P24 back-compat shape) — the only way to ask "which credit notes correct THIS invoice"; the form's remaining-creditable display and the P45 e2e block both consume it. The API guide documents it (v3.14.0 — a contract addition).
- ✅ **The gate (post-change)**: backend 1166 → **1171P/0F/5S** (+5 the filter gates) · vitest 761 → **771** (90 → 91 files, +8 the P45 spec + 2 the hook-coverage gates) · tsc 0 · eslint 0E/0W · live e2e **46 → 47/47** (the credit-notes journey gains the P45 creation block; the P40 row pickers aligned to skip the P45 journey's voided CNs) · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-eighth + fifty-ninth settlements) · the `translate` probe re-PASS (both runs) · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — the additive filter adds no violation) · coverage ratchet green (the new hook covered by its own direct gates, not a lowered floor) · the mobile-nav verdict re-settled: **no TailwindCSS v4 bug** · 8 pixel-verified screenshots (312-319)

---

#### P44 Sprint: The Visible-List-Is-The-Allocator Truth — The Receive-Payment Form's URL-Prefill Allocation Guard — 2026-11-29 (session 89)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P44.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 1 new frontend vitest spec + 1 additive e2e block in the existing P41/P43 quotes journey; the 5 headline gates RED on the base tree for exactly the right reasons, the 3 controls PASS on the base tree and stayed green). No database schema changes (v1.2.2 carries forward); no backend changes (an FE-only sprint — the backend's allocation status-gate + outstanding-balance cap are the documented, correct surfaces; the P8-registered allocation-model decision owns the backend type question and stays deferred).

- ✅ **The receive-payment form's URL `?document=` prefill no longer seeds an INVISIBLE allocation that rides the submit** (the headline — the P41/P43 hazard class's last reachable producer, closed at the shared seam): the banking deep link (`/banking/?receive=1&contact=…&document={id}&amount=…`) seeded an allocation straight into the form's state, bypassing the ONLY surface through which a user can see or edit allocations — the AllocationSection's visible rows (the chosen contact's outstanding SALES_INVOICEs). Live-proven before the fix through the direct URL surface (the P43 sprint had closed the CTA producers; the URL remained): the crafted link carrying an APPROVED quote id flipped the quote **PAID (amount_paid 10.9000)** through an allocation completely invisible in a list rendering **12 INV rows and 0 QT rows** — the executed money chain, substrate-repaired immediately through the correction engine (payment voided, cascade verified, quote restored to APPROVED). Fixed: the AllocationSection guard prunes allocations its own visible open-documents list does not carry (via `onChange`) when the list's data arrives — one seam closing the non-invoice ids (quotes, credit notes, purchase invoices), the non-outstanding ids (DRAFT/PAID rows never render), and the cross-contact stale-allocation window, for BOTH payment forms (receive + make share the section). The live re-probe on the remediated tree: the same crafted URL, the payment records, and the **quote stays APPROVED (amount_paid 0.0000) with the newest payment carrying NO allocations** — the fix proven at the executed money layer.
- ✅ **The P9/B-3b deep-link UX unchanged**: the Record Payment CTA still opens the form with the visible allocation input prefilled (the existing banking e2e journey's pinned positive case, green in the 46/46 run); the P44 spec's control gates pin the valid prefill surviving untouched.
- ✅ **The gate (post-change)**: backend 1166P/0F/5S (unchanged — the FE-only sprint re-ran the full suite) · vitest 753 → **761** (90 files, +8 the P44 gates) · tsc 0 · eslint 0E/0W · live e2e **46/46** (the quotes journey gains the P44 block) · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-sixth + fifty-seventh settlements) · the `translate` probe re-PASS (both runs) · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production 148 / tests 73 (unchanged — no backend file touched) · coverage ratchet green · the mobile-nav verdict re-settled: **no TailwindCSS v4 bug** · 8 pixel-verified screenshots (304-311)

#### 🎉 P43 Sprint: The Route-Is-Not-The-Type Truth — The Document Detail's Quote Branch Derivation — 2026-11-29 (session 87)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P43.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 1 new frontend vitest spec + 1 additive e2e block in the existing P41 journey; the 9 headline gates RED on the base tree for exactly the right reasons, the 5 controls PASS on the base tree and stayed green). No database schema changes (v1.2.2 carries forward); no backend changes (an FE-only sprint — every backend type/status contract is the documented, correct surface; the UI's type branch aligns to the response truth).

- ✅ **The document detail's quote branch now derives from the RESPONSE's own `document_type`, not the route `variant`** (the headline — the P40 `isCreditNote` pattern applied to the codebase's oldest type branch, live-proven at THREE layers before the fix): the backend detail endpoint is type-agnostic, so the URL is free to disagree with the document — and every downstream branch (the framing, "Quote To"/"Bill To", the P42 Send gate, the P38 InvoiceNow gate, the P41 Record-Payment gate, the Convert workflow, the converted badge) inherited the route's claim instead of the document's. The live probes: (i) the APPROVED quote QT-00007 under `/invoices/{id}` rendered INVOICE framing + "Bill To" + the Send button ENABLED (the click's failure toast verbatim: "Cannot email document. Document type is 'SALES_QUOTE'. Only SALES_INVOICE and SALES_CREDIT_NOTE documents can be emailed.") + Send via InvoiceNow visible + the Record Payment deep-link carrying the QUOTE id + Convert absent + the converted badge absent — every P42/P41/P38 gate re-opened at once through the route dimension; (ii) the mirror — the DRAFT invoice under `/quotes/{id}` rendered QUOTATION framing + a Convert button whose click was the guaranteed 400 ("Only quotes can be converted to invoices."); (iii) the executed money-state chain — the wrong-route Record Payment deep-link prefilled the quote as the receive-payment form's invisible allocation, the submit returned "Payment received", and the quote flipped to PAID (amount_paid 10.9000) while its converted invoice stayed DRAFT (0.0000) — the exact P41-H1 class, live through the URL surface (substrate repaired immediately via the correction engine: payment voided, the cascade deleted the allocation, the quote restored to APPROVED — verified). Reachability: URL-paste only (every in-app link producer verified type-correct). Fixed: post-load `isQuote` derives from `invoice.document_type === "SALES_QUOTE"`; the route `variant` keeps only the pre-load roles (the P41 loading/guard nouns + their back links); the header back link derives from the response truth. The wrong route self-corrects: the document's own type drives the framing, the gates, and the badges on every route.
- ✅ **The gate (post-change)**: backend 1166P/0F/5S (unchanged — the FE-only sprint re-ran the full suite) · vitest 739 → **753** (89 files, +14 the P43 gates) · tsc 0 · eslint 0E/0W · live e2e **46/46** (the converted-link journey gains the wrong-route block) · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-fourth + fifty-fifth settlements) · the `translate` probe re-PASS · npm audit 0 (dev+prod) · build:server green + prod-CSP 5/5 · ruff production 148 / tests 73 (unchanged — no backend file touched) · the live contracts re-verified (the quote under `/invoices/{id}` renders QUOTATION framing with the Send button DISABLED, InvoiceNow/Record Payment absent, "Quote To" + the converted badge rendering; the invoice under `/quotes/{id}` renders INVOICE framing with no Convert) · 8 pixel-verified screenshots (296-303)

#### P42 Sprint: The Send-Affordance Truth — The Email-Button Gate + The Toast Noun + The Quote-To Costume — 2026-11-29 (session 85)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P42.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 1 new frontend vitest spec + 1 additive e2e assertion in the existing P41 journey; the 6 headline gates RED on the base tree for exactly the right reasons, the 7 controls PASS on the base tree and stayed green). No database schema changes (v1.2.2 carries forward); no backend changes (an FE-only sprint — the P39 email contract is the documented, correct surface; the UI gate aligns to it).

- ✅ **The Send (email) button's type + status gates (the headline — reproduced live at BOTH layers, on the P41 sprint's own surface)**: `canSend` had NEVER excluded quotes (verified across every commit since P7 — the P39 plan's inline quote of the line claimed a `!isQuote` existed, a transcription error that registered the false belief "canSend excludes quotes" as fact for three sprints), while the P39 backend gate refuses every SALES_QUOTE with a 400 — and the convert flow marks every converted quote **APPROVED**, the exact status the button enabled. The same gate also forgot the STATUS dimension: the backend accepts only APPROVED/PARTIALLY_PAID/PAID, but the button enabled for ANY non-DRAFT/non-VOID status (SENT/OVERDUE — always a 400) — the exact P8/G-8 class fixed for the InvoiceNow sibling 33 sprints ago, never swept onto the email button. Live-verified at three layers: the Playwright probe on the APPROVED quote QT-00004 (button `visible: true, disabled: false`), the agent-browser click (the failure toast verbatim: "Cannot email document. Document type is 'SALES_QUOTE'. Only SALES_INVOICE and SALES_CREDIT_NOTE documents can be emailed."), and the executed API probe (the 400). Fixed: `canSend` mirrors the backend contract exactly — `!isQuote && ["APPROVED", "PARTIALLY_PAID", "PAID"].includes(status) && contact.email` — the invoice + credit-note paths byte-identical on their emailable statuses; the quote-email product question (a quotation's own template + copy review) stays with the P39 register
- ✅ **The success toast's type-true copy (the last invoice-hardcoded copy on the email journey)**: the backend response has carried the document's own noun since P39 ("Credit note email has been queued for sending."), but the hook's `onSuccess` ignored the response and toasted the hardcoded "Invoice sent / The invoice has been sent via email." — mislabelling every emailed credit note as an invoice, and promising "has been sent" for an async Celery action that has only been QUEUED. Fixed: the toast renders the response's own `message` (title "Sent"), and the mutation's response annotation gains the REAL send-email envelope (`SendEmailResponse` — the pre-P42 `Invoice` annotation was a type lie of the hook family's own documented P5 class)
- ✅ **The quote variant's "Quote To" costume (the PDF's own noun)**: the web detail hardcoded "Bill To" while the customer-facing `quote_pdf.html` renders **"Quote To"** (line 113 — the presentation gold standard). Fixed: the label derives from the variant; the invoice path stays byte-identical
- ✅ **The gate**: backend **1166P/0F/5S** (unchanged — the FE-only sprint still re-ran the full suite) · vitest **739/739 (88 files)** (+13 the P42 gates) · tsc 0 · eslint **0E/0W** · live e2e **46/46** (the converted-link journey gains the Send-disabled assertion) · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-second + fifty-third settlements) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no backend file touched) · the live contracts re-verified (the APPROVED quote's Send button renders DISABLED with Void/PDF/Print kept; the APPROVED invoice + credit note KEEP theirs enabled; the toast renders "Sent — Invoice email has been queued for sending.") · 8 pixel-verified screenshots (288-295)

#### P41 Sprint: The Workflow-Affordance Truth — The Record-Payment Gate + The Converted-Invoice Link + The Noun Costumes — 2026-11-29 (session 82)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P41.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 1 new frontend vitest spec + 1 new e2e test + 1 additive assertion in the existing P40 e2e journey; the 4 headline gates RED on the base tree for exactly the right reasons, the 6 controls PASS on the base tree and stayed green). No database schema changes (v1.2.2 carries forward); no backend changes (an FE-only sprint — the one backend-adjacent dimension, the `allocate()` document-type gate, is the P8-registered credit-note allocation-model decision and stays registered, untouched).

- ✅ **The Record Payment gate on credit notes (the headline — reproduced live at the browser layer + executed at the API layer)**: the CTA rendered on every outstanding credit note (`canRecordPayment` excluded quotes, never credit notes — the P38 InvoiceNow-button class: a gate that forgot a type) while the receive-payment form is an INVOICE workflow (its AllocationSection queries `type=SALES_INVOICE` only) — so the deep-link prefill's CN allocation entry rode the submit **INVISIBLE**: no row, no amount input, no feedback. The executed probe proved the chain: `POST /banking/payments/receive/` with the traced payload → **201** — CN-00001 mutated APPROVED → **PAID**, amount_paid 0 → 272.50, amount_due → 0, while the original INV-00001 (1090.00) stayed **un-netted** (the credit consumed by a cash receipt that nets to nothing; the customer's real invoice still outstanding — the probe was reverted by voiding, the substrate restored exactly). Fixed: `canRecordPayment` gains `!isCreditNote` — the UI affordance now matches the supported workflow; the invoice path stays byte-identical (the pinned P9/B-3b contract); the backend allocation-model decision stays registered (the UI gate closes 100% of the UI-reachable paths to the hazard)
- ✅ **The quote detail's converted-invoice link (the P40 register's own deferred candidate, confirmed live)**: the serializer has carried `related_document` for quotes since P40 (the converted invoice — `convert_quote_to_invoice` persists the FK); the quotes LIST shows the CONVERTED badge (P9/C-6); the quote DETAIL page rendered nothing about where the quote went (the live probe on QT-00001 → INV-00031 found zero document links — only the nav sidebar + the New Invoice CTA). Fixed: the linked **"Invoice INV-00031"** badge (aria-label "Converted invoice INV-00031") in the quote detail header — the forward-link semantic (where the quote WENT, distinct from the credit note's backward "Original" correction reference — the register's "own label design" requirement), navigating to the converted invoice's detail page
- ✅ **The quote variant's noun costumes (the P40 voidNoun class, two lines over)**: the loading state read **"Loading invoice…"** and the no-org guard **"Select an organisation to view its invoices."** on the quote variant (the error state already derived `docNoun` correctly). Fixed: `Loading {docNoun}…` + the plural branch — the same noun discipline the P40 fix applied to the void dialog
- ✅ **The gate**: backend **1166P/0F/5S** (unchanged — the FE-only sprint still re-ran the full suite) · vitest **726/726 (87 files)** (+16 the P41 gates) · tsc 0 · eslint **0E/0W** · live e2e **46/46** (+1 the converted-link journey; the credit-notes journey gains the no-Record-Payment assertion) · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-first settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no backend file touched) · the live contracts re-verified (the CN detail has no Record Payment affordance while keeping Send/PDF; the QT detail's converted badge navigates to INV-00031; the outstanding invoice INV-00012 keeps its prefilled Record Payment link) · 8 pixel-verified screenshots (280-287)

#### P40 Sprint: The Credit-Note Web Presentation Truth — The Payment-State Semantics + The Original-Invoice Reference + The Entry Path — 2026-11-29 (session 79) The Credit-Note Web Presentation Truth — The Payment-State Semantics + The Original-Invoice Reference + The Entry Path — 2026-11-29 (session 79)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P40.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 2 new specs [a backend pytest spec + a frontend vitest spec] + 1 new e2e spec; the 8 headline gates RED on the base tree for exactly the right reasons, the controls PASS on the base tree and stayed green). No database schema changes (v1.2.2 carries forward); every fix is serializer/component level.

- ✅ **The credit-note payment-state semantics (reproduced live at the browser layer)**: the detail page's payment-state block rendered **"Amount Paid 0.00 / Amount Due 272.50" with the due value in alert red** on the demo CN-00001 — presenting the credit as a customer debt (the customer does not owe SGD 272.50; the value is the UNAPPLIED CREDIT that nets against the original invoice). Fixed: the credit-note branch carries its own vocabulary — **"Amount Applied" / "Amount Unapplied"** (the allocation engine's own words), with the alert red dropped on the credit branch (red communicates owed money — exactly backwards for a credit); the invoice path stays byte-identical ("Amount Paid" / "Amount Due" red — the pinned P6/F-11 contract)
- ✅ **The original-invoice reference on the operator surface**: the detail serializer omitted `related_document` while the LIST serializer carries the bare id, the CREATE serializer accepts it (P14/H-4), and the customer-facing PDF has rendered the "Original Invoice" block since P37 (the IRAS requirement) — the operator could not see which invoice a credit note corrects without downloading the PDF. Fixed: `InvoiceDocumentDetailSerializer` gains the nested **`related_document` {id, document_number, issue_date}** (additive; the invoice path serializes null); `get_document` select_relateds the FK so the reference rides the detail SELECT (the credit-note detail costs the same bounded query set as the invoice detail — pinned by a query-parity gate); the detail page renders the linked **"Original INV-00001"** badge navigating to the original invoice
- ✅ **The credit-note entry path (the NEW discovery)**: NO UI navigation path reached a credit note at all — the invoices list hardcoded `type=SALES_INVOICE`, the quotes list sends its own filter, the banking allocation filters to invoices/bills: the credit-note detail page was a phantom surface reachable only by pasting its URL. Fixed: the invoices page carries a **type filter (Invoices / Credit notes, defaulting to Invoices — the default view byte-identical to the P9/C-2 lockout)** with the offset reset on change (the P27 filter-change state machine), type-aware heading/subtitle/placeholder/empty-state copy
- ✅ **The void dialog's type-true noun**: the void confirmation hardcoded "Void invoice {number}" on every variant — the live probe on CN-00001 read **"Void invoice CN-00001?"** (the P39 raw-type-in-a-costume class, on the web; the QUOTE surface rendered "Void invoice QT-…?" too). Fixed: the noun derives from the document type ("Void credit note CN-…?" / "Void quote QT-…?" / "Void invoice INV-…?"); the invoice-specific "paid invoices require a credit note instead" clause renders only on the invoice branch
- ✅ **The gate**: backend **1166P/0F/5S** (+7 the P40 gates) · vitest **710/710 (86 files)** (+12 the P40 gates) · tsc 0 · eslint **0E/0W** · live e2e **45/45** (+2 the P40 credit-notes journey) · rls_smoke 13/13 · mobile-nav 17/17 (the forty-ninth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contract re-verified (the browser journey through the type filter reaches CN-00001; the detail page carries "Original INV-00001" linked + "Amount Unapplied" neutral; the void dialog reads "Void credit note CN-00001?"; the API detail response carries `related_document` with the real number) · 8 pixel-verified screenshots (272-279)

#### P39 Sprint: The Emailed-PDF Credit-Note Gates — The Workflow-Layer Unblocking + The Email Presentation Truth — 2026-11-29 (session 76)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P39.md` (validated against the codebase before execution — the gate-ordering analysis confirmed the status/recipient gates sit BEHIND the type gate, making them RED gates on the base tree; every behavioural change TDD — RED first: 1 new spec, 8 RED gates on the base tree + 5 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes (the UI already rendered the Send affordance the backend refused — the exact P38 precedent).

- ✅ **The emailed-PDF credit-note gate (the headline — reproduced live at BOTH layers)**: the P38 deferred register had registered this widening with the rationale "the UI advertises NO email affordance for credit notes" — **that rationale was factually wrong** (a live browser probe on the demo CN-00001 found the plain Send button rendering ENABLED — `canSend` excludes quotes, not credit notes) while the backend refused every non-SALES_INVOICE with 400 (the P18/BE-L5 gate, calibrated pre-P37 when the PDF rendered the raw enum as the heading). The P37 pass made the credit-note PDF truthful (the CREDIT NOTE heading + the Original Invoice block), expiring the gate's own stated rationale. Fixed: the type gate widens to the emailable set **{SALES_INVOICE, SALES_CREDIT_NOTE}**; quotes + inbound PURCHASE_* types still refused. Verified live: `POST /documents/{CN-00001}/send/` → **200 `sent:true`** with the eager console backend carrying the type-true email; the DRAFT/VOID/quote/no-recipient controls still 400 with their documented messages; the browser Send button succeeds with the toast
- ✅ **The email presentation truth (the sibling the widening makes mandatory in the same sprint)**: the email layer was invoice-hardcoded end to end — the subject `Invoice {number}`, the body "your invoice" / "Amount Due:", the response copy "Invoice email…". Widening the gate without this pass would have emailed a credit note mislabelled as an invoice (the P38 raw-type-in-a-costume lesson). Fixed: `DOCUMENT_TYPES` gains the central `email_noun` registry entry; the subject/body/response copy carry the document's own noun (**"Credit note CN-00001 from …"**, "your credit note", "Total:" — the P37 PDF-heading pattern applied to the email layer), byte-identical on the invoice path (the pinned contract); plus the guarded Due Date line (a PATCHed-to-NULL due_date emailed "Due Date: None" — the PDF template always guarded; the email never got the pass)
- ✅ **The gate**: backend **1159P/0F/5S** (+13 the P39 gates) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-seventh settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contract re-verified (the real demo credit note emails 200 with the type-true subject on the console backend; the browser toast renders) · 8 pixel-verified screenshots (264-271)

#### P38 Sprint: The Credit-Note InvoiceNow Gates — The Workflow-Layer Unblocking + The Celery Web-Process Wiring — 2026-11-28 (session 74)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P38.md` (validated against the codebase before execution — the gate-ordering + fixture-impact analysis confirmed in source before the first edit; every behavioural change TDD — RED first: 2 new specs, 6 RED gates on the base tree + 6 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes (the UI already rendered the affordance the backend refused).

- ✅ **The credit-note InvoiceNow gates (the headline — reproduced via live probe on the real demo credit note)**: the transmission pipeline has guaranteed the full credit-note truth since P37 (the mapper threads the BillingReference, the generator emits the PINT-SG CreditNote, **BR-SG-07** pins the reference floor), but BOTH workflow entry points refused credit notes — `send_invoicenow`'s P9/C-3 type gate (calibrated pre-P34 when the credit-note path was hollow) and `approve_document`'s SALES_INVOICE-only auto-transmit condition — while the UI rendered the "Send via InvoiceNow" button on APPROVED credit notes (it always 400'd). The IRAS e-Tax Guide §11.6 expects credit note data on the InvoiceNow channel. Fixed: both gates widen to the outbound transmittable set **{SALES_INVOICE, SALES_CREDIT_NOTE}**; quotes + inbound PURCHASE_* types still refused (their UBL rendering would be an invoice-shaped misdelivery — the original P9/C-3 hazard). Verified live: `POST /documents/{CN-00001}/send-invoicenow/` → **200/QUEUED with a real transmission_log_id**; the DRAFT + quote controls still 400 with their documented messages
- ✅ **The Celery web-process wiring (discovered during this sprint's own live contract re-verification — the first REAL `queue_task` dispatch on a Peppol-configured org)**: `config/__init__.py` was empty — nothing in the backend tree imported `config.celery`, so in every WSGI process the `@shared_task`s bound to Celery's DEFAULT app (broker `amqp://localhost:5672` via kombu's fallback, eager off): the first real transmission dispatch 500'd with Connection refused (reproduced live; the worker escaped only through `celery -A config`'s fallback search). Fixed: the canonical `from .celery import app as celery_app` import — every Django process loads the configured app (broker from `REDIS_URL`, eager under dev/testing). The pre-P38 masking explains the survival: the demo org carried no Peppol settings (every dispatch path returned early) and every test mocks `.delay` or uses `.apply()`
- ✅ **The gate**: backend **1146P/0F/5S** (+12 the P38 gates: 9 InvoiceNow-gate + 3 Celery-wiring) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-fifth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contract re-verified (the real demo credit note queues 200 with a pollable log row through the status surface) · 8 pixel-verified screenshots (256-263)

#### P37 Sprint: The Credit-Note Reference Truth — The BillingReference Wiring + The Reason Note + The PDF Presentation — 2026-11-28 (session 72)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P37.md` (validated against the codebase before execution — the fixture-impact list bounded to exactly 4 mapped-data sites before the first edit; every behavioural change TDD — RED first: 3 new specs, 13 RED gates on the base tree + 7 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes.

- ✅ **The original-invoice reference (the headline — reproduced via live probe on the real demo credit note)**: the DB layer REQUIRES `related_document_id` for every credit note (P14/H-4, quoting the IRAS rule "A credit note must show the number and date of the original tax invoice"); the IRAS InvoiceNow e-Tax Guide §11.6 says the business "should indicate the number and date of the original invoice… when submitting credit note data to IRAS"; the Peppol PINT credit-note syntax carries it as `cac:BillingReference/cac:InvoiceDocumentReference` — but the emitted XML carried **zero** references (the probe on CN-00001 → INV-00001 measured 0 elements, 0 occurrences of the number) and the PDF showed none. Fixed: the mapper threads the FK (`_map_billing_reference` — the IBG-03 shape: number + issue date); the generator emits the group in the UBL position; the CAC + CreditNote XSDs declare the shape; **BR-SG-07** pins the presence floor on every CreditNote root (sound — the service layer enforces the FK unconditionally); the PDF renders the "Original Invoice" block (number · date) under a proper **CREDIT NOTE** heading (the raw `SALES_CREDIT_NOTE` enum retired)
- ✅ **The reason note (BR-111-GST-SG)**: the mapper dropped `notes` and the generator emitted no `cbc:Note` on either path. Fixed: the guarded `cbc:Note` emission on BOTH document paths (at most one — the data model carries a single notes field) with **byte-stability for notes-empty documents** (the invoice XML on the demo substrate is byte-identical to the P36 bytes)
- ✅ **The gate**: backend **1134P/0F/5S** (+20 the P37 gates) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-third settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (the real demo credit note carries the reference and validates clean with the layer ON; the reference-stripped control fails with BR-SG-07 named; the invoice bytes unchanged) · 8 pixel-verified screenshots (248-255)

#### P36 Sprint: The Peppol Arithmetic Truth — The BR-CO Calculation Rules + The Tax-Currency/Percent Truth — 2026-11-28 (session 70)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P36.md` (validated against the codebase before execution — the rule-set prototype executed against the real generator output BEFORE any production edit: 39/39 probe scenarios as predicted, catching two XPath-1.0 traps pre-implementation; every behavioural change TDD — RED first: 2 new specs, 16 RED gates on the base tree + 9 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes.

- ✅ **The arithmetic truth (the headline — the registered P35-deferred axis, reproduced)**: the `.sch` business-rule layer checked the currency consistency and the presence floors but NO calculation rules — a real APPROVED invoice with `TaxInclusiveAmount` tampered +500 passed validation CLEAN, and the same document with a line amount tripled passed CLEAN. Fixed: the six-rule BR-CO pattern wired into the Schematron layer — **BR-CO-10** (Σ line net amounts == LineExtensionAmount), **BR-CO-13** (TaxExclusive == LineExtension — the repo's no-allowance/charge form), **BR-CO-15** (TaxInclusive == TaxExclusive + TaxAmount), **BR-CO-16** (Payable == TaxInclusive − Prepaid), **BR-CO-14** (TaxTotal == Σ subtotals — exact by the deposit exemption), **BR-CO-17** (the per-subtotal rate math with the per-line-rounding-SOUND bound: the DB rounds GST per line to 2dp, so |tax − taxable×rate/100| ≤ 0.005 × line count — never false-rejects, still catches gross tampering). The XPath-1.0 precision conversation resolved: the 0.00005 quantization guard absorbs the double-vs-Decimal error; `sum()` reads absent elements as 0 (the NaN trap caught by the prototype)
- ✅ **The tax-currency truth (a P33-class survivor)**: the mapper hardcoded `"tax_currency": "SGD"` — a USD document emitted `TaxCurrencyCode=SGD` beside `DocumentCurrencyCode=USD` and `currencyID="USD"` amounts (the exact P33 hazard class, masked by the P33 USD fixture itself carrying "SGD"). Fixed: the mapper carries the document currency; the generator emits `TaxCurrencyCode` ONLY when it differs (the UBL semantic — the element exists to declare a DIFFERENT tax currency). Net: the redundant element is retired on SGD documents, the false declaration is gone on non-SGD documents
- ✅ **The Percent truth**: the tax-category Percent was formatted through a float — `str(float(0.07) × 100)` = `"7.000000000000001"` (a float artifact in a financial document's stated tax rate; the 7% rate rows are live in the DB). Fixed: the Decimal-formatted canonical form (`"9"`, `"7"`, `"8.75"`, `"0"` — the `f` format spec avoids normalize's `1E+2` trap)
- ✅ **The gate**: backend **1114P/0F/5S** (+25 the P36 gates: 13 arithmetic rules + 12 tax-currency/Percent) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-first settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (ALL 37 real demo documents validate clean with the arithmetic layer ON; the three tampered-total controls fail with the BR-CO rules named; the two deliberate byte changes verified: TaxCurrencyCode omitted, the Percent canonical form) · 8 pixel-verified screenshots (240-247)

### Previous Milestones

#### P35 Sprint: The Peppol Business-Rule Truth — The Schematron Wiring + The Failure-Path Truth — 2026-11-28 (session 68)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P35.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 2 new specs, 14 RED gates on the base tree + 2 designed controls). No database schema changes (v1.2.2 carries forward — the `.sch` under `apps/peppol/schemas/` is an application artefact); no frontend component changes.

- ✅ **The Schematron business-rule truth (the headline — a triple defect, all reproduced)**: (a) `PINT-UBL-validation.sch` declared the WRONG XML namespace (`dml` — a typo of the ISO Schematron `dsdl`) AND an unsupported `queryBinding="xslt2"` (lxml ships only the XSLT 1.0 skeleton) — the artefact had never been loadable by ANY ISO-Schematron implementation; (b) `_validate_schematron` was a never-called placeholder returning `[]` — `schematron_errors` in every result was the constant empty list, and a USD document with ONE amount's `currencyID` tampered to SGD passed validation clean (the cross-element truth the XSD cannot express); (c) the one test on the axis was vacuous (`assert ... or True`). Fixed: the `.sch` rewritten (the true `dsdl` namespace + the `xslt` binding + the four UBL namespace bindings) with a five-rule deterministic XPath 1.0 set — the root type, `cbc:ID`/`cbc:IssueDate` presence, the `DocumentCurrencyCode` shape, **the amount-currencyID consistency sweep (BR-SG-06 — the P33 truth pinned in the validation layer)**, at least one line; the layer wired into BOTH validate methods with the fail-closed load posture (the P9/S-3 contract mirrored); `is_valid` folds both error lists; the SVRL failed-asserts extracted as message+location dicts
- ✅ **The transmission failure-path truth**: `_execute_transmission`'s error join (`"; ".join(errors)`) raised `TypeError` on the REAL validator's dict shape — the outer `except` converted a `VALIDATION_ERROR` into an `INTERNAL_ERROR` carrying a Python TypeError string, hiding the document's defect from the operator. Fixed: the shape-tolerant formatter (dicts → message values, strings pass through); a REAL transmission spec feeds a genuinely schema-invalid document through the seam (no validation mock) and asserts the `VALIDATION_ERROR` code + the real message text
- ✅ **The gate**: backend **1089P/0F/5S** (+16 the P35 gates: 10 schematron business rules + 6 transmission failure-path/formatter) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the thirty-ninth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (the invoice + credit-note XML on REAL demo documents validate clean with the business-rule layer ON — byte-stable; the tampered-currency control fails with BR-SG-06 named) · 8 DOM-verified screenshots (232-239)

### Previous Milestones

#### P34 Sprint: The Credit-Note Peppol Truth + The ISO-4217 Currency-Input Truth — 2026-11-28 (session 66)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P34.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 3 new specs, 15 RED gates on the base tree; the plan AMENDED mid-sprint when the TDD RED gate exposed the defect one level deeper). No database schema changes (v1.2.2 carries forward — the XSDs under `apps/peppol/schemas/` are application artefacts); no frontend component changes.

- ✅ **The credit-note Peppol truth (the headline — a triple defect, all reproduced)**: (a) `generate_credit_note_xml` emitted header-only UBL — the mapper's parties/totals/lines were all discarded; (b) the transmission service validated the CreditNote root against the INVOICE XSD — a CreditNote can never pass it, so every real credit-note transmission was doomed to FAILED; (c) the CreditNote XSD carried the Invoice-2 targetNamespace (a copy-paste artefact) and the InvoiceLine/InvoicedQuantity shape. Fixed: the generator emits the full PINT-SG structure (parties, payment terms, tax total, monetary total, and the true UBL 2.1 `cac:CreditNoteLine`/`cbc:CreditedQuantity` lines with the P33 currency thread); the transmission dispatches the validator by document type exactly as it dispatches the generator
- ✅ **The discovered depth (the TDD RED gate caught it)**: the generated INVOICE also failed its own XSD — the single-file XSDs declared the cbc/cac children as LOCAL elements in each root's target namespace and never declared the amount attributes (`currencyID`/`unitCode`/`schemeID`) at all. **The validation layer was decorative for BOTH paths** — every generated document failed validation, so every real transmission would have been marked FAILED before reaching the access point. Fixed at the root: both XSDs restructured into the true three-namespace UBL shape (NEW `ubl-CommonBasicComponents-2.xsd` + NEW `ubl-CommonAggregateComponents-2.xsd` + both root XSDs as ref-based sequencers). The generated invoice AND credit note now validate clean (is_valid=True, 0 errors — verified live on real demo documents)
- ✅ **The ISO-4217 currency-input truth**: the five currency input surfaces (org create/PATCH `base_currency`, bank-account create `currency`, payment receive/make `currency`) accepted any ~3-char string — a typo like "XYZ"/"SGE" (or a 2-char "US" on the create path) reached the database and propagated into the P33 currency-truth surfaces. Fixed: a NEW shared `common/currency.py` (the active-code allowlist, case-normalising) wired into all five validators; the typed 400 field error verified live
- ✅ **The gate**: backend **1073P/0F/5S** (+26 the P34 gates: 11 credit-note + 10 currency-vocabulary/org + 5 banking) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the thirty-seventh settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (the invoice + credit-note XML on REAL demo documents validate clean with SGD-only currencyIDs — byte-stable; the org PATCH garbage-currency 400s typed; the `usd`→`USD` live normalization; the three reports + account-balance currency byte-identical) · 8 DOM-verified screenshots (224-231)

### Previous Milestones

#### P33 Sprint: The Currency-Truth Closure — 2026-11-28 (session 64)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P33.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 3 new specs, 8 RED gates on the base tree). No schema changes (v1.2.2 carries forward); no frontend component changes (the web tree consumes whatever currency the backend sends).

- ✅ **The Peppol amount-currency truth (the headline)**: `XMLGeneratorService` hardcoded `currencyID="SGD"` on all 11 amount elements while the mapper flows the document's own currency into `DocumentCurrencyCode` — a USD/EUR-denominated invoice transmitted through InvoiceNow produced internally inconsistent UBL (DocumentCurrencyCode=USD beside currencyID="SGD" amounts; a Peppol PINT-SG validation hazard). The existing tests only ever built SGD payloads — the fixture masked the hardcode. Fixed: the document currency threads through `_create_tax_total`/`_create_monetary_total`/`_create_invoice_line`; byte-identical for SGD documents
- ✅ **The financial-reports denomination truth**: the trial balance / P&L / balance sheet responses hardcoded `"currency": "SGD"` while the ledger they aggregate is denominated in the org's `base_currency` (the invoice PDF already rendered the truthful value). Fixed: the views read the org's `base_currency` (one indexed-PK query per report request)
- ✅ **The account-balance currency truth**: `AccountBalanceView` hardcoded `"currency": "SGD"` behind a literal TODO while the Account model carries its own `currency` field. Fixed: the account's own currency; the TODO retires
- ✅ **The gate**: backend **1047P/0F/5S** (+11 the currency-truth gates: 6 Peppol + 3 reports + 2 account-balance) · vitest **698/698 (85 files)** · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the thirty-fifth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (the reports + account-balance currency byte-identical on the SGD substrate; the not-found 404 + the typed-400 allocation bodies byte-stable; the Peppol XML on a real demo document carries only its own currency) · 8 DOM-verified screenshots (216-223)

### Previous Milestones

#### 🎉 P32 Sprint: The Dead-Code & Shadow-Fragility Closure + The Tests-Tree Residual + The Extended Closed-Class Ratchet — 2026-11-28 (session 62)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P32.md` (validated against the codebase before execution; the one behavioural contract TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web tree is untouched).

- ✅ **The dead-code/shadow/suppress closure (the headline)**: the 3 dead service-seam bindings retired (`payment_service.void`'s never-read `reversal` — the side-effect call stays, `document_service.transition_status`'s refactor-leftover `old_status`, `approve_document`'s guard-query `fiscal_period`), the live F402 fragility renamed (`DocumentSummaryView.get`'s loop variable shadowed the DRF `status` module — one future `status.HTTP_xxx` from a runtime crash), the journal E741/A001 renames (`l` → `line`, `credits` → `credit_total` — `credits` shadows a Python builtin; the incomplete-rename regression the suite caught and fixed is the lesson), the SIM105 ×10 contextlib.suppress conversions, the B009/B017/B905/N806/N802/SIM108/SIM110/UP015 hardening (the B017 tightening exposed a test that had been passing VACUOUSLY — the blind `pytest.raises(Exception)` swallowed pytest-django's db-blocker RuntimeError; now marked + specific-class), and the S608/E402 documented suppressions (the parameterized-query false positive + the 13 deliberate end-of-file imports). Production ruff **211 → 148**
- ✅ **The tests-tree residual closure**: the F811 fixture class closed **architecturally** — `payment_fixture` moved to `tests/integration/conftest.py` (pytest's own discovery; the 7 cross-module import-is-the-side-effect blocks deleted), pinned by the NEW no-import resolution spec (`tests/integration/test_conftest_fixture_resolution_p32.py` — the RED run proved the fixture unreachable without the import). The mechanical remainder closed (F841 ×9, SIM117 ×8, C408 ×7, B007 ×6, E741 ×4, F821 ×2 via TYPE_CHECKING, the S105/S106/S108 tests per-file-ignores contract). Tests ruff **158 → 73** (E501 only — the SIM105 conversion closed the tests-tree S110 with it; the honest re-measured baseline: the P31 report's 157 under-counted by the W605 this sprint closed)
- ✅ **The extended closed-class ratchet**: `make lint-mechanical` + the CI step now gate the P30/P31 set **+ F841,F811,F402,E741,A001,N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108** over production + tests — the per-file-ignores scope the test-tree allowances, so a hardcoded password introduced in PRODUCTION code still fails the gate
- ✅ **The gate**: backend **1036P/0F/5S** (+2) · vitest **698/698 (85 files)** · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (thirty-third settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · the live contracts re-verified (the not-found 404 + the typed-400 allocation bodies byte-identical; the document-summary endpoint 200) · 8 DOM-verified screenshots (208-215)

### Previous Milestones

#### 🎉 P31 Sprint: The B904 Raise-From Closure + The Tests-Tree Mechanical Extension + The Unified Closed-Class Ratchet — 2026-11-28 (session 59)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P31.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web tree is untouched).

- ✅ **The B904 exception-chaining closure (the headline)**: the registered 66 raise-inside-except sites — the P30 report's own suggested next sprint — now chain explicitly: **62 `from exc`** (every lookup-miss translation, every IntegrityError race, the password propagation, the parse translations, the Celery retries) preserving the cause as `__cause__` (the "direct cause" traceback rendering, never the ambiguous "during handling" wording), and **4 `from None`** where the raised message already embeds the original error's own string (`decimal_utils` ×3, the CSV decode) — the suppressed context is pure duplication. The response bytes are byte-identical (the chaining never touches the rendered HTTP bodies), pinned by NEW `__cause__`/`__suppress_context__` gates (`tests/integration/test_exception_chaining_p31.py` — the RED runs proved the missing chains) and re-verified live (the not-found 404 + the typed-400 allocation bodies)
- ✅ **The tests-tree mechanical extension**: the P30 closure extended to `tests/` — W293 ×99, I001 ×56 (+4 re-sorts), F401 ×66 (every one reviewed: models/stdlib/test-helpers only, no import-is-the-side-effect class; the full 1034-test suite proves it). The tests tree **379 → 157**; the production tree **277 → 211**
- ✅ **The unified closed-class ratchet**: `make lint-mechanical` + the CI step now gate `W291,W293,I001,F401,F403,F405,B904` over **production + tests** — one gate for every class this repo has closed
- ✅ **The gate**: backend **1034P/0F/5S** (+4) · vitest **698/698 (85 files)** · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (thirty-first settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · 8 DOM-verified screenshots (200-207)


#### 🎉 P30 Sprint: The Ruff Mechanical Closure + The Fourth-Surface Walk Completion + The Mechanical-Class Lint Ratchet — 2026-11-28 (session 57)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P30.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web tree is untouched).

- ✅ **The ruff mechanical closure (the headline)**: the registered 928-finding production batch, mechanical classes closed **650 → 0** (W291/W293 whitespace ×378, I001 import order ×122, F401 unused imports ×121 across 51 files, F403/F405 the Django split-settings star imports ×29 — documented via per-file-ignores, the pass-through contract). The register's blind-`--fix` trap is defused: `ruff check --fix` is now SAFE on this tree. The 277 semantic findings stay honestly registered (B904 raise-from ×66, the UP typing batch, E501 + the `make format` axis at 80 files, …). One ride-along: the `contact_service` docstring `\d` escape (a SyntaxWarning on every boot, pre-existing — now clean)
- ✅ **The fourth-surface walk completion**: `reconcile()`/`unreconcile()` returned the bank-transaction row from a plain locked fetch and the response serializer walked `bank_account.account_name` — one extra query per mutation response (the P29 class on the surface whose mutation responses ARE the serialising consumers — it has no detail GET). Fixed: the locked fetches chain `select_related("bank_account")`; the payloads byte-identical, pinned by NEW query-count gates (`tests/integration/test_reconcile_query_counts_p30.py` — the RED runs proved the single-table fetch), and re-verified live with a reconcile round-trip on the demo substrate
- ✅ **The mechanical-class lint ratchet**: `make lint-mechanical` + the same command as a CI step in `backend-tests` — the closed classes can never silently regress (a gate nobody runs is a rubber stamp)
- ✅ **The gate**: backend **1030P/0F/5S** (+2) · vitest **698/698 (85 files)** · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (twenty-ninth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · the live contracts re-verified (the bank-transactions envelope + the reconcile round-trip) · 8 DOM-verified screenshots (192-199)

#### 🎉 P29 Sprint: The Detail-View N+1 Closure + The Per-Glob Coverage Ratchet Raise + The Missing shared Tier — 2026-11-28 (session 55)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P29.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web-tree delta is the coverage-ratchet config).

- ✅ **The detail-view N+1 closure (the headline)**: the three detail seams fetched their row with a plain `.objects.get(...)` while the serializers walked the related FKs — the invoice/quote detail walked **account + tax_code on every line** (a 5-line invoice paid 14 queries where 3 would do, across 8 serialising call sites incl. the PDF context), the journal entry detail walked **account on every line** (the registered "journal detail N+1"), the payment detail walked contact + bank_account. Fixed at the service seam (the same seam as the P28 list push-down): `get_document` selects the contact and prefetches the lines with account + tax_code in ONE joined SELECT; `get_entry` prefetches lines-with-account; `PaymentService.get` joins contact + bank_account — the payloads byte-identical (pinned by NEW query-count gates, `tests/integration/test_detail_query_counts_p29.py`: the RED runs proved the 3-walks-on-a-3-line-document truth)
- ✅ **The per-glob coverage ratchet raise**: the five per-glob tiers still held their P20-measured values (the hooks branches floor sat **15 points** below the measured 51.16) — all raised at the measured floors, plus the NEW `src/shared/**` tier (the P20 tier set had missed the shared primitives; the same blind-spot class it closed for app+providers)
- ✅ **The gate**: backend **1028P/0F/5S** (+3) · vitest **698/698 (85 files)** · coverage green at the RAISED per-glob ratchets · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (twenty-seventh settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · 8 DOM-verified screenshots (184-191)

#### 🎉 P28 Sprint: The SQL-Level Push-Down for the Service-Driven Lists + The Honest Ratchet + The Dev-Tier Dependency Closure — 2026-11-28 (session 53)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P28.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web-tree deltas are the coverage-ratchet config + the dev-tier dependency bump).

- ✅ **The push-down (the headline)**: the four service-driven list surfaces (contacts, documents — invoices AND quotes — payments, bank transactions) materialised the ENTIRE filtered set in Python on every request (`return list(queryset...)`) and the views Python-sliced + `len()`-counted — every 20-row page of an organisation with N documents fetched all N rows. The P24 envelope paged the RESPONSE, not the QUERY. Fixed: the services return lazy querysets; the views count via SQL `COUNT(*)` and page via SQL `LIMIT/OFFSET` — the envelope byte-identical (the P24 suite green, the e2e 43/43), pinned by NEW query-level gates (`tests/integration/test_pagination_pushdown_p28.py`: a paginated request issues a LIMIT-bounded SELECT at the requested page size + a COUNT query — the RED runs proved the unbounded fetch)
- ✅ **The honest ratchet**: the vitest coverage config still held the P20 whole-suite floor (71/60/68/71) while the measured floor had risen to 73.39/62.38/70.72/73.95 — the P21–P27 reports recorded the raise but never wrote it into the config. Raised to 73/62/70/73 (a real gate that fails on regression)
- ✅ **The dependency closure**: the 17 dev-tier npm-audit findings (7 high, all verified dev-only — undici via jsdom, vite via vitest, the rest via the toolchain) closed with in-range semver bumps only; `npm audit` now reports **0 across dev+prod**; the full web matrix re-verified (vitest 698/698, tsc 0, eslint 0E/0W, e2e 43/43, build:server green, prod-CSP 5/5)
- ✅ **The gate**: backend **1025P/0F/5S** (+4) · vitest **698/698 (85 files)** · coverage green at the RAISED ratchet · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (twenty-fifth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · 8 DOM-verified screenshots (176-183)

#### 🎉 P27 Sprint: The Pagination State-Machine Truth — The Debounce Race + The Reset-Consistency Completion — 2026-11-28 (session 52)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P27.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); **no backend changes at all** — the defect class is entirely frontend state-machine wiring.

- ✅ **The debounce mount-run race (the headline, proven by trace)**: the P26 search-debounce effect called `setOffset(0)` unconditionally in its timer body — including on the effect's **MOUNT-run** (~300ms after mount, doubled under React StrictMode in dev) — so a Next click landing inside that window was **silently reverted to page 1**: the offset snapped back, the queryKey returned to the page-1 cache entry, and TanStack served it from cache with **no refetch and no feedback** (the click was simply lost). The serial full-run e2e lost this race deterministically (42/43 three times) while the isolated run passed it — a textbook cache-served revert, invisible to URL-counting assertions. Fixed: the page restart now fires ONLY on a debounced **VALUE CHANGE** (the last-committed-value ref, compared inside the timer callback — an event, never during render); a real search change still restarts the paging (pinned). Applied to the invoices + contacts surfaces
- ✅ **The org-switch offset reset on every list surface (the P25/FE-L3 ledger contract, extended)**: the five P26-paginated surfaces (invoices, contacts, quotes, payments, bank-transactions) carried no org-switch reset — switching org mid-pagination dispatched the new org at the previous offset (a stale-offset fetch + a garbage cache entry per switch, the exact defects the P25 sprint closed on the ledger). Fixed with the same render-time prev-state pattern, pinned per surface by real-hook transport-URL specs (the `ledger-org-switch.test.tsx` pattern — a module mock cannot observe a cache-served revert)
- ✅ **The banking filter-change offset reset**: the payments/transactions lists never restarted the paging when the user changed a filter (payment type, reconciliation, date, bank account) — a reader on page 2 of the narrowed set landed beyond the end. Fixed: the render-time reset on the filters-prop identity change (the parent holds the filters in `useState`; a stable module-level `NO_FILTERS` default keeps the identity compare safe when the prop is omitted)
- ✅ **The gate**: backend **1021P/0F/5S** (unchanged — no backend code touched) · vitest **698/698 (85 files)** (+12) · coverage green at the ratchet (whole-suite floor RAISED to 73.39/70.72/62.38/73.95 by the new suites) · tsc 0 · eslint **0E/0W** · live e2e **43/43 — deterministically this time** (the race window is structurally closed, not timing-narrowed) · rls_smoke 13/13 · mobile-nav 17/17 (twenty-third settlement) · prod-CSP 5/5 · npm audit **0 critical** · **the fresh-DB proof: one bootstrap → the FIRST e2e:full = 43/43, 0 skipped** · 8 DOM-verified screenshots (168-175, the invoices page 2 HELD past the old race window the headline capture)

#### 🎉 P26 Sprint: The Frontend Pagination Wiring + The Peppol Transmission-Log Contract — 2026-11-28 (session 50)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P26.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no backend models touched.

- ✅ **The frontend pagination wiring (the headline)**: the invoices, contacts, payments, bank-transactions and quotes surfaces all loaded the **unbounded** set — every list page fetched its entire history in one response (the exact problem the P24 ledger fix solved, still live on the other five surfaces), the invoices search filtered **client-side over only the fetched rows**, and the contacts hook **discarded the envelope** (`return response.results` — the count was unavailable, so no total or paging was even renderable). Fixed: every surface now pages server-side at size 20 through the P24 `?limit=&offset=` contract with the shared `TablePagination` control; the page identity lives in each hook's queryKey (the cache-paging trap — every paginated hook now carries the pin the ledger set); the invoices search migrated **server-side** (the hook's `search` filter, debounced 300ms); `useContacts` returns the full envelope (the ContactPicker adapted); the P10/L-2 "Load more was doubly dead" registered debt retired with the real controls
- ✅ **The Peppol transmission-log contract (the last unbounded backend list)**: `/peppol/transmission-log/` had no limit/offset, no `id` tiebreaker on the `-transmitted_at` order (the cross-page skip/dup hazard), and computed its three status counters with three separate COUNT queries per request. Fixed: the standard `parse_limit_offset` + `page_envelope` (extended additively with an `extra` payload for the counters — every existing caller byte-identical) + the `-transmitted_at, -id` tiebreaker + one conditional-aggregation query; `limit` absent keeps the envelope byte-identical `{results, count, pending, failed, completed}`
- ✅ **The self-sufficient e2e contract (the P25 lesson applied at design time)**: the new `P26/FE-P1` spec stocks its own fodder through the public API — count-driven, DRAFT documents (no journal lines: the F5 boxes and dashboard stay untouched), idempotent — instead of depending on accumulated substrate. **The proof: fresh DB → one bootstrap → the FIRST `test:e2e:full` = 43/43, 0 skipped**
- ✅ **The gate**: backend **1021P/0F/5S** (+12) · vitest **686/686 (80 files)** (+22) · coverage green at the ratchet (whole-suite floor RAISED to 72.94/70.32/62.38/73.51 by the new suites) · tsc 0 · eslint **0E/0W** · live e2e **43/43** (incl. the fresh-DB first-run proof) · rls_smoke 13/13 · mobile-nav 17/17 (twenty-first settlement) · prod-CSP 5/5 · npm audit **0 critical** (the 17 dev-tier remainder stays deferred) · 8 DOM-verified screenshots (160-167, the paginated invoices page 1/page 2 the headline pair)

#### 🎉 P25 Sprint: The Fresh-Substrate First-Run Truth + The Pagination Contract Hardening — 2026-11-28 (session 48)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P25.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no backend models touched.

- ✅ **The fresh-host first-run truth (the headline, proven end-to-end)**: the §9 bootstrap silently shipped broken invoice/credit-note steps (the line serializer has required `tax_code_id` since P14/M-4 — the POSTs failed behind `|| true` guards and printed "invoice OK ()" with an empty id) and never stocked the volume the P24-era e2e contract needs; a fresh environment reproduced at 40P/1F/1S, not the documented 42/42. Fixed: the SR tax code rides every substrate line (failures now LOUD — exit 1) + **step 4c, the pagination fodder top-up** (a count-driven loop that stocks ≥ 36 ledger lines and ≥ 4 APPROVED invoices, idempotent). **The proof: drop/recreate the dev DB → one bootstrap run → the FIRST `test:e2e:full` = 42/42, 0 skipped** (the P20-era promise restored)
- ✅ **The pagination contract hardening**: a validly-typed but astronomically large offset (`> 2^63−1`) was an untyped **500** on the ledger (Postgres `bigint out of range`) — now the typed 400 on every surface (`parse_int_param` gained `max_value`; the int8 cap); `offset` without `limit` was silently ignored (the full set returned, offset unused) — now the typed 400 (explicit beats silent; no existing consumer sends the shape); the transactions surface joined the P24 test matrix (the coverage gap the P24 commit message overstated); the empty-string params and the full absolute `next` URL shape pinned
- ✅ **The frontend truth/a11y hardening**: the pagination buttons' accessible names now contain their visible text (WCAG 2.5.3 Label in Name — "Previous page"/"Next page"); a page beyond the end (rows shrank server-side between fetches) keeps its controls — the truthful "Showing 0–0 of N" — instead of a false "No journal entries yet" with no way back; the org-switch offset reset happens during render (the React-endorsed prev-state pattern — the guarantee explicit rather than timing-emergent, pinned by a real-hook transport-URL spec)
- ✅ **The gate**: backend **1009P/0F/5S** (+14) · vitest **664/664 (78 files)** (+4) · coverage green at the ratchet · tsc 0 · eslint **0E/0W** · live e2e **42/42** (incl. the fresh-DB first-run proof) · rls_smoke 13/13 · mobile-nav 17/17 (eighteenth settlement) · prod-CSP 5/5 · npm audit **0 critical** (the 17 dev-tier remainder stays deferred) · 8 DOM-verified screenshots (152-159, the fresh-substrate ledger page 1/page 2 the headline pair)

#### 🎉 P24 Sprint: The Server-Side List Pagination — The Ledger Line Materialisation First Target — 2026-11-27 (session 45)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P24.md` (validated against the codebase before execution — every surface hand-audited; every change TDD — RED first). No schema changes (v1.2.2 carries forward); no backend models touched.

- ✅ **The pagination contract (the registered big-ticket deferral, now shipped)**: the additive `?limit=N&offset=M` on the six core list surfaces — the general ledger (line-level, the SQL level: `count()` + the queryset slice), the journal entries, documents, contacts, payments and transactions lists (the envelope level). With `limit` absent the response stays byte-identical `{results, count}` (every existing consumer — the e2e specs, the bootstrap script, rls_smoke, the frontend hooks — keeps working); with it the envelope gains `next`/`previous` (absolute URLs carrying limit+offset+the caller's filters) and `count` reads as the **total** matching rows. Garbage limit/offset are typed 400s (the P7/F-11 convention); limit clamps at the documented max 1000
- ✅ **The ordering tiebreakers (the pagination-correctness prerequisite)**: contacts (`name, id`) and payments/transactions (`-payment_date, -created_at, id` etc.) gained the unique final tiebreaker — Postgres tie order is not stable across executions, so a paginated page boundary could skip or duplicate a same-name/same-date row; pinned by a forced-tie test (two same-name contacts paginate without skip or dup)
- ✅ **The ledger UI pagination (the first consumer)**: the shared accessible `TablePagination` (nav landmark, polite live region "Showing x–y of z", real Previous/Next with boundary-disabled states) + `useLedger` limit/offset forwarding with the **page identity in the queryKey** (the cache-paging trap: pages would otherwise serve each other's cache) + the live e2e paging the real 36-line demo substrate (Next advances to "Showing 21–36", Previous returns)
- ✅ **The gate**: backend **995P/0F/5S** (+26) · vitest **660/660 (77 files)** (+18) · coverage green at the ratchet · tsc 0 · eslint **0E/0W** · live e2e **42/42** (+1) · rls_smoke 13/13 · mobile-nav 17/17 (sixteenth settlement) · prod-CSP 5/5 · npm audit **0 critical** (the 17 dev-tier remainder stays deferred — the dedicated dependency sprint) · 8 DOM-verified screenshots (144-151, the ledger page 1/page 2 the headline pair)

#### 🎉 P23 Sprint: The Mobile-Nav Drawer Slide Truth + The Vitest Advisory Closure — 2026-11-27 (session 44)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P23.md` (validated against the codebase before execution — the transition token compile-proven live; every fix TDD — RED first). No schema changes (v1.2.2 carries forward); no backend code changes (the P21 suite re-verified green on a fresh clone).

- ✅ **The drawer-slide truth (the mobile-nav Tailwind v4 bug, compile- and live-proven)**: Tailwind v4 renders `translate-x-*` through the **standalone `translate` CSS property** — the aside's `transition-[transform,visibility]` omitted it, so the 300ms slide never interpolated (the drawer snapped open/closed while every functional probe stayed green; the exact Trap 5(b) class in `docs/Tailwind-V4-Validation-Report.md`). Fixed to `transition-[transform,translate,visibility]`; the live agent-browser probe now reads `transitionProperty: "transform, translate, visibility"` and samples 16 intermediate translate values mid-flight
- ✅ **The animation-contract gate**: a new vitest spec (`shell-drawer-transition.test.tsx`) pins the compiled transition token + the positioning contract, and a new e2e spec (`P23/FE-M1`) asserts the computed `transition-property` in a real browser — the compiled-CSS gate the 13 prior mobile-nav settlements lacked
- ✅ **The vitest advisory closure**: `vitest` + `@vitest/coverage-v8` bumped ^4.0.18 → **^4.1.12** (the fixed 4.x line, a minor bump inside the caret range) — **both critical advisories closed** (GHSA-82fw-gwwq-j7x9 + GHSA-qxg6-89mg-rqv8; 20 → 17 findings, all remaining dev-tier, the production set clean)
- ✅ **The gate**: backend **969P/0F/5S** (re-verified) · vitest **642/642 (76 files)** · coverage green at the ratchet · tsc 0 · eslint **0E/0W** · live e2e **41/41** · rls_smoke 13/13 · mobile-nav 17/17 (fifteenth settlement — with the slide animating) · prod-CSP 5/5 · npm audit **0 critical** · 8 DOM-verified screenshots (128→136-143, incl. the drawer captured mid-slide)

#### 🎉 P21 Sprint: The List-Envelope Unification, the InvoiceNow Evidence Stamp, the Cache-Commit Truth & the Banking A11y Batch — 2026-11-27 (session 42)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P21.md` (validated against the codebase before execution; every fix TDD — RED first). No schema changes (v1.2.2 carries forward).

- ✅ **The list-envelope unification (the deferred register's big-ticket item)**: every LIST endpoint now returns `{results, count}` — the 7 non-conforming sites (the orgs list, fiscal years, the bare-array `/auth/organisations/`, the journal trial balance + entry types, the IRAS tax-code info, the GST return-periods POST) unified; reports keep `{data: {...}}` (*lists → results, reports → data*); the frontend consumers + the e2e helpers + the bootstrap script migrated in the same commit; the prerequisite for list **pagination** (still deferred, now unblocked); the VACUOUS RLS isolation assert fixed (`test_rls_isolation.py` read `.get("data", [])` against a `{results}` endpoint — the assertion always passed)
- ✅ **The InvoiceNow evidence stamp**: `invoicenow_sent_at` is written on a DELIVERED Peppol transmission (nothing ever wrote it — the void/unallocate "restore to SENT" branch was dead code)
- ✅ **The cache-commit truth**: the dashboard + account-balance cache invalidations moved to `transaction.on_commit` (a delete inside the transaction re-seeds the stale value in the delete→commit window); void_document + manual journal entries now invalidate the dashboard cache too (the P5/H-3 completion)
- ✅ **The bank-account default-flag locking**: `set_default`/`update`/`deactivate` row-locked with scoped `update_fields` saves (two concurrent set_defaults can no longer leave two defaults; the full-row save no longer clobbers concurrent `opening_balance` edits)
- ✅ **The ValidateBalance typed-400 body**: malformed `lines` (non-numeric debit/credit, dict/string bodies) are clean 400s (was AttributeError/InvalidOperation 500s)
- ✅ **The banking a11y batch (the two Highs + the Mediums)**: the Make-Payment Reference input's accessible name; the keyboard-reachable CSV import (`sr-only`, not `hidden`); the import dialog's unique ids; the loader live regions on every remaining surface; the payment-card keyboard contract; the reconcile selection's `aria-pressed`; the GST year read lexically + local-today defaults (the FE-M7 class completion); the visible-label ContactPicker; the dead `accent-primary` token fixed
- ✅ **The gate**: backend **969P/0F/5S** (+19) · vitest **641/641** (+14) · tsc 0 · eslint **0 errors / 0 warnings** · coverage green at the ratchet · live e2e 40/40 · rls_smoke 13/13 · mobile-nav 17/17 (thirteenth settlement) · prod-CSP 5/5

#### 🎉 P18 Sprint: Statutory-Record Locking, the Contrast Debt, the Celery Coverage Completion & the Fresh-Host Truth — 2026-11-27 (session 36)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P18.md` (validated against the codebase before execution; every fix TDD — RED first).

- ✅ **Statutory-record locking (the High)**: `generate_f5`/`review_return` now take the same row lock `file_return` carries — a concurrent recompute can no longer regress a FILED return to COMPUTED while `filed_at` stays populated (the P14/C-2 regression shape, reopened through a race)
- ✅ **The concurrency completion**: `unallocate`/`unreconcile` locked (same lock order as their siblings), `convert_quote_to_invoice` locked (double-convert refused), `add_line`'s line-number race closed + typed 400 on the residual constraint hit, the credit-note cumulative cap locked, header/archived accounts refused at `create_entry` (the TB/ledger divergence closed), `archive_account` locked
- ✅ **The Celery coverage completion**: the three remaining Peppol task bodies open the RLS tenant context (org passed explicitly — the RLS-scoped log row cannot be read to learn it); the production-only `on_commit` dispatch branch now test-covered; deleted-org/document tasks classify as terminal instead of retry-to-death
- ✅ **The contrast debt (the frontend High)**: the three `bg-success text-white` badges (1.33:1!) fixed to `text-void` (15.27:1), the `bg-alert` trio likewise, `--color-text-muted` raised to AA, the header's AAA claim corrected — all pinned by new pairing/ratio regression gates
- ✅ **The real Tailwind v4 fix**: `tw-animate-css` imported — the `animate-in`/`fade-in-0`/`zoom-in-95`/`slide-in-*` family on the Radix primitives compiled to NOTHING in v4 (the v3 plugin's vocabulary silently dead); a compiled-CSS gate now pins the utilities
- ✅ **The genuinely-shared uenSchema**: the invoice customer field normalizes like the org form and the backend (lowercase UENs no longer false-rejected); the org form validates through the shared schema (one message source)
- ✅ **Schema v1.2.2 (§15c completion)**: `django_session` + `django_admin_log` — the `ENABLE_ADMIN` opt-in no longer 500s on a schema-only host
- ✅ **The gate**: backend **914P/0F/5S** (+32) · vitest **601/601** (+19) · tsc 0 · eslint 0 errors / 5 parity warnings · build:server green · CI gains the no-backend e2e job

#### P20 Remediation (2026-11-27, session 40) — the void/transition lock completion, the CSV transaction poisoning, the e2e first-run truth & the test-config ratchet

Source: `docs/REMEDIATION_PLAN_2026-11-27_P20.md` (validated against the codebase before execution; every fix TDD — RED first).

- ✅ **The locking completion (the Highs)**: `void()` locks its affected documents (sorted pre-lock — a concurrently-committed allocation is no longer silently lost from `amount_paid`); `transition_status()` locks + re-validates post-lock + `update_fields` (no stale status/totals writes over a concurrent approval); `allocate()` pre-locks its documents in sorted order (the AB-BA class closed)
- ✅ **The CSV transaction poisoning (the High)**: the per-row savepoint + the `1E15` magnitude bound — one poison row (a NUMERIC(19,4) overflow) is now a typed row error in `errors[]` while the surrounding rows import (never an abort-everything 500)
- ✅ **The e2e first-run truth (the cross-cutting High)**: the banking helper is contact-self-sufficient and the one-command §9 bootstrap script ships (a fresh DB's first full run is green — the red-run-1/green-run-2 flake closed by construction); the posting-side balance-cache invalidation; the a11y Highs (the invoice-form Notes/Terms names, the named back links); the ContactPicker blur dismissal; the timezone-safe date formatter; the one-h1-per-page shell; the loading live regions
- ✅ **The test-config ratchet (the owner's named task)**: the coverage surface expanded to `src/app/**` + `src/providers/**` with per-glob floors, the whole-suite floor RAISED 62/51/52/63 → 71/60/68/71; playwright gained `retain-on-failure` traces + the en-SG/Asia-Singapore locale/timezone pins; `test:all` runs the coverage
- ✅ **The gate**: backend **950P/0F/5S** (+13) · vitest **627/627** (+8) · tsc 0 · eslint **0 errors / 0 warnings** · coverage green at the RAISED ratchet · live e2e 40/40 (green on the FIRST run of a fresh DB) · rls_smoke 13/13 · mobile-nav 17/17 (eleventh settlement) · prod-CSP 5/5

#### P19 Remediation (2026-11-27, session 38) — the remove_line truth gap, the modal semantics debt, the ContactPicker & the route guard

- ✅ **The gate**: backend **937P/0F/5S** (+23) · vitest **619/619** (+18) · tsc 0 · eslint **0 errors / 0 warnings** (the 5 parity warnings cleared) · live e2e 40/40 · rls_smoke 13/13 · mobile-nav 17/17 (ninth settlement) · prod-CSP 5/5

#### P17 Sprint: Concurrency Truth, the 400-Contract Sweep & the Celery Tenant Context — 2026-11-27 (session 34)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P17.md` (validated against the codebase before execution; every fix TDD — RED first).

- ✅ **Concurrency guards (the Highs)**: double journal-entry reversals refused (typed 400, row lock + re-check), double payment void refused under `select_for_update`, reconcile double-match refused (typed 400) — the three money-mutation races closed
- ✅ **The Celery tenant context (H-3)**: tasks dispatched `on_commit` (never inside the request transaction) and the worker wraps each task body in the RLS tenant context (`app.current_org_id` SET LOCAL) — eager mode stays bit-identical for dev/test
- ✅ **The 400-contract sweep**: typed GST box parsing (None/dict/"garbage" → 400), bulk-allocation UUID field errors, UEN normalize-then-validate on org PATCH (case-dodge duplicates refused), tax-rate range on update, exchange_rate stored at its true 6-dp wire precision
- ✅ **Settings/ops gates**: `/admin/` 404s outside DEBUG (settings-gate tested), the Django 6 `STORAGES` manifest migration (WhiteNoise compressed-manifest storage actually active), `select_related` on the three list services (O(1) FK queries, query-count gated), no negative-membership cache poisoning
- ✅ **Frontend contract batch**: the `--color-success` token (14 previously-dead class usages now compile), the unsaved-changes `beforeunload` guard wired, the org-selector Radix menu contract (aria + Escape + outside-click + arrow keys), the shared `uenSchema` across all three surfaces, redirect-carry on refresh failure, the four dead CSP origins dropped, whole-tree eslint **0 errors**
- ✅ **Schema v1.2.1 (§15c)**: the Django framework tables, SQL-First — the fresh-host pytest gap (transactional teardowns) closed
- ✅ **The gate**: backend **882P/0F/5S** (+22) · vitest **582/582** (+28) · tsc 0 · eslint 0 errors (5 warnings, documented parity) · build:server green · mobile-nav probe 17/17 (no Tailwind v4 bug — re-settled on the remediated tree)

#### P16 Sprint: CSP Nonce, the Proxy Restore & Serializer Contract Fixes — 2026-11-26 (session 32)

- ✅ **The per-request nonce CSP** (`src/proxy.ts` + `src/lib/csp.ts`): production serves `script-src 'nonce-…'`, no `unsafe-inline`; the production-CSP smoke (5/5) and the vitest proxy-orchestration tests pin it
- ✅ **The middleware restore** (Next 16 `middleware`→`proxy` rename): static security headers consolidated in `next.config.ts headers()`, CSP owned by the proxy
- ✅ **Serializer contract fixes** + the mobile-nav live probe (17/17) re-settled; session 33 archived the raw transcript

#### 🎉 P15 Sprint: Tree Repair, P14 Completion & the Runtime-Role Gate — 2026-11-26 (session 30)

Source: `docs/REMEDIATION_PLAN_2026-11-26_P15.md` (validated against the codebase before execution). The interrupted session-29 had committed its P14 work to wrong paths (`2bcb43f0` — the Payment model was destroyed by a serializer overwrite; the backend could not boot). This sprint repaired the tree and completed the P14 remediation end to end:

- ✅ **Tree repair**: the Payment model restored, the stranded C-1/C-2/H-05b/H-3 fixes relocated to their canonical homes, the backend boots
- ✅ **Statutory truth (P14)**: FILED/AMENDED returns immutable (409), the GST period lock (no back-posting into filed periods), credit notes require + cap against the original invoice, the GST-registration guard, the allocation cap + instalment statuses
- ✅ **RLS complete (schema v1.2.0 §17)**: all six unprotected tenant tables gated; `audit.log_change` pins its search_path; the audit trail is append-only
- ✅ **The runtime-role gate (C-1/H-7)**: the full onboarding path runs as the non-superuser `ledgersg_app` role — 13/13 smoke steps green, cross-org reads blocked, no-context reads fail closed
- ✅ **Input + PDPA hardening**: the line-item schema (400s not 500s), the honest ACRA/IRAS UEN+GST validators (both documented M-form lengths), NRIC PayNow masking, Viewer read-only, XXE-hardened XML parsing, tax-code dedupe
- ✅ **Security upgrades (H-8/H-9)**: Django 6.0.10, DRF 3.18.3, lxml 6.1.3, WeasyPrint 70, Next 16.4.6, zod 4.6.7 — **zero known advisories on both production dependency sets**; the Docker path generates a strong per-boot key
- ✅ **Frontend**: single-flight token refresh (the rotation race killed sessions mid-suite); the e2e bootstrap self-creates the F5 return on fresh databases

**Final gate (all executed):** backend **834P/0F/5S** · vitest **532/532** · tsc 0 · coverage green at both ratchets · eslint 9 · build:server green · e2e default 11P+29 gated · **live e2e:full 40P/0F/0S** · **rls_smoke 13/13 as `ledgersg_app`** · mobile-nav **17/17** (the navigation works; no Tailwind v4 bug exists — re-settled live)

#### P13 Sprint: Transactional Truth, Header Consolidation & the Typed Suite — 2026-11-24 (session 27)

Source: the post-P12 audit executed live (`docs/REMEDIATION_PLAN_2026-11-24_P13.md`) — all baselines reproduced (735P/5S, 518 vitest, eslint 45, live e2e 37P/0F with the P12 data-conditional skip now passing), the mobile nav + Tailwind v4 questions re-settled with an @layer-aware matched-rule trace, three parallel deep-audit agents (frontend / backend / docs-drift) + lead hand-verification of every Critical/High.

- ✅ **The sprint's focus re-verified**: the mobile nav works at 375/800/1280 and NO Tailwind v4 bug exists (the @layer-recursing rule trace re-proved only `.inline-flex` + the media-gated `.md:hidden` match; the v4 trap log swept — the nav's space-y children carry no explicit margins, so no double-margin violation)
- ✅ **B-1 (Critical)**: the DRF exception handler's 500 fallback now marks the transaction for ROLLBACK — unhandled exceptions can no longer commit partial financial state (runtime-reproduced pre-fix: a register-halfway user COMMITTED behind the 500; post-fix: rolled back)
- ✅ **B-2 (High)**: the GST per-line rounding quantum fixed to the IRAS-mandated 2dp — `Decimal(1).scaleb(-rounding)` (sub-cent bases like 100.05 × 0.09 now yield 9.00, verified live; was the 3-dp 9.005)
- ✅ **H-1 (High)**: the dual header definitions consolidated — middleware deleted, its unique headers (COOP/CORP/COEP, upgrade-insecure-requests, the full Permissions-Policy) ported into `next.config.ts`, the deprecated X-XSS-Protection dropped; production no longer ships `'unsafe-eval' 'unsafe-inline'` (served-headers verified live; the Next 16 middleware→proxy deprecation warning is gone)
- ✅ **H-2/M-1 (mobile-nav edge states)**: the closed drawer is `invisible` below md (out of the tab order + a11y tree, animation-safe) and the header z-50 keeps the X toggle the real click target while the menu is open — both e2e-pinned with visibility + elementFromPoint assertions plus an axe scan of the open overlay
- ✅ **The backend contract batch**: typed ImmutabilityError (409 not 500), InvoiceNow missing-document 404s, atomic create_reversal, service/DB balance-tolerance alignment (0.0001), health-endpoint error hygiene, the timezone-aware date sweep (17 naive sites), settings copy-on-write completion (SIMPLE_JWT + DATABASES)
- ✅ **W-3/M-4 — the typed suite**: all 36 `no-explicit-any` cleared (35 test casts via the in-file `as unknown as ReturnType<typeof hook>` pattern + the one production `any` given the real `BankAccount` type) — eslint **45 → 9**; vitest gains per-glob coverage thresholds (`src/lib/**` at the measured floor); playwright gains `expect.timeout` + the axe/visibility/hit-target specs
- ✅ **The gate**: backend **750P/0F/5S** (+15 new tests, all RED first), frontend **530/530** (+12), typecheck 0, coverage green (whole-suite 63/51/52/62 + src/lib 73/52/74/71), build:server green, default e2e 11 + 29 gated, live e2e:full **40P/0F/0S** (40 specs), 8 pixel-verified screenshots (72–79, session-27 series)

#### P12 Sprint: Mobile-Nav Truth & A11y Floor — 2026-11-23 (session 25)

Source: the post-P11 audit executed live (`docs/REMEDIATION_PLAN_2026-11-23_P12.md`) — agent-browser at 375×812 / 800×1024 / 1280×800 against the running dev stack, computed-style rule traces on the nav DOM, the repo skills' failure taxonomies (`skills/nextjs16-tailwind4`, `skills/tailwind-patterns`, `skills/astro-7-patterns`).

- ✅ **The mobile navigation menu verified working end-to-end** (the sprint's focus): toggle/overlay/open/close/navigate/auto-close/desktop-sticky all pass live at every viewport; the CSS cascade traced rule-by-rule (only `.inline-flex` + the media-gated `.md:hidden` match — the suspicious `display:flex` reading was correct CSS flex-item blockification, not a Tailwind v4 bug; the v4 setup itself is clean: `@import "tailwindcss"` + `@theme`, no legacy config)
- ✅ **The overlay a11y floor** (A-1): Escape closes the open menu (live-verified: previously it stayed open), body scroll locks while open, focus moves into the sidebar on open and returns to the toggle on close, and Tab cycles within the sidebar while open — 7 vitest (RED: 6 failed for exactly these gaps) + 3 gated e2e specs
- ✅ **The lint-debt truth pass** (A-3): the full-repo register had drifted to 79 findings while parity was only checked on touched files; every mechanical class cleared (30 unused-vars, prefer-const, no-unescaped-entities, the CustomTooltip-in-render anti-pattern, the dead shell mounted gate) — **79 → 45**, remaining are the registered any-debt + mounted-gates + compiler-informationals
- ✅ **`data-scroll-behavior="smooth"`** on `<html>` (A-4): kills the Next.js 16 route-transition warning (verified gone live)
- ✅ **`API_CLI_Usage_Guide.md` re-verified live** (A-8): all 9 documented list envelopes + the journal mount + the login contract re-exercised against the running stack; credit-note reversal + current metrics documented; the session-persistence limitation rewritten to the Playwright storageState truth
- ✅ **The gate**: backend 735/0 (unchanged), frontend 518/518, typecheck clean, coverage green at the ratchet, build:server green, default e2e 11 green + 26 gated, live e2e **36P/1S/0F** (37 specs incl. the 3 new mobile-nav specs), eslint 79→45 with no new findings. Superseded by P13 (see the P13 milestone below): 750/530, e2e 40P/0F, eslint 9

#### 🎉 P11 Sprint: Accounting Truth & Config Honesty — 2026-11-23 (session 23)

Source: the post-P10 audit re-verified in source (`docs/REMEDIATION_PLAN_2026-11-23_P11.md`); every Critical/High hand-verified with line numbers and two runtime reproductions before planning; the live API gate then exercised the full accounting path end to end.

- ✅ **Credit notes post REVERSED GL entries** (C-1 — the Critical): `post_invoice` posted credit notes with invoice-direction entries — a credit note DEBITED the customer's AR instead of crediting it (the books overstated receivables on every credit note since the posting engine shipped). Direction now flips by document type; the F5 computation also nets credit-note boxes and stops counting quotes (H-3). Live-gate proof: invoice AR-debit 2725.00 vs credit note AR-CREDIT 817.50; F5 Box 1 = 3500.00 with 750.00 credit notes netting
- ✅ **Production settings boot** (C-2 — the Critical): production declared `django_redis` (a dependency production never installs) — every cache touch crashed the boot; plus `DEBUG=true, DEBUG_TOOLBAR=false` crashed dev startup (two gates disagreed on the knob). Production uses the builtin Redis backend; `LOG_DIR` is a settings/env knob with the file-handler path derived from it; debug_toolbar has ONE gate (`INSTALLED_APPS` — H-5)
- ✅ **The contacts edit dialog tells the truth** (H-1 + M-3/M-4): the dialog prefilled from the LIST row's serializer — uen/peppol_id/address/gst_reg_number rendered blank and an unconditional save ERASED the stored values with a success toast (Peppol ID loss breaks InvoiceNow). The dialog now prefills from the DETAIL endpoint, `gst_reg_number` is a declared PATCH field (previously silently dropped by DRF), and the search debounces (M-4)
- ✅ **The F5 boxes panel and dashboard GST tell the truth** (H-2/H-4 + M-1/M-7/M-11/L-2): the panel read box keys the backend never sent — every box rendered "—"; the dashboard's GST payable was hardcoded to 0.00 and the revenue chart NaN'd to 0 on "SGD x.xx" strings; six "S$ SGD" double prefixes fell. Box keys, the deadlines envelope, the REVIEWED deadline filter, raw-value chart inputs and single prefixes are all truthful now
- ✅ **Contract truths** (M-2/M-5/M-6): bank-account PATCH without an id is a 404 (was 500); the org-settings PATCH accepts choice fields and 400s garbage (entity_type/base_currency — was 500 on any PATCH because the serializer didn't exist); garbage path UUIDs 404 at the ROUTING layer (uuid converters — was ValueError 500)
- ✅ **The audit trail carries its context** (M-8): the trigger's INSERT never read the middleware's `app.client_ip/user_agent/request_path` — the columns stayed NULL on every row; LOGIN/LOGOUT existed in the CHECK vocabulary but no code ever emitted them. Both fixed
- ✅ **Config honesty** (M-9..M-14 + H-6/H-7 + M-15/M-16 + L-batch): coverage runs in CI (it never had — the "tests pass" step was misleading), dead CI steps removed, devDependencies split out of the production dependency list, `.gitignore` covers `uv.lock`, the Makefile tells the truth, the Docker path boots (pinned installs, gunicorn CMD, compose credentials, no-at-boot migrate), CSP unsafe-* directives are dev-only with `connect-src` from env, root debris (tracked logs, a broken symlink, stale scripts) removed, `date.today()` → `timezone.localdate()`, ledger reversals visible, the dead ValidationError branch removed, UEN TOCTOU hardening
- ✅ **The live gate**: the full accounting loop verified against the running servers — contact PATCH (gst_reg_number persists), invoice DRAFT→APPROVED (journal posted), credit note APPROVED (reversed journal), F5 computed (boxes net credit notes), dashboard GST payable = 315.00 matching F5 Box 8 — plus 7 content-verified screenshots (`docs/screenshots/59-65_*_session23.png`)
- ✅ **The gate**: backend 735/0, frontend 511/511, typecheck clean, coverage green at the ratchet, build:server green, default e2e 11 green + 23 gated, live e2e 33P/1S/0F


#### P10 Sprint: Self-Serve Loop & Compliance Truth — 2026-11-23 (session 20)

Source: the post-P9 audit re-verified in source (`docs/REMEDIATION_PLAN_2026-11-22_P10.md`); the live e2e gate then surfaced five more defects the mocked gates could not see (all fixed with regression tests).

- ✅ **The self-serve loop closes** (H-2 — the Critical): the login page's "Create account" link was a dead `href="#"` while `POST /auth/register/` existed with zero frontend consumers; the registration page ships (12-char password floor mirrored in markup) and routes org-less fresh accounts to the P9 org-creation page. The live gate then found the deeper bug: the auth-provider's mount-time session check treated the anonymous 401 an unauthenticated visitor on /register gets as session expiry and bounced them to /login — the form only ever worked by winning that race; public auth pages are exempt now
- ✅ **The invoice form picks real contacts** (H-1): every submission created a contact (repeat invoicing duplicated UEN-less customers and 409'd on repeat UENs); the Customer card is now a two-mode picker — select-existing (default, no contact row created) or explicit new-customer — with the wire contract e2e-asserted (picking issues zero createContact requests)
- ✅ **The GST F5 tab tells the whole truth** (H-3): the File button POSTed a return that was always DRAFT (compute was never wired) while the review/amend endpoints existed with zero callers; the tab ships the full lifecycle — create periods, compute the boxes, manager-gated review, file, amend, and the next-filing deadline banner from the real endpoint
- ✅ **Contacts are manageable** (M-5): full CRUD existed in the backend with zero UI — a wrong Peppol ID or email (required for InvoiceNow) could never be corrected in-app; the page ships with search, type filters, edit dialog, and deactivate
- ✅ **Bank accounts are correctable** (M-6) and **payment allocations visible** (M-7): per-row Edit (prefilled, immutable account number/currency) + deactivate with confirm; the payments list shows each payment's allocations with a toggle
- ✅ **Fiscal periods can be opened** (M-8), **passwords changeable** (M-9 — the profile card claimed a change endpoint existed; it didn't), **InvoiceNow configurable** (M-10 — the settings PATCH's error referenced a surface that didn't exist)
- ✅ **Contract truths** (M-1..M-4, L-batch): bank-account PATCH stores null/"" PayNow pairs and refuses dangling ones (create already did); `transition_status` VOID without a user fails closed with a clean 400; the chosen organisation survives a reload (set-default-org wired); transmission errors read the real keys; quote back-links, dead Load-more buttons, the allocation query gate, per-row import errors, and payment-filter labels all tell the truth (L-1..L-5)
- ✅ **Build-mode truth** (M-12/M-13): the static-export mode is retired (it cannot support API-driven detail routes — `generateStaticParams` cannot enumerate live IDs); standalone is the only build; the vitest coverage gate sits at the honest measured floor (the old 85% thresholds had never passed)
- ✅ **The live gate's own findings, all fixed with regression tests**: django-ratelimit's blocked requests surfaced as a raw 403 "You do not have permission…" (a PermissionDenied subclass falling through DRF's handler — clients could not tell a rate limit from an authz failure; now the documented 429 contract), the dev login per-user budget blocked the e2e tail, `development.py` mutated the shared settings lists in place (importing it under other settings crashed a 79-test cascade — copy-on-write now), and organisation UEN collisions were unhandled IntegrityError 500s (clean 400s on create and both PATCH paths)
- ✅ **The CI record is corrected honestly** (M-11): the "corrupted trigger" finding was a tool-display artifact — the workflow file was never corrupt; the corrective commit documents it
- ✅ **The gate**: backend 687/0, frontend 505/505, typecheck clean, coverage green at the honest ratchet, build:server green, default e2e 11 green + 20 gated, and the live e2e suite 30/30 green two consecutive runs against the live stack (register → org create → dashboard included)

#### P9 Sprint: Onboarding & Banking Truth — 2026-11-22 (session 18)

Source: the post-P8 audit re-verified in source (`docs/REMEDIATION_PLAN_2026-11-22_P9.md`); three live e2e iterations surfaced contract breaks the mocked unit gates could not see.

- ✅ **Organisation creation ships** (O-1 — the Critical): registration created a user with no organisation and the dashboard's only CTA linked to a route that did not exist — a self-serve user hit a 404 and could not use the product at all. The page ships at the route the CTA already targets (name/UEN/entity type/GST toggle; the backend seeds the chart, fiscal year, roles, and tax codes)
- ✅ **The payment workflow is real end to end** (B-1..B-3b): statement import sends real multipart (the old `JSON.stringify(FormData)` sent `"{}"` — no bank transaction could ever enter the app); reconciliation matches render (the `{results, count}` envelope had no `.length` — "No matching payments found" every time); payment forms pick real contacts through a searchable picker (the Customer field was a raw UUID text input); allocations settle invoices (the backend accepted inline allocations since P5 — no UI ever sent them); the invoice detail's Record Payment deep-links into Banking prefilled
- ✅ **Bank account management + corrections** (B-4..B-6): the Add Account buttons were dead (no form existed); the bank-account dialog ships (zod-validated, bank-type GL picker); payment Void and transaction Unreconcile give the P5/P6 void-with-reversal engine its first UI
- ✅ **The dashboard tells the truth** (D-2..D-4): the GST F5 chart's invented Box 1/2 bars and default output/input figures are gone (only the real Net GST renders); the static "+8.2%/-2.4%/+12.5%/On track" trend claims are removed (not backfilled with guesses); the dead `href="#"` CTAs route to the real reports page
- ✅ **The invoices list shows invoices** (C-2): the page now filters `type=SALES_INVOICE` — quotes and bills no longer render as invoices with fabricated Amount Due states; non-invoice types are labelled if they ever leak through
- ✅ **Seeded accounts are filterable** (C-4 + follow-ups): the org seed now backfills the `account_type` varchar (the column the API filter reads was NULL on every seeded account — the invoice form's account dropdown was empty on fresh orgs), and the bank accounts (children of the 1000 header) are reachable via the `is_bank` filter (the top-level-only list default hid them)
- ✅ **The quote-conversion envelope is pinned and read** (C-1): the endpoint nests the invoice under `invoice` but the hook read it flat — every conversion toasted "Invoice undefined" and routed to `/invoices/undefined`; `status_history` synthesizes from the model's timestamps (C-5); the CONVERTED badge gates on the persisted link, not the status (C-6)
- ✅ **Hardening riders** (B-7/S-1/S-4): the suggest-matches `?tolerance=` NameError 500 and the documents-list garbage-date 500 are 400s; InvoiceNow transmits invoices only (an APPROVED quote could be delivered as a UBL Invoice into a recipient's AP pipeline by any member — type gate + `CanCreateInvoices`); the aged report honours its as-at date (D-1); the stale root `requirements.txt` (a sandbox pip-freeze contradicting the backend pins) is retired
- ✅ **Session + Peppol posture** (S-2/S-3): a transport fault no longer bounces a logged-in user to /login (only 401/403 clear the session); XSD validation fails CLOSED when the schema cannot load (it previously validated everything)
- ✅ **The live workflow e2e spec ships** (the gate): bank account dialog → Record Payment deep link + contact picker + allocation → multipart import → rendered 100% match → reconcile → invoice Paid — 26/26 e2e green against the live stack

#### P8 Sprint: Reporting Truth & Quote Lifecycle — 2026-11-22 (session 16)

Source: the post-P7 audit re-verified in source (`docs/REMEDIATION_PLAN_2026-11-22_P8.md`).

- ✅ **GST registration is manager-gated again** (G-1): the P7/F-10 `get_permissions()` refactor was applied to a view whose mutating verbs are POST/DELETE — any member could register/deregister the org for GST
- ✅ **The void contract is aligned end to end** (G-3/G-5/G-8): `void_document` accepts exactly the statuses `STATUS_TRANSITIONS` advertises (an OVERDUE invoice could be voided through NO endpoint); PAID is refused with credit-note guidance; payment allocations must be released before a void; the generic `/status/` endpoint requires a reason like the dedicated `/void/`; the Void and InvoiceNow buttons gate on the real backend contract
- ✅ **Send-email delivers cc/bcc** (G-6): both were validated since P7 but silently dropped; the phantom `message` field is gone from the contract; PDF download errors surface the backend envelope (G-7)
- ✅ **Financial reports are real** (R-2/R-3): the trial-balance stub `{data:{}}` delegates to the journal service; the balance sheet folds retained earnings and ties out; P&L and BS expose per-account lines; custom accounts carry their `account_type_ref` so API-created revenue is visible in the statements (R-4)
- ✅ **Aged receivables & payables endpoint** (R-5): per-contact rows bucketed current/1-30/31-60/61-90/90+, semantics mirroring the dashboard
- ✅ **The reports page is real** (R-7/R-8): tabbed statements (TB/P&L/BS/GST F5/aged) with compute + file actions; the two dormant hooks pointing at 404 endpoints are deleted
- ✅ **Quotes are real** (Q-1..Q-4): conversion persists `related_document` (the link was silently discarded); prefixes match the seeded sequences (QT-/BILL-); the quotes list/new/detail pages ship with the convert flow; quotations get their own PDF template (no more TAX INVOICE labelling on quotes)
- ✅ **Fiscal-year close requires closed periods** (S-1); the dead core-dashboard duplicate is retired (S-3); settings edits survive background refetches and org renames propagate to the sidebar without a reload (S-2)
- ✅ Query-param hardening completed (G-2): the P7 sweep's misses (banking UUID filters, ledger dates, negative limits) are 400s


#### 🎉 P7 Sprint: API Truth & Permission Hardening — 2026-11-22 (session 14)

Source: the post-P6 audit re-verified in source (`docs/REMEDIATION_PLAN_2026-11-22_P7.md`).

- ✅ **The Void button works** (F-1): the detail page opened a REQUIRED-reason dialog (Shadcn/Radix) — the pre-P7 page sent `reason: ""` and every void from the UI 400'd; void also invalidates the ledger cache now
- ✅ **Status-transition authorization** (F-2): the `/status/` endpoint compared against the non-existent `"VOIDED"` literal, so the `CanVoidInvoices` check never fired — any member could void any document; the status is now a ChoiceField, every transition is permission-gated, and PAID/PARTIALLY_PAID are reserved to the allocation service
- ✅ **The custom exception handler is actually active** (F-19): `REST_FRAMEWORK` used the wrong DRF key (`DEFAULT_EXCEPTION_HANDLER` — DRF's key is `EXCEPTION_HANDLER`), so every in-view `LedgerSGException` surfaced as an unhandled 500 instead of its mapped status code; fixed + posture-gated
- ✅ **Fiscal endpoints routed** (F-4): `fiscal-periods/` and the two close endpoints lived only in the shadowed `apps/core/urls.py` module — the frontend's calls 404'd; routes moved into the active package, close views manager-gated + timezone-aware
- ✅ **Org create no longer crashes on its own advertised field** (F-3): the create serializer's phantom `address` (no such model field) produced a TypeError 500; the PATCH twin was fixed in P6/F-10
- ✅ **Send-invoice recipients** (F-6): the frontend sent `to` as a string; the email task requires a list and crashed silently while the UI toasted success — normalized + email-validated on both sides
- ✅ **Real error messages** (F-7): the api-client now reads the backend error envelope (`{error:{message}}`) and DRF field errors — business-rule messages finally reach the user (this is what hid the void defect)
- ✅ **Outstanding payables include PARTIALLY_PAID bills** (F-9): the status filter made partially-paid bills vanish from payables entirely
- ✅ **Settings PATCHes typed + manager-gated** (F-10): invalid values were 500s (raw setattr onto models) and any member could flip InvoiceNow/base currency
- ✅ **Malformed query params are 400s** (F-11): shared parse helpers replace the bare `strptime`/`UUID`/`int` calls at the audited sites (banking tolerance probe included)
- ✅ **Truthful no-org states** (F-12) + org-derived GST flag (F-14) + shell fixes (F-17); **dead code removed** (F-13): the mock-era edit route (created duplicate contacts if reached by URL), `useUpdateInvoice`, the legacy `lib/server/api-client.ts` — while `useInvoicePDF` + InvoiceNow send/status are wired as real actions on the detail page
- ✅ **Permission classes** (F-15): dashboard metrics/alerts require `can_view_reports`; the org-scoped GST views carry `IsOrgMember`
- ✅ **Bank-account GL-account truth fails closed at every seam** (F-5): the service raised a clean ValidationError instead of the database's raw IntegrityError

#### 🎉 P6 Sprint: C-5 Completion & Payment Posting Integrity — 2026-11-22 (session 12)

Source: the post-P5 audit re-verified in source (`docs/REMEDIATION_PLAN_2026-11-22_P6.md`).

- ✅ **PARTIALLY_PAID is no longer a dead end** (F-4): `allocate()` accepts second allocations — P5/H-1 persisted the status but the guard was never widened
- ✅ **Exact payment control accounts** (F-5/F-6): the payment journal entry resolves AR/AP through the P5/H-4 fail-closed resolver (1200/2100) instead of a broad `Q(account_type=…).first()` that could post AR to 1010 Cash on Hand; `create_contact` assigns default AR/AP control accounts so the normal path never depends on the fallback
- ✅ **unallocate() recomputes** (F-7): `amount_paid`/status/`amount_due` stay truthful after an allocation is removed (P5/H-1 covered allocate/void only)
- ✅ **Organisation address is updatable** (F-10): both update allowlists forwarded a phantom `address` key the model does not have while filtering out the real fields (`address_line_1/2`, `city`, `postal_code`, `country`)
- ✅ **Invoice detail truth** (F-11): the detail serializer exposes `amount_paid`/`amount_due`; the detail page is real end-to-end (status, lines, totals, payment state, approve/void/send mutations, `await params`)
- ✅ **Real ledger page** (C-5): new flat line-level `journal-entries/ledger/` endpoint + `useLedger` + props-driven table — one row per journal line
- ✅ **Real settings page** (C-5): controlled inputs over the real organisation, GST register/deregister wiring (seeds the GST control accounts)
- ✅ **e2e-friendly rate budgets as settings** (E-1): `REFRESH_RATELIMIT_IP` knob (production 20/min unchanged), development raises refresh + DRF budgets; the testing-settings REST_FRAMEWORK override made copy-on-write (it corrupted the shared base dict)
- ✅ **C-5 closed**: every dashboard page now renders real backend data (mock fixtures deleted)

#### 🎉 P5 Sprint: Truth Restoration — Repo Hygiene, Real InvoiceNow, Accounting Integrity & Real Dashboard Data — 2026-11-21 (session 11)

Source: the independent audit (`docs/ledgersg-audit-report.md`, every Critical/High finding re-verified in source before planning).

- ✅ **Repo hygiene** (C-1/C-3/H-9): `.env`/`.env.local` (re-added by a P4 `git add -A`), 211 `.pyc`, 54 `dist/` and 10 `.bak` files untracked; `.gitignore` completed; CI's embedded DB password replaced by a per-run generated credential; `testing.py` reads `DB_*` from env
- ✅ **Real InvoiceNow** (C-2 + a newly-found wiring bug): `send-invoicenow` creates a real `PeppolTransmissionLog` and queues the transmission task; `invoicenow-status` reports the real log rows; the task/service seam passed a LOG id where an INVOICE id was expected — the auto-transmit path could never succeed; `check_transmission_status_task` wired to the AP adapter; cleanup is retention-safe (never deletes DELIVERED/REJECTED — IRAS 5-year evidence)
- ✅ **Accounting truth** (H-1/H-2): `allocate()` persists `document.amount_paid` (outstanding AR/AP were permanently overstated); payment `void()` posts a reversing journal entry and releases allocations
- ✅ **Control accounts, fail-closed** (H-4): AR=1200, AP=2100, GST input=1600, GST output=2600 — the old broad `.first()` resolvers posted output tax to 2200 Accrued Expenses; a GST-bearing line without control accounts now raises instead of guessing
- ✅ **Money & line integrity** (H-5/H-6): line amounts reconcile to the cent with the GST base; duplicate journal lines get distinct line numbers
- ✅ **Dashboard truth** (H-3/H-10): mutations invalidate the 5-minute dashboard cache (approve/void, payments, GST filing); the alerts view computes real overdue/unreconciled/unpaid-bill counts instead of placeholder zeros
- ✅ **Org service** (M-5/M-6/M-7): GST registration seeds the control accounts (the old guard was dead code); `update_organisation` is allow-listed at the service boundary; dead `_create_document_sequences` removed
- ✅ **Real invoices list page** (C-5 part 1): mock data deleted, `useInvoices` wired with truthful loading/error/empty states; the hook retyped to the real backend row shape

#### 🎉 P4 Sprint: Cross-Reload Session Persistence & Suite Depth — 2026-11-21 (session 9)

- ✅ **Sessions survive page reloads, new tabs and browser restarts** (E-1, a three-link defect chain): the backend now sets the refresh token as an **HttpOnly cookie** (login/register set it, refresh rotates it, logout/change-password expire it — zero frontend transport changes, backward-compatible body flow for API clients), and the api-client refreshes on a cold-401 (no in-memory access token) — the documented 7-day session design finally holds
- ✅ **Evidence-gated refresh** (E-1 refinement, root-caused from the e2e run): refreshing on every 401 turned bad login credentials into a pointless refresh POST that flooded the refresh rate limit and swallowed the login form's error behind a hard redirect — a non-secret, JS-readable `session_hint` marker cookie now gates the refresh attempt; anonymous 401s propagate untouched; dead evidence is expired server-side on failed cookie-refresh
- ✅ **Logout affordance in the shell** — the persisted session got a UI kill switch (logout blacklists + expires both cookies server-side)
- ✅ **Login rates as settings knobs** (`LOGIN_RATELIMIT_IP/USER`) — production defaults unchanged (10/min IP, 30/min user); the development budget covers the 16-test e2e run
- ✅ **Session-persistence e2e spec** (E-5): reload survival, post-reload client navigation, and logout-kills-the-session against the live backend (16 e2e total: 9 always-green + 7 `E2E_API_URL`-gated)
- ✅ **Root `.env.example`** index + docs truth pass (E-2/E-3/E-4)

#### P3 Sprint: Monetary Capacity, Truthful Invoice Form & Suite Depth — 2026-11-21 (session 7)

- ✅ **All 47 monetary columns widened to NUMERIC(19,4) — schema v1.1.0** (deferred H-03): `NUMERIC(10,4)` capped every value at S$999,999.9999, **below the S$1M GST registration threshold** — a GST-registered org's F5 Box 13 revenue or any ≥ S$1M line/document/journal amount raised `numeric field overflow` (verified live). §16 of the schema ships the idempotent in-place migration (incl. the `amount_due` generated-column drop → widen → re-add sequence); the schema-conformance gate now asserts numeric precision per model field, and `add_line` applies `discount_pct` server-side
- ✅ **The New Invoice form actually creates documents** (D-1): the submit path was a TODO stub (`console.log` + mock UUID) with `useCreateInvoice` as dead code; now wired through the real contracts (per-line posting account select, contact → document adapter, server-authoritative recalculation, error banner)
- ✅ **PDF downloads authorized through the api-client** (D-2): the old `localStorage.getItem("accessToken")` read violated the zero-JWT-exposure mandate and sent `Bearer null` on every download; `api.blob()` shares the single fetch+refresh auth path
- ✅ **Server-effective tax codes in the invoice form** (D-3): the dropdown and the preview now use the rows in force on the document's date (`?effective_on=` wiring) instead of the hardcoded 9% map — backdated documents preview at the correct rate
- ✅ **Both test suites extended** (D-5): new auth + invoice-form e2e specs (13 total, backend-gated via `E2E_API_URL` / `npm run test:e2e:full`, green without a backend by default) and 25 new vitest tests (hooks, engine, adapter, form submit)
- ✅ **Fresh-host deployment guide** (`docs/DEPLOYMENT.md`) and complete backend `.env.example` (`ALLOWED_HOSTS`, D-4)

#### P2 Sprint: Test Gates & Rate-Effectiveness Truth — 2026-11-21 (session 5)

- ✅ **GST rate history resolved by effective date, fail-closed** (deferred H-04): `get_tax_code_by_code()` picked arbitrary history rows (verified returning the 2007 7% rate for SR instead of the current 9%); now resolves the row in force on the document date (org rows shadow system rows), `gst/calculate/` 404s on unknown codes instead of silently using 9%, and `add_line` rejects tax codes not in force on the document's own date
- ✅ **Custom tax-code creation un-broken** (B-7): `POST /gst/tax-codes/` always 500'd on a phantom `box_mapping` kwarg; now returns 201 and persists the declared `f5_*` box fields
- ✅ **Both frontend test suites green by default** (B-1): playwright runs chromium out of the box (`PLAYWRIGHT_PROJECTS=all` opts into the 5-browser matrix); the login-page axe scan is deterministic and passes (main landmark + h1 + contrast fixed, B-2)
- ✅ **Typecheck gate green** (B-5): `npm run typecheck` added; 25 pre-existing test-file type errors repaired (jest-style typings → vitest, incomplete fixtures completed)
- ✅ **Truthful `apps/web/.env.example`** (B-4): only variables the code actually reads, plus a clearly-marked reserved section

#### P1 Sprint: Green Suite & Contract Truth — 2026-11-21 (session 3)

- ✅ **Backend test suite fully green for the first time: 499 passed / 0 failed / 5 skipped** (was 26F/465P)
- ✅ Fixed the 26-failure `test_api_endpoints.py` fixture debt: `accepted_at` on the org fixture (the tenant middleware requires accepted memberships) + valid `entity_type`/`gst_reg_date` payloads
- ✅ Fixed three real endpoint bugs the fixture debt was masking: `DocumentSummaryView` (phantom `DOCUMENT_TYPE_CHOICES`, invalid `PAID_PARTIAL` enum, phantom `total` field), CoA trial balance (phantom `coa.account_balance` view → aggregates `journal.line`), `ValidStatusTransitionsView` (missing `org_id` kwarg)
- ✅ Packaging: `django-celery-beat==2.9.0` + `django-ratelimit` declared in `pyproject.toml` — the documented install path now works end-to-end in a clean venv
- ✅ `.env.example` templates for both apps; `.env` files untracked and gitignored
- ✅ Schema header aligned to v1.0.2

### Latest Milestones

#### 🎉 E2E Testing Initiative Complete — 2026-03-14

- ✅ **15-Phase E2E Test Suite Completed** using Hybrid API + UI Approach
- ✅ **25+ Screenshots Captured** documenting entire "Lakshmi's Kitchen" workflow
- ✅ **Critical API Contract Bug Fixed** — Banking page now fully functional
- ✅ **Session Persistence Issue Documented** with comprehensive workaround guide
- ✅ **E2E Testing Experience Report Created** (898 lines) — Complete lessons learned & best practices
- ✅ **Test Script Automation** — the Playwright e2e suite (`npm run test:e2e:full`) for reproducible testing (the pre-P10 hybrid script was removed in P11's root-debris cleanup)
- ✅ **Tool Comparison Analysis** — agent-browser vs Playwright recommendations

#### 🎉 Comprehensive SMB Lifecycle Validation — 2026-03-10

- ✅ Full 12-Month Corporate Cycle Verified (Lakshmi's Kitchen Pte Ltd)
- ✅ Sole Proprietorship Smoke Test Verified (ABC Trading)
- ✅ Q1 Operational Cycle Verified (Meridian Consulting)
- ✅ Zero-Conflict Remediation: Fixed "ghost column" issues in Peppol models and `is_voided` logic errors in the Journal engine without regressions
- ✅ Fixed pytest configuration error (pytest_plugins in non-root conftest) — 116 tests now collected
- ✅ **780 Total Tests Passing** (321 frontend + 385 backend + 74 domain-specific), 459 tests collected

#### 🎉 InvoiceNow/Peppol Integration (Phases 1-4) — 2026-03-09

- ✅ **122+ TDD Tests Passing** (Phase 1: 21, Phase 2: 85, Phase 3: 23, Phase 4: 14)
- ✅ PINT-SG Compliant XML (95%+ compliance, 8 critical issues fixed)
- ✅ Access Point Integration (Storecove adapter with retry logic)
- ✅ Auto-Transmit on Approval (Celery async tasks with exponential backoff)

#### 🎉 SEC-003: Content Security Policy — 2026-03-07

- ✅ 15 TDD Tests Passing (RED → GREEN → REFACTOR)
- ✅ Backend CSP Implemented (django-csp v4.0, report-only mode)
- ✅ CSP Report Endpoint (`/api/v1/security/csp-report/`)
- ✅ Security Score: 100% (All HIGH/MEDIUM findings closed)

#### 🎉 CORS Authentication Fix — 2026-03-07

- ✅ Dashboard Loading Resolved (CORS preflight now returns 200)
- ✅ CORSJWTAuthentication Class (Skips OPTIONS requests)
- ✅ Full JWT Auth Preserved (All non-OPTIONS methods secured)

---

## 🧪 Test Suites & Execution

LedgerSG employs comprehensive testing across multiple layers with **3,147 tests passing** (2134 backend + 932 frontend unit + 81 e2e: 15 always + 66 backend-gated) — the corpus-truth gate (`tests/security/test_no_status_corpus_drift_p84.py` + `scripts/status_manifest.json`) pins this line to the measured suite.

### Test Suite Breakdown

| Suite | Count | Framework | Coverage | Status |
|-------|-------|-----------|----------|--------|
| **Backend Suite** | 2134 passing, 0 skipped (the ZERO-SKIP suite — every collected test executes; +22 the P130 hard-erase payments pre-check + the tax-point typed warning + the proxy fail-closed batch [audit 1's F-04 + F-01, audit 2's M-04: the unallocated-deposit 500 → the typed 409 with the payment count/dates/floor; the filed-period crossing's response warnings + the audit row + the web warning toast; the TRUSTED_PROXIES per-request trust gate + the production boot check]) | pytest-django | Core, domain, integration, invariants, security | ✅ 100% pass |
| **Frontend Unit Tests** | 932 passing (113 files) | Vitest + RTL | Components, hooks, pages, providers | ✅ 100% pass |
| **Frontend Typecheck** | 0 errors | tsc --noEmit | All src + e2e + configs | ✅ Green |
| **Frontend Coverage Gate** | thresholds at the measured floor | vitest --coverage | The honest ratchet (P10/M-13: the old 85% thresholds had never passed) | ✅ Green |
| **E2E Specs** | 81 specs (15 always + 66 backend-gated) | Playwright | Auth, navigation, register self-serve loop, contacts, invoice picker, banking workflow, ledger, quotes, reports, session, settings, invoices, mobile-nav (overlay + a11y + the CI contract), P11 accounting truth (F5 boxes, contacts round-trip, dashboard GST), the credit-notes journey, the converted-link journey (+ the URL-prefill guard block with the self-sufficient bank account), the credit-note creation journey, the copy-lines pre-fill block, the P101 account-security journeys (the reset round-trip, the verify-email confirm, the lockout alert), the P102 PDPA journeys (the consent + clearance round-trip, the subject-access export + the calm stranger, the retention-floor erasure, the Viewer masking flag), the P107 breach-clock journeys (the notifiable clock round-trip, the not-notifiable boundary, the settings chip walk), the P108 F5 statutory-notes journeys (the quiet-month flags round-trip + the review gate, the reports-page chip walk), the P109 F5 apportionment journeys (the quiet-month standard-method round-trip + the stored-workings assertions + the reports-page card walk) | ✅ 81/81 live-green (re-proven on the first run of a fresh DB — the P25 substrate top-up + the P26 self-sufficient fodder spec + the P49 fresh-host substrate truth: the wiped-and-rebootstrapped database through the exact §2→§11 path) |

### Backend Test Execution

⚠️ **IMPORTANT:** Standard Django test runners fail on unmanaged models. Manual database initialization is required.

**Prerequisites:** PostgreSQL on `:5432` with `database_schema.sql` loaded into `test_ledgersg_dev`, **and Redis on `:6379`** (the membership cache and audit context in the middleware use the configured cache; without Redis the suite fails with `tenant_context_error` 500s).

**The container alternative (P104):** no local PostgreSQL/Redis/venv needed — the contained backend stack serves the suite itself (the orchestrator is at v2.8.0 — P128 repaired its six truncated colour codes, so its log output renders cleanly on every daemon host; P130 re-reviewed the four deployment files against the P93-P129 posture — intact, byte-verified, all 58 docker-named static gates green, no new defect):

```bash
cd apps/backend && ./backend_api_service_docker.sh up     # db + redis + api + celery + beat (both dev databases)
# the cloud pair (P106): LEDGERSG_DOCKER_API_BIND=0.0.0.0 publishes :8000 off-host
# (TLS-front it per DEPLOYMENT.md §12.2); LEDGERSG_API_URL=http://<host>:8000
# drives seed/smoke/health remotely — an off-host agent operates the stack.
./backend_api_service_docker.sh test                      # the whole 1860-test gate, contained (a throw-away api container)
./backend_api_service_docker.sh shell                     # a bash inside the running api container (TTY-agnostic — P110)
./backend_api_service_docker.sh query 'SELECT 1'          # the zero-ceremony psql probe, no TTY needed (P110)
./backend_api_service_docker.sh update                    # the one-command upgrade (ff-only pull + rebuild + drift report — P110)
```

The `test` subcommand runs pytest inside a throw-away api container (`docker compose run --rm` auto-starts db + redis; the dev dependency group installs in the throw-away layer; `DB_NAME=test_ledgersg_dev` per the P62 doctrine — the compose anchor's dev database is never the pytest target). See `docs/DEPLOYMENT.md` §10 for the full contained-stack guide.

```bash
# 1. Create the venv and install dependencies (from the repo root)
cd apps/backend
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"   # or: uv sync --all-extras

# 2. Manually initialize the test database (ONE-TIME)
export PGPASSWORD=ledgersg_secret_to_change
dropdb -h localhost -U ledgersg test_ledgersg_dev || true
createdb -h localhost -U ledgersg test_ledgersg_dev
psql -h localhost -U ledgersg -d test_ledgersg_dev -f database_schema.sql

# 3. Run tests with reuse flags (ALWAYS these two)
pytest --reuse-db --no-migrations -v

# Expected output (post-2026-12-08 P130): 2134 passed, 0 failed, 0 skipped — the ZERO-SKIP suite
# (1748 + the P107 breach-clock + audit-export + hygiene batch: 23 + 8 + 1 + the 2 updated
#  seed-set pins + the 2 calendar-count regression pins + the P108 F5 statutory-truth
#  batch: 28 new + the 2 in-step REVIEWED transitions; bump scripts/status_manifest.json WITH any suite change)
```

**Note:** The backend suite has been fully green since the 2026-11-21 P1 sprint (`docs/REMEDIATION_2026-11-21_P1_REPORT.md`): the historical 26 `tests/test_api_endpoints.py` fixture-isolation failures were fixed (org fixture `accepted_at`, valid `entity_type`/`gst_reg_date` payloads), and three real endpoint bugs they masked were remediated (document summary, CoA trial balance, status transitions). The P2 sprint (`docs/REMEDIATION_2026-11-21_P2_REPORT.md`) added rate-effectiveness regression tests and the custom tax-code create fix. The P3 sprint (`docs/REMEDIATION_2026-11-21_P3_REPORT.md`) widened all monetary columns to NUMERIC(19,4) (schema v1.1.0, §16 in-place migration) and made `add_line` apply `discount_pct` server-side. The P4 sprint (`docs/REMEDIATION_2026-11-21_P4_REPORT.md`) shipped the HttpOnly refresh-cookie session flow with the `session_hint` evidence gate (14 cookie-contract tests). Invariant gates live in `tests/invariants/` (atomic rollback, void reversal net-zero, F5 tie-out, schema–model conformance **incl. numeric precision**, balance queries, **monetary capacity**) and security gates in `tests/security/` (RLS transaction isolation, token lifecycle, settings gates).

### Frontend Test Execution

```bash
cd apps/web
npm test                    # Vitest unit suite (795 tests, 97 files — vitest 4.1.12;
                            #  post-P73: +9 the two new web standing gates)
npm run typecheck           # tsc --noEmit (0 errors)
npm run test:coverage       # With coverage report (the CI ratchet gate)
npm run test:e2e            # Playwright e2e — 15 tests green without a backend
                            # (38 backend-gated specs skip with reasons)
                            # first run: npx playwright install chromium
npm run test:e2e:full       # all 53 tests — needs the backend on :8000 + Redis
                            # (export the E2E_DEMO_* trio first — see §9 of
                            # docs/DEPLOYMENT.md)
PLAYWRIGHT_PROJECTS=all npm run test:e2e   # full browser matrix (needs `npx playwright install`)
```

### E2E Workflow Validation

Three comprehensive SMB workflows validated end-to-end:

| Workflow | Business Type | Duration | Key Validation | Method |
|----------|---------------|----------|----------------|--------|
| **Lakshmi's Kitchen** | Pte Ltd, Non-GST | 12 months | Multi-director equity, full FY | API + UI Hybrid |
| **ABC Trading** | Sole Proprietorship, Non-GST | 1 month | Core sales-to-payment cycle | API + UI Hybrid |
| **Meridian Consulting** | Pte Ltd, Non-GST | Q1 2026 | Operational cycle with journal posting | API + UI Hybrid |

**All workflows verified:** Net profit calculations, bank reconciliation, GST threshold monitoring, and Peppol transmission logging.

#### E2E Testing Methodology

**Evolution of Approach:**
1. **Phase 1**: Pure agent-browser CLI testing (Phases 1-6) — Blocked by session persistence
2. **Phase 2**: Pure Playwright automation — Same session issue
3. **Phase 3**: **Hybrid API + UI approach** (Phases 7-15) ✅ **Successful**

**Key Insight:** HttpOnly cookies break automation tool session persistence. Solution: API for data operations, UI for visual verification only.

**Artifacts Created:**
- `npm run test:e2e:full` — reproducible full E2E against the live stack (the pre-P10 hybrid script was removed in P11)
- `E2E_TESTING_EXPERIENCE_REPORT.md` — 898-line comprehensive guide
- 25+ screenshots documenting entire workflow

---

## 🏗 System Architecture

### High-Level Application Flow

```mermaid
flowchart TB
    subgraph Client["🖥️ Client Layer (Next.js 16)"]
        Browser["Browser"]
        NextServer["Next.js Server Components"]
        Zustand["Zustand (UI State)"]
        TanStack["TanStack Query (Server State)"]
    end

    subgraph Security["🔒 Security Perimeter"]
        CSP["CSP Headers"]
        RL["Rate Limiting"]
        JWT["JWT Auth"]
        CORS["CORS Handling"]
    end

    subgraph Backend["⚙️ Backend Layer (Django 6)"]
        DRF["DRF Views"]
        Services["Service Layer"]
        Middleware["TenantContextMiddleware (RLS)"]
        Celery["Celery Workers"]
    end

    subgraph Data["🗄️ Data Layer (PostgreSQL 16)"]
        Schemas["7 Domain Schemas"]
        RLS["Row-Level Security"]
        Redis["Redis Cache"]
    end

    Browser -->|HTTPS + JWT| NextServer
    NextServer -->|API Calls| DRF
    DRF -->|Auth| JWT
    JWT -->|Validate| Middleware
    Middleware -->|SET LOCAL| RLS
    DRF -->|Business Logic| Services
    Services -->|SQL| Schemas
    Services -->|Async Tasks| Celery
    Services -->|Cache| Redis
    Schemas -->|Enforce| RLS
    Celery -->|Write| Schemas

    style Client fill:#1a1a1a,stroke:#00E585,stroke-width:2px,color:#fff
    style Backend fill:#1a1a1a,stroke:#3b82f6,stroke-width:2px,color:#fff
    style Data  fill:#1a1a1a,stroke:#f59e0b,stroke-width:2px,color:#fff
```

### User Authentication Flow

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Browser as 🌐 Browser
    participant FE as Next.js Frontend
    participant Auth as AuthProvider
    participant API as Django API
    participant DB as PostgreSQL

    User->>Browser: Access /dashboard
    Browser->>FE: Request Page
    FE->>Auth: checkSession()
    Auth->>API: GET /api/v1/auth/me/
    API-->>Auth: 401 Unauthorized
    Auth-->>FE: Redirect to /login
    
    User->>Browser: Login with credentials
    Browser->>API: POST /api/v1/auth/login/
    API->>DB: Validate user
    DB-->>API: User valid
    API-->>Browser: Access + Refresh Tokens
    Browser->>FE: Store tokens
    FE->>API: Retry /api/v1/auth/me/
    API->>DB: Set RLS context
    DB-->>API: User data
    API-->>FE: User + Organisations
    FE-->>Browser: Render Dashboard
```

### Module Interaction Diagram

```mermaid
flowchart LR
    subgraph Core["📦 Core Module"]
        Auth["🔐 Authentication"]
        Org["🏢 Organisation"]
        User["👤 User Mgmt"]
    end

    subgraph Accounting["📊 Accounting Modules"]
        CoA["📋 Chart of Accounts"]
        Journal["📓 Journal Entries"]
        GST["💰 GST/Tax"]
    end

    subgraph Business["💼 Business Modules"]
        Invoice["🧾 Invoicing"]
        Banking["🏦 Banking"]
        Peppol["📡 Peppol"]
    end

    subgraph Reporting["📈 Reporting"]
        Dashboard["📊 Dashboard"]
        Financial["💵 Financial Reports"]
        Audit["🔍 Audit Log"]
    end

    Auth -->|JWT Claims| Org
    Org -->|RLS Context| CoA
    Org -->|RLS Context| Journal
    Org -->|RLS Context| Invoice
    Org -->|RLS Context| Banking
    Org -->|RLS Context| GST
    
    CoA  <-->|Account IDs| Journal
    Journal  <-->|Post Entries| Invoice
    Journal  <-->|Post Entries| Banking
    Invoice  <-->|Payments| Banking
    Banking -->|Transmission| Peppol
    
    Journal -->|Metrics| Dashboard
    Banking -->|Balances| Dashboard
    Invoice -->|Summary| Dashboard
    GST -->|Returns| Dashboard
    
    Invoice -->|Audit| Audit
    Banking -->|Audit| Audit
    Journal -->|Audit| Audit
    
    CoA -->|Trial Balance| Financial
    Journal -->|P&L/Balance Sheet| Financial
```

---

## 📁 Project Structure

```
Ledger-SG/
├── 📂 apps/
│   ├── 📂 backend/                    # Django 6.0.10 Application
│   │   ├── 📂 apps/                  # Domain Modules
│   │   │   ├── 📂 banking/             # Bank Accounts, Payments, Recon
│   │   │   │   ├── services.py       # Banking service layer
│   │   │   │   ├── views.py          # Banking API endpoints
│   │   │   │   └── urls.py           # Banking URL patterns
│   │   │   ├── 📂 coa/               # Chart of Accounts
│   │   │   ├── 📂 core/              # Auth, Organisations, Users
│   │   │   │    ├── services/
│   │   │   │   │   └── auth_service.py    # Authentication logic
│   │   │   │   ├── authentication.py   # CORSJWTAuthentication class
│   │   │   │   └── models/ 
│   │   │   │       ├── organisation.py # Organisation model
│   │   │   │       └── user.py       # User model
│   │   │   ├── 📂 gst/               # GST management, tax codes, F5 returns
│   │   │   ├── 📂 invoicing/          # Invoices, Credit Notes, Contacts
│   │   │   ├── 📂 journal/           # General Ledger (Double Entry)
│   │   │   ├── 📂 peppol/            # InvoiceNow Integration
│   │   │   └── 📂 reporting/         # Dashboard & Financial Reports
│   │   ├── 📂 common/                # Shared Utilities (Money, Base Models)
│   │   │   ├── middleware/
│   │   │   │   └── tenant_context.py # ⭐ RLS middleware (CRITICAL)
│   │   │   └── decimal_utils.py      # ⭐ money() function
│   │   ├── 📂 config/                # Django Configuration
│   │   │   ├── settings/
│   │   │   │   └── base.py           # Main settings with CSP config
│   │   │   └── urls.py               # Root URL configuration
│   │   ├── 📂 tests/                 # Test Suites
│   │   │   ├── middleware/           # RLS middleware tests
│   │   │   └── integration/          # Integration tests
│   │   ├── database_schema.sql       # ⭐ SOURCE OF TRUTH
│   │   └── manage.py                 # Django Management
│   │
│   └── 📂 web/                       # Next.js 16.4.6 Application
│       ├── 📂 src/
│       │   ├── 📂 app/                # App Router (Pages & Layouts)
│       │   │   ├── (auth)/           # Authentication routes
│       │   │   ├── (dashboard)/      # Protected dashboard routes
│       │   │   │   ├── banking/      # Banking UI page
│       │   │   │   ├── invoices/     # Invoices management
│       │   │   │   └── settings/     # Organisation settings
│       │   │   └── api/              # Next.js API routes
│       │   ├── 📂 components/        # React components
│       │   │   ├── banking/          # Banking UI components
│       │   │   └── ui/               # Shadcn/Radix UI components
│       │   ├── 📂 hooks/             # Custom React hooks
│       │   │   └── use-banking.ts    # Banking data hooks
│       │   ├── 📂 lib/
│       │   │    └── api-client.ts     # Typed API client
│       │   └── 📂 providers/         # Context providers (Auth, Theme)
│       │   ├── proxy.ts               # Per-request nonce CSP (Next 16 proxy, ex-middleware; P16)
│       └── next.config.ts            # Next.js Configuration (static security headers)
│
│       📌 The tree above is abridged — the authoritative layout lives in
│          AGENTS.md §2 and Project_Architecture_Document.md.
│
├── 📂 docker/                        # Docker Configuration
├── 📂 docs/                          # Documentation
│
├── 📄 Project_Architecture_Document.md  # Comprehensive Architecture Guide
├── 📄 GEMINI.md                          # AI Agent Context & Status
├── 📄 API_CLI_Usage_Guide.md            # Complete API Reference
├── 📄 API_workflow_examples_and_tips_guide.md  # API Workflow Examples
├── 📄 UUID_PATTERNS_GUIDE.md              # UUID Handling Guide
├── 📄 AGENT_BRIEF.md                    # Developer Guidelines (ARCHIVED 2026-03)
├── 📄 ACCOMPLISHMENTS.md                # Project Milestones (ARCHIVED 2026-03)
│
└── 📄 README.md                        # This File
```

### Key Files & Their Purpose

| File Path | Description | Critical Notes |
|-----------|-------------|----------------|
| `apps/backend/database_schema.sql` | ⭐ PostgreSQL schema source of truth | Never use `makemigrations` |
| `apps/backend/common/middleware/tenant_context.py` | RLS context middleware | Sets `app.current_org_id` |
| `apps/backend/apps/core/authentication.py` | CORSJWTAuthentication class | Handles OPTIONS preflight |
| `apps/backend/common/decimal_utils.py` | Financial precision utilities | Use `money()` function |
| `apps/web/src/lib/api-client.ts` | Typed API client | Server-side auth |
| `apps/web/src/providers/auth-provider.tsx` | Authentication context | 3-layer defense |
| `apps/web/src/proxy.ts` + `apps/web/src/lib/csp.ts` | Next 16 proxy (ex-middleware) | Per-request nonce CSP |

---

## 💻 Technology Stack

### Frontend

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| Framework | Next.js (App Router) | 16.4.6 | SSR, SSG, API routes |
| UI Library | React | 19.2.3 | Component architecture |
| Styling | Tailwind CSS | 4.2 (lockfile) | CSS-first theming (v4: `@import "tailwindcss"` + `@theme`, no legacy config) |
| UI Primitives | Shadcn/Radix | Latest | Accessible components |
| State Management | Zustand | 5.0.11 | UI state |
| Server State | TanStack Query | 5.90.21 | API caching |
| Testing | Vitest + RTL | 4.0.18 | Unit tests |
| E2E Testing | Playwright | 1.58.2 | End-to-end tests |
| Validation | Zod | 4.6.7 | Schema validation |

### Backend

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| Framework | Django | 6.0.10 | Web framework |
| API | Django REST Framework | 3.18.3 | REST endpoints |
| Auth | djangorestframework-simplejwt | 5.5.1 | JWT authentication |
| Database | PostgreSQL | 16+ | Primary data store |
| Task Queue | Celery + Redis | 5.6.2 / 6.4.0 | Async processing |
| PDF Engine | WeasyPrint | 70.0 | Document generation |
| Testing | pytest-django | 4.12.0 | Unit/integration tests |
| Security | django-csp | 4.0 | Content Security Policy |
| Rate Limiting | django-ratelimit | 4.1.0 | Auth endpoint protection |

### Infrastructure

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| Container | Docker | Latest | Multi-service deployment |
| Database | PostgreSQL | 16+ | RLS, NUMERIC precision |
| Cache | Redis | 7.x server (the 6.4.0 pin in pyproject is the Python client) | Celery broker, caching |
| CI/CD | GitHub Actions | Latest | Automated testing |
| Monitoring | Sentry | 2.53.0 | Error tracking |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+ with virtual environment
- Node.js 20+ with npm
- PostgreSQL 16+ running locally
- Redis 7.x/8.x server on :6379 (REQUIRED — the Django cache backs the tenant-membership cache; the 6.4 pin in pyproject is the Python client)

### 1. Clone Repository

```bash
git clone https://github.com/nordeim/ledgersg.git
cd ledgersg
```

### 2. Setup Backend

```bash
# Navigate to backend directory
cd apps/backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Copy the environment template (variables actually read by the settings)
cp .env.example .env

# Create the role + BOTH databases + load the SQL schema (MANDATORY
# for the unmanaged models — the schema's own DO blocks need a
# superuser; see docs/DEPLOYMENT.md §3–§4 for the full verified path,
# or docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md for the
# condensed sandbox-rebuild runbook)
export PGPASSWORD=postgres
psql -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE ROLE ledgersg LOGIN PASSWORD 'ledgersg_secret_to_change' SUPERUSER;"
psql -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE ledgersg_dev OWNER ledgersg;"
psql -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE test_ledgersg_dev OWNER ledgersg;"
export PGPASSWORD=ledgersg_secret_to_change
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -f database_schema.sql
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -f database_schema.sql

# Start backend server
python manage.py runserver
# → http://localhost:8000
```

### 3. Setup Frontend

```bash
# Navigate to frontend directory
cd apps/web

# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Start development server
npm run dev
# → http://localhost:3000
```

### 4. Verify Integration

```bash
# Backend health check
curl http://localhost:8000/api/v1/health/
# → {"status": "healthy", "database": "connected"}

# Frontend access (host-agnostic — the §11 idiom; /login 308s to /login/)
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/login/
# → 200
```

---

## ⚙️ Configuration

### Environment Variables

Nothing reads env files from the repo root — each app owns its own
(verified per `apps/backend/.env.example` and `apps/web/.env.example`; the
root `.env.example` is a combined index of both). **There is no
`DATABASE_URL`**: the backend reads five discrete `DB_*` variables.

#### Backend (`apps/backend/.env`) — 17 settings-read variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | ✅ | — | Django secret key (production refuses the placeholder — H-06) |
| `DB_NAME` | ✅ | ledgersg_dev | PostgreSQL database name (`test_ledgersg_dev` for the pytest run) |
| `DB_USER` | ✅ | ledgersg | PostgreSQL role (superuser loader role; runtime role is `ledgersg_app`) |
| `DB_PASSWORD` | ✅ | — | PostgreSQL role password |
| `DB_HOST` | ✅ | localhost | PostgreSQL host |
| `DB_PORT` | ✅ | 5432 | PostgreSQL port |
| `REDIS_URL` | ✅ | — | Redis — Celery broker AND the Django cache (org-membership cache, rate limiting) |
| `DEBUG` | ❌ | true (dev) | Django debug mode — never true in production |
| `DJANGO_SETTINGS_MODULE` | ❌ | config.settings.development | `development` or `production` |
| `ALLOWED_HOSTS` | ✅ (prod) | localhost,127.0.0.1 | Comma-separated host list |
| `CORS_ALLOWED_ORIGINS` | ✅ | — | Frontend origins (scheme + host + port) |
| `RATELIMIT_ENABLE` | ❌ | true | Auth rate limits on/off (testing forces off) |
| `DEBUG_TOOLBAR` | ❌ | false | django-debug-toolbar (development only) |
| `CELERY_ALWAYS_EAGER` | ❌ | true (dev) | Run Celery tasks inline (development only) |
| `SENTRY_DSN` | ❌ | — | Optional error-reporting DSN |
| `ADMIN_EMAIL` | ❌ | — | Health-check/admin recipient |
| `ENABLE_ADMIN` | ❌ | true (dev) / false (prod) | Mounts the Django `/admin/` (P17/BE-L3 gate; needs the schema v1.2.2 §15c tables — enable only on a private ops network) |
| `LOG_DIR` | ❌ | /var/log/ledgersg | Production file-handler log directory (must exist before the production boot — P11/C-2) |

#### Frontend (`apps/web/.env.local`) — 2 live variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | ✅ | http://localhost:8000 | Browser-facing API URL (read by `src/lib/api-client.ts`, `next.config.ts` and `src/proxy.ts` for CSP `connect-src`) |
| `NEXT_OUTPUT_MODE` | ❌ | standalone | `standalone` only — see Build Modes below |

> **Reserved, not read:** `NEXT_PUBLIC_ENABLE_PEPPOL`,
> `NEXT_PUBLIC_ENABLE_GST_F5`, `NEXT_PUBLIC_ENABLE_BCRS` and `BACKEND_URL`
> are documented as reserved in `apps/web/.env.example` — no code reads
> them; they activate when the gated features ship.

### Build Modes

| Mode | Command | Backend API | Purpose |
|------|---------|-------------|---------|
| Development | `npm run dev` | ✅ Full | Hot reload, debugging |
| Production Server | `npm run build:server && npm run start` | ✅ Full | Standalone server — the ONLY supported build (P10/M-12 retired the static export: it cannot support API-driven detail routes) |

---

## 🔐 Security Posture

### Security Audit Summary (2026-03-09; corrected 2026-11-21)

> **Correction (2026-11-21):** the earlier "100% score" claim was contradicted by the
> 2026-11-21 independent audit (see `LedgerSG_Code_Review_Audit_Report_2026-11-21.md`).
> The P0 security findings from that audit (RLS transaction scoping C-03, token
> lifecycle H-05, SECRET_KEY gate H-06, rate-limit default H-07, mass-assignment
> H-12) have been remediated — see `docs/REMEDIATION_2026-11-21_REPORT.md`. The
> table below reflects the remediated state; P1/P2 items remain open and tracked
> in the deferred debt register.

| Security Domain | Status |
|-----------------|--------|
| Authentication & Session (JWT rotation + blacklist) | ✅ Remediated (H-05) |
| Authorization & Access Control (box allow-list) | ✅ Remediated (H-12) |
| Multi-Tenancy & RLS (transaction-scoped SET LOCAL) | ✅ Remediated (C-03) |
| Input Validation & Sanitization | ✅ Pass |
| Output Encoding & XSS Prevention | ✅ CSP ENFORCED (P97/A15 — the report-only row was stale) + the P106 report-endpoint hardening (the 8 KB cap + the whitelisted log subset) |
| Session-token theft (M-03, P117) | ✅ The honest blast radius stated (the zero-JWT-exposure mandate is zero exposure **at rest** — never storage; in flight the in-memory access token is readable for its 15-minute life, so an XSS-class compromise is a bounded 15-minute org-scoped window, NOT the session; the HttpOnly refresh cookie — script-unreadable — is the artifact whose theft matters and it is revocable per-session or logout-all) + **[docs/TOKEN_THEFT_RUNBOOK.md](docs/TOKEN_THEFT_RUNBOOK.md)** — the operator's triage table + response ladder wired to the live P105 session-revocation endpoints (`GET /api/v1/auth/sessions/`, `POST /api/v1/auth/sessions/<jti>/`, `POST /api/v1/auth/logout/`, the password-change revocation) |
| SQL Injection Prevention | ✅ Pass |
| CSRF Protection | ✅ Pass |
| Cryptographic Storage | ✅ PBKDF2 (Django default) + the AP-secret Fernet envelope (P97/A15; argon2-cffi was REMOVED at P72 — never selected — the stale row is corrected) |
| Error Handling & Logging | ✅ Remediated (C-04 re-raise; L-04 partial) |
| Data Protection & Privacy | ⚠️ PII encryption deferred (SEC-005) |

### Security Architecture

| Component | Implementation | Status |
|-----------|----------------|--------|
| JWT Access Token | 15 min expiry, HS256 | ✅ Pass |
| JWT Refresh Token | 7 day expiry, HttpOnly cookie | ✅ Pass |
| Zero JWT Exposure | Server Components fetch server-side | ✅ Pass |
| Row-Level Security | PostgreSQL session variables | ✅ Pass |
| Password Hashing | Django 6.0 standard (128 char) | ✅ Pass |
| CSRF Protection | CSRF_COOKIE_SECURE, CSRF_COOKIE_HTTPONLY | ✅ Pass |
| CORS | Environment-specific origins | ✅ Pass |
| Security Headers | 12 headers configured | ✅ Pass |
| Rate Limiting | django-ratelimit on auth endpoints | ✅ Pass |
| Content Security Policy | django-csp v4.0 | ✅ Pass |

### Security Findings & Remediation

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| SEC-001 | Banking stubs return unvalidated input | HIGH | ✅ Remediated |
| SEC-002 | Rate limiting disabled by default | MEDIUM | ✅ Remediated 2026-11-21 (default on; H-07) |
| SEC-003 | Content Security Policy not configured | MEDIUM | ✅ Closed — CSP ENFORCED (P97) + the report endpoint hardened (P106) |
| SEC-004 | Frontend test coverage minimal | MEDIUM | ⚠️ In Progress |
| SEC-005 | PII encryption at rest not implemented | LOW | 📋 Future Enhancement |

### Authentication Flow

```
┌─────────────────────────────────────────────────────────────┐
│                      BROWSER                                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Server Component (DashboardPage)                   │   │
│  │  • No JavaScript sent to client                     │   │
│  │  • Renders HTML server-side                         │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              NEXT.JS SERVER (Node.js)                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Auth Middleware                                    │   │
│  │  • Reads HTTP-only cookie                           │   │
│  │  • Validates JWT                                    │   │
│  │  • Refreshes token if needed                        │   │
│  └─────────────────────────────────────────────────────┘   │
│                            │                                │
│                            ▼                                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Server-Side Fetch                                  │   │
│  │  • Internal call to backend:8000                    │   │
│  │  • Passes JWT in Authorization header               │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              DJANGO BACKEND (localhost:8000)                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  GET /api/v1/{org_id}/reports/dashboard/metrics/  │   │
│  │  • Aggregates all metrics                           │   │
│  │  • Returns JSON                                     │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📜 Compliance

### IRAS 2026 Compliance

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| GST F5 Return (21 boxes — the current IRAS form) | ✅ Complete | `gst.return` table with all boxes (Boxes 16–21 landed in v1.2.8/P99) |
| Tax Invoice Labeling | ✅ Complete | `is_tax_invoice`, `tax_invoice_label` |
| 5-Year Record Retention | ✅ Complete | `audit.event_log` append-only |
| InvoiceNow/Peppol | 🟡 XML generation + subset validation (P106 honest re-scope) | `peppol_transmission_log`, `invoicenow_status`; the local PINT-SG validation layer is a hand-authored 13-assertion subset, NOT the official OpenPeppol rule set, and no live Access-Point round-trip receipt exists yet — AP-side validation is required before relying on live transmission (the official artefact vendoring + the sandbox round-trip are registered forward) |
| BCRS Deposit Handling | ✅ Complete | `is_bcrs_deposit` excluded from GST |
| GST Registration Threshold | ✅ Complete | `gst.threshold_snapshot` (S$1M) |
| Document Numbering | ✅ Complete | `core.document_sequence` with FOR UPDATE |
| Double-Entry Integrity | ✅ Complete | `journal.validate_balance()` trigger |

### Known limitations (GST scenarios not yet modelled — the honest disclosure)

The 2026-12-06 independent audit's register, disclosed here per its
recommendation (validated by code read; each item is registered forward
with its own remediation batch):

- **Input-tax apportionment / partial exemption (the modelled part +
  the residuals)** — P109 shipped the audits' target cut: the residual
  (mixed-use) input tax is apportioned by the IRAS standard method
  (value of taxable supplies / value of total supplies, the ratio the
  whole percent per the e-Tax Guide's para 7.2), the TX-RE code seeds
  as the residual class (Box 5 yes, Box 7 never by code — the claim is
  the ratio's job), the gst.return attribution block stores the
  workings (residual pool, basis, rate, apportioned claim, the reg-28
  De Minimis flag), and BOTH F5 implementations carry the same seams.
  The residuals: input tax DIRECTLY attributable to exempt supplies is
  not modelled (the box override with workings is the remedy); the
  annual/longer-period true-up (the guide's para 8) and the reg 33
  numerator rules are not modelled; the GL keeps a residual code's GST
  in the expense cost until the operator books the input-tax adjustment
  journal (the IRAS annual-adjustment practice — corrections flow
  through a later period's Box 7).
- **Time of supply (the modelled part + the residual)** — P108
  modelled the IRAS earlier-of rule: the tax point (stamped at
  approval, moved back to a pre-invoice payment's date at allocation)
  drives both F5 implementations. The residual: a PURE pre-invoice
  deposit (money received against no supply yet) creates no GST
  document until an invoice exists — its output-tax timing is the
  operator's amendment duty if the receipt period is already filed
  (the allocation move logs the warning; cash is never blocked).
- **`TX-RE` residual split** — SHIPPED (P109): the TX-E fix gives
  "Input Tax Denied" its label's semantics (no Box 5); the TX-RE
  residual code now seeds as a system row (Box 5 yes — the
  partially-exempt filers' reporting class — with the claim computed
  by the standard method, never by code).
- **Net-GST de-minimis** — disclosed, not automated: net GST under
  S$5 is not collected/refunded by IRAS (and not carried forward);
  the F5 read surface flags it (`net_gst_de_minimis`) but filing
  practice remains the operator's.
- **F7/F8 return types** — the schema admits the types but no
  generation path exists (error-disclosure amendments and the final
  deregistration return are unsupported).
- **Boxes 18-21** are IGDS-scoped per the IRAS guide; the current
  computation derives them for every filer — confirm the IGDS e-Tax
  Guide mapping before relying on them (non-IGDS filers should leave
  them blank).
- **Reverse charge and the GL** — P106 closed the posting truth (the
  self-charge posts both sides; AP is net); the partial-exemption
  attribution of the RC input tax (the population IRAS's RC rules
  target) is the apportionment item above.

### GST Tax Codes (Singapore IRAS Classification)

| Code | Description | Rate | F5 Box | Status |
|------|-------------|------|--------|--------|
| SR | Standard-Rated Supply | 9% | Box 1, 6 | ✅ Active |
| ZR | Zero-Rated Supply | 0% | Box 2 | ✅ Active |
| ES | Exempt Supply | 0% | Box 3 | ✅ Active |
| OS | Out-of-Scope Supply | 0% | — | ✅ Active |
| TX | Taxable Purchase | 9% | Box 5, 7 | ✅ Active |
| TX-E | Input Tax Denied | 9% | — | ✅ Active |
| BL | Blocked Input Tax | 9% | — | ✅ Active |
| NA | Not Applicable (Non-GST) | 0% | — | ✅ Active |

### Document Retention

- **Audit Log:** Immutable, append-only (`audit.event_log`)
- **Retention Period:** 5 years (IRAS requirement)
- **Access Control:** No UPDATE/DELETE grants to application role
- **Partitioning:** By creation time for performance at scale

---

## 🐳 Deployment

**Full fresh-host deployment guide:** [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) — step-by-step from `git clone` through rootless PostgreSQL (§3), schema load (§4, incl. the v1.1.0 §16 in-place widening migration), Redis, backend, frontend, Celery, verification checklist and production notes.

### Docker Deployment — the Contained Backend Stack (P93)

The documented container path: `apps/backend/` — PostgreSQL (BOTH dev
databases: `ledgersg_dev` AND `test_ledgersg_dev`, the SQL-First schema
loading via the initdb hook), Redis, the Django API and the celery
worker, with the Next.js frontend deliberately excluded (run it
natively per `docs/DEPLOYMENT.md` §9). Built for AI agents and operators
that interact with the API directly — no frontend needed:

```bash
cd apps/backend                            # the compose file lives here, not at the repo root
./backend_api_service_docker.sh up         # docker compose up -d --wait (boots + waits for health; the api's OWN
                                            #   healthcheck gates the wait on /api/v1/health/ — P98)
./backend_api_service_docker.sh seed       # seeds the canonical demo substrate through the published API (P98 — the
                                            #   turnkey agent path: up && seed && smoke)
./backend_api_service_docker.sh health     # all five services + BOTH databases; exit 0 healthy / 1 unhealthy / 2 skipped (no daemon)
./backend_api_service_docker.sh smoke      # health 200 + a login roundtrip (SMOKE_EMAIL/SMOKE_PASSWORD override the demo credentials)
./backend_api_service_docker.sh logs api 100
./backend_api_service_docker.sh db test_ledgersg_dev   # psql into the container (default: ledgersg_dev)
./backend_api_service_docker.sh manage 'shell'   # any manage.py command INSIDE the api container (P98)
./backend_api_service_docker.sh query 'SELECT count(*) FROM core.app_user'   # ONE psql statement, printed (P110 —
                                            #   no TTY, no session; query -d <db> retargets)
./backend_api_service_docker.sh update     # the one-command upgrade: git pull --ff-only + rebuild + up --wait + the
                                            #   drift report (volumes KEPT — a schema change rides the §13 ladder; P110)
./backend_api_service_docker.sh reinit     # DESTROY the volumes + re-provision from the schema (deliberate, named)
./backend_api_service_docker.sh down       # volumes kept (re-provision is: reinit)
```

**P110 — the reliability batch:** the first boot is FAIL-CLOSED
(`02-test-db.sh` verifies the 35/117 pair on BOTH databases — a partial
schema aborts the boot; the schema file is `ON_ERROR_STOP`-clean by its
own live gate — the pre-P110 file carried a forward reference that
aborted a fresh volume boot under the official postgres entrypoint's
contract, reproduced live: 30 of 35 objects loaded, the initdb chain
dead); the `db` healthcheck waits for the init completion marker (the
initdb temp server answers `pg_isready` mid-init — the first-boot
crash-loop race closed); `db`/`manage`/`shell` are TTY-AGNOSTIC (a
piped AI-agent session runs cleanly — the pre-P110 unconditional
`docker exec -it` refused every non-interactive caller).

- **The health check** (`tests/check_docker_health.py`) sweeps the db +
  redis + api + celery worker + beat containers AND the API's own
  `/api/v1/health/` — plus the BOTH-DATABASES probe (P98: `ledgersg_dev`
  AND `test_ledgersg_dev` each carry the 31 SQL-First domain objects,
  asserted inside the db container); its `--self-test` mode runs the pure
  logic anywhere. The standing stack gates
  (`test_docker_backend_stack_p93.py` + `test_docker_backend_stack_p94.py`
  + `test_docker_backend_stack_p95.py` + `test_docker_backend_stack_p98.py`)
  pin all the Docker surfaces to the repo's contracts — including the serving
  pair (worker + beat, the DatabaseScheduler inherited from
  `CELERY_BEAT_SCHEDULER`), the `x-backend-env` anchor (the env defined
  once, never duplicated), the `restart: unless-stopped` policies on every
  service, the least-privilege serving role, and the seed/manage agent
  ergonomics.
- **The first boot** provisions both databases: `database_schema.sql`
  into `ledgersg_dev` (initdb), then `docker-initdb/02-test-db.sh`
  creates `test_ledgersg_dev` (env-driven `POSTGRES_TEST_DB`, default the
  parity name) and loads the SAME schema — the pytest suite runs inside
  the container path unchanged.
- **Agent interaction**: plain HTTP against `http://127.0.0.1:8000/api/v1/`
  (`API_CLI_Usage_Guide.md`), a Django shell inside the api container
  (`manage 'shell'`), or direct SQL via
  `docker exec -it ledgersg_db psql -U ledgersg -d ledgersg_dev`.
- **Historical artifact** (not the documented path): the root
  `docker/Dockerfile` is the HuggingFace-Space kitchen-sink image that
  CLONES GitHub HEAD inside the build — the running image is whatever
  is on `main` at build time, NOT your local checkout. Kept for the
  archive only.

### Service Ports

| Service | Port | Description |
|---------|------|-------------|
| Next.js Frontend | 3000 | Web UI with API integration |
| Django Backend | 8000 | REST API endpoints |
| PostgreSQL | 5432 | Database with RLS |
| Redis | 6379 | Celery task queue |

### Access Points

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000/api/v1/
- **Health Check:** http://localhost:8000/api/v1/health/

### Production Deployment Checklist

- [ ] Change `ledgersg_owner` and `ledgersg_app` passwords
- [ ] Configure production credentials (Storecove, IRAS API)
- [ ] SSL certificate setup
- [ ] Celery worker scaling
- [ ] Monitoring & alerting (Sentry configured)
- [ ] CSP enforcement mode (switch from report-only)
- [ ] Load testing with >100k invoices
- [ ] PII encryption at rest (SEC-005)

---

## 🔧 Troubleshooting

### Backend Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| `relation "core.app_user" does not exist` | Test database empty | Load `database_schema.sql` manually |
| Dashboard API returns 403 | `UserOrganisation.accepted_at` is null | Set `accepted_at` in fixtures |
| `check_tax_code_input_output` constraint fails | Missing direction flags | Set `is_input=True` or `is_output=True` |
| Circular dependency on DB init | FK order wrong | FKs added via `ALTER TABLE` at end |
| `UUID object has no attribute 'replace'` | Double UUID conversion | Remove `UUID(org_id)` calls in views |
| `column "X" does not exist` (ghost column) | Model inherits `TenantModel` but table lacks timestamps | Change inheritance to `models.Model` |
| `FieldError: Cannot resolve keyword 'is_voided'` | Service queries non-existent column | Remove invalid filter; use document status instead |
| `pytest_plugins` in non-root conftest | Invalid pytest configuration | Remove from `apps/peppol/tests/conftest.py` |

### Frontend Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| "Loading..." stuck on dashboard | Missing static files | Rebuild: `npm run build:server` |
| 404 errors for JS chunks | Static files not copied | Build script auto-copies now |
| Hydration mismatch errors | Client/Server render differs | Convert to Server Component |
| API connection failed | CORS or URL misconfigured | Check `.env.local` and backend CORS |
| Radix Tabs not activating in tests | `fireEvent.click` doesn't work | Use `userEvent.setup()` + `await user.click()` |
| Net Profit shows 0.0000 | Invoice not approved | Call `/approve/` endpoint (mandatory for ledger) |
| `TypeError: Object of type UUID is not JSON serializable` | Missing serializer support | Fixed in latest release (encoder handles UUID) |

### Docker Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| Frontend can't reach backend | Wrong API URL | Use `http://localhost:8000` |
| Port conflicts | Ports already in use | `sudo lsof -ti:3000,8000,5432,6379 \| xargs kill -9` |
| Container fails to start | Missing environment vars | Check `.env` configuration |

### Testing Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| pytest tries to run migrations | Unmanaged models | Use `--reuse-db --no-migrations` |
| Test fixtures fail SQL constraints | Invalid fixture data | Update fixtures per SQL schema |
| Frontend tests fail | Missing dependencies | Run `npm install` in `apps/web` |
| Multiple elements found error | Selector matches multiple | Use `findAllByRole` instead of `findByRole` |
| Hook returns undefined | Missing mock in test | Add `vi.mocked(hooks.useXxx).mockReturnValue(...)` |
| Tests return 403 "User not authorized" | pytest fixture isolation issue | Verify with direct API call - production works |
| "500 errors in journal/invoice" | Documentation myth | **FALSE** - Production API works correctly (verified) |

### CORS & Authentication

| Problem | Cause | Solution |
|---------|-------|----------|
| OPTIONS requests return 401 | JWT auth rejecting preflight | `CORSJWTAuthentication` handles this |
| Dashboard shows "No Organisation" | User not authenticated | Redirect to `/login` implemented |
| Token refresh fails | Refresh token expired | Re-login required |
| Auth token refresh silently fails | Frontend expects `data.access` but backend returns `data.tokens.access` | Fixed in `api-client.ts` – now handles both structures |
| **Session not persisting in E2E tests** | HttpOnly cookies not sent by automation tools | Use **Hybrid API + UI approach**: API for auth/data, UI for verification only |

### E2E Testing Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| agent-browser redirects to login after navigation | HttpOnly cookie not preserved | Use `--session-name` flag or switch to Hybrid approach |
| Playwright loses auth on page.goto() | JavaScript memory cleared, refresh cookie not sent | Use API authentication + state persistence |
| Banking page shows "Try Again" error | **API contract mismatch**: Backend returns array, frontend expects `{results, count}` | **FIXED**: Updated 9 list views to return paginated format |
| E2E tests flaky | Depending on existing test data | Create data via API in test setup, cleanup in teardown |

---

## 🤝 Contributing

### Development Workflow

We follow the **Meticulous Approach** for all contributions:

```
ANALYZE → PLAN → VALIDATE → IMPLEMENT → VERIFY → DELIVER
```

### Pull Request Process

1. Fork the repository and create your branch
2. Write tests first (TDD for backend logic)
3. Implement your feature or fix
4. Run all tests and ensure they pass
5. Update documentation if applicable
6. Submit PR with clear description
7. Code Review: At least one approval required
8. Merge: Use squash merge to maintain clean history

### Code Standards

#### Backend (Python/Django)

- ✅ **Service Layer Pattern** — ALL business logic in `services/` modules
- ✅ **Thin Views** — Views delegate to services
- ✅ **Unmanaged Models** — `managed = False`, SQL-first design
- ✅ **Decimal Precision** — Use `money()` utility, no floats
- ✅ **Type Hints** — All function signatures typed
- ✅ **Docstrings** — Comprehensive documentation

#### Frontend (Next.js/React)

- ✅ **Server Components** — Data fetching server-side (zero JWT exposure)
- ✅ **Library Discipline** — Shadcn/Radix primitives, no custom rebuilds
- ✅ **TypeScript Strict** — No `any`, use `unknown` instead
- ✅ **WCAG AAA** — Accessibility first
- ✅ **Anti-Generic** — Distinctive "Illuminated Carbon" aesthetic

### Quality Assurance Checklist

Before submitting a PR, verify:

- [ ] Solution meets all stated requirements
- [ ] Code follows language-specific best practices
- [ ] Comprehensive testing has been implemented
- [ ] Security considerations have been addressed
- [ ] Documentation is complete and clear
- [ ] Platform-specific requirements are met
- [ ] Potential edge cases have been considered
- [ ] Long-term maintenance implications have been evaluated

### Commit Messages

We use conventional commits:

```
feat: add GST threshold monitoring to dashboard
fix: resolve hydration mismatch in dashboard page
docs: update API reference with new endpoints
test: add TDD tests for DashboardService
refactor: extract invoice validation to service layer
```

---

## 📚 Documentation

LedgerSG provides comprehensive documentation for different audiences:

| Document | Purpose | Audience |
|----------|---------|----------|
| [Project_Architecture_Document.md](Project_Architecture_Document.md) | Complete architecture reference, Mermaid diagrams, database schema | New developers, architects, coding agents |
| [API_CLI_Usage_Guide.md](API_CLI_Usage_Guide.md) | Direct API interaction via CLI, curl examples, error handling | AI agents, backend developers, DevOps |
| [API_workflow_examples_and_tips_guide.md](API_workflow_examples_and_tips_guide.md) | Step-by-step API workflows | Accountants, AI Agents |
| [CLAUDE.md](CLAUDE.md) | Developer briefing, code patterns, critical files | Developers working on features |
| [AGENT_BRIEF.md](AGENT_BRIEF.md) | Agent guidelines, architecture details (historical snapshot (2026-03) — see CLAUDE.md for the live briefing) | Coding agents, AI assistants |
| [ACCOMPLISHMENTS.md](ACCOMPLISHMENTS.md) | Feature completion log, milestones, changelog (historical snapshot (2026-03) — see CLAUDE.md for the live briefing) | Project managers, stakeholders |
| [docs/COMPREHENSIVE_SECURITY_n_QUALITY_AUDIT_REPORT.md](docs/COMPREHENSIVE_SECURITY_n_QUALITY_AUDIT_REPORT.md) | Security audit report, findings, remediation | Security team, auditors |
| [PYTEST_FIX_VALIDATION_REPORT.md](PYTEST_FIX_VALIDATION_REPORT.md) | pytest configuration fix details | Backend developers |
| [E2E_TESTING_EXPERIENCE_REPORT.md](E2E_TESTING_EXPERIENCE_REPORT.md) | Complete E2E testing guide, lessons learned, best practices | QA, developers, AI agents |
| [E2E_TEST_FINDINGS.md](E2E_TEST_FINDINGS.md) | Critical bugs found during E2E testing | Developers, QA |

**Recommendation:** Start with the [Project Architecture Document](Project_Architecture_Document.md) for a complete understanding of the system.

---

## 📈 Roadmap

### Immediate (High Priority)

- [ ] SEC-004: Expand frontend test coverage for hooks and forms
- [x] **E2E Automation**: Integrate the Playwright live suite (`test:e2e:full`) into CI/CD pipeline — DONE P83 (the `e2e-live` CI lane: PG+Redis services, the SQL-First schema, the Django backend, the bootstrap substrate, E2E_API_URL + --workers=1; guarded by `scripts/p83-probe-ci-live-e2e.py` 9/9)
- [ ] **Session Persistence Fix**: Implement test-specific auth endpoint (non-HttpOnly tokens for testing)
- [ ] Error Handling: Add retry logic and fallback UI for dashboard API failures
- [x] CI/CD: Automate manual DB initialization workflow in GitHub Actions — DONE (the backend-tests job's own schema-load step since P18; the P83 e2e-live lane repeats the same idempotent load; the audit's F-14 stale-roadmap correction)
- [ ] Monitoring: Set up CSP violation monitoring dashboard

### Short-Term (Medium Priority)

- [ ] InvoiceNow Transmission: Finalize Peppol XML transmission logic (Phase 5)
- [ ] PII Encryption: Encrypt GST numbers and bank accounts at rest (SEC-005)
- [ ] Mobile Optimization: Responsive refinements for banking pages
- [ ] Real-Time Updates: Implement SSE or polling for live dashboard updates

### Long-Term (Low Priority)

- [ ] Analytics: Dashboard analytics tracking (page views, feature usage)
- [ ] Advanced Reports: Custom report builder
- [ ] Multi-Currency: Enhanced FX support (P82 closed the posting basis: rate resolution from core.exchange_rate, base_* threading, realized gain/loss; period-end revaluation remains the roadmap item)
- [ ] Data Export: Dashboard CSV/PDF export
- [ ] 2FA/MFA: Two-factor authentication support
- [ ] Bank Feed Integration: Direct bank API connections

---

## 📄 License

LedgerSG is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**.

See [LICENSE](LICENSE) for full license text.

### Key License Terms

- ✅ Free to use for personal and commercial projects
- ✅ Modify and distribute with source code disclosure
- ✅ Network use triggers source disclosure requirement (AGPL)
- ❌ Proprietary SaaS without source disclosure not permitted

---

## 🙏 Acknowledgments

- **IRAS** — For comprehensive GST compliance guidelines
- **Open Source Community** — For incredible tools and libraries
- **Singapore SMBs** — For inspiring this platform's development

---

## 📞 Support

- **Documentation:** this repo's `docs/` folder (see `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docs/REMEDIATION_*` series)
- **Issues:** https://github.com/nordeim/ledgersg/issues
- **Email:** support@ledgersg.sg
- **Security Reports:** security@ledgersg.sg (encrypted)

---

**LedgerSG — Built with ❤️ for Singapore SMBs**

[Report Bug](https://github.com/nordeim/ledgersg/issues) · [Request Feature](https://github.com/nordeim/ledgersg/issues) · [Documentation](docs/DEPLOYMENT.md)

---

*Last Updated: 2026-11-27 | Version: 2.5.0 (P17) | Status: Production Ready ✅*
