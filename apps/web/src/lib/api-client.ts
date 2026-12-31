/**
 * LEDGERSG API CLIENT
 *
 * Purpose: Typed fetch wrapper with error handling, retry logic, JWT refresh
 * All API calls flow through this client for consistency
 *
 * Backend: Django 6.0 + DRF with JWT Authentication
 * - Access token: 15 min expiry, held in module memory only (never storage)
 * - Refresh token: 7 day expiry, set by the backend as an HttpOnly cookie
 *   (login/register/refresh set + rotate it; logout and password change
 *   expire it). The browser replays it via credentials:"include" — this
 *   module never handles the refresh token in JavaScript (P4/E-1).
 * - Refresh triggers on a 401 ONLY when there is evidence a session
 *   exists: an in-memory access token, or the backend's non-secret
 *   `session_hint` marker cookie (JS-readable, set at login) which
 *   carries the cold-reload case. An anonymous 401 (bad login
 *   credentials, unauthenticated visitor) propagates to the caller —
 *   attempting a refresh there floods the refresh endpoint and swallows
 *   the caller's error behind a hard redirect (P4/E-1 refinement).
 * - Org-scoped URLs: /api/v1/{org_id}/invoices/
 */

import { QueryClient } from "@tanstack/react-query";

// P135 (audit 2's M-05): exported — the origin-mismatch warning derives
// the API host from this ONE seam (no second derivation of the base).
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Custom error class for API errors
export class ApiError extends Error {
  constructor(
    public status: number,
    public message: string,
    public errors?: Record<string, string[]>,
    // P134 (audit 1's F-01 option (2)): the backend envelope's typed
    // ``code`` (e.g. "tax_point_filed_period_ack_required") + the
    // structured ``details`` the typed codes carry (the 409 refusal's
    // filed-period disclosure) — the forms branch on them to render
    // the confirm-retry surface instead of the generic failure toast.
    public code?: string,
    public details?: Record<string, unknown>
  ) {
    super(message);
    this.name = "ApiError";
  }
}

// Token management
let accessToken: string | null = null;

// P56/FE-M1: set when a pre-flight refresh failed (the session is known
// dead) so the 401 recovery path does not fire a SECOND refresh POST
// against the same dead cookie — exactly one attempt per dead-session
// reload (the P4/E-1 no-pointless-refresh principle). Reset the moment
// a fresh token arrives (login / register / a successful refresh).
let sessionKnownDead = false;

export function setAccessToken(token: string | null) {
  accessToken = token;
  // A fresh token is a fresh session — re-arm the pre-flight refresh.
  sessionKnownDead = false;
}

export function getAccessToken(): string | null {
  return accessToken;
}

export function clearAuth() {
  accessToken = null;
  // The session state is gone — its cookie-health flag goes with it
  // (P56/FE-M1: the flag only ever describes the CURRENT session).
  sessionKnownDead = false;
}

// The backend's non-secret session-evidence marker, set alongside the
// HttpOnly refresh cookie at login and expired at logout. The refresh
// cookie itself is invisible to JavaScript by design; this marker is its
// readable companion (see apps/core/views/_refresh_cookie.py).
const SESSION_HINT_COOKIE = "session_hint";

/**
 * Whether the browser carries evidence that an auth session exists —
 * an in-memory access token OR the session_hint marker cookie. The
 * HttpOnly refresh token is deliberately NOT readable here.
 */
function hasSessionEvidence(): boolean {
  if (accessToken) {
    return true;
  }
  if (typeof document === "undefined") {
    return false; // SSR / non-DOM caller — no cookie evidence available
  }
  return document.cookie
    .split(";")
    .some((cookie) => cookie.trim().startsWith(`${SESSION_HINT_COOKIE}=`));
}

