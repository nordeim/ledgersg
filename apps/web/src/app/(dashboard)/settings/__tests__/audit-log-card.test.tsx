/**
 * P105-B — the audit-trail card's web surface: the rows render (the
 * action badge, the entity, the changed fields, the actor), the
 * filters ride the query, the P24 pagination envelope drives the
 * pager, and the ungated member sees NO card at all (the manager-only
 * governance surface).
 */

import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuditLogCard } from "../components/audit-log-card";
import type { AuditLogResponse } from "@/hooks/use-audit-log";

const { __testHasPermission, __useAuditLog } = vi.hoisted(() => ({
  __testHasPermission: vi.fn(() => true),
  __useAuditLog: vi.fn(),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({ hasPermission: __testHasPermission }),
}));

vi.mock("@/hooks/use-audit-log", () => ({
  useAuditLog: (...args: unknown[]) => __useAuditLog(...args),
}));

const ORG_ID = "11111111-1111-4111-8111-111111111111";

const PAGE: AuditLogResponse = {
  results: [
    {
      id: 42,
      action: "APPROVE",
      entity_schema: "invoicing",
      entity_table: "document",
      entity_id: "22222222-2222-4222-8222-222222222222",
      actor_email: "approver@ledgersg.sg",
      changed_fields: ["status", "total"],
      ip_address: "192.0.2.10",
      user_agent: "probe/1.0",
      request_path: "/api/v1/x/invoicing/documents/",
      old_data: null,
      new_data: null,
      created_at: "2026-12-01T09:30:00Z",
    },
    {
      id: 41,
      action: "CREATE",
      entity_schema: "core",
      entity_table: "organisation",
      entity_id: "33333333-3333-4333-8333-333333333333",
      actor_email: null,
      // the REAL shape: the trigger-written rows carry changed_fields NULL
      // (246 such rows in the live dev DB) — the render must be defensive
      // (the e2e crash the card first shipped)
      changed_fields: null,
      ip_address: null,
      user_agent: "",
      request_path: "",
      old_data: null,
      new_data: null,
      created_at: "2026-12-01T09:00:00Z",
    },
  ],
  count: 12,
  next: "https://api.example/audit-log/?limit=10&offset=10",
  previous: null,
};

const renderCard = () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <AuditLogCard orgId={ORG_ID} />
    </QueryClientProvider>
  );
};

beforeEach(() => {
  vi.clearAllMocks();
  __testHasPermission.mockReturnValue(true);
  __useAuditLog.mockReturnValue({ data: PAGE, isLoading: false, isError: false });
});

describe("P105-B: the audit-log card (the governance console)", () => {
  it("renders the trail rows (action, entity, changed fields, actor)", () => {
    renderCard();

    expect(screen.getByText(/Audit trail/i)).toBeInTheDocument();
    // the filter select's options also carry the action strings — scope
    // to the event rows
    const approveRow = screen.getByLabelText("audit event APPROVE");
    expect(within(approveRow).getByText(/invoicing\.document/)).toBeInTheDocument();
    expect(within(approveRow).getByText(/\[status, total\]/)).toBeInTheDocument();
    expect(within(approveRow).getByText(/approver@ledgersg.sg/)).toBeInTheDocument();
    // the system row's null actor renders as the system marker
    const createRow = screen.getByLabelText("audit event CREATE");
    expect(within(createRow).getByText(/system/)).toBeInTheDocument();
  });

  // ── P127/H-05 (audit 2): the changed_fields disclosure banner ──────

  it("renders the disclosure banner when the host carries the cutoff", () => {
    __useAuditLog.mockReturnValue({
      data: { ...PAGE, field_level_deltas_from: "2026-12-06T00:00:00+00:00" },
      isLoading: false,
      isError: false,
    });
    renderCard();

    const banner = screen.getByRole("note");
    expect(
      within(banner).getByText(/do not include field-level change details/i)
    ).toBeInTheDocument();
    expect(within(banner).getByText(/2026-12-06/)).toBeInTheDocument();
  });

  it("renders no banner when the cutoff is null (full coverage)", () => {
    __useAuditLog.mockReturnValue({
      data: { ...PAGE, field_level_deltas_from: null },
      isLoading: false,
      isError: false,
    });
    renderCard();

    expect(screen.queryByRole("note")).not.toBeInTheDocument();
  });

  it("renders the immutability copy (corrections are reversals)", () => {
    renderCard();

    expect(screen.getByText(/append-only/i)).toBeInTheDocument();
    expect(screen.getByText(/corrections are reversals, never edits/i)).toBeInTheDocument();
  });

  it("mounts nothing for a member without the manage-org flag", () => {
    __testHasPermission.mockReturnValue(false);
    const { container } = renderCard();

    expect(container.firstChild).toBeNull();
  });

  it("drives the pager from the P24 envelope (next/previous buttons)", () => {
    renderCard();

    expect(screen.getByLabelText("Previous page")).toBeDisabled();
    expect(screen.getByLabelText("Next page")).toBeEnabled();
    expect(screen.getByText(/1–2 of 12/)).toBeInTheDocument();
  });

  it("rides the filters through the hook's arguments", async () => {
    renderCard();
    const user = userEvent.setup();

    await user.selectOptions(screen.getByLabelText(/Action/), "VOID");

    expect(__useAuditLog).toHaveBeenLastCalledWith(
      ORG_ID,
      expect.objectContaining({ action: "VOID", entityTable: undefined })
    );
  });

  it("offers the PERIOD_LOCK_OVERRIDE action in the filter dropdown (P133/B)", async () => {
    // the P131 evidence action joins the ad-hoc filter path — the
    // auditor's own drill-down beside the dedicated override card
    renderCard();
    const user = userEvent.setup();

    await user.selectOptions(screen.getByLabelText(/Action/), "PERIOD_LOCK_OVERRIDE");

    expect(__useAuditLog).toHaveBeenLastCalledWith(
      ORG_ID,
      expect.objectContaining({ action: "PERIOD_LOCK_OVERRIDE" })
    );
  });

  it("renders the honest empty state", () => {
    __useAuditLog.mockReturnValue({
      data: { results: [], count: 0, next: null, previous: null },
      isLoading: false,
      isError: false,
    });
    renderCard();

    expect(screen.getByLabelText("the empty state")).toHaveTextContent(
      /No audit events match/i
    );
  });
});

