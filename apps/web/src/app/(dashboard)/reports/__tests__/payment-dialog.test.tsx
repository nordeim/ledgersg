/**
 * P150 / Leg B — the payment panel (the web surface for the P149
 * payment API): the PaymentDialog component tests.
 *
 * The contract (the P149 API's own): a payment date, a positive
 * amount, a reference ≤ 100 chars — POST /gst/returns/{id}/pay/ — the
 * settlement evidence on the FILED statutory record (one-shot; the
 * lifecycle status is never mutated by a payment).
 */
import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { PaymentDialog } from "../payment-dialog";

describe("PaymentDialog (P150/Leg B — the filed return's payment evidence)", () => {
  it("renders the three contract fields with the amount pre-filled from the return's net GST", () => {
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
    expect(screen.getByLabelText(/payment date/i)).toBeTruthy();
    expect(screen.getByLabelText(/amount/i)).toBeTruthy();
    expect(screen.getByLabelText(/reference/i)).toBeTruthy();
    // the amount defaults to the return's net GST (the IRAS bill)
    expect((screen.getByLabelText(/amount/i) as HTMLInputElement).value).toBe(
      "900.00"
    );
  });

  it("refuses the submit until the reference is entered (the evidence's mandatory)", async () => {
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
    const submit = screen.getByRole("button", { name: /record payment/i });
    expect((submit as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(screen.getByLabelText(/reference/i), {
      target: { value: "GIRO-2026-01" },
    });
    await waitFor(
      () => expect((submit as HTMLButtonElement).disabled).toBe(false),
      { timeout: 2000 }
    );
  });

  it("submits the payload in the P149 API's own shape (date + amount + reference)", async () => {
    const onSubmit = vi.fn();
    render(
      <PaymentDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        netGst="900.00"
        periodEnd="2026-01-31"
        onSubmit={onSubmit}
      />
    );
    fireEvent.change(screen.getByLabelText(/amount/i), {
      target: { value: "950.00" },
    });
    fireEvent.change(screen.getByLabelText(/reference/i), {
      target: { value: "GIRO-2026-01" },
    });
    // the async validation gates the submit — await the enablement first
    const submit = screen.getByRole("button", { name: /record payment/i });
    await waitFor(() => expect((submit as HTMLButtonElement).disabled).toBe(false), {
      timeout: 2000,
    });
    // P265 (the act-hygiene wave): the click fires the dialog's
    // submit state synchronously — inside the act scope.
    await act(async () => {
      fireEvent.click(submit);
    });
    await waitFor(() =>
      expect(onSubmit).toHaveBeenCalledWith({
        payment_date: expect.any(String),
        payment_amount: "950.00",
        payment_reference: "GIRO-2026-01",
      })
    );
  });

  it("refuses the non-positive amount at entry (the API's own gate, mirrored)", async () => {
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
    // P265 (the act-hygiene wave): the change events fire the entry
    // gate's state synchronously — inside the act scope.
    await act(async () => {
      fireEvent.change(screen.getByLabelText(/amount/i), {
        target: { value: "0" },
      });
      fireEvent.change(screen.getByLabelText(/reference/i), {
        target: { value: "GIRO-2026-01" },
      });
    });
    const submit = screen.getByRole("button", { name: /record payment/i });
    expect((submit as HTMLButtonElement).disabled).toBe(true);
  });
});
