/**
 * P135 (audit 2's M-05): the origin-mismatch warning — the UI half of
 * the canonical-host fix. The P127 disclosure: opening the dev app at
 * `http://127.0.0.1:3000` while the API client calls
 * `http://localhost:8000` is CROSS-SITE to the browser (127.0.0.1 and
 * localhost are different sites; the port is irrelevant to SameSite),
 * so the SameSite=Lax refresh cookie is dropped on XHR — the SPA
 * survives on the in-memory token and a cold reload looks like a
 * session expiry. The audit's fix: "canonical host per env, UI
 * origin-mismatch warning" — this component is the warning half.
 */

import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { OriginMismatchWarning } from "../origin-mismatch-warning";

describe("OriginMismatchWarning (P135 / audit 2's M-05)", () => {
  it("renders the warning on the alias split (127.0.0.1 page vs localhost API)", () => {
    const { container } = render(
      <OriginMismatchWarning
        apiBaseUrl="http://localhost:8000"
        pageHostname="127.0.0.1"
      />
    );
    const banner = screen.getByTestId("origin-mismatch-warning");
    expect(banner).toBeTruthy();
    // the facts: both hostnames are named
    expect(banner.textContent).toContain("127.0.0.1");
    expect(banner.textContent).toContain("localhost");
    // the consequence: the refresh cookie drops
    expect(banner.textContent!.toLowerCase()).toContain("cookie");
    // the remedy: the canonical host form (the API's own hostname)
    expect(banner.textContent).toContain("http://localhost:3000");
    // a11y: it is a labelled alert region, not a bare div
    expect(container.querySelector('[role="alert"]')).toBeTruthy();
  });

  it("stays quiet when the pair matches (localhost page, localhost API)", () => {
    const { container } = render(
      <OriginMismatchWarning
        apiBaseUrl="http://localhost:8000"
        pageHostname="localhost"
      />
    );
    expect(
      container.querySelector('[data-testid="origin-mismatch-warning"]')
    ).toBeNull();
  });

  it("never fires for an https API base (the production shape)", () => {
    // production: web on ledgersg.sg, API on api.ledgersg.sg — a
    // legitimate different-host single-origin deployment; the guard
    // is http-only (the dev/Docker shapes) by design.
    const { container } = render(
      <OriginMismatchWarning
        apiBaseUrl="https://api.ledgersg.sg"
        pageHostname="ledgersg.sg"
      />
    );
    expect(
      container.querySelector('[data-testid="origin-mismatch-warning"]')
    ).toBeNull();
  });

  it("stays quiet with no overrides (the browser-derived path)", () => {
    // No prop overrides: the hostname arrives from the browser via
    // useSyncExternalStore (jsdom runs on localhost — matching the
    // default API base localhost:8000, the normal dev shape: quiet).
    // The server snapshot renders "" (quiet) — the hydration-safety
    // half is the pattern itself (useSyncExternalStore's third arg).
    const { container } = render(
      <OriginMismatchWarning apiBaseUrl="http://localhost:8000" />
    );
    expect(
      container.querySelector('[data-testid="origin-mismatch-warning"]')
    ).toBeNull();
  });

  it("stays quiet on an unparseable API base (not our diagnostic)", () => {
    const { container } = render(
      <OriginMismatchWarning apiBaseUrl="not a url" pageHostname="localhost" />
    );
    expect(
      container.querySelector('[data-testid="origin-mismatch-warning"]')
    ).toBeNull();
  });
});
