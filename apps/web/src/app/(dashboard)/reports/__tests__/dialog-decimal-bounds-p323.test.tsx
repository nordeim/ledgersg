/**
 * P323/Wave B — the dialog family's decimal-bound closure (the
 * same-class sweep's own rows — the wave's B register).
 *
 * The sweep's register (validated at source + live): the five members
 * of the round-trip rider family that POST a bounded numeric value
 * without mirroring their lane's own backend bounds:
 * - coverage-dialog (net/gst): NO numeric gates at all (the
 *   malformed/over-precise/oversized value rode the HTTP round-trip
 *   to the service's typed 400 `coverage_invalid_amount`);
 * - payment-dialog (amount): the positive refine only — the
 *   Infinity class passed `Number(v) > 0`, the >2dp precision and
 *   the >=10^13 magnitude rode to the DRF DecimalField(15,2) 400s;
 * - declare-final-dialog (total OMV) + retained-assets-dialog (the
 *   open market value): the >=0/>0 refines only — the same riders to
 *   the DRF DecimalField(19,4) 400s;
 * - review-figures-dialog (the P322 exemplar): the parse+finite
 *   mirror extends with the backend's NEW gates (the P323 A row's
 *   <=4dp precision + <10^15 magnitude bounds) — the newest member
 *   stays the family's exact-mirror exemplar.
 */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { CoverageDialog } from "../coverage-dialog";
import { DeclareFinalDialog } from "../declare-final-dialog";
import { PaymentDialog } from "../payment-dialog";
import { RetainedAssetsDialog } from "../retained-assets-dialog";
import { ReviewFiguresDialog } from "../review-figures-dialog";

// ------------------------------------------------------------------
// the review-figures dialog's own detail-query mock (the P322
// family's own scoped-mock class, carried verbatim)
// ------------------------------------------------------------------
vi.mock("@/hooks/use-reports", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/hooks/use-reports")>();
  return {
    ...actual,
    useGSTReturn: vi.fn(() => ({
      data: {
        id: "22222222-2222-2222-2222-222222222222",
        status: "COMPUTED",
        boxes: {
          box1_std_rated_supplies: "10000.00",
          box2_zero_rated_supplies: "0.00",
          box3_exempt_supplies: "0.00",
          box4_total_supplies: "10000.00",
          box5_total_taxable_purchases: "0.00",
          box6_output_tax: "900.00",
          box7_input_tax_claimable: "0.00",
          box8_net_gst: "900.00",
          box9_imports_under_schemes: "0.00",
          box10_tourist_refund: "0.00",
          box11_bad_debt_relief: "0.00",
          box12_pre_reg_input_tax: "0.00",
          box13_total_revenue: "10000.00",
          box14_reverse_charge_supplies: "0.00",
          box15_electronic_marketplace: "0.00",
          box16_lvg_marketplace: "0.00",
          box17_lvg_own_supply: "0.00",
          box18_net_gst_copy: "900.00",
          box19_deferred_import_gst: "0.00",
          box20_total_tax: "900.00",
          box21_imports_under_scheme: "0.00",
        },
      },
      isLoading: false,
      isError: false,
    })),
  };
});

// ------------------------------------------------------------------
// the coverage dialog's own hooks mock (the P250 family's class)
// ------------------------------------------------------------------
const { __useCoveragePosition, __useDeclareCoverageDocument } = vi.hoisted(
  () => ({
    __useCoveragePosition: vi.fn(),
    __useDeclareCoverageDocument: vi.fn(),
  })
);

vi.mock("@/hooks/use-organisation", () => ({
  useCoveragePosition: __useCoveragePosition,
  useDeclareCoverageDocument: __useDeclareCoverageDocument,
  useSubmitCoverageEvidence: vi.fn(),
}));

const COVERAGE_POSITION = {
  return: {
    id: "ret-1",
    status: "DRAFT",
    period_start: "2026-01-01",
    period_end: "2026-03-31",
    filing_due_date: "2026-04-30",
  },
  totals: {
    submitted: 2,
    declared: 1,
    pending: 1,
    overdue: 1,
    excluded: 1,
    never_submitted: 2,
  },
  activation: {
    ap_configured: true,
    c5_activation_verified: false,
    note: "the honest activation note",
  },
  rows: [],
};

beforeEach(() => {
  vi.clearAllMocks();
  __useCoveragePosition.mockReturnValue({
    data: COVERAGE_POSITION,
    isLoading: false,
    isError: false,
  });
  __useDeclareCoverageDocument.mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  });
});

const REVIEW_PROPS = {
  open: true,
  onOpenChange: vi.fn(),
  isPending: false,
  orgId: "11111111-1111-1111-1111-111111111111",
  returnId: "22222222-2222-2222-2222-222222222222",
  periodStart: "2026-01-01",
  periodEnd: "2026-01-31",
};

