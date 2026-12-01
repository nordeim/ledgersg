/**
 * P68/FE — the orphan-graph standing gate (the web side of the
 * no-dead-seam gate).
 *
 * The P68 finding (proven live by the audit's own import-graph walk):
 * `match-suggestions.tsx` — a presentational component whose ONLY
 * importer was its own test file; never rendered since the pre-P0
 * scaffold commit (2026-03-06); no backend payment-match endpoint
 * exists. The npm sibling findings: `next-themes` declared but never
 * imported.
 *
 * The walk: build the import graph over every src file, resolving
 * relative and `@/`-alias imports INCLUDING dynamic `import("...")`
 * specs, seed from the Next.js entry surface (the app-router files:
 * page/layout/route/loading/error/not-found/template/global-error/
 * default + proxy.ts + instrumentation.ts), and assert every src file
 * is reachable. The dynamic-import and convention-file handling is the
 * audit's own false-positive lessons encoded: the first probe's
 * naive regex flagged invoice-form.tsx (dynamically imported by its
 * wrapper) and proxy.ts (the Next 16 middleware convention).
 *
 * RED on the base tree: 1 finding (match-suggestions.tsx). GREEN: 0.
 */
import { describe, expect, it } from "vitest";
import * as fs from "node:fs";
import * as path from "node:path";

const SRC = path.resolve(__dirname, "..");
const WEB_ROOT = path.resolve(SRC, "..");

const ROUTER_FILES = new Set([
  "page.tsx", "layout.tsx", "route.ts", "loading.tsx", "error.tsx",
  "not-found.tsx", "template.tsx", "global-error.tsx", "default.tsx",
  "page.ts", "layout.ts", "page.mjs", "route.mjs",
]);

interface ImportMatcher {
  /** static + dynamic import specs, plus `require` for completeness */
  moduleSpecs: RegExp[];
}

const MATCHER: ImportMatcher = {
  moduleSpecs: [
    /(?:from|import)\s*['"]([^'"]+)['"]/g, // static imports + side-effect
    /import\(\s*['"]([^'"]+)['"]\s*\)/g, // dynamic imports
    /require\(\s*['"]([^'"]+)['"]\s*\)/g, // require (config files)
  ],
};

function candidateFiles(): string[] {
  const out: string[] = [];
  const walk = (dir: string) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (entry.name === "__tests__" || entry.name === "node_modules") continue;
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (/\.(ts|tsx)$/.test(entry.name) && !entry.name.endsWith(".test.ts") && !entry.name.endsWith(".test.tsx") && !entry.name.endsWith(".d.ts") && !entry.name.endsWith(".config.ts")) {
        out.push(full);
      }
    }
  };
  walk(SRC);
  return out;
}

function resolveSpec(spec: string, fromFile: string): string | null {
  let base: string;
  let rel: string;
  if (spec.startsWith("@/")) {
    base = SRC;
    rel = spec.slice(2);
  } else if (spec.startsWith(".")) {
    base = path.dirname(fromFile);
    rel = spec;
  } else {
    return null; // package import — not a graph edge
  }
  const target = path.resolve(base, rel);
  const candidates = [
    target,
    `${target}.ts`,
    `${target}.tsx`,
    `${target}.js`,
    `${target}.jsx`,
    path.join(target, "index.ts"),
    path.join(target, "index.tsx"),
    path.join(target, "index.js"),
    path.join(target, "index.jsx"),
  ];
  for (const cand of candidates) {
    if (fs.existsSync(cand) && fs.statSync(cand).isFile()) return cand;
  }
  return null;
}

function seedEntries(): string[] {
  const entries: string[] = [];
  for (const f of candidateFiles()) {
    const rel = path.relative(SRC, f);
    if (rel.startsWith("app") && ROUTER_FILES.has(path.basename(f))) entries.push(f);
  }
  for (const conv of ["proxy.ts", "instrumentation.ts", "instrumentation-client.ts"]) {
    const f = path.join(SRC, conv);
    if (fs.existsSync(f)) entries.push(f);
  }
  return entries;
}

function unreachableFiles(): string[] {
  const files = candidateFiles();
  const seen = new Set<string>();
  const stack: string[] = seedEntries();
  while (stack.length > 0) {
    const f = stack.pop() as string;
    if (seen.has(f)) continue;
    seen.add(f);
    let text: string;
    try {
      text = fs.readFileSync(f, "utf8");
    } catch {
      continue;
    }
    for (const re of MATCHER.moduleSpecs) {
      re.lastIndex = 0;
      let m: RegExpExecArray | null;
      while ((m = re.exec(text)) !== null) {
        const dep = resolveSpec(m[1], f);
        if (dep && !seen.has(dep)) stack.push(dep);
      }
    }
  }
  return files.filter((f) => !seen.has(f)).map((f) => path.relative(WEB_ROOT, f));
}

describe("P68/FE — the orphan-graph gate (no dead src file)", () => {
  it("every src file is reachable from the Next.js entry surface", () => {
    const orphans = unreachableFiles();
    expect(orphans, `Dead src files found (unreachable from the app router/proxy entry surface — dead weight presenting as capability, the P68/P0-L-06 register): ${JSON.stringify(orphans)}. Either wire the file to a real consumer or delete it.`).toEqual([]);
  });

  it("the walk's entry seed is non-empty and the graph is populated", () => {
    // A walk with zero entries would vacuously pass — the gate must
    // prove its own seed is real (the self-test class).
    expect(seedEntries().length).toBeGreaterThan(10);
    expect(candidateFiles().length).toBeGreaterThan(50);
  });

  it("the dynamic-import resolution handles the invoice-form wrapper shape", () => {
    // The audit's own false-positive lesson: the wrapper's
    // `() => import("./invoice-form")` must resolve to the file.
    const wrapper = path.join(SRC, "components", "invoice", "invoice-form-wrapper.tsx");
    const resolved = resolveSpec("./invoice-form", wrapper);
    expect(resolved).toBe(path.join(SRC, "components", "invoice", "invoice-form.tsx"));
  });
});
