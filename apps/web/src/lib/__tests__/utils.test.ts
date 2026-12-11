/**
 * P180 / Leg B — the utils.ts suite (the F-2 dilution map's second
 * lib-tier source at 7.1%: formatCurrency/formatDate/generateId/
 * debounce — the shared UI primitives — had never been executed by a
 * test; only cn's import side ran).
 */

import { afterEach, describe, expect, it, vi } from "vitest";
import { cn, debounce, formatCurrency, formatDate, generateId } from "../utils";

describe("cn (the clsx + tailwind-merge seam)", () => {
  it("resolves tailwind conflicts (the later class wins)", () => {
    expect(cn("px-2", "px-4")).toBe("px-4");
  });

  it("keeps non-conflicting classes and filters falsy inputs", () => {
    expect(cn("mt-2", "p-4", false && "never", undefined, "block")).toBe(
      "mt-2 p-4 block"
    );
  });

  it("composes conditional classes", () => {
    expect(cn("flex", true ? "gap-2" : "", false ? "hidden" : "")).toBe("flex gap-2");
  });
});

describe("formatCurrency (SGD)", () => {
  // the currency symbol's placement is the ICU's own choice for en-SG
  // (the jsdom runtime places "$" where the browser places "S$" — both
  // correct per the ICU data in play); the rows pin the invariants that
  // carry the behaviour: the parsing, the grouping, the decimals, the
  // sign and the NaN fallback.
  it("formats a number with grouping and two decimals", () => {
    expect(formatCurrency(1234.5)).toMatch(/1,234\.50$/);
    expect(formatCurrency(1234.5)).toContain("$");
  });

  it("parses a string value", () => {
    expect(formatCurrency("99.9")).toMatch(/99\.90$/);
  });

  it("returns the zero fallback for non-numeric input", () => {
    expect(formatCurrency("not-a-number")).toBe("S$ 0.00");
  });

  it("honours the decimals argument", () => {
    expect(formatCurrency(12.3456, 3)).toMatch(/12\.346$/);
    expect(formatCurrency(12.3456, 0)).toMatch(/12$/);
  });

  it("formats a negative amount", () => {
    expect(formatCurrency(-5)).toContain("-");
    expect(formatCurrency(-5)).toMatch(/5\.00$/);
  });
});

describe("formatDate", () => {
  it("formats an ISO date string with the default options", () => {
    expect(formatDate("2026-12-11")).toBe("11 Dec 2026");
  });

  it("accepts a Date object", () => {
    expect(formatDate(new Date("2026-12-11T00:00:00Z"))).toBe("11 Dec 2026");
  });

  it("returns the invalid marker for garbage input", () => {
    expect(formatDate("not-a-date")).toBe("Invalid date");
  });

  it("honours custom Intl options", () => {
    expect(formatDate("2026-12-11", { weekday: "short", day: "numeric" })).toBe(
      "Fri 11"
    );
  });
});

describe("generateId", () => {
  it("carries the prefix", () => {
    expect(generateId("invoice")).toMatch(/^invoice-[a-z0-9]+$/);
  });

  it("defaults the prefix", () => {
    expect(generateId()).toMatch(/^id-[a-z0-9]+$/);
  });

  it("mints distinct ids on consecutive calls", () => {
    expect(generateId("x")).not.toBe(generateId("x"));
  });
});

describe("debounce", () => {
  afterEach(() => {
    vi.useRealTimers();
  });

  it("fires once, after the delay, with the last args", () => {
    vi.useFakeTimers();
    const fn = vi.fn();
    const debounced = debounce(fn, 100);
    debounced("a");
    debounced("b");
    expect(fn).not.toHaveBeenCalled();
    vi.advanceTimersByTime(100);
    expect(fn).toHaveBeenCalledExactlyOnceWith("b");
  });

  it("resets the timer on each call (rapid calls coalesce)", () => {
    vi.useFakeTimers();
    const fn = vi.fn();
    const debounced = debounce(fn, 100);
    debounced(1);
    vi.advanceTimersByTime(80);
    debounced(2); // resets the clock
    vi.advanceTimersByTime(80);
    expect(fn).not.toHaveBeenCalled();
    vi.advanceTimersByTime(20);
    expect(fn).toHaveBeenCalledExactlyOnceWith(2);
  });
});
