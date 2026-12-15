# ruff: noqa: E501
"""P219 corpus bump — backend 3816 → 3822 (+6), badge 5216 → 5222."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3822, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P219_TAIL = (
    "the retained-asset integrity-truth wave — the four 2026-12-15 audit reports "
    "re-validated a THIRD time against the P218 remediated tree (the smoke matrix "
    "green + the mobile-nav family 17/17 live — the seventh consecutive live proof, "
    "NO TailwindCSS v4 bug); the LAST actionable code-level residual closed TDD-"
    "first: the F8 retained-asset declaration's IntegrityError catch (report 4's "
    "LSG-L04 class + report 1's LSG7-L02 twin — gst/services/return_service.py) "
    "narrows to the NAMED violation alone (SQLSTATE 23505 + the DDL's own "
    "uq_retained_asset_description / the ORM-migration's "
    "retained_asset_return_id_description_key — both are the SAME declared "
    "UNIQUE(return_id, description)); every other integrity failure surfaces the "
    "honest typed retained_asset_refused refusal carrying the constraint's own "
    "text — never the misleading duplicate-description remedy, never the raw 500; "
    "the standing gate tests/gst/test_retained_asset_integrity_truth_p219.py (5 "
    "rows) pins the truth matrix + the narrowing helper's own contract; the P126 "
    "criticality family swept CLEAN at source (every privileged mutation critical, "
    "the observability rows deliberately fail-open — recorded so the next session "
    "does not re-derive it); NO schema rung — v1.2.65 holds, the census holds at "
    "42/141; the dev/demo posture family IGNORED per the owner's standing "
    "instruction"
)

P219_NOTE = (
    "P219 moved backend 3816 \u2192 3822 (+6 " + P219_TAIL + "); vitest holds at 1314; "
    "e2e holds at 86. Badge 5216 \u2192 5222. "
)


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if "note" in m and not m["note"].startswith("P219 moved"):
        m["note"] = P219_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-15"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(REPO / "README.md", [
        ("tests-5216%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203816%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,216 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3816 backend +", f"({BACKEND} backend +"),
        ("3816 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3816 passing", f"| **Backend Suite** | {BACKEND} passing"),
    ])
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P218: pytest 3816", f"At P219: pytest {BACKEND}")
        s = s.replace("badge 5216", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3816 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3816 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,216 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,216**", f"| **Total Passing** | **{BADGE:,}**")
        f.write_text(s)
    _swap(REPO / "CLAUDE.md", [
        ("**3816 tests passing", f"**{BACKEND} tests passing"),
    ])
    _swap(REPO / "apps" / "backend" / "TESTING.md", [
        ("**Test Count**: 3816 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    _swap(REPO / "docs" / "DEPLOYMENT.md", [("3816 passed", f"{BACKEND} passed")])
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3816 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3816 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
    ])
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3816/3816**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3816 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3816 ·", f"backend {BACKEND} ·")
    s = s.replace("3816", f"{BACKEND}")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(REPO / "docker" / "README.md", [
        ("backend **3816 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3816 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3816/1314/86**, badge 5216",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3816/1314/86** (badge 5216)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("3816/1314/86 at schema v1.2.65", f"{BACKEND}/1314/86 at schema v1.2.65"),
        ("Expected suite totals: backend **3816 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3816 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3816)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3816", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3816/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3816/1314/86 (badge 5216)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
    ])
    _swap(REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md", [
        ("pytest **3816/3816**", f"pytest **{BACKEND}/{BACKEND}**"),
        ("Manifest for the validated tree: pytest **3816**",
         f"Manifest for the validated tree: pytest **{BACKEND}**"),
        ("# → 3815 passed + this 1 = 3816/3816",
         f"# → {BACKEND - 1} passed + this 1 = {BACKEND}/{BACKEND}"),
    ])
    s = (REPO / "docs" / "ledgersg_poster.html").read_text()
    s = s.replace("backend 3816 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5216.",
                  f"backend {BACKEND} · web 1314 · e2e 86 (15 always + 71 gated) · badge {BADGE}.")
    s = s.replace('data-n="5216" data-final="5,216"', f'data-n="{BADGE}" data-final="{BADGE:,}"')
    s = s.replace(">5,216</b><span class=\"sr-only\">5,216</span>",
                  f">{BADGE:,}</b><span class=\"sr-only\">{BADGE:,}</span>")
    s = s.replace("RLS multi-tenancy and 5,216 gate-pinned tests",
                  f"RLS multi-tenancy and {BADGE:,} gate-pinned tests")
    s = s.replace("Figures as of sprint P218 · schema v1.2.65 · manifest 2026-12-15",
                  "Figures as of sprint P219 · schema v1.2.65 · manifest 2026-12-15")
    s = s.replace("REMEDIATION_PLAN_2026-12-15_P218.md", "REMEDIATION_PLAN_2026-12-15_P219.md")
    s = s.replace("latest P218", "latest P219")
    s = s.replace("remediation plan (P218)", "remediation plan (P219)")
    (REPO / "docs" / "ledgersg_poster.html").write_text(s)
    print(f"surfaces re-aimed: {BACKEND}/{BADGE}")


if __name__ == "__main__":
    main()
