import { createHmac } from "crypto";

/**
 * P140 — the e2e TOTP helper (the RFC-6238 arithmetic the mfa spec
 * rides).
 *
 * The mfa e2e journey needs to answer the backend's TOTP challenges
 * the way a real authenticator app would: read the base32 secret the
 * enrollment shows ONCE, then compute the current (or the NEXT — see
 * nextStepCode) timestep's code. Node's own `crypto` carries the
 * HMAC-SHA1; the base32 decode + the dynamic truncation are the
 * ~30 lines the RFC prescribes — no new dependency, no hand-rolled
 * crypto primitives.
 *
 * The vitest pin (`src/lib/__tests__/e2e-totp-helper.test.ts`) locks
 * the arithmetic to the pyotp ground truth the backend's own verifier
 * uses (the RFC 6238 appendix-B seed's codes, computed with the
 * backend venv's pyotp) — a code this module generates MUST verify
 * server-side, to the digit, at every counter.
 *
 * The module lives in e2e/ (e2e infrastructure — the src/ orphan-graph
 * gate correctly rejects a src file no Next.js entry imports) and
 * stays bare-named so Playwright's default testMatch never collects it
 * (the creds.ts convention).
 */

const BASE32_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";

const TOTP_STEP_SECONDS = 30;

export function base32Decode(input: string): Buffer {
  const clean = input.replace(/=+$/, "").replace(/\s+/g, "").toUpperCase();
  let bits = 0;
  let value = 0;
  const out: number[] = [];
  for (const char of clean) {
    const index = BASE32_ALPHABET.indexOf(char);
    if (index === -1) {
      throw new Error(`invalid base32 character: ${char}`);
    }
    value = (value << 5) | index;
    bits += 5;
    if (bits >= 8) {
      out.push((value >>> (bits - 8)) & 0xff);
      bits -= 8;
    }
  }
  return Buffer.from(out);
}

export function totpAt(secret: string, counter: number): string {
  const key = base32Decode(secret);
  const message = Buffer.alloc(8);
  message.writeBigUInt64BE(BigInt(counter));
  const digest = createHmac("sha1", key).update(message).digest();
  const offset = digest[digest.length - 1]! & 0x0f;
  const binary =
    ((digest[offset]! & 0x7f) << 24) |
    (digest[offset + 1]! << 16) |
    (digest[offset + 2]! << 8) |
    digest[offset + 3]!;
  const code = binary % 1_000_000;
  return code.toString().padStart(6, "0");
}

export function currentCode(secret: string): string {
  const counter = Math.floor(Date.now() / (TOTP_STEP_SECONDS * 1000));
  return totpAt(secret, counter);
}

/**
 * A code from the NEXT timestep — the P136 test suite's own
 * `_next_step_code` trick, deterministic under the backend's
 * anti-replay counter: the enrollment ceremony consumed the current
 * step's counter, so the first login needs a fresh step's code. The
 * backend's `_matched_counter` window is ±1 step, and this counter is
 * strictly greater than the confirm's — replay-proof by construction,
 * no clock-wait in the spec.
 */
export function nextStepCode(secret: string): string {
  const counter = Math.floor(Date.now() / (TOTP_STEP_SECONDS * 1000)) + 1;
  return totpAt(secret, counter);
}

/**
 * P192 (the fourth diagnosis — the deterministic shape): the ceremony
 * code for the step-up AFTER a next-step login.
 *
 * The invariant pair (the backend's step_up):
 *   anti-replay  — matched > device.last_used_counter
 *   skew window  — matched ∈ [now_counter-1, now_counter+1]
 *
 * The login at leg 8 consumed L = floor(t1/30)+1 ≥ floor(t2/30) for any
 * later t2 in the same window. v1 (nextStepCode again) can replay L;
 * v2 (blind +2) can leave the skew window; v3's wait condition could
 * NEVER fire (wait = boundary-now > stepMs always, so it silently
 * degraded to the current window's code — matched ≤ L, refused).
 *
 * v4: WAIT past the NEXT 30s boundary (at most one step), THEN take
 * nextStepCode = floor(t3/30)+1. With W = floor(t3/30) ≥ floor(t2/30):
 *   matched = W+1 ≥ L+? — precisely: L ≤ W+1 always (L ≤ floor(t2)+1 ≤
 *   W+1), and after the boundary wait W ≥ floor(t2), so matched = W+1
 *   > L unless L = W+1 = matched — the one collision case is when the
 *   login ran in the SAME window the wait landed in; the wait skips
 *   past that whole window, so W = floor(t2)+1 at minimum, making
 *   matched = W+1 = floor(t2)+2 > L = floor(t2)+1. Both branches hold
 * by construction: anti-replay W+2 > W+1 ≥ L, and at request time the
 * offset is +1 or 0 — inside the ±1 skew window.
 */
export async function stepAfterNextCode(secret: string): Promise<string> {
  const stepMs = TOTP_STEP_SECONDS * 1000;
  // the next boundary strictly after the current window
  const boundary = (Math.floor(Date.now() / stepMs) + 1) * stepMs;
  const wait = boundary - Date.now() + 250;
  if (wait > 0) {
    await new Promise((r) => setTimeout(r, wait));
  }
  // in the NEW window W: take the next-step code (W+1)
  return totpAt(secret, Math.floor(Date.now() / stepMs) + 1);
}
