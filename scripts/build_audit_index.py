#!/usr/bin/env python3
"""P286/G3 — generate docs/AUDIT_INDEX.md (the rolling register of the
independent audit reports; report 3's I02 discoverability answer).

Extracts each report's focus line (line 3, the `### Focus:` heading)
and its date/sequence from the filename, then emits the register with
the remediation-plan cross-reference where one exists.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOCS = REPO / "docs"

# the wave-by-plan map (the plans that consumed each report batch —
# the worklog's own record)
PLAN_MAP: dict[str, str] = {
    "2026-12-09": "P218–P220 (docs/REMEDIATION_PLAN_2026-12-11_P218.md family)",
    "2026-12-11": "P221–P224 (docs/REMEDIATION_PLAN_2026-12-11_P221.md family)",
    "2026-12-12": "P226–P231 (docs/REMEDIATION_PLAN_2026-12-12_P226.md family)",
    "2026-12-13": "P232–P235 (docs/REMEDIATION_PLAN_2026-12-13_P232.md family)",
    "2026-12-14": "P236–P240 (docs/REMEDIATION_PLAN_2026-12-14_P236.md family)",
    "2026-12-15": "P242–P246 (docs/REMEDIATION_PLAN_2026-12-15_P242.md family)",
    "2026-12-16": "P248–P251 (docs/REMEDIATION_PLAN_2026-12-16_P248.md family)",
    "2026-12-17": "P253–P256 (docs/REMEDIATION_PLAN_2026-12-17_P253.md family)",
    "2026-12-18": "P258–P262 (docs/REMEDIATION_PLAN_2026-12-18_P258.md family)",
    "2026-12-19": "P264–P270 (docs/REMEDIATION_PLAN_2026-12-19_P264.md family)",
    "2026-12-20": "P272–P281 (docs/REMEDIATION_PLAN_2026-12-20_P272.md … _P281.md)",
    # P327 (the register's own discoverability closure — the re-run the
    # builder's header itself documents, five report batches after the
    # P286 re-pin): the four new date families, each named per the
    # worklog's own consumption records. The 2026-12-25 plans (P298–P305)
    # consumed the standing mandate — no report files landed that day,
    # so no PLAN_MAP entry is needed for it.
    "2027-01-02": (
        "P346 (docs/REMEDIATION_PLAN_2027-01-02_P346.md) + P347 "
        "(docs/REMEDIATION_PLAN_2027-01-02_P347.md — the orphan closure) + "
        "P348 (docs/REMEDIATION_PLAN_2027-01-02_P348.md — the self-audit: "
        "M-05's class completion, the MFAA-05 triage baseline, F-10 verified "
        "fixed at HEAD) + P349 (docs/REMEDIATION_PLAN_2027-01-02_P349.md — "
        "MFAA-06 closed, GSTA-01's statutory fact landed) + P350 "
        "(docs/REMEDIATION_PLAN_2027-01-02_P350.md — MFAA-04 and "
        "MFAA-01 closed test-first, MFAA-02 dispositioned by design, "
        "MFAA-07's CHECK-rung proposal annexed) + P351 "
        "(docs/REMEDIATION_PLAN_2027-01-02_P351.md — the contained-stack "
        "MFA enrolment closure + MFAA-09's docstring truth fix) + P352 "
        "(docs/REMEDIATION_PLAN_2027-01-02_P352.md — the GSTA-02 "
        "ruling baseline: docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md) + "
        "P353 (docs/REMEDIATION_PLAN_2027-01-02_P353.md — the GSTA-03 "
        "ruling baseline: docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md)"
    ),
    # P347 (the orphan-closure wave): the three date families whose rows
    # carried EMPTY "Consumed by" cells — P336/P340 had consumed most of
    # their rows, but no PLAN_MAP entry existed for the dates; P347
    # closes the five remaining orphans (M-05, C-01b, N-02, M-01b, L-03b)
    # and the map finally records the consumption.
    "2026-12-30": (
        "P336 (docs/REMEDIATION_PLAN_2026-12-31_P336.md — the four reports' "
        "validated register) + P347 (docs/REMEDIATION_PLAN_2027-01-02_P347.md "
        "— the orphan closure: L-03b the CORS netloc, by design)"
    ),
    "2026-12-31": (
        "P340 (docs/REMEDIATION_PLAN_2027-01-01_P340.md — the disposition "
        "record) + P347 (docs/REMEDIATION_PLAN_2027-01-02_P347.md — the "
        "orphan closure: M-05 the FK-action parity, C-01b the reporter mask)"
    ),
    "2027-01-01": (
        "P340 (docs/REMEDIATION_PLAN_2027-01-01_P340.md — the disposition "
        "record) + P347 (docs/REMEDIATION_PLAN_2027-01-02_P347.md — the "
        "orphan closure: N-02 the recovery tolerance scope)"
    ),
    "2026-12-23": "P294–P297 (docs/REMEDIATION_PLAN_2026-12-23_P294.md family)",
    "2026-12-26": "P306–P310 (docs/REMEDIATION_PLAN_2026-12-26_P306.md family)",
    "2026-12-27": "P311–P318 (docs/REMEDIATION_PLAN_2026-12-27_P311.md … _P318.md)",
    "2026-12-28": (
        "P319–P326 (docs/REMEDIATION_PLAN_2026-12-28_P319.md … "
        "the 2026-12-29 P324–P326 rows)"
    ),
    "2026-12-29": (
        "P330 (docs/REMEDIATION_PLAN_2026-12-30_P330.md — the five reports' "
        "validated register: H-02 below-direct GL, InvoiceNow RS/BCRS/bounded, "
        "the drill fail-closed, the MFA lanes, the decimal gate, the ORM "
        "child-FK parity, the recovery artefacts) + P347 "
        "(docs/REMEDIATION_PLAN_2027-01-02_P347.md — the 12-29_2 orphans: "
        "M-01b registered owner-side, L-03b the act() warnings closed)"
    ),
}


def main() -> None:
    reports = sorted(DOCS.glob("Independent_Code_Review_Audit_Report_*.md"))
    rows: list[str] = []
    for path in reports:
        m = re.match(
            r"Independent_Code_Review_Audit_Report_(\d{4}-\d{2}-\d{2})_(\d+)\.md",
            path.name,
        )
        if not m:
            continue
        date, seq = m.groups()
        text = path.read_text(encoding="utf-8")
        focus = ""
        for line in text.splitlines():
            # format 1: "### Focus: ..." heading
            if line.startswith("### Focus:"):
                focus = line.removeprefix("### Focus:").strip()
                break
            # format 2: "| **Focus** | ... |" table row
            m2 = re.match(r"\|\s*\*\*Focus\*\*\s*\|(.+)\|\s*$", line)
            if m2:
                focus = m2.group(1).strip()
                break
        if not focus:
            # format 3: the report's own H1 subtitle after the em dash
            h1 = next(
                (ln for ln in text.splitlines() if ln.startswith("# ")),
                "",
            )
            if "—" in h1:
                focus = h1.split("—", 1)[1].strip()
        if not focus:
            focus = "(focus line not found — see the report)"
        plan = PLAN_MAP.get(date, "")
        if date == "2026-12-21" and int(seq) > 4:
            plan = "P285 (docs/REMEDIATION_PLAN_2026-12-22_P285.md)"
        elif date == "2026-12-21":
            plan = "P282–P284 (docs/REMEDIATION_PLAN_2026-12-21_P282.md … _P284.md)"
        elif date == "2026-12-22":
            plan = "P285–P286 (docs/REMEDIATION_PLAN_2026-12-22_P285.md … _P286.md)"
        rows.append(
            f"| {date} | _{seq} | {focus} | {plan} |"
        )

    out = [
        "# The Independent Audit Reports — the rolling register",
        "",
        "> **P286/G3** (report 3's I02): the discoverability register —",
        "> 60+ independent audit reports landed since 2026-12-09 with no",
        "> index. Each row: the report's date + sequence, its focus line",
        "> (verbatim from the report's own heading), and the remediation",
        "> wave family that consumed it (the worklog's own record). The",
        "> register is generated by `scripts/build_audit_index.py` —",
        "> re-run it when a new report batch lands.",
        "",
        # P327: the re-pin line carries the regenerating wave — the
        # index-truth gate (tests/security/test_audit_index_truth_p327.py)
        # pins both sides of the pair (the count and this line).
        f"**{len(rows)} reports** · last re-pinned 2027-01-02 (P353).",
        "",
        "| Date | Seq | Focus (the report's own line) | Consumed by |",
        "|---|---|---|---|",
        *rows,
        "",
        "## The register's own conventions",
        "",
        "- A report with an empty `Consumed by` cell predates the plan-map",
        "  records or arrived outside a batch — consult the worklog.",
        "- The disposition of any single finding (fixed / registered /",
        "  ignored-by-design) lives in the consuming plan's §0 validation",
        "  ledger, never here — this register is the map, not the ruling.",
        "- The standing exclusions (the dev-mirror posture family, the",
        "  z-mirror rebuild, the Django 6.1 upgrade) are documented in the",
        "  plans' §0 headers per the owner's standing instructions.",
        "",
    ]
    (DOCS / "AUDIT_INDEX.md").write_text(
        "\n".join(out), encoding="utf-8"
    )
    print(f"AUDIT_INDEX.md written — {len(rows)} reports")


if __name__ == "__main__":
    main()
