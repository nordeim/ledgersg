"use client";

import * as React from "react";
import { useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowRightLeft,
  Printer,
  ReceiptText,
  Send,
  CheckCircle,
  Ban,
  Clock,
  AlertTriangle,
  Loader2,
  Banknote,
} from "lucide-react";
import { formatDateOnly } from "@/shared/format";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { useAuth } from "@/providers/auth-provider";
import {
  useInvoice,
  useApproveInvoice,
  useConvertQuote,
  useVoidInvoice,
  useSendInvoice,
  useInvoicePDF,
  useSendInvoiceNow,
  useInvoiceNowStatus,
} from "@/hooks/use-invoices";

/**
 * Real invoice detail (P6/C-5 — replaced the mockInvoice fixture).
 * Data comes from the backend detail endpoint
 * (InvoiceDocumentDetailSerializer incl. the P6/F-11 payment state).
 */

function getStatusBadgeClass(status: string) {
  switch (status) {
    case "PAID":
      return "bg-success text-void";
    case "SENT":
    case "APPROVED":
      return "bg-accent-secondary text-void";
    case "PARTIALLY_PAID":
      return "bg-accent-secondary/70 text-void";
    case "DRAFT":
      return "bg-surface text-text-secondary border border-border";
    case "OVERDUE":
      return "bg-alert text-void";
    case "VOID":
      return "bg-surface text-text-muted line-through";
    default:
      return "bg-surface text-text-secondary";
  }
}

function formatStatus(status: string) {
  return status
    .split("_")
    .map((word) => word.charAt(0) + word.slice(1).toLowerCase())
    .join(" ");
}

