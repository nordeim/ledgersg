/**
 * P44/FE-P44-M1: the visible-list-is-the-allocator truth — the
 * receive-payment form's URL-prefill allocation guard.
 *
 * The live-proven hazard (session 89, the direct URL surface — the exact
 * chain the P41 CTA retirement and the P43 route fix closed at their
 * producers): the banking deep link
 * /banking/?receive=1&contact=…&document={id}&amount=… seeds an
 * allocation straight into the ReceivePaymentForm's state, bypassing
 * the ONLY surface through which a user can see or edit allocations —
 * the AllocationSection's visible rows (the chosen contact's
 * outstanding SALES_INVOICEs). An allocation against any other document
 * id (a quote, a credit note, another contact's invoice, a settled or
 * draft invoice) never renders anywhere, yet rides the submit payload
 * verbatim. The executed probe: the crafted URL with an APPROVED quote
 * id flipped the quote PAID (amount_paid 10.9000) while its converted
 * invoice stayed un-netted — through an allocation the user never saw.
 *
 * The guard: the visible open-documents list is the only allocator —
 * when the list's own query data arrives, allocation entries whose
 * document_id is not in the visible set are pruned through onChange.
 * One seam covers the non-invoice ids, the non-outstanding ids, the
 * cross-contact stale allocations, and BOTH payment forms (receive +
 * make render the shared section).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { useState } from "react";
import { AllocationSection } from "@/app/(dashboard)/banking/components/allocation-section";
import { useInvoices } from "@/hooks/use-invoices";
import type { PaymentAllocationEntry } from "@/shared/schemas/payment";

vi.mock("@/hooks/use-invoices", () => ({
  useInvoices: vi.fn(),
}));

const CONTACT_A_DOCS = {
  results: [
    {
      id: "d-55555555-5555-4555-8555-555555555555",
      document_type: "SALES_INVOICE",
      document_number: "INV-000041",
      contact_id: "c-1",
      contact_name: "ABC Pte Ltd",
      issue_date: "2026-01-15",
      due_date: "2026-02-14",
      status: "APPROVED",
      status_display: "Approved",
      total_incl: "5400.0000",
      currency: "SGD",
      amount_paid: "400.0000",
      amount_due: "5000.0000",
    },
    {
      id: "d-66666666-6666-4666-8666-666666666666",
      document_type: "SALES_INVOICE",
      document_number: "INV-000042",
      contact_id: "c-1",
      contact_name: "ABC Pte Ltd",
      issue_date: "2026-02-01",
      due_date: "2026-03-03",
      status: "PARTIALLY_PAID",
      status_display: "Partially Paid",
      total_incl: "1090.0000",
      currency: "SGD",
      amount_paid: "90.0000",
      amount_due: "1000.0000",
    },
    // a settled row — in data, never in the visible open set
    {
      id: "d-77777777-7777-4777-8777-777777777777",
      document_type: "SALES_INVOICE",
      document_number: "INV-000043",
      contact_id: "c-1",
      contact_name: "ABC Pte Ltd",
      issue_date: "2026-02-10",
      due_date: "2026-03-10",
      status: "PAID",
      status_display: "Paid",
      total_incl: "100.0000",
      currency: "SGD",
      amount_paid: "100.0000",
      amount_due: "0.0000",
    },
  ],
  count: 3,
};

// contact B's list — a DIFFERENT invoice (the cross-contact class)
const CONTACT_B_DOCS = {
  results: [
    {
      id: "d-99999999-9999-4999-8999-999999999999",
      document_type: "SALES_INVOICE",
      document_number: "INV-000050",
      contact_id: "c-2",
      contact_name: "Marina Pte Ltd",
      issue_date: "2026-03-01",
      due_date: "2026-03-31",
      status: "SENT",
      status_display: "Sent",
      total_incl: "800.0000",
      currency: "SGD",
      amount_paid: "0.0000",
      amount_due: "800.0000",
    },
  ],
  count: 1,
};

/** The live probe's exact prefilled shape: an APPROVED quote id that is
 * not — and can never be — in the receive form's invoice list. */
const QUOTE_ALLOCATION: PaymentAllocationEntry[] = [
  {
    document_id: "d-aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
    allocated_amount: "10.90",
  },
];

const OPEN_INVOICE_ALLOCATION: PaymentAllocationEntry[] = [
  {
    document_id: "d-55555555-5555-4555-8555-555555555555",
    allocated_amount: "5000.00",
  },
];

const PAID_INVOICE_ALLOCATION: PaymentAllocationEntry[] = [
  {
    document_id: "d-77777777-7777-4777-8777-777777777777",
    allocated_amount: "50.00",
  },
];

/** The controlled harness — both real forms store allocations in state
 * and feed each onChange back (onChange={setAllocations}), so the
 * harness reproduces the production contract exactly. */
function Harness({
  initialAllocations,
  contactId = "c-1",
  onPrune,
}: {
  initialAllocations: PaymentAllocationEntry[];
  contactId?: string;
  onPrune: (next: PaymentAllocationEntry[]) => void;
}) {
  const [allocations, setAllocations] = useState(initialAllocations);
  return (
    <AllocationSection
      orgId="org-1"
      contactId={contactId}
      documentType="SALES_INVOICE"
      allocations={allocations}
      onChange={(next) => {
        onPrune(next);
        setAllocations(next);
      }}
    />
  );
}

