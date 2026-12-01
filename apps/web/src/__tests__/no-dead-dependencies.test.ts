/**
 * P73/FE — the no-dead-dependencies standing gate (the web manifest
 * tier — the web sibling of the backend's P72 gate
 * tests/security/test_no_dead_dependencies_p72.py, institutionalizing
 * the P69 hand-walk: "the npm dependency re-walk — 39 scanned, only
 * framework/CLI conventions — no dead dep", a seam that until now
 * depended on a sprint choosing to re-walk it).
 *
 * The contract: every package in package.json (dependencies AND
 * devDependencies) must be ALIVE — its name (or a documented convention
 * token) referenced by the source/spec/config corpus or invoked by an
 * npm script. An unmapped, unreferenced package is flagged: a new
 * dependency must join the convention map with a verified reference.
 *
 * The convention map (each entry verified live this session — see
 * docs/REMEDIATION_PLAN_2026-12-01_P73.md §1 M2): the script-invoked
 * tooling (typescript/tsc, vitest, eslint, next, @playwright/test —
 * binaries the npm scripts run, never imported), the vitest coverage
 * provider convention (@vitest/coverage-v8 — the `provider: "v8"`
 * string), and the Node-runtime type root (@types/node — every `node:`
 * built-in import). The @types/X companion convention: a types package
 * is alive when its runtime package X is alive (@types/react,
 * @types/react-dom). Everything else is proven by its own name in the
 * corpus — including the config-referenced set that the corpus walk
 * finds natively: @tailwindcss/postcss (postcss.config.mjs),
 * eslint-config-next (eslint.config.mjs), jsdom (the vitest environment
 * string), @vitejs/plugin-react (vitest.config.ts), tailwindcss and
 * tw-animate-css (the globals.css @import lines).
 *
 * The counting is deliberately CONSERVATIVE (the name as a raw substring
 * anywhere in the corpus — a comment or string counts): the gate can
 * never false-flag a live dependency. The base tree at P73 is CLEAN
 * (39/39 alive — this session's live walk), so the RED/GREEN proof of
 * the machinery is the self-tests with SYNTHETIC manifests only (the
 * synthetic-manifest idiom the backend gate's self-tests established;
 * naming a hypothetical future dead dep here would mask exactly the
 * package it stands for — the self-contamination lesson).
 */
import { describe, expect, it } from "vitest";
import * as fs from "node:fs";
import * as path from "node:path";

const WEB = path.resolve(__dirname, "..", "..");
const CONFIG_FILES = [
  "next.config.ts",
  "postcss.config.mjs",
  "eslint.config.mjs",
  "vitest.config.ts",
  "tsconfig.json",
];

/** The documented non-import conventions: name -> the reference tokens
 * that prove liveness (plus the reason, for the failure message). */
const CONVENTION_MAP: Record<string, { tokens: string[]; reason: string }> = {
  typescript: { tokens: ["tsc"], reason: "the typecheck script invokes the tsc binary" },
  vitest: { tokens: ["vitest run"], reason: "the test scripts invoke the vitest binary" },
  eslint: { tokens: ["eslint --fix"], reason: "the lint scripts invoke the eslint binary" },
  next: { tokens: ["next dev", "next build"], reason: "the dev/build scripts invoke the next binary" },
  "@playwright/test": {
    tokens: ["playwright test"],
    reason: "the e2e scripts invoke the playwright binary (the specs import it too)",
  },
  "@vitest/coverage-v8": {
    tokens: ['provider: "v8"'],
    reason: "the vitest coverage provider convention (vitest.config.ts)",
  },
  "@types/node": {
    tokens: ["node:fs", "node:path"],
    reason: "the Node-runtime type root — every node: built-in import needs it",
  },
};

/** Collect every .ts/.tsx/.mjs/.css file under a root. */
function sourceFiles(root: string): string[] {
  const out: string[] = [];
  if (!fs.existsSync(root)) return out;
  const walk = (dir: string) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (entry.name === "node_modules" || entry.name === ".next") continue;
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (/\.(ts|tsx|mjs|css)$/.test(entry.name)) out.push(full);
    }
  };
  walk(root);
  return out;
}

