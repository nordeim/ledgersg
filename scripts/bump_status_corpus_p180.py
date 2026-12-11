#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P180 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P180 suite counts: backend 3063 UNCHANGED (no backend
change this cycle), web_unit 1119 -> 1189 (+70 the P180
coverage-ratchet tier-test batch [the F-2 standing-red repair, the
register's head: five new test files + the sixth inside the lib tier —
the webauthn.ts suite 18 rows (the WebAuthn ceremony seam, the
dilution's biggest source at 3.3%: the base64url codec round-trip +
the pad-normalization branches, both parse directions with the
displayName fallback + the empty exclude/allow defaults, the
webAuthnAvailable probe's three arms, both serialized ceremonies with
the getTransports fallback + the null-credential typed throws); the
utils.ts suite 17 rows (the shared UI primitives at 7.1%: cn's
conflict resolution + falsy filtering, formatCurrency's
number/string/NaN/decimals/negative arms, formatDate's
string/Date/invalid/options arms, generateId's prefix + uniqueness,
debounce's trailing-only call + the rapid-call reset); the
api-client-endpoints-completion suite 11 rows (the six never-called
factory families + the banking transaction tail, each URL pinned —
the alignment convention); the api-client-query-client suite 11 rows
(the retry predicate's 401/403 carve-out + the generic budget, the
retryDelay curve with the 30s cap, the cache posture, the mutations
onError hook's ApiError-vs-generic split); the providers-index suite
3 rows (the Providers composition root at 0%: the children render, the
auth context defined inside, the Toaster's viewport in the tree, the
useAuth re-export identity); the auth-provider-completion suite 10
rows (login's totp_code branching + the session setup, logout's
teardown both ways, hasPermission's three rows, the useAuth
outside-provider throw, switchOrg's unknown-id no-op,
refreshOrganisations' org-less recovery, register's org-less
honest state)]), e2e 86 UNCHANGED; the web file count 138 -> 144 (six
new test files). badge_total computed here, never hand-typed (the P84
doctrine). The README's Frontend Unit Tests row carried the P140-era
stale "1000 passing (122 files)" — sprint-old drift the corpus gates
never pinned; this bump repairs it to the measured truth (the AUD-12
doc-drift class). The coverage gate itself moves RED -> GREEN with
the floors UNCHANGED (the src/lib tier 68.04 -> 90.37 statements, the
src/providers tier 60 -> 95.45; the F-2 record's own decision
contract honoured: tier tests, never a silent lowering).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3063, 1189, 86
FILES = 144
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3063, "web": 1119, "e2e": 86, "badge": 4268, "files": 138}

MANIFEST = REPO / "scripts" / "status_manifest.json"


def sub_both_forms(text: str, old: str, new: str) -> str:
    """Replace BOTH the comma-form and the plain form of a total (the
    P152/P153 lesson), then restore the comma form on the canonical
    bolded-phrase surfaces (the P154 algorithm verbatim)."""
    out = text
    old = str(old).replace(",", "")
    plain_new = str(new).replace(",", "")
    for form in (f"{int(old):,}", old):
        out = out.replace(form, plain_new)
    out = out.replace(
        f"**{plain_new} tests passing**", f"**{int(plain_new):,} tests passing**"
    )
    return out


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    p180_note = (
        "P180 moved web_unit 1119 → 1189 (+70 the frontend coverage-ratchet "
        "standing-red repair [the F-2 register head, confirmed by execution: "
        "vitest run --coverage failed the src/lib per-glob floor statements "
        "68.04 < 75 and branches 73.86 < 80 and all four src/providers "
        "floors 60/56/51.92/59.4 vs 63/63/58/62 — the thresholds were last "
        "measured at the P65-era 94-file surface while the suite grew to 138 "
        "files; the four dilution sources were real production surfaces with "
        "zero or near-zero tests: webauthn.ts 3.3% (the passkey ceremony "
        "seam), utils.ts 7.1%, providers/index.tsx 0%, api-client.ts 68.7% "
        "with the endpoints factories + the queryClient callbacks "
        "uncovered, auth-provider.tsx 60.6%] — the repair is TIER TESTS, the "
        "floors UNCHANGED [the P65 floor(measured) convention exists for a "
        "changed-surface re-measurement, never a dilution lowering; the "
        "P68 downward precedent is file-DELETION only]: five new suites + "
        "the sixth leg (webauthn 18 rows: the codec round-trip + the "
        "pad-normalization branches, both parse directions, the "
        "availability probe, both serialized ceremonies; utils 17 rows: "
        "cn/formatCurrency/formatDate/generateId/debounce; the endpoints "
        "completion 11 rows: the six never-called factory families + the "
        "banking tail, every URL pinned; the queryClient callbacks 11 rows: "
        "the retry predicate's 401/403 carve-out + the budget + the "
        "retryDelay cap + the onError split; the providers index 3 rows: "
        "the composition root renders children + the auth context + the "
        "Toaster; the auth-provider completion 10 rows: the login "
        "totp_code branching, the logout teardown both ways, "
        "hasPermission, the useAuth throw, the switchOrg no-op, "
        "refreshOrganisations' recovery, register's org-less truth) — the "
        "coverage gate GREEN: src/lib 68.04 → 90.37 statements / 73.86 → "
        "93.96 branches, src/providers 60 → 95.45, the whole-suite floor "
        "holds; the file count 138 → 144), backend 3063 unchanged, e2e 86 "
        "unchanged. The README's Frontend Unit Tests row carried the "
        "P140-era stale 1000/122-file counts — repaired in the same bump "
        "(the AUD-12 doc-drift class). "
    )
    if not m["note"].startswith("P180 moved web_unit"):
        m["note"] = p180_note + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-11",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    # 1. README.md — the badge surfaces + the honest Frontend-row repair
    p = REPO / "README.md"
    t = p.read_text()
    old_enc = (
        f"tests-{OLD['badge']}%20passing%20(backend%20{OLD['backend']}%20%C2%B7%20"
        f"web%20{OLD['web']}%20%C2%B7%20e2e%20{OLD['e2e']})"
    )
    new_enc = (
        f"tests-{BADGE}%20passing%20(backend%20{BACKEND}%20%C2%B7%20"
        f"web%20{WEB}%20%C2%B7%20e2e%20{E2E})"
    )
    assert old_enc in t, "the README badge anchor is missing"
    t = t.replace(old_enc, new_enc)
    t = sub_both_forms(t, OLD["badge"], str(BADGE))
    t = t.replace(
        f"({OLD['backend']} backend + {OLD['web']} frontend unit + {OLD['e2e']} e2e: 15 always + 71 backend-gated)",
        f"({BACKEND} backend + {WEB} frontend unit + {E2E} e2e: 15 always + 71 backend-gated)",
    )
    assert (
        f"({BACKEND} backend + {WEB} frontend unit + {E2E} e2e: 15 always + 71 backend-gated)"
        in t
    ), "the Test Suites intro must carry the new split"
    # the honest Frontend-row repair: the stale P140-era 1000/122 counts
    # (the row the corpus gates never pinned) move to the measured truth
    t = t.replace(
        "| **Frontend Unit Tests** | 1000 passing (122 files; +3 the P141 login forced-reset branch",
        f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files; +70 the P180 coverage-ratchet tier-test batch (the F-2 standing-red repair [the vitest --coverage gate was RED: the src/lib + src/providers per-glob floors sat above the measured 138-file surface — the four dilution sources carried zero or near-zero tests]; five new suites: the webauthn.ts ceremony seam 18 [the codec, both parse directions, the availability probe, both serialized ceremonies], the utils.ts primitives 17 [cn, formatCurrency, formatDate, generateId, debounce], the api-client endpoints completion 11 [the six never-called factory families + the banking tail, every URL pinned], the queryClient callbacks 11 [the 401/403 retry carve-out, the retryDelay cap, the onError split], the providers index 3 [the composition root], the auth-provider completion 10 [login's totp_code branch, the logout teardown, hasPermission, the useAuth throw, the switchOrg no-op, the refreshOrganisations recovery]; the coverage gate GREEN with the floors UNCHANGED — src/lib 68.04 → 90.37 statements, src/providers 60 → 95.45; the file count 138 → 144); +3 the P141 login forced-reset branch",
    )
    assert f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files" in t, (
        "the Frontend Unit row must carry the measured pair"
    )
    # the coverage-gate row: the standing-red moves green
    t = t.replace(
        "| **Frontend Coverage Gate** | thresholds at the measured floor | vitest --coverage | The honest ratchet (P10/M-13: the old 85% thresholds had never passed) | ⚠️ Standing red (P179 find: the src/lib + src/providers per-glob floors — last verified at the P65-era 94-file surface — sit above the current 138-file measured values; the tier debt is registered) |",
        "| **Frontend Coverage Gate** | thresholds at the measured floor | vitest --coverage | The honest ratchet (P10/M-13: the old 85% thresholds had never passed) | ✅ Green (P180: the F-2 standing-red repaired with TIER TESTS, the floors unchanged — the src/lib tier 68.04 → 90.37 statements, the src/providers tier 60 → 95.45; the four dilution sources [webauthn.ts 3.3%, utils.ts 7.1%, providers/index.tsx 0%, api-client.ts 68.7%] now carry real suites, the file count 138 → 144) |",
    )
    p.write_text(t)
    print("README.md: badge + intro + the Frontend-row + coverage-gate repaired")

    # 2. CLAUDE.md — the Frontend status row
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    t = t.replace(
        f"16 pages, {OLD['web']} unit + {E2E} e2e tests (15 always + 71 backend-gated",
        f"16 pages, {WEB} unit + {E2E} e2e tests (15 always + 71 backend-gated",
    )
    assert f"16 pages, {WEB} unit + {E2E} e2e tests (15 always + 71 backend-gated" in t, (
        "the CLAUDE frontend row must carry the new pair"
    )
    p.write_text(t)
    print("CLAUDE.md: Frontend row bumped")

    # 3. PAD — the Test Coverage row + the Test-Breakdown twin
    p = REPO / "Project_Architecture_Document.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {BACKEND} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    ).replace(
        f"**{OLD['badge']} Tests Passing** | {BACKEND} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    t = t.replace(
        f"| **Frontend Unit** | {OLD['web']} ({OLD['files']} files) |",
        f"| **Frontend Unit** | {WEB} ({FILES} files) |",
    )
    p.write_text(t)
    print("PAD: Test Coverage row + Test-Breakdown twin bumped")

    # 4. AGENTS.md — the Key-Metrics twin + the Test-Breakdown row
    p = REPO / "AGENTS.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {BACKEND} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    ).replace(
        f"**{OLD['badge']} Tests Passing** | {BACKEND} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    t = t.replace(
        f"| **Frontend Unit** | {OLD['web']} ({OLD['files']} files) |",
        f"| **Frontend Unit** | {WEB} ({FILES} files) |",
    )
    p.write_text(t)
    print("AGENTS.md: Key-Metrics twin + Test-Breakdown bumped")

    # 5. the z-sandbox mirror's expect-lines (the count-parity gate's
    #    own doctrine: the runner's + README's expected totals track
    #    THIS manifest).
    p = REPO / "docker" / "run_z_sandbox_tests.sh"
    t = p.read_text()
    t = t.replace(
        f"#   4. Runs the web suite ({OLD['web']}) from the image tree (/app — its",
        f"#   4. Runs the web suite ({WEB}) from the image tree (/app — its",
    )
    t = t.replace(
        f"#   backend pytest {BACKEND} passed · vitest {OLD['web']} passed · e2e {E2E} passed",
        f"#   backend pytest {BACKEND} passed · vitest {WEB} passed · e2e {E2E} passed",
    )
    t = t.replace(
        f'log "web suite — vitest from /app (expect {OLD["web"]} passed)"',
        f'log "web suite — vitest from /app (expect {WEB} passed)"',
    )
    p.write_text(t)
    print("docker/run_z_sandbox_tests.sh: expect-lines bumped")

    # 6. the docker README's expected-totals surfaces (the gated row +
    #    the per-suite expect header; the provenance row stays the
    #    dated historical record)
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Web unit (expect {OLD['web']} passed, {OLD['files']} files)",
        f"### Web unit (expect {WEB} passed, {FILES} files)",
    )
    t = t.replace(
        f"Expected suite totals: backend **{BACKEND} passed** · web **{OLD['web']}\npassed ({OLD['files']} files)** · e2e **{E2E} passed**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{WEB}\npassed ({FILES} files)** · e2e **{E2E} passed**",
    )
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces bumped")

    # 7. the poster — the badge + the stat-note counts
    p = REPO / "docs" / "ledgersg_poster.html"
    t = p.read_text()
    t = t.replace(
        f"backend {BACKEND} · web {OLD['web']} · e2e {E2E} (15 always + 71 gated) · badge {OLD['badge']}.",
        f"backend {BACKEND} · web {WEB} · e2e {E2E} (15 always + 71 gated) · badge {BADGE}.",
    )
    t = t.replace(
        f"{BACKEND:,} backend (pytest) · {OLD['web']:,} web (Vitest) · {E2E} end-to-end (Playwright: 15 always + 71 backend-gated)",
        f"{BACKEND:,} backend (pytest) · {WEB:,} web (Vitest) · {E2E} end-to-end (Playwright: 15 always + 71 backend-gated)",
    )
    t = t.replace(
        f'<b class="num" data-n="{OLD["badge"]}" data-final="{OLD["badge"]:,}"',
        f'<b class="num" data-n="{BADGE}" data-final="{BADGE:,}"',
    )
    p.write_text(t)
    print("poster: badge + stat-note bumped")


if __name__ == "__main__":
    main()
