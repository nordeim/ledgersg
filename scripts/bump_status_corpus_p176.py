#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P176 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P176 suite counts: backend 2991 (2969 + 22 the P176 rows
[the filing-due reminder suite 12 — the D-14/D-3/first-overdue
milestone rows, the non-milestone quiet, the FILED/AMENDED exclusion,
the deactivated-org all-orgs pin, the discovery source pin, the
no-filer observability row, the milestone-set doctrine pin, the task
delegation + the seeder row + the template row; the beat auto-seed
static gates 6; the filing-reference API rows 4]), web_unit 1107 (1092
+ 15 the P176 rows [the banking 409-acknowledge retry matrix 8 — both
forms: the typed-403 acknowledge re-arm, the verified-retry 409
surface, the duplicate-Alert gate + the honest-guard row; the filing
dialog required-reference rows 3; the unconfirmed-chip rows 2; the
audit-log export generic-error rows 2]), e2e 86 UNCHANGED. badge_total
computed here, never hand-typed (the P84 doctrine). Both README total
forms replaced; the badge URL goes FIRST (the P154 live catch). The
AGENTS twin (Key-Metrics + Test-Breakdown, the p159 gate's catch)
rides the same bump (the P173 extension). The file count UNCHANGED at
138 (the P176 rows landed in EXISTING test files).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 2991, 1107, 86
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 2969, "web": 1092, "e2e": 86, "badge": 4147}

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
    p176_note = (
        "P176 moved backend 2969 → 2991 (+22 the filing-due reminder "
        "flow [audit 2's I-04 — the milestone-day sweep: D-14/D-3/"
        "first-overdue, the stateless dedup, the all-orgs FALSE "
        "discovery, the filing-capable recipients, the beat row] + the "
        "beat auto-seed static gates [NEW-7 — the compose api/beat "
        "entrypoint hooks + the /repo-scripts mounts + the health "
        "probe] + the filing-reference statutory pair [audit 1's H-03 "
        "residual — the API boundary requires the myTax "
        "acknowledgement]), web 1092 → 1107 (+15 the banking "
        "409-acknowledge retry matrix [the P175 blast-radius fix: the "
        "typed-403 acknowledge re-arm, the verified-retry 409 surface, "
        "the duplicate-Alert gate — both forms] + the required-"
        "reference dialog rows + the unconfirmed-chip rows + the "
        "audit-export generic-error rows), e2e unchanged at 86. "
    )
    if not m["note"].startswith("P176 moved backend"):
        m["note"] = p176_note + m["note"]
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
        f"# expected (post-2026-12-10 P175): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-11 P176): {BACKEND} passed, 0 failed, 0 skipped",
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
    #    at 138: the P176 rows landed in EXISTING test files).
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
