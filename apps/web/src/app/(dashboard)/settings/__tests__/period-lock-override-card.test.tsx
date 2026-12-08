/**
 * P133/B — the period-lock override evidence card's web surface: the
 * rows render (the ticket, the moved-from → entry-date pair, the
 * actor), the empty state renders when no override has fired, and
 * the ungated member sees NO card at all (the manager-only governance
 * surface — the same gate the audit-log card rides).
 */

import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { PeriodLockOverrideCard } from "../components/period-lock-override-card";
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
      id: 51,
      action: "PERIOD_LOCK_OVERRIDE",
      entity_schema: "journal",
      entity_table: "entry",
      entity_id: "22222222-2222-4222-8222-222222222222",
      actor_email: "operator@ledgersg.sg",
      changed_fields: null,
      ip_address: "192.0.2.10",
      user_agent: "probe/1.0",
      request_path: "/api/v1/x/journal/entries/",
      old_data: null,
      // the P131 evidence row's own payload shape: the ticket + the
      // write facts the trigger builds
      new_data: {
        ticket: "CORR-2026-1208-001",
        table: "entry",
        row_id: "22222222-2222-4222-8222-222222222222",
        entry_id: "22222222-2222-4222-8222-222222222222",
        entry_date: "2026-12-15",
        moved_from: "2026-11-30",
        override_guc: "on",
      },
      created_at: "2026-12-08T09:30:00Z",
    },
    {
      id: 50,
      action: "PERIOD_LOCK_OVERRIDE",
      entity_schema: "journal",
      entity_table: "line",
      entity_id: "33333333-3333-4333-8333-333333333333",
      actor_email: null,
      changed_fields: null,
      ip_address: null,
      user_agent: "",
      request_path: "",
      old_data: null,
      new_data: {
        ticket: "CORR-2026-1207-002",
        table: "line",
        row_id: "33333333-3333-4333-8333-333333333333",
        entry_id: "22222222-2222-4222-8222-222222222222",
        entry_date: "2026-12-10",
        moved_from: null,
        override_guc: "on",
      },
      created_at: "2026-12-07T14:00:00Z",
    },
  ],
  count: 2,
  next: null,
  previous: null,
};

function renderCard() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <PeriodLockOverrideCard orgId={ORG_ID} />
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  __testHasPermission.mockReturnValue(true);
  __useAuditLog.mockReset();
});

describe("PeriodLockOverrideCard (P133/B — audit 2's M-03 surface)", () => {
  it("queries the override action through the existing audit endpoint", () => {
    __useAuditLog.mockReturnValue({ data: PAGE, isLoading: false, isError: false });
    renderCard();
    expect(__useAuditLog).toHaveBeenCalledWith(
      ORG_ID,
      expect.objectContaining({ action: "PERIOD_LOCK_OVERRIDE" }),
    );
  });

  it("renders the ticket, the moved-from pair and the actor per row", () => {
    __useAuditLog.mockReturnValue({ data: PAGE, isLoading: false, isError: false });
    renderCard();
    expect(screen.getAllByText(/CORR-2026-1208-001/).length).toBeGreaterThan(0);
    expect(
      screen.getByText(/2026-11-30.*2026-12-15/),
    ).toBeInTheDocument();
    expect(screen.getByText(/operator@ledgersg.sg/)).toBeInTheDocument();
    // the second row: a line-level write with no moved_from — the date
    // fact still renders (no empty arrow pair)
    expect(screen.getAllByText(/CORR-2026-1207-002/).length).toBeGreaterThan(0);
  });

  it("renders the empty state when no override has fired", () => {
    __useAuditLog.mockReturnValue({
      data: { results: [], count: 0, next: null, previous: null },
      isLoading: false,
      isError: false,
    });
    renderCard();
    expect(screen.getByText(/No period-lock overrides/i)).toBeInTheDocument();
  });

  it("renders the operator-contract note (the ticket requirement)", () => {
    __useAuditLog.mockReturnValue({ data: PAGE, isLoading: false, isError: false });
    renderCard();
    expect(screen.getByText(/ticket/i)).toBeInTheDocument();
  });

  it("mounts nothing for a member without the manage-org flag", () => {
    __testHasPermission.mockReturnValue(false);
    __useAuditLog.mockReturnValue({ data: undefined, isLoading: false, isError: false });
    const { container } = renderCard();

    expect(container.firstChild).toBeNull();
    // the hook is called with a NULL org id (the enabled:false shape —
    // no fetch fires for the ungated member)
    expect(__useAuditLog).toHaveBeenCalledWith(
      null,
      expect.objectContaining({ action: "PERIOD_LOCK_OVERRIDE" }),
    );
  });

  it("renders the error state when the trail cannot be loaded", () => {
    __useAuditLog.mockReturnValue({ data: undefined, isLoading: false, isError: true });
    renderCard();
    expect(screen.getByRole("alert")).toHaveTextContent(/could not be loaded/i);
  });
});
