"""P191 / audit 1's AUD-13 — the compliance-wording product copy.

The 2026-12-11 independent audit (report 1, AUD-13): "'FILED' is a
self-attested record, not an IRAS submission. There is no IRAS API
integration. The platform records the filer's declaration (with the
myTax reference at the API level, a SHA-256 declaration digest and
structured overrides). The product copy 'IRAS Compliant' and the
README badges ('IRAS 2026 Compliant', 'security audit findings
closed') are self-assertions. Recommend neutral wording, for example
'supports preparing IRAS F5 figures; submission is made on myTax',
and keeping the P159 claims-registry doctrine."

The P191 contract (docs/REMEDIATION_PLAN_2026-12-11_P191.md §1):

- **the label surfaces get the compressed support-truth** —
  "IRAS F5-Ready" (the platform prepares F5 figures; the tagline,
  the layout title, the not-found echo, the shell footer);
- **the prose surfaces get the audit's own sentence** — "Prepares
  IRAS GST F5 figures (submission on myTax)" (the layout
  description);
- **the badges say what the platform does** — "IRAS F5 Preparation"
  + "security audit findings triaged" (the register IS a living
  triage — the P183–P191 waves; "closed" overstates it);
- **the regulation CITATIONS stay** — "IRAS Reg 11", "the IRAS
  5-year floor", "the IRAS statutory basis", "IRAS partial-exemption"
  name the regulation as the SOURCE of a requirement (the honest
  shape: the platform implements what the regulation says; it never
  claims the regulator's blessing). The census pins the ASSERTION
  doctrine, not the citation doctrine — the over-scrub guard row
  proves it;
- **the claims-registry doctrine is EXTENDED, not replaced** — the
  P118 gate's nine rows keep their contract; this module is the
  wording sibling (a copy regression fails its own named gate);
- **the poster's meta description carries the LIVE badge count**
  (the drift class this cycle's own mapping found: the badge was
  bumped to 4,510 while the meta still said 4,130).

The 12 rows: 4 banned-phrase census · 3 required-wording · 2 badge ·
2 header · 1 over-scrub guard.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
WEB_SRC = REPO_ROOT / "apps" / "web" / "src"
BACKEND_APPS = REPO_ROOT / "apps" / "backend" / "apps"
MANIFEST = REPO_ROOT / "scripts" / "status_manifest.json"

# The banned self-assertion phrases (case-sensitive as written — the
# three live capitalisation shapes + the badge phrase).
BANNED_PHRASES = (
    "IRAS-Compliant",
    "IRAS Compliant",
    "IRAS compliant",
    "IRAS 2026 Compliant",
)

# The root docs that carry product copy (the archive is deliberately
# excluded — historical documents keep their period language; the
# registry's precedence note governs).
ROOT_DOCS = (
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "Project_Architecture_Document.md",
    "API_CLI_Usage_Guide.md",
    "docs/DEPLOYMENT.md",
    "docs/ledgersg_poster.html",
    "docs/CLAIMS_REGISTRY.md",
    "CHANGELOG.md",
)


def _banned_in_text(text: str) -> list[str]:
    """The banned phrases present in a text block, in file order."""
    return [p for p in BANNED_PHRASES if p in text]


def _iter_web_source() -> list[tuple[str, str]]:
    """(relative path, text) for every web src .ts/.tsx file."""
    out: list[tuple[str, str]] = []
    for p in sorted(WEB_SRC.rglob("*.ts*")):
        if p.suffix == ".tsbuildinfo":
            continue
        out.append((str(p.relative_to(WEB_SRC)), p.read_text(encoding="utf-8")))
    return out


def _iter_backend_source() -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for p in sorted(BACKEND_APPS.rglob("*.py")):
        out.append((str(p.relative_to(BACKEND_APPS)), p.read_text(encoding="utf-8")))
    return out


# ---------------------------------------------------------------------------
# 1. the banned-phrase census (a row per surface family — the failure
#    names the surface, never a bare grep wall)
# ---------------------------------------------------------------------------


class TestTheBannedPhraseCensus:
    def test_the_root_docs_carry_no_compliance_assertion(self) -> None:
        offenders: list[str] = []
        for rel in ROOT_DOCS:
            p = REPO_ROOT / rel
            if not p.exists():
                continue
            text = p.read_text(encoding="utf-8")
            # the registry's own doctrine preamble (the blockquote) may
            # NAME the banned phrase to forbid it — the doctrine text
            # itself; no other line on any surface may carry it
            if rel == "docs/CLAIMS_REGISTRY.md":
                text = "\n".join(
                    ln for ln in text.splitlines() if not ln.lstrip().startswith(">")
                )
            found = _banned_in_text(text)
            if found:
                offenders.append(f"{rel}: {found}")
        assert not offenders, (
            "P191 (AUD-13): the live root docs must carry no IRAS-compliance "
            "self-assertion — the neutral-wording doctrine (the platform "
            "prepares F5 figures; the submission is made on myTax). "
            f"Offenders: {offenders}"
        )

    def test_the_web_src_carries_no_compliance_assertion(self) -> None:
        offenders = [
            f"{rel}: {_banned_in_text(text)}"
            for rel, text in _iter_web_source()
            if _banned_in_text(text)
        ]
        assert not offenders, (
            "P191 (AUD-13): the web src tree must carry no IRAS-compliance "
            "self-assertion (the layout title, the shell footer, the "
            "not-found echo — every surface carries the F5-Ready "
            "support-truth instead). "
            f"Offenders: {offenders}"
        )

    def test_the_backend_apps_carry_no_compliance_assertion(self) -> None:
        offenders = [
            f"{rel}: {_banned_in_text(text)}"
            for rel, text in _iter_backend_source()
            if _banned_in_text(text)
        ]
        assert not offenders, (
            "P191 (AUD-13): the backend apps tree must carry no "
            "IRAS-compliance self-assertion (a service docstring naming "
            "the regulation is a citation; claiming compliance is not). "
            f"Offenders: {offenders}"
        )

    def test_the_readme_badge_block_carries_no_assertion_badge(self) -> None:
        text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        badge_block = "\n".join(
            line for line in text.splitlines() if "img.shields.io" in line
        )
        # the shields URLs percent-encode the spaces — the census reads
        # BOTH the decoded badge text and the encoded URL shapes
        found = _banned_in_text(badge_block) + [
            p for p in ("2026%20Compliant", "IRAS%20Compliant") if p in badge_block
        ]
        assert not found and "audit findings closed" not in badge_block, (
            "P191 (AUD-13): the README's badge row is a public assertion — "
            "'IRAS 2026 Compliant' claims the regulator's blessing (no IRAS "
            "API, no certification) and 'audit findings closed' overstates "
            "a living register. The badges say what the platform does. "
            f"Found: {found}"
        )


# ---------------------------------------------------------------------------
# 2. the required-wording rows (the support-truth shapes)
# ---------------------------------------------------------------------------


class TestTheRequiredWording:
    def test_the_readme_tagline_carries_the_support_truth(self) -> None:
        text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        head = "\n".join(text.splitlines()[:30])
        assert "IRAS F5-Ready" in head, (
            "the README tagline carries the compressed support-truth "
            "(IRAS F5-Ready) — the audit's own fix at the label altitude"
        )

    def test_the_layout_metadata_carries_the_full_support_truth(self) -> None:
        t = (WEB_SRC / "app" / "layout.tsx").read_text(encoding="utf-8")
        assert "IRAS F5-Ready" in t, "the layout title carries the label shape"
        assert "submission on myTax" in t, (
            "the layout description carries the audit's own sentence — "
            "'Prepares IRAS GST F5 figures (submission on myTax)'"
        )

    def test_the_filing_surfaces_keep_the_mytax_truth(self) -> None:
        """The platform's ONE honest disclosure stays pinned: the file
        toast names the myTax portal + the declaration card captures
        the confirmation — a copy edit cannot silently drop them."""
        toast = (
            WEB_SRC / "hooks" / "use-reports.ts"
        ).read_text(encoding="utf-8")
        card = (
            WEB_SRC
            / "app"
            / "(dashboard)"
            / "reports"
            / "filing-declaration-card.tsx"
        ).read_text(encoding="utf-8")
        assert "Submit the figures in the myTax Portal" in toast, (
            "the file-success toast keeps the myTax-portal truth "
            "(audit 1's AUD-13 remedy: submission is made on myTax)"
        )
        assert "myTax confirmation" in card, (
            "the filing-declaration card keeps the myTax-confirmation "
            "capture (the P176 surface — the record IS a declaration, "
            "not a submission)"
        )


# ---------------------------------------------------------------------------
# 3. the badge rows (the README pair + the poster's count drift)
# ---------------------------------------------------------------------------


class TestTheBadges:
    def test_the_readme_carries_the_triaged_pair(self) -> None:
        text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        badge_block = "\n".join(
            line for line in text.splitlines() if "img.shields.io" in line
        )
        assert "F5%20Preparation" in badge_block, (
            "the IRAS badge says what the platform does: F5 Preparation"
        )
        assert "findings%20triaged" in badge_block, (
            "the security badge says what the register does: triaged "
            "(the P183–P191 waves are a living triage, never a closed set)"
        )

    def test_the_poster_meta_count_matches_the_manifest_badge(self) -> None:
        poster = (
            REPO_ROOT / "docs" / "ledgersg_poster.html"
        ).read_text(encoding="utf-8")
        meta = re.search(
            r'<meta name="description" content="([^"]+)"', poster
        )
        assert meta, "the poster carries the description meta"
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        badge = manifest.get("badge_total")
        assert badge is not None, f"the manifest's badge key: {list(manifest)}"
        assert f"{badge:,}" in meta.group(1), (
            f"the poster's meta description carries the LIVE badge count "
            f"({badge:,}) — the drift class the P191 mapping found (the "
            "badge was bumped while the meta kept the old count)"
        )


# ---------------------------------------------------------------------------
# 4. the header rows (the README § + the registry's own doctrine)
# ---------------------------------------------------------------------------


class TestTheHeaders:
    def test_the_readme_section_header_is_the_support_truth(self) -> None:
        text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        assert "### IRAS F5 Preparation" in text, (
            "the README's seven proof-linked rows are preparation truths "
            "(auto-generation, labelling, retention) — the § header "
            "carries the same support-truth, not the assertion"
        )
        assert "### IRAS 2026 Compliance" not in text, (
            "the old § header was the assertion shape"
        )

    def test_the_registry_carries_the_doctrine_preamble(self) -> None:
        registry = (
            REPO_ROOT / "docs" / "CLAIMS_REGISTRY.md"
        ).read_text(encoding="utf-8")
        assert "## The IRAS F5 Preparation table" in registry, (
            "the registry's § header follows the README's"
        )
        assert "neutral-wording doctrine" in registry.lower(), (
            "the registry's preamble names the neutral-wording doctrine — "
            "the next claim-writer reads the contract at the registry "
            "itself (the audit's 'keep the claims-registry doctrine')"
        )


# ---------------------------------------------------------------------------
# 5. the over-scrub guard (the citation doctrine is NOT the assertion
#    doctrine — the census must not sweep the regulation citations away)
# ---------------------------------------------------------------------------


class TestTheCitationDoctrineSurvives:
    def test_the_regulation_citations_stay(self) -> None:
        """'IRAS Reg 11' names the regulation as the SOURCE of the tax
        invoice label requirement — the honest shape the audit's fix
        preserves. If this row fails, the wording wave over-scrubbed."""
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        web_src = "\n".join(t for _, t in _iter_web_source())
        assert "IRAS Reg 11" in readme or "IRAS Reg 11" in web_src, (
            "the regulation CITATION survives the census — the platform "
            "implements what the regulation says (Reg 11's label, the "
            "5-year floor, the statutory basis); the banned doctrine is "
            "the ASSERTION of compliance, never the citation of regulation"
        )
