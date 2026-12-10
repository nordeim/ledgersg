#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P178 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P178 suite counts: backend 3022 (3000 + 22 the P178 rows
[the lint-scripts gate-honesty repair 4 — the cycle's live find: the
Makefile's own third ruff target was standing-RED with 49 E501
violations across 11 scripts while the verification matrices claimed
"ruff 0 all three gates" (the sessions' third gate was the repo-root
DEFAULT profile, whose E4/E7/E9/F rule set excludes E501); the
gate-running row + the noqa-convention pin + the straggler-fold pin
+ the family-nonempty pin; the z-sandbox count parity 6 — the drift
detector: the mirror's expected totals must track
scripts/status_manifest.json (the runner's expect-lines + the
README's Expected-suite-totals row vs the manifest pair); the M-08
DB-CHECK rung 8 — schema v1.2.47 CONSTRAINT-ONLY: the FILED/AMENDED
record's Box 13 non-negativity pinned at the schema layer
(chk_box13_nonnegative, the P104 DO-block idempotence; the live-DB
belt-and-braces rows + the DRAFT compute-path guard); the F-7
WebAuthn step-up sid gate 4 — the TOTP arm's own contract: the
sid-less step_up finish answers the typed step_up_sid_missing
refusal BEFORE the challenge consumption, never a 200 whose window
the gate cannot honor]), web_unit 1119 (1118 + 1 the P178 row [the
StepUpPrompt's inline error surface renders the sid-less refusal's
re-login remedy — the refusalMessage seam]), e2e 86 UNCHANGED.
badge_total computed here, never hand-typed (the P84 doctrine). Both
README total forms replaced; the badge URL goes FIRST (the P154 live
catch). The AGENTS twin (Key-Metrics + Test-Breakdown, the p159
gate's catch) rides the same bump (the P173 extension). The file
count UNCHANGED at 138 (the P178 row landed in an EXISTING test
file).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3022, 1119, 86
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3000, "web": 1118, "e2e": 86, "badge": 4204}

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
    p178_note = (
        "P178 moved backend 3000 → 3022 (+22 the lint-scripts "
        "gate-honesty repair [the cycle's live find: the Makefile's "
        "own third ruff target — the closed-class selector including "
        "E501 over ../../scripts — was standing-RED with 49 "
        "violations across 11 repo scripts while the P176/P177 "
        "verification lines claimed 'ruff 0 all three gates'; the "
        "sessions' third gate was the repo-root DEFAULT profile "
        "(E4/E7/E9/F — E501 excluded); the pin rides the P160 "
        "gate-honesty suite's own subprocess shape] + the z-sandbox "
        "count-parity drift detector [the mirror's expected totals "
        "must track this manifest — the runner's expect-lines and "
        "the README's Expected-suite-totals row, three sprints "
        "stale at 2931/1075] + the M-08 DB-CHECK rung [schema "
        "v1.2.47 CONSTRAINT-ONLY: gst.return gains "
        "chk_box13_nonnegative — the FILED/AMENDED statutory "
        "record's Box 13 non-negativity, the belt-and-braces pin of "
        "the P146 filing gate] + the F-7 WebAuthn step-up sid gate "
        "[the TOTP arm's own contract: the sid-less step_up finish "
        "answers the typed step_up_sid_missing refusal before the "
        "challenge consumption — never a 200 whose window the gate "
        "cannot honor]), web 1118 → 1119 (+1 the StepUpPrompt's "
        "inline refusal surface renders the sid-less refusal's "
        "re-login remedy — the refusalMessage seam), e2e unchanged "
        "at 86. "
    )
    if not m["note"].startswith("P178 moved backend"):
        m["note"] = p178_note + m["note"]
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
        f"# expected (post-2026-12-11 P177): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-11 P178): {BACKEND} passed, 0 failed, 0 skipped",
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
    #    at 138: the P178 row landed in an EXISTING test file).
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
