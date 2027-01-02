# REMEDIATION PLAN — 2027-01-02 — P349

> **Wave:** P349 (session 703) — the register-advance wave: MFAA-06 closed, GSTA-01's fact established
> **Baseline:** `main` @ `abdf2fcc` (the owner's session_702 record) · schema rung **v1.2.109 holds** (no schema-file edit this wave) · CHANGELOG 3.169.0 → **3.170.0**
> **Consumes:** the P348 register rows re-validated; **MFAA-06** (the next MFA row — `is_active` not re-checked at passkey finish / refresh rotation) closed test-first with the standing instruction's "proceed with your best recommendations"; **GSTA-01**'s missing statutory fact found (the revised IRAS F5 form's box set and effective period, established from IRAS's own e-Tax Guide this wave)

## 0. Standing exclusions (the owner's standing instructions, unchanged)

The dev/demo mirror posture, the z-mirror rebuild, Django 6.1, `skills/`, the v1.2.110 rung family, the tax-owner/accounting-owner STATUTORY rulings (GSTA-01's *fact* lands this wave; the *relabel ruling* stays the owner's).

## 1. What this wave set out to do

1. The fresh audit: P348's own changes re-read (the two model FK fixes, the three gates); the standing loop (the three audit scripts against the mirror, the mobile nav, the web gates with coverage).
2. **MFAA-06 closed test-first** — the register's next MFA row, whose mechanics this wave verified in full: `AppUser.is_active` is an operator-level flag (no product surface writes it — only org/account/tax-code/contact/bank-account `is_active` exist in the flows); the password login refuses it (`auth_service.py:234`); the passkey **begin** refuses it (`webauthn_service.py:739`); but the passkey **finish** (the 120s challenge window) and the **refresh rotation** (indefinitely, while the client keeps refreshing) do not re-check it, and `CORSJWTAuthentication` does not check it on the access path (≤15 min). The six epoch-firing security-lifecycle events do NOT include deactivation, so an operator's `is_active=False` does not kill live sessions. **The fix (this wave's judgment call, per the standing instruction):** the refresh rotation's `user_row` block gains the `is_active` guard in the **forced-reset arm's exact shape** (check the already-fetched row, blacklist the presented token, typed refusal, logger.warning — `auth_service.py:666`'s precedent, the same function); the passkey finish's login/passwordless branch gains the begin's own re-check before the mint (the P197 verified-email placement doctrine — the step-up arm stays ungated, bounded by the access TTL exactly as P197 reasoned).
3. **GSTA-01's fact established** — the delegated GST audit's blocker ("effective date not found") resolved from IRAS's own e-Tax Guide (`etaxguide_gst_how-do-i-prepare-my-gst-return.pdf`, published 29 Dec 2026, 11th edition): the box renumbering rode the **30 Sep 2022 (7th) edition** ("Amended Paragraph 6.18 on renumbering of boxes"), effective with the **1 Jan 2023 filing periods** (the LVG/remote-services regime the same edition introduced); the current form is **15 main boxes with lettered sub-boxes** (1, 2, 3, 4, 5, 6, 7, 8, 9, 10a/b/c, 11, 12, 13a/b, 14, 15a–15d). The relabel ruling (a data-model + API-label change) stays the tax-owner's; the fact-finding baseline lands as `docs/GSTA01_BOX_LABEL_FACTS_P349.md` with the full old→new mapping.
4. The corpus re-pin + the documents + the screenshots + the commit/push/email.

## 2. The validation ledger

Every row was verified at HEAD `abdf2fcc` before planning.

| Source | Row | Verdict at HEAD | Disposition |
|---|---|---|---|
| MFAA-06 (the register's next MFA row) | `is_active` not re-checked at passkey finish / refresh rotation | **Verified in full** (§1.2): the begin refuses (`:739`); the finish does not (`user = row.user`, `:963`, no check before the mint); the rotation never checks it (`:480-820` empty of `is_active`); `CORSJWTAuthentication` does not; the six epoch events exclude deactivation; `is_active=False` on a USER is written by no product flow (org/account/tax-code/contact/bank-account only) | **FIXED test-first** (Wave B) |
| The rotation's existing arms | The forced-reset arm (`:666`) is the exact precedent: fetched-row check + blacklist + typed refusal + logger.warning | Verified (read in full) | The fix's shape (Wave B) |
| The finish's placement doctrine | P197's verified-email gate: the login/passwordless arm refuses; the step-up arm is ungated (bounded by the ≤15-min access TTL) — its own comment states the reasoning | Verified (`webauthn_service.py:1139-1149`) | The fix's placement (Wave B) |
| GSTA-01 (the tax-owner ruling's missing fact) | "Boxes 10–21 follow the pre-revision IRAS form numbering; effective date not found" | **Established from IRAS's own guide** (downloaded + text-extracted this wave): the renumbering rode the 30 Sep 2022 edition, effective 1 Jan 2023; the current form = 15 main boxes + sub-letters (1–9, 10a/b/c, 11, 12, 13a/b, 14, 15a–15d) | **FACT LANDED** (`docs/GSTA01_BOX_LABEL_FACTS_P349.md`); the relabel ruling stays the tax-owner's |
| P348's own changes | The two model fixes + the three gates — re-read | Sound (no regression) | Carried |
| The standing loop | zero-filing **20/20 exit 0**; the browser probe **8/8**; the live harness **46/1/47 exit 1** (the one failure the registered mirror-side F-05 row); the mobile nav **12/12, zero page errors** (the mirror's web tier recovered — the P348 throttling was transient); vitest **195/1565** with the coverage ratchet green at the P347 floors; tsc 0; eslint 0 | Verified (every run executed this wave) | The baseline holds |
| The register rows | F-05, GSTA-02/03/06/07, F-04/GSTA-04/05/08, MFAA-01/02/04/05/07, F-06…F-12, the v1.2.110 family, M-01b | Re-validated at HEAD (the cited code unchanged; MFAA-05's and now GSTA-01's baselines landed) | REGISTERED (unchanged) |

## 3. Waves

### Wave A — the fresh audit (DONE, Verified)

§2's ledger: P348's changes sound; the standing loop fully green; MFAA-06's mechanics verified end-to-end; GSTA-01's fact extracted from the IRAS e-Tax Guide itself.

### Wave B — MFAA-06 closed (TDD)

- **B1 — the RED gate:** `tests/security/test_inactive_user_sessions_p349.py` — (1) a deactivated user's refresh token is REFUSED with the typed refusal and the presented token blacklisted (the pre-fix shape rotates); (2) the passkey login finish for a deactivated user is refused typed (the pre-fix shape mints); (3) the step-up finish is NOT gated (the P197 doctrine — the access TTL bounds it); (4) an active user's rotation and finish are byte-identical (the inertness row).
- **B2 — the fix:** `auth_service.py`'s rotation — the `is_active` guard at the top of the `user_row is not None` block (the forced-reset arm's shape: `refresh.blacklist()` guarded, `logger.warning`, the typed `ValidationError`); `webauthn_service.py`'s finish — the re-check inside the login/passwordless branch, before the mint (the begin's own refusal text, the no-enumeration copy).

### Wave C — the GSTA-01 fact baseline

`docs/GSTA01_BOX_LABEL_FACTS_P349.md`: the sources (the e-Tax Guide's edition, publication date, revision-history rows), the current form's full box list, the LedgerSG-current → IRAS-current mapping table, and the ruling question stated precisely (a relabel is a stored-label + API + UI change across the F5/F7 surfaces; the arithmetic is untouched).

### Wave D — corpus re-pin + documents + delivery

The manifest to P349 / session_703 / the observed figures; the surfaces the gates name; CHANGELOG 3.170.0; the version cells; `docs/session_703.md`; `worklog.md`; the dev-sandbox skill addendum; a screenshot set from the local stack; the commit on `main` + the push via the SSH wrapper; the completion email.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Wave A — the fresh audit (P348's changes, the standing loop, MFAA-06's mechanics, GSTA-01's fact) | DONE (§2) |
| 2 | Wave B1 — the RED gate (4 rows) | DONE |
| 3 | Wave B2 — the two guards → GREEN | DONE |
| 4 | Wave C — the GSTA-01 fact baseline document | DONE |
| 5 | Wave D — the corpus re-pin, the documents, the screenshots, the commit + push + email | DONE |
| 6 | F-05; GSTA-02/03/06/07; F-04/GSTA-04/05/08; MFAA-01/02/04/05/07; F-06…F-12; the v1.2.110 family; M-01b; a live Docker boot | REGISTERED — owner rulings (unchanged; GSTA-01's fact now landed for its ruling) |

## 5. Gates recorded this wave

Recorded in `docs/session_703.md` (the **Gates** paragraph): the backend zero-skip run on the frozen tree, the vitest run with the coverage ratchet, the live audit scripts against the mirror, the mobile-nav 12/12, and the corpus gates after the re-pin.