describe("P44 — the visible-list-is-the-allocator truth (the URL-prefill guard)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(useInvoices).mockReturnValue({
      data: CONTACT_A_DOCS,
      isLoading: false,
    } as unknown as ReturnType<typeof useInvoices>);
  });

  it("(i) prunes a URL-prefilled allocation whose document is not in the fetched set — the live-probe shape (an APPROVED quote id)", async () => {
    const onPrune = vi.fn();
    render(
      <Harness initialAllocations={QUOTE_ALLOCATION} onPrune={onPrune} />
    );

    // the guard fires once the list's own data has arrived: the quote
    // allocation can never appear in the invoice-only list, so it must
    // not ride the submit invisibly — it is pruned.
    await vi.waitFor(() => {
      expect(onPrune).toHaveBeenCalledWith([]);
    });
  });

  it("(ii) prunes an allocation against a settled invoice (in data but never in the visible open set)", async () => {
    const onPrune = vi.fn();
    render(
      <Harness initialAllocations={PAID_INVOICE_ALLOCATION} onPrune={onPrune} />
    );

    await vi.waitFor(() => {
      expect(onPrune).toHaveBeenCalledWith([]);
    });
  });

  it("(iii) the mixed prefill — only the visible outstanding entry survives", async () => {
    const onPrune = vi.fn();
    render(
      <Harness
        initialAllocations={[...OPEN_INVOICE_ALLOCATION, ...QUOTE_ALLOCATION]}
        onPrune={onPrune}
      />
    );

    await vi.waitFor(() => {
      expect(onPrune).toHaveBeenCalledWith(OPEN_INVOICE_ALLOCATION);
    });
    // the dangling entry is gone; the valid one stays visible (number
    // inputs normalise "5000.00" to "5000" on read-back)
    const input = screen.getByLabelText(
      /allocation for INV-000041/i
    ) as HTMLInputElement;
    expect(Number(input.value)).toBe(5000);
  });

  it("(iv) prunes a dangling allocation when the contact has NO open documents (the empty visible set)", async () => {
    vi.mocked(useInvoices).mockReturnValue({
      data: { results: [], count: 0 },
      isLoading: false,
    } as unknown as ReturnType<typeof useInvoices>);
    const onPrune = vi.fn();
    render(
      <Harness initialAllocations={QUOTE_ALLOCATION} onPrune={onPrune} />
    );

    await vi.waitFor(() => {
      expect(onPrune).toHaveBeenCalledWith([]);
    });
  });

  it("(v) the contact switch — the previous contact's allocation is pruned when the new contact's list arrives", async () => {
    vi.mocked(useInvoices).mockImplementation(
      (
        _orgId: string | null | undefined,
        filters?: { contact_id?: string }
      ) =>
        ({
          data: filters?.contact_id === "c-2" ? CONTACT_B_DOCS : CONTACT_A_DOCS,
          isLoading: false,
        }) as unknown as ReturnType<typeof useInvoices>
    );
    const onPrune = vi.fn();
    const { rerender } = render(
      <Harness contactId="c-1" initialAllocations={OPEN_INVOICE_ALLOCATION} onPrune={onPrune} />
    );

    // contact A's allocation is valid against A's list — no prune yet
    // (number inputs normalise "5000.00" to "5000" on read-back)
    expect(
      Number((screen.getByLabelText(/allocation for INV-000041/i) as HTMLInputElement).value)
    ).toBe(5000);

    // switch the picked contact to B: A's invoice is not in B's list —
    // the stale allocation must not ride B's payment invisibly.
    rerender(
      <Harness contactId="c-2" initialAllocations={OPEN_INVOICE_ALLOCATION} onPrune={onPrune} />
    );

    await vi.waitFor(() => {
      expect(onPrune).toHaveBeenCalledWith([]);
    });
  });

  // ---- controls: PASS on the base tree and must stay green ----

  it("(vi) CONTROL — a valid outstanding-invoice prefill survives untouched (the P9/B-3b deep-link UX)", async () => {
    const onPrune = vi.fn();
    render(
      <Harness initialAllocations={OPEN_INVOICE_ALLOCATION} onPrune={onPrune} />
    );

    const input = screen.getByLabelText(
      /allocation for INV-000041/i
    ) as HTMLInputElement;
    // the visible input carries the prefilled amount — the deep-link UX
    // (number inputs normalise "5000.00" to "5000" on read-back)
    expect(Number(input.value)).toBe(5000);
    // and no prune fires: the allocation is exactly what the list shows
    await new Promise((r) => setTimeout(r, 50));
    expect(onPrune).not.toHaveBeenCalled();
  });

  it("(vii) CONTROL — empty allocations never trigger a prune", async () => {
    const onPrune = vi.fn();
    render(<Harness initialAllocations={[]} onPrune={onPrune} />);

    await new Promise((r) => setTimeout(r, 50));
    expect(onPrune).not.toHaveBeenCalled();
  });

  it("(viii) CONTROL — the loading state (data not yet arrived) does not prune (the guard waits for the list's own truth)", async () => {
    vi.mocked(useInvoices).mockReturnValue({
      data: undefined,
      isLoading: true,
    } as unknown as ReturnType<typeof useInvoices>);
    const onPrune = vi.fn();
    render(
      <Harness initialAllocations={QUOTE_ALLOCATION} onPrune={onPrune} />
    );

    await new Promise((r) => setTimeout(r, 50));
    expect(onPrune).not.toHaveBeenCalled();
  });
});
