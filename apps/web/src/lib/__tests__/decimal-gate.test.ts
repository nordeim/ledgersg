/**
 * P323/Wave B — the shared decimal-gate module's own unit family.
 *
 * The three exports carry the dialog family's bound arithmetic; the
 * rows pin the exact parity with the backend's own Decimal
 * behaviour (parse tolerance, the exponent expansion, the trailing
 * zeros, the at-bound value, the float64-imprecision immunity).
 */

import { describe, expect, it } from "vitest";

import {
  decimalPlacesOf,
  integerDigitsOf,
  isParseableDecimal,
  significantDecimalPlacesOf,
} from "../decimal-gate";

describe("isParseableDecimal — the parse+finite pair (the backend mirror)", () => {
  it("accepts the plain, whitespace-padded and scientific forms exactly like Decimal", () => {
    for (const value of ["50.00", " 50.00 ", "1e3", "1.5E2", ".5", "5.", "-3.25"]) {
      expect(isParseableDecimal(value), `value: ${value}`).toBe(true);
    }
  });

  it("refuses the malformed and emptied forms exactly like Decimal", () => {
    for (const value of ["", "   ", "abc", "50.00.00", "1_000", "0x50"]) {
      expect(isParseableDecimal(value), `value: ${value}`).toBe(false);
    }
  });

  it("refuses the non-finite pair the backend's finite gate refuses", () => {
    for (const value of ["Infinity", "-Infinity", "NaN", "inf", "nan", "1e999"]) {
      expect(isParseableDecimal(value), `value: ${value}`).toBe(false);
    }
  });
});

describe("decimalPlacesOf — the expanded-form fraction count", () => {
  it("counts the literal fraction digits (trailing zeros count — the Decimal.as_tuple parity)", () => {
    expect(decimalPlacesOf("1.00001")).toBe(5);
    expect(decimalPlacesOf("1.20")).toBe(2);
    expect(decimalPlacesOf("0")).toBe(0);
    expect(decimalPlacesOf("5.")).toBe(0);
    expect(decimalPlacesOf(".5")).toBe(1);
  });

  it("expands the exponent form exactly the way Decimal does", () => {
    expect(decimalPlacesOf("1e-5")).toBe(5); // 0.00001
    expect(decimalPlacesOf("1e-7")).toBe(7); // 0.0000001
    expect(decimalPlacesOf("1.2345e2")).toBe(2); // 123.45
    expect(decimalPlacesOf("1.2e3")).toBe(0); // 1200
    expect(decimalPlacesOf("1e3")).toBe(0); // 1000
  });

  it("P324/L-01: keeps the magnitude the exponent branch's leading zeros carry", () => {
    // r5's own row + the fresh-eyes same-class finds (validated live
    // this session): the pre-fix branch stripped the leading zeros
    // BEFORE computing the point, so "0.0000001e0" counted 1 decimal
    // place instead of 7 — the exponent-form-only class (the plain
    // branch was always correct).
    expect(decimalPlacesOf("0.0000001e0")).toBe(7); // 0.0000001
    expect(decimalPlacesOf("0.0000001e1")).toBe(6); // 0.000001
    expect(decimalPlacesOf("0.001e2")).toBe(1); // 0.1
    expect(decimalPlacesOf("0.5e0")).toBe(1); // 0.5
    expect(decimalPlacesOf("00.5e0")).toBe(1); // 0.5 — doubled leading zeros
    expect(decimalPlacesOf("10e-1")).toBe(1); // 1.0 — the trailing zero counts
  });

  it("answers null for the non-parseable forms", () => {
    expect(decimalPlacesOf("abc")).toBeNull();
    expect(decimalPlacesOf("")).toBeNull();
    expect(decimalPlacesOf("Infinity")).toBeNull();
  });

  it("P330/L-01: bounds the exponent expansion before any repeat/slice (the RangeError class)", () => {
    // the 2026-12-29 audit reports 1/2/4/5, each EXECUTING the module:
    // "1e-999999999" and "0e999999999" are finite for Number() (they
    // underflow/overflow to a finite 0 or pass the isFinite gate) but
    // the point position then drove "0".repeat(~1e9) — a RangeError
    // (or an enormous allocation) instead of an inline validation
    // verdict. An expansion beyond the ceiling answers null (the
    // unrepresentable verdict), never a throw.
    expect(() => decimalPlacesOf("1e-999999999")).not.toThrow();
    expect(decimalPlacesOf("1e-999999999")).toBeNull();
    expect(() => decimalPlacesOf("0e999999999")).not.toThrow();
    expect(decimalPlacesOf("0e999999999")).toBeNull();
    expect(decimalPlacesOf("1e-100")).toBeNull();
    expect(integerDigitsOf("1e100")).toBeNull();
    expect(decimalPlacesOf("1" + "0".repeat(80))).toBeNull();
    // within the ceiling the counts stay exact (the honest verdicts
    // the downstream NUMERIC(19,4) domain gate reads)
    expect(decimalPlacesOf("1e-30")).toBe(30);
    expect(integerDigitsOf("1e30")).toBe(31);
    expect(decimalPlacesOf("1e-5")).toBe(5);
  });
});

