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
 *
 * P266 (the deterministic settle redesign — the registered P265 §3
 * residual closed): the five rows now resolve every react-query fetch
 * INSIDE the act scope (the settle helper polls
 * `queryClient.isFetching() === 0` before the scope closes), and the
 * content assertions are SYNCHRONOUS `getBy*` reads — the settled
 * DOM is guaranteed, so no RTL asyncWrapper wait can straddle a
 * react-query resolution (the interaction that printed the 25-strong
 * "not configured to support act" stderr family). No assertion intent
 * changed: the same five rows, the same URL witnesses.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, fireEvent, act, cleanup, configure } from "@testing-library/react";

// P266 (the residual's true root): RTL 16's DEFAULT asyncWrapper
// clears IS_REACT_ACT_ENVIRONMENT while it runs a callback — userEvent's
// pointer-event chain (the Radix-true tab click) runs inside it, so the
// tab-trigger's state updates land with the flag cleared and React
// prints the "not configured" family for every event phase. THIS file
// uses NO findBy/waitFor (the P266 deterministic-wait redesign) — its
// asyncWrapper needs none of the flag management; the pass-through
// keeps every update inside the caller's act() scope, the honest
// attribution.
configure({ asyncWrapper: (cb) => cb() });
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

// P266 — the deterministic wait: the condition poll runs INSIDE an act
// scope, so the react-query notifications that land while polling
// trigger their React updates while IS_REACT_ACT_ENVIRONMENT is true —
// no asyncWrapper (findBy/waitFor) ever straddles a resolution (the
// interaction that printed the 25-strong "not configured to support
// act" stderr family). The condition is CONJUNCTIVE: the target fetch
// has landed (its URL is a witness) AND nothing is in flight — the
// too-early-zero race (the fetch not yet started) cannot satisfy it.
async function until(condition: () => boolean) {
  await act(async () => {
    await new Promise<void>((resolve) => {
      const check = () => (condition() ? resolve() : setTimeout(check, 5));
      check();
    });
  });
}

let activeClient: QueryClient;

async function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  activeClient = queryClient;
  const rendered = render(
    <QueryClientProvider client={queryClient}>
      <ReportsClient />
    </QueryClientProvider>
  );
  // the returns table lives under the GST F5 tab (Radix renders only
  // the active tab's content — the default is trial-balance; the
  // userEvent click is the Radix-true interaction — fireEvent's bare
  // click never trips the trigger's pointer-event chain)
  const user = userEvent.setup();
  await act(async () => {
    await user.click(screen.getByRole("tab", { name: /GST F5/i }));
  });
  await until(
    () => queryClient.isFetching() === 0 && fetchedUrls.some((u) => u.includes("offset=0"))
  );
  return rendered;
}

// P266 — the interaction helper: the click lands in its OWN act scope
// (the re-render + effects flush — the new query starts), then the
// deterministic wait polls INSIDE a second act scope until the
// target's fetch has landed, nothing is in flight, AND the DOM shows
// the settled summary — the triple conjunction closes the
// notifyManager race (a resolved fetch whose React notification has
// not rendered yet; the DOM read is the ground truth the sync getBy*
// asserts against).
async function clickSettled(
  getTarget: () => HTMLElement,
  urlWitness: (u: string) => boolean,
  domReady: string
) {
  await act(async () => {
    fireEvent.click(getTarget());
  });
  await until(
    () =>
      activeClient.isFetching() === 0 &&
      fetchedUrls.some(urlWitness) &&
      (document.body.textContent ?? "").includes(domReady)
  );
}

const RETURNS_URL = "/api/v1/org-123/gst/returns/?";

describe("ReportsClient — the returns pagination adoption (P198)", () => {
  beforeEach(() => {
    fetchedUrls.length = 0;
  });
  afterEach(() => cleanup());

  it("(a) the returns fetch carries limit and offset beside the year filter", async () => {
    await renderPage();
    // settled at render: the row is already in the DOM (the sync read)
    expect(screen.getByText(/2026-01-01/)).toBeInTheDocument();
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
    expect(screen.getByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
  });

  it("(c) a Next click drives the offset math and the truthful summary follows", async () => {
    await renderPage();
    expect(screen.getByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
    await clickSettled(
      () => screen.getByRole("button", { name: /next page/i }),
      (u) => u.includes("offset=20"),
      "Showing 21–40 of 45 rows"
    );
    expect(screen.getByText(/Showing 21–40 of 45 rows/)).toBeInTheDocument();
    expect(
      fetchedUrls.some((u) => u.startsWith(RETURNS_URL) && u.includes("offset=20"))
    ).toBe(true);
  });

  it("(d) the year change restarts the paging at offset 0", async () => {
    await renderPage();
    expect(screen.getByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
    await clickSettled(
      () => screen.getByRole("button", { name: /next page/i }),
      (u) => u.includes("offset=20"),
      "Showing 21–40 of 45 rows"
    );
    expect(screen.getByText(/Showing 21–40 of 45 rows/)).toBeInTheDocument();

    // the as-at date input drives the GST year (isoYearOf) — changing
    // it to a different year restarts the paging at the first page
    const asAtInput = screen.getByLabelText(/as at/i) as HTMLInputElement;
    await act(async () => {
      fireEvent.change(asAtInput, { target: { value: "2025-06-30" } });
    });
    await until(
      () =>
        activeClient.isFetching() === 0 &&
        fetchedUrls.some((u) => u.includes("year=2025") && u.includes("offset=0")) &&
        (document.body.textContent ?? "").includes("Showing 1–20 of 45 rows")
    );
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
    expect(screen.getByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
  });

  it("(e) the last-page boundary disables the Next button", async () => {
    await renderPage();
    expect(screen.getByText(/Showing 1–20 of 45 rows/)).toBeInTheDocument();
    await clickSettled(
      () => screen.getByRole("button", { name: /next page/i }),
      (u) => u.includes("offset=20"),
      "Showing 21–40 of 45 rows"
    );
    await clickSettled(
      () => screen.getByRole("button", { name: /next page/i }),
      (u) => u.includes("offset=40"),
      "Showing 41–45 of 45 rows"
    );
    expect(screen.getByText(/Showing 41–45 of 45 rows/)).toBeInTheDocument();
    const next = screen.getByRole("button", { name: /next page/i });
    expect((next as HTMLButtonElement).disabled).toBe(true);
  });
});
