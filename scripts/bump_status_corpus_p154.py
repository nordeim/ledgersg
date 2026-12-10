#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P154 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P154 suite counts: backend 2697 (2685 + 8 the claim-gate
suite + 4 the segregation suite), web_unit 1047 (1039 + 4 the
segregation-refusal dialog suite + 4 the register verify-gate suite),
e2e 86 UNCHANGED (the claim journey now walks the verification step —
the same 86 specs, the journey re-pinned). badge_total computed here,
never hand-typed (the P84 doctrine). Both README total forms (the
comma-form and the plain form — the P152/P153 lesson) are replaced.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 2697, 1047, 86
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 2685, "web": 1039, "e2e": 86, "badge": 3810}

MANIFEST = REPO / "scripts" / "status_manifest.json"


def sub_both_forms(text: str, old: str, new: str) -> str:
    """Replace BOTH the comma-form and the plain form of a total (the
    P152/P153 lesson: the batch must catch '3,810' and '3810')."""
    out = text
    old = str(old).replace(",", "")
    plain_new = str(new).replace(",", "")
    for form in (f"{int(old):,}", old):
        out = out.replace(form, plain_new)
    # the comma form of the new number
    out = out.replace(
        f"**{plain_new} tests passing**", f"**{int(plain_new):,} tests passing**"
    )
    return out


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    m.update({
        "backend": BACKEND,
        "web_unit": WEB,
        "e2e": E2E,
        "badge_total": BADGE,
        "generated_at": "2026-12-09",
        "note": (
            "P154 moved backend 2685 → 2697 (the email-verified claim gate [8] + "
            "the reviewer≠filer segregation gate [4]), web 1039 → 1047 (the "
            "segregation-refusal dialog suite [4] + the register verify-gate "
            "suite [4]), e2e unchanged at 86 (the P89 claim journey now walks "
            "the verification step). "
            + m["note"]
        ),
    })
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    # 1. README.md — the four surfaces
    p = REPO / "README.md"
    t = p.read_text()
    # the shields badge (percent-encoded) FIRST — the plain-form sweep
    # below would otherwise rewrite the number inside the URL before
    # the anchored replacement can find it (this session's live catch)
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
    t = t.replace(
        f"**{OLD['badge']} tests passing**",
        f"**{BADGE:,} tests passing**",
    ).replace(f"**{OLD['badge']:,} tests passing**", f"**{BADGE:,} tests passing**")
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped",
    )
    t = t.replace(
        f"{OLD['backend']} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
        f"{BACKEND} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
    )
    p.write_text(t)
    print("README.md: 4 surfaces bumped")

    # 2. CLAUDE.md — the Frontend status row
    p = REPO / "CLAUDE.md"
    t = p.read_text()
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
        f"{OLD['backend']} passed, 0 failed, 0 skipped",
        f"{BACKEND} passed, 0 failed, 0 skipped",
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected-output bumped")


if __name__ == "__main__":
    main()
