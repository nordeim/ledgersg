/**
 * P337 (verified visually at 375×667 and 768×1024) — the dashboard's
 * compliance-alert cards collapse at phone and tablet widths.
 *
 * The card was ONE non-wrapping flex row (`flex items-center gap-3`):
 * an icon, a text block on `flex-1` (flex-basis 0) and the action link.
 * When the action's natural width met the row, the text block — with
 * zero basis — was squeezed to a 0px box and its words painted one per
 * line underneath the action (measured live: text box width 0, the
 * action overlapping the painted glyphs, on every card at 375 and on the
 * GST card at 768). The fix is the layout contract this file pins:
 *
 *  - the card STACKS below the `sm` breakpoint (text above the action)
 *    and rows from `sm` up (`flex-col sm:flex-row`) — the desktop row is
 *    unchanged;
 *  - the text container keeps `min-w-0` and, in the row, a minimum share
 *    of the width (the pre-fix basis-0 squeeze is what collapsed it);
 *  - the title/description wrap (`overflow-wrap`) and the action may
 *    shrink-wrap and wrap too (`min-w-0`, `self-start` below sm);
 *  - colours stay on the theme tokens (no literal palette classes).
 *
 * jsdom has no layout, so these rows pin the class contract the way the
 * shell's other layout pins do; the pixel proof was measured live with a
 * Playwright probe at 375×667 / 768×1024 (and 1280×800 for the unchanged
 * desktop row).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { DashboardClient } from "../dashboard-client";
import * as apiClient from "@/lib/api-client";

vi.mock("@/lib/api-client", () => ({
  api: { get: vi.fn() },
  endpoints: {
    dashboard: (orgId: string) => ({
      metrics: `/api/v1/${orgId}/reports/dashboard/metrics/`,
    }),
  },
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: { id: "org-1", name: "Layout Org" },
    user: { full_name: "Founder" },
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn(), back: vi.fn() }),
}));

vi.mock("@/hooks/use-members", () => ({
  useMyInvitations: vi.fn().mockReturnValue({
    data: { results: [], count: 0 },
    isLoading: false,
  }),
  useAcceptInvitation: vi.fn().mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
}));

vi.mock("../dashboard-actions", () => ({
  DashboardActions: () => <div data-testid="dashboard-actions" />,
}));

// the two alerts the live dashboard served at the verified widths —
// the long strings are the point (they are what overflowed)
const ALERTS = [
  {
    id: "alert-overdue-invoices",
    title: "Overdue Invoices",
    message: "11 sales invoice(s) are overdue for payment.",
    severity: "HIGH",
    action_required: "Review and follow up on overdue invoices.",
  },
  {
    id: "alert-gst-filing-overdue",
    title: "GST Filing OVERDUE",
    message:
      "The Jan 2026 return is 306 day(s) past its filing due date (28 Feb 2026) — late filing penalties apply.",
    severity: "CRITICAL",
    action_required:
      "File the overdue GST return now (penalties accrue from the due date).",
  },
];

const METRICS = {
  gst_payable: "0.0000",
  gst_payable_display: "SGD 0.00",
  outstanding_receivables: "SGD 1,417.00",
  outstanding_payables: "SGD 0.00",
  revenue_mtd: "SGD 0.00",
  revenue_ytd: "SGD 0.00",
  cash_on_hand: "SGD 0.00",
  gst_threshold_status: "SAFE",
  gst_threshold_utilization: 0,
  current_turnover: "SGD 0.00",
  gst_threshold_limit: "SGD 1,000,000.00",
  compliance_alerts: ALERTS,
  invoices_pending: 0,
  invoices_overdue: 11,
  invoices_peppol_pending: 0,
  current_gst_period: {
    start_date: "2026-11-01",
    end_date: "2026-11-30",
    filing_due_date: "2026-12-31",
    days_remaining: 39,
  },
};

const classesOf = (el: Element) => el.className.split(/\s+/);

/** the card = the action link's own parent (the row that holds text + action) */
function cardFor(actionName: RegExp) {
  const action = screen.getByRole("link", { name: actionName });
  const card = action.parentElement;
  if (!card) throw new Error("the alert action must live inside its card");
  return { action, card };
}

/** the card's direct child that carries the alert text */
function textContainerOf(card: Element, title: HTMLElement) {
  const container = Array.from(card.children).find((child) =>
    child.contains(title)
  );
  if (!container) throw new Error("the card must hold the alert text");
  return container;
}

