/**
 * P43 — the route-is-not-the-type truth.
 *
 * RED suite (against the base tree): the live-probed finding
 * (FE-P43-M1) — the document detail's quote branch derives from the
 * ROUTE `variant` prop (line 103, the P8-era derivation) instead of the
 * response's own `document_type` (the P40 pattern its isCreditNote
 * sibling at line 224 already follows). The backend detail endpoint is
 * type-agnostic, so the URL is free to disagree with the document — and
 * every downstream branch (the framing, the "Quote To"/"Bill To"
 * costume, the P42 Send gate, the P38 InvoiceNow gate, the P41
 * Record-Payment gate, the Convert workflow, the converted badge)
 * inherits the route's claim instead of the document's.
 *
 * Live-probed at THREE layers this session (before any fix):
 * (i) the APPROVED quote QT-00007 under /invoices/{id} rendered INVOICE
 *     framing + "Bill To" + the Send button ENABLED (click → the failure
 *     toast verbatim: "Failed to send / Cannot email document. Document
 *     type is 'SALES_QUOTE'. Only SALES_INVOICE and SALES_CREDIT_NOTE
 *     documents can be emailed.") + Send via InvoiceNow visible + the
 *     Record Payment deep-link carrying the QUOTE id
 *     (/banking/?receive=1&contact=…&document={QUOTE_ID}&amount=10.9000)
 *     + Convert absent + the converted badge absent — every P42/P41/P38
 *     gate re-opened at once through the route dimension;
 * (ii) the DRAFT invoice INV-00041 under /quotes/{id} rendered
 *     QUOTATION framing + a Convert button whose click produced the
 *     failure toast verbatim ("Conversion failed / Only quotes can be
 *     converted to invoices.") — the guaranteed-400 mirror;
 * (iii) the executed money-state chain (the P41-H1 class live through
 *     the URL surface): the wrong-route Record Payment deep-link
 *     prefilled the quote as the receive-payment form's invisible
 *     allocation; the submit returned "Payment received" and the quote
 *     flipped to PAID (amount_paid 10.9000) while its converted invoice
 *     INV-00041 stayed DRAFT (0.0000) — repaired immediately via the
 *     correction engine (payment voided; the cascade deleted the
 *     allocation; the quote restored to APPROVED — verified).
 *
 * Reachability (verified): URL-paste only — every in-app producer of a
 * document detail link carries a type-correct id (the lists, the
 * new-doc pushes, the original/converted badges, the convert hook).
 *
 * Controls (PASS on the base tree, must stay green): the right-route
 * pages are byte-identical (variant matching document_type), the
 * pre-load states keep the route nouns (the P41 costumes), the P40
 * credit-note contracts, and the P42 Send gates.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { InvoiceDetailClient } from "@/app/(dashboard)/invoices/[id]/invoice-detail-client";
import * as invoiceHooks from "@/hooks/use-invoices";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

let authState: { currentOrg: { id: string; name: string } | null; isLoading: boolean } = {
  currentOrg: { id: "org-123", name: "Test Org" },
  isLoading: false,
};
vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => authState,
}));

vi.mock("@/hooks/use-invoices");

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

vi.mock("@/lib/api-client", () => ({
  api: {
    post: vi.fn(),
  },
  endpoints: {
    invoices: (orgId: string) => ({
      send: (id: string) => `/api/v1/${orgId}/invoicing/documents/${id}/send/`,
    }),
  },
}));

const mockMutation = () => ({
  mutate: vi.fn(),
  mutateAsync: vi.fn(),
  isPending: false,
  isError: false,
  error: null,
});

/** The base detail shape — the fields the toolbar gates + framing read. */
function detailWith(overrides: Record<string, unknown>) {
  return {
    id: "doc-1",
    document_type: "SALES_INVOICE",
    document_number: "INV-000043",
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
    lines: [],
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
    ...overrides,
  };
}

