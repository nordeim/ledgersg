/**
 * P205 — the supply-class read surface (the P204 form's web twin).
 *
 * The operator flags a document REMOTE_SERVICE/LVG at creation (the
 * P204 select) but the detail page rendered NO surface for the flag —
 * the classification that feeds the OVR B2C slice was invisible after
 * creation. The badge row's neighbour: the non-STANDARD classes render
 * their display word (the P204 form's own labels); STANDARD renders
 * nothing (the ordinary supply is the default — zero clutter).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { InvoiceDetailClient } from "../invoice-detail-client";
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

const mockDetail = (overrides: Record<string, unknown> = {}) => ({
  id: "doc-1",
  document_type: "SALES_INVOICE",
  document_number: "INV-000042",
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
      id: "11111111-1111-1111-1111-111111111111",
      line_number: 1,
      description: "Streaming subscription",
      account_id: "acc-1",
      account_code: "4100",
      account_name: "Consulting Revenue",
      quantity: "1.0000",
      unit_price: "1000.0000",
      discount_pct: "0.0000",
      discount_amount: "0.0000",
      line_amount: "1000.0000",
      tax_code_id: "tax-1",
      tax_code_code: "SR",
      tax_rate: "9.0000",
      gst_amount: "90.0000",
      total_amount: "1090.0000",
      is_bcrs_deposit: false,
    },
  ],
  total_excl: "1000.0000",
  gst_total: "90.0000",
  total_incl: "1090.0000",
  currency: "SGD",
  amount_paid: "0.0000",
  amount_due: "1090.0000",
  journal_entry_id: "je-1",
  peppol_status: "NOT_SENT",
  approved_at: "2026-11-02T10:00:00Z",
  voided_at: null,
  status_history: [],
  created_at: "2026-11-01T09:00:00Z",
  updated_at: "2026-11-02T10:00:00Z",
  ...overrides,
});

function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <InvoiceDetailClient id="doc-1" />
    </QueryClientProvider>
  );
}

describe("P205 — the supply-class badge on the document detail", () => {
  beforeEach(() => {
    vi.clearAllMocks();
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
    vi.mocked(invoiceHooks.useInvoiceNowStatus).mockReturnValue({
      data: undefined,
      isLoading: false,
      isError: false,
      error: null,
    } as unknown as ReturnType<typeof invoiceHooks.useInvoiceNowStatus>);
  });

  it("renders the remote-service badge for a REMOTE_SERVICE document", async () => {
    vi.mocked(invoiceHooks.useInvoice).mockReturnValue({
      data: mockDetail({ supply_class: "REMOTE_SERVICE" }),
      isLoading: false,
      isError: false,
      error: null,
    } as unknown as ReturnType<typeof invoiceHooks.useInvoice>);

    renderPage();

    expect(
      await screen.findByText("Remote service (OVR B2C)")
    ).toBeInTheDocument();
  });

  it("renders the low-value-goods badge for an LVG document", async () => {
    vi.mocked(invoiceHooks.useInvoice).mockReturnValue({
      data: mockDetail({ supply_class: "LVG" }),
      isLoading: false,
      isError: false,
      error: null,
    } as unknown as ReturnType<typeof invoiceHooks.useInvoice>);

    renderPage();

    expect(
      await screen.findByText("Low-value goods (OVR B2C)")
    ).toBeInTheDocument();
  });

  it("stays quiet for the ordinary supply (STANDARD renders no badge)", async () => {
    vi.mocked(invoiceHooks.useInvoice).mockReturnValue({
      data: mockDetail({ supply_class: "STANDARD" }),
      isLoading: false,
      isError: false,
      error: null,
    } as unknown as ReturnType<typeof invoiceHooks.useInvoice>);

    renderPage();

    expect(await screen.findAllByText("INV-000042")).toBeTruthy();
    expect(
      screen.queryByText(/remote service \(ovr b2c\)/i)
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText(/low-value goods \(ovr b2c\)/i)
    ).not.toBeInTheDocument();
  });
});
