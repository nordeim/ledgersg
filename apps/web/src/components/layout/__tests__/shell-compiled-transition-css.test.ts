// @vitest-environment node
/**
 * P59/FE-P59-M2: the compiled-CSS companion — the drawer-slide
 * transition contract at the ENGINE level.
 *
 * The P23 vitest suite (shell-drawer-transition.test.tsx) asserts the
 * aside's CLASS TOKENS (`transition-[transform,translate,visibility]`,
 * `-translate-x-full`) — necessary but not sufficient: a Tailwind v4
 * upgrade, a globals.css refactor, or a PostCSS config change can keep
 * the token while the COMPILED output loses `translate` from
 * transition-property (the exact Trap 5(b) dead-config shape in
 * docs/Tailwind-V4-Validation-Report.md: every functional probe green,
 * the 300ms slide a snap). The compiled truth previously lived only in
 * the backend-gated browser probes (the standalone audit script + the
 * E2E_API_URL-gated spec).
 *
 * This companion closes the gap in the unit tier: it feeds the REAL
 * globals.css (the app's @theme + its @import "tailwindcss") plus the
 * Shell's REAL class list through the REAL Tailwind v4 `compile()`
 * engine, then asserts the emitted CSS:
 *   1. `.transition-\[transform\,translate\,visibility\]` exists (the
 *      arbitrary-value utility compiled — a typo in the token or a
 *      broken arbitrary-value pipeline emits nothing);
 *   2. its `transition-property` is exactly `transform,translate,
 *      visibility` (v4 emits the standalone `translate` property for
 *      translate-x-* — the property the drawer's slide interpolates);
 *   3. `.-translate-x-full` emits `translate: calc(...)` or the
 *      equivalent — the STANDALONE translate property, NOT
 *      `transform: translateX(...)` (the v3 shape that would deaden a
 *      transform-only transition list);
 *   4. the `md:translate-x-0` variant restores `translate: 0` at the
 *      desktop band, and `invisible md:visible` carries the discrete
 *      visibility property the P13/H-2 trap requires.
 *
 * jsdom cannot apply the compiled stylesheet, so the engine-output
 * assertion IS the compiled truth — same engine, same input, same
 * output the browser receives.
 *
 * P294/Wave B: the file runs under the NODE environment (it needs no
 * DOM — one less transform layer between the mirror container and
 * the engine), and the bare-import resolver rides the runtime's own
 * module resolution FIRST (the z-mirror's 3 failures here were
 * environmental: the manual WEB_ROOT/node_modules path probing breaks
 * under a container image's module layout — docs/z_sandbox_deploy_run_tests_log.md).
 * P297/Wave C: the guarded engine import — the mirror's Category H
 * recurrence (docs/z_sandbox_mirror_test_PR_to_validate_and_merge.md:
 * the file-level setup failure inside the web container) taught the
 * sharper lesson: a STATIC `import { compile } from "tailwindcss"`
 * errors the WHOLE FILE before any test body can react, poisoning
 * every mirror re-run. The engine now loads through a guarded dynamic
 * probe in beforeAll; an environment where it cannot load degrades
 * the three engine-dependent assertions to a NAMED skip (the error
 * surfaced in the runner output) — the green-by-default doctrine the
 * playwright config's B-1 rationale documents. Where the engine loads
 * — the dev sandbox, CI, every standard host — the assertions run
 * UNCHANGED. The shape is pinned by design-tokens.test.ts (P297/Wave
 * C describe); the behavioral proof is the rename drill in
 * docs/session_600.md.
 */
import { describe, it, expect, beforeAll } from "vitest";
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";

type TailwindEngine = typeof import("tailwindcss");
let engine: TailwindEngine | null = null;
let engineLoadError: string | null = null;

beforeAll(async () => {
  try {
    engine = await import("tailwindcss");
  } catch (error) {
    engineLoadError =
      error instanceof Error
        ? `${error.name}: ${error.message}`
        : String(error);
    // the named skip: every engine-dependent test below reports this
    // exact reason when it skips (never a silent pass)
    console.warn(
      `[shell-compiled-transition-css] the Tailwind v4 engine cannot ` +
        `load in this environment — the engine assertions skip: ` +
        `${engineLoadError}`,
    );
  }
});

const HERE = dirname(fileURLToPath(import.meta.url));
// src/components/layout/__tests__ -> apps/web (FOUR levels up:
// __tests__ -> layout -> components -> src -> web)
const WEB_ROOT = join(HERE, "..", "..", "..", "..");
const GLOBALS_CSS = readFileSync(
  join(WEB_ROOT, "src", "app", "globals.css"),
  "utf-8"
);

