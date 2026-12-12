/**
 * P201 (audits 2026-12-12_3 N-1 / _5 R5-L1 / _7 R3-N1) — the
 * safe-redirect guard's own rows: the backslash-blind open-redirect
 * residual at all three login sites.
 *
 * The audits' measured truth: the guard
 * `requested.startsWith("/") && !requested.startsWith("//")` accepts
 * `/\evil.com` — WHATWG normalizes `\` to `/` in special URLs, so the
 * browser (and Next's router) treat it as a protocol-relative hop the
 * path-only check cannot see. The fix is the shared `safeRedirect`:
 * backslash-refused, `new URL(origin)`-parsed, origin-checked, with
 * the same-origin path+query preserved verbatim.
 */
import { describe, expect, it } from "vitest";

import { DEFAULT_REDIRECT, safeRedirect } from "@/lib/safe-redirect";

describe("safeRedirect — P201 the backslash-blind redirect guard", () => {
  it("refuses the audit's own shape: /\\evil.com (WHATWG normalizes to a protocol hop)", () => {
    expect(safeRedirect("/\\evil.com")).toBe(DEFAULT_REDIRECT);
  });

  it("refuses protocol-relative //evil.com", () => {
    expect(safeRedirect("//evil.com")).toBe(DEFAULT_REDIRECT);
  });

  it("refuses a backslash anywhere in the param (mid-path included)", () => {
    expect(safeRedirect("/quotes/\\evil")).toBe(DEFAULT_REDIRECT);
    expect(safeRedirect("/\\//evil.com")).toBe(DEFAULT_REDIRECT);
  });

  it("refuses absolute off-site URLs", () => {
    expect(safeRedirect("https://evil.com/x")).toBe(DEFAULT_REDIRECT);
    expect(safeRedirect("http://evil.example/path?q=1")).toBe(DEFAULT_REDIRECT);
  });

  it("refuses the param-less and empty shapes to the default", () => {
    expect(safeRedirect(null)).toBe(DEFAULT_REDIRECT);
    expect(safeRedirect(undefined)).toBe(DEFAULT_REDIRECT);
    expect(safeRedirect("")).toBe(DEFAULT_REDIRECT);
  });

  it("refuses the bare-word shape (no leading slash)", () => {
    expect(safeRedirect("dashboard")).toBe(DEFAULT_REDIRECT);
    expect(safeRedirect("evil.com")).toBe(DEFAULT_REDIRECT);
  });

  it("preserves a same-origin path verbatim", () => {
    expect(safeRedirect("/dashboard")).toBe("/dashboard");
    expect(safeRedirect("/quotes/QT-0001")).toBe("/quotes/QT-0001");
  });

  it("preserves the same-origin path WITH its query and hash", () => {
    expect(safeRedirect("/dashboard?next=/quotes#top")).toBe(
      "/dashboard?next=/quotes#top",
    );
  });
});