/** The reference corpus: source + spec + config file contents. The
 * package.json manifest block is deliberately NOT part of it (a dep's
 * own declaration is not a reference); its scripts are, separately. */
function buildCorpus(): string {
  const files = [
    ...sourceFiles(path.join(WEB, "src")),
    ...sourceFiles(path.join(WEB, "e2e")),
    ...CONFIG_FILES.map((f) => path.join(WEB, f)),
  ];
  return files
    .filter((f) => fs.existsSync(f))
    .map((f) => fs.readFileSync(f, "utf-8"))
    .join("\n");
}

function npmScripts(): string {
  const pkg = JSON.parse(fs.readFileSync(path.join(WEB, "package.json"), "utf-8"));
  return Object.values(pkg.scripts ?? {}).join("\n");
}

function manifestDeps(): string[] {
  const pkg = JSON.parse(fs.readFileSync(path.join(WEB, "package.json"), "utf-8"));
  return [...Object.keys(pkg.dependencies ?? {}), ...Object.keys(pkg.devDependencies ?? {})];
}

/** The walk itself, over a synthetic manifest + corpora — exported for
 * the self-tests (synthetic data only, never a real register item). */
export function findDeadDependencies(
  deps: string[],
  corpus: string,
  scripts: string
): string[] {
  const dead: string[] = [];
  for (const dep of deps) {
    // The @types/X companion convention: alive when the runtime X is alive.
    if (dep.startsWith("@types/")) {
      const base = dep.slice("@types/".length);
      if (deps.includes(base) && !dead.includes(base)) continue;
    }
    const tokens = CONVENTION_MAP[dep]?.tokens ?? [dep];
    const haystacks = [corpus, scripts];
    const alive = tokens.some((t) => haystacks.some((h) => h.includes(t)));
    if (!alive) dead.push(dep);
  }
  return dead;
}

describe("P73: the no-dead-dependencies standing gate (the web manifest)", () => {
  it("every package.json dependency is alive (imported, config-referenced, script-invoked or a documented companion)", () => {
    const dead = findDeadDependencies(manifestDeps(), buildCorpus(), npmScripts());
    expect(
      dead,
      `unreferenced package.json dependencies (every manifest entry must be ` +
        `proven alive — an import/config reference, a script-invoked binary, ` +
        `or a documented convention; a new dependency joins the convention ` +
        `map with a verified reference): ${dead.join(", ")}`
    ).toEqual([]);
  });

  it("the walk's machinery proven on synthetic data: a never-referenced package is flagged", () => {
    const synthetic = ["some-never-imported-package"];
    expect(findDeadDependencies(synthetic, "unrelated code", "vitest run")).toEqual(
      synthetic
    );
  });

  it("the walk's machinery proven on synthetic data: an imported package passes", () => {
    expect(
      findDeadDependencies(["a-live-lib"], 'import { x } from "a-live-lib";', "")
    ).toEqual([]);
  });

  it("the walk's machinery proven on synthetic data: the script-invoked convention", () => {
    // typescript's binary is tsc — the script invocation is the reference
    expect(
      findDeadDependencies(["typescript"], "no source reference at all", "typecheck: tsc --noEmit")
    ).toEqual([]);
    expect(
      findDeadDependencies(["typescript"], "no source reference at all", "build: vite build")
    ).toEqual(["typescript"]);
  });

  it("the walk's machinery proven on synthetic data: the @types companion convention", () => {
    expect(
      findDeadDependencies(
        ["a-runtime", "@types/a-runtime"],
        'import { r } from "a-runtime";',
        ""
      )
    ).toEqual([]);
    // a types package whose runtime package is absent from the manifest
    // is NOT covered by the companion convention — it must stand on its own
    expect(
      findDeadDependencies(["@types/orphan-runtime"], "no reference", "")
    ).toEqual(["@types/orphan-runtime"]);
  });
});
