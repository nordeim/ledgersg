"""P119 — the lazy WeasyPrint import (audit 1, M-06).

``from weasyprint import HTML`` sat at module top level in
``apps/invoicing/services/document_service.py`` — the import itself loads
the native Pango/cairo stack, so a Pango-less host (the audit's fresh
clone) failed at COLLECTION time on 32 test modules that merely import
the service tree, before any test ran. The repo's own claim (that no
test reaches the render call) was true but misleading.

The fix: the import moves inside the PDF-rendering function. A Pango-less
host can now import the whole service tree (collection is clean); the
PDF call still requires Pango (inherent to rendering), documented in
TESTING.md's prerequisite note.
"""

import subprocess
import sys


class TestLazyWeasyPrintImportP119:
    def test_the_service_tree_imports_without_weasyprint(self) -> None:
        """The collection-time contract: importing
        document_service must not drag weasyprint into sys.modules
        (the fresh-clone, Pango-less host's exact failure)."""
        probe = (
            "import os, sys, django; "
            "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.testing'); "
            "django.setup(); "
            "import apps.invoicing.services.document_service; "
            "sys.exit(0 if 'weasyprint' not in sys.modules else 1)"
        )
        from pathlib import Path

        backend_root = Path(__file__).resolve().parents[2]
        result = subprocess.run(  # noqa: S603 — constant args: sys.executable + the module's own probe
            [sys.executable, "-c", probe],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=backend_root,
        )
        assert result.returncode == 0, (
            "importing the invoicing service tree must not import weasyprint "
            f"(the lazy-import contract; stdout={result.stdout[-200:]!r} "
            f"stderr={result.stderr[-400:]!r})"
        )

    def test_the_pdf_function_still_imports_html_lazily(self) -> None:
        """The render path keeps its import: the function body carries
        the ``from weasyprint import HTML`` (the PDF call still requires
        Pango — inherent, documented)."""
        from pathlib import Path

        source = (
            Path(__file__).resolve().parents[2]
            / "apps"
            / "invoicing"
            / "services"
            / "document_service.py"
        ).read_text()
        # the module top level must not import weasyprint
        top_level = [
            line
            for line in source.splitlines()
            if line.startswith("from weasyprint") or line.startswith("import weasyprint")
        ]
        assert not top_level, f"module-level weasyprint import remains: {top_level}"
        # the function body must (a PDF without WeasyPrint renders nothing)
        assert "from weasyprint import HTML" in source, (
            "the PDF-rendering function must keep its lazy HTML import"
        )
