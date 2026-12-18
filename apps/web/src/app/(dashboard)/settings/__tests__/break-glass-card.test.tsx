/**
 * P248 — the break-glass record web surface (the web UI trio's
 * LAST row, per docs/REMEDIATION_PLAN_2026-12-18_P248.md): the
 * BreakGlassCard component tests — the P241 backend family's
 * member surface productized (audit 3's LSG17-M04: "P241
 * break-glass dialog when filing under strict four-eyes").
 *
 * The postures: NONE (the honest default + the record action),
 * ACTIVE (the explicit grant: the reason + the window countdown),
 * REVIEWED (the operator's review record + the shell copy), the
 * typed 400 refusals surfaced inline, and the honest absent state.
 */
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { BreakGlassCard } from "../components/break-glass-card";
import { ApiError } from "@/lib/api-client";

const { __useBreakGlassPosition, __useRecordBreakGlass, __hasPermission } =
  vi.hoisted(() => ({
    __useBreakGlassPosition: vi.fn(),
    __useRecordBreakGlass: vi.fn(),
    __hasPermission: vi.fn(() => true),
  }));

vi.mock("@/hooks/use-organisation", () => ({
  useBreakGlassPosition: __useBreakGlassPosition,
  useRecordBreakGlass: __useRecordBreakGlass,
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({ hasPermission: __hasPermission }),
}));

const NONE = {
  filing_break_glass: {
    record_id: null,
    record_status: "NONE",
    reason: null,
    created_by: null,
    expires_at: null,
    days_remaining: null,
    reviewed_by: null,
    reviewed_at: null,
    review_note: null,
    revoked_at: null,
    window_days: 7,
  },
};

const ACTIVE = {
  filing_break_glass: {
    ...NONE.filing_break_glass,
    record_id: "bg-1",
    record_status: "ACTIVE",
    reason: "Sole filer overseas; IRAS deadline tomorrow.",
    created_by: "user-1",
    expires_at: "2026-12-24T10:00:00+08:00",
    days_remaining: 6,
  },
};

const REVIEWED = {
  filing_break_glass: {
    ...ACTIVE.filing_break_glass,
    record_status: "REVIEWED",
    reviewed_by: "op-1",
    reviewed_at: "2026-12-19T09:00:00+08:00",
    review_note: "Reason verified with the org manager by phone.",
  },
};

function renderCard() {
  const qc = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={qc}>
      <BreakGlassCard orgId="org-1" />
    </QueryClientProvider>
  );
}

beforeEach(() => {
  __useBreakGlassPosition.mockReset();
  __useRecordBreakGlass.mockReset();
  __useRecordBreakGlass.mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  });
  __hasPermission.mockReset();
  __hasPermission.mockReturnValue(true);
});

describe("BreakGlassCard (P248 — the sole-filer emergency record's member surface)", () => {
  it("r1 — the NONE posture: the honest default + the record action (gated on can_file_gst)", () => {
    __useBreakGlassPosition.mockReturnValue({ data: NONE, isLoading: false });
    const { unmount } = renderCard();
    expect(screen.getByText("NONE")).toBeTruthy();
    // the honest default copy: no emergency recorded
    expect(screen.getByText(/no emergency recorded/i)).toBeTruthy();
    // the record action: the reason textarea + the confirm
    expect(
      screen.getByPlaceholderText(/reason for the emergency/i)
    ).toBeTruthy();
    expect(screen.getByRole("button", { name: /record the emergency/i })).toBeTruthy();

    // without can_file_gst the action is disabled (the POST's own gate)
    unmount();
    __useBreakGlassPosition.mockReturnValue({ data: NONE, isLoading: false });
    __hasPermission.mockReturnValue(false);
    renderCard();
    expect(
      screen.getByRole("button", { name: /record the emergency/i })
    ).toBeDisabled();
  });

  it("r2 — the ACTIVE posture: the badge + the reason + the window countdown", () => {
    __useBreakGlassPosition.mockReturnValue({ data: ACTIVE, isLoading: false });
    renderCard();
    expect(screen.getByText("ACTIVE")).toBeTruthy();
    // the record's own words — the explicit emergency
    expect(screen.getByText(/Sole filer overseas/i)).toBeTruthy();
    // the window countdown
    expect(screen.getByText(/6 days remaining/i)).toBeTruthy();
    // the record action is hidden while a live record stands (the
    // one-live-record honesty)
    expect(screen.queryByRole("button", { name: /record the emergency/i })).toBeNull();
  });

  it("r3 — the record flow: the typed reason POSTs; the typed 400 surfaces inline", async () => {
    __useBreakGlassPosition.mockReturnValue({ data: NONE, isLoading: false });
    const mutateAsync = vi.fn().mockRejectedValue(
      new ApiError(
        400,
        "Four-eyes filing is not enforced for this organisation.",
        undefined,
        "break_glass_not_required"
      )
    );
    __useRecordBreakGlass.mockReturnValue({ mutateAsync, isPending: false });

    renderCard();
    const reason = screen.getByPlaceholderText(/reason for the emergency/i);
    await userEvent.type(reason, "Deadline tomorrow, sole filer abroad.");
    await userEvent.click(
      screen.getByRole("button", { name: /record the emergency/i })
    );

    await waitFor(() => {
      expect(mutateAsync).toHaveBeenCalledWith({
        reason: "Deadline tomorrow, sole filer abroad.",
      });
    });
    // the typed refusal surfaces INLINE (never a bare toast)
    await waitFor(() => {
      expect(screen.getByText(/not enforced for this organisation/i)).toBeTruthy();
    });
  });

  it("r4 — the REVIEWED posture: the review record + the operator-shell copy", () => {
    __useBreakGlassPosition.mockReturnValue({ data: REVIEWED, isLoading: false });
    renderCard();
    expect(screen.getByText("REVIEWED")).toBeTruthy();
    // the operator's review record
    expect(screen.getByText(/Reason verified with the org manager/i)).toBeTruthy();
    // the operator-shell copy: the review/revocation ride the shell
    expect(screen.getByText(/operator shell/i)).toBeTruthy();
  });

  it("r5 — the loading state: the skeleton, never a fabricated posture", () => {
    __useBreakGlassPosition.mockReturnValue({ data: undefined, isLoading: true });
    renderCard();
    expect(screen.queryByText("NONE")).toBeNull();
    expect(screen.queryByText("ACTIVE")).toBeNull();
  });
});
