/**
 * Invoice Hooks - LedgerSG Frontend
 * 
 * Provides hooks for invoice operations including:
 * - Listing and filtering invoices
 * - Creating and updating invoices
 * - Approving and voiding invoices
 * - Sending invoices via email
 * - Sending via InvoiceNow (Peppol)
 * - PDF generation
 * 
 * All hooks use TanStack Query for caching and state management.
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { api, endpoints } from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";
import type { Invoice } from "@/shared/schemas/invoice";
import type { DocumentPayload } from "@/lib/invoice-submit";

/**
 * The REAL backend list contract (InvoiceDocumentListSerializer):
 * a lightweight row shape — NOT the full client-side Invoice schema
 * (P5: the hook previously typed the response as Invoice, a type lie).
 */
export interface InvoiceListItem {
  id: string;
  document_type: string;
  document_number: string;
  contact_id: string;
  contact_name: string;
  issue_date: string;
  due_date: string;
  status: string;
  status_display: string;
  total_incl: string;
  currency: string;
  /** P9/B-3b: the outstanding balance — the payment forms' allocation
   * section needs what is left to settle per row. */
  amount_paid: string;
  amount_due: string;
  /** P9/C-6: the quote→invoice link — the CONVERTED badge gates on it. */
  related_document_id: string | null;
}

export interface InvoiceListResponse {
  results: InvoiceListItem[];
  count: number;
  next?: string;
  previous?: string;
}

/**
 * The REAL backend detail contract (InvoiceDocumentDetailSerializer,
 * P6/F-11): nested contact + lines + totals + the payment state
 * (amount_paid persisted, amount_due from the DB generated column).
 */
export interface InvoiceDetailLine {
  id: string;
  line_number: number;
  description: string;
  account_id: string;
  account_code: string;
  account_name: string;
  quantity: string;
  unit_price: string;
  discount_pct: string;
  discount_amount: string;
  line_amount: string;
  tax_code_id: string | null;
  tax_code_code: string | null;
  tax_rate: string;
  gst_amount: string;
  total_amount: string;
  is_bcrs_deposit: boolean;
}

/**
 * The original-document reference the detail response carries
 * (P40/BE-P40-H2) — a credit note's original invoice (the P37 PDF block)
 * or a quote's converted invoice (the P9/C-6 link); null on a plain
 * invoice.
 */
export interface RelatedDocumentRef {
  id: string;
  document_number: string;
  issue_date: string | null;
}

export interface InvoiceDetail {
  id: string;
  document_type: string;
  document_number: string;
  contact: {
    id: string;
    name: string;
    contact_type: string;
    is_customer: boolean;
    is_supplier: boolean;
    email: string;
    phone: string;
    is_active: boolean;
    city: string;
    country: string;
  };
  issue_date: string;
  // P108: the statutory tax point (IRAS earlier-of rule), read-only
  // with the issue_date fallback (the serializer's own contract).
  tax_point_date: string;
  due_date: string;
  reference: string;
  notes: string;
  status: string;
  lines: InvoiceDetailLine[];
  total_excl: string;
  gst_total: string;
  total_incl: string;
  currency: string;
  amount_paid: string;
  amount_due: string;
  journal_entry_id: string | null;
  peppol_status: string;
  // P204: the P203 supply class on the detail read surface (the
  // credit-note form's inheritance seam — the correction carries the
  // original's class; a legacy row reads STANDARD via the column default)
  supply_class?: string | null;
  approved_at: string | null;
  voided_at: string | null;
  status_history: unknown[];
  related_document?: RelatedDocumentRef | null;
  created_at: string;
  updated_at: string;
}

// List invoices with optional filters (orgId nullable: the query stays
// disabled until the org context resolves). P8/Q-2: the filter key is
// `type` — the param the backend reads (invoicing/views.py:153); the old
// `document_type` key was silently ignored, so a quotes page reusing this
// hook would have listed EVERY document.
/**
 * P26: the page request (limit/offset over the P24 backend contract) —
 * the same shape useLedger set (the documents surface's mirror).
 */