describe("significantDecimalPlacesOf — the DRF value-equality mirror", () => {
  it("strips the trailing zeros the DRF quantize-then-compare tolerates", () => {
    expect(significantDecimalPlacesOf("90.0000")).toBe(0); // quantises to itself
    expect(significantDecimalPlacesOf("900.00")).toBe(0); // == 900, moves nowhere
    expect(significantDecimalPlacesOf("1.20")).toBe(1); // == 1.2
    expect(significantDecimalPlacesOf("0")).toBe(0);
  });

  it("counts the moving third place the DRF precision check refuses", () => {
    expect(significantDecimalPlacesOf("1.005")).toBe(3);
    expect(significantDecimalPlacesOf("1.00001")).toBe(5);
  });

  it("expands the exponent form and answers null for non-parseable values", () => {
    expect(significantDecimalPlacesOf("1e-5")).toBe(5);
    expect(significantDecimalPlacesOf("abc")).toBeNull();
    expect(significantDecimalPlacesOf("Infinity")).toBeNull();
  });
});

describe("integerDigitsOf — the expanded-form whole count", () => {
  it("counts the integer digits of the plain and at-bound forms", () => {
    expect(integerDigitsOf("999999999999999.9999")).toBe(15); // the NUMERIC(19,4) at-bound value
    expect(integerDigitsOf("1e15")).toBe(16); // over the column's head
    expect(integerDigitsOf("0.5")).toBe(0);
    expect(integerDigitsOf("0005.10")).toBe(1);
    expect(integerDigitsOf("123")).toBe(3);
    // P324/L-01: the exponent-branch magnitude rows — the pre-fix
    // leading-zero strip miscounted these too
    expect(integerDigitsOf("0.001e2")).toBe(0); // 0.1 -> 0 integer digits
    expect(integerDigitsOf("0.5e0")).toBe(0); // 0.5 -> 0
    expect(integerDigitsOf("10e-1")).toBe(1); // 1.0 -> 1
  });

  it("expands the exponent form exactly the way Decimal does", () => {
    expect(integerDigitsOf("1e14")).toBe(15); // 100000000000000 — at bound
    expect(integerDigitsOf("1.2e3")).toBe(4); // 1200
    expect(integerDigitsOf("5e-5")).toBe(0); // 0.00005
  });

  it("answers null for the non-parseable forms", () => {
    expect(integerDigitsOf("abc")).toBeNull();
    expect(integerDigitsOf("Infinity")).toBeNull();
  });

  it("the float64-imprecision immunity: the at-bound value never misjudges through the float", () => {
    // Number("999999999999999.9999") rounds UP to exactly 10^15 (the
    // float's own 17-significant-digit limit) — a naive float-based
    // magnitude check would refuse the column's own at-bound value.
    // The counters stay on the string's truth.
    expect(Number("999999999999999.9999")).toBe(1000000000000000);
    expect(integerDigitsOf("999999999999999.9999")).toBe(15);
    expect(decimalPlacesOf("999999999999999.9999")).toBe(4);
  });
});
