/**
 * P42 — the send-affordance truth.
 *
 * RED suite (against the base tree): the three live-probed findings —
 * (FE-P42-H1) the plain Send (email) button renders ENABLED on quotes
 * while the P39 backend gate refuses every SALES_QUOTE with a 400
 * ("Only SALES_INVOICE and SALES_CREDIT_NOTE documents can be emailed.")
 * — reproduced live at BOTH layers on the APPROVED quote QT-00004 (the
 * exact status every CONVERTED quote carries, since
 * convert_quote_to_invoice sets quote.status = "APPROVED"): the
 * Playwright probe found visible:true/disabled:false, the agent-browser
 * click reproduced the failure toast verbatim, and the executed API probe
 * returned the 400. The same gate forgets the STATUS dimension: the
 * backend accepts only APPROVED/PARTIALLY_PAID/PAID ("Only APPROVED (or
 * settled) documents can be emailed."), but the button enables for ANY
 * non-DRAFT/non-VOID status — the P8/G-8 class fixed for the InvoiceNow
 * sibling 33 sprints ago, never swept onto the email button. The P39
 * plan's inline quote of canSend claimed a "!isQuote" that never existed
 * (verified across every commit since P7) — the register carried the
 * false belief "canSend excludes quotes" for three sprints;
 * (FE-P42-L1) the success toast's invoice costume — the backend response
 * has carried the type-true copy since P39 (message: "Credit note …
 * email has been queued for sending."), but the hook's onSuccess ignores
 * the response and toasts the hardcoded "Invoice sent / The invoice has
 * been sent via email." (the P39 "static toast copy stays" decision,
 * superseded by the P40/P41 noun-costume standing pattern — and the old
 * copy also promised "has been sent" for an async Celery action);
 * (FE-P42-L2) "Bill To" on the quote variant while the customer-facing
 * PDF renders "Quote To" (quote_pdf.html:113 — the presentation gold
 * standard).
 *
 * Controls (PASS on the base tree, must stay green): the emailable
 * invoice statuses keep the enabled Send button (the P39 contract —
 * the credit-note email channel + the invoice path), the existing
 * DRAFT/contact-email gates, and the invoice variant's "Bill To".
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, renderHook } from "@testing-library/react";
import { act, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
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

const { toast } = await import("@/hooks/use-toast");
// The REAL hook for the hook-level toast gates — the module-level
// vi.mock("@/hooks/use-invoices") auto-mocks the module for the component
// harness; importActual reaches past it for the real implementation
// (whose transitive api-client import still resolves to this file's
// api-client mock — the boundary the toast gates drive).
const { useSendInvoice } = await vi.importActual<
  typeof import("@/hooks/use-invoices")
>("@/hooks/use-invoices");
const { api } = await import("@/lib/api-client");

const mockMutation = () => ({
  mutate: vi.fn(),
  mutateAsync: vi.fn(),
  isPending: false,
  isError: false,
  error: null,
});

/** The base detail shape — the fields the toolbar gates read. */
function detailWith(overrides: Record<string, unknown>) {
  return {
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

function renderDetail(detail: Record<string, unknown> | null, variant: "invoice" | "quote" = "invoice") {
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

/** The email Send button (full accessible name "Send" — never the
 * "Send via InvoiceNow" sibling, which the role matcher's whole-string
 * name matching excludes). */
const sendButton = () => screen.getByRole("button", { name: "Send" });

describe("P42/FE-P42-H1 — the Send (email) button's type + status gates", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authState = { currentOrg: { id: "org-123", name: "Test Org" }, isLoading: false };
  });

  // ---- RED gates: the type dimension ------------------------------

  it("renders the Send button DISABLED on an APPROVED quote (the P39 gate refuses every quote)", () => {
    mockDetailHooks(detailWith({ document_type: "SALES_QUOTE", document_number: "QT-000042" }));
    renderDetail(detailWith({ document_type: "SALES_QUOTE" }), "quote");
    // RED on the base tree: canSend never excluded quotes — the live
    // probe on QT-00004 (playwright + agent-browser + the executed 400).
    expect(sendButton()).toBeDisabled();
  });

  // ---- RED gates: the status dimension ------------------------------

  it("renders the Send button DISABLED on a SENT invoice (the backend accepts only APPROVED/settled)", () => {
    mockDetailHooks(detailWith({ status: "SENT" }));
    renderDetail(detailWith({ status: "SENT" }));
    expect(sendButton()).toBeDisabled();
  });

  it("renders the Send button DISABLED on an OVERDUE invoice (the backend accepts only APPROVED/settled)", () => {
    mockDetailHooks(detailWith({ status: "OVERDUE" }));
    renderDetail(detailWith({ status: "OVERDUE" }));
    expect(sendButton()).toBeDisabled();
  });

  // ---- controls: the emailable statuses stay enabled -----------------

  it("KEEPS the Send button enabled on an APPROVED invoice (the invoice email path)", () => {
    mockDetailHooks(detailWith({ status: "APPROVED" }));
    renderDetail(detailWith({ status: "APPROVED" }));
    expect(sendButton()).toBeEnabled();
  });

  it("KEEPS the Send button enabled on a PARTIALLY_PAID invoice", () => {
    mockDetailHooks(detailWith({ status: "PARTIALLY_PAID" }));
    renderDetail(detailWith({ status: "PARTIALLY_PAID" }));
    expect(sendButton()).toBeEnabled();
  });

  it("KEEPS the Send button enabled on a PAID invoice", () => {
    mockDetailHooks(detailWith({ status: "PAID" }));
    renderDetail(detailWith({ status: "PAID" }));
    expect(sendButton()).toBeEnabled();
  });

  it("KEEPS the Send button enabled on an APPROVED credit note (the P39 email channel)", () => {
    mockDetailHooks(
      detailWith({ document_type: "SALES_CREDIT_NOTE", document_number: "CN-000042" })
    );
    renderDetail(detailWith({ document_type: "SALES_CREDIT_NOTE" }));
    expect(sendButton()).toBeEnabled();
  });

  // ---- controls: the existing gates stay -----------------------------

  it("renders the Send button DISABLED on a DRAFT invoice (the existing !isDraft gate)", () => {
    mockDetailHooks(detailWith({ status: "DRAFT" }));
    renderDetail(detailWith({ status: "DRAFT" }));
    expect(sendButton()).toBeDisabled();
  });

  it("renders the Send button DISABLED without a contact email (the existing gate)", () => {
    mockDetailHooks(
      detailWith({ contact: { ...detailWith({}).contact, email: "" } })
    );
    renderDetail(detailWith({ contact: { ...detailWith({}).contact, email: "" } }));
    expect(sendButton()).toBeDisabled();
  });
});

