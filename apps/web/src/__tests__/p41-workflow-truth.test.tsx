/**
 * P41 — the workflow-affordance truth.
 *
 * RED suite (against the base tree): the three live-probed findings —
 * (FE-P41-H1) the Record Payment CTA renders on credit notes, deep-linking
 * into the receive-payment form whose allocation list shows only invoices
 * (type=SALES_INVOICE) while the hidden prefilled allocation entry rides
 * the submit verbatim — the live probe on the demo CN-00001 reproduced the
 * full chain (the CTA href /banking/?receive=1&…&document={CN}&amount=…,
 * the invisible allocation, the executed 201: CN-00001 APPROVED→PAID while
 * INV-00001 stayed un-netted — an invoice affordance wearing a credit-note
 * costume, the P38 InvoiceNow-button class);
 * (FE-P41-M2) the quote detail page renders no converted-invoice reference
 * (the P40 register's own deferred candidate — the serializer has carried
 * related_document for quotes since P40; the quotes LIST shows the
 * CONVERTED badge; the DETAIL page showed nothing. Confirmed live on
 * QT-00001 → INV-00031: zero occurrences, zero document links);
 * (FE-P41-L1) the invoice-noun costumes on the quote variant — the loading
 * state read "Loading invoice…" and the no-org guard "…its invoices."
 * (the voidNoun costume class, two lines over from the P40 fix).
 *
 * Controls (PASS on the base tree, must stay green): the invoice-path
 * Record Payment affordance + its prefill (the P9/B-3b pin), its absence on
 * non-outstanding statuses, no converted badge without a reference / on the
 * invoice variant, the credit-note Original badge + Applied/Unapplied
 * vocabulary (the P40 pins), and the invoice loading copy.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { InvoiceDetailClient } from "@/app/(dashboard)/invoices/[id]/invoice-detail-client";
import * as invoiceHooks from "@/hooks/use-invoices";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

// The no-org guard control needs a per-test auth shape — the mock reads a
// mutable state the test sets before rendering (the P41/L1 RED gate).
let authState: { currentOrg: { id: string; name: string } | null; isLoading: boolean } = {
  currentOrg: { id: "org-123", name: "Test Org" },
  isLoading: false,
};
vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => authState,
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
  id: "doc-1",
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

function renderDetail(id = "doc-1", variant: "invoice" | "quote" = "invoice") {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <InvoiceDetailClient id={id} variant={variant} />
    </QueryClientProvider>
  );
}

function mockDetailHooks(
  detail: Record<string, unknown> | null,
  isLoading = false
) {
  vi.mocked(invoiceHooks.useInvoice).mockReturnValue({
    data: detail,
    isLoading,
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

describe("P41/FE-P41-H1 — the Record Payment gate on credit notes", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authState = { currentOrg: { id: "org-123", name: "Test Org" }, isLoading: false };
  });

  it("renders NO Record Payment affordance on a credit note (an invoice-only workflow)", async () => {
    // APPROVED — the status that renders the CTA on invoices. A credit
    // note is not settleable through receive-payment: the form's
    // allocation list queries type=SALES_INVOICE only, so the prefilled
    // CN allocation entry would ride the submit INVISIBLE (the
    // money-direction hazard, reproduced live on CN-00001).
    mockDetailHooks({ ...baseDetail, status: "APPROVED" });
    renderDetail();

    expect((await screen.findAllByText("CN-000042")).length).toBeGreaterThan(0);
    expect(
      screen.queryByRole("link", { name: /record payment/i })
    ).not.toBeInTheDocument();
  });

  it.each(["SENT", "APPROVED", "OVERDUE", "PARTIALLY_PAID"])(
    "KEEPS the Record Payment link on the invoice path, prefilled (P9/B-3b pin — status %s)",
    async (status) => {
      mockDetailHooks({
        ...baseDetail,
        document_type: "SALES_INVOICE",
        document_number: "INV-000042",
        status,
      });
      renderDetail();

      expect((await screen.findAllByText("INV-000042")).length).toBeGreaterThan(0);
      const link = screen
        .getByRole("link", { name: /record payment/i })
        .closest("a");
      expect(link).toHaveAttribute(
        "href",
        expect.stringMatching(/^\/banking\?receive=1&contact=/)
      );
      expect(link).toHaveAttribute(
        "href",
        expect.stringContaining("&document=doc-1&amount=")
      );
    }
  );

  it.each(["PAID", "VOID", "DRAFT"])(
    "keeps NO Record Payment on non-outstanding invoices (status %s)",
    async (status) => {
      mockDetailHooks({
        ...baseDetail,
        document_type: "SALES_INVOICE",
        document_number: "INV-000042",
        status,
      });
      renderDetail();

      await screen.findAllByText("INV-000042");
      expect(
        screen.queryByRole("link", { name: /record payment/i })
      ).not.toBeInTheDocument();
    }
  );
});

describe("P41/FE-P41-M2 — the converted-invoice reference on the quote detail", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authState = { currentOrg: { id: "org-123", name: "Test Org" }, isLoading: false };
  });

  it("renders the linked converted-invoice badge on a converted quote", async () => {
    mockDetailHooks({
      ...baseDetail,
      document_type: "SALES_QUOTE",
      document_number: "QT-000042",
      status: "APPROVED",
      related_document: {
        id: "inv-31",
        document_number: "INV-000031",
        issue_date: "2026-11-29",
      },
    });
    renderDetail("doc-1", "quote");

    expect((await screen.findAllByText("QT-000042")).length).toBeGreaterThan(0);
    const badge = screen.getByRole("link", {
      name: /converted invoice INV-000031/i,
    });
    expect(badge).toHaveAttribute("href", "/invoices/inv-31");
    expect(screen.getByText("Invoice INV-000031")).toBeInTheDocument();
  });

  it("renders no converted badge on an unconverted quote (no related_document)", async () => {
    mockDetailHooks({
      ...baseDetail,
      document_type: "SALES_QUOTE",
      document_number: "QT-000042",
      status: "DRAFT",
      related_document: null,
    });
    renderDetail("doc-1", "quote");

    expect((await screen.findAllByText("QT-000042")).length).toBeGreaterThan(0);
    expect(screen.queryByRole("link", { name: /converted invoice/i })).not.toBeInTheDocument();
  });

  it("renders no converted badge on the invoice variant (the Original badge is the credit-note branch)", async () => {
    mockDetailHooks({
      ...baseDetail,
      document_type: "SALES_INVOICE",
      document_number: "INV-000042",
      // an invoice carrying a reference (a defensive shape) still renders
      // no converted badge — the quote-true semantic belongs to quotes
      related_document: {
        id: "inv-31",
        document_number: "INV-000031",
        issue_date: "2026-11-29",
      },
    });
    renderDetail();

    expect((await screen.findAllByText("INV-000042")).length).toBeGreaterThan(0);
    expect(screen.queryByRole("link", { name: /converted invoice/i })).not.toBeInTheDocument();
  });

  it("KEEPS the credit-note Original badge + the Applied/Unapplied vocabulary (the P40 pins)", async () => {
    mockDetailHooks({
      ...baseDetail,
      related_document: {
        id: "inv-1",
        document_number: "INV-000001",
        issue_date: "2026-11-01",
      },
    });
    renderDetail();

    expect((await screen.findAllByText("CN-000042")).length).toBeGreaterThan(0);
    const original = screen.getByRole("link", {
      name: /original invoice INV-000001/i,
    });
    expect(original).toHaveAttribute("href", "/invoices/inv-1");
    expect(screen.getByText("Amount Applied")).toBeInTheDocument();
    expect(screen.getByText("Amount Unapplied")).toBeInTheDocument();
  });
});

describe("P41/FE-P41-L1 — the quote variant's loading + no-org nouns", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authState = { currentOrg: { id: "org-123", name: "Test Org" }, isLoading: false };
  });

  it("reads 'Loading quote…' on the quote variant (never 'Loading invoice…')", () => {
    mockDetailHooks(null, true);
    renderDetail("doc-1", "quote");

    expect(screen.getByText("Loading quote…")).toBeInTheDocument();
    expect(screen.queryByText("Loading invoice…")).not.toBeInTheDocument();
  });

  it("KEEPS 'Loading invoice…' on the invoice variant", () => {
    mockDetailHooks(null, true);
    renderDetail();

    expect(screen.getByText("Loading invoice…")).toBeInTheDocument();
  });

  it("reads '…its quotes.' on the quote variant's no-org guard", () => {
    authState = { currentOrg: null, isLoading: false };
    mockDetailHooks({ ...baseDetail });
    renderDetail("doc-1", "quote");

    expect(
      screen.getByText("Select an organisation to view its quotes.")
    ).toBeInTheDocument();
  });

  it("KEEPS '…its invoices.' on the invoice variant's no-org guard", () => {
    authState = { currentOrg: null, isLoading: false };
    mockDetailHooks({ ...baseDetail });
    renderDetail();

    expect(
      screen.getByText("Select an organisation to view its invoices.")
    ).toBeInTheDocument();
  });
});
