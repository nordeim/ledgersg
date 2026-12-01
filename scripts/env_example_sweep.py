#!/usr/bin/env python3
"""P76 — the .env.example zero-drift sweep (the standing gate).

The contract (unchanged since P69): every variable the code actually
reads (the backend's config() os.environ reads + the web's live
NEXT_PUBLIC_* reads) must be present in the matching template
(apps/backend/.env.example / apps/web/.env.example). A template key the
code never reads is allowed (documentation); a code-read key missing
from the template is DRIFT (exit 1).

Usage: python3 scripts/env_example_sweep.py
"""
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def backend_reads():
    """The set of env var names the backend's config() actually reads."""
    reads = set()
    for root, _dirs, files in os.walk(os.path.join(REPO, "apps", "backend")):
        if ".venv" in root or "node_modules" in root:
            continue
        for f in files:
            if not f.endswith(".py"):
                continue
            p = os.path.join(root, f)
            with open(p, encoding="utf-8", errors="replace") as fh:
                src = fh.read()
            # config("NAME", ...) / config('NAME', ...) — the settings tree's
            # own convention (dj-database-url style single-arg config calls
            # use a default-less os.environ shape we don't flag)
            for m in re.finditer(r'config\(\s*["\']([A-Z0-9_]+)["\']', src):
                reads.add(m.group(1))
    return reads


def web_reads():
    """The set of NEXT_PUBLIC_* vars the web tree actually reads."""
    reads = set()
    for root, dirs, files in os.walk(os.path.join(REPO, "apps", "web", "src")):
        dirs[:] = [d for d in dirs if d != "node_modules"]
        for f in files:
            if not f.endswith((".ts", ".tsx", ".js", ".jsx")):
                continue
            p = os.path.join(root, f)
            with open(p, encoding="utf-8", errors="replace") as fh:
                src = fh.read()
            for m in re.finditer(r'process\.env\.(NEXT_PUBLIC_[A-Z0-9_]+)', src):
                reads.add(m.group(1))
    return reads


def template_keys(path):
    keys = set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r'^([A-Z0-9_]+)=', line)
            if m:
                keys.add(m.group(1))
    return keys


def main():
    problems = []
    b_reads = backend_reads()
    b_tpl = template_keys(os.path.join(REPO, "apps", "backend", ".env.example"))
    missing = sorted(b_reads - b_tpl)
    if missing:
        problems.append(f"backend config() reads missing from template: {missing}")
    w_reads = web_reads()
    w_tpl = template_keys(os.path.join(REPO, "apps", "web", ".env.example"))
    w_missing = sorted(w_reads - w_tpl)
    if w_missing:
        problems.append(f"web NEXT_PUBLIC reads missing from template: {w_missing}")
    print(
        f"[sweep] backend: {len(b_reads)} config() reads, "
        f"{len(b_tpl)} template keys, missing {len(missing)}"
    )
    print(
        f"[sweep] web: {len(w_reads)} NEXT_PUBLIC reads, "
        f"{len(w_tpl)} template keys, missing {len(w_missing)}"
    )
    if problems:
        for p in problems:
            print(f"SWEEP FAIL — {p}")
        return 1
    print("SWEEP OK — zero drift: every code-read variable is in its template")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