export interface InvoicePage {
  limit: number;
  offset: number;
}

export function useInvoices(
  orgId: string | null | undefined,
  filters?: {
    status?: string;
    type?: string;
    search?: string;
    date_from?: string;
    date_to?: string;
    /** The backend list filters by contact — the payment forms' allocation
     * section queries a contact's outstanding documents (P9/B-3b). */
    contact_id?: string;
    /** P45/BE-P45-M1: the corrected-original dimension — the credit-note
     * creation UI's already-credited query (which credit notes correct
     * THIS invoice). Additive on the backend: absent the param, the
     * response is byte-identical. */
    related_document_id?: string;
  },
  options?: {
    /** P10/L-3: callers can hold the query off — e.g. the allocation
     * section waits for a picked contact instead of firing an org-wide
     * fetch on every form mount (an empty-string contact_id was filtered
     * out of the query, so the fetch was unscoped). */
    enabled?: boolean;
  },
  page?: InvoicePage
) {
  const params = new URLSearchParams(
    Object.entries(filters ?? {}).filter(([, v]) => v) as [string, string][]
  );
  if (page) {
    params.set("limit", String(page.limit));
    params.set("offset", String(page.offset));
  }
  const queryString = params.toString() ? `?${params.toString()}` : "";

  return useQuery({
    // P26: the page identity MUST live in the key (the P24/FE-L1
    // cache-paging trap the ledger hook pinned) — pages are distinct
    // cache entries, never served from each other's cache.
    queryKey: [orgId, "invoices", filters ?? null, page ?? null],
    queryFn: async () => {
      const response = await api.get<InvoiceListResponse>(
        endpoints.invoices(orgId as string).list + queryString
      );
      return response;
    },
    enabled: (options?.enabled ?? true) && !!orgId,
  });
}

// Get single invoice detail
export function useInvoice(orgId: string, invoiceId: string) {
  return useQuery({
    queryKey: [orgId, "invoices", invoiceId],
    queryFn: async () => {
      const response = await api.get<InvoiceDetail>(
        endpoints.invoices(orgId).detail(invoiceId)
      );
      return response;
    },
    enabled: !!orgId && !!invoiceId,
  });
}

// Create invoice
// The mutationFn takes the backend create contract (mapped from the form
// by lib/invoice-submit.ts — P3/D-1).
export function useCreateInvoice(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: DocumentPayload) => {
      const response = await api.post<Invoice>(
        endpoints.invoices(orgId).list,
        data
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "Invoice created",
        description: "Your invoice has been created successfully.",
        variant: "success",
      });
      // Invalidate invoices list
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices"] });
      // Invalidate dashboard metrics
      queryClient.invalidateQueries({ queryKey: [orgId, "dashboard"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Failed to create invoice",
        description: error.message || "An error occurred while creating the invoice.",
        variant: "error",
      });
    },
  });
}

// Create credit note
// P45/FE-P45-M1: the credit-note creation UI's mutation — the SAME
// endpoint and payload shape as useCreateInvoice (the backend's
// document create contract takes document_type + related_document_id),
// separated for the CN-true toast copy and the P14/H-4 payload the
// credit-note form builds (buildCreditNotePayload).
export function useCreateCreditNote(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: import("@/lib/invoice-submit").CreditNotePayload) => {
      const response = await api.post<Invoice>(
        endpoints.invoices(orgId).list,
        data
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "Credit note created",
        description:
          "The credit note has been created as a draft. Approve it to post the reversing journal entry.",
        variant: "success",
      });
      // Invalidate invoices list (CNs surface through the type filter),
      // the dashboard + ledger (approve posts the reversal), and any
      // original-invoice detail (the already-credited display).
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices"] });
      queryClient.invalidateQueries({ queryKey: [orgId, "dashboard"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Failed to create credit note",
        description: error.message || "An error occurred while creating the credit note.",
        variant: "error",
      });
    },
  });
}