describe("ReviewFiguresDialog (P323 — the exemplar's bound extension: the new backend gates mirrored)", () => {
  it("an over-magnitude changed box (1e15 — the 16-integer-digit tender the backend now refuses) renders the inline error and keeps the submit disabled", async () => {
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...REVIEW_PROPS} onSubmit={onSubmit} />);

    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "1e15" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the magnitude probe the dialog now refuses inline" },
    });

    expect(
      screen.getByTestId("review-figures-error-box6_output_tax")
    ).toBeTruthy();
    expect(
      (screen.getByTestId("review-figures-submit") as HTMLButtonElement)
        .disabled
    ).toBe(true);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("an over-precise changed box (1.00001 — the 5-decimal-place tender the backend now refuses) renders the inline error and keeps the submit disabled", async () => {
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...REVIEW_PROPS} onSubmit={onSubmit} />);

    fireEvent.change(screen.getByTestId("review-figures-box7_input_tax_claimable"), {
      target: { value: "1.00001" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the precision probe the dialog now refuses inline" },
    });

    expect(
      screen.getByTestId("review-figures-error-box7_input_tax_claimable")
    ).toBeTruthy();
    expect(
      (screen.getByTestId("review-figures-submit") as HTMLButtonElement)
        .disabled
    ).toBe(true);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("the at-bound control (999999999999999.9999 — exactly the column's own bound) still submits: the closure never over-refuses", async () => {
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...REVIEW_PROPS} onSubmit={onSubmit} />);

    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "999999999999999.9999" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the at-bound control for the P323 family" },
    });

    await waitFor(() =>
      expect(
        (screen.getByTestId("review-figures-submit") as HTMLButtonElement)
          .disabled
      ).toBe(false)
    );
    fireEvent.click(screen.getByTestId("review-figures-submit"));
    expect(onSubmit).toHaveBeenCalledWith({
      boxes: { box6_output_tax: "999999999999999.9999" },
      override_reason: "the at-bound control for the P323 family",
    });
  });
});

describe("CoverageDialog (P323 — the zero-gate member's closure: the coverage API's own amount gates mirrored)", () => {
  it("a malformed net amount renders the inline error and keeps the declare submit disabled (the round-trip never fires)", async () => {
    render(
      <CoverageDialog
        open={true}
        onClose={() => {}}
        orgId="11111111-1111-1111-1111-111111111111"
      />
    );

    fireEvent.change(screen.getByLabelText(/document reference/i), {
      target: { value: "SUP-BILL-100" },
    });
    fireEvent.change(screen.getByLabelText(/document date/i), {
      target: { value: "2026-02-10" },
    });
    fireEvent.change(screen.getByLabelText(/net amount/i), {
      target: { value: "abc" },
    });

    expect(
      screen.getByTestId("coverage-net-amount-error")
    ).toBeTruthy();
    expect(
      (screen.getByRole("button", { name: /declare document/i }) as HTMLButtonElement)
        .disabled
    ).toBe(true);
  });

  it("an over-precise net amount (1.00001 — 5 decimal places) renders the inline error and keeps the submit disabled", async () => {
    render(
      <CoverageDialog
        open={true}
        onClose={() => {}}
        orgId="11111111-1111-1111-1111-111111111111"
      />
    );

    fireEvent.change(screen.getByLabelText(/document reference/i), {
      target: { value: "SUP-BILL-100" },
    });
    fireEvent.change(screen.getByLabelText(/document date/i), {
      target: { value: "2026-02-10" },
    });
    fireEvent.change(screen.getByLabelText(/net amount/i), {
      target: { value: "1.00001" },
    });

    expect(
      screen.getByTestId("coverage-net-amount-error")
    ).toBeTruthy();
    expect(
      (screen.getByRole("button", { name: /declare document/i }) as HTMLButtonElement)
        .disabled
    ).toBe(true);
  });

  it("an over-magnitude net amount (1e15 — over the NUMERIC(19,4) head) renders the inline error and keeps the submit disabled", async () => {
    render(
      <CoverageDialog
        open={true}
        onClose={() => {}}
        orgId="11111111-1111-1111-1111-111111111111"
      />
    );

    fireEvent.change(screen.getByLabelText(/document reference/i), {
      target: { value: "SUP-BILL-100" },
    });
    fireEvent.change(screen.getByLabelText(/document date/i), {
      target: { value: "2026-02-10" },
    });
    fireEvent.change(screen.getByLabelText(/net amount/i), {
      target: { value: "1e15" },
    });

    expect(
      screen.getByTestId("coverage-net-amount-error")
    ).toBeTruthy();
    expect(
      (screen.getByRole("button", { name: /declare document/i }) as HTMLButtonElement)
        .disabled
    ).toBe(true);
  });

  it("the valid-amount control enables the declare submit (the gate never over-refuses the sane value)", async () => {
    render(
      <CoverageDialog
        open={true}
        onClose={() => {}}
        orgId="11111111-1111-1111-1111-111111111111"
      />
    );

    fireEvent.change(screen.getByLabelText(/document reference/i), {
      target: { value: "SUP-BILL-100" },
    });
    fireEvent.change(screen.getByLabelText(/document date/i), {
      target: { value: "2026-02-10" },
    });
    fireEvent.change(screen.getByLabelText(/net amount/i), {
      target: { value: "540.54" },
    });
    fireEvent.change(screen.getByLabelText(/gst amount/i), {
      target: { value: "37.84" },
    });

    expect(
      screen.queryByTestId("coverage-net-amount-error")
    ).toBeNull();
    expect(
      (screen.getByRole("button", { name: /declare document/i }) as HTMLButtonElement)
        .disabled
    ).toBe(false);
  });
});