describe("P42/FE-P42-L2 — the Quote-To costume on the quote variant", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authState = { currentOrg: { id: "org-123", name: "Test Org" }, isLoading: false };
  });

  it("renders 'Quote To' on the quote variant (the PDF's own label)", () => {
    mockDetailHooks(detailWith({ document_type: "SALES_QUOTE", document_number: "QT-000042" }));
    renderDetail(detailWith({ document_type: "SALES_QUOTE" }), "quote");
    // RED on the base tree: the web detail hardcoded "Bill To" while the
    // customer-facing quote PDF renders "Quote To".
    expect(screen.getByText("Quote To")).toBeInTheDocument();
    expect(screen.queryByText("Bill To")).not.toBeInTheDocument();
  });

  it("KEEPS 'Bill To' on the invoice variant (byte-identical invoice path)", () => {
    mockDetailHooks(detailWith({ status: "APPROVED" }));
    renderDetail(detailWith({ status: "APPROVED" }));
    expect(screen.getByText("Bill To")).toBeInTheDocument();
    expect(screen.queryByText("Quote To")).not.toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// The hook-level gates (FE-P42-L1) — the use-convert-quote harness
// conventions: the api module mocked at the boundary, the toast asserted
// by call. The toast lives IN the hook, so the component harness (whose
// hooks are module-mocked) cannot see it — these gates drive the REAL
// hook against the mocked api.
// ---------------------------------------------------------------------------

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
  };
}

describe("P42/FE-P42-L1 — the send-email success toast's type-true copy", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("carries the response's credit-note copy on the credit-note path (never the invoice costume)", async () => {
    // The REAL backend envelope (P39): the message carries the
    // document's own noun.
    vi.mocked(api.post).mockResolvedValue({
      document_id: "doc-1",
      sent: true,
      recipients: ["accounts@marina.example"],
      sent_at: "2026-11-29T10:00:00Z",
      message: "Credit note email has been queued for sending.",
    });

    const { result } = renderHook(() => useSendInvoice("org-1", "doc-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      await result.current.mutateAsync({ to: ["accounts@marina.example"] });
    });

    await waitFor(() => {
      expect(toast).toHaveBeenCalledWith(
        expect.objectContaining({
          description: "Credit note email has been queued for sending.",
        })
      );
    });
    // RED on the base tree: the toast ignored the response and read
    // "Invoice sent / The invoice has been sent via email."
    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Invoice sent" })
    );
  });

  it("carries the truthful queued copy on the invoice path (never the pre-P42 'has been sent')", async () => {
    vi.mocked(api.post).mockResolvedValue({
      document_id: "doc-2",
      sent: true,
      recipients: ["accounts@marina.example"],
      sent_at: "2026-11-29T10:00:00Z",
      message: "Invoice email has been queued for sending.",
    });

    const { result } = renderHook(() => useSendInvoice("org-1", "doc-2"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      await result.current.mutateAsync({ to: ["accounts@marina.example"] });
    });

    // RED on the base tree: the copy promised "The invoice has been sent
    // via email." for an async Celery action — the truthful copy is the
    // response's own "has been queued for sending".
    await waitFor(() => {
      expect(toast).toHaveBeenCalledWith(
        expect.objectContaining({
          description: "Invoice email has been queued for sending.",
        })
      );
    });
  });
});
