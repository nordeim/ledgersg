# ruff: noqa: E501
"""P218 corpus bump — backend 3807 → 3816 (+9), badge 5207 → 5216."""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3816, 1314, 86
BADGE = BACKEND + WEB + E2E
OLD, OLD_BADGE = 3807, 5207
MANIFEST = REPO / "scripts" / "status_manifest.json"

P218_TAIL = (
    "the step-up scope-stamping + unlock-audit-atomicity wave — the four 2026-12-15 audit "
    "reports re-validated against the P217 remediated tree (56c4a9f2 pushed; the smoke matrix "
    "green on it + the mobile-nav family 13/13 live — the SIXTH consecutive live proof, NO "
    "TailwindCSS v4 bug); their two remaining actionable code-level residuals closed TDD-first: "
    "(1) the step-up scope-stamping completion (LSG-L01/LSG7-L01) — STEP_UP_STAMPED_SCOPES "
    "equals the WHOLE registry (the twelve): a window covers ONLY its own scope (one ceremony, "
    "one seam — the cross-scope walk the reports demonstrate is dead), an unstamped window "
    "covers NOTHING (the P202 doctrine extended registry-wide); the p218 gate pins the "
    "registry equality (a future scope joins BOTH frozensets or the gate fails); "
    "(2) the operator-unlock audit atomicity (LSG-L03) — the mfa_unlock_totp_device reset + "
    "its audit row land inside ONE transaction.atomic() with critical=True (the P126 contract "
    "the membership mutations ride: an unlock that cannot be audited does not happen); "
    "the standing gate tests/security/test_step_up_stamping_unlock_audit_p218.py (9 rows) pins "
    "both; the fallout re-aimed in-step (the ceremony helpers stamp their own seam's scope: "
    "p136/p146/p184/p190/p194/p139/p202); NO schema rung — v1.2.65 holds, the census holds at "
    "42/141; the dev/demo posture family IGNORED per the owner's standing instruction"
)

P218_NOTE = (
    "P218 moved backend 3807 \u2192 3816 (+9 " + P218_TAIL + "); vitest holds at 1314; "
    "e2e holds at 86. Badge 5207 \u2192 5216. "
)


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if "note" in m and not m["note"].startswith("P218 moved"):
        m["note"] = P218_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-15"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    # README: badge + row + expected-output
    _swap(REPO / "README.md", [
        ("tests-5207%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203807%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,207 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3807 backend +", f"({BACKEND} backend +"),
        ("3807 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3807 passing", f"| **Backend Suite** | {BACKEND} passing"),
    ])
    # AGENTS + PAD headers/rows
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P217: pytest 3807", f"At P218: pytest {BACKEND}")
        s = s.replace("badge 5207", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3807 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3807 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,207 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,207**", f"| **Total Passing** | **{BADGE:,}**")
        s = s.replace("3807 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = re.sub(r"\*\*3807 tests passing", f"**{BACKEND} tests passing", s)
        f.write_text(s)
    # CLAUDE row
    _swap(REPO / "CLAUDE.md", [
        ("**3807 tests passing", f"**{BACKEND} tests passing"),
    ])
    # TESTING.md
    _swap(REPO / "apps" / "backend" / "TESTING.md", [
        ("**Test Count**: 3807 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    # DEPLOYMENT §7
    _swap(REPO / "docs" / "DEPLOYMENT.md", [("3807 passed", f"{BACKEND} passed")])
    # API guide rows
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3807 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3807 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
    ])
    # sandbox skill
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3807/3807**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3807 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3807 ·", f"backend {BACKEND} ·")
    s = s.replace("3807", f"{BACKEND}")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    # docker family
    _swap(REPO / "docker" / "README.md", [
        ("backend **3807 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3807 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3807/1314/86**, badge 5207",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3807/1314/86** (badge 5207)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("3807/1314/86 at schema v1.2.65", f"{BACKEND}/1314/86 at schema v1.2.65"),
        ("Expected suite totals: backend **3807 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3807 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3807)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3807", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3807/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3807/1314/86 (badge 5207)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
    ])
    # hostinger skill
    _swap(REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md", [
        ("pytest **3807/3807**", f"pytest **{BACKEND}/{BACKEND}**"),
        ("Manifest for the validated tree: pytest **3807**",
         f"Manifest for the validated tree: pytest **{BACKEND}**"),
        ("# → 3806 passed + this 1 = 3807/3807",
         f"# → {BACKEND - 1} passed + this 1 = {BACKEND}/{BACKEND}"),
    ])
    # poster: tile + prov + sprint register + figure line
    s = (REPO / "docs" / "ledgersg_poster.html").read_text()
    s = s.replace("backend 3807 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5207.",
                  f"backend {BACKEND} · web 1314 · e2e 86 (15 always + 71 gated) · badge {BADGE}.")
    s = s.replace('data-n="5207" data-final="5,207"', f'data-n="{BADGE}" data-final="{BADGE:,}"')
    s = s.replace(">5,207</b><span class=\"sr-only\">5,207</span>",
                  f">{BADGE:,}</b><span class=\"sr-only\">{BADGE:,}</span>")
    s = s.replace("RLS multi-tenancy and 5,207 gate-pinned tests",
                  f"RLS multi-tenancy and {BADGE:,} gate-pinned tests")
    s = s.replace("Figures as of sprint P217 · schema v1.2.65 · manifest 2026-12-15",
                  "Figures as of sprint P218 · schema v1.2.65 · manifest 2026-12-15")
    s = s.replace("REMEDIATION_PLAN_2026-12-15_P217.md", "REMEDIATION_PLAN_2026-12-15_P218.md")
    s = s.replace("latest P217", "latest P218")
    s = s.replace("remediation plan (P217)", "remediation plan (P218)")
    (REPO / "docs" / "ledgersg_poster.html").write_text(s)
    print(f"surfaces re-aimed: {BACKEND}/{BADGE}")


if __name__ == "__main__":
    main()