// ---------------------------------------------------------------------------
// P176 / Leg E (F-5) — the export's generic error surface: a non-typed
// failure (network, 500) must not be silently swallowed — the export
// button's own card carries the feedback (the typed 403 already re-arms
// the prompt; every other error now gets its surface too).
// ---------------------------------------------------------------------------

describe("P176 (Leg E) — the audit-log export's generic error surface", () => {
  it("a generic failure surfaces the message (never a silent swallow)", async () => {
    __useAuditLog.mockReturnValue({ data: PAGE, isLoading: false, isError: false });
    const apiMod = await import("@/lib/api-client");
    const blobSpy = vi
      .spyOn(apiMod.api, "blob")
      .mockRejectedValue(new Error("the network is down"));

    try {
      renderCard();
      const user = userEvent.setup();
      await user.click(screen.getByRole("button", { name: /export csv/i }));

      expect(
        await screen.findByTestId("audit-export-error")
      ).toBeInTheDocument();
      expect(screen.getByText(/export failed/i)).toBeInTheDocument();
    } finally {
      blobSpy.mockRestore();
    }
  });

  it("a successful export renders no error surface (the honest quiet)", async () => {
    __useAuditLog.mockReturnValue({ data: PAGE, isLoading: false, isError: false });
    const apiMod = await import("@/lib/api-client");
    const blobSpy = vi
      .spyOn(apiMod.api, "blob")
      .mockResolvedValue(new Blob(["id,action\n42,APPROVE"], { type: "text/csv" }));

    try {
      renderCard();
      const user = userEvent.setup();
      await user.click(screen.getByRole("button", { name: /export csv/i }));

      await waitFor(() => {
        expect(blobSpy).toHaveBeenCalledTimes(1);
      });
      expect(screen.queryByTestId("audit-export-error")).not.toBeInTheDocument();
    } finally {
      blobSpy.mockRestore();
    }
  });
});

// ---------------------------------------------------------------------------
// P177 — the enrolment-flavour refusal's persistent surface (forward
// item 5, the five-surface batch): the typed 403
// mfa_enrolment_required refusal renders the enrolment-required panel
// (the login-page P157 copy class — the enrolment-window story + the
// manager-rescue remedy), never a vanishing toast alone.
// ---------------------------------------------------------------------------

describe("P177 — the export's enrolment refusal surface", () => {
  it("the typed mfa_enrolment_required refusal renders the enrolment panel", async () => {
    __useAuditLog.mockReturnValue({ data: PAGE, isLoading: false, isError: false });
    const { ApiError } = await import("@/lib/api-client");
    const enrolment403 = new ApiError(
      403,
      "Your organisation requires two-factor authentication for your " +
        "role. Enable it within your enrolment window; past it, ask your " +
        "organisation manager to re-save the MFA policy to re-issue the " +
        "window.",
      undefined,
      "mfa_enrolment_required"
    );
    const blobSpy = vi
      .spyOn((await import("@/lib/api-client")).api, "blob")
      .mockRejectedValue(enrolment403);

    try {
      renderCard();
      const user = userEvent.setup();
      await user.click(screen.getByRole("button", { name: /export csv/i }));

      expect(
        await screen.findByTestId("mfa-enrolment-required")
      ).toBeInTheDocument();
      expect(
        screen.getByText(/within your enrolment window/i)
      ).toBeInTheDocument();
      expect(
        screen.getByText(/organisation manager to re-save the MFA policy/i)
      ).toBeInTheDocument();
      // no code prompt for a member with no factor
      expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    } finally {
      blobSpy.mockRestore();
    }
  });
});
