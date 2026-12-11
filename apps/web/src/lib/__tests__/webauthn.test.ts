/**
 * P180 / Leg A — the WebAuthn ceremony seam's first test suite.
 *
 * webauthn.ts sat at 3.3% coverage (the F-2 dilution map's biggest
 * lib-tier source) while carrying the passkey login step, the settings
 * passkey card and the step-up prompt's webauthn mode — a HIGH-severity
 * auth surface with zero tests. The suite walks the codec, both parse
 * directions, the availability probe and both serialized ceremonies
 * against mocked browser APIs (jsdom ships no Web Authentication API).
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  AssertionOptionsJson,
  base64UrlToBuffer,
  bufferToBase64Url,
  createPasskey,
  getPasskeyAssertion,
  parseAssertionOptions,
  parseRegistrationOptions,
  webAuthnAvailable,
} from "../webauthn";

// a deterministic byte string → the base64url form the backend answers
const bytes = (n: number) => Uint8Array.from({ length: n }, (_, i) => (i * 7 + 1) % 256);

describe("base64UrlToBuffer / bufferToBase64Url (the codec pair)", () => {
  it("round-trips an arbitrary byte string", () => {
    const src = bytes(37);
    const encoded = bufferToBase64Url(src);
    expect(encoded).not.toMatch(/\+/); // the URL-safe alphabet
    expect(encoded).not.toMatch(/\//);
    const back = base64UrlToBuffer(encoded);
    expect(Array.from(back)).toEqual(Array.from(src));
  });

  it("round-trips length 0 and length 3 (the pad-normalization branches)", () => {
    expect(bufferToBase64Url(new Uint8Array(0))).toBe("");
    expect(Array.from(base64UrlToBuffer(""))).toEqual([]);
    const three = bytes(3);
    expect(Array.from(base64UrlToBuffer(bufferToBase64Url(three)))).toEqual(
      Array.from(three)
    );
  });

  it("accepts an ArrayBuffer as well as a Uint8Array", () => {
    const src = bytes(11);
    const ab = src.buffer.slice(0) as ArrayBuffer;
    expect(bufferToBase64Url(ab)).toBe(bufferToBase64Url(src));
  });
});

describe("parseRegistrationOptions (the backend JSON → the browser options)", () => {
  const json = {
    rp: { id: "ledger.sg", name: "LedgerSG" },
    user: { id: bufferToBase64Url(bytes(16)), name: "ops@ledgersg.sg" },
    challenge: bufferToBase64Url(bytes(32)),
    pubKeyCredParams: [{ type: "public-key", alg: -7 }],
    timeout: 60000,
    excludeCredentials: [
      { id: bufferToBase64Url(bytes(16)), type: "public-key", transports: ["internal"] },
    ],
  };

  it("decodes the challenge and the user id to Uint8Arrays", () => {
    const opts = parseRegistrationOptions(json);
    expect(opts.challenge).toBeInstanceOf(Uint8Array);
    expect(opts.user.id).toBeInstanceOf(Uint8Array);
    expect((opts.user.id as Uint8Array).length).toBe(16);
  });

  it("falls back to name when displayName is absent", () => {
    const opts = parseRegistrationOptions(json);
    expect(opts.user.displayName).toBe("ops@ledgersg.sg");
  });

  it("defaults excludeCredentials to an empty list", () => {
    const opts = parseRegistrationOptions({ ...json, excludeCredentials: undefined });
    expect(opts.excludeCredentials).toEqual([]);
  });

  it("carries the exclude descriptor with its transports", () => {
    const opts = parseRegistrationOptions(json);
    expect(opts.excludeCredentials).toHaveLength(1);
    expect(opts.excludeCredentials?.[0].transports).toEqual(["internal"]);
  });
});

describe("parseAssertionOptions", () => {
  const json: AssertionOptionsJson = {
    challenge: bufferToBase64Url(bytes(32)),
    timeout: 30000,
    rpId: "ledger.sg",
    allowCredentials: [
      { id: bufferToBase64Url(bytes(16)), type: "public-key" },
    ],
    userVerification: "required",
  };

  it("decodes the challenge and the allow-list ids", () => {
    const opts = parseAssertionOptions(json);
    expect(opts.challenge).toBeInstanceOf(Uint8Array);
    expect(opts.allowCredentials?.[0].id).toBeInstanceOf(Uint8Array);
    expect((opts.allowCredentials?.[0].id as Uint8Array).length).toBe(16);
  });

  it("defaults allowCredentials to an empty list", () => {
    const opts = parseAssertionOptions({ ...json, allowCredentials: undefined });
    expect(opts.allowCredentials).toEqual([]);
  });
});

describe("webAuthnAvailable (the graceful-degradation probe)", () => {
  const realDescriptor = Object.getOwnPropertyDescriptor(window, "PublicKeyCredential");

  afterEach(() => {
    if (realDescriptor) {
      Object.defineProperty(window, "PublicKeyCredential", realDescriptor);
    } else {
      delete (window as { PublicKeyCredential?: unknown }).PublicKeyCredential;
    }
  });

  it("answers false when window.PublicKeyCredential is absent", () => {
    delete (window as { PublicKeyCredential?: unknown }).PublicKeyCredential;
    expect(webAuthnAvailable()).toBe(false);
  });

  it("answers false when navigator.credentials lacks create/get", () => {
    Object.defineProperty(window, "PublicKeyCredential", {
      configurable: true,
      value: class {},
    });
    // jsdom ships no navigator.credentials at all — the probe must
    // degrade gracefully rather than throw.
    expect(webAuthnAvailable()).toBe(false);
  });

  it("answers true when the full API shape is present", () => {
    Object.defineProperty(window, "PublicKeyCredential", {
      configurable: true,
      value: class {},
    });
    Object.defineProperty(navigator, "credentials", {
      configurable: true,
      value: {
        create: vi.fn(),
        get: vi.fn(),
      },
    });
    expect(webAuthnAvailable()).toBe(true);
  });
});

// the ceremony fixtures: a PublicKeyCredential-shaped object as the
// browser resolves it (jsdom has none — the mock IS the ceremony answer)
const credential = (response: Record<string, unknown>) =>
  ({
    id: "cred-1",
    rawId: bytes(24),
    type: "public-key",
    response,
  }) as unknown as PublicKeyCredential;

describe("createPasskey (the registration ceremony)", () => {
  let createSpy: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    createSpy = vi.fn();
    Object.defineProperty(navigator, "credentials", {
      configurable: true,
      value: { create: createSpy, get: vi.fn() },
    });
  });

  it("serializes the attestation answer for the finish POST", async () => {
    const attestation = new Uint8Array([1, 2, 3]);
    const clientData = new Uint8Array([4, 5, 6]);
    createSpy.mockResolvedValue(
      credential({
        clientDataJSON: clientData,
        attestationObject: attestation,
        getTransports: () => ["internal"],
      })
    );
    const payload = await createPasskey({
      challenge: bytes(32),
    } as unknown as PublicKeyCredentialCreationOptions);
    expect(payload.id).toBe("cred-1");
    expect(payload.type).toBe("public-key");
    expect(payload.rawId).toBe(bufferToBase64Url(bytes(24)));
    expect(payload.response.clientDataJSON).toBe(bufferToBase64Url(clientData));
    expect(payload.response.attestationObject).toBe(bufferToBase64Url(attestation));
    expect(payload.response.transports).toEqual(["internal"]);
  });

  it("falls back to an empty transports list when getTransports is absent", async () => {
    createSpy.mockResolvedValue(
      credential({
        clientDataJSON: new Uint8Array([1]),
        attestationObject: new Uint8Array([2]),
      })
    );
    const payload = await createPasskey({} as PublicKeyCredentialCreationOptions);
    expect(payload.response.transports).toEqual([]);
  });

  it("throws the typed error when the ceremony resolves null", async () => {
    createSpy.mockResolvedValue(null);
    await expect(
      createPasskey({} as PublicKeyCredentialCreationOptions)
    ).rejects.toThrow("did not resolve a credential");
  });
});

describe("getPasskeyAssertion (the login ceremony)", () => {
  let getSpy: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    getSpy = vi.fn();
    Object.defineProperty(navigator, "credentials", {
      configurable: true,
      value: { create: vi.fn(), get: getSpy },
    });
  });

  it("serializes the assertion answer for the finish POST", async () => {
    const authenticatorData = new Uint8Array([7, 8]);
    const signature = new Uint8Array([9, 10, 11]);
    const userHandle = bytes(16);
    getSpy.mockResolvedValue(
      credential({
        clientDataJSON: new Uint8Array([1]),
        authenticatorData,
        signature,
        userHandle,
      })
    );
    const payload = await getPasskeyAssertion({
      challenge: bytes(32),
    } as PublicKeyCredentialRequestOptions);
    expect(payload.response.authenticatorData).toBe(bufferToBase64Url(authenticatorData));
    expect(payload.response.signature).toBe(bufferToBase64Url(signature));
    expect(payload.response.userHandle).toBe(bufferToBase64Url(userHandle));
  });

  it("leaves userHandle undefined when the authenticator omits it", async () => {
    getSpy.mockResolvedValue(
      credential({
        clientDataJSON: new Uint8Array([1]),
        authenticatorData: new Uint8Array([2]),
        signature: new Uint8Array([3]),
        userHandle: null,
      })
    );
    const payload = await getPasskeyAssertion({} as PublicKeyCredentialRequestOptions);
    expect(payload.response.userHandle).toBeUndefined();
  });

  it("throws the typed error when the ceremony resolves null", async () => {
    getSpy.mockResolvedValue(null);
    await expect(
      getPasskeyAssertion({} as PublicKeyCredentialRequestOptions)
    ).rejects.toThrow("did not resolve a credential");
  });
});
