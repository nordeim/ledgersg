#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P177 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P177 suite counts: backend 3000 (2991 + 9 the P177 rows
[the reminder-recipient RLS repair 4 — the live-find pair: the
source-order gate rows, the live-DB two-connection blindness+seam
pair, the honest-greeting row; the lister-default footgun rung 5 —
the schema-source pins, the live-DB bare-call default row, the
version family, the comment doctrine, the call-site inertness pin]),
web_unit 1118 (1107 + 11 the P177 rows [the enrolment-prompt
five-surface batch — the panel rows for the receive/make payment
forms, the reports pay flow, the audit-log export, the members
role-change; the acknowledge-retry mirror row; the five hook
toast-skip rows]), e2e 86 UNCHANGED. badge_total computed here, never
hand-typed (the P84 doctrine). Both README total forms replaced; the
badge URL goes FIRST (the P154 live catch). The AGENTS twin
(Key-Metrics + Test-Breakdown, the p159 gate's catch) rides the same
bump (the P173 extension). The file count UNCHANGED at 138 (the P177
rows landed in EXISTING test files).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3000, 1118, 86
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 2991, "web": 1107, "e2e": 86, "badge": 4184}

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
    p177_note = (
        "P177 moved backend 2991 → 3000 (+9 the reminder-recipient RLS "
        "repair [the cycle's live find: the P176 reminder flow's "
        "recipient query ran OUTSIDE the tenant_context window — "
        "RLS-blind under the app-role deployment, the I-04 flow "
        "dead-on-arrival in the contained stack; the source-order "
        "gate + the live-DB two-connection pair + the honest-greeting "
        "row] + the lister-default footgun rung [F-4, schema v1.2.46 "
        "FUNCTION-ONLY: p_active_only defaults FALSE — the all-orgs "
        "statutory semantics, the safe failure direction; the "
        "schema-source pins + the live-DB bare-call row + the version "
        "family]), web 1107 → 1118 (+11 the enrolment-prompt "
        "five-surface batch [the registered forward item: the typed "
        "mfa_enrolment_required refusal renders the persistent "
        "enrolment panel — the login-page P157 copy class — on the "
        "receive/make payment forms, the reports pay flow, the "
        "audit-log export and the members role-change; the "
        "acknowledge-retry mirror row; the five hook toast-skip rows "
        "— the panel IS the feedback]), e2e unchanged at 86. "
    )
    if not m["note"].startswith("P177 moved backend"):
        m["note"] = p177_note + m["note"]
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

    # 2. CLAUDE.md — the Frontend status row
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    assert f"{OLD['web']} unit + {OLD['e2e']} e2e tests (15 always + 71 backend-gated" in t
    t = t.replace(
        f"{OLD['web']} unit + {OLD['e2e']} e2e tests (15 always + 71 backend-gated",
        f"{WEB} unit + {E2E} e2e tests (15 always + 71 backend-gated",
    )
    p.write_text(t)
    print("CLAUDE.md: Frontend row bumped")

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
        f"# expected (post-2026-12-11 P176): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-11 P177): {BACKEND} passed, 0 failed, 0 skipped",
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
    #    at 138: the P177 rows landed in EXISTING test files).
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


if __name__ == "__main__":
    main()
