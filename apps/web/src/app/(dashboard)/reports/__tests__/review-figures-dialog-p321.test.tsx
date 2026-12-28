/**
 * P321/Wave A — the review-figures dialog's own contract tests (the
 * P319 review-figures capability's UI closure — this session's own A
 * row, the r3-M-03 class on the P319 seam itself: the web app's own
 * statutory notes — the reg-34 note + the LPA hint — reference "the
 * reviewed box-override path" the UI could not perform).
 *
 * The contract (mirrored from the backend's own gates):
 * - the 17 OVERRIDABLE boxes pre-filled with the row's CURRENT values
 *   (the derived 4/8/18/20 never render — the server re-derives them);
 * - the submit stays disabled until >= 1 box CHANGED and the
 *   override_reason passes the >= 10-char evidence gate;
 * - the payload carries ONLY the changed boxes (the delta-certification
 *   semantics — the same snapshot-delta trail the backend records).
 */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ReviewFiguresDialog } from "../review-figures-dialog";

// the detail query rides the hooks module — the dialog's own fetch of
// the row's current boxes (the F5BoxesPanel precedent)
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

const PROPS = {
  open: true,
  onOpenChange: vi.fn(),
  isPending: false,
  orgId: "11111111-1111-1111-1111-111111111111",
  returnId: "22222222-2222-2222-2222-222222222222",
  periodStart: "2026-01-01",
  periodEnd: "2026-01-31",
};

describe("ReviewFiguresDialog (P321 — the reviewer certifies the figures)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("pre-fills the 17 overridable boxes with the row's current values (the derived set never renders)", () => {
    render(<ReviewFiguresDialog {...PROPS} onSubmit={() => {}} />);
    expect(
      (screen.getByTestId("review-figures-box6_output_tax") as HTMLInputElement).value
    ).toBe("900.00");
    expect(
      (screen.getByTestId("review-figures-box1_std_rated_supplies") as HTMLInputElement).value
    ).toBe("10000.00");
    // the derived identities never render — the server re-derives them
    // under the review's own write (the P319 parity)
    expect(screen.queryByTestId("review-figures-box4_total_supplies")).toBeNull();
    expect(screen.queryByTestId("review-figures-box8_net_gst")).toBeNull();
    expect(screen.queryByTestId("review-figures-box18_net_gst_copy")).toBeNull();
    expect(screen.queryByTestId("review-figures-box20_total_tax")).toBeNull();
  });

  it("refuses the submit until a box CHANGED and the reason passes the 10-char evidence gate", async () => {
    render(<ReviewFiguresDialog {...PROPS} onSubmit={() => {}} />);
    const submit = screen.getByTestId("review-figures-submit");
    expect((submit as HTMLButtonElement).disabled).toBe(true);

    // the reason alone (no changed box) never enables the submit
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the correspondence evidence, long enough" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled).toBe(
        true
      )
    );

    // a changed box + a short reason still refuses (the backend's own
    // >= 10-char gate mirrored)
    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "880.00" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "too short" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled).toBe(
        true
      )
    );

    // the changed box + the passing reason enables the submit
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the Box 6 figure per the IRAS statement of account" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
  });

  it("submits ONLY the changed boxes + the reason (the delta-certification payload)", async () => {
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...PROPS} onSubmit={onSubmit} />);
    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "880.00" },
    });
    fireEvent.change(screen.getByTestId("review-figures-box10_tourist_refund"), {
      target: { value: "55.00" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the corrected figures the reviewer certifies" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
    fireEvent.click(screen.getByTestId("review-figures-submit"));
    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1));
    expect(onSubmit).toHaveBeenCalledWith({
      boxes: {
        box6_output_tax: "880.00",
        box10_tourist_refund: "55.00",
      },
      override_reason: "the corrected figures the reviewer certifies",
    });
  });

  it("the cancel lane closes without submitting", async () => {
    const onSubmit = vi.fn();
    const onOpenChange = vi.fn();
    render(
      <ReviewFiguresDialog
        {...PROPS}
        onOpenChange={onOpenChange}
        onSubmit={onSubmit}
      />
    );
    fireEvent.click(screen.getByTestId("review-figures-cancel"));
    expect(onOpenChange).toHaveBeenCalledWith(false);
    expect(onSubmit).not.toHaveBeenCalled();
  });
});
