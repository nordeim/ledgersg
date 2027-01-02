/**
 * P319/D (r3's M-03, the UI-flow closure) — the four new dialogs'
 * component tests: the F7 request (the evidence-trail reason), the
 * deadline extension (the auditor exception), the retained-asset
 * schedule (the add/delete pair + the row classes), and the
 * declare-final declarations (the three explicit declarations). Each
 * mirrors the sibling dialogs' own contract tests.
 */

import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { F7RequestDialog } from "../f7-request-dialog";
import { F7DeadlineDialog } from "../f7-deadline-dialog";
import { RetainedAssetsDialog } from "../retained-assets-dialog";
import { DeclareFinalDialog } from "../declare-final-dialog";

describe("F7RequestDialog (P319/D — the F7 request's evidence trail)", () => {
  it("refuses the submit until the reason is entered (the evidence is mandatory)", () => {
    render(
      <F7RequestDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        periodStart="2026-01-01"
        periodEnd="2026-01-31"
        onSubmit={() => {}}
      />
    );
    const submit = screen.getByTestId("f7-request-submit");
    expect((submit as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(screen.getByTestId("f7-request-reason"), {
      target: { value: "Box 5 mis-stated the quarter's purchases" },
    });
    return waitFor(() =>
      expect((screen.getByTestId("f7-request-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
  });

  it("submits the payload in the request-f7 API's own shape (the reason alone)", async () => {
    const onSubmit = vi.fn();
    render(
      <F7RequestDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        periodStart="2026-01-01"
        periodEnd="2026-01-31"
        onSubmit={onSubmit}
      />
    );
    fireEvent.change(screen.getByTestId("f7-request-reason"), {
      target: { value: "the Box 5 figure mis-stated the quarter" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("f7-request-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
    fireEvent.click(screen.getByTestId("f7-request-submit"));
    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1));
    expect(onSubmit).toHaveBeenCalledWith({
      reason: "the Box 5 figure mis-stated the quarter",
    });
  });
});

describe("F7DeadlineDialog (P319/D — the auditor exception's evidence)", () => {
  it("refuses the submit until the date + the >= 10-char evidence are present", async () => {
    render(
      <F7DeadlineDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        currentDeadline="2026-02-14"
        onSubmit={() => {}}
      />
    );
    const submit = screen.getByTestId("f7-deadline-submit");
    expect((submit as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(screen.getByTestId("f7-deadline-date"), {
      target: { value: "2026-03-15" },
    });
    fireEvent.change(screen.getByTestId("f7-deadline-reason"), {
      target: { value: "too short" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("f7-deadline-submit") as HTMLButtonElement).disabled).toBe(
        true
      )
    );
    fireEvent.change(screen.getByTestId("f7-deadline-reason"), {
      target: { value: "ref F7-2026-0417, the officer granted +30 days" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("f7-deadline-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
  });

  it("submits the new deadline + the correspondence evidence", async () => {
    const onSubmit = vi.fn();
    render(
      <F7DeadlineDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        currentDeadline="2026-02-14"
        onSubmit={onSubmit}
      />
    );
    fireEvent.change(screen.getByTestId("f7-deadline-date"), {
      target: { value: "2026-03-15" },
    });
    fireEvent.change(screen.getByTestId("f7-deadline-reason"), {
      target: { value: "ref F7-2026-0417, the officer granted +30 days" },
    });
    await waitFor(() =>
      expect((screen.getByTestId("f7-deadline-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
    fireEvent.click(screen.getByTestId("f7-deadline-submit"));
    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1));
    expect(onSubmit).toHaveBeenCalledWith({
      new_deadline: "2026-03-15",
      reason: "ref F7-2026-0417, the officer granted +30 days",
    });
  });
});

describe("RetainedAssetsDialog (P319/D — the F8 schedule's own surface)", () => {
  it("renders the schedule rows with their classes + the add-row form", () => {
    render(
      <RetainedAssetsDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        schedule={[
          {
            id: "33333333-3333-3333-3333-333333333333",
            description: "Office equipment retained",
            open_market_value: "10500.00",
            input_tax_claimed: true,
            going_concern_transfer: false,
            acquired_as_going_concern: false,
            source_document_ref: "FA-2026-0031",
          },
        ]}
        periodStart="2026-01-01"
        periodEnd="2026-03-31"
        onAdd={() => {}}
        onRemove={() => {}}
      />
    );
    expect(screen.getByText("Office equipment retained")).toBeTruthy();
    expect(screen.getByText(/FA-2026-0031/)).toBeTruthy();
    expect(screen.getByText(/10,500\.00/)).toBeTruthy();
    expect(screen.getByText(/input tax claimed/)).toBeTruthy();
    expect(screen.getByTestId("asset-description")).toBeTruthy();
    expect(screen.getByTestId("asset-omv")).toBeTruthy();
  });

  it("renders the honest empty state when the schedule carries no rows", () => {
    render(
      <RetainedAssetsDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        schedule={[]}
        periodStart="2026-01-01"
        periodEnd="2026-03-31"
        onAdd={() => {}}
        onRemove={() => {}}
      />
    );
    expect(screen.getByTestId("retained-assets-empty")).toBeTruthy();
  });

  it("submits one row in the retained-assets API's own shape", async () => {
    const onAdd = vi.fn();
    render(
      <RetainedAssetsDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        schedule={[]}
        periodStart="2026-01-01"
        periodEnd="2026-03-31"
        onAdd={onAdd}
        onRemove={() => {}}
      />
    );
    fireEvent.change(screen.getByTestId("asset-description"), {
      target: { value: "Shop fittings retained" },
    });
    fireEvent.change(screen.getByTestId("asset-omv"), {
      target: { value: "8000.00" },
    });
    fireEvent.click(screen.getByTestId("asset-input_tax_claimed"));
    await waitFor(() =>
      expect((screen.getByTestId("asset-add-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
    fireEvent.click(screen.getByTestId("asset-add-submit"));
    await waitFor(() => expect(onAdd).toHaveBeenCalledTimes(1));
    expect(onAdd).toHaveBeenCalledWith(
      expect.objectContaining({
        description: "Shop fittings retained",
        open_market_value: "8000.00",
        input_tax_claimed: true,
        going_concern_transfer: false,
        acquired_as_going_concern: false,
        source_document_ref: "",
      })
    );
  });

  it("removes a row through the row's own delete action (the staleness disclosure)", async () => {
    const onRemove = vi.fn();
    render(
      <RetainedAssetsDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        schedule={[
          {
            id: "33333333-3333-3333-3333-333333333333",
            description: "Office equipment retained",
            open_market_value: "10500.00",
            input_tax_claimed: true,
            going_concern_transfer: false,
            acquired_as_going_concern: false,
            source_document_ref: "",
          },
        ]}
        periodStart="2026-01-01"
        periodEnd="2026-03-31"
        onAdd={() => {}}
        onRemove={onRemove}
      />
    );
    fireEvent.click(
      screen.getByRole("button", {
        name: /remove the retained asset office equipment retained/i,
      })
    );
    await waitFor(() => expect(onRemove).toHaveBeenCalledWith("33333333-3333-3333-3333-333333333333"));
  });
});

describe("DeclareFinalDialog (P319/D — the three explicit declarations)", () => {
  // P347 (12-29_2 L-03b's live half): the test is async + ends with the
  // p333 settle-flush — react-hook-form's zodResolver validates at mount
  // and flips isValid in a microtask AFTER a sync test body returns (the
  // escaped update was the file's one act() warning; the p328/p329 half
  // of the finding was already closed by P330/Wave E3).
  it("pre-fills from the stored declaration echo when present", async () => {
    render(
      <DeclareFinalDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        declared={{
          retained_assets_total_omv: "20500.00",
          retained_assets_none: false,
          going_concern_exception: true,
        }}
        onSubmit={() => {}}
      />
    );
    expect(
      (screen.getByTestId("declare-total-omv") as HTMLInputElement).value
    ).toBe("20500.00");
    expect(
      (screen.getByTestId("declare-gc-exception") as HTMLInputElement).checked
    ).toBe(true);
    expect(
      (screen.getByTestId("declare-none") as HTMLInputElement).checked
    ).toBe(false);
    // P347: let the mount-time isValid flip land inside act (the p333
    // amend-refusal-feedback settle idiom).
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 0));
    });
  });

  it("submits the three declarations in the declare-final API's own shape", async () => {
    const onSubmit = vi.fn();
    render(
      <DeclareFinalDialog
        open={true}
        onOpenChange={() => {}}
        isPending={false}
        declared={null}
        onSubmit={onSubmit}
      />
    );
    fireEvent.change(screen.getByTestId("declare-total-omv"), {
      target: { value: "0.00" },
    });
    fireEvent.click(screen.getByTestId("declare-none"));
    await waitFor(() =>
      expect((screen.getByTestId("declare-final-submit") as HTMLButtonElement).disabled).toBe(
        false
      )
    );
    fireEvent.click(screen.getByTestId("declare-final-submit"));
    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1));
    expect(onSubmit).toHaveBeenCalledWith({
      retained_assets_total_omv: "0.00",
      retained_assets_none: true,
      going_concern_exception: false,
    });
  });
});