describe("DashboardClient compliance-alert card layout (P337)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(apiClient.api.get).mockResolvedValue(METRICS);
  });

  it("the card stacks below sm and rows from sm up (text above the action on phones)", async () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <DashboardClient />
      </QueryClientProvider>
    );
    await screen.findByText("GST Filing OVERDUE");

    for (const actionName of [/review and follow up/i, /file the overdue gst/i]) {
      const { card } = cardFor(actionName);
      const classes = classesOf(card);
      expect(classes, "the card is a flex container").toContain("flex");
      // below sm: a column (the action drops under the text)
      expect(classes).toContain("flex-col");
      // from sm: the row returns (the desktop layout is unchanged)
      expect(classes).toContain("sm:flex-row");
      // the stacked items keep the card's own gap unit
      expect(classes).toContain("gap-3");
    }
  });

  it("the text container and the action are siblings in that stacking container", async () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <DashboardClient />
      </QueryClientProvider>
    );
    await screen.findByText("GST Filing OVERDUE");

    for (const [titleText, actionName] of [
      ["Overdue Invoices", /review and follow up/i],
      ["GST Filing OVERDUE", /file the overdue gst/i],
    ] as const) {
      const title = screen.getByText(titleText);
      const { action, card } = cardFor(actionName);
      const text = textContainerOf(card, title);
      // both are DIRECT children of the one stacking container
      expect(text.parentElement).toBe(card);
      expect(action.parentElement).toBe(card);
      // the text sits first in DOM order (above the action once stacked;
      // before it once rowed — left-to-right reading order either way)
      expect(
        Array.prototype.indexOf.call(card.children, text)
      ).toBeLessThan(Array.prototype.indexOf.call(card.children, action));
    }
  });

  it("the title and the description wrap, inside a min-w-0 text block with a row-phase width floor", async () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <DashboardClient />
      </QueryClientProvider>
    );
    await screen.findByText("GST Filing OVERDUE");

    for (const [titleText, messageText] of [
      ["Overdue Invoices", /11 sales invoice\(s\) are overdue/i],
      ["GST Filing OVERDUE", /306 day\(s\) past its filing due date/i],
    ] as const) {
      const title = screen.getByText(titleText);
      const message = screen.getByText(messageText);
      // the description is the title's sibling inside the text block
      const textBlock = title.parentElement;
      expect(textBlock).not.toBeNull();
      expect(textBlock!.contains(message)).toBe(true);
      // the block may shrink (a long token wraps instead of overflowing)
      expect(classesOf(textBlock!)).toContain("min-w-0");
      // …and the text container itself never collapses to the basis-0
      // squeeze: it may shrink, and holds a minimum share of the row at sm+
      const textContainer = textBlock!.parentElement!;
      const containerClasses = classesOf(textContainer);
      expect(containerClasses).toContain("min-w-0");
      expect(
        containerClasses.some((c) => /^sm:min-w-(?:48|\[12rem\])$/.test(c)),
        `the text container needs the sm+ width floor (got: ${containerClasses.join(" ")})`
      ).toBe(true);
      // the text itself wraps at arbitrary points when a token is too long
      for (const el of [title, message]) {
        expect(
          classesOf(el).some((c) => c === "break-words" || c === "wrap-break-word"),
          `${el.tagName} must carry a wrapping utility (got: ${el.className})`
        ).toBe(true);
      }
    }
  });

  it("the action shrink-wraps below sm and may wrap in the row", async () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <DashboardClient />
      </QueryClientProvider>
    );
    await screen.findByText("GST Filing OVERDUE");

    for (const actionName of [/review and follow up/i, /file the overdue gst/i]) {
      const { action } = cardFor(actionName);
      const classes = classesOf(action);
      // stacked: the link is as wide as its text, not stretched full-width
      expect(classes).toContain("self-start");
      // rowed: it may wrap rather than squeezing the text to nothing
      expect(classes).toContain("min-w-0");
      expect(classes).not.toContain("whitespace-nowrap");
      // the link's own contract is untouched
      expect(action).toHaveAttribute("href", "/reports");
    }
  });

  it("the severity tokens and the alert content are unchanged, on theme tokens only", async () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <DashboardClient />
      </QueryClientProvider>
    );
    await screen.findByText("GST Filing OVERDUE");

    const { card: high } = cardFor(/review and follow up/i);
    expect(classesOf(high)).toContain("bg-warning/10");
    expect(classesOf(high)).toContain("border-warning");
    const { card: critical } = cardFor(/file the overdue gst/i);
    expect(classesOf(critical)).toContain("bg-alert/10");
    expect(classesOf(critical)).toContain("border-alert");

    // no literal palette / arbitrary colour classes on the touched rows
    const literalColour =
      /(?:bg|text|border)-(?:slate|gray|zinc|neutral|stone|amber|red|blue|green|yellow|orange|emerald|rose|indigo|violet|purple|pink|teal|cyan|sky|lime|fuchsia)-\d{2,3}(?:\/\d+)?$/;
    for (const el of [high, critical, high.lastElementChild!, critical.lastElementChild!]) {
      for (const c of classesOf(el)) {
        expect(c, `${c} is a literal colour utility`).not.toMatch(literalColour);
        expect(c, `${c} is an arbitrary colour value`).not.toMatch(/\[#[0-9a-f]{3,8}\]/i);
      }
    }
    // the copy still renders
    expect(
      screen.getByText(/penalties accrue from the due date/i)
    ).toBeInTheDocument();
  });
});
