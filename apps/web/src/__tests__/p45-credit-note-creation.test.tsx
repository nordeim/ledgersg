/**
 * P45/FE-P45-M1: the credit-note creation UI — the follow-through of the
 * void dialog's own instruction.
 *
 * The gap (live-proven by the app's own copy): the invoice detail's void
 * dialog tells every paid-invoice user "paid invoices require a credit
 * note instead" (the P8/G-3 remediation posture), but NO UI surface
 * creates one — the backend's POST contract (P14/H-4 same-contact +
 * P18/BE-M2/M6 locked cumulative cap) has no producer in the app. This
 * spec pins the shipped surface:
 *
 *   - the payload builder maps the form + the original invoice to the
 *     POST contract exactly (document_type SALES_CREDIT_NOTE, the
 *     ORIGINAL's contact id, related_document_id, the mapped lines, no
 *     due_date — the service derives it);
 *   - the remaining-creditable arithmetic mirrors the backend's cap
 *     (the original total_incl − the sum of the non-VOID existing CNs'
 *     total_incl — the same sum the locked backend check performs);
 *   - the form renders the original's context with the contact LOCKED
 *     (the same-contact rule makes a picker a guaranteed 400), warns
 *     when the entered total exceeds the remaining creditable (the
 *     advisory display; the backend's locked cap stays the authority),
 *     and submits through useCreateCreditNote with the correct payload.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {
  buildCreditNotePayload,
  remainingCreditable,
} from "@/lib/invoice-submit";
import { CreditNoteForm } from "@/app/(dashboard)/invoices/[id]/credit-note/credit-note-form";
import { useInvoice, useInvoices, useCreateCreditNote } from "@/hooks/use-invoices";
import { useTaxCodes } from "@/hooks/use-tax-codes";
import { useRevenueAccounts } from "@/hooks/use-accounts";
import type { Invoice, TaxCode } from "@/shared/schemas/invoice";
import type { InvoiceDetail } from "@/hooks/use-invoices";

vi.mock("@/hooks/use-invoices", () => ({
  useInvoice: vi.fn(),
  useInvoices: vi.fn(),
  useCreateCreditNote: vi.fn(),
}));
vi.mock("@/hooks/use-tax-codes", () => ({
  useTaxCodes: vi.fn(),
}));
vi.mock("@/hooks/use-accounts", () => ({
  useRevenueAccounts: vi.fn(),
}));
vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: {
      id: "org-1",
      name: "Test Org",
      gst_registered: true,
    },
    isLoading: false,
  }),
}));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

const ORIGINAL: InvoiceDetail = {
  id: "11111111-1111-4111-8111-111111111111",
  document_type: "SALES_INVOICE",
  document_number: "INV-000101",
  contact: {
    id: "22222222-2222-4222-8222-222222222222",
    name: "Demo Trading Pte Ltd",
    contact_type: "CUSTOMER",
    is_customer: true,
    is_supplier: false,
    email: "ap@demotrading.example.sg",
    phone: "",
    is_active: true,
    city: "Singapore",
    country: "SG",
  },
  issue_date: "2026-01-01",
  tax_point_date: "2026-01-01",
  due_date: "2026-01-31",
  reference: "",
  notes: "",
  status: "APPROVED",
  lines: [],
  total_excl: "1000.0000",
  gst_total: "90.0000",
  total_incl: "1090.0000",
  currency: "SGD",
  amount_paid: "0.0000",
  amount_due: "1090.0000",
  journal_entry_id: null,
  peppol_status: "NOT_REQUIRED",
  approved_at: "2026-01-02T00:00:00Z",
  voided_at: null,
  status_history: [],
  related_document: null,
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-02T00:00:00Z",
};

const EXISTING_CNS = {
  results: [
    {
      id: "33333333-3333-4333-8333-333333333333",
      document_type: "SALES_CREDIT_NOTE",
      document_number: "CN-000009",
      contact_id: "22222222-2222-4222-8222-222222222222",
      contact_name: "Demo Trading Pte Ltd",
      issue_date: "2026-02-01",
      due_date: "2026-03-03",
      status: "APPROVED",
      status_display: "Approved",
      total_incl: "90.0000",
      currency: "SGD",
      amount_paid: "0.0000",
      amount_due: "90.0000",
      related_document_id: "11111111-1111-4111-8111-111111111111",
    },
    // a VOID credit note — excluded from the cap by the backend's rule
    {
      id: "44444444-4444-4444-8444-444444444444",
      document_type: "SALES_CREDIT_NOTE",
      document_number: "CN-000010",
      contact_id: "22222222-2222-4222-8222-222222222222",
      contact_name: "Demo Trading Pte Ltd",
      issue_date: "2026-02-10",
      due_date: "2026-03-12",
      status: "VOID",
      status_display: "Void",
      total_incl: "50.0000",
      currency: "SGD",
      amount_paid: "0.0000",
      amount_due: "0.0000",
      related_document_id: "11111111-1111-4111-8111-111111111111",
    },
  ],
  count: 2,
};

const TAX_CODES = [
  { id: "t-sr", code: "SR" as TaxCode, rate: "0.09", display_name: "Standard Rate (9%)" },
];
const ACCOUNTS = [{ id: "a-4000", code: "4000", name: "Service Revenue" }];

const A_FORM: Invoice = {
  invoice_number: "INV-local",
  uuid: "u-1",
  issue_date: "2026-03-01",
  due_date: "2026-03-31",
  customer: {
    id: "22222222-2222-4222-8222-222222222222",
    name: "Demo Trading Pte Ltd",
    is_peppol_enabled: false,
  },
  lines: [
    {
      id: "l-1",
      description: "Correction — returned item",
      account_id: "a-4000",
      quantity: "1.0000",
      unit_price: "100.0000",
      discount_pct: "0.00",
      tax_code: "SR",
      line_subtotal: "100.0000",
      gst_amount: "9.0000",
      line_total: "109.0000",
      is_bcrs_deposit: false,
    },
  ],
  subtotal: "100.0000",
  gst_rate: "0.09",
  gst_amount: "9.0000",
  bcrs_deposit_total: "0.0000",
  total_amount: "109.0000",
  status: "DRAFT",
  peppol_status: "NOT_REQUIRED",
  notes: "P45 spec",
  reference: "",
  terms: "",
  // P204: the schema's additive supply_class (the ordinary supply)
  supply_class: "STANDARD",
};

describe("P45 — the credit-note creation UI (the follow-through)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useInvoice).mockReturnValue({
      data: ORIGINAL,
      isLoading: false,
    } as unknown as ReturnType<typeof useInvoice>);
    vi.mocked(useInvoices).mockReturnValue({
      data: EXISTING_CNS,
      isLoading: false,
    } as unknown as ReturnType<typeof useInvoices>);
    vi.mocked(useTaxCodes).mockReturnValue({
      data: TAX_CODES,
    } as unknown as ReturnType<typeof useTaxCodes>);
    vi.mocked(useRevenueAccounts).mockReturnValue({
      data: ACCOUNTS,
    } as unknown as ReturnType<typeof useRevenueAccounts>);
    vi.mocked(useCreateCreditNote).mockReturnValue({
      mutateAsync: vi.fn().mockResolvedValue({ id: "d-new-cn", document_number: "CN-000011" }),
      isPending: false,
    } as unknown as ReturnType<typeof useCreateCreditNote>);
  });

  it("(i) buildCreditNotePayload maps the form + the original to the POST contract exactly", () => {
    const taxCodeIdByCode = new Map<TaxCode, string>([["SR", "t-sr"]]);

    const payload = buildCreditNotePayload(
      A_FORM,
      { id: ORIGINAL.id, contact: { id: ORIGINAL.contact.id } },
      taxCodeIdByCode
    );

    expect(payload.document_type).toBe("SALES_CREDIT_NOTE");
    expect(payload.contact_id).toBe(ORIGINAL.contact.id);
    expect(payload.related_document_id).toBe(ORIGINAL.id);
    expect(payload.issue_date).toBe(A_FORM.issue_date);
    // no due_date key — the service derives it from the contact's terms
    expect(Object.keys(payload)).not.toContain("due_date");
    expect(payload.lines).toHaveLength(1);
    expect(payload.lines[0]).toEqual({
      account_id: "a-4000",
      description: "Correction — returned item",
      quantity: "1.0000",
      unit_price: "100.0000",
      discount_pct: "0.00",
      tax_code_id: "t-sr",
      is_bcrs_deposit: false,
    });
  });

  it("(ii) remainingCreditable mirrors the backend's cap arithmetic (VOID CNs excluded)", () => {
    // 1090.00 − 90.00 (the APPROVED CN only; the VOID CN excluded) = 1000.00
    const remaining = remainingCreditable(
      ORIGINAL.total_incl,
      EXISTING_CNS.results
    );
    expect(remaining).toBe("1000.0000");

    // no existing CNs: the full original total is creditable
    expect(remainingCreditable("1090.0000", [])).toBe("1090.0000");
  });

  it("(iii) the form renders the original invoice's context", async () => {
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });
    expect(screen.getByText(/Demo Trading Pte Ltd/)).toBeInTheDocument();
    expect(screen.getByText(/1,090\.00/)).toBeInTheDocument();
  });

  it("(iv) the form renders NO contact picker — the contact is LOCKED to the original's (the same-contact rule)", async () => {
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });
    // no contact-picker combobox anywhere (its accessible name is the
    // customer label; the line rows' account/tax selects carry their own
    // line-numbered names and do not match)
    expect(screen.queryByRole("combobox", { name: /customer/i })).toBeNull();
    // the remaining creditable display reflects the existing CNs
    expect(screen.getByText(/Remaining creditable/i)).toBeInTheDocument();
  });

  it("(v) the form warns when the entered total exceeds the remaining creditable", async () => {
    const user = userEvent.setup();
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    // enter an amount beyond the remaining 1000.00 (incl. GST):
    // 10 × 200.00 + 9% GST = 2180.00 > 1000.00
    const qty = screen.getByLabelText(/line 1 quantity/i);
    await user.clear(qty);
    await user.type(qty, "10");
    const price = screen.getByLabelText(/line 1 unit price/i);
    await user.clear(price);
    await user.type(price, "200");

    await waitFor(() => {
      expect(
        screen.getByText(/exceeds the remaining creditable/i)
      ).toBeInTheDocument();
    }, { timeout: 4000 });
  });

  it("(vi) the form submits through useCreateCreditNote with the correct payload", async () => {
    const mutateAsync = vi.fn().mockResolvedValue({ id: "d-new-cn", document_number: "CN-000011" });
    vi.mocked(useCreateCreditNote).mockReturnValue({
      mutateAsync,
      isPending: false,
    } as unknown as ReturnType<typeof useCreateCreditNote>);

    const user = userEvent.setup();
    render(<CreditNoteForm originalId={ORIGINAL.id} />);
    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    // fill the line like a real user: description + account + price
    const desc = screen.getByLabelText(/line 1 description/i);
    await user.clear(desc);
    await user.type(desc, "Returned goods");
    await user.click(screen.getByRole("combobox", { name: /line 1 account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    const price = screen.getByLabelText(/line 1 unit price/i);
    await user.clear(price);
    await user.type(price, "100");

    fireEvent.click(screen.getByRole("button", { name: /issue credit note/i }));

    await waitFor(() => {
      expect(mutateAsync).toHaveBeenCalledTimes(1);
    }, { timeout: 4000 });
    const payload = mutateAsync.mock.calls[0][0];
    expect(payload.document_type).toBe("SALES_CREDIT_NOTE");
    expect(payload.contact_id).toBe(ORIGINAL.contact.id);
    expect(payload.related_document_id).toBe(ORIGINAL.id);
    expect(payload.lines).toHaveLength(1);
    expect(payload.lines[0].description).toBe("Returned goods");
  });

  // ---- controls (stay green through the fix) ----

  it("(vii) CONTROL — no cap warning when the entered total is within the remaining creditable (equality allowed — the ≤ cap)", async () => {
    render(<CreditNoteForm originalId={ORIGINAL.id} />);
    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    // 1 × 100.00 + 9% GST = 109.00 ≤ 1000.00 remaining — no warning
    await new Promise((r) => setTimeout(r, 50));
    expect(
      screen.queryByText(/exceeds the remaining creditable/i)
    ).toBeNull();
  });

  it("(viii) CONTROL — an empty-description line surfaces its validation problem and never submits", async () => {
    const mutateAsync = vi.fn();
    vi.mocked(useCreateCreditNote).mockReturnValue({
      mutateAsync,
      isPending: false,
    } as unknown as ReturnType<typeof useCreateCreditNote>);

    const user = userEvent.setup();
    render(<CreditNoteForm originalId={ORIGINAL.id} />);
    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    // fill the account (so ONLY the description gate fires), clear the
    // description, then submit — the schema's own message surfaces
    await user.click(screen.getByRole("combobox", { name: /line 1 account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    const desc = screen.getByLabelText(/line 1 description/i);
    await user.clear(desc);

    fireEvent.click(screen.getByRole("button", { name: /issue credit note/i }));

    await waitFor(() => {
      expect(mutateAsync).not.toHaveBeenCalled();
    });
    expect(
      await screen.findByText(/description required/i)
    ).toBeInTheDocument();
  });
});
