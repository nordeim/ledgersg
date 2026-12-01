/**
 * P73/FE — the no-dead-public-assets standing gate (the static-asset
 * tier — the seam no prior gate walked: the P68 orphan-graph and P69
 * dead-exports gates walk src/, the P72 no-dead-dependencies gate walks
 * the BACKEND manifest; nothing walked apps/web/public/).
 *
 * The P73 finding (proven live by the session's own reference sweep): the
 * public/ folder carried exactly the five create-next-app scaffold SVG
 * defaults, all with ZERO references anywhere in the tracked tree — the
 * web-side scaffold-artifact register, the same family as the P70
 * scaffold-era settings trio and the P71 dead migrations directory. The
 * register's exact items are listed — by name, with the walk's evidence —
 * in docs/REMEDIATION_PLAN_2026-12-01_P73.md §1 and the P73 report;
 * deliberately NOT repeated here: this gate counts FILE NAMES as tokens,
 * so naming a real dead asset in this file's prose or fixtures would
 * mask exactly the file it stands for (the self-contamination lesson,
 * encoded here as it was in the P68-P72 gates' synthetic-only fixtures).
 *
 * The walk: enumerate every file under public/ (the directory is OPTIONAL
 * — Next.js does not require it, and post-P73 it carries no files; the
 * app's icon ships at src/app/favicon.ico, the App Router convention),
 * build the reference corpus (every .ts/.tsx/.mjs/.css file under src/
 * and e2e/ plus the five config files: next.config.ts, postcss.config.mjs,
 * eslint.config.mjs, vitest.config.ts, tsconfig.json, and package.json),
 * and require each asset's file name to appear in that corpus. An
 * unreferenced asset is flagged with its path. The counting is
 * deliberately CONSERVATIVE (the file name as a raw substring anywhere —
 * a comment, a string, a JSX attribute all count): the gate can never
 * false-flag an asset any source so much as names.
 *
 * RED on the base tree: the five-file register. GREEN: 0.
 */
import { describe, expect, it } from "vitest";
import * as fs from "node:fs";
import * as path from "node:path";

const WEB = path.resolve(__dirname, "..", "..");
const PUBLIC_DIR = path.join(WEB, "public");
const CONFIG_FILES = [
  "next.config.ts",
  "postcss.config.mjs",
  "eslint.config.mjs",
  "vitest.config.ts",
  "tsconfig.json",
  "package.json",
];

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

/** The reference corpus: every source/spec file plus the config files. */
function corpus(): string {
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

/** The walk itself, over a synthetic asset list + corpus — exported for
 * the self-tests (the synthetic-manifest idiom the P72 backend gate's
 * self-tests established: the machinery is proven on SYNTHETIC data
 * only, never by naming a real register item here). */
export function findDeadPublicAssets(
  assets: string[],
  referenceCorpus: string
): string[] {
  return assets.filter((name) => !referenceCorpus.includes(name));
}

/** Enumerate the real public/ directory (flat — Next.js serves public/
 * files from the root; subdirectories would list as path/name). */
function listPublic(): string[] {
  if (!fs.existsSync(PUBLIC_DIR)) return [];
  const out: string[] = [];
  const walk = (dir: string, prefix: string) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const rel = prefix ? `${prefix}/${entry.name}` : entry.name;
      if (entry.isDirectory()) walk(path.join(dir, entry.name), rel);
      else out.push(rel);
    }
  };
  walk(PUBLIC_DIR, "");
  return out;
}

describe("P73: the no-dead-public-assets standing gate", () => {
  it("every shipped public/ asset is referenced by the source/spec/config corpus", () => {
    const dead = findDeadPublicAssets(listPublic(), corpus());
    expect(
      dead,
      `unreferenced public/ assets (every shipped file must be named by ` +
        `src/, e2e/ or a config file — a file nothing names is scaffold ` +
        `dead weight shipped in every clone and build): ${dead.join(", ")}`
    ).toEqual([]);
  });

  it("the walk's machinery proven on synthetic data: a referenced asset passes", () => {
    const syntheticCorpus = 'const icon = "/logo-brand.svg";';
    expect(
      findDeadPublicAssets(["logo-brand.svg"], syntheticCorpus)
    ).toEqual([]);
  });

  it("the walk's machinery proven on synthetic data: an unreferenced asset is flagged", () => {
    const syntheticCorpus = "const nothing = 'relevant text';";
    expect(
      findDeadPublicAssets(["never-named-asset.svg"], syntheticCorpus)
    ).toEqual(["never-named-asset.svg"]);
  });

  it("an empty or absent public/ directory is a pass (public/ is optional)", () => {
    expect(findDeadPublicAssets([], "irrelevant")).toEqual([]);
  });
});