function formatAmount(value: string) {
  const n = Number(value);
  if (Number.isNaN(n)) return value;
  return n.toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

// P20/FE-M7: date-only strings must render timezone-safely — the
// UTC-parse + local-display formatter showed money-document dates one day
// early for timezones behind UTC. The shared formatter pins timeZone UTC.
function formatDate(value: string) {
  return formatDateOnly(value);
}

interface InvoiceDetailClientProps {
  id: string;
  /** P8/Q-4: quotes reuse this client with quote framing — the invoice-only
   * surfaces (payment state, approval, InvoiceNow) are gated out and a
   * Convert-to-invoice action joins the toolbar. */
  variant?: "invoice" | "quote";
}

export function InvoiceDetailClient({ id, variant = "invoice" }: InvoiceDetailClientProps) {
  const { currentOrg, isLoading: authLoading } = useAuth();
  const orgId = currentOrg?.id ?? null;
  // P43/FE-P43-M1: the route variant is a PRE-LOAD hint only — the
  // loading-state noun, the no-org guard, and their back links (the P41
  // costumes: no document exists yet to derive from, so the route the
  // user opened is the natural reading). Every POST-load branch derives
  // from the response's own document_type instead (see the isQuote
  // derivation after the query states) — the wrong route
  // (/invoices/{quoteId} — a pasted id or a stale pre-P8 bookmark) must
  // not dress a quote in invoice framing with the gates that follow:
  // the live-probed chain on the base tree rendered the APPROVED quote
  // QT-00007 under /invoices/{id} as an INVOICE with the Send button
  // ENABLED (the P42 gate re-opened — the click's 400 toast verbatim),
  // Send-via-InvoiceNow visible (the P38 gate), the Record Payment
  // deep-link carrying the QUOTE id (the P41 invisible-allocation
  // chain — the executed probe flipped the quote PAID while its
  // converted invoice stayed un-netted), Convert absent, and the
  // converted badge absent; the mirror route rendered a DRAFT invoice as
  // a QUOTATION with a Convert button (the guaranteed-400). The route
  // is not the type — the response is (the P40 isCreditNote pattern).
  const routeIsQuote = variant === "quote";
  // P10/L-1: quote users came through /quotes — every back link (and the
  // error card's vocabulary) must follow the variant, not hardcode
  // /invoices.
  const backHref = routeIsQuote ? "/quotes" : "/invoices";
  const docNoun = routeIsQuote ? "quote" : "invoice";

  const { data: invoice, isLoading, isError } = useInvoice(orgId as string, id);
  const approveInvoice = useApproveInvoice(orgId as string, id);
  const voidInvoice = useVoidInvoice(orgId as string, id);
  const sendInvoice = useSendInvoice(orgId as string, id);
  // P7/F-13: previously dead hooks — the backends are real (P3/D-2 PDF
  // auth path; P5/C-2 InvoiceNow transmission), so the detail page now
  // actually exposes them.
  const downloadPdf = useInvoicePDF(orgId as string, id);
  const convertQuote = useConvertQuote(orgId as string);
  const sendInvoiceNow = useSendInvoiceNow(orgId as string, id);
  const { data: invoiceNowStatus } = useInvoiceNowStatus(orgId as string, id);
  const [sending, setSending] = useState(false);

  // P7/F-1: the void flow needs a REASON (the backend rejects an empty
  // one — the pre-P7 page sent reason: "" and every void 400'd).
  const [voidDialogOpen, setVoidDialogOpen] = useState(false);
  const [voidReason, setVoidReason] = useState("");
  const [voidReasonTouched, setVoidReasonTouched] = useState(false);

  // P7/F-12: an authenticated user with no organisation is not an error —
  // disabled queries report isLoading=false, so guard explicitly before
  // the query states (mirrors the P5 invoices list client).
  if (authLoading) {
    return (
      <div className="flex items-center justify-center gap-2 py-24 text-text-secondary">
        <Loader2 className="h-5 w-5 animate-spin" />
        <span>Loading…</span>
      </div>
    );
  }

  if (!currentOrg) {
    return (
      <div className="space-y-4">
        <div className="flex items-center gap-4">
          <Link
            href={backHref}
            aria-label={routeIsQuote ? "Back to quotes" : "Back to invoices"}
            className="inline-flex h-10 w-10 items-center justify-center border border-border text-text-secondary hover:bg-surface"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>
        </div>
        <Card className="border-border bg-carbon">
          <CardContent className="flex flex-col items-center gap-3 py-16">
            <AlertTriangle className="h-8 w-8 text-accent-secondary" />
            <p className="font-medium text-text-primary">No organisation selected</p>
            <p className="text-sm text-text-secondary">
              Select an organisation to view its{" "}
              {routeIsQuote ? "quotes" : "invoices"}.
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center gap-2 py-24 text-text-secondary">
        <Loader2 className="h-5 w-5 animate-spin" />
        <span>Loading {docNoun}…</span>
      </div>
    );
  }

  if (isError || !invoice) {
    return (
      <div className="space-y-4">
        <div className="flex items-center gap-4">
          <Link
            href={backHref}
            aria-label={routeIsQuote ? "Back to quotes" : "Back to invoices"}
            className="inline-flex h-10 w-10 items-center justify-center border border-border text-text-secondary hover:bg-surface"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>
        </div>
        <Card className="border-border bg-carbon">
          <CardContent className="flex flex-col items-center gap-3 py-16">
            <AlertTriangle className="h-8 w-8 text-alert" />
            <p className="font-medium text-text-primary">
              Failed to load {docNoun}
            </p>
            <p className="text-sm text-text-secondary">
              The {docNoun} could not be loaded. It may have been deleted, or
              the connection to the server failed.
            </p>
            <div className="flex gap-2">
              <Button variant="outline" onClick={() => window.location.reload()}>
                Retry
              </Button>
              <Link href={backHref}>
                <Button variant="outline">Back to {docNoun}s</Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  const isDraft = invoice.status === "DRAFT";
  const isVoid = invoice.status === "VOID";
  const isPaid = invoice.status === "PAID";
  // P43/FE-P43-M1: the quote branch derives from the RESPONSE's own
  // document_type — the P40 isCreditNote pattern applied to the oldest
  // branch (the pre-P43 derivation read the route variant, so a quote
  // opened under /invoices/{id} — a pasted id or a stale pre-P8
  // bookmark — rendered invoice framing with the P42 Send gate, the
  // P38 InvoiceNow gate, and the P41 Record-Payment chain all re-opened
  // on a document the backend refuses; live-probed at three layers
  // before this fix). The page now self-corrects: the document's own
  // type drives the framing, the gates, and the badges on every route.
  const isQuote = invoice.document_type === "SALES_QUOTE";
  // P40/FE-P40-H1: the credit-note branch — on a credit note the payment
  // state is the CREDIT state (amount_paid is the applied credit,
  // amount_due the unapplied one that nets against the original invoice);
  // the P6/F-11 invoice labels would present the credit as a customer debt.
  const isCreditNote = invoice.document_type.endsWith("CREDIT_NOTE");
  // P40/FE-P40-L1: the void dialog's noun derives from the document type
  // (the P39 raw-type-in-a-costume lesson, on the web surface) — the
  // docNoun below keeps the variant framing for quotes.
  const voidNoun = isQuote ? "quote" : isCreditNote ? "credit note" : "invoice";
  // InvoiceNow requires an APPROVED (ledger-posted) document — the backend
  // refuses anything else (P8/G-8: the old !isDraft && !isVoid gate
  // enabled SENT/PARTIALLY_PAID/PAID/OVERDUE buttons that always 400'd).
  const canSendInvoiceNow = invoice.status === "APPROVED" && !isQuote;
  // P9/B-3b: Record Payment deep-links into Banking → Receive Payment,
  // prefilled with this contact + invoice + outstanding amount (the
  // allocation section settles it). Available exactly for outstanding
  // invoice states.
  // P41/FE-P41-H1: credit notes are excluded — the receive-payment form
  // is an invoice workflow (its allocation list queries type=SALES_INVOICE
  // only), so a CN prefill rode the submit as an INVISIBLE allocation the
  // form never displayed and the backend accepted (no type gate — the
  // P8-registered allocation-model decision), marking the credit note
  // PAID while the original invoice stayed un-netted. The UI affordance
  // now matches the supported workflow; the API model decision stays
  // registered.
  const canRecordPayment =
    !isQuote &&
    !isCreditNote &&
    ["SENT", "APPROVED", "OVERDUE", "PARTIALLY_PAID"].includes(invoice.status);
  // Void is available exactly for the statuses the engine accepts
  // (P8/G-3: PAID is remedied with a credit note; a paid invoice's Void
  // button was a guaranteed 400).
  const canVoid = ["DRAFT", "SENT", "APPROVED", "OVERDUE", "PARTIALLY_PAID"].includes(
    invoice.status
  );
  // P42/FE-P42-H1: the email gate mirrors the backend contract exactly —
  // the P39 emailable set is {SALES_INVOICE, SALES_CREDIT_NOTE} AND the
  // emailable statuses {APPROVED, PARTIALLY_PAID, PAID} ("Only APPROVED
  // (or settled) documents can be emailed."). The pre-P42 gate forgot
  // BOTH dimensions beyond DRAFT/VOID: quotes rendered an enabled Send
  // button the backend always refused with a 400 (live-probed on the
  // APPROVED QT-00004 — the exact status every CONVERTED quote carries),
  // and SENT/OVERDUE documents did too (the P8/G-8 class fixed for the
  // InvoiceNow sibling 33 sprints ago, never swept onto the email
  // button). The quote-email product question (a quotation's own
  // template + copy review) stays with the P39 register; the UI gate
  // closes every UI-reachable path to the refusal — this detail page is
  // the only Send surface.
  const canSend =
    !isQuote &&
    ["APPROVED", "PARTIALLY_PAID", "PAID"].includes(invoice.status) &&
    invoice.contact.email &&
    !sendInvoice.isPending &&
    !sending;
  // The payment state is truthful for every non-void INVOICE — an unpaid
  // invoice owes its full total (P6/F-11: always surface it). Quotes never
  // carry payments (P8/Q-4). P40/FE-P40-H1: credit notes carry the credit
  // state — the labels + the styling branch on the type (Applied/Unapplied,
  // neutral — a credit is not owed money).
  const showPaymentState = !isVoid && !isQuote;
  const originalRef = isCreditNote ? invoice.related_document ?? null : null;
  // P41/FE-P41-M2: the quote's own reference — the CONVERTED invoice (a
  // forward link: where the quote went, distinct from the credit note's
  // backward "Original" correction reference; the P40 register's "own
  // label design" requirement). The list shows the CONVERTED badge; the
  // detail page — the surface the operator opens after converting — now
  // links straight to the invoice it became.
  const convertedRef = isQuote ? invoice.related_document ?? null : null;
  // P45/FE-P45-M1: the credit-note creation CTA — the follow-through of the
  // void dialog's own instruction ("paid invoices require a credit note
  // instead", the P8/G-3 posture; the instruction had NO in-app producer
  // until this route). Issued invoices only (SENT/APPROVED/OVERDUE/
  // PARTIALLY_PAID/PAID — the IRAS semantic: a credit note corrects an
  // ISSUED tax invoice; a DRAFT is not one yet, and the backend's own gate
  // (non-VOID + the P14/H-4 same-contact + cap rules) stays the authority).
  const canIssueCreditNote =
    !isQuote &&
    !isCreditNote &&
    ["SENT", "APPROVED", "OVERDUE", "PARTIALLY_PAID", "PAID"].includes(
      invoice.status
    );

  const handleSend = async () => {
    if (!invoice.contact.email) return;
    setSending(true);
    try {
      // P7/F-6: the backend expects a LIST of recipient addresses — a bare
      // string passes the truthiness check but crashes the email task
      // (silent failure while the UI toasts success).
      await sendInvoice.mutateAsync({
        to: [invoice.contact.email],
        // P8/G-6: no `message` key — the backend dropped the field it
        // never delivered (the notes travel in the attached PDF).
      });
    } catch {
      // onError already surfaces the toast (P7/F-18: no unhandled
      // rejection — mutateAsync rethrows).
    } finally {
      setSending(false);
    }
  };

  const openVoidDialog = () => {
    setVoidReason("");
    setVoidReasonTouched(false);
    setVoidDialogOpen(true);
  };

  const confirmVoid = () => {
    setVoidReasonTouched(true);
    const reason = voidReason.trim();
    if (!reason) return; // client-side gate; the backend enforces it too
    voidInvoice.mutate(reason, {
      onSuccess: () => setVoidDialogOpen(false),
    });
  };

  return (
    <div className="space-y-6">
      {/* Header Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <Link
            href={isQuote ? "/quotes" : "/invoices"}
            aria-label={isQuote ? "Back to quotes" : "Back to invoices"}
            className="inline-flex h-10 w-10 items-center justify-center border border-border text-text-secondary hover:bg-surface"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>
          <div>
            <h1 className="font-display text-2xl font-bold text-text-primary">
              {invoice.document_number}
            </h1>
            <div className="flex items-center gap-2 mt-1">
              <Badge
                variant="outline"
                className={getStatusBadgeClass(invoice.status)}
              >
                {formatStatus(invoice.status)}
              </Badge>
              {invoiceNowStatus?.status && invoiceNowStatus.status !== "NOT_SENT" && (
                <Badge variant="outline" className="bg-surface text-text-secondary">
                  InvoiceNow: {formatStatus(invoiceNowStatus.status)}
                </Badge>
              )}
              {/* P205 (the P204 form's web twin): the supply-class badge —
                  the classification that feeds the OVR B2C slice, visible
                  on the read side; the non-STANDARD classes render their
                  display word (the P204 select's own labels), STANDARD
                  renders nothing (the ordinary supply is the default —
                  zero clutter). */}
              {invoice.supply_class === "REMOTE_SERVICE" && (
                <Badge variant="outline" className="bg-surface text-text-secondary">
                  Remote service (OVR B2C)
                </Badge>
              )}
              {invoice.supply_class === "LVG" && (
                <Badge variant="outline" className="bg-surface text-text-secondary">
                  Low-value goods (OVR B2C)
                </Badge>
              )}
              <span className="text-sm text-text-secondary flex items-center gap-1">
                <Clock className="h-3 w-3" />
                Due {formatDate(invoice.due_date)}
              </span>
              {/* P40/FE-P40-H2: the linked original-invoice reference — the
                  web twin of the PDF's "Original Invoice" block (P37). */}
              {originalRef && (
                <Link
                  href={`/invoices/${originalRef.id}`}
                  aria-label={`Original invoice ${originalRef.document_number}`}
                  className="inline-flex"
                >
                  <Badge
                    variant="outline"
                    className="bg-surface text-text-secondary hover:text-accent-primary"
                  >
                    Original {originalRef.document_number}
                  </Badge>
                </Link>
              )}
              {/* P41/FE-P41-M2: the quote's converted-invoice link — the
                  forward reference (where the quote WENT), the quote-true
                  twin of the credit note's "Original" backward reference. */}
              {convertedRef && (
                <Link
                  href={`/invoices/${convertedRef.id}`}
                  aria-label={`Converted invoice ${convertedRef.document_number}`}
                  className="inline-flex"
                >
                  <Badge
                    variant="outline"
                    className="bg-surface text-text-secondary hover:text-accent-primary"
                  >
                    Invoice {convertedRef.document_number}
                  </Badge>
                </Link>
              )}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {isDraft && !isQuote && (
            <Button
              onClick={() => approveInvoice.mutate()}
              disabled={approveInvoice.isPending}
              className="gap-2 bg-success hover:bg-success/90"
            >
              {approveInvoice.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <CheckCircle className="h-4 w-4" />
              )}
              Approve
            </Button>
          )}

          {isQuote && (invoice.status === "DRAFT" || invoice.status === "SENT") && (
            <Button
              variant="outline"
              className="gap-2"
              disabled={convertQuote.isPending}
              onClick={() => convertQuote.mutate(id)}
            >
              {convertQuote.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <ArrowRightLeft className="h-4 w-4" />
              )}
              Convert to Invoice
            </Button>
          )}

          {canVoid && (
            <Button
              variant="outline"
              onClick={openVoidDialog}
              disabled={voidInvoice.isPending}
              className="gap-2 text-alert hover:text-alert hover:bg-alert/10"
            >
              {voidInvoice.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Ban className="h-4 w-4" />
              )}
              Void
            </Button>
          )}

          {/* P45/FE-P45-M1: the void dialog's own instruction — "paid
              invoices require a credit note instead" — finally has its
              in-app follow-through: the credit-note creation form. */}
          {canIssueCreditNote && (
            <Link
              href={`/invoices/${id}/credit-note`}
              className="inline-flex"
            >
              <Button variant="outline" className="gap-2">
                <ReceiptText className="h-4 w-4" />
                Issue credit note
              </Button>
            </Link>
          )}

          <Button
            variant="outline"
            className="gap-2"
            onClick={handleSend}
            disabled={!canSend}
          >
            {sending || sendInvoice.isPending ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Send className="h-4 w-4" />
            )}
            Send
          </Button>

          {canSendInvoiceNow && (
            <Button
              variant="outline"
              className="gap-2"
              onClick={() => sendInvoiceNow.mutate()}
              disabled={sendInvoiceNow.isPending}
            >
              {sendInvoiceNow.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
              Send via InvoiceNow
            </Button>
          )}

          {canRecordPayment && (
            <Link
              href={`/banking?receive=1&contact=${invoice.contact.id}&document=${invoice.id}&amount=${invoice.amount_due}`}
              className="inline-flex"
            >
              <Button className="gap-2 bg-accent-primary text-void hover:bg-accent-primary-dim">
                <Banknote className="h-4 w-4" />
                Record Payment
              </Button>
            </Link>
          )}

          <Button
            variant="outline"
            className="gap-2"
            onClick={() => downloadPdf.mutate()}
            disabled={downloadPdf.isPending}
          >
            {downloadPdf.isPending ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Printer className="h-4 w-4" />
            )}
            PDF
          </Button>

          <Button
            variant="outline"
            className="gap-2"
            onClick={() => window.print()}
          >
            <Printer className="h-4 w-4" />
            Print
          </Button>
        </div>
      </div>

      {/* Invoice Preview */}
      <Card className="border-border bg-carbon">
        <CardContent className="p-8 md:p-12">
          {/* Invoice Header */}
          <div className="flex flex-col md:flex-row justify-between gap-8 mb-12">
            <div>
              <h2 className="font-display text-2xl font-bold text-text-primary mb-2">
                {currentOrg?.name ?? "Your Company"}
              </h2>
              {currentOrg?.uen && (
                <p className="text-sm text-text-secondary mt-2">
                  UEN: {currentOrg.uen}
                </p>
              )}
              {currentOrg?.gst_registered && currentOrg.gst_reg_number && (
                <p className="text-sm text-text-secondary">
                  GST Reg No: {currentOrg.gst_reg_number}
                </p>
              )}
            </div>
            <div className="text-left md:text-right">
              <h3 className="font-display text-xl font-bold text-text-primary mb-2">
                {isQuote
                  ? "QUOTATION"
                  : invoice.document_type === "SALES_CREDIT_NOTE"
                    ? "CREDIT NOTE"
                    : "INVOICE"}
              </h3>
              <p className="text-sm text-text-secondary">
                <span className="font-medium">{isQuote ? "Quote #" : "Invoice #"}:</span>{" "}
                {invoice.document_number}
              </p>
              <p className="text-sm text-text-secondary">
                <span className="font-medium">Issue Date:</span>{" "}
                {formatDate(invoice.issue_date)}
              </p>
              {/* P108: the statutory tax point (IRAS earlier-of rule —
                  invoice issuance or payment receipt). Shown only when it
                  differs from the issue date: the deposit-funded supply
                  whose output tax landed in the receipt period. */}
              {invoice.tax_point_date &&
                invoice.tax_point_date !== invoice.issue_date && (
                  <p
                    className="text-sm text-text-secondary"
                    data-testid="invoice-tax-point"
                  >
                    <span className="font-medium">Tax Point:</span>{" "}
                    {formatDate(invoice.tax_point_date)}
                    <span className="text-text-muted">
                      {" "}
                      (payment received before issue — IRAS earlier-of rule)
                    </span>
                  </p>
                )}
              <p className="text-sm text-text-secondary">
                <span className="font-medium">
                  {isQuote ? "Valid Until:" : "Due Date:"}
                </span>{" "}
                {formatDate(invoice.due_date)}
              </p>
              {invoice.reference && (
                <p className="text-sm text-text-secondary">
                  <span className="font-medium">Reference:</span>{" "}
                  {invoice.reference}
                </p>
              )}
            </div>
          </div>

          {/* Bill To (P42/FE-P42-L2: the quote variant carries the PDF's own
              label — quote_pdf.html renders "Quote To") */}
          <div className="mb-12">
            <p className="text-sm font-medium text-text-muted uppercase tracking-wide mb-2">
              {isQuote ? "Quote To" : "Bill To"}
            </p>
            <h4 className="font-display text-lg font-semibold text-text-primary mb-1">
              {invoice.contact.name}
            </h4>
            {invoice.contact.city && (
              <p className="text-sm text-text-secondary">
                {invoice.contact.city}
                {invoice.contact.country ? `, ${invoice.contact.country}` : ""}
              </p>
            )}
            <p className="text-sm text-text-secondary mt-1">
              {invoice.contact.email}
            </p>
          </div>

          {/* Items Table */}
          <div className="overflow-x-auto mb-8">
            <table className="w-full">
              <thead>
                <tr className="border-b border-border">
                  <th scope="col" className="text-left py-3 px-4 text-sm font-medium text-text-secondary">
                    Description
                  </th>
                  <th scope="col" className="text-right py-3 px-4 text-sm font-medium text-text-secondary">
                    Qty
                  </th>
                  <th scope="col" className="text-right py-3 px-4 text-sm font-medium text-text-secondary">
                    Rate
                  </th>
                  <th scope="col" className="text-right py-3 px-4 text-sm font-medium text-text-secondary">
                    Amount
                  </th>
                </tr>
              </thead>
              <tbody>
                {invoice.lines.map((line) => (
                  <tr key={line.id} className="border-b border-border/50">
                    <td className="py-4 px-4 text-text-primary">
                      {line.description}
                    </td>
                    <td className="py-4 px-4 text-right text-text-secondary">
                      {Number(line.quantity).toLocaleString("en-SG")}
                    </td>
                    <td className="py-4 px-4 text-right text-text-secondary">
                      {formatAmount(line.unit_price)}
                    </td>
                    <td className="py-4 px-4 text-right font-medium text-text-primary">
                      {formatAmount(line.line_amount)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Totals */}
          <div className="flex justify-end mb-8">
            <div className="w-full md:w-72 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-text-secondary">Subtotal</span>
                <span className="text-text-primary">
                  {formatAmount(invoice.total_excl)}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-secondary">GST</span>
                <span className="text-text-primary">
                  {formatAmount(invoice.gst_total)}
                </span>
              </div>
              <div className="my-2 border-t border-border" />
              <div className="flex justify-between font-display text-lg font-bold">
                <span className="text-text-primary">Total</span>
                <span className="text-accent-primary">
                  {formatAmount(invoice.total_incl)}
                </span>
              </div>
              {showPaymentState && (
                <>
                  <div className="flex justify-between text-sm">
                    <span className="text-text-secondary">
                      {isCreditNote ? "Amount Applied" : "Amount Paid"}
                    </span>
                    <span className={isPaid ? "text-success" : "text-text-primary"}>
                      {formatAmount(invoice.amount_paid)}
                    </span>
                  </div>
                  <div className="flex justify-between text-sm font-medium">
                    <span className="text-text-secondary">
                      {isCreditNote ? "Amount Unapplied" : "Amount Due"}
                    </span>
                    {/* P40/FE-P40-H1: the alert red is the INVOICE branch's
                        owed-money signal — on a credit note the same red
                        would communicate the money direction backwards. */}
                    <span
                      className={
                        isPaid
                          ? "text-success"
                          : isCreditNote
                            ? "text-text-primary"
                            : "text-alert"
                      }
                    >
                      {formatAmount(invoice.amount_due)}
                    </span>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Notes */}
          {invoice.notes && (
            <div className="bg-surface p-4 border border-border">
              <p className="text-sm font-medium text-text-secondary mb-1">
                Notes
              </p>
              <p className="text-sm text-text-secondary">{invoice.notes}</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Void reason dialog (P7/F-1) — the backend requires a non-empty
          reason; the pre-P7 page sent an empty one and every void 400'd. */}
      <Dialog open={voidDialogOpen} onOpenChange={setVoidDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Void {voidNoun} {invoice.document_number}?</DialogTitle>
            <DialogDescription>
              Voiding posts a reversing journal entry (drafts simply retire)
              and marks the document VOID. Documents with payment
              allocations must be unallocated first
              {!isCreditNote && !isQuote && "; paid invoices require a credit note instead"}
              . This cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-2">
            <label
              htmlFor="void-reason"
              className="text-sm font-medium text-text-primary"
            >
              Reason for voiding
            </label>
            <Textarea
              id="void-reason"
              value={voidReason}
              onChange={(e) => setVoidReason(e.target.value)}
              placeholder="e.g. Wrong amount billed"
              required
              aria-required="true"
              aria-invalid={voidReasonTouched && !voidReason.trim()}
              aria-describedby={
                voidReasonTouched && !voidReason.trim()
                  ? "void-reason-error"
                  : undefined
              }
            />
            {voidReasonTouched && !voidReason.trim() && (
              <p id="void-reason-error" className="text-sm text-alert" role="alert">
                A reason is required to void this {voidNoun}.
              </p>
            )}
          </div>
          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setVoidDialogOpen(false)}
              disabled={voidInvoice.isPending}
            >
              Cancel
            </Button>
            <Button
              variant="outline"
              onClick={confirmVoid}
              disabled={voidInvoice.isPending || !voidReason.trim()}
              className="gap-2 text-alert hover:text-alert hover:bg-alert/10"
            >
              {voidInvoice.isPending && (
                <Loader2 className="h-4 w-4 animate-spin" />
              )}
              Void {voidNoun}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
