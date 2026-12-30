/**
 * P335 / Wave C1 — the F7 deadline dialog must fit a phone-landscape
 * viewport (the fresh-eyes finding, measured on the real stack).
 *
 * The dialog is 408px tall (448px at 568×320) with `overflow-y: visible`
 * and is centred by translate: at 568×320 its top 64px — the whole title
 * bar including the close button — sat above the viewport, and every
 * other landscape size clipped both ends. Radix locks body scroll while
 * a modal is open, so nothing could bring the clipped content back.
 *
 * jsdom has no layout; the pin is the rendered class contract (the
 * sibling dialogs' own `max-h` + `overflow-y-auto` pattern, in `dvh` for
 * the mobile-viewport case) — the pixel proof is the before/after
 * measurement recorded in the plan and the `p335_*` screenshots.
 */

import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { F7DeadlineDialog } from "@/app/(dashboard)/reports/f7-deadline-dialog";

describe("P335 C1 — the F7 deadline dialog's viewport contract", () => {
  it("the dialog content carries a viewport-bounded max-height and scrolls", () => {
    render(
      <F7DeadlineDialog
        open
        onOpenChange={() => {}}
        isPending={false}
        currentDeadline="2027-01-15"
        onSubmit={() => undefined}
      />
    );
    const dialog = screen.getByTestId("f7-deadline-dialog");
    const classes = dialog.className.split(/\s+/);
    expect(classes).toContain("max-h-[85dvh]");
    expect(classes).toContain("overflow-y-auto");
  });
});
