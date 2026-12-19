/**
 * P198 (L-02-r2's consumer half) — the reports page's returns list
 * ADOPTS the paginated envelope (the P196 backend's fifth P28
 * pushdown surface): the fetch sends `?year=&limit=&offset=`, the
 * shared TablePagination renders the truthful total, a year change
 * restarts the paging, and the boundary buttons clamp.
 *
 * The contacts-pagination-state pattern: the api-client TRANSPORT is
 * mocked (URL-switching), the REAL useGSTReturns hook is exercised —
 * the fetched URLs are the contract's witness.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, fireEvent, act, cleanup } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "../reports-client";

const fetchedUrls: string[] = [];

vi.mock("@/lib/api-client", () => ({
  ApiError: class ApiError extends Error {
    status?: number;
    constructor(message: string, status?: number) {
      super(message);
      this.status = status;
    }
  },
  api: {
    get: vi.fn(async (url: string) => {
      fetchedUrls.push(url);
      if (url.includes("/reports/financial")) {
        // the universal shape covers all three statements' readers
        return {
          report_type: url.includes("profit_loss")
            ? "profit_loss"
            : url.includes("balance_sheet")
              ? "balance_sheet"
              : "trial_balance",
          currency: "SGD",
          data: {
            sections: { revenue: [], expenses: [] },
            revenue_total: "0",
            expense_total: "0",
            net_profit: "0",
            lines: [],
            totals: { total_debits: "0", total_credits: "0", balanced: true },
          },
        };
      }
      if (url.includes("/reports/aged")) {
        return { type: "receivables", as_at: "2026-12-12", results: [], totals: {} };
      }
      if (url.includes("/gst/returns/deadlines")) {
        return { results: [], count: 0 };
      }
      if (url.includes("/gst/turnover-status")) {
        return { monitored: false, alert_level: "NONE" };
      }
      if (url.includes("/gst/returns/")) {
        // the returns page envelope — count 45 drives the pager's math
        return {
          results: [
            {
              id: `ret-${fetchedUrls.length}`,
              return_type: "F5",
              period_start: "2026-01-01",
              period_end: "2026-03-31",
              filing_due_date: "2026-05-31",
              status: "COMPUTED",
              filing_reference: "",
              notes: "",
              declared: false,
              filing_late: false,
              days_until_due: 30,
              net_gst: "1000.00",
              paid_at: null,
            },
          ],
          count: 45,
        };
      }
      return { results: [], count: 0 };
    }),
    post: vi.fn(async () => ({})),
  },
  endpoints: {
    gst: (orgId: string) => ({
      taxCodes: `/api/v1/${orgId}/gst/tax-codes/`,
      calculate: `/api/v1/${orgId}/gst/calculate/`,
      returns: `/api/v1/${orgId}/gst/returns/`,
      returnDetail: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/`,
      returnFile: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/file/`,
      f7Proposal: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/f7-proposal/`,
      returnReview: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/review/`,
      returnAmend: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/amend/`,
      returnDeadlines: `/api/v1/${orgId}/gst/returns/deadlines/`,
      turnoverStatus: `/api/v1/${orgId}/gst/turnover-status/`,
      turnoverSnapshots: `/api/v1/${orgId}/gst/turnover-snapshots/`,
      returnPay: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/pay/`,
    }),
    reports: (orgId: string) => ({
      financial: `/api/v1/${orgId}/reports/financial/`,
      aged: `/api/v1/${orgId}/reports/aged/`,
    }),
  },
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: { id: "org-123", name: "Test Org", gst_registered: true },
    isLoading: false,
    hasPermission: () => true,
  }),
}));

async function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  const rendered = render(
    <QueryClientProvider client={queryClient}>
      <ReportsClient />
    </QueryClientProvider>
  );
  // the returns table lives under the GST F5 tab (Radix renders only
  // the active tab's content — the default is trial-balance; the
  // userEvent click is the Radix-true interaction — fireEvent's bare
  // click never trips the trigger's pointer-event chain)
  // P265 (the act-hygiene wave): the residual "not configured to
  // support act" stderr in THIS file is the RTL asyncWrapper design
  // interaction (waitFor deliberately clears IS_REACT_ACT_ENVIRONMENT
  // while the react-query resolution lands against the open act
  // queue) — REGISTERED in the P265 plan §3; the genuine not-wrapped
  // and suspended classes are fixed wave-wide.
  const user = userEvent.setup();
  await act(async () => {
    await user.click(screen.getByRole("tab", { name: /GST F5/i }));
  });
  return rendered;
}

const wait = (ms: number) =>
  act(async () => {
    await new Promise((r) => setTimeout(r, ms));
  });

const RETURNS_URL = "/api/v1/org-123/gst/returns/?";

describe("ReportsClient — the returns pagination adoption (P198)", () => {
  beforeEach(() => {
    fetchedUrls.length = 0;
  });
  afterEach(() => cleanup());

  it("(a) the returns fetch carries limit and offset beside the year filter", async () => {
    await renderPage();
    // any return row proves the returns fetch resolved (the period cell)
    expect(await screen.findByText(/2026-01-01/)).toBeTruthy();
    const returnsFetch = fetchedUrls.find(
      (u) => u.startsWith(RETURNS_URL) && !u.includes("deadlines")
    );
    expect(returnsFetch, `the returns URL must carry the page params — got: ${fetchedUrls.join(", ")}`).toBeTruthy();
    expect(returnsFetch).toContain("limit=");
    expect(returnsFetch).toContain("offset=0");
    expect(returnsFetch).toContain("year=");
  });

  it("(b) the shared TablePagination renders the truthful total under the returns table", async () => {
    await renderPage();
    expect(await screen.findByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
  });

  it("(c) a Next click drives the offset math and the truthful summary follows", async () => {
    await renderPage();
    expect(await screen.findByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /next page/i }));
    expect(await screen.findByText(/Showing 21–40 of 45 rows/)).toBeInTheDocument();
    expect(
      fetchedUrls.some((u) => u.startsWith(RETURNS_URL) && u.includes("offset=20"))
    ).toBe(true);
  });

  it("(d) the year change restarts the paging at offset 0", async () => {
    await renderPage();
    expect(await screen.findByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /next page/i }));
    expect(await screen.findByText(/Showing 21–40 of 45 rows/)).toBeInTheDocument();

    // the as-at date input drives the GST year (isoYearOf) — changing
    // it to a different year restarts the paging at the first page
    const asAtInput = screen.getByLabelText(/as at/i) as HTMLInputElement;
    fireEvent.change(asAtInput, { target: { value: "2025-06-30" } });
    await wait(100);
    expect(
      fetchedUrls.some(
        (u) =>
          u.startsWith(RETURNS_URL) &&
          u.includes("year=2025") &&
          u.includes("offset=0")
      )
    ).toBe(true);
    expect(
      fetchedUrls.some(
        (u) =>
          u.startsWith(RETURNS_URL) &&
          u.includes("year=2025") &&
          u.includes("offset=20")
      )
    ).toBe(false);
    expect(await screen.findByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
  });

  it("(e) the last-page boundary disables the Next button", async () => {
    await renderPage();
    expect(await screen.findByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /next page/i }));
    await wait(60);
    fireEvent.click(screen.getByRole("button", { name: /next page/i }));
    expect(await screen.findByText(/Showing 41–45 of 45 rows/)).toBeInTheDocument();
    const next = screen.getByRole("button", { name: /next page/i });
    expect((next as HTMLButtonElement).disabled).toBe(true);
  });
});