// Base request function: fetch + 401 refresh/retry, returns the raw Response
// (single auth path for JSON requests AND binary downloads — P3/D-2).
async function fetchWithAuth(
  endpoint: string,
  options: RequestInit = {}
): Promise<Response> {
  const url = `${API_BASE_URL}${endpoint}`;

  // P9/B-1: a FormData body must NOT carry a JSON Content-Type — the
  // browser sets multipart/form-data with the boundary. An explicit
  // application/json header makes the backend parse the body as JSON and
  // request.FILES stays empty (the statement import could never succeed).
  const isFormData =
    typeof FormData !== "undefined" && options.body instanceof FormData;

  const headers: Record<string, string> = {
    ...(isFormData ? {} : { "Content-Type": "application/json" }),
    Accept: "application/json",
    ...(options.headers as Record<string, string>),
  };

  // P56/FE-M1 (the INFO-45-1 closure, eleven sprints after its P45
  // registration): on a cold reload the in-memory access token is gone
  // (it is NEVER persisted — the zero-JWT-exposure mandate) while the
  // session_hint evidence says a session exists. Refresh FIRST instead
  // of firing the request anonymous and eating the 401 — the measured
  // cold-reload cost was 2 noisy 401s on /auth/me/ per StrictMode
  // double-mounted boot (the first call anonymous, the refresh, the
  // retry: a failed round trip each). The pre-flight rides the SAME
  // single-flight promise as the 401 path, so concurrent boot calls
  // share ONE refresh.
  if (!accessToken && hasSessionEvidence() && !sessionKnownDead) {
    const preRefreshed = await tryRefreshToken();
    if (!preRefreshed) {
      // The session is dead. The request below still fires — the
      // login/register endpoints are anonymous-capable and must not
      // bounce a re-login behind the refresh failure (P10/H-2's
      // self-serve loop). The flag routes its 401 straight to the
      // failure path without a second refresh POST.
      sessionKnownDead = true;
    }
  }

  // Add auth header if token exists
  if (accessToken) {
    headers["Authorization"] = `Bearer ${accessToken}`;
  }

  const response = await fetch(url, {
    ...options,
    headers,
    credentials: "include", // Important for HttpOnly refresh cookie
  });

  // Handle 401 — attempt the refresh ONLY when there is evidence a session
  // exists: an in-memory access token (ordinary expiry) or the backend's
  // session_hint marker cookie (cold reload — no access token in memory,
  // the HttpOnly refresh cookie is the only credential left). An anonymous
  // 401 (bad login credentials, unauthenticated visitor) must propagate to
  // the caller: a pointless refresh POST there floods the refresh
  // endpoint's rate limit and swallows the caller's error behind a hard
  // redirect (P4/E-1 refinement, regression-tested in api-client-auth).
  // tryRefreshToken is a plain fetch (not fetchWithAuth), so there is no
  // retry loop.
  if (response.status === 401 && hasSessionEvidence()) {
    // P56/FE-M1: a pre-flight refresh that already failed means the
    // session is known dead — take the failure path directly, without
    // a second refresh POST against the same dead cookie.
    const refreshed = sessionKnownDead ? false : await tryRefreshToken();
    if (refreshed) {
      // Retry the original request with new token
      headers["Authorization"] = `Bearer ${accessToken}`;
      return fetch(url, {
        ...options,
        headers,
        credentials: "include",
      });
    } else {
      // Refresh failed, clear auth
      clearAuth();
      // P17/FE-L5: carry the current path as ?redirect= (the login page's
      // CWE-601 guard sanitizes it) — the two sibling redirect paths
      // (auth-provider, dashboard layout) already do; a hard /login lost
      // the return URL on session expiry.
      const currentPath =
        typeof window !== "undefined" && typeof window.location.pathname === "string"
          ? window.location.pathname
          : "";
      const returnUrl =
        currentPath &&
        currentPath !== "/" &&
        !currentPath.includes("/login")
          ? `?redirect=${encodeURIComponent(currentPath)}`
          : "";
      // the session-expired bounce from a non-React module — the app
      // router is unavailable here; a full document navigation is the
      // intended reset (the api-client test family pins the href
      // assignment shape). Documented disable (P274/LOW-02)
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.href = `/login${returnUrl}`;
      throw new ApiError(401, "Session expired. Please log in again.");
    }
  }

  return response;
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const response = await fetchWithAuth(endpoint, options);
  return handleResponse<T>(response);
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));

    // P7/F-7: surface the backend's real error messages. The backend
    // envelope (wrap_response / custom_exception_handler) is
    // {"error": {"code", "message", "details"}}; DRF serializer errors are
    // {"field": ["msg"]}. The old reader (message/detail at the top level)
    // matched neither shape, so every business-rule failure surfaced as the
    // generic "Request failed: Bad Request" — hiding messages like
    // "Void reason is required." from users.
    // P209/F-08: the envelope is now UNIFIED — the serializer field errors
    // ride error.details.field_errors (the message carries the same
    // "field: msg" summary the raw-shape extractor built, so the toast UX
    // is unchanged); the raw top-level reader stays as the legacy fallback
    // for the local test mocks that still emit the pre-P209 shape.
    const envelope = (
      errorData as {
        error?: {
          code?: string;
          message?: string;
          details?: Record<string, unknown> & { field_errors?: Record<string, string[]> };
        };
      }
    ).error;
    const message = resolveErrorMessage(
      errorData,
      envelope?.message,
      `Request failed: ${response.statusText}`
    );

    throw new ApiError(
      response.status,
      message,
      // P209/F-08: the field-error map rides error.details.field_errors
      // (the unified envelope's programmatic surface); the legacy
      // top-level DRF shape stays the fallback for the pre-P209 mocks.
      extractDrfFieldErrorsMap(errorData) ??
        (errorData as { errors?: Record<string, string[]> }).errors,
      // P134: the typed code + the structured details ride the thrown
      // ApiError — the forms branch on them (the 409 confirm-retry).
      envelope?.code,
      envelope?.details
    );
  }

  // Handle 204 No Content
  if (response.status === 204) {
    return {} as T;
  }

  return response.json();
}