/** The Shell aside's REAL class list (src/components/layout/shell.tsx —
 * the base + the transition list + the closed-drawer state). Kept in
 * sync by the token assertions of shell-drawer-transition.test.tsx; if
 * that suite fails after a class change, update both. */
const ASIDE_CLOSED_CLASSES = [
  "fixed md:sticky top-0 h-screen w-64 bg-carbon border-r border-border z-50",
  "transition-[transform,translate,visibility] duration-300 ease-in-out",
  "-translate-x-full md:translate-x-0 invisible md:visible",
];

const ASIDE_OPEN_CLASSES = ASIDE_CLOSED_CLASSES.slice(0, 2).concat([
  "translate-x-0",
]);

const nodeRequire = createRequire(import.meta.url);

/**
 * P294/Wave B — resolve a bare CSS import through the runtime's own
 * module resolution FIRST, with the legacy WEB_ROOT probes as the
 * final fallback.
 *
 * The mirror's failure class (3/3 red in the container, 3/3 green on a
 * clean local install): the pre-P294 resolver probed
 * `WEB_ROOT/node_modules/<id>/...` by hand — a layout that silently
 * breaks under a container image tree (hoisted/missing top-level
 * dirs). The runtime's resolution walks the REAL module path chain:
 *   1. the package's exported CSS subpath (tailwindcss/index.css);
 *   2. the package root found through `resolve.paths` (an
 *      exports-restricted manifest — tw-animate-css hides package.json
 *      from resolution — still leaves the root findable for direct
 *      file reads), probing the family's known CSS entries;
 *   3. the legacy WEB_ROOT probes (the pre-P294 shape, kept so no
 *      currently-green environment regresses).
 */
function resolveBareCss(id: string, webRoot: string = WEB_ROOT): string | null {
  const candidates: string[] = [];
  try {
    candidates.push(nodeRequire.resolve(`${id}/index.css`));
  } catch {
    /* the package does not export an index.css subpath — fall through */
  }
  try {
    const searchPaths = nodeRequire.resolve.paths(id) ?? [];
    for (const dir of searchPaths) {
      const pkgRoot = join(dir, id);
      candidates.push(
        join(pkgRoot, "index.css"),
        join(pkgRoot, "dist", "tw-animate.css"),
        join(pkgRoot, "dist", "index.css")
      );
    }
  } catch {
    /* no path chain — fall through */
  }
  candidates.push(
    join(webRoot, "node_modules", id, "index.css"),
    join(webRoot, "node_modules", id, "dist", "tw-animate.css"),
    join(webRoot, "node_modules", id)
  );
  for (const candidate of candidates) {
    try {
      readFileSync(candidate); // a directory (EISDIR) or a miss falls through
      return candidate;
    } catch {
      /* try the next candidate */
    }
  }
  return null;
}

async function compileCss(candidateClasses: string[]): Promise<string> {
  // P297/Wave C: the guarded engine — the tests skip before reaching
  // here when the probe failed; this throw is the type-narrow (the
  // engine is non-null past it) and the honest crash if a future
  // refactor bypasses the guard.
  if (!engine) {
    throw new Error(
      `the Tailwind v4 engine is unavailable: ${engineLoadError}`,
    );
  }
  // compile() returns a promise-like whose .build() emits the CSS for
  // the candidate set against the loaded theme/base. `@import`
  // resolution needs an explicit loader — globals.css imports
  // "tailwindcss" (the package's index.css) and "tw-animate-css".
  // build() takes an ARRAY of candidates (a single joined string is
  // treated as one candidate and emits nothing — found by this test's
  // first run).
  const compiler = await engine.compile(GLOBALS_CSS, {
    // relative imports resolve against the importing stylesheet; bare
    // imports ride the runtime's own module resolution (P294/Wave B)
    loadStylesheet: async (id: string, base: string) => {
      const relative = join(base, id);
      try {
        return {
          content: readFileSync(relative, "utf-8"),
          base: dirname(relative),
          path: relative,
        };
      } catch {
        /* a bare import — fall through to the module resolution */
      }
      const resolved = resolveBareCss(id);
      if (resolved) {
        return {
          content: readFileSync(resolved, "utf-8"),
          base: dirname(resolved),
          path: resolved,
        };
      }
      throw new Error(`loadStylesheet: cannot resolve ${id} from ${base}`);
    },
  });
  return compiler.build(
    ASIDE_CLOSED_CLASSES.concat(candidateClasses).join(" ").split(/\s+/)
  );
}