// Update-invoice hook removed (P7/F-13): it was dead code wired to the
// orphaned mock-era edit route; the backend update contract only accepts
// due_date/reference/notes (no line editing). The real edit flow is
// registered deferred debt — do not re-add a hook that pretends to edit.

// Approve invoice (DRAFT -> APPROVED)
export function useApproveInvoice(orgId: string, invoiceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      const response = await api.post<Invoice>(
        endpoints.invoices(orgId).approve(invoiceId),
        {}
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "Invoice approved",
        description: "The invoice has been approved and journal entries have been created.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices", invoiceId] });
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices"] });
      queryClient.invalidateQueries({ queryKey: [orgId, "dashboard"] });
      queryClient.invalidateQueries({ queryKey: [orgId, "ledger"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Failed to approve invoice",
        description: error.message || "An error occurred while approving the invoice.",
        variant: "error",
      });
    },
  });
}

// Void invoice
export function useVoidInvoice(orgId: string, invoiceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (reason: string) => {
      const response = await api.post<Invoice>(
        endpoints.invoices(orgId).void(invoiceId),
        { reason }
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "Invoice voided",
        description: "The invoice has been voided and reversal entries have been created.",
        variant: "warning",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices", invoiceId] });
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices"] });
      queryClient.invalidateQueries({ queryKey: [orgId, "dashboard"] });
      // P7/F-8: voiding posts the reversal journal entry — the ledger page
      // must refresh too (approve already invalidated it; void did not).
      queryClient.invalidateQueries({ queryKey: [orgId, "ledger"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Failed to void invoice",
        description: error.message || "An error occurred while voiding the invoice.",
        variant: "error",
      });
    },
  });
}

/**
 * The REAL send-email response envelope (P39): `{document_id, sent,
 * recipients, sent_at, message}` — the message carries the document's
 * own type-true copy ("Invoice email has been queued for sending." /
 * "Credit note email has been queued for sending."). The pre-P42
 * mutationFn annotated this response as `Invoice` (a type lie — the
 * hook family's own P5 lesson, applied here) and the toast never read it.
 */
export interface SendEmailResponse {
  document_id: string;
  sent: boolean;
  recipients: string[];
  sent_at: string;
  message: string;
}

// Send document via email
export function useSendInvoice(orgId: string, invoiceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (emailData: {
      /** Recipient addresses — a LIST (P7/F-6): the backend passes them
       * straight to the email task; a bare string crashes it silently. */
      to: string[];
      cc?: string[];
      bcc?: string[];
    }) => {
      const response = await api.post<SendEmailResponse>(
        endpoints.invoices(orgId).send(invoiceId),
        emailData
      );
      return response;
    },
    // P42/FE-P42-L1: the toast renders the response's own type-true
    // message (the P39 backend registry carries the document's noun —
    // the pre-P42 copy mislabelled every emailed credit note as an
    // invoice, and promised "has been sent" for an async Celery action
    // that has only been QUEUED).
    onSuccess: (response) => {
      toast({
        title: "Sent",
        description: response.message,
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices", invoiceId] });
    },
    onError: (error: Error) => {
      toast({
        title: "Failed to send",
        description: error.message || "An error occurred while sending the document.",
        variant: "error",
      });
    },
  });
}

// Send via InvoiceNow (Peppol)
export function useSendInvoiceNow(orgId: string, invoiceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      const response = await api.post<{
        status: string;
        message_id: string;
        transmission_log_id: string;
      }>(endpoints.invoices(orgId).sendInvoiceNow(invoiceId), {});
      return response;
    },
    onSuccess: () => {
      toast({
        title: "InvoiceNow transmission queued",
        description: "The invoice has been queued for InvoiceNow transmission. Check status for updates.",
        variant: "info",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices", invoiceId] });
      // P16/FE-L3: the live Peppol query key (the pre-P16 [orgId,
      // "peppol"] prefix matched no query — the settings hook keys on
      // "peppol-settings").
      queryClient.invalidateQueries({ queryKey: [orgId, "peppol-settings"] });
    },
    onError: (error: Error) => {
      toast({
        title: "InvoiceNow transmission failed",
        description: error.message || "An error occurred while queuing the InvoiceNow transmission.",
        variant: "error",
      });
    },
  });
}

