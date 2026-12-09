/**
 * P152 / Leg B (audit 2's M-05) — the preview↔server parity batch: the
 * preview engine over the SHARED contract fixture
 * (docs/parity_fixtures/gst_parity_p152.json — the inputs span the
 * parity matrix; the expecteds derive from the server's own engine).
 * A drift between the preview arithmetic and the server's recompute
 * fails HERE — the parity the discipline alone used to carry.
 */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import Decimal from "decimal.js";
import { describe, expect, it } from "vitest";

import {
  GST_FRACTION,
  calculateFromLines,
  calculateLineGST,
} from "../gst-engine";

interface ParityRow {
  name: string;
  quantity: string;
  unit_price: string;
  discount_pct: string;
  tax_code: "SR" | "ZR" | "ES" | "OS" | "TX" | "BL" | "RS";
  is_bcrs_deposit: boolean;
  rate_override: string | null;
  rate: string;
  derived: {
    gross: string;
    discount_amount: string;
    line_base_2dp: string;
  };
  expected: {
    line_subtotal: string;
    gst_amount: string;
    line_total: string;
    is_bcrs_exempt: boolean;
  };
}

const FIXTURE_PATH = resolve(
  __dirname,
  "../../../../../docs/parity_fixtures/gst_parity_p152.json"
);
const rows: ParityRow[] = JSON.parse(readFileSync(FIXTURE_PATH, "utf-8"));

const eq = (actual: string, expected: string) =>
  new Decimal(actual).eq(new Decimal(expected));

describe("the preview↔server parity batch (P152/M-05 — the shared fixture)", () => {
  it("the fixture loads and spans the parity matrix (>= 10 rows)", () => {
    expect(rows.length).toBeGreaterThanOrEqual(10);
    const names = rows.map((r) => r.name);
    expect(names).toContain("THE half-up probe (gst lands exactly on .xx5)");
    expect(names).toContain("the BCRS deposit (GST-exempt)");
    expect(names).toContain("the historical-rate override (the 2023 8%)");
  });

  it.each(rows)("the line figures match the server: %s", (row) => {
    const result = calculateLineGST(
      row.quantity,
      row.unit_price,
      row.discount_pct,
      row.tax_code,
      row.is_bcrs_deposit,
      row.rate_override ?? undefined
    );
    // the derived base — the shared base-derivation arithmetic
    expect(eq(result.line_subtotal, row.derived.line_base_2dp)).toBe(true);
    // the server's own figures (the authority)
    expect(eq(result.gst_amount, row.expected.gst_amount)).toBe(true);
    expect(eq(result.line_total, row.expected.line_total)).toBe(true);
    expect(result.is_bcrs_exempt).toBe(row.expected.is_bcrs_exempt);
  });

  it("the invoice totals equal the sum of the server's line figures", () => {
    // the non-override rows only: the engine's rateOverride map is
    // per TAX-CODE (applied to every line of that code) — mixing the
    // historical-rate row in would re-rate every SR line
    const plainRows = rows.filter((r) => !r.rate_override);
    const { totals } = calculateFromLines(
      plainRows.map((row, i) => ({
        id: `line-${i}`,
        description: row.name,
        quantity: row.quantity,
        unit_price: row.unit_price,
        discount_pct: row.discount_pct,
        tax_code: row.tax_code,
        is_bcrs_deposit: row.is_bcrs_deposit,
      }))
    );
    // the engine's contract: the BCRS base rides bcrs_deposit_total
    // (never the subtotal); the subtotal is the taxable lines only
    const taxableRows = plainRows.filter((r) => !r.is_bcrs_deposit);
    const bcrsRows = plainRows.filter((r) => r.is_bcrs_deposit);
    const expectedSubtotal = taxableRows
      .reduce((acc, r) => acc.plus(new Decimal(r.derived.line_base_2dp)), new Decimal(0))
      .toFixed(4);
    const expectedGst = taxableRows
      .reduce((acc, r) => acc.plus(new Decimal(r.expected.gst_amount)), new Decimal(0))
      .toFixed(4);
    const expectedBcrs = bcrsRows
      .reduce((acc, r) => acc.plus(new Decimal(r.derived.line_base_2dp)), new Decimal(0))
      .toFixed(4);
    expect(eq(totals.subtotal, expectedSubtotal)).toBe(true);
    expect(eq(totals.gst_amount, expectedGst)).toBe(true);
    expect(eq(totals.bcrs_deposit_total, expectedBcrs)).toBe(true);
  });

  it("the constants pin (the shared contract): GST_FRACTION = 9/109", () => {
    // the IRAS tax-fraction for GST-inclusive extraction at 9%
    expect(GST_FRACTION.toFixed(10)).toBe("0.0825688073");
  });
});