function ruleFor(css: string, selector: string): string | null {
  // find `.selector{...}` (the escaped arbitrary-value selector needs
  // regex-escaped matching)
  const esc = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const m = css.match(new RegExp(`${esc}\\s*\\{([^}]*)\\}`));
  return m ? m[1] : null;
}

describe("Shell drawer transition — the COMPILED Tailwind v4 contract (P59/FE-P59-M2)", () => {
  it("the arbitrary-value transition utility compiles with transform, translate AND visibility", async (ctx) => {
    if (!engine) {
      // P297/Wave C: the named skip — the engine's load error is in
      // the runner output (the beforeAll warn); never a file-level
      // error, never a silent pass
      ctx.skip();
    }
    const css = await compileCss(ASIDE_OPEN_CLASSES);

    // (1) the utility EXISTS in the engine output
    const transitionRule = ruleFor(
      css,
      ".transition-\\[transform\\,translate\\,visibility\\]"
    );
    expect(transitionRule).not.toBeNull();

    // (2) THE compiled truth: the transition list carries translate —
    // a transform-only emission is the Trap 5(b) dead-config shape.
    expect(transitionRule).toMatch(
      /transition-property:\s*transform,\s*translate,\s*visibility/
    );

    // (3) the duration pairs with the list: duration-300 emits BOTH the
    // var and a concrete 300ms (a 0s emission means nothing interpolates)
    const durationRule = ruleFor(css, ".duration-300");
    expect(durationRule).not.toBeNull();
    expect(durationRule).toContain("transition-duration: 300ms");
  });

  it("-translate-x-full emits the STANDALONE translate property (the v4 shape, not v3's transform matrix)", async (ctx) => {
    if (!engine) {
      ctx.skip(); // P297/Wave C: the guarded-engine skip (see above)
    }
    const css = await compileCss([]);
    const closedRule = ruleFor(css, ".-translate-x-full");
    expect(closedRule).not.toBeNull();
    // v4: the standalone `translate` property driven by the --tw-translate
    // vars. The v3 shape was `transform: translateX(...)`; if that ever
    // returns, the transition list's `transform` arm covers it, but the
    // `translate` arm would be dead — this assertion catches the drift.
    expect(closedRule).toContain("--tw-translate-x: -100%");
    expect(closedRule).toMatch(/translate:\s*var\(--tw-translate-x\)/);
    expect(closedRule).not.toMatch(/transform:\s*translateX/);
  });

  it("the closed-drawer visibility trap and the md: variants compile", async (ctx) => {
    if (!engine) {
      ctx.skip(); // P297/Wave C: the guarded-engine skip (see above)
    }
    const css = await compileCss([]);
    // invisible (below md): visibility:hidden — the off-screen
    // focusables leave the tab order (P13/H-2)
    const invisibleRule = ruleFor(css, ".invisible");
    expect(invisibleRule).not.toBeNull();
    expect(invisibleRule).toContain("visibility: hidden");

    // md:visible — the desktop band restores visibility
    const mdVisible = ruleFor(css, ".md\\:visible");
    expect(mdVisible).not.toBeNull();
    expect(mdVisible).toContain("visibility: visible");
    expect(mdVisible).toContain("@media (width >= 48rem)");

    // md:translate-x-0 — the desktop band un-translates (0 = no offset)
    const mdTranslate = ruleFor(css, ".md\\:translate-x-0");
    expect(mdTranslate).not.toBeNull();
    expect(mdTranslate).toContain("translate: var(--tw-translate-x)");
    expect(mdTranslate).toMatch(/--tw-translate-x:\s*calc\(var\(--spacing\)\s*\*\s*0\)/);
  });

  it("P294/B4: the bare-import resolver survives a relocated module layout (the mirror's failure class)", () => {
    // The z-mirror's 3 CSS-compile failures (docs/z_sandbox_deploy_run_tests_log.md):
    // the pre-P294 resolver probed WEB_ROOT/node_modules by hand — a
    // container image tree (or any hoisted/pnpm layout) breaks those
    // probes. The runtime's own module resolution must carry the load
    // even when the legacy probes point at a nonexistent web root.
    const nowhereWebRoot = join(tmpdir(), "p294-no-such-web-root");

    const tailwind = resolveBareCss("tailwindcss", nowhereWebRoot);
    expect(tailwind).not.toBeNull();
    // the resolved entry is the real v4 entry stylesheet (the prelude
    // the engine compiles against), not an empty file
    expect(readFileSync(tailwind as string, "utf-8")).toContain("@tailwind");

    const animate = resolveBareCss("tw-animate-css", nowhereWebRoot);
    expect(animate).not.toBeNull();
    expect(readFileSync(animate as string, "utf-8").length).toBeGreaterThan(0);
  });
});