/**
 * Extract the first field error from a DRF serializer error body
 * ({"field": ["msg"], ...}) as "field: msg"; returns "" when the body is
 * not a field-error shape.
 */
function extractDrfFieldErrors(errorData: unknown): string {
  if (typeof errorData !== "object" || errorData === null) return "";
  for (const [key, value] of Object.entries(errorData as Record<string, unknown>)) {
    if (Array.isArray(value) && typeof value[0] === "string") {
      return `${key}: ${value[0]}`;
    }
  }
  return "";
}

/**
 * P209/F-08: the raw field-error MAP from either error shape — the
 * unified envelope's details.field_errors, or the legacy top-level
 * DRF body (the pre-P209 shape the local mocks may still emit).
 * Returns undefined when neither shape carries field errors.
 */
function extractDrfFieldErrorsMap(errorData: unknown): Record<string, string[]> | undefined {
  if (typeof errorData !== "object" || errorData === null) return undefined;
  const envelopeDetails = (errorData as { error?: { details?: { field_errors?: Record<string, string[]> } } })
    .error?.details?.field_errors;
  if (envelopeDetails && typeof envelopeDetails === "object") return envelopeDetails;
  const entries = Object.entries(errorData as Record<string, unknown>);
  const fieldEntries = entries.filter(
    ([, value]) => Array.isArray(value) && value.length > 0 && typeof value[0] === "string"
  ) as [string, string[]][];
  return fieldEntries.length > 0 ? Object.fromEntries(fieldEntries) : undefined;
}

/**
 * Shared error-message resolution (P8/G-7): the backend envelope, then the
 * legacy top-level keys, then the first DRF field error, then the
 * caller-specific fallback. Extracted so the JSON path AND the blob
 * download path surface identical messages.
 */
function resolveErrorMessage(
  errorData: unknown,
  envelopeMessage: string | undefined,
  fallback: string
): string {
  return (
    envelopeMessage ||
    (errorData as { message?: string }).message ||
    (errorData as { detail?: string }).detail ||
    extractDrfFieldErrors(errorData) ||
    fallback
  );
}

/**
 * Attempt to refresh the access token.
 *
 * The refresh credential comes from the HttpOnly refresh cookie the backend
 * set on login (and rotates on every refresh): the browser attaches it
 * automatically through credentials:"include" — no body, and the refresh
 * token is never handled in JavaScript (zero-JWT-exposure mandate).
 *
 * The backend returns (and rotates) the token pair:
 *   { tokens: { access: "...", refresh: "..." } }
 * Both nested and flat structures are supported for backward
 * compatibility with API clients that used the body flow.
 *
 * @returns {Promise<boolean>} True if token was refreshed successfully
 */
