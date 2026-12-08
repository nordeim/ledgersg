/**
 * P139/H-02 — the WebAuthn browser-ceremony helpers.
 *
 * The backend answers base64url strings (the options JSON for
 * `navigator.credentials.create/get`); the Web Authentication API
 * takes `BufferSource`s and answers objects the JSON transport cannot
 * carry verbatim. This module is the single seam that converts both
 * directions — the login passkey step, the settings passkey card, and
 * the step-up prompt's webauthn mode all ride it (no per-surface
 * re-derivations of the encoding).
 *
 * The typed shapes mirror the browser API (TS lib.dom's
 * PublicKeyCredential*) — never `any` (the strict-mode contract).
 */

// ── the base64url codec (the browser-side pair of the backend's b64url) ──

export function base64UrlToBuffer(value: string): Uint8Array<ArrayBuffer> {
  // the unpadded base64url needs its length normalized to a multiple of
  // 4 before atob accepts it (0 pads at len%4==0; 2/3 never occur in
  // base64 — the alphabet's bit-alignment forbids them)
  const base64 = value.replace(/-/g, "+").replace(/_/g, "/");
  const pad = base64.length % 4 === 0 ? "" : "=".repeat(4 - (base64.length % 4));
  const raw = atob(base64 + pad);
  const buffer = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) {
    buffer[i] = raw.charCodeAt(i);
  }
  return buffer;
}

export function bufferToBase64Url(buffer: ArrayBuffer | Uint8Array): string {
  const bytes = buffer instanceof Uint8Array ? buffer : new Uint8Array(buffer);
  let raw = "";
  for (let i = 0; i < bytes.length; i++) {
    raw += String.fromCharCode(bytes[i]);
  }
  return btoa(raw).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

// ── the shapes (the backend's options JSON, as answered) ───────────────────

interface WebauthnUserJson {
  id: string;
  name: string;
  displayName?: string;
}

interface WebauthnCredentialDescriptorJson {
  id: string;
  type: string;
  transports?: string[];
}

export interface RegistrationOptionsJson {
  rp: { id: string; name: string };
  user: WebauthnUserJson;
  challenge: string;
  pubKeyCredParams: { type: string; alg: number }[];
  timeout?: number;
  excludeCredentials?: WebauthnCredentialDescriptorJson[];
  authenticatorSelection?: Record<string, unknown>;
  attestation?: string;
}

export interface AssertionOptionsJson {
  challenge: string;
  timeout?: number;
  rpId?: string;
  allowCredentials?: WebauthnCredentialDescriptorJson[];
  userVerification?: string;
}

/** The assertion/registration payload POSTed back to the backend —
 * the same JSON shape the browser resolves, every BufferSource
 * serialized as base64url. */
export interface WebauthnCredentialPayload {
  id: string;
  rawId: string;
  type: string;
  response: Record<string, string | string[] | undefined>;
}

// ── the parse direction (the backend's JSON → the browser's options) ──────

export function parseRegistrationOptions(
  json: RegistrationOptionsJson
): PublicKeyCredentialCreationOptions {
  return {
    challenge: base64UrlToBuffer(json.challenge),
    rp: json.rp,
    user: {
      id: base64UrlToBuffer(json.user.id),
      name: json.user.name,
      displayName: json.user.displayName ?? json.user.name,
    },
    pubKeyCredParams: json.pubKeyCredParams.map((param) => ({
      type: param.type as PublicKeyCredentialParameters["type"],
      alg: param.alg,
    })),
    timeout: json.timeout,
    excludeCredentials: (json.excludeCredentials ?? []).map((entry) => ({
      id: base64UrlToBuffer(entry.id),
      type: entry.type as PublicKeyCredentialDescriptor["type"],
      transports: entry.transports as AuthenticatorTransport[] | undefined,
    })),
    authenticatorSelection: json.authenticatorSelection as
      | AuthenticatorSelectionCriteria
      | undefined,
    attestation: json.attestation as AttestationConveyancePreference | undefined,
  };
}

export function parseAssertionOptions(
  json: AssertionOptionsJson
): PublicKeyCredentialRequestOptions {
  return {
    challenge: base64UrlToBuffer(json.challenge),
    timeout: json.timeout,
    rpId: json.rpId,
    allowCredentials: (json.allowCredentials ?? []).map((entry) => ({
      id: base64UrlToBuffer(entry.id),
      type: entry.type as PublicKeyCredentialDescriptor["type"],
      transports: entry.transports as AuthenticatorTransport[] | undefined,
    })),
    userVerification: json.userVerification as
      | UserVerificationRequirement
      | undefined,
  };
}

// ── the serialize direction (the browser's answer → the POST payload) ──────

/** Whether the environment exposes the Web Authentication API (the
 * graceful-degradation check — the card/login surfaces render honest
 * copy instead of crashing where it is absent). */
export function webAuthnAvailable(): boolean {
  return (
    typeof window !== "undefined" &&
    typeof window.PublicKeyCredential !== "undefined" &&
    typeof navigator !== "undefined" &&
    typeof navigator.credentials?.create === "function" &&
    typeof navigator.credentials?.get === "function"
  );
}

function serializeRegistration(
  credential: PublicKeyCredential,
  response: AuthenticatorAttestationResponse
): WebauthnCredentialPayload {
  return {
    id: credential.id,
    rawId: bufferToBase64Url(credential.rawId),
    type: credential.type,
    response: {
      clientDataJSON: bufferToBase64Url(response.clientDataJSON),
      attestationObject: bufferToBase64Url(response.attestationObject),
      transports: response.getTransports?.() ?? [],
    },
  };
}

function serializeAssertion(
  credential: PublicKeyCredential,
  response: AuthenticatorAssertionResponse
): WebauthnCredentialPayload {
  return {
    id: credential.id,
    rawId: bufferToBase64Url(credential.rawId),
    type: credential.type,
    response: {
      clientDataJSON: bufferToBase64Url(response.clientDataJSON),
      authenticatorData: bufferToBase64Url(response.authenticatorData),
      signature: bufferToBase64Url(response.signature),
      userHandle: response.userHandle
        ? bufferToBase64Url(response.userHandle)
        : undefined,
    },
  };
}

// ── the ceremonies (the single-call drivers the surfaces use) ──────────────

/** The registration ceremony: `navigator.credentials.create` with the
 * parsed options — the answer serialized for the finish POST. Throws
 * the browser's own NotAllowedError-derived shapes for the surfaces'
 * refusal copy. */
export async function createPasskey(
  options: PublicKeyCredentialCreationOptions
): Promise<WebauthnCredentialPayload> {
  const credential = (await navigator.credentials.create({
    publicKey: options,
  })) as PublicKeyCredential | null;
  if (!credential) {
    throw new Error("The passkey ceremony did not resolve a credential.");
  }
  return serializeRegistration(
    credential,
    credential.response as AuthenticatorAttestationResponse
  );
}

/** The assertion ceremony: `navigator.credentials.get` with the parsed
 * options — the answer serialized for the finish POST. */
export async function getPasskeyAssertion(
  options: PublicKeyCredentialRequestOptions
): Promise<WebauthnCredentialPayload> {
  const credential = (await navigator.credentials.get({
    publicKey: options,
  })) as PublicKeyCredential | null;
  if (!credential) {
    throw new Error("The passkey ceremony did not resolve a credential.");
  }
  return serializeAssertion(
    credential,
    credential.response as AuthenticatorAssertionResponse
  );
}
