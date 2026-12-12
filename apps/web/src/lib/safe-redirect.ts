/**
 * P201 (audits 2026-12-12_3 N-1 / _5 R5-L1 / _7 R3-N1) — the shared
 * same-origin redirect guard for the login ceremony's three
 * post-authentication pushes (the credential arm and both passkey
 * finish arms of `src/app/(auth)/login/page.tsx`).
 *
 * The pre-P201 guard `requested.startsWith("/") &&
 * !requested.startsWith("//")` was backslash-blind: WHATWG normalizes
 * `\` to `/` inside special URLs, so `/\evil.com` slipped the
 * path-only check and the freshly-authenticated session followed a
 * protocol-relative hop off-site (CWE-601, the P16/FE-M1 residual the
 * audits named). The shape here: any backslash is refused outright
 * (the parser cannot be trusted to keep it visible), everything else
 * is resolved against the app's own origin and must stay there, and
 * a same-origin path survives with its query and hash verbatim.
 */
export const DEFAULT_REDIRECT = "/dashboard";

export function safeRedirect(requested: string | null | undefined): string {
  if (!requested) {
    return DEFAULT_REDIRECT;
  }
  // WHATWG normalizes "\" to "/" in special URLs — a path-only check
  // cannot see the protocol-relative hop `/\evil.com` becomes; refuse
  // any backslash outright.
  if (requested.includes("\\")) {
    return DEFAULT_REDIRECT;
  }
  if (!requested.startsWith("/")) {
    return DEFAULT_REDIRECT;
  }
  try {
    const parsed = new URL(requested, window.location.origin);
    if (parsed.origin !== window.location.origin) {
      return DEFAULT_REDIRECT;
    }
    return parsed.pathname + parsed.search + parsed.hash;
  } catch {
    return DEFAULT_REDIRECT;
  }
}
