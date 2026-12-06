/**
 * P46/FE-P46-M2: the CN-form's credit-line pre-copy — the opt-in
 * "Copy lines from {original}" affordance (the P45 register's own
 * "suggested next": the form started with ONE blank line, so a
 * correction that adjusts the original's lines retyped them by hand).
 *
 * The shipped contract:
 *
 *   - the `copyOriginalLines` pure helper maps the ORIGINAL DETAIL's
 *     lines to the form's line model exactly (description, quantity,
 *     unit_price, discount_pct, account_id, tax_code from the detail's
 *     tax_code_code — the schema-default fallback for a null code —,
 *     is_bcrs_deposit; the computed placeholders zeroed: the GST engine
 *     owns the live math);
 *   - the form renders a "Copy lines from INV-xxxxx" button when the
 *     original carries lines (never for a degenerate line-less one);
 *   - clicking it populates the line editor with the original's lines
 *     and the sidebar total updates to the original's total (the live
 *     preview rides the same useWatch path the P45 fix shipped);
 *   - the button DISABLES after the copy — a re-copy would clobber the
 *     user's edits (the remove-line button already covers reduction);
 *   - the empty start stays the default (the P45 safe-start design
 *     carried: one blank line until the user opts in).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { copyOriginalLines } from "@/lib/invoice-submit";
import { CreditNoteForm } from "@/app/(dashboard)/invoices/[id]/credit-note/credit-note-form";
import { useInvoice, useInvoices, useCreateCreditNote } from "@/hooks/use-invoices";
import { useTaxCodes } from "@/hooks/use-tax-codes";
import { useRevenueAccounts } from "@/hooks/use-accounts";
import type { TaxCode } from "@/shared/schemas/invoice";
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

// A 2-line original: 1 × 500.00 + 2 × 250.00 (both SR 9%) →
// 1000.00 excl. + 90.00 GST = 1090.00 incl.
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
  lines: [
    {
      id: "line-1",
      line_number: 1,
      description: "Consulting services",
      account_id: "a-4000",
      account_code: "4000",
      account_name: "Service Revenue",
      quantity: "1.0000",
      unit_price: "500.0000",
      discount_pct: "0.00",
      discount_amount: "0.0000",
      line_amount: "500.0000",
      tax_code_id: "t-sr",
      tax_code_code: "SR",
      tax_rate: "0.0900",
      gst_amount: "45.0000",
      total_amount: "545.0000",
      is_bcrs_deposit: false,
    },
    {
      id: "line-2",
      line_number: 2,
      description: "Training workshop",
      account_id: "a-4000",
      account_code: "4000",
      account_name: "Service Revenue",
      quantity: "2.0000",
      unit_price: "250.0000",
      discount_pct: "5.00",
      discount_amount: "25.0000",
      line_amount: "475.0000",
      tax_code_id: "t-sr",
      tax_code_code: "SR",
      tax_rate: "0.0900",
      gst_amount: "42.7500",
      total_amount: "517.7500",
      is_bcrs_deposit: false,
    },
  ],
  total_excl: "975.0000",
  gst_total: "87.7500",
  total_incl: "1062.7500",
  currency: "SGD",
  amount_paid: "0.0000",
  amount_due: "1062.7500",
  journal_entry_id: null,
  peppol_status: "NOT_REQUIRED",
  approved_at: "2026-01-02T00:00:00Z",
  voided_at: null,
  status_history: [],
  related_document: null,
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-02T00:00:00Z",
};

// No existing credit notes: the remaining creditable is the full total.
const EXISTING_CNS = { results: [], count: 0 };

const TAX_CODES = [
  { id: "t-sr", code: "SR" as TaxCode, rate: "0.09", display_name: "Standard Rate (9%)" },
];
const ACCOUNTS = [{ id: "a-4000", code: "4000", name: "Service Revenue" }];

describe("P46 — the CN-form credit-line pre-copy (the opt-in copy button)", () => {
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

  it("(i) copyOriginalLines maps the original detail's lines to the form's line model exactly", () => {
    const lines = copyOriginalLines(ORIGINAL);

    expect(lines).toHaveLength(2);
    expect(lines[0]).toMatchObject({
      description: "Consulting services",
      quantity: "1",
      unit_price: "500",
      account_id: "a-4000",
      tax_code: "SR",
      is_bcrs_deposit: false,
    });
    expect(lines[0].discount_pct).toBe("0");
    expect(lines[1]).toMatchObject({
      description: "Training workshop",
      quantity: "2",
      unit_price: "250",
      discount_pct: "5",
      account_id: "a-4000",
      tax_code: "SR",
      is_bcrs_deposit: false,
    });
    // the computed placeholders are zeroed — the GST engine owns the
    // live math (the preview recomputes on render, never on copy)
    for (const line of lines) {
      expect(line.line_subtotal).toBe("0.00");
      expect(line.gst_amount).toBe("0.00");
      expect(line.line_total).toBe("0.00");
    }
    // every row gets a fresh id (the form's keying — never the
    // original's line ids)
    expect(lines[0].id).not.toBe("line-1");
    expect(lines[1].id).not.toBe("line-2");
  });

  it("(ii) the form renders the Copy-lines button for an original that carries lines", async () => {
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });
    expect(
      screen.getByRole("button", { name: /copy lines from INV-000101/i })
    ).toBeInTheDocument();
  });

  it("(iii) clicking the button populates the line editor with the original's lines", async () => {
    const user = userEvent.setup();
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    await user.click(
      screen.getByRole("button", { name: /copy lines from INV-000101/i })
    );

    // both of the original's lines landed in the editor
    const desc1 = screen.getByLabelText(/line 1 description/i);
    const desc2 = screen.getByLabelText(/line 2 description/i);
    expect(desc1).toHaveValue("Consulting services");
    expect(desc2).toHaveValue("Training workshop");
    // the form state holds the normalized copy ("500"/"250" — the helper's
    // Decimal.toString() trim); the row's MoneyInput RENDERS it at its own
    // 4-decimal display scale (decimalScale={4} + fixedDecimalScale)
    expect(screen.getByLabelText(/line 1 unit price/i)).toHaveValue("500.0000");
    expect(screen.getByLabelText(/line 2 unit price/i)).toHaveValue("250.0000");
    expect(screen.getByLabelText(/line 2 discount/i)).toHaveValue("5");
  });

  it("(iv) the sidebar total updates to the original's total after the copy", async () => {
    const user = userEvent.setup();
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    await user.click(
      screen.getByRole("button", { name: /copy lines from INV-000101/i })
    );

    // 500 + 2×250×(1−5%) = 975.00 excl. + 87.75 GST = 1062.75 total
    // (the sidebar's toFixed(2) format — no thousands separator)
    await waitFor(() => {
      expect(screen.getByText("1062.75")).toBeInTheDocument();
    });
  });

  it("(v) the button is DISABLED after the copy — a re-copy would clobber the user's edits", async () => {
    const user = userEvent.setup();
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    const copyButton = screen.getByRole("button", {
      name: /copy lines from INV-000101/i,
    });
    await user.click(copyButton);

    await waitFor(() => {
      expect(screen.getByLabelText(/line 1 description/i)).toHaveValue(
        "Consulting services"
      );
    });
    expect(copyButton).toBeDisabled();
  });

  it("(vi) control — the form starts with ONE blank line before any copy (the P45 safe-start design carried)", async () => {
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });

    const desc1 = screen.getByLabelText(/line 1 description/i);
    expect(desc1).toHaveValue("");
    // exactly one line row before the copy (line 2's inputs absent)
    expect(screen.queryByLabelText(/line 2 description/i)).toBeNull();
  });

  it("(vii) control — the button does NOT render for a line-less original (nothing to copy)", async () => {
    vi.mocked(useInvoice).mockReturnValue({
      data: { ...ORIGINAL, lines: [] },
      isLoading: false,
    } as unknown as ReturnType<typeof useInvoice>);
    render(<CreditNoteForm originalId={ORIGINAL.id} />);

    await waitFor(() => {
      expect(screen.getByText("INV-000101")).toBeInTheDocument();
    });
    expect(
      screen.queryByRole("button", { name: /copy lines from/i })
    ).toBeNull();
  });

  it("(viii) the fallback contract — a null tax code falls back to the schema default and empty money strings fall back to zero", () => {
    const lines = copyOriginalLines({
      lines: [
        {
          description: "Foreign legacy line",
          quantity: "",
          unit_price: "",
          discount_pct: "",
          account_id: "a-4000",
          tax_code_code: null,
          is_bcrs_deposit: true,
        },
      ],
    });

    // the null code (foreign/legacy data) → the schema's own default;
    // the empty money strings → zero — the live preview recomputes so
    // the user sees the resulting total immediately
    expect(lines[0]).toMatchObject({
      description: "Foreign legacy line",
      quantity: "0",
      unit_price: "0",
      discount_pct: "0",
      account_id: "a-4000",
      tax_code: "SR",
      is_bcrs_deposit: true,
    });
  });
});