function renderDetail(variant: "invoice" | "quote") {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <InvoiceDetailClient id="doc-1" variant={variant} />
    </QueryClientProvider>
  );
}

function mockDetailHooks(detail: Record<string, unknown> | null, isLoading = false) {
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

/** The email Send button (full accessible name "Send" — the role
 * matcher's whole-string name matching excludes the InvoiceNow sibling). */
const sendButton = () => screen.getByRole("button", { name: "Send" });

/** The frame heading (the h3 carrying QUOTATION / INVOICE / CREDIT NOTE). */
const frameHeading = () => screen.getByRole("heading", { level: 3 });

describe("P43/FE-P43-M1 — the quote branch derives from the response, not the route", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authState = { currentOrg: { id: "org-123", name: "Test Org" }, isLoading: false };
  });

  // ---- RED gates: the quote document under the /invoices/ route ------

  it("renders the QUOTATION frame heading for a quote opened under the invoices route (the document's own truth)", () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_QUOTE", document_number: "QT-000043" })
    );
    renderDetail("invoice");
    // RED on the base tree: the frame heading rendered INVOICE (the
    // live probe on QT-00007 under /invoices/{id}).
    expect(frameHeading()).toHaveTextContent("QUOTATION");
  });

  it("renders the Send button DISABLED for an APPROVED quote under the invoices route (the P42 gate keyed on the document)", () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_QUOTE", document_number: "QT-000043" })
    );
    renderDetail("invoice");
    // RED on the base tree: enabled — the live probe's failure toast
    // ("Cannot email document. Document type is 'SALES_QUOTE'…").
    expect(sendButton()).toBeDisabled();
  });

  it("renders NO Send-via-InvoiceNow button for a quote under the invoices route (the P38 gate)", () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_QUOTE", document_number: "QT-000043" })
    );
    renderDetail("invoice");
    // RED on the base tree: the button rendered (a guaranteed 400 — the
    // P38 contract refuses every SALES_QUOTE).
    expect(
      screen.queryByRole("button", { name: /send via invoicenow/i })
    ).not.toBeInTheDocument();
  });

  it("renders NO Record Payment link for a SENT quote under the invoices route (the P41 gate)", () => {
    mockDetailHooks(
      detailWith({
        document_type: "SALES_QUOTE",
        document_number: "QT-000043",
        status: "SENT",
      })
    );
    renderDetail("invoice");
    // RED on the base tree: the link rendered with the QUOTE id riding
    // the deep-link prefill (the live money-state chain's producer).
    expect(screen.queryByRole("link", { name: /record payment/i })).not.toBeInTheDocument();
  });

  it("renders the Convert-to-Invoice button for a DRAFT quote under the invoices route (the quote's own workflow)", () => {
    mockDetailHooks(
      detailWith({
        document_type: "SALES_QUOTE",
        document_number: "QT-000043",
        status: "DRAFT",
      })
    );
    renderDetail("invoice");
    // RED on the base tree: the button never rendered (isQuote was
    // false — the wrong route hid the quote's own workflow).
    expect(
      screen.getByRole("button", { name: /convert to invoice/i })
    ).toBeInTheDocument();
  });

  it("renders the converted-invoice badge for a converted quote under the invoices route (the P41 badge keyed on the document)", () => {
    mockDetailHooks(
      detailWith({
        document_type: "SALES_QUOTE",
        document_number: "QT-000043",
        related_document: {
          id: "inv-41",
          document_number: "INV-000041",
          issue_date: "2026-11-29",
        },
      })
    );
    renderDetail("invoice");
    // RED on the base tree: the badge never rendered (the live probe —
    // QT-00007 has its converted INV-00041; the route hid it).
    expect(
      screen.getByRole("link", { name: /converted invoice INV-000041/i })
    ).toBeInTheDocument();
  });

  it('renders "Quote To" for a quote under the invoices route (the P42 costume keyed on the document)', () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_QUOTE", document_number: "QT-000043" })
    );
    renderDetail("invoice");
    // RED on the base tree: "Bill To" (the live probe).
    expect(screen.getByText("Quote To")).toBeInTheDocument();
    expect(screen.queryByText("Bill To")).not.toBeInTheDocument();
  });

  // ---- RED gates: the invoice document under the /quotes/ route -------

  it("renders NO Convert-to-Invoice button for a DRAFT invoice under the quotes route (the guaranteed-400 mirror)", () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_INVOICE", status: "DRAFT" })
    );
    renderDetail("quote");
    // RED on the base tree: the button rendered — the live probe on
    // INV-00041 (click → "Conversion failed / Only quotes can be
    // converted to invoices.").
    expect(
      screen.queryByRole("button", { name: /convert to invoice/i })
    ).not.toBeInTheDocument();
  });

  it("renders the INVOICE frame heading + the enabled Send button for an APPROVED invoice under the quotes route", () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_INVOICE", status: "APPROVED" })
    );
    renderDetail("quote");
    // RED on the base tree: QUOTATION framing + the disabled Send (the
    // route's claim overriding the document's own emailable status).
    expect(frameHeading()).toHaveTextContent("INVOICE");
    expect(sendButton()).toBeEnabled();
  });

  // ---- controls: the right-route pages stay byte-identical -----------

  it("KEEPS the INVOICE frame + 'Bill To' + the enabled Send on an invoice at the invoices route (the P42 controls)", () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_INVOICE", status: "APPROVED" })
    );
    renderDetail("invoice");
    expect(frameHeading()).toHaveTextContent("INVOICE");
    expect(screen.getByText("Bill To")).toBeInTheDocument();
    expect(sendButton()).toBeEnabled();
  });

  it("KEEPS the QUOTATION frame + the disabled Send + no InvoiceNow/Record Payment on a quote at the quotes route (the P41/P42 controls)", () => {
    mockDetailHooks(
      detailWith({
        document_type: "SALES_QUOTE",
        document_number: "QT-000043",
        related_document: {
          id: "inv-41",
          document_number: "INV-000041",
          issue_date: "2026-11-29",
        },
      })
    );
    renderDetail("quote");
    expect(frameHeading()).toHaveTextContent("QUOTATION");
    expect(sendButton()).toBeDisabled();
    expect(
      screen.queryByRole("button", { name: /send via invoicenow/i })
    ).not.toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /record payment/i })).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /convert to invoice/i })
    ).not.toBeInTheDocument(); // APPROVED quote — the DRAFT/SENT-only gate
  });

  it("KEEPS the P40 credit-note contracts at the invoices route (the credit-note branch is response-derived already)", () => {
    mockDetailHooks(
      detailWith({
        document_type: "SALES_CREDIT_NOTE",
        document_number: "CN-000001",
        related_document: {
          id: "inv-1",
          document_number: "INV-000001",
          issue_date: "2026-11-01",
        },
      })
    );
    renderDetail("invoice");
    expect(frameHeading()).toHaveTextContent("CREDIT NOTE");
    expect(screen.getByText("Amount Applied")).toBeInTheDocument();
    expect(screen.getByText("Amount Unapplied")).toBeInTheDocument();
    expect(sendButton()).toBeEnabled();
  });

  // ---- controls: the pre-load states keep the route nouns -------------

  it("KEEPS the route's loading noun before the document arrives (the P41 costume — no document to derive from)", () => {
    mockDetailHooks(null, true);
    const { container } = renderDetail("quote");
    expect(container.textContent).toContain("Loading quote…");
  });

  it("KEEPS the route's guard noun when no organisation is selected (the P41 costume)", () => {
    authState = { currentOrg: null, isLoading: false };
    const { container } = renderDetail("quote");
    expect(container.textContent).toContain("Select an organisation to view its quotes.");
  });
});
