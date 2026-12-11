#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P179 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P179 suite counts: backend 3063 (3022 + 41 the P179 rows
[the two 2026-12-11 audit reports' remediation: the passkey login
bypass 4 (AUD-01, HIGH — the enforcement never depends on the client's
payload); the GUC scope repair 3 (AUD-02/H-04 — set_config true, both
branches, the leak pinned by the R2 shape); the non-ASCII totp 2
(AUD-07 — the bytes compare, never the TypeError 500); the
staleness-basis repair 2 (AUD-05 — the gate reads the computation's
own COALESCE basis); the negative-box statutory repair 6 (H-01 — the
refusal narrows to Box 13 alone, the IRAS primary-source rule; the
P146 module re-pinned in-step); the breach-alert ordering 4 (H-05 —
the stamps land first, the notifications ride the calm doctrine); the
recovery-under-lock escape hatch 4 (AUD-03's reachable half — the
128-bit codes pass the device lock); the enrolment URL repair 3
(AUD-04 — the live route POST /api/v1/auth/mfa/); the amend step-up
seam 4 (AUD-09 — the fifth seam, the FILED→AMENDED transition gated);
the filing-reference boundary 3 (AUD-10 — a provided-but-blank
reference refuses typed); the reminder eligibility + clock 3 (M-04 +
L-01 — the accepted-membership conjunct + the service-clock fixtures);
the summary rounding 3 (M-06 — the explicit HALF_UP at the quantize
boundaries)] + the P146 module's re-pin row moving in-step), web_unit
1119 UNCHANGED (the P179 web edit re-pinned the enrolment message
string inside an EXISTING vitest row), e2e 86 UNCHANGED.
badge_total computed here, never hand-typed (the P84 doctrine). Both
README total forms replaced; the badge URL goes FIRST (the P154 live
catch). The AGENTS twin (Key-Metrics + Test-Breakdown, the p159 gate's
catch) rides the same bump (the P173 extension). The file count
UNCHANGED at 138. The z-sandbox mirror's expect-lines + the docker
README's Expected-suite-totals row ride the same bump (the P178
count-parity gate's own doctrine: the mirror's expected totals track
this manifest).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3063, 1119, 86
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3022, "web": 1119, "e2e": 86, "badge": 4227}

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
    p179_note = (
        "P179 moved backend 3022 → 3063 (+41 the two 2026-12-11 audit "
        "reports' remediation [the passkey login bypass AUD-01 (HIGH, "
        "verified by the audit's executed R1): the webauthn_required "
        "enforcement never depended on the client's payload — a "
        "passkey-only account + any non-empty totp_code minted tokens "
        "on the password alone; the not-totp_code conjunct is gone, "
        "pinned by the R1 row + the sibling-bypass row + the "
        "precedence row + the no-tokens row; the GUC scope repair "
        "AUD-02/H-04 (HIGH per report 2, the audit's executed R2): "
        "set_login_user_context's both branches move to set_config "
        "true — the transaction-scoped house pattern — so the "
        "pre-auth user id never survives the request on the pooled "
        "connection (the R2 leak row + the completed-login half + "
        "the source pin); the non-ASCII totp AUD-07 (LOW, the audit's "
        "executed R3): _matched_counter compares the encoded bytes — "
        "the typed invalid_totp refusal, never a TypeError 500, and "
        "the device failure counter keeps accounting; the staleness "
        "basis AUD-05 (MEDIUM): the filing staleness gate's document "
        "predicate moves to the computation's own COALESCE basis — "
        "the payment-allocation tax-point move into the period "
        "refuses the filing (the RED repro: the earlier-dated payment "
        "received before the compute, allocated after it); the "
        "negative-box statutory repair H-01 (HIGH, the IRAS "
        "primary-source re-verification: 'enter a minus (-) sign "
        "before the figure … negative amounts are not allowed in Box "
        "13 (Revenue)'): the hard refusal narrows to Box 13 alone "
        "(NON_NEGATIVE_BOX_FIELDS — the v1.2.47 DB rung's exact "
        "boundary); every other box files negative (the credit-note "
        "shape); the P146 module re-pinned in-step; the breach-alert "
        "ordering H-05 (HIGH): _alert_user's stamps land FIRST — the "
        "forced-reset flag never depends on SMTP/audit delivery (the "
        "email + audit calm guards, the broad-except freeze bumped "
        "50 → 52 in-step with the documented class); the "
        "recovery-under-lock escape hatch AUD-03's reachable half: "
        "the NEW-shape 128-bit recovery codes pass the locked device "
        "(the 32-hex space is unguessable — the lock guards the "
        "6-digit TOTP space); the enrolment URL AUD-04 (MEDIUM): the "
        "remedy points at the LIVE route POST /api/v1/auth/mfa/ (the "
        "404 /mfa/enroll/ gone; the three pins re-pinned in-step); "
        "the amend step-up seam AUD-09: the fifth seam — the "
        "FILED→AMENDED transition rides require_step_up with the sid "
        "threaded from the view (the file/pay template); the "
        "filing_reference boundary AUD-10: a provided-but-blank "
        "reference refuses typed at the service seam (the CLI/Celery "
        "caller's hole; the None default stays the P176 registered "
        "doctrine); the reminder eligibility M-04 + the service-clock "
        "fixtures L-01: the accepted-membership conjunct + the "
        "timezone.localdate() fixtures; the summary rounding M-06: "
        "the explicit HALF_UP at the summary + box-payload quantize "
        "boundaries (the ambient ROUND_HALF_EVEN no longer floors the "
        "exact-half cent)]), web 1119 unchanged (the web edit "
        "re-pinned the enrolment message string inside an existing "
        "vitest row), e2e unchanged at 86. "
    )
    if not m["note"].startswith("P179 moved backend"):
        m["note"] = p179_note + m["note"]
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

    # 1. README.md — the five surfaces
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
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped",
    )
    t = t.replace(
        f"{OLD['backend']} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
        f"{BACKEND} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
    )
    t = t.replace(
        f"the whole {OLD['backend']}-test gate, contained",
        f"the whole {BACKEND}-test gate, contained",
    )
    p.write_text(t)
    print("README.md: 5 surfaces bumped")

    # 2. CLAUDE.md — the Frontend status row (web UNCHANGED — the
    #    surface already carries the pair; verified for drift only)
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    assert f"{WEB} unit + {E2E} e2e tests (15 always + 71 backend-gated" in t, (
        "the CLAUDE frontend row must carry the (unchanged) web/e2e pair"
    )
    print("CLAUDE.md: Frontend row verified (web unchanged)")

    # 3. PAD — the Test Coverage row
    p = REPO / "Project_Architecture_Document.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {OLD['e2e']} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    ).replace(
        f"**{OLD['badge']} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {OLD['e2e']} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    p.write_text(t)
    print("PAD: Test Coverage row bumped")

    # 4. DEPLOYMENT.md — the §7 expected-output comment
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        f"# expected (post-2026-12-11 P178): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-11 P179): {BACKEND} passed, 0 failed, 0 skipped",
    )
    t = t.replace(
        f"{OLD['backend']} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
        f"{BACKEND} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
    )
    p.write_text(t)
    print("DEPLOYMENT.md: expected-output comments bumped")

    # 5. AGENTS.md — the Key-Metrics twin (the p159 gate's catch):
    #    the Test Coverage row + the Test-Breakdown table
    p = REPO / "AGENTS.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {OLD['e2e']} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    ).replace(
        f"**{OLD['badge']} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {OLD['e2e']} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    t = t.replace(
        f"| **Frontend Unit** | {OLD['web']} (138 files) |",
        f"| **Frontend Unit** | {WEB} (138 files) |",
    )
    t = t.replace(
        f"| **Backend (pytest)** | {OLD['backend']} passed / 0 skipped |",
        f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |",
    )
    p.write_text(t)
    print("AGENTS.md: Key-Metrics twin + Test-Breakdown bumped")

    # 6. the PAD's own Test-Breakdown twin (the file count UNCHANGED
    #    at 138: the P179 web edit landed inside an EXISTING test file).
    p = REPO / "Project_Architecture_Document.md"
    t = p.read_text()
    t = t.replace(
        f"| **Frontend Unit** | {OLD['web']} (138 files) |",
        f"| **Frontend Unit** | {WEB} (138 files) |",
    )
    t = t.replace(
        f"| **Backend (pytest)** | {OLD['backend']} passed / 0 skipped |",
        f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |",
    )
    p.write_text(t)
    print("PAD: Test-Breakdown twin bumped")

    # 7. the z-sandbox mirror's expect-lines (the P178 count-parity
    #    gate's own doctrine: the runner's + README's expected totals
    #    track THIS manifest).
    p = REPO / "docker" / "run_z_sandbox_tests.sh"
    t = p.read_text()
    t = t.replace(
        "#   3. Runs the backend suite (3022) from the MOUNTED tree",
        f"#   3. Runs the backend suite ({BACKEND}) from the MOUNTED tree",
    )
    t = t.replace(
        "#   backend pytest 3022 passed · vitest 1119 passed · e2e 86 passed",
        f"#   backend pytest {BACKEND} passed · vitest {WEB} passed · e2e {E2E} passed",
    )
    t = t.replace(
        'log "backend suite — pytest from /repo/apps/backend (expect 3022 passed)"',
        f'log "backend suite — pytest from /repo/apps/backend (expect {BACKEND} passed)"',
    )
    p.write_text(t)
    print("docker/run_z_sandbox_tests.sh: expect-lines bumped")

    # 8. the docker README's expected-totals surfaces (the gated row
    #    + the per-suite expect headers + the stat-note; the
    #    provenance row stays the dated historical record)
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Backend (expect {OLD['backend']} passed — the manifest's own count, see below)",
        f"### Backend (expect {BACKEND} passed — the manifest's own count, see below)",
    )
    t = t.replace(
        f"backend suite: {OLD['backend']} passed unchanged under the current manifest counts",
        f"backend suite: {BACKEND} passed unchanged under the current manifest counts",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']}\npassed",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{WEB}\npassed",
    )
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces bumped")


if __name__ == "__main__":
    main()
