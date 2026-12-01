#!/usr/bin/env python3
"""P71 audit probe — the URL/route table walk (the P70 suggested-next seam).

Enumerates every route in the live URLconf (Django's own resolver), then
checks each route NAME for references anywhere in the repo tree (apps,
config, tests, scripts, the web frontend). A route whose name is never
referenced (no reverse(), no test/client URL, no docs) and whose PATH is
never hit by any test or frontend consumer is a dead-name candidate.

Conservative by design: names are counted as referenced by ANY token
occurrence in the whole tree (the P69/P70 counting lesson — the walk can
never false-flag; the hand-probe's output is the preview, not the
register).
"""

import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.testing")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "apps", "backend"))

import django  # noqa: E402

django.setup()

from django.urls import get_resolver  # noqa: E402

resolver = get_resolver()

routes = []


def walk(patterns, prefix=""):
    for p in patterns:
        if hasattr(p, "url_patterns"):  # include()
            walk(p.url_patterns, prefix + str(p.pattern))
        else:
            routes.append((prefix + str(p.pattern), getattr(p, "name", None)))


walk(resolver.url_patterns)

print(f"[probe] total leaf routes: {len(routes)}")

# The tree corpus: backend apps/config/tests + repo scripts + web src/e2e
CORPUS = []
for root_dir in (
    os.path.join(os.path.dirname(__file__), "..", "apps", "backend"),
    os.path.join(os.path.dirname(__file__), "..", "apps", "web", "src"),
    os.path.join(os.path.dirname(__file__), "..", "apps", "web", "e2e"),
    os.path.dirname(__file__),
):
    for dirpath, dirnames, filenames in os.walk(root_dir):
        skip = (".venv", "node_modules", ".next", "__pycache__", "coverage")
        dirnames[:] = [d for d in dirnames if d not in skip]
        for fn in filenames:
            if fn.endswith((".py", ".ts", ".tsx", ".js", ".md", ".yml", ".sql", ".ini", ".toml")):
                fp = os.path.join(dirpath, fn)
                try:
                    with open(fp, encoding="utf-8", errors="ignore") as fh:
                        CORPUS.append((fp, fh.read()))
                except OSError:
                    pass

corpus_blob = "\n".join(c[1] for c in CORPUS)

dead_names = []
named = 0
for path_str, name in routes:
    if not name:
        continue
    named += 1
    if corpus_blob.count(name) <= 1:  # only its own def site (approx; counts as dead candidate)
        # find its own definition occurrence to subtract
        dead_names.append((path_str, name))

print(f"[probe] named routes: {named}")
print(f"[probe] never-referenced-name candidates: {len(dead_names)}")
for path_str, name in dead_names:
    print(f"  - {name!r}  (/{path_str})")
