# ruff: noqa: E501
"""P221 corpus bump — the HONEST arithmetic (the P220 lesson):
collected-count before + gate rows = collected-count after.
backend 3829 + 13 = 3842; badge 3842 + 1314 + 86 = 5242;
schema-version pins v1.2.66 -> v1.2.67 (the live-figure rows only)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3842, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P221_TAIL = (
    "the IGDS evidence-model wave — report 3 A3-M05 / report 2 M-03 / "
    "the register LSG-04 row, held since P217, validated open at source "
    "(igds_approved was a bare BooleanField — no reference, no date, no "
    "attestation, no audit emission, no honest label), closed TDD-first "
    "with schema rung v1.2.67 (ADD COLUMN ONLY x3 + one NOT VALID CHECK, "
    "the census HOLDS at 42/141): the approval evidence triple "
    "igds_approval_reference + igds_approval_date + igds_attestation_text; "
    "the settings PATCH requires the reference + a not-future date when "
    "the flag flips ON (IRAS requires Comptroller approval); the "
    "un-approval clears the triple; the toggle emits the typed critical "
    "audit rows (IGDS_APPROVAL_DECLARED / IGDS_APPROVAL_WITHDRAWN — the "
    "append_event whitelist gains core.organisation with the org-anchor "
    "special-case, the action vocabulary widened at all six re-apply "
    "sites); every read surface gains igds_verification = declared (the "
    "operator own claim labelled, declared not IRAS-verified); the "
    "standing gate tests/core/test_igds_evidence_p221.py (13 rows); the "
    "p207/p208 fixtures re-aimed in-step (the evidence-required contract); "
    "the dev/demo posture family IGNORED per the owner standing "
    "instruction"
)
P221_NOTE = "P221 moved backend 3829 \u2192 3842 (+13 " + P221_TAIL + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.66 \u2192 v1.2.67. Badge 5229 \u2192 5242. "


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P221 moved"):
        m["note"] = P221_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-15"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(REPO / "README.md", [
        ("tests-5229%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203829%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,229 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3829 backend +", f"({BACKEND} backend +"),
        ("3829 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3829 passing", f"| **Backend Suite** | {BACKEND} passing"),
        ("5,229 gate-pinned", f"{BADGE:,} gate-pinned"),
    ])
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P220: pytest 3829", f"At P221: pytest {BACKEND}")
        s = s.replace("badge 5229", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3829 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3829 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,229 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,229**", f"| **Total Passing** | **{BADGE:,}**")
        f.write_text(s)
    _swap(REPO / "CLAUDE.md", [
        ("**3829 tests passing", f"**{BACKEND} tests passing"),
        ("3829 backend tests", f"{BACKEND} backend tests"),
    ])
    _swap(REPO / "apps" / "backend" / "README.md", [
        ("**Test Count**: 3829 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    _swap(REPO / "apps" / "backend" / "TESTING.md", [
        ("**Test Count**: 3829", f"**Test Count**: {BACKEND}"),
    ])
    _swap(REPO / "docs" / "DEPLOYMENT.md", [
        ("3829 passed", f"{BACKEND} passed"),
        ("# expected (post-2026-12-14 P216): 3829 passed", f"# expected (post-2026-12-15 P221): {BACKEND} passed"),
    ])
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3829 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3829 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
    ])
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3829/3829**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3829 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3829 ·", f"backend {BACKEND} ·")
    s = s.replace("Readiness-gate numbers at this tree: pytest **3829/3829**",
                  f"Readiness-gate numbers at this tree: pytest **{BACKEND}/{BACKEND}**")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(REPO / "docker" / "README.md", [
        ("backend **3829 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3829 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3829/1314/86**, badge 5229",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3829/1314/86** (badge 5229)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("Expected suite totals: backend **3829 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
        ("3,829", f"{BACKEND:,}"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3829 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3829)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3829", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3829/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
        ("**3829/1314/86**", f"**{BACKEND}/1314/86**"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3829/1314/86 (badge 5229)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
    ])
    _swap(REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md", [
        ("pytest **3829/3829**", f"pytest **{BACKEND}/{BACKEND}**"),
        ("Manifest for the validated tree: pytest **3829**",
         f"Manifest for the validated tree: pytest **{BACKEND}**"),
        ("pytest **3829**", f"pytest **{BACKEND}**"),
    ])
    s = (REPO / "docs" / "ledgersg_poster.html").read_text()
    s = s.replace("backend 3829 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5229.",
                  f"backend {BACKEND} · web 1314 · e2e 86 (15 always + 71 gated) · badge {BADGE}.")
    s = s.replace('data-n="5229" data-final="5,229"', f'data-n="{BADGE}" data-final="{BADGE:,}"')
    s = s.replace(">5,229</b><span class=\"sr-only\">5,229</span>",
                  f">{BADGE:,}</b><span class=\"sr-only\">{BADGE:,}</span>")
    s = s.replace("RLS multi-tenancy and 5,229 gate-pinned tests",
                  f"RLS multi-tenancy and {BADGE:,} gate-pinned tests")
    (REPO / "docs" / "ledgersg_poster.html").write_text(s)
    print(f"surfaces re-aimed: {BACKEND}/{BADGE}")


if __name__ == "__main__":
    main()