async function tryRefreshToken(): Promise<boolean> {
  // P15/F-B(a) — SINGLE-FLIGHT: concurrent 401s (two parallel requests
  // whose tokens expired together) must share ONE refresh call. The
  // backend rotates the token pair and blacklists the old refresh token
  // (the P4 contract), so a second in-flight refresh with the
  // pre-rotation cookie gets 401 and its failure path would kill the
  // session (clearAuth + hard redirect) for no user-visible reason —
  // the live e2e suite caught exactly this mid-run. The second caller
  // awaits the SAME promise; a fresh 401 after the flight completes
  // starts a new one.
  if (refreshInFlight) {
    return refreshInFlight;
  }

  refreshInFlight = doRefreshToken();
  try {
    return await refreshInFlight;
  } finally {
    refreshInFlight = null;
  }
}

let refreshInFlight: Promise<boolean> | null = null;

async function doRefreshToken(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/auth/refresh/`, {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
    });

    if (!response.ok) {
      console.error(`[Auth] Token refresh failed with status ${response.status}`);
      return false;
    }

    const data = await response.json();

    // Extract access token from response
    // Backend returns: {tokens: {access: "...", refresh: "..."}}
    // Fallback to flat structure: {access: "...", refresh: "..."} for backward compatibility
    const accessToken = data.tokens?.access || data.access;

    if (!accessToken || typeof accessToken !== "string") {
      console.error(
        "[Auth] Invalid or missing access token in refresh response. Expected data.tokens.access or data.access",
        data
      );
      return false;
    }

    setAccessToken(accessToken);
    console.debug("[Auth] Access token refreshed successfully");
    return true;
  } catch (error) {
    console.error("[Auth] Token refresh error:", error);
    return false;
  }
}

// HTTP method helpers
export const api = {
  get: <T>(endpoint: string) => request<T>(endpoint, { method: "GET" }),
  post: <T>(endpoint: string, data?: unknown) =>
    request<T>(endpoint, {
      method: "POST",
      body: data ? JSON.stringify(data) : undefined,
    }),
  /**
   * Multipart POST (P9/B-1): the FormData goes out as the raw body — the
   * browser sets the Content-Type with boundary. Never JSON.stringify a
   * FormData ("{}" with a JSON content-type = the backend's request.FILES
   * is empty).
   */
  postForm: <T>(endpoint: string, data: FormData) =>
    request<T>(endpoint, {
      method: "POST",
      body: data,
    }),
  put: <T>(endpoint: string, data: unknown) =>
    request<T>(endpoint, {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  patch: <T>(endpoint: string, data: unknown) =>
    request<T>(endpoint, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),
  // P139/H-02: the optional body (the passkey removal carries the
  // password re-auth) — additive; every existing delete call is
  // bodyless and unaffected.
  delete: <T>(endpoint: string, data?: unknown) =>
    request<T>(endpoint, {
      method: "DELETE",
      body: data ? JSON.stringify(data) : undefined,
    }),
  /**
   * Authorized binary download (PDF, CSV, …) — same in-memory token and
   * 401-refresh path as the JSON helpers. Never reads tokens from
   * localStorage (zero-JWT-exposure mandate — P3/D-2).
   */
  blob: async (endpoint: string): Promise<Blob> => {
    const response = await fetchWithAuth(endpoint, { method: "GET" });
    if (!response.ok) {
      // P8/G-7: downloads surface the same envelope messages as JSON
      // requests (the pre-P8 reader only looked at top-level keys, so a
      // 404 envelope became "Download failed: Not Found").
      const errorData = await response.json().catch(() => ({}));
      const envelope = (errorData as { error?: { message?: string } }).error;
      throw new ApiError(
        response.status,
        resolveErrorMessage(
          errorData,
          envelope?.message,
          `Download failed: ${response.statusText}`
        ),
        undefined,
        // P137/H-02 (the second leg): the typed code + the details ride
        // the blob path too — the step-up branch on the audit-log
        // export reads them straight from the 403 envelope.
        (errorData as { error?: { code?: string } }).error?.code,
        (errorData as { error?: { details?: Record<string, unknown> } }).error
          ?.details
      );
    }
    return response.blob();
  },
};

// API Endpoints
export const endpoints = {
  // Authentication
  auth: {
    login: "/api/v1/auth/login/",
    // P10/H-2: registration is backend-real (rate-limited, returns tokens +
    // the P4 session cookies) — the login page's dead "Create account" link
    // now routes to the register page that consumes it.
    register: "/api/v1/auth/register/",
    logout: "/api/v1/auth/logout/",
    refresh: "/api/v1/auth/refresh/",
    me: "/api/v1/auth/me/",
    changePassword: "/api/v1/auth/change-password/",
    // P101/A14: the account-security surfaces — the always-calm reset
    // request (identical 200 for registered and unregistered emails), the
    // single-use confirm, and the email-verification pair.
    passwordReset: "/api/v1/auth/password-reset/",
    passwordResetConfirm: "/api/v1/auth/password-reset/confirm/",
    verifyEmail: "/api/v1/auth/verify-email/",
    verifyEmailConfirm: "/api/v1/auth/verify-email/confirm/",
    // P10/M-3: the org switcher persists the chosen org (the backend flips
    // is_default) so the choice survives reloads and devices.
    setDefault: "/api/v1/auth/set-default-org/",
    // P105/C: the user-session read surface (auth-namespace, self-scoped —
    // the "where am I signed in" console; the current marker derives
    // from the HttpOnly refresh cookie the browser sends on this path)
    sessions: "/api/v1/auth/sessions/",
    // P136/H-02: the MFA/TOTP surfaces — the status/enroll (GET/POST),
    // the activation confirm, and the password-re-auth'd deactivate.
    mfa: "/api/v1/auth/mfa/",
    mfaConfirm: "/api/v1/auth/mfa/confirm/",
    mfaDeactivate: "/api/v1/auth/mfa/deactivate/",
    // P336/C6 (the audit reports' L-02): the step-up-gated recovery-code
    // re-mint — bodyless; revokes every standing code and returns eight
    // fresh ones ONCE ({"recovery_codes": [...], "remaining": 8}).
    mfaRegenerateRecoveryCodes: "/api/v1/auth/mfa/regenerate-recovery-codes/",
    // P137/H-02 (the second leg): the per-operation re-verification
    // window's front door — the four seam gates (filing / payments /
    // exports / role grants) read the stamp this POST writes.
    mfaStepUp: "/api/v1/auth/mfa/step-up/",
    // P139/H-02 (the third leg): the WebAuthn/passkey surfaces — the
    // management list + the register pair (authenticated) + the login
    // begin (email+password — the password verdict first) + the
    // assertion begin/finish pair (the finish branches on the
    // challenge's kind: login tokens vs the step-up window) + the
    // password-re-auth'd removal.
    webauthn: "/api/v1/auth/webauthn/",
    webauthnRegisterBegin: "/api/v1/auth/webauthn/register/begin/",
    webauthnRegisterFinish: "/api/v1/auth/webauthn/register/finish/",
    webauthnLoginBegin: "/api/v1/auth/webauthn/login/begin/",
    // P142 (the register's head) — the passwordless begin: the email
    // identifies, the possession proof authenticates, no password
    webauthnPasswordlessBegin: "/api/v1/auth/webauthn/passwordless/begin/",
    webauthnAssertionBegin: "/api/v1/auth/webauthn/assertion/begin/",
    webauthnAssertionFinish: "/api/v1/auth/webauthn/assertion/finish/",
    sessionRevoke: (jti: string) => `/api/v1/auth/sessions/${jti}/`,
    // the passkey removal takes the b64url credential id in the path
    webauthnRemove: (credentialId: string) =>
      `/api/v1/auth/webauthn/${credentialId}/`,
  },

  // Organisations
  organisations: {
    list: "/api/v1/auth/organisations/",
    // P9/O-1: the create endpoint (OrganisationListCreateView) — the
    // onboarding dead-end closer. Distinct from the auth-scoped list.
    create: "/api/v1/organisations/",
    detail: (id: string) => `/api/v1/${id}/`,
    settings: (id: string) => `/api/v1/${id}/settings/`,
    gst: (id: string) => `/api/v1/${id}/gst/`,
    // P247 (the web UI trio's second row) — the UEN claim
    // position's member read (the P240/P241 lifecycle's honest
    // state; the lifecycle actions ride the operator shell).
    uenClaim: (id: string) => `/api/v1/${id}/uen-claim/`,
    // P248 (the web UI trio's LAST row) — the sole-filer
    // break-glass record's member surface: GET the posture
    // (member-open), POST the explicit record (the filer's own
    // deliberate act; the review/revocation ride the shell).
    filingBreakGlass: (id: string) => `/api/v1/${id}/filing-break-glass/`,
    // P157 (audit 1's M-12 + the reg-34 rider) — the org policy
    // surface: the FIRST API consumer of core.organisation_setting.
    // GET lists the rows (member-readable); PUT upserts one key
    // through the validator registry (CanManageOrg).
    policies: (id: string) => `/api/v1/${id}/settings/policies/`,
    policy: (id: string, key: string) =>
      `/api/v1/${id}/settings/policies/${key}/`,
  },

  // Members (P88 — the membership-management surface, the P87 endpoints'
  // first frontend consumer; P89 adds the email-token invitation withdraw)
  members: {
    list: (orgId: string) => `/api/v1/${orgId}/members/`,
    detail: (orgId: string, membershipId: string) =>
      `/api/v1/${orgId}/members/${membershipId}/`,
    // P89 — withdraw an outstanding email-token invitation
    invitation: (orgId: string, invitationId: string) =>
      `/api/v1/${orgId}/members/invitations/${invitationId}/`,
    // P104/A — the admin unlock console (the P101 lockout's recourse)
    unlock: (orgId: string, membershipId: string) =>
      `/api/v1/${orgId}/members/${membershipId}/unlock/`,
  },

  // Roles (P88 — the invite form + the role-change dropdown's data source)
  roles: {
    list: (orgId: string) => `/api/v1/${orgId}/roles/`,
  },

  // Invitations (P88 — the member's own NON-org-scoped auth surface; a
  // PENDING member cannot reach org-scoped routes, so accept lives here;
  // P89 adds the email-token claim — the token from the delivered email,
  // claimed by the registered recipient)
  invitations: {
    list: "/api/v1/auth/invitations/",
    accept: (id: string) => `/api/v1/auth/invitations/${id}/accept/`,
    claim: "/api/v1/auth/email-invitations/claim/",
  },

  // Invoices (org-scoped) - Aligned with backend: /invoicing/documents/
  invoices: (orgId: string) => ({
    list: `/api/v1/${orgId}/invoicing/documents/`,
    detail: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/`,
    // Phase 2: These endpoints will be implemented in the backend
    approve: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/approve/`,
    void: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/void/`,
    pdf: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/pdf/`,
    send: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/send/`,
    sendInvoiceNow: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/send-invoicenow/`,
    invoiceNowStatus: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/invoicenow-status/`,
  }),

  // Contacts (org-scoped) - Aligned with backend: /invoicing/contacts/
  contacts: (orgId: string) => ({
    list: `/api/v1/${orgId}/invoicing/contacts/`,
    detail: (id: string) => `/api/v1/${orgId}/invoicing/contacts/${id}/`,
    // P102/M-03: the PDPA contact sub-resources
    consents: (id: string) => `/api/v1/${orgId}/invoicing/contacts/${id}/consents/`,
    consentWithdraw: (id: string, consentId: string) =>
      `/api/v1/${orgId}/invoicing/contacts/${id}/consents/${consentId}/withdraw/`,
    marketingClearance: (id: string, channel: string) =>
      `/api/v1/${orgId}/invoicing/contacts/${id}/marketing-clearance/?channel=${channel}`,
    erase: (id: string) => `/api/v1/${orgId}/invoicing/contacts/${id}/erase/`,
    // P152/H-03: the DNC-registry check evidence write
    dncCheck: (id: string) => `/api/v1/${orgId}/invoicing/contacts/${id}/dnc-check/`,
  }),

  // P102/M-03: the subject-access export (org-scoped, POST never GET)
  pdpa: (orgId: string) => ({
    subjectAccess: `/api/v1/${orgId}/pdpa/subject-access/`,
    // P105-A: the PDPA s26 breach-log console (the DPO surface — the
    // P104/B backend's first web consumer)
    breachLog: `/api/v1/${orgId}/pdpa/breach-log/`,
    breachLogDetail: (id: string) => `/api/v1/${orgId}/pdpa/breach-log/${id}/`,
  }),

  // P105/B: the audit-log read surface (org-scoped, can_manage_org-gated
  // in the view — the FIRST reader of audit.event_log; the P24 pagination
  // contract: ?limit=N&offset=M → results/count/next/previous)
  auditLog: (orgId: string) => ({
    log: `/api/v1/${orgId}/audit-log/`,
    // P137/H-02 (the second leg): the governance export — the org's
    // whole trail as CSV (the audit's named export surface; the step-up
    // gate rides the GET).
    export: `/api/v1/${orgId}/audit-log/export/`,
  }),

  // Journal (org-scoped) - P6/C-5: flat line-level ledger rows
  journal: (orgId: string) => ({
    ledger: `/api/v1/${orgId}/journal-entries/ledger/`,
  }),

  // Dashboard (org-scoped) - FIXED: Added /reports/ prefix to match backend
  dashboard: (orgId: string) => ({
    metrics: `/api/v1/${orgId}/reports/dashboard/metrics/`,
    alerts: `/api/v1/${orgId}/reports/dashboard/alerts/`,
  }),

  // Banking (org-scoped) - All endpoints matching backend
  banking: (orgId: string) => ({
    // Bank Accounts
    accounts: `/api/v1/${orgId}/banking/bank-accounts/`,
    accountDetail: (id: string) => `/api/v1/${orgId}/banking/bank-accounts/${id}/`,
    // Payments
    payments: `/api/v1/${orgId}/banking/payments/`,
    paymentDetail: (id: string) => `/api/v1/${orgId}/banking/payments/${id}/`,
    receivePayment: `/api/v1/${orgId}/banking/payments/receive/`,
    makePayment: `/api/v1/${orgId}/banking/payments/make/`,
    allocatePayment: (id: string) => `/api/v1/${orgId}/banking/payments/${id}/allocate/`,
    voidPayment: (id: string) => `/api/v1/${orgId}/banking/payments/${id}/void/`,
    // Bank Transactions (Reconciliation)
    transactions: `/api/v1/${orgId}/banking/bank-transactions/`,
    transactionImport: `/api/v1/${orgId}/banking/bank-transactions/import/`,
    transactionReconcile: (id: string) => `/api/v1/${orgId}/banking/bank-transactions/${id}/reconcile/`,
    transactionUnreconcile: (id: string) => `/api/v1/${orgId}/banking/bank-transactions/${id}/unreconcile/`,
    transactionSuggestMatches: (id: string) => `/api/v1/${orgId}/banking/bank-transactions/${id}/suggest-matches/`,
  }),

  // Chart of Accounts (org-scoped)
  accounts: (orgId: string) => ({
    list: `/api/v1/${orgId}/accounts/`,
    detail: (id: string) => `/api/v1/${orgId}/accounts/${id}/`,
    types: `/api/v1/${orgId}/accounts/types/`,
  }),

  // GST (org-scoped) — tax codes support ?effective_on=YYYY-MM-DD (P2) to
  // return the rate rows in force on a document date (P3/D-3 wiring).
  // P8/R-7: the full F5 return lifecycle (list / detail / generate /
  // file) joins the client.
  gst: (orgId: string) => ({
    taxCodes: `/api/v1/${orgId}/gst/tax-codes/`,
    calculate: `/api/v1/${orgId}/gst/calculate/`,
    returns: `/api/v1/${orgId}/gst/returns/`,
    returnDetail: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/`,
    returnFile: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/file/`,
    // P153/M-04: the F7 assistance view (the proposal read)
    f7Proposal: (id: string) =>
      `/api/v1/${orgId}/gst/returns/${id}/f7-proposal/`,
    // P10/H-3: the full F5 lifecycle — review (the previously-unrouted
    // edge), amend (reason required), and the deadlines banner.
    returnReview: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/review/`,
    returnAmend: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/amend/`,
    returnDeadlines: `/api/v1/${orgId}/gst/returns/deadlines/`,
    // P319/D (r3's M-03, the UI-flow closure): the four backend seams
    // that had no frontend caller — the F7 request (FILED -> the F7
    // error-disclosure draft), the auditor-exception deadline
    // extension, the F8 retained-asset schedule, and the F8
    // declare-final declarations.
    returnRequestF7: (id: string) =>
      `/api/v1/${orgId}/gst/returns/${id}/request-f7/`,
    returnExtendF7Deadline: (id: string) =>
      `/api/v1/${orgId}/gst/returns/${id}/extend-f7-deadline/`,
    returnRetainedAssets: (id: string) =>
      `/api/v1/${orgId}/gst/returns/${id}/retained-assets/`,
    returnRetainedAssetRow: (id: string, assetId: string) =>
      `/api/v1/${orgId}/gst/returns/${id}/retained-assets/${assetId}/`,
    returnDeclareFinal: (id: string) =>
      `/api/v1/${orgId}/gst/returns/${id}/declare-final/`,
    // P155/M-07 (audit 2): the GST-registration turnover monitor — the
    // live status read (the rolling 12-month taxable turnover vs the
    // IRAS S$1M threshold) + the snapshot record (the beat cadence's
    // manual twin).
    turnoverStatus: `/api/v1/${orgId}/gst/turnover-status/`,
    turnoverSnapshots: `/api/v1/${orgId}/gst/turnover-snapshots/`,
    // P150/Leg B: the P149 payment rung — the settlement evidence on
    // the FILED statutory record (one-shot).
    returnPay: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/pay/`,
    // P246: the settlement-ledger web surface — the position read
    // (the P239 read + the P245 cash arm) + the link-cash action.
    returnSettlement: (id: string) =>
      `/api/v1/${orgId}/gst/returns/${id}/settlement/`,
    allocationLinkCash: (returnId: string, allocationId: string) =>
      `/api/v1/${orgId}/gst/returns/${returnId}/allocations/${allocationId}/link-cash/`,
  }),

  // Reports (org-scoped) — P8: financial statements (P&L / balance sheet /
  // trial balance) and aged receivables/payables.
  reports: (orgId: string) => ({
    financial: `/api/v1/${orgId}/reports/financial/`,
    aged: `/api/v1/${orgId}/reports/aged/`,
  }),

  // Quotes (org-scoped) — P8/Q-4: quotes are SALES_QUOTE documents on the
  // same documents endpoint (filtered with ?type=) plus the convert route.
  quotes: (orgId: string) => ({
    list: `/api/v1/${orgId}/invoicing/documents/?type=SALES_QUOTE`,
    convert: `/api/v1/${orgId}/invoicing/quotes/convert/`,
  }),

  // Fiscal (org-scoped)
  fiscal: (orgId: string) => ({
    years: `/api/v1/${orgId}/fiscal-years/`,
    periods: `/api/v1/${orgId}/fiscal-periods/`,
    closeYear: (id: string) => `/api/v1/${orgId}/fiscal-years/${id}/close/`,
    closePeriod: (id: string) => `/api/v1/${orgId}/fiscal-periods/${id}/close/`,
    // P10/M-8: the symmetric open act — the approval error named it.
    openPeriod: (id: string) => `/api/v1/${orgId}/fiscal-periods/${id}/open/`,
  }),

  // Peppol
  peppol: (orgId: string) => ({
    transmissionLog: `/api/v1/${orgId}/peppol/transmission-log/`,
    settings: `/api/v1/${orgId}/peppol/settings/`,
    // P250: the GST InvoiceNow coverage ledger (the P249 backend's
    // member surface — the position read + the declaration)
    invoiceNowCoverage: (returnId?: string) =>
      `/api/v1/${orgId}/peppol/invoice-now-coverage/${
        returnId ? `?return_id=${returnId}` : ""
      }`,
    // P276 Wave A: the manual-evidence UPGRADE seam (the P275
    // backend's one-shot evidence fill — POST-only)
    invoiceNowCoverageEvidence: () =>
      `/api/v1/${orgId}/peppol/invoice-now-coverage/evidence/`,
  }),
};

// TanStack Query Client Configuration
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: (failureCount, error) => {
        // Don't retry on 401/403
        if (error instanceof ApiError) {
          if (error.status === 401 || error.status === 403) {
            return false;
          }
        }
        return failureCount < 2;
      },
      retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
      staleTime: 5 * 60 * 1000, // 5 minutes
      gcTime: 10 * 60 * 1000, // 10 minutes (formerly cacheTime)
      refetchOnWindowFocus: false,
      refetchOnReconnect: true,
    },
    mutations: {
      // P13/M-3: NO retries on mutations — a re-fired non-idempotent POST
      // (payment receive/make/allocate) after a network timeout would
      // double-submit money. React Query's mutation default (0) is the
      // correct policy for a financial client; idempotency keys belong
      // on the backend if retry-on-mutation is ever needed.
      retry: 0,
      onError: (error: unknown) => {
        // Global error handling
        if (error instanceof ApiError) {
          console.error("API Error:", error.message);
        }
      },
    },
  },
});
