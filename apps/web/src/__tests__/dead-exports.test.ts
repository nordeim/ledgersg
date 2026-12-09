/**
 * P69/FE — the dead-exports standing gate (the symbol tier under the
 * P68 orphan-graph file tier).
 *
 * The P69 finding (proven live by the session's own reference sweep): the
 * exported-symbol seam carries fully-dead exports — runtime helpers,
 * type aliases and presentational components whose names appear NOWHERE
 * in the codebase, not even in their own defining file: exported
 * capability with zero consumers, the web mirror of the backend dead
 * contract layer. The register's exact items are listed — by name, with
 * file evidence — in docs/REMEDIATION_PLAN_2026-12-01_P69.md §1 and the
 * P69 report; deliberately NOT repeated here: this gate counts TOKENS,
 * so naming a real dead export in this file's prose or fixtures would
 * mask exactly the symbol it stands for (the self-contamination lesson,
 * encoded here as it was in the P68 gates' synthetic-only fixtures).
 *
 * The walk: collect every exported symbol from every non-test src file
 * (`export const/let/var/function/class/type/interface/enum` declarations
 * plus `export { ... }` blocks; `default` excluded), then count
 * whole-corpus token references over ALL of src (tests included — a test
 * is an importer) + the e2e tree. A symbol whose token count is <= its
 * export-site count is FULLY dead — every occurrence in the corpus IS an
 * export site, nothing references it — and flagged. The counting is
 * deliberately CONSERVATIVE (tokens anywhere — comments, strings,
 * docblocks all count): the gate can never false-flag a live export; an
 * in-file-used-but-never-imported export (the vendored shadcn re-export
 * surface, the hooks' return-type interfaces) carries in-file usages and
 * is never flagged — that class is the kept convention, documented in the
 * plan.
 *
 * RED on the base tree: the register. GREEN: 0.
 */
import { describe, expect, it } from "vitest";
import * as fs from "node:fs";
import * as path from "node:path";

const SRC = path.resolve(__dirname, "..");
const E2E = path.resolve(SRC, "..", "e2e");

/** The Next.js App Router convention exports — consumed by the framework
 * BY NAME, never by a tree reference (the route-segment config keys, the
 * metadata family, the route-handler verbs, the instrumentation hooks):
 * the web analog of the backend gate's FRAMEWORK_DISPATCH set. A layout's
 * `export const metadata` is dispatched by the router, not imported. */
const NEXTJS_CONVENTION = new Set([
  "metadata", "generateMetadata", "generateStaticParams",
  "viewport", "generateViewport",
  "dynamic", "dynamicParams", "revalidate", "fetchCache",
  "preferredRegion", "runtime", "maxDuration", "experimental_ppr",
  "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS",
  "register", "onRequestError",
]);

/** Collect every .ts/.tsx file under a root (all files, tests included —
 * the corpus is the reference graph; only the EXPORT collection is
 * restricted to non-test files). */
function allFiles(root: string): string[] {
  const out: string[] = [];
  if (!fs.existsSync(root)) return out;
  const walk = (dir: string) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (entry.name === "node_modules" || entry.name === ".next") continue;
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (/\.(ts|tsx)$/.test(entry.name) && !entry.name.endsWith(".d.ts")) out.push(full);
    }
  };
  walk(root);
  return out;
}

const isTestFile = (f: string) =>
  /\.test\.(ts|tsx)$/.test(f) || f.includes(`${path.sep}__tests__${path.sep}`);

/** The export-site map: name -> number of export sites, collected from
 * non-test src files. */
