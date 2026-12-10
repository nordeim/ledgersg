#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P156 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P156 suite counts: backend 2765 (2734 + 20 the
partial-exemption completion suite [the aggregation split + the Reg-35
branch matrix + the incidental declaration endpoint + the disclosure +
the schema rung + the twin parity] + 11 the LPA proposal suite), web_unit
1057 (1052 + 5 the apportionment-card suite), e2e 86 UNCHANGED. badge_total computed here,
never hand-typed (the P84 doctrine). Both README total forms (the
comma-form and the plain form — the P152/P153 lesson) are replaced; the
badge URL goes FIRST (the P154 live catch).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 2765, 1057, 86
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 2734, "web": 1052, "e2e": 86, "badge": 3872}

MANIFEST = REPO / "scripts" / "status_manifest.json"


def sub_both_forms(text: str, old: str, new: str) -> str:
    """Replace BOTH the comma-form and the plain form of a total (the
    P152/P153 lesson: the batch must catch '3,836' and '3836'), then
    restore the comma form on the canonical bolded-phrase surfaces
    (the P154 algorithm verbatim)."""
    out = text
    old = str(old).replace(",", "")
    plain_new = str(new).replace(",", "")
    for form in (f"{int(old):,}", old):
        out = out.replace(form, plain_new)
    # the comma form of the new number on the canonical phrase
    out = out.replace(
        f"**{plain_new} tests passing**", f"**{int(plain_new):,} tests passing**"
    )
    return out


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    p156_note = (
        "P156 moved backend 2734 → 2765 (the partial-exemption completion "
        "[20 — the reg-33 split + the Reg-35 branch + the reg 29(3) "
        "incidental declaration + the disclosure + the twin parity] + the "
        "LPA proposal [11]), web 1052 → 1057 (the apportionment card [5]), "
        "e2e unchanged at 86. "
    )
    # idempotent: a re-run never duplicates the sprint's note prefix
    if not m["note"].startswith("P156 moved backend"):
        m["note"] = p156_note + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-09",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    # 1. README.md — the five surfaces
    p = REPO / "README.md"
    t = p.read_text()
    # the shields badge (percent-encoded) FIRST — the plain-form sweep
    # below would otherwise rewrite the number inside the URL before
    # the anchored replacement can find it (the P154 live catch)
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
    # the intro's per-suite split rides the same line as the total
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
    # the docker-gate line (the P154 lesson: the whole-test-gate count)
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

    # 4. DEPLOYMENT.md — the §7 expected-output comment (the P154-labeled
    # line becomes the P155 line: the current expectation + the sprint
    # parenthetical)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        f"# expected (post-2026-12-09 P155): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-09 P156): {BACKEND} passed, 0 failed, 0 skipped",
    )
    t = t.replace(
        f"{OLD['backend']} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
        f"{BACKEND} passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
    )
    p.write_text(t)
    print("DEPLOYMENT.md: expected-output comments bumped")


if __name__ == "__main__":
    main()