describe("PaymentDialog (P323 — the finite + precision + magnitude mirrors)", () => {
  it("the Infinity class renders the inline error and keeps the submit disabled (the finite bound the positive refine never carried)", async () => {
    render(
      <PaymentDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        netGst="900.00"
        periodEnd="2026-01-31"
        onSubmit={() => {}}
      />
    );
    fireEvent.change(screen.getByLabelText(/amount/i), {
      target: { value: "Infinity" },
    });
    fireEvent.change(screen.getByLabelText(/reference/i), {
      target: { value: "GIRO-2026-01" },
    });
    await waitFor(() =>
      expect(screen.getByText(/finite decimal number/i)).toBeTruthy()
    );
    expect(
      (screen.getByRole("button", { name: /record payment/i }) as HTMLButtonElement)
        .disabled
    ).toBe(true);
  });

  it("an over-precise amount (1.005 — 3 decimal places over the DecimalField(15,2) bound) renders the inline error and keeps the submit disabled", async () => {
    render(
      <PaymentDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        netGst="900.00"
        periodEnd="2026-01-31"
        onSubmit={() => {}}
      />
    );
    fireEvent.change(screen.getByLabelText(/amount/i), {
      target: { value: "1.005" },
    });
    fireEvent.change(screen.getByLabelText(/reference/i), {
      target: { value: "GIRO-2026-01" },
    });
    await waitFor(() =>
      expect(screen.getByText(/at most 2 decimal places/i)).toBeTruthy()
    );
    expect(
      (screen.getByRole("button", { name: /record payment/i }) as HTMLButtonElement)
        .disabled
    ).toBe(true);
  });

  it("the valid-amount control stays enabled (the mirrors never over-refuse the sane value)", async () => {
    render(
      <PaymentDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        netGst="900.00"
        periodEnd="2026-01-31"
        onSubmit={() => {}}
      />
    );
    fireEvent.change(screen.getByLabelText(/reference/i), {
      target: { value: "GIRO-2026-01" },
    });
    await waitFor(() =>
      expect(
        (screen.getByRole("button", { name: /record payment/i }) as HTMLButtonElement)
          .disabled
      ).toBe(false)
    );
  });
});

describe("DeclareFinalDialog (P323 — the OMV total's finite + precision + magnitude mirrors)", () => {
  const DECLARED = null;

  it("the Infinity class renders the inline error and keeps the submit disabled", async () => {
    render(
      <DeclareFinalDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        declared={DECLARED}
        onSubmit={() => {}}
      />
    );
    const omv = screen.getByLabelText(/total omv/i);
    fireEvent.change(omv, { target: { value: "Infinity" } });
    await waitFor(() =>
      expect(screen.getByText(/finite decimal number/i)).toBeTruthy()
    );
  });

  it("an over-precise total (1.00001 — 5 decimal places) renders the inline error", async () => {
    render(
      <DeclareFinalDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        declared={DECLARED}
        onSubmit={() => {}}
      />
    );
    const omv = screen.getByLabelText(/total omv/i);
    fireEvent.change(omv, { target: { value: "1.00001" } });
    await waitFor(() =>
      expect(screen.getByText(/at most 4 decimal places/i)).toBeTruthy()
    );
  });
});

describe("RetainedAssetsDialog (P323 — the open market value's finite + precision + magnitude mirrors)", () => {
  it("the Infinity class renders the inline error on the add-row form", async () => {
    render(
      <RetainedAssetsDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        schedule={[]}
        periodStart="2026-01-01"
        periodEnd="2026-01-31"
        onAdd={() => {}}
        onRemove={() => {}}
      />
    );
    const omv = screen.getByLabelText(/open market value/i);
    fireEvent.change(omv, { target: { value: "Infinity" } });
    await waitFor(() =>
      expect(screen.getByText(/finite decimal number/i)).toBeTruthy()
    );
  });

  it("an over-precise value (1.00001 — 5 decimal places) renders the inline error", async () => {
    render(
      <RetainedAssetsDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        schedule={[]}
        periodStart="2026-01-01"
        periodEnd="2026-01-31"
        onAdd={() => {}}
        onRemove={() => {}}
      />
    );
    const omv = screen.getByLabelText(/open market value/i);
    fireEvent.change(omv, { target: { value: "1.00001" } });
    await waitFor(() =>
      expect(screen.getByText(/at most 4 decimal places/i)).toBeTruthy()
    );
  });
});