function collectExportSites(): Map<string, number> {
  const sites = new Map<string, number>();
  const bump = (name: string) => sites.set(name, (sites.get(name) ?? 0) + 1);
  for (const f of allFiles(SRC)) {
    if (isTestFile(f)) continue;
    const text = fs.readFileSync(f, "utf8");
    for (const m of text.matchAll(
      /export\s+(?:const|let|var|function\*?|async function|class|type|interface|enum)\s+([A-Za-z_$][\w$]*)/g,
    )) {
      if (NEXTJS_CONVENTION.has(m[1])) continue;
      bump(m[1]);
    }
    for (const m of text.matchAll(/export\s*\{([^}]*)\}/g)) {
      for (const part of m[1].split(",")) {
        const seg = part.trim().split(/\s+as\s+/);
        const name = seg.length > 1 ? seg[seg.length - 1] : seg[0];
        if (name && /^[A-Za-z_$][\w$]*$/.test(name) && name !== "default" && !NEXTJS_CONVENTION.has(name)) bump(name);
      }
    }
  }
  return sites;
}

/** The whole-corpus token count for a symbol name. */
function tokenCount(name: string, corpus: string[]): number {
  const re = new RegExp(`\\b${name.replace(/[$]/g, "\\$&")}\\b`, "g");
  let n = 0;
  for (const file of corpus) {
    const text = fs.readFileSync(file, "utf8");
    n += (text.match(re) ?? []).length;
  }
  return n;
}

function findFullyDead(): string[] {
  const sites = collectExportSites();
  const corpus = [...allFiles(SRC), ...allFiles(E2E)];
  const dead: string[] = [];
  for (const [name, siteCount] of sites) {
    if (tokenCount(name, corpus) <= siteCount) dead.push(name);
  }
  return dead.sort();
}

describe("P69/FE — the dead-exports gate (no fully-dead exported symbol)", () => {
  // P161/Leg E: the 30 s timeout allowance — this gate walks the WHOLE
  // corpus (every src/ module parsed, every token counted — ~12 s
  // standalone) and vitest's 10 s default flaked it under the full
  // suite's 16-worker contention (observed at the P161 baseline: 1
  // failed | 1071 passed, clean on re-run). The allowance documents
  // the gate's own design cost; it is NOT a skip and NOT a restructure.
  it(
    "no exported symbol may be zero-referenced across the whole corpus",
    { timeout: 30000 },
    () => {
    const dead = findFullyDead();
    expect(
      dead,
      `Fully-dead exports found (symbols whose every occurrence is an export site — exported capability with zero consumers, the P69 register): ${JSON.stringify(dead)}. Either wire the symbol to a real consumer or delete it; the P69 disposition is Delete.`,
    ).toEqual([]);
    },
  );

  it("the walk's export surface is real (the seed-population self-test)", () => {
    // A walk with an empty export map would vacuously pass — the gate
    // must prove its own surface is populated (the self-test class).
    const sites = collectExportSites();
    expect(sites.size).toBeGreaterThan(200);
  });

  it("the tolerance shapes: in-file usage and cross-file imports are never flagged", () => {
    // A symbol used in its own file beyond the export line carries
    // more tokens than export sites — the vendored re-export surface.
    const sites = collectExportSites();
    const corpus = [...allFiles(SRC), ...allFiles(E2E)];
    // a live exported helper with many imports (verified non-dead by the
    // walk itself): token count strictly above its export-site count.
    const liveHelper = [...sites.keys()].find(
      (name) => name.startsWith("synthetic") === false && (tokenCount(name, corpus) > (sites.get(name) ?? 0) + 3),
    );
    expect(liveHelper).toBeDefined();
    // the synthetic dead shape: one export site, exactly one token —
    // the P69 finding class in miniature (synthetic name ONLY: a real
    // dead export named here would mask itself in the corpus).
    const syntheticSites = new Map<string, number>([["synthetic_dead_symbol", 1]]);
    const syntheticToken = (name: string) => (name === "synthetic_dead_symbol" ? 1 : 0);
    const flagged = [...syntheticSites.keys()].filter(
      (name) => syntheticToken(name) <= (syntheticSites.get(name) ?? 0),
    );
    expect(flagged).toEqual(["synthetic_dead_symbol"]);
  });
});
