"use client";

import * as React from "react";
import { useMemo, useState } from "react";
import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  AlertTriangle,
  FileText,
  Loader2,
  Plus,
  Search,
} from "lucide-react";
import { useAuth } from "@/providers/auth-provider";
import { useInvoices } from "@/hooks/use-invoices";
import { TablePagination } from "@/components/ui/table-pagination";

/**
 * Real invoices list (P5/C-5 part 1 — replaced the hardcoded mockInvoices
 * fixture). Rows come from the backend list endpoint
 * ({results, count} contract, InvoiceDocumentListSerializer shape).
 *
 * P26: the surface pages server-side — page size 20 rows through the
 * `?limit=&offset=` contract, the shared TablePagination driving the
 * offset, and the search migrated SERVER-SIDE (the hook's `search`
 * filter, debounced): a client-side filter only ever saw the fetched
 * page, silently missing everything beyond it.
 */

function getStatusBadgeClass(status: string) {
  switch (status) {
    case "PAID":
      // P19/FE-M4: the status green is --color-success (the detail page
      // and every settings surface already pair it so; the list badge
      // rendering a second green for the same status was token drift).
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

function formatAmount(value: string) {
  const n = Number(value);
  if (Number.isNaN(n)) return value;
  return n.toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

/** The page size — the ledger's convention (P24): a dense financial
 * table at a conventional 20 rows per page. */
const INVOICES_PAGE_SIZE = 20;

/** P40/FE-P40-H3: the sales-document types this surface owns — the type
 * filter's vocabulary. The default (SALES_INVOICE) is byte-identical to
 * the pre-P40 lockout; SALES_CREDIT_NOTE is the entry path the credit
 * notes never had (the invoices page was the only honest home for
 * them — the quotes own their own page, the bills belong to banking). */
type SalesDocType = "SALES_INVOICE" | "SALES_CREDIT_NOTE";

const SALES_DOC_VIEWS: Record<
  SalesDocType,
  { label: string; heading: string; subtitle: string; searchPlaceholder: string }
> = {
  SALES_INVOICE: {
    label: "Invoices",
    heading: "Invoices",
    subtitle: "Manage your sales invoices and track payments",
    searchPlaceholder: "Search invoices…",
  },
  SALES_CREDIT_NOTE: {
    label: "Credit notes",
    heading: "Credit notes",
    subtitle: "Manage credit notes issued against your invoices",
    searchPlaceholder: "Search credit notes…",
  },
};

export function InvoicesClient() {
  const { currentOrg, isLoading: authLoading } = useAuth();
  const orgId = currentOrg?.id ?? null;
  const [search, setSearch] = useState("");
  const [offset, setOffset] = useState(0);
  // P40/FE-P40-H3: the type filter — the credit-note entry path. The
  // default keeps the P9/C-2 invoice-only lockout byte-identical (every
  // existing pin green by construction); "Credit notes" re-queries the
  // documents endpoint with the type the quotes page's own filter
  // established (?type= — the param the backend reads).
  const [typeFilter, setTypeFilter] = useState<SalesDocType>("SALES_INVOICE");
  const view = SALES_DOC_VIEWS[typeFilter];

  // P26: the search goes SERVER-SIDE (the hook's `search` filter) —
  // debounced at 300ms, the contacts-page convention. A page-local
  // filter over 20 of N rows is a silent lie (it misses everything
  // beyond the fetched page).
  //
  // P27/FE-H1: the page restart fires ONLY on a debounced VALUE
  // CHANGE. The pre-P27 timer body called setOffset(0)
  // unconditionally — including on the effect's MOUNT-run (~300ms
  // after mount, doubled under React StrictMode) — so a Next click
  // inside that window silently reverted to the cached page 1: no
  // refetch, no feedback, the click simply lost (the serial full-run
  // e2e lost this race deterministically while the isolated run
  // passed it). The last-committed-value ref is read and written ONLY
  // inside the timer callback (an event, never during render — the
  // react-hooks/refs contract): on mount "" === "", so nothing fires;
  // the two state sets below batch into ONE render (the P11/M-3
  // single-call debounce contract).
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const lastDebounced = React.useRef("");
  React.useEffect(() => {
    const timer = setTimeout(() => {
      const next = search.trim();
      setDebouncedSearch(next);
      if (next !== lastDebounced.current) {
        lastDebounced.current = next; // a NEW search restarts the paging
        setOffset(0);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [search]);

  // P27/FE-M3: the org-switch reset during render (the P25/FE-L3
  // ledger contract) — switching org mid-pagination must never
  // dispatch the new org at the previous offset (a stale-offset fetch
  // + a garbage cache entry per switch).
  const [lastOrgId, setLastOrgId] = useState(orgId);
  if (orgId !== lastOrgId) {
    setLastOrgId(orgId);
    setOffset(0);
  }

  const { data, isLoading, isError, error, isFetching } = useInvoices(
    orgId,
    {
      // P9/C-2: this page is the invoices list — without the type filter the
      // backend returns EVERY document (quotes and bills rendered as
      // invoices, opening at /invoices/{id} labelled INVOICE with a
      // fabricated Amount Due). The quotes page sends its own filter.
      // P40/FE-P40-H3: the filter is now the state-driven type select —
      // SALES_INVOICE by default (byte-identical), SALES_CREDIT_NOTE
      // through the type filter beside the search box.
      type: typeFilter,
      ...(debouncedSearch ? { search: debouncedSearch } : {}),
    },
    undefined,
    { limit: INVOICES_PAGE_SIZE, offset }
  );

  const invoices = useMemo(() => data?.results ?? [], [data]);

  if (authLoading) {
    return (
      /* P20/FE-L3: a live region — async loading states were silent to
         screen readers (WCAG 4.1.3 status messages). */
      <div role="status" aria-live="polite" className="flex items-center gap-2 text-text-secondary">
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
        <span className="text-sm">Loading…</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-text-primary">
            {view.heading}
          </h1>
          <p className="text-sm text-text-secondary mt-1">{view.subtitle}</p>
        </div>
        {/* The CTA is the invoice-creation surface — credit notes are
            API-created today (their own form design is registered
            deferred, P40 §4); advertising invoice creation on the
            credit-notes view would be a broken affordance. */}
        {typeFilter === "SALES_INVOICE" && (
          <Link href="/invoices/new">
            <Button className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim">
              <Plus className="h-4 w-4 mr-2" />
              New Invoice
            </Button>
          </Link>
        )}
      </div>

      {/* Search + the type filter */}
      <div className="flex items-center gap-4">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={view.searchPlaceholder}
            aria-label={`Search ${view.heading.toLowerCase()} by number or customer`}
            className="w-full pl-9 pr-4 py-2 rounded-sm border border-border bg-surface text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-accent-primary/50"
          />
        </div>
        {/* P40/FE-P40-H3: the credit-note entry path — the type select.
            The change handler restarts the paging (the P27 filter-change
            state machine: a new FILTER set restarts the paging, the same
            lesson the banking lists + the search debounce carry). */}
        <div>
          <label htmlFor="invoice-type-filter" className="sr-only">
            Filter by document type
          </label>
          <select
            id="invoice-type-filter"
            value={typeFilter}
            onChange={(e) => {
              setTypeFilter(e.target.value as SalesDocType);
              setOffset(0);
            }}
            className="rounded-sm border border-border bg-surface text-text-primary py-2 px-3 text-sm focus:outline-none focus:ring-2 focus:ring-accent-primary/50"
          >
            {(Object.keys(SALES_DOC_VIEWS) as SalesDocType[]).map((t) => (
              <option key={t} value={t}>
                {SALES_DOC_VIEWS[t].label}
              </option>
            ))}
          </select>
        </div>
        {data ? (
          <span className="text-xs text-text-muted tabular-nums">
            {data.count} document{data.count === 1 ? "" : "s"}
          </span>
        ) : null}
      </div>

      {/* Loading */}
      {isLoading ? (
        <div role="status" aria-live="polite" className="flex items-center gap-2 text-text-secondary py-12 justify-center">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
          <span className="text-sm">Loading {view.heading.toLowerCase()}…</span>
        </div>
      ) : isError ? (
        <Card className="border-alert/40 bg-carbon rounded-sm">
          <CardContent className="py-10">
            <div className="flex flex-col items-center gap-3 text-center">
              <AlertTriangle className="h-8 w-8 text-alert" aria-hidden />
              <div>
                <p className="font-medium text-text-primary">
                  Failed to load invoices
                </p>
                <p className="text-sm text-text-secondary mt-1">
                  {error instanceof Error
                    ? error.message
                    : "An unexpected error occurred."}
                </p>
              </div>
              <Button
                variant="outline"
                className="rounded-sm border-border text-text-secondary"
                onClick={() => window.location.reload()}
              >
                Retry
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : (data?.count ?? 0) === 0 ? (
        <Card className="border-border bg-carbon rounded-sm">
          <CardContent className="py-12">
            <div className="flex flex-col items-center gap-3 text-center">
              <FileText className="h-8 w-8 text-text-muted" aria-hidden />
              <div>
                <p className="font-medium text-text-primary">
                  {search
                    ? `No ${view.heading.toLowerCase()} match your search`
                    : typeFilter === "SALES_CREDIT_NOTE"
                      ? "No credit notes yet"
                      : "No invoices yet"}
                </p>
                <p className="text-sm text-text-secondary mt-1">
                  {search
                    ? "Try a different number or customer name."
                    : typeFilter === "SALES_CREDIT_NOTE"
                      ? "Credit notes you issue against invoices appear here."
                      : "Create your first invoice to get started."}
                </p>
              </div>
              {!search && typeFilter === "SALES_INVOICE" ? (
                <Link href="/invoices/new">
                  <Button className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim">
                    <Plus className="h-4 w-4 mr-2" />
                    New Invoice
                  </Button>
                </Link>
              ) : null}
            </div>
          </CardContent>
        </Card>
      ) : (
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader>
            <CardTitle className="font-display text-lg text-text-primary">
              Invoices
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border text-left">
                    <th scope="col" className="pb-3 text-xs font-medium text-text-secondary uppercase">
                      Invoice
                    </th>
                    <th scope="col" className="pb-3 text-xs font-medium text-text-secondary uppercase">
                      Customer
                    </th>
                    <th scope="col" className="pb-3 text-xs font-medium text-text-secondary uppercase">
                      Date
                    </th>
                    <th scope="col" className="pb-3 text-xs font-medium text-text-secondary uppercase">
                      Due Date
                    </th>
                    <th scope="col" className="pb-3 text-xs font-medium text-text-secondary uppercase text-right">
                      Amount
                    </th>
                    <th scope="col" className="pb-3 text-xs font-medium text-text-secondary uppercase">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {invoices.map((invoice) => (
                    <tr
                      key={invoice.id}
                      className="hover:bg-surface/50 transition-colors"
                    >
                      <td className="py-4">
                        <Link
                          href={`/invoices/${invoice.id}`}
                          className="flex items-center gap-2 group"
                        >
                          <FileText
                            className="h-4 w-4 text-text-muted"
                            aria-hidden
                          />
                          <span className="font-mono text-sm text-text-primary group-hover:text-accent-primary">
                            {invoice.document_number}
                          </span>
                          {invoice.document_type !== "SALES_INVOICE" ? (
                            <span className="px-1.5 py-0.5 rounded-sm text-[10px] font-medium uppercase tracking-wide bg-surface text-text-secondary border border-border">
                              {invoice.document_type.replace(/_/g, " ").toLowerCase()}
                            </span>
                          ) : null}
                        </Link>
                      </td>
                      <td className="py-4">
                        <span className="text-sm text-text-secondary">
                          {invoice.contact_name}
                        </span>
                      </td>
                      <td className="py-4">
                        <span className="text-sm font-mono text-text-secondary">
                          {invoice.issue_date}
                        </span>
                      </td>
                      <td className="py-4">
                        <span className="text-sm font-mono text-text-secondary">
                          {invoice.due_date}
                        </span>
                      </td>
                      <td className="py-4 text-right">
                        <span className="text-sm font-mono font-medium text-text-primary tabular-nums">
                          {invoice.currency} {formatAmount(invoice.total_incl)}
                        </span>
                      </td>
                      <td className="py-4">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-sm text-xs font-medium ${getStatusBadgeClass(
                            invoice.status
                          )}`}
                        >
                          {invoice.status_display || invoice.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* P26: the shared page control — offset math, the truthful
          "Showing x–y of z" live region, boundary-disabled buttons. */}
      {data && data.count > 0 && (
        <TablePagination
          offset={offset}
          limit={INVOICES_PAGE_SIZE}
          count={data.count}
          onPageChange={setOffset}
          disabled={isFetching}
        />
      )}
    </div>
  );
}
