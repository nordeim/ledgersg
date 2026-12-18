/**
 * P180 / Leg C(a) — the endpoints-factory completion (the F-2 dilution
 * map: api-client.ts at 68.7% because six factory families plus the
 * banking transaction tail were never called by any test — an
 * object-literal factory only executes when invoked). The rows pin the
 * exact URL strings against the backend's URL table, the same
 * alignment convention the api-client-endpoints family established.
 */

import { describe, expect, it } from "vitest";
import { endpoints } from "../api-client";

const ORG = "org-42";
const ID = "id-7";

describe("endpoints.banking() — the transaction tail", () => {
  const b = endpoints.banking(ORG);

  it("carries the payments trio", () => {
    expect(b.receivePayment).toBe(`/api/v1/${ORG}/banking/payments/receive/`);
    expect(b.makePayment).toBe(`/api/v1/${ORG}/banking/payments/make/`);
    expect(b.allocatePayment(ID)).toBe(`/api/v1/${ORG}/banking/payments/${ID}/allocate/`);
    expect(b.voidPayment(ID)).toBe(`/api/v1/${ORG}/banking/payments/${ID}/void/`);
  });

  it("carries the reconciliation routes", () => {
    expect(b.transactions).toBe(`/api/v1/${ORG}/banking/bank-transactions/`);
    expect(b.transactionImport).toBe(
      `/api/v1/${ORG}/banking/bank-transactions/import/`
    );
    expect(b.transactionReconcile(ID)).toBe(
      `/api/v1/${ORG}/banking/bank-transactions/${ID}/reconcile/`
    );
    expect(b.transactionUnreconcile(ID)).toBe(
      `/api/v1/${ORG}/banking/bank-transactions/${ID}/unreconcile/`
    );
    expect(b.transactionSuggestMatches(ID)).toBe(
      `/api/v1/${ORG}/banking/bank-transactions/${ID}/suggest-matches/`
    );
  });
});

describe("endpoints.accounts() (the chart of accounts)", () => {
  it("carries the list/detail/types triple", () => {
    const a = endpoints.accounts(ORG);
    expect(a.list).toBe(`/api/v1/${ORG}/accounts/`);
    expect(a.detail(ID)).toBe(`/api/v1/${ORG}/accounts/${ID}/`);
    expect(a.types).toBe(`/api/v1/${ORG}/accounts/types/`);
  });
});

describe("endpoints.gst() — the full F5 lifecycle + the monitor", () => {
  const g = endpoints.gst(ORG);

  it("carries the tax-code and calculate routes", () => {
    expect(g.taxCodes).toBe(`/api/v1/${ORG}/gst/tax-codes/`);
    expect(g.calculate).toBe(`/api/v1/${ORG}/gst/calculate/`);
  });

  it("carries the return lifecycle (list/detail/generate/file)", () => {
    expect(g.returns).toBe(`/api/v1/${ORG}/gst/returns/`);
    expect(g.returnDetail(ID)).toBe(`/api/v1/${ORG}/gst/returns/${ID}/`);
    expect(g.returnFile(ID)).toBe(`/api/v1/${ORG}/gst/returns/${ID}/file/`);
  });

  it("carries the F7 proposal + the review/amend/deadlines edges", () => {
    expect(g.f7Proposal(ID)).toBe(`/api/v1/${ORG}/gst/returns/${ID}/f7-proposal/`);
    expect(g.returnReview(ID)).toBe(`/api/v1/${ORG}/gst/returns/${ID}/review/`);
    expect(g.returnAmend(ID)).toBe(`/api/v1/${ORG}/gst/returns/${ID}/amend/`);
    expect(g.returnDeadlines).toBe(`/api/v1/${ORG}/gst/returns/deadlines/`);
  });

  it("carries the turnover monitor pair + the payment rung", () => {
    expect(g.turnoverStatus).toBe(`/api/v1/${ORG}/gst/turnover-status/`);
    expect(g.turnoverSnapshots).toBe(`/api/v1/${ORG}/gst/turnover-snapshots/`);
    expect(g.returnPay(ID)).toBe(`/api/v1/${ORG}/gst/returns/${ID}/pay/`);
  });
});

describe("endpoints.reports()", () => {
  it("carries the financial statements and the aged pair", () => {
    const r = endpoints.reports(ORG);
    expect(r.financial).toBe(`/api/v1/${ORG}/reports/financial/`);
    expect(r.aged).toBe(`/api/v1/${ORG}/reports/aged/`);
  });
});

describe("endpoints.quotes()", () => {
  it("filters the SALES_QUOTE documents and carries the convert route", () => {
    const q = endpoints.quotes(ORG);
    expect(q.list).toBe(`/api/v1/${ORG}/invoicing/documents/?type=SALES_QUOTE`);
    expect(q.convert).toBe(`/api/v1/${ORG}/invoicing/quotes/convert/`);
  });
});

describe("endpoints.fiscal()", () => {
  it("carries the years/periods pair and the close/close/open acts", () => {
    const f = endpoints.fiscal(ORG);
    expect(f.years).toBe(`/api/v1/${ORG}/fiscal-years/`);
    expect(f.periods).toBe(`/api/v1/${ORG}/fiscal-periods/`);
    expect(f.closeYear(ID)).toBe(`/api/v1/${ORG}/fiscal-years/${ID}/close/`);
    expect(f.closePeriod(ID)).toBe(`/api/v1/${ORG}/fiscal-periods/${ID}/close/`);
    expect(f.openPeriod(ID)).toBe(`/api/v1/${ORG}/fiscal-periods/${ID}/open/`);
  });
});

describe("endpoints.peppol()", () => {
  it("carries the transmission log and the settings", () => {
    const p = endpoints.peppol(ORG);
    expect(p.transmissionLog).toBe(`/api/v1/${ORG}/peppol/transmission-log/`);
    expect(p.settings).toBe(`/api/v1/${ORG}/peppol/settings/`);
  });

  // P250: the coverage ledger's member surface (the optional
  // return_id — the per-return position)
  it("carries the invoice-now coverage endpoint with the optional return_id", () => {
    const p = endpoints.peppol(ORG);
    expect(p.invoiceNowCoverage()).toBe(
      `/api/v1/${ORG}/peppol/invoice-now-coverage/`
    );
    expect(p.invoiceNowCoverage("ret-1")).toBe(
      `/api/v1/${ORG}/peppol/invoice-now-coverage/?return_id=ret-1`
    );
  });
});
