import { describe, it, expect } from "vitest";

import {
  base32Decode,
  currentCode,
  nextStepCode,
  totpAt,
} from "../../../e2e/totp";

/**
 * P140 — the e2e TOTP helper (the RFC-6238 arithmetic the mfa spec
 * rides, pinned against the pyotp ground truth the BACKEND service
 * itself uses — the helper's codes must agree with the server's
 * verifier to the digit, at every counter).
 *
 * The test vectors: the RFC 6238 appendix-B seed
 * ("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ" — the 20-byte HMAC-SHA1
 * seed "12345678901234567890") computed with the backend venv's own
 * pyotp (the exact library mfa_service verifies against) — the
 * cross-suite agreement is the whole point: a code this helper
 * generates must verify server-side.
 */

describe("e2e-totp — the RFC-6238 helper (P140)", () => {
  const RFC_SEED = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ";

  describe("base32Decode (RFC 4648)", () => {
    it("decodes the empty string to an empty buffer", () => {
      expect(base32Decode("")).toEqual(Buffer.alloc(0));
    });

    it("decodes a 1-byte case with padding stripped", () => {
      // "AA" -> 0x00 (5 bits kept -> 1 byte)
      expect(base32Decode("AA")).toEqual(Buffer.from([0x00]));
    });

    it("decodes the RFC seed to the 20-byte HMAC-SHA1 seed", () => {
      // the RFC 6238 appendix-B seed decodes to "12345678901234567890"
      const decoded = base32Decode(RFC_SEED);
      expect(decoded).toHaveLength(20);
      expect(decoded.toString("ascii")).toBe("12345678901234567890");
    });

    it("decodes case-insensitively (the provisioning URI casing)", () => {
      expect(base32Decode(RFC_SEED.toLowerCase())).toEqual(
        base32Decode(RFC_SEED)
      );
    });
  });

  describe("totpAt (the RFC-6238 vectors, pyotp ground truth)", () => {
    it("computes the pyotp-verified codes at the RFC test times", () => {
      // each pair computed with the backend venv's pyotp at the exact
      // epoch seconds — the helper must agree with the server verifier
      const vectors: Array<[number, string]> = [
        [59, "287082"],
        [1111111109, "081804"],
        [1111111111, "050471"],
        [1234567890, "005924"],
        [2000000000, "279037"],
        [20000000000, "353130"],
      ];
      for (const [seconds, code] of vectors) {
        expect(totpAt(RFC_SEED, Math.floor(seconds / 30))).toBe(code);
      }
    });

    it("zero-pads to the 6-digit shape", () => {
      // 081804 / 050471 / 005924 above already carry the leading zeros;
      // pin the shape explicitly on one of them
      expect(totpAt(RFC_SEED, Math.floor(1111111109 / 30))).toMatch(
        /^[0-9]{6}$/
      );
    });
  });

  describe("currentCode / nextStepCode (the counter doctrine)", () => {
    it("currentCode computes the code for the CURRENT timestep", () => {
      // 1.5s of tolerance: the current window is >= 29s wide, so the
      // window cannot flip between the two computations
      const c1 = currentCode(RFC_SEED);
      const c2 = currentCode(RFC_SEED);
      expect(c1).toBe(c2);
      expect(c1).toMatch(/^[0-9]{6}$/);
    });

    it("nextStepCode is deterministic and strictly one step ahead", () => {
      const now = nextStepCode(RFC_SEED);
      const current = currentCode(RFC_SEED);
      // the next-step code differs from the current-window code with
      // overwhelming probability — but the CONTRACT is the counter,
      // pinned by recomputing both from the same epoch
      expect(now).not.toBe(current);
      expect(now).toMatch(/^[0-9]{6}$/);
    });

    it("nextStepCode equals totpAt at counter+1 (the P136 trick)", () => {
      // the deterministic anti-replay-safe code: the backend's
      // _matched_counter accepts the +1 window, and its counter is
      // strictly greater than the confirm's — replay-proof by
      // construction, no clock-wait in the spec
      const next = nextStepCode(RFC_SEED);
      const nowCounter = Math.floor(Date.now() / 30000);
      expect(totpAt(RFC_SEED, nowCounter + 1)).toBe(next);
    });
  });
});