// InvoiceNow status response type
interface InvoiceNowStatusResponse {
  status: string;
  message_id?: string;
  transmitted_at?: string;
  delivered_at?: string;
  logs: Array<{
    id: string;
    status: string;
    timestamp: string;
    error_message?: string;
  }>;
}

// Get InvoiceNow status
export function useInvoiceNowStatus(orgId: string, invoiceId: string) {
  return useQuery<InvoiceNowStatusResponse>({
    queryKey: [orgId, "invoices", invoiceId, "invoicenow-status"],
    queryFn: async () => {
      const response = await api.get<InvoiceNowStatusResponse>(
        endpoints.invoices(orgId).invoiceNowStatus(invoiceId)
      );
      return response;
    },
    enabled: !!orgId && !!invoiceId,
    refetchInterval: (query) => {
      const data = query.state.data;
      // Poll every 5 seconds if pending
      if (data?.status === "PENDING" || data?.status === "TRANSMITTING") {
        return 5000;
      }
      return false;
    },
  });
}

// Download PDF
export function useInvoicePDF(orgId: string, invoiceId: string) {
  return useMutation({
    mutationFn: async () => {
      // Authorized through the api-client (in-memory token + 401 refresh)
      // — never localStorage: the zero-JWT-exposure mandate forbids
      // client-side token storage, and the token never lived there anyway
      // (P3/D-2 fixed the old `localStorage.getItem("accessToken")` path
      // that sent `Bearer null` on every download).
      const blob = await api.blob(endpoints.invoices(orgId).pdf(invoiceId));

      const downloadUrl = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = downloadUrl;
      a.download = `invoice-${invoiceId}.pdf`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(downloadUrl);
    },
    // P8/G-7: a failed download now tells the user why (the envelope
    // parser in api.blob supplies the backend's message; pre-P8 a 404 was
    // a silent no-op — the button did nothing).
    onError: (error: Error) => {
      toast({
        title: "Download failed",
        description: error.message || "The PDF could not be downloaded.",
        variant: "error",
      });
    },
  });
}

// ---------------------------------------------------------------------------
// Quotes (P8/Q-4) — SALES_QUOTE documents share the documents endpoint;
// conversion creates the linked invoice.
// ---------------------------------------------------------------------------

/** POST /invoicing/quotes/convert/ — convert a DRAFT/SENT quote to an
 * invoice (the backend persists quote.related_document). The response
 * nests the created invoice under "invoice" (pinned by
 * TestQuoteConvertEndpointEnvelopeP9) — P9/C-1 unwraps it; the old flat
 * read routed to /invoices/undefined on every conversion. */
export function useConvertQuote(orgId: string) {
  const queryClient = useQueryClient();
  const router = useRouter();
  return useMutation({
    mutationFn: async (quoteId: string) => {
      const response = await api.post<{
        message: string;
        invoice: { id: string; document_number: string };
      }>(endpoints.quotes(orgId).convert, { quote_id: quoteId });
      return response.invoice;
    },
    onSuccess: (invoice) => {
      toast({
        title: "Quote converted",
        description: `Invoice ${invoice.document_number} created from the quote.`,
        variant: "success",
      });
      // The quote list + detail and the invoices list all change shape
      queryClient.invalidateQueries({ queryKey: [orgId, "invoices"] });
      queryClient.invalidateQueries({ queryKey: [orgId, "dashboard"] });
      router.push(`/invoices/${invoice.id}`);
    },
    onError: (error: Error) => {
      toast({
        title: "Conversion failed",
        description: error.message || "The quote could not be converted.",
        variant: "error",
      });
    },
  });
}
