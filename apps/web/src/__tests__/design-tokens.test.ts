/**
 * Design-token contract gates (P17/FE-M1, FE-L2).
 *
 * Tailwind v4 generates utilities ONLY for tokens that exist in the
 * CSS-first @theme block — an unknown utility silently compiles to
 * nothing. The audit found 14 usages of text-success/bg-success across
 * 10 files with no --color-success token: the PAID badge rendered
 * white-on-transparent and every green financial-status semantic
 * silently vanished. These gates read the token source directly (the
 * compiled CSS is a build artifact — the source is the contract).
 */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { beforeAll, describe, expect, it } from "vitest";

const globalsCss = readFileSync(
  resolve(__dirname, "../app/globals.css"),
  "utf-8",
);

function themeToken(name: string): string | undefined {
  const match = globalsCss.match(new RegExp(`--${name}:\\s*([^;]+);`));
  return match?.[1]?.trim();
}

describe("design tokens (P17/FE-M1, FE-L2)", () => {
  it("defines --color-success (the status-green the components already use)", () => {
    const value = themeToken("color-success");
    expect(value, "--color-success must exist in @theme").toBeDefined();
    // The palette header documents it: "Status Only: #00FF94 (Pure neon
    // for badges/icons)" — the token must be that documented value.
    expect(value).toBe("#00FF94");
  });

  it("documents the token in the palette comment block", () => {
    // The palette header already promises the status green; the token
    // living in @theme is what makes the classes real.
    expect(globalsCss).toMatch(/Status Only:\s*#00FF94/i);
  });
});

describe("Tailwind v4 compiled-utility gates (P18/FE-L1)", () => {
  /**
   * The tailwindcss-animate family (animate-in/out, fade-in-0, zoom-in-95,
   * slide-in-from-*, slide-out-to-*) is a v3 PLUGIN vocabulary — in v4 it
   * silently compiles to NOTHING unless the v4-native replacement
   * (tw-animate-css) is imported. The Radix primitives (dialog, select,
   * toast) carry these classes: their enter/exit animations died in the
   * v4 migration. This gate compiles the real source through the repo's
   * own @tailwindcss/postcss pipeline and asserts the utilities exist.
   *
   * P297/Wave C: the guarded pipeline — the mirror web container's
   * Category H failure (the file errored at setup when the native
   * postcss pipeline could not load) degrades to a NAMED skip on the
   * compiled-dependent assertions; the source-level assertions above
   * and the dependency-vocabulary check below keep running. Where the
   * pipeline loads — the sandbox, CI, every standard host — everything
   * runs UNCHANGED. The shape is pinned by this file's own P297
   * describe (below); the behavioral proof is the rename drill in
   * docs/session_600.md.
   */
  let compiled: string;
  let compilePipelineError: string | null = null;

  beforeAll(async () => {
    try {
      const { default: postcss } = await import("postcss");
      const { default: tailwind } = await import("@tailwindcss/postcss");
      const { resolve } = await import("node:path");
      const globals = readFileSync(resolve(__dirname, "../app/globals.css"), "utf-8");
      const result = await postcss([tailwind()]).process(
        globals + `\n@source "${resolve(__dirname, "..")}";`,
        { from: resolve(__dirname, "../app/globals.css") }
      );
      compiled = result.css;
    } catch (error) {
      compilePipelineError =
        error instanceof Error
          ? `${error.name}: ${error.message}`
          : String(error);
      console.warn(
        `[design-tokens] the @tailwindcss/postcss pipeline cannot load ` +
          `in this environment — the compiled-utility assertions skip: ` +
          `${compilePipelineError}`,
      );
    }
  });

  it("imports the v4-native animate vocabulary (tw-animate-css)", async () => {
    const { resolve } = await import("node:path");
    const pkg = JSON.parse(readFileSync(resolve(__dirname, "../../package.json"), "utf-8"));
    expect(pkg.dependencies?.["tw-animate-css"], "the v4-native replacement must be a dependency").toBeDefined();
    expect(globalsCss).toMatch(/@import\s+"tw-animate-css"/);
  });

  // P297/Wave C: the guarded-pipeline skip — `ctx.skip()` at the test
  // boundary (the it.each form does NOT pass vitest's TestContext to
  // its rows in vitest 4.1.12, and `it.skipIf(fn)` treats a FUNCTION
  // argument as truthy-always — both probed live during this wave; the
  // per-it registration loop below gives every row its own context).
  // The named reason rides the beforeAll console.warn — never a silent
  // pass, never a file-level error.
  it("the new-organisation checkbox accent compiles against the real token (P21/FE-L1 — accent-primary was dead)", (ctx) => {
    if (compilePipelineError !== null) {
      ctx.skip();
    }
    // `accent-primary` needed a nonexistent --color-primary; the pinned
    // arbitrary form compiles to a real accent-color rule.
    expect(compiled).toContain("accent-color: var(--color-accent-primary)");
  });

  const RADIX_UTILITIES = [
    "animate-in",
    "animate-out",
    "fade-in-0",
    "fade-out-0",
    "zoom-in-95",
    "zoom-out-95",
    "slide-in-from-top-2",
    "slide-out-to-right-full",
  ] as const;
  for (const utility of RADIX_UTILITIES) {
    it(`${utility} compiles to real CSS (the Radix primitives use it)`, (ctx) => {
      if (compilePipelineError !== null) {
        ctx.skip(); // P297/Wave C: the guarded-pipeline skip
      }
      expect(compiled, `the compiled CSS must contain .${utility}`).toContain(`.${utility}`);
    });
  }
});

describe("the compile engine's honest skip (P297/Wave C — the mirror's Category H closure)", () => {
  /**
   * P297/Wave C: the z-mirror web container's vitest run failed the two
   * compile-engine files at SETUP (docs/z_sandbox_mirror_test_PR_to_validate_
   * and_merge.md, Category H) — an environment where the Tailwind v4
   * engine cannot load must degrade to a NAMED skip, never a file-level
   * error that poisons the whole mirror re-run. This pin locks the
   * guarded-import SHAPE: both engine-dependent files must load the
   * engine through a guarded dynamic import (the static import is the
   * regression this pin exists to catch — a static `import { compile }
   * from "tailwindcss"` errors the whole file before any test body can
   * skip). The behavioral proof is the rename drill recorded in
   * docs/session_600.md (node_modules/tailwindcss moved aside → the
   * compile tests answer SKIPPED, never ERRORED).
   */
  const SHELL_COMPILED_TEST = resolve(
    __dirname,
    "../components/layout/__tests__/shell-compiled-transition-css.test.ts",
  );

  it("shell-compiled-transition-css loads the engine through the guarded dynamic import (never a static import)", () => {
    const source = readFileSync(SHELL_COMPILED_TEST, "utf-8");
    // the guard: the dynamic import probe + the typed engine holder
    expect(source).toContain('await import("tailwindcss")');
    expect(source).toContain("P297/Wave C");
    // the regression shape: a STATIC tailwindcss import errors the whole
    // file at load time (the mirror's Category H failure mode)
    expect(source).not.toMatch(/^import\s*\{[^}]*\}\s*from\s*"tailwindcss"/m);
  });

  it("this file guards its own compiled-utility gate with the same engine probe", () => {
    const source = readFileSync(__filename, "utf-8");
    expect(source).toContain("compilePipelineError");
    // the guarded skip at the test boundary (ctx.skip — the it.each
    // rows cannot reach the TestContext in vitest 4.1.12, so the
    // per-it registration loop carries it)
    expect(source).toMatch(/ctx\.skip\(\)/);
  });
});
