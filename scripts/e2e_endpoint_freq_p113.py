#!/usr/bin/env python3
"""P113 scoping: the top endpoints across the e2e suite (the ratchet's
top-10 candidates)."""
import re
from collections import Counter
from pathlib import Path

root = Path("/home/z/my-project/ledgersg/apps/web/e2e")
hits = Counter()
for spec in root.glob("*.spec.ts"):
    text = spec.read_text()
    for m in re.finditer(r"/api/v1/([a-zA-Z0-9/_-]+)", text):
        path = m.group(1)
        # normalize org ids (UUID shape) and digits
        path = re.sub(
            r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}"
            r"-[0-9a-f]{4}-[0-9a-f]{12}",
            "{org}",
            path,
        )
        path = re.sub(r"\b[0-9a-f-]{20,}\b", "{org}", path)
        hits[path] += 1

for path, n in hits.most_common(20):
    print(f"{n:3d}  {path}")
