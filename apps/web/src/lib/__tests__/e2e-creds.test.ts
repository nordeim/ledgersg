import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";

import { runEmail, runPassword } from "../../../e2e/creds";

/**
 * P99/L-04 — the per-run E2E credentials seam.
 *
 * The pre-P99 specs fell back to the committed demo pair when the env
 * was unset; the seam makes the missing pair a visible error instead
 * (the runner generates the pair; a bare `playwright test` without the
 * runner surfaces the misconfiguration, never a silent demo login).
 */

describe("e2e-creds — the per-run credential seam (P99/L-04)", () => {
  const originalEmail = process.env.E2E_DEMO_EMAIL;
  const originalPassword = process.env.E2E_DEMO_PASSWORD;

  beforeEach(() => {
    vi.unstubAllEnvs();
  });

  afterEach(() => {
    vi.unstubAllEnvs();
    if (originalEmail === undefined) {
      delete process.env.E2E_DEMO_EMAIL;
    } else {
      process.env.E2E_DEMO_EMAIL = originalEmail;
    }
    if (originalPassword === undefined) {
      delete process.env.E2E_DEMO_PASSWORD;
    } else {
      process.env.E2E_DEMO_PASSWORD = originalPassword;
    }
  });

  it("returns the runner-minted pair from the environment", () => {
    vi.stubEnv("E2E_DEMO_EMAIL", "e2e-20261206-abc123@ledgersg.sg");
    vi.stubEnv("E2E_DEMO_PASSWORD", "a-run-generated-password");
    expect(runEmail()).toBe("e2e-20261206-abc123@ledgersg.sg");
    expect(runPassword()).toBe("a-run-generated-password");
  });

  it("throws a visible error when the email is unset — no silent demo fallback", () => {
    delete process.env.E2E_DEMO_EMAIL;
    expect(() => runEmail()).toThrowError(/E2E_DEMO_EMAIL is not set/);
    expect(() => runEmail()).not.toThrowError(/demo@ledgersg/);
  });

  it("throws a visible error when the password is unset — no silent demo fallback", () => {
    delete process.env.E2E_DEMO_PASSWORD;
    expect(() => runPassword()).toThrowError(/E2E_DEMO_PASSWORD is not set/);
  });
});
