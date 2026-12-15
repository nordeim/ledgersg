# ruff: noqa: E501
"""P220 corpus bump — backend 3822 → 3829 (+8), badge 5222 → 5229;
schema-version pins v1.2.65 → v1.2.66."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3829, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P220_TAIL = (
    "the MFA resolver EXECUTE-hygiene + argument-binding wave — the four "
    "2026-12-15 audit reports' LSG-L02 row (report 4's defence-in-depth "
    "finding, held REGISTERED since P216) closed TDD-first with schema rung "
    "v1.2.66: core.resolve_enforced_mfa_bindings(p_user_id) never trusted "
    "app.current_user_id — the WHERE gains the GUC-binding arm (a non-NULL "
    "GUC that MISMATCHES the argument answers the EMPTY set, never an "
    "error; a NULL GUC keeps the argument path — the trusted-caller "
    "contract for the operator/CLI consult); the function-specific "
    "REVOKE-from-PUBLIC + GRANT-to-app pair lands after the §15 blanket "
    "grant (the live DB showed PUBLIC holding EXECUTE under the blanket); "
    "the comment re-worded to the enforced truth (the GUC-matching "
    "caller's own bindings); the standing gate "
    "tests/security/test_mfa_resolver_execute_binding_p220.py (8 rows — "
    "the mismatched-argument truth rows, the matching + NULL-GUC controls, "
    "the EXECUTE-posture rows, the schema-file pins); the p207/p214 "
    "version pins re-aimed in-step; FUNCTION ONLY — the census HOLDS at "
    "42/141 (the P134/P207 precedent); the dev/demo posture family "
    "IGNORED per the owner's standing instruction"
)

P220_NOTE = (
    "P220 moved backend 3822 \u2192 3829 (+8 " + P220_TAIL + "); vitest holds "
    "at 1314; e2e holds at 86; the schema version moves v1.2.65 \u2192 "
    "v1.2.66. Badge 5222 \u2192 5229. "
)


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if "note" in m and not m["note"].startswith("P220 moved"):
        m["note"] = P220_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-15"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(REPO / "README.md", [
        ("tests-5222%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203822%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,222 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3822 backend +", f"({BACKEND} backend +"),
        ("3822 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3822 passing", f"| **Backend Suite** | {BACKEND} passing"),
    ])
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P219: pytest 3822", f"At P220: pytest {BACKEND}")
        s = s.replace("badge 5222", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3822 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3822 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,222 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,222**", f"| **Total Passing** | **{BADGE:,}**")
        s = s.replace("schema v1.2.65", "schema v1.2.66")
        s = s.replace("v1.2.65", "v1.2.66")
        f.write_text(s)
    _swap(REPO / "CLAUDE.md", [
        ("**3822 tests passing", f"**{BACKEND} tests passing"),
    ])
    _swap(REPO / "apps" / "backend" / "README.md", [
        ("**Test Count**: 3822 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    _swap(REPO / "docs" / "DEPLOYMENT.md", [
        ("3822 passed", f"{BACKEND} passed"),
        ("v1.2.65", "v1.2.66"),
    ])
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3822 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3822 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
        ("v1.2.65", "v1.2.66"),
    ])
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3822/3822**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3822 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3822 ·", f"backend {BACKEND} ·")
    s = s.replace("3822", f"{BACKEND}")
    s = s.replace("v1.2.65", "v1.2.66")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(REPO / "docker" / "README.md", [
        ("backend **3822 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3822 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3822/1314/86**, badge 5222",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3822/1314/86** (badge 5222)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("3822/1314/86 at schema v1.2.65", f"{BACKEND}/1314/86 at schema v1.2.66"),
        ("Expected suite totals: backend **3822 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
        ("v1.2.65", "v1.2.66"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3822 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3822)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3822", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3822/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
        ("v1.2.65", "v1.2.66"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3822/1314/86 (badge 5222)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
        ("v1.2.65", "v1.2.66"),
    ])
    _swap(REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md", [
        ("pytest **3822/3822**", f"pytest **{BACKEND}/{BACKEND}**"),
        ("Manifest for the validated tree: pytest **3822**",
         f"Manifest for the validated tree: pytest **{BACKEND}**"),
        ("# → 3821 passed + this 1 = 3822/3822",
         f"# → {BACKEND - 1} passed + this 1 = {BACKEND}/{BACKEND}"),
        ("v1.2.65", "v1.2.66"),
    ])
    s = (REPO / "docs" / "ledgersg_poster.html").read_text()
    s = s.replace("backend 3822 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5222.",
                  f"backend {BACKEND} · web 1314 · e2e 86 (15 always + 71 gated) · badge {BADGE}.")
    s = s.replace('data-n="5222" data-final="5,222"', f'data-n="{BADGE}" data-final="{BADGE:,}"')
    s = s.replace(">5,222</b><span class=\"sr-only\">5,222</span>",
                  f">{BADGE:,}</b><span class=\"sr-only\">{BADGE:,}</span>")
    s = s.replace("RLS multi-tenancy and 5,222 gate-pinned tests",
                  f"RLS multi-tenancy and {BADGE:,} gate-pinned tests")
    s = s.replace("Figures as of sprint P219 · schema v1.2.65 · manifest 2026-12-15",
                  "Figures as of sprint P220 · schema v1.2.66 · manifest 2026-12-15")
    s = s.replace("REMEDIATION_PLAN_2026-12-15_P219.md", "REMEDIATION_PLAN_2026-12-15_P220.md")
    s = s.replace("latest P219", "latest P220")
    s = s.replace("remediation plan (P219)", "remediation plan (P220)")
    (REPO / "docs" / "ledgersg_poster.html").write_text(s)
    print(f"surfaces re-aimed: {BACKEND}/{BADGE} @ v1.2.66")


if __name__ == "__main__":
    main()
