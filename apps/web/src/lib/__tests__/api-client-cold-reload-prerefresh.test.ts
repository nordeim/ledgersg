/**
 * P56/FE-M1 — the cold-reload PRE-REFRESH (the INFO-45-1 closure).
 *
 * The measured defect (scripts/p56-probe-cold-reload-silence.js, the RED
 * run on the base tree): the access token is in-memory ONLY (the
 * zero-JWT-exposure mandate — never storage), so a full page reload boots
 * with no token; the boot's first authenticated call (GET /auth/me/)
 * fires ANONYMOUS, eats a 401, then refreshes through the HttpOnly cookie
 * (the session_hint evidence gate — P4/E-1) and retries. Two noisy 401s
 * per StrictMode double-mounted boot (measured), one failed round trip
 * each, a red line in every console.
 *
 * The P56 contract: when there is session evidence (the session_hint
 * marker cookie) but no in-memory token, fetchWithAuth refreshes FIRST —
 * the request then carries the fresh token (no anonymous fire, no 401, no
 * retry). The anonymous guard (P4/E-1 refinement) is unchanged: without
 * evidence, no pre-refresh, no flood. A failed pre-refresh means the
 * session is known dead — the request still fires (the login/register
 * endpoints are anonymous-capable), and the subsequent 401 takes the
 * failure path WITHOUT a second refresh POST (the known-dead flag; reset
 * by setAccessToken — login/register/refresh-success).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { api, setAccessToken, clearAuth, ApiError } from "../api-client";

const HINT_COOKIE = "session_hint";

function setHintCookie() {
  document.cookie = `${HINT_COOKIE}=1; path=/`;
}

function clearHintCookie() {
  document.cookie = `${HINT_COOKIE}=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT`;
}

/** The fetch mock that logs [url, authorization] per call and serves the
 * queued responses in order — the api-client-auth idiom. */
function mockFetch(responses: unknown[]) {
  const fetchCalls: string[][] = [];
  let index = 0;
  global.fetch = vi.fn().mockImplementation(
    (url: string, options?: { headers?: Record<string, string> }) => {
      fetchCalls.push([url, options?.headers?.Authorization || "no-auth"]);
      return Promise.resolve(responses[index++] as unknown as Response);
    }
  ) as unknown as typeof fetch;
  return fetchCalls;
}

describe("P56/FE-M1: the cold-reload pre-refresh (the INFO-45-1 closure)", () => {
  beforeEach(() => {
    clearAuth();
    clearHintCookie();
    vi.resetAllMocks();
  });

  afterEach(() => {
    clearHintCookie();
    vi.restoreAllMocks();
  });

  it("a cold-reload request (no in-memory token, hint cookie present) refreshes FIRST — the request carries the Bearer, no anonymous fire, no 401", async () => {
    const newToken = "prerefresh-token-56";
    setHintCookie();

    // The NEW contract (was: 401 → refresh → retry, 3 calls):
    // 1. the refresh POST (cookie-based), 2. the request WITH the token.
    const fetchCalls = mockFetch([
      { ok: true, json: vi.fn().mockResolvedValue({ tokens: { access: newToken, refresh: "rotated" } }) },
      { ok: true, json: vi.fn().mockResolvedValue({ data: "booted-with-token" }) },
    ]);

    const result = await api.get("/prerefresh-endpoint/");

    expect(result).toEqual({ data: "booted-with-token" });
    expect(fetchCalls.length).toBe(2);
    // The refresh fires FIRST — before the endpoint request.
    expect(fetchCalls[0][0]).toContain("/api/v1/auth/refresh/");
    // The request then carries the fresh token — never an anonymous fire.
    expect(fetchCalls[1][0]).toContain("/prerefresh-endpoint/");
    expect(fetchCalls[1][1]).toBe(`Bearer ${newToken}`);
  });

  it("without session evidence (no token, NO hint cookie) the request fires directly — the P4/E-1 anonymous guard is unchanged, no pre-refresh", async () => {
    // No cookie: a fully anonymous visitor. The request must fire
    // immediately (no refresh POST first — that would flood the refresh
    // endpoint's rate limit, the exact P4/E-1 concern).
    const fetchCalls = mockFetch([
      { ok: true, json: vi.fn().mockResolvedValue({ data: "anonymous" }) },
    ]);

    const result = await api.get("/anonymous-endpoint/");

    expect(result).toEqual({ data: "anonymous" });
    expect(fetchCalls.length).toBe(1);
    expect(fetchCalls[0][0]).toContain("/anonymous-endpoint/");
    expect(fetchCalls[0][1]).toBe("no-auth");
  });

  it("a FAILED pre-refresh (the dead refresh cookie) fires the request anyway, takes the 401 failure path WITHOUT a second refresh POST — exactly one attempt", async () => {
    setHintCookie();
    const mockLocation = { href: "" };
    Object.defineProperty(window, "location", {
      value: mockLocation,
      writable: true,
      configurable: true,
    });

    // 1. the pre-refresh POST fails (the cookie is dead),
    // 2. the request still fires (anonymous — the login/register surfaces
    //    must not bounce a re-login behind the refresh failure),
    // 3. NO third call: the 401 path sees the known-dead flag and takes
    //    the failure path directly (clearAuth + redirect + throw).
    const fetchCalls = mockFetch([
      { ok: false, status: 401, json: vi.fn().mockResolvedValue({}) },
      { status: 401, ok: false, json: vi.fn().mockResolvedValue({}) },
    ]);

    await expect(api.get("/dead-cookie-endpoint/")).rejects.toBeInstanceOf(ApiError);
    expect(fetchCalls.length).toBe(2);
    expect(fetchCalls[0][0]).toContain("/api/v1/auth/refresh/");
    expect(fetchCalls[1][0]).toContain("/dead-cookie-endpoint/");
    // The failure semantics: the session cleared, the redirect carried.
    expect(window.location.href).toBe("/login");
  });

  it("the known-dead flag resets on setAccessToken — a fresh login re-arms the pre-refresh", async () => {
    setHintCookie();

    // (a) a dead-session request sets the flag (the pre-refresh fails).
    mockFetch([
      { ok: false, status: 401, json: vi.fn().mockResolvedValue({}) },
      { status: 401, ok: false, json: vi.fn().mockResolvedValue({}) },
    ]);
    Object.defineProperty(window, "location", {
      value: { href: "" },
      writable: true,
      configurable: true,
    });
    await expect(api.get("/flag-setter/")).rejects.toBeInstanceOf(ApiError);

    // (b) the user logs in again (setAccessToken — the login path's own
    // call), then the session ends (clearAuth — the logout path's):
    // the next cold-reload state MUST attempt the pre-refresh again —
    // a stale known-dead flag would silently skip it and the boot would
    // eat the 401 again.
    setAccessToken("fresh-login-token");
    clearAuth();

    const newToken = "re-armed-token";
    const fetchCalls = mockFetch([
      { ok: true, json: vi.fn().mockResolvedValue({ tokens: { access: newToken, refresh: "rotated" } }) },
      { ok: true, json: vi.fn().mockResolvedValue({ data: "re-armed" }) },
    ]);

    const result = await api.get("/re-armed-endpoint/");
    expect(result).toEqual({ data: "re-armed" });
    expect(fetchCalls[0][0]).toContain("/api/v1/auth/refresh/");
    expect(fetchCalls[1][1]).toBe(`Bearer ${newToken}`);
  });
});
