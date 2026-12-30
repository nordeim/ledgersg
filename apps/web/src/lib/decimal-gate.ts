/**
 * P323/Wave B — the shared client-side mirror of the backend's
 * Decimal-bound family.
 *
 * The P322 wave closed the review-figures dialog's own two bounds
 * with a dialog-local `isParseableDecimal` (the exact mirror of the
 * backend's parse+finite pair). The P323 same-class sweep found four
 * more members of the round-trip rider family (the coverage dialog
 * with NO numeric gates at all; the payment / declare-final /
 * retained-assets dialogs with positive-only refines the Infinity
 * class passes) — this module is the one canonical seam the whole
 * dialog family now shares, so every member mirrors its own lane's
 * backend bounds from the same arithmetic.
 *
 * The two counters ride the STRING's expanded form, never the float:
 * float64's 17-significant-digit precision loss cannot misjudge the
 * at-bound value 999999999999999.9999 (Number() rounds it up to 10^15,
 * but the string carries the truth). The exponent form expands
 * exactly the way Decimal does ("1e-5" denotes 0.00001 → 5 decimal
 * places; "1.2345e2" denotes 123.45 → 2), and trailing zeros count —
 * the same count `Decimal.as_tuple().exponent` carries ("1.20" is 2
 * decimal places at both tiers).
 */

/** The Decimal grammar — the forms Decimal() itself parses: an
 * optional sign, digits with an optional single point, an optional
 * exponent. The grammar gate matters because JS's Number() is
 * LOOSER than Decimal: it parses the hex/binary/octal LITERAL
 * forms ("0x50" → 80, "0b101" → 5) that Decimal refuses — the
 * helper must never accept a form its own backend refuses. */
const DECIMAL_GRAMMAR = /^[+-]?(\d+(\.\d*)?|\.\d+)(e[+-]?\d+)?$/i;

/** The parse+finite pair — the exact mirror of the backend's own
 * first two gates (Decimal refuses "abc"/"50.00.00"/""/"0x50";
 * it PARSES "inf"/"nan"/"1e999" so the finite pair + the magnitude
 * bound refuse them; whitespace and scientific notation tolerate,
 * at both tiers). */
export function isParseableDecimal(value: string): boolean {
  const raw = value.trim();
  return (
    raw !== "" &&
    DECIMAL_GRAMMAR.test(raw) &&
    Number.isFinite(Number(raw))
  );
}

type ExpandedDecimal = {
  integerDigits: string;
  fractionDigits: string;
};

/** P330/L-01 (the 2026-12-29 audit reports 1/2/4/5 — each EXECUTING
 * this module): the expansion ceiling. "1e-999999999" and
 * "0e999999999" are FINITE for Number() (they underflow or carry a
 * zero mantissa), so the finiteness gate passed them and the point
 * position then drove "0".repeat(~1e9) — a RangeError (or an enormous
 * allocation) instead of a validation verdict. Any expansion beyond
 * this many digits answers null (the unrepresentable verdict); within
 * it the counts stay exact (the NUMERIC(19,4) domain gate downstream
 * reads them — "1e-30" is honestly 30 places). */
const MAX_EXPANSION_DIGITS = 64;

/** The exact expansion of a numeric string into its integer and
 * fraction digit strings — null when the value does not parse.
 * The expansion is positional arithmetic on the literal digits
 * (the exponent shifts the point), never a float round-trip. */
function expandDecimal(value: string): ExpandedDecimal | null {
  const raw = value.trim();
  if (raw === "" || !Number.isFinite(Number(raw))) {
    return null;
  }
  const body = raw.replace(/^[+-]/, "");
  if (!/e/i.test(body)) {
    const [integerPart = "", fractionPart = ""] = body.split(".");
    if (!/^\d*$/.test(integerPart) || !/^\d*$/.test(fractionPart)) {
      // "1.2.3" and friends: Number() already refused them, but the
      // guard keeps the expansion honest for callers that skip the
      // parse gate.
      return null;
    }
    if (integerPart.length + fractionPart.length > MAX_EXPANSION_DIGITS) {
      return null;
    }
    return {
      integerDigits: integerPart.replace(/^0+/, ""),
      fractionDigits: fractionPart,
    };
  }
  const mantissa = body.toLowerCase().split("e")[0];
  const exponentRaw = body.toLowerCase().split("e")[1];
  const exponent = Number.parseInt(exponentRaw, 10);
  if (!Number.isFinite(exponent) || !/^\d*(\.\d*)?$/.test(mantissa)) {
    return null;
  }
  const [integerPart = "", fractionPart = ""] = mantissa.split(".");
  // P324/L-01 (r5's own row + the same-class finds, validated live):
  // the point position counts the UNSTRIPPED integer-part digits —
  // the pre-fix branch stripped the leading zeros from ``digits``
  // BEFORE computing the point, so "0.0000001e0" counted 1 decimal
  // place instead of 7 and "0.001e2" counted 0 instead of 1 (the
  // magnitude the leading zeros carry was silently erased; the plain
  // no-exponent branch was always correct). The strip moves to the
  // integer-digits OUTPUT only — the fraction keeps its
  // magnitude-carrying zeros.
  const digits = integerPart + fractionPart;
  const point = integerPart.length + exponent;
  if (
    digits.length > MAX_EXPANSION_DIGITS ||
    point > digits.length + MAX_EXPANSION_DIGITS ||
    -point > MAX_EXPANSION_DIGITS
  ) {
    return null;
  }
  if (point >= digits.length) {
    return {
      integerDigits: (digits + "0".repeat(point - digits.length)).replace(/^0+/, ""),
      fractionDigits: "",
    };
  }
  if (point <= 0) {
    return {
      integerDigits: "",
      fractionDigits: "0".repeat(-point) + digits,
    };
  }
  return {
    integerDigits: digits.slice(0, point).replace(/^0+/, ""),
    fractionDigits: digits.slice(point),
  };
}

/** The value's decimal places — the expanded form's fraction count
 * ("1.00001" → 5; "1e-5" → 5; "1.20" → 2 — trailing zeros count, the
 * same count Decimal.as_tuple().exponent carries). null when the
 * value does not parse. This is the SERVICE-gate mirror (the
 * coverage `_amount` and the box-lane exponent checks are
 * exponent-based: "1.20000" IS 5 decimal places to them). */
export function decimalPlacesOf(value: string): number | null {
  const expanded = expandDecimal(value);
  return expanded === null ? null : expanded.fractionDigits.length;
}

/** The value's SIGNIFICANT decimal places — the fraction count after
 * trailing-zero normalisation ("90.0000" → 0 — the value quantises
 * to itself; "1.005" → 3 — the value moves; "1.20" → 1). This is the
 * DRF-DecimalField mirror: the serializer's precision check is
 * VALUE-based (quantize-then-compare), so a default pre-filled at the
 * API's own 4dp rendering ("90.0000") passes the 2dp gate exactly as
 * it passes server-side. null when the value does not parse. */
export function significantDecimalPlacesOf(value: string): number | null {
  const expanded = expandDecimal(value);
  return expanded === null
    ? null
    : expanded.fractionDigits.replace(/0+$/, "").length;
}

/** The value's integer digits — the expanded form's whole count
 * ("1e15" → 16; "999999999999999.9999" → 15 — the NUMERIC(19,4)
 * at-bound value; "0.5" → 0). null when the value does not parse. */
export function integerDigitsOf(value: string): number | null {
  const expanded = expandDecimal(value);
  return expanded === null ? null : expanded.integerDigits.length;
}
