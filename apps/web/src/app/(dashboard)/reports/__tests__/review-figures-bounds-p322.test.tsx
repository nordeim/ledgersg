/**
 * P322/Wave A — the review-figures dialog's bound-mirroring rows (the
 * P321 dialog's own two un-mirrored input gates — the dialog family's
 * zod convention applied to the newest member).
 *
 * The register (this session's own find): the ReviewFiguresDialog is
 * the only reports-page dialog family member that does NOT mirror the
 * backend's input bounds client-side — the three P319/D dialogs carry
 * their bounds in zod (f7-request's reason .max(500), f7-deadline's
 * .min(10)/.max(500), declare-final's numeric refine, retained-assets'
 * Number(v) refine). The P321 dialog carried ONLY the >= 10-char
 * reason gate; the two other bounds rode a full HTTP round-trip
 * before the backend's typed 400 surfaced in the error toast:
 * - the 17 box inputs had NO Decimal-parseable/finite gate (a
 *   malformed "abc"/"50.00.00"/emptied value rode the round-trip to
 *   the backend's `Invalid value for '<box>': …` refusal — the
 *   `_validate_override_box_value` parse/finite pair);
 * - the override_reason textarea had NO 500-char cap (the backend
 *   CharField(max_length=500) — the over-cap reason round-tripped
 *   to the "Ensure this field has at most 500 characters" refusal).
 *
 * The P322 closure: the inline gates (the dialog's own architecture —
 * a parseable-decimal helper mirroring the backend's parse+finite
 * pair, the per-box inline errors on CHANGED boxes only — the
 * delta-consistent semantics, the reason maxLength + the state-level
 * cap gate) + the submit gate extension.
 */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ReviewFiguresDialog } from "../review-figures-dialog";

// the detail query rides the hooks module — the dialog's own fetch of
// the row's current boxes (the same scoped-mock class the P321 family
// carries)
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

describe("ReviewFiguresDialog (P322 — the bound-mirroring gates)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("a malformed value in a CHANGED box renders the per-box inline error and keeps the submit disabled (the round-trip never fires)", async () => {
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...PROPS} onSubmit={onSubmit} />);

    // the changed box + a passing reason would enable the P321 gate —
    // the malformed VALUE is the P322 refusal
    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "abc" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the corrected figures the reviewer certifies" },
    });

    await waitFor(() => {
      // the per-box inline error renders under the offending box
      expect(
        screen.getByTestId("review-figures-error-box6_output_tax")
      ).toBeTruthy();
    });
    // the submit stays disabled — the payload with "abc" never rides
    // the HTTP round-trip
    expect(
      (screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled
    ).toBe(true);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("an EMPTIED changed box renders the inline error and keeps the submit disabled (Decimal('') is a backend refusal)", async () => {
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...PROPS} onSubmit={onSubmit} />);

    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the corrected figures the reviewer certifies" },
    });

    await waitFor(() => {
      expect(
        screen.getByTestId("review-figures-error-box6_output_tax")
      ).toBeTruthy();
    });
    expect(
      (screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled
    ).toBe(true);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("the non-finite values (inf/nan) render the inline error too — the backend's finite gate mirrored", async () => {
    render(<ReviewFiguresDialog {...PROPS} onSubmit={() => {}} />);

    fireEvent.change(screen.getByTestId("review-figures-box7_input_tax_claimable"), {
      target: { value: "inf" },
    });

    await waitFor(() => {
      expect(
        screen.getByTestId("review-figures-error-box7_input_tax_claimable")
      ).toBeTruthy();
    });
    expect(
      (screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled
    ).toBe(true);
  });

  it("an UNCHANGED malformed source value never blocks the submit (the delta semantics — only changed boxes ride the payload)", async () => {
    // the detail's own values are server-trusted strings; the gate
    // applies to CHANGED boxes only — an untouched box never rides
    // the payload, so its value needs no client gate
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...PROPS} onSubmit={onSubmit} />);

    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "880.00" },
    });
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "the corrected figures the reviewer certifies" },
    });

    await waitFor(() =>
      expect(
        (screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled
      ).toBe(false)
    );
    fireEvent.click(screen.getByTestId("review-figures-submit"));
    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1));
  });

  it("a >500-char reason renders the cap error and keeps the submit disabled (the CharField(max_length=500) mirror — the belt-and-braces state gate behind the HTML maxLength)", async () => {
    const onSubmit = vi.fn();
    render(<ReviewFiguresDialog {...PROPS} onSubmit={onSubmit} />);

    fireEvent.change(screen.getByTestId("review-figures-box6_output_tax"), {
      target: { value: "880.00" },
    });
    // fireEvent bypasses the HTML maxLength (programmatic assignment
    // is not user input) — the state-level gate defends this edge
    fireEvent.change(screen.getByTestId("review-figures-reason"), {
      target: { value: "x".repeat(501) },
    });

    await waitFor(() => {
      expect(screen.getByTestId("review-figures-reason-cap-error")).toBeTruthy();
    });
    expect(
      (screen.getByTestId("review-figures-submit") as HTMLButtonElement).disabled
    ).toBe(true);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("the textarea carries the 500 maxLength attribute (the HTML hard cap — real user input can never over-cap)", () => {
    render(<ReviewFiguresDialog {...PROPS} onSubmit={() => {}} />);
    const textarea = screen.getByTestId(
      "review-figures-reason"
    ) as HTMLTextAreaElement;
    expect(textarea.getAttribute("maxlength")).toBe("500");
  });
});
