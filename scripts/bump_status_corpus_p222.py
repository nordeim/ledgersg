# ruff: noqa: E501
"""P222 corpus bump — the honest arithmetic: 3842 + 11 = 3853;
badge 3853 + 1314 + 86 = 5253. No schema-version change (no rung —
the comma fix + the doctrine comment are file-internal)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3853, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P222_TAIL = (
    "the missing-comma regression-gate wave — the external mirror-"
    "refresh finding (docs/external_test_discovered_bug_with_fix_"
    "for_review_and_validation.md, bug #4) closed with the standing "
    "gate its own regression-shape demand prescribed: "
    "tests/security/test_audit_vocab_live_census_p222.py (11 rows — "
    "the adjacent-literal scanner over the seven vocabulary blocks, "
    "the live pg_get_constraintdef word-for-word census [both IGDS "
    "words as separate entries, the device-lock word, the "
    "count-parity + no-merged-word arms], the file/live set parity, "
    "the doctrine pin, the planted-literal control). THE GATE FOUND "
    "REAL MATERIAL: the owner ea8dde5f fix closed the FINAL block's "
    "comma, but SIX MORE latent sites of the same class persisted in "
    "blocks 2-7 (the intermediate ALTER ADD CONSTRAINT re-derives, "
    "executed standalone on any re-apply — every MFA_DEVICE_LOCKED / "
    "IGDS_APPROVAL_WITHDRAWN emit would CHECK-fail on those paths) — "
    "all six closed this wave, both live DBs re-applied (39 words, 0 "
    "merged), the P222 doctrine row landed beside the v1.2.67 rung"
)
P222_NOTE = "P222 moved backend 3842 \u2192 3853 (+11 " + P222_TAIL + "). Vitest holds at 1314; e2e holds at 86; the schema version HOLDS at v1.2.67 (no rung — the comma fix is file-internal). Badge 5242 \u2192 5253. "


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P222 moved"):
        m["note"] = P222_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-15"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(REPO / "README.md", [
        ("tests-5242%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203842%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,242 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3842 backend +", f"({BACKEND} backend +"),
        ("3842 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3842 passing", f"| **Backend Suite** | {BACKEND} passing"),
        ("5,242 gate-pinned", f"{BADGE:,} gate-pinned"),
    ])
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P221: pytest 3842", f"At P222: pytest {BACKEND}")
        s = s.replace("badge 5242", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3842 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3842 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,242 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,242**", f"| **Total Passing** | **{BADGE:,}**")
        f.write_text(s)
    _swap(REPO / "CLAUDE.md", [
        ("**3842 tests passing", f"**{BACKEND} tests passing"),
        ("3842 backend tests", f"{BACKEND} backend tests"),
    ])
    _swap(REPO / "apps" / "backend" / "README.md", [
        ("**Test Count**: 3842 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    _swap(REPO / "apps" / "backend" / "TESTING.md", [
        ("**Test Count**: 3842", f"**Test Count**: {BACKEND}"),
    ])
    _swap(REPO / "docs" / "DEPLOYMENT.md", [
        ("3842 passed", f"{BACKEND} passed"),
        ("# expected (post-2026-12-15 P221): 3842 passed", f"# expected (post-2026-12-15 P222): {BACKEND} passed"),
    ])
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3842 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3842 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
    ])
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3842/3842**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3842 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3842 ·", f"backend {BACKEND} ·")
    s = s.replace("Readiness-gate numbers at this tree: pytest **3842/3842**",
                  f"Readiness-gate numbers at this tree: pytest **{BACKEND}/{BACKEND}**")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(REPO / "docker" / "README.md", [
        ("backend **3842 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3842 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3842/1314/86**, badge 5242",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3842/1314/86** (badge 5242)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("Expected suite totals: backend **3842 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3842 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3842)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3842", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3842/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
        ("**3842/1314/86**", f"**{BACKEND}/1314/86**"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3842/1314/86 (badge 5242)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
    ])
    _swap(REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md", [
        ("pytest **3842/3842**", f"pytest **{BACKEND}/{BACKEND}**"),
        ("Manifest for the validated tree: pytest **3842**",
         f"Manifest for the validated tree: pytest **{BACKEND}**"),
        ("pytest **3842**", f"pytest **{BACKEND}**"),
        ("# → 3841 passed + this 1 = 3842/3842", f"# → 3852 passed + this 1 = {BACKEND}/{BACKEND}"),
    ])
    s = (REPO / "docs" / "ledgersg_poster.html").read_text()
    s = s.replace("backend 3842 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5242.",
                  f"backend {BACKEND} · web 1314 · e2e 86 (15 always + 71 gated) · badge {BADGE}.")
    s = s.replace('data-n="5242" data-final="5,242"', f'data-n="{BADGE}" data-final="{BADGE:,}"')
    s = s.replace(">5,242</b><span class=\"sr-only\">5,242</span>",
                  f">{BADGE:,}</b><span class=\"sr-only\">{BADGE:,}</span>")
    s = s.replace("RLS multi-tenancy and 5,242 gate-pinned tests",
                  f"RLS multi-tenancy and {BADGE:,} gate-pinned tests")
    s = s.replace("Figures as of sprint P221 · schema v1.2.67 · manifest 2026-12-15",
                  "Figures as of sprint P222 · schema v1.2.67 · manifest 2026-12-15")
    s = s.replace("REMEDIATION_PLAN_2026-12-15_P221.md", "REMEDIATION_PLAN_2026-12-15_P222.md")
    s = s.replace("latest P221", "latest P222")
    s = s.replace("remediation plan (P221)", "remediation plan (P222)")
    (REPO / "docs" / "ledgersg_poster.html").write_text(s)
    print(f"surfaces re-aimed: {BACKEND}/{BADGE}")


if __name__ == "__main__":
    main()
