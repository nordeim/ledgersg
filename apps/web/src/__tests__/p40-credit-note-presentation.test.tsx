/**
 * P40 — the credit-note web presentation truth.
 *
 * RED suite (against the base tree): the three live-probed findings —
 * (FE-P40-H1) the payment-state block on a credit note renders
 * "Amount Paid / Amount Due" with the due value in text-alert RED,
 * presenting the credit as a customer debt (the P6/F-11 surface was
 * never type-aware; the live probe on the demo CN-00001 rendered
 * "Amount Due 272.50" in red while the value is the UNAPPLIED CREDIT
 * that nets against the original invoice);
 * (BE/FE-P40-H2) the original-invoice reference is invisible on the
 * web detail page (the detail serializer omits related_document — the
 * reference the customer-facing PDF has carried since P37);
 * (FE-P40-H3) NO UI navigation path reaches a credit note at all (the
 * invoices list hardcodes type=SALES_INVOICE — the detail page is a
 * phantom surface reachable only by pasting its URL) and
 * (FE-P40-L1) the void dialog hardcodes "Void invoice {number}" on
 * every variant (the live probe on CN-00001 read "Void invoice
 * CN-00001?" — the P39 raw-type-in-a-costume class, on the web).
 *
 * Controls (PASS on the base tree, must stay green): the invoice-path
 * payment state (labels + the red due styling — the P6/F-11 pin), no
 * "Original" badge without a related document, the invoice void-dialog
 * copy, and the default list query's type=SALES_INVOICE (the P9/C-2
 * pin).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { act, fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { InvoiceDetailClient } from "@/app/(dashboard)/invoices/[id]/invoice-detail-client";
import { InvoicesClient } from "@/app/(dashboard)/invoices/invoices-client";
import * as invoiceHooks from "@/hooks/use-invoices";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: { id: "org-123", name: "Test Org" },
    isLoading: false,
  }),
}));

vi.mock("@/hooks/use-invoices");

const mockMutation = () => ({
  mutate: vi.fn(),
  mutateAsync: vi.fn(),
  isPending: false,
  isError: false,
  error: null,
});

const baseDetail = {
  id: "cn-1",
  document_type: "SALES_CREDIT_NOTE",
  document_number: "CN-000042",
  contact: {
    id: "contact-1",
    name: "Marina Consulting Group Pte Ltd",
    contact_type: "CUSTOMER",
    email: "accounts@marina.example",
    phone: "+65 6123 4567",
    city: "Singapore",
    country: "SG",
  },
  issue_date: "2026-11-01",
  due_date: "2026-12-01",
  reference: "PO-2026-001",
  notes: "",
  status: "APPROVED",
  lines: [
    {
      id: "line-1",
      line_number: 1,
      description: "Partial return",
      account_id: "acc-1",
      account_code: "4100",
      account_name: "Service Revenue",
      quantity: "1.0000",
      unit_price: "250.0000",
      discount_pct: "0.0000",
      discount_amount: "0.0000",
      line_amount: "250.0000",
      tax_code_id: "tax-1",
      tax_code_code: "SR",
      tax_rate: "9.0000",
      gst_amount: "22.5000",
      total_amount: "272.5000",
      is_bcrs_deposit: false,
    },
  ],
  total_excl: "250.0000",
  gst_total: "22.5000",
  total_incl: "272.5000",
  currency: "SGD",
  amount_paid: "0.0000",
  amount_due: "272.5000",
  journal_entry_id: "je-1",
  peppol_status: "NOT_SENT",
  approved_at: "2026-11-02T10:00:00Z",
  voided_at: null,
  status_history: [],
  created_at: "2026-11-01T09:00:00Z",
  updated_at: "2026-11-02T10:00:00Z",
};

function renderDetail(id = "cn-1", variant: "invoice" | "quote" = "invoice") {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <InvoiceDetailClient id={id} variant={variant} />
    </QueryClientProvider>
  );
}

function renderList() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <InvoicesClient />
    </QueryClientProvider>
  );
}

function mockDetailHooks(detail: Record<string, unknown> | null) {
  vi.mocked(invoiceHooks.useInvoice).mockReturnValue({
    data: detail,
    isLoading: !detail,
    isError: false,
    error: null,
  } as unknown as ReturnType<typeof invoiceHooks.useInvoice>);
  vi.mocked(invoiceHooks.useApproveInvoice).mockReturnValue(
    mockMutation() as unknown as ReturnType<typeof invoiceHooks.useApproveInvoice>
  );
  vi.mocked(invoiceHooks.useVoidInvoice).mockReturnValue(
    mockMutation() as unknown as ReturnType<typeof invoiceHooks.useVoidInvoice>
  );
  vi.mocked(invoiceHooks.useSendInvoice).mockReturnValue(
    mockMutation() as unknown as ReturnType<typeof invoiceHooks.useSendInvoice>
  );
  vi.mocked(invoiceHooks.useInvoicePDF).mockReturnValue(
    mockMutation() as unknown as ReturnType<typeof invoiceHooks.useInvoicePDF>
  );
  vi.mocked(invoiceHooks.useSendInvoiceNow).mockReturnValue(
    mockMutation() as unknown as ReturnType<typeof invoiceHooks.useSendInvoiceNow>
  );
  vi.mocked(invoiceHooks.useConvertQuote).mockReturnValue(
    mockMutation() as unknown as ReturnType<typeof invoiceHooks.useConvertQuote>
  );
  vi.mocked(invoiceHooks.useInvoiceNowStatus).mockReturnValue({
    data: undefined,
    isLoading: false,
    isError: false,
    error: null,
  } as unknown as ReturnType<typeof invoiceHooks.useInvoiceNowStatus>);
}

describe("P40/FE-P40-H1 — the credit-note payment-state semantics", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockDetailHooks({ ...baseDetail });
  });

  it("renders the credit-note payment state as Applied/Unapplied, never Amount Due", async () => {
    renderDetail();

    expect((await screen.findAllByText("CN-000042")).length).toBeGreaterThan(0);
    expect(screen.getByText("Amount Applied")).toBeInTheDocument();
    expect(screen.getByText("Amount Unapplied")).toBeInTheDocument();
    // a credit note is not a customer debt — the invoice labels must not render
    expect(screen.queryByText("Amount Due")).not.toBeInTheDocument();
    expect(screen.queryByText("Amount Paid")).not.toBeInTheDocument();
  });

  it("renders the unapplied credit WITHOUT the alert styling (a credit is not owed money)", async () => {
    renderDetail();

    await screen.findAllByText("CN-000042");
    const unappliedRow = screen.getByText("Amount Unapplied").closest("div");
    expect(unappliedRow).not.toBeNull();
    const value = unappliedRow!.querySelector("span:last-child")!;
    expect(value.textContent).toBe("272.50");
    expect(value.className).not.toContain("text-alert");
  });
});

describe("P40/FE-P40-H2 — the original-invoice reference block", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders a linked Original badge for a credit note with related_document", async () => {
    mockDetailHooks({
      ...baseDetail,
      related_document: {
        id: "inv-1",
        document_number: "INV-000041",
        issue_date: "2026-10-28",
      },
    });
    renderDetail();

    await screen.findAllByText("CN-000042");
    const originalLink = screen.getByRole("link", {
      name: /original invoice INV-000041/i,
    });
    expect(originalLink).toBeInTheDocument();
    expect(originalLink).toHaveAttribute("href", "/invoices/inv-1");
    expect(screen.getByText(/INV-000041/)).toBeInTheDocument();
  });

  it("renders no Original badge when the credit note carries no reference (control)", async () => {
    mockDetailHooks({ ...baseDetail });
    renderDetail();

    await screen.findAllByText("CN-000042");
    expect(
      screen.queryByRole("link", { name: /original invoice/i })
    ).not.toBeInTheDocument();
  });
});

describe("P40/FE-P40-L1 — the void dialog's type-true noun", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("titles the credit-note void dialog truthfully (RED: 'Void invoice CN-…?' today)", async () => {
    mockDetailHooks({ ...baseDetail });
    renderDetail();

    await screen.findAllByText("CN-000042");
    await userEvent.click(screen.getByRole("button", { name: /^void$/i }));

    expect(
      await screen.findByText("Void credit note CN-000042?")
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /void credit note/i })
    ).toBeInTheDocument();
  });

  it("titles the quote void dialog truthfully (RED: 'Void invoice QT-…?' today)", async () => {
    mockDetailHooks({
      ...baseDetail,
      document_type: "SALES_QUOTE",
      document_number: "QT-000042",
    });
    renderDetail("cn-1", "quote");

    await screen.findAllByText("QT-000042");
    await userEvent.click(screen.getByRole("button", { name: /^void$/i }));

    expect(
      await screen.findByText("Void quote QT-000042?")
    ).toBeInTheDocument();
  });

  it("keeps the invoice void dialog copy unchanged (control)", async () => {
    mockDetailHooks({
      ...baseDetail,
      document_type: "SALES_INVOICE",
      document_number: "INV-000042",
    });
    renderDetail();

    await screen.findAllByText("INV-000042");
    await userEvent.click(screen.getByRole("button", { name: /^void$/i }));

    expect(
      await screen.findByText("Void invoice INV-000042?")
    ).toBeInTheDocument();
  });
});

describe("P40/FE-P40-H1 (control) — the invoice payment state stays byte-identical", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockDetailHooks({
      ...baseDetail,
      document_type: "SALES_INVOICE",
      document_number: "INV-000042",
      amount_paid: "400.0000",
      amount_due: "1889.0000",
    });
  });

  it("keeps Amount Paid / Amount Due with the red due styling (the P6/F-11 pin)", async () => {
    renderDetail();

    await screen.findAllByText("INV-000042");
    expect(screen.getByText("Amount Paid")).toBeInTheDocument();
    expect(screen.getByText("Amount Due")).toBeInTheDocument();
    const dueRow = screen.getByText("Amount Due").closest("div");
    const value = dueRow!.querySelector("span:last-child")!;
    expect(value.className).toContain("text-alert");
    expect(
      screen.queryByText("Amount Applied")
    ).not.toBeInTheDocument();
  });
});

describe("P40/FE-P40-H3 — the credit-note entry path (the type filter)", () => {
  const listRows = {
    data: {
      results: [
        {
          id: "cn-1",
          document_type: "SALES_CREDIT_NOTE",
          document_number: "CN-000042",
          contact_id: "contact-1",
          contact_name: "ABC Pte Ltd",
          issue_date: "2026-01-15",
          due_date: "2026-02-14",
          status: "APPROVED",
          status_display: "Approved",
          total_incl: "272.5000",
          currency: "SGD",
          amount_paid: "0.0000",
          amount_due: "272.5000",
          related_document_id: "inv-1",
        },
      ],
      count: 1,
    },
    isLoading: false,
    isError: false,
    error: null,
  };

  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(invoiceHooks.useInvoices).mockReturnValue(
      listRows as unknown as ReturnType<typeof invoiceHooks.useInvoices>
    );
  });

  it("renders the type filter with the Invoices default (RED: no filter today)", async () => {
    renderList();

    const filter = await screen.findByLabelText(/filter by document type/i);
    expect(filter).toBeInTheDocument();
    expect((filter as HTMLSelectElement).value).toBe("SALES_INVOICE");
    expect(
      screen.getByRole("option", { name: /invoices/i })
    ).toBeInTheDocument();
    expect(
      screen.getByRole("option", { name: /credit notes/i })
    ).toBeInTheDocument();
  });

  it("keeps the default list query at type=SALES_INVOICE (the P9/C-2 pin, control)", async () => {
    renderList();

    await screen.findAllByText("CN-000042");
    expect(invoiceHooks.useInvoices).toHaveBeenCalledWith(
      expect.anything(),
      expect.objectContaining({ type: "SALES_INVOICE" }),
      undefined,
      expect.objectContaining({ limit: 20, offset: 0 })
    );
  });

  it("re-queries with type=SALES_CREDIT_NOTE and resets the offset when Credit notes is selected (RED)", async () => {
    renderList();

    // move to page 2 first — the filter change must restart the paging
    await screen.findAllByText("CN-000042");
    const next = screen.queryByRole("button", { name: /next page/i });
    if (next && !next.hasAttribute("disabled")) {
      await act(async () => {
        fireEvent.click(next);
      });
    }

    const filter = screen.getByLabelText(/filter by document type/i);
    await act(async () => {
      fireEvent.change(filter, { target: { value: "SALES_CREDIT_NOTE" } });
    });

    expect(invoiceHooks.useInvoices).toHaveBeenCalledWith(
      expect.anything(),
      expect.objectContaining({ type: "SALES_CREDIT_NOTE" }),
      undefined,
      expect.objectContaining({ limit: 20, offset: 0 })
    );
  });

  it("heads the credit-notes view truthfully (RED: the heading is hardcoded 'Invoices')", async () => {
    renderList();

    const filter = await screen.findByLabelText(/filter by document type/i);
    await act(async () => {
      fireEvent.change(filter, { target: { value: "SALES_CREDIT_NOTE" } });
    });

    expect(
      await screen.findByRole("heading", { name: /^credit notes$/i })
    ).toBeInTheDocument();
    expect(screen.getByText(/manage credit notes/i)).toBeInTheDocument();
  });
});
