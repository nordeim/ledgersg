"use client";

import { useSyncExternalStore } from "react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertTriangle } from "lucide-react";
import { API_BASE_URL } from "@/lib/api-client";

interface OriginMismatchWarningProps {
  /** The API base to guard — defaults to the client's single seam
   * (API_BASE_URL from api-client; never a second derivation). */
  apiBaseUrl?: string;
  /** Override for tests; the browser hostname otherwise arrives via
   * effect (the hydration-safe pattern — first paint renders null). */
  pageHostname?: string;
}

/**
 * P135 (audit 2's M-05): the origin-mismatch warning — the UI half of
 * the canonical-host fix. The P127 disclosure: opening the dev app at
 * `http://127.0.0.1:3000` while the API client calls
 * `http://localhost:8000` is CROSS-SITE to the browser (127.0.0.1 and
 * localhost are different sites; the port is irrelevant to SameSite),
 * so the SameSite=Lax refresh cookie is dropped on XHR — the SPA
 * survives on the in-memory token and a cold reload looks like a
 * session expiry. The audit's fix: "canonical host per env, UI
 * origin-mismatch warning."
 *
 * The http-guard: the warning fires ONLY for http:// API bases (the
 * dev/Docker shapes) — production https deployments legitimately run
 * web and API on different hosts and must never see this banner.
 * Quiet in every matched/unparseable shape; no blocking, ever — it is
 * a dev-diagnostics surface.
 */
export function OriginMismatchWarning({
  apiBaseUrl = API_BASE_URL,
  pageHostname,
}: OriginMismatchWarningProps) {
  // Hydration-safe browser read: the hostname arrives via
  // useSyncExternalStore — the server snapshot is "" (quiet), the
  // client snapshot reads window.location.hostname post-hydration;
  // no effect, no setState, no cascading render. The hostname never
  // changes without a full navigation (which re-runs everything).
  const browserHostname = useSyncExternalStore(
    () => () => {},
    () => window.location.hostname,
    () => ""
  );

  const host = pageHostname ?? browserHostname;
  if (!host) return null;

  let apiHostname: string;
  try {
    const url = new URL(apiBaseUrl);
    // The http-guard — production https shapes never fire.
    if (url.protocol !== "http:") return null;
    apiHostname = url.hostname;
  } catch {
    // An unparseable base is a config error the boot surfaces
    // elsewhere — not this banner's diagnostic to guess.
    return null;
  }
  if (apiHostname === host) return null;

  return (
    <Alert variant="destructive" className="rounded-sm" data-testid="origin-mismatch-warning">
      <AlertTriangle className="h-4 w-4" />
      <AlertDescription>
        <p className="font-medium">
          Dev origin mismatch: this page is on <strong>{host}</strong> but
          the API is at <strong>{apiHostname}</strong> — cross-site to the
          browser.
        </p>
        <p className="mt-1 text-sm">
          The refresh cookie is SameSite=Lax: cross-site XHR drops it, so a
          cold reload will look like a session expiry (the app survives on
          the in-memory token alone). Open the app on the API&apos;s host
          form — <strong>http://{apiHostname}:3000</strong> — never{" "}
          {host} against {apiHostname}.
        </p>
      </AlertDescription>
    </Alert>
  );
}
