/**
 * P334 / Wave E5 — the FilingDeclarationCard renders the GL lanes'
 * outcomes (report 4's L-13, never ledgered before this wave).
 *
 * The backend's filing declaration carries two ledger lanes —
 * `apportionment_gl` (the Box-7 apportionment posting, and since P330
 * the controlled reduction) and `supersession_reversal` (the F7 path's
 * reversal of the source's adjustment) — each either `posted: true` or
 * `posted: false` with a `skip_reason`. The web read the declaration
 * for its receipt fields only, so a filed return whose ledger adjustment
 * was SKIPPED looked exactly like one whose ledger followed it (the
 * H-06 class the auditors reproduced live: GL 1600 ≠ the filed Box 7,
 * invisible to the filer). Fix: each lane renders its outcome; a
 * non-posted lane is a warning naming the reason.
 */

import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { FilingDeclarationCard, type FilingDeclaration } from "../filing-declaration-card";

const base: FilingDeclaration = {
  filer: "demo@ledgersg.sg",
  filed_at: "2026-12-30T10:00:00Z",
  boxes: {},
  computed_snapshot: {},
  snapshot_sha256: "a".repeat(64),
  filing_reference: "F5-20261230-ABC",
};

describe("FilingDeclarationCard — the GL lanes (P334/E5)", () => {
  it("a skipped apportionment posting renders a warning naming the reason", () => {
    render(
      <FilingDeclarationCard
        declaration={{
          ...base,
          apportionment_gl: { posted: false, skip_reason: "degenerate_direct_pool" },
        }}
      />,
    );
    const lane = screen.getByTestId("filing-lane-apportionment_gl");
    expect(lane).toHaveTextContent(/not posted/i);
    expect(lane).toHaveTextContent(/degenerate_direct_pool/);
    expect(lane).toHaveAttribute("data-posted", "false");
  });

  it("a posted apportionment names the direction and reads as posted", () => {
    render(
      <FilingDeclarationCard
        declaration={{
          ...base,
          apportionment_gl: {
            posted: true,
            entry_date: "2026-12-31",
            entry_id: "11111111-1111-4111-8111-111111111111",
            direction: "reduction",
          },
        }}
      />,
    );
    const lane = screen.getByTestId("filing-lane-apportionment_gl");
    expect(lane).toHaveAttribute("data-posted", "true");
    expect(lane).toHaveTextContent(/posted/i);
    expect(lane).toHaveTextContent(/reduction/);
    expect(lane).not.toHaveTextContent(/not posted/i);
  });

  it("a skipped supersession reversal is surfaced the same way", () => {
    render(
      <FilingDeclarationCard
        declaration={{
          ...base,
          supersession_reversal: { posted: false, skip_reason: "reversal_error" },
        }}
      />,
    );
    const lane = screen.getByTestId("filing-lane-supersession_reversal");
    expect(lane).toHaveTextContent(/not posted/i);
    expect(lane).toHaveTextContent(/reversal_error/);
  });

  // P335/C7: the P334 rows above asserted the lane text and the
  // data-posted flag only — never the list's content model nor the
  // warning that is the card's whole point.
  it("the lanes sit inside their own <dl> — a valid term/definition content model (P335/C7)", () => {
    render(
      <FilingDeclarationCard
        declaration={{
          ...base,
          apportionment_gl: { posted: false, skip_reason: "degenerate_direct_pool" },
        }}
      />,
    );
    const lane = screen.getByTestId("filing-lane-apportionment_gl");
    const list = lane.closest("dl");
    expect(list, "a <dt>/<dd> pair is only valid inside a <dl>").not.toBeNull();
    expect(list).toContainElement(lane.querySelector("dt"));
    expect(list).toContainElement(lane.querySelector("dd"));
  });

  it("the reconcile warning rides a skipped lane and is absent when every lane posted (P335/C7)", () => {
    const skipped = render(
      <FilingDeclarationCard
        declaration={{
          ...base,
          apportionment_gl: { posted: false, skip_reason: "degenerate_direct_pool" },
        }}
      />,
    );
    expect(skipped.getByTestId("filing-lane-warning")).toHaveTextContent(/1600/);
    skipped.unmount();

    render(
      <FilingDeclarationCard
        declaration={{ ...base, apportionment_gl: { posted: true, direction: "reduction" } }}
      />,
    );
    expect(screen.queryByTestId("filing-lane-warning")).not.toBeInTheDocument();
  });

  it("a declaration without the lanes stays byte-identical to the pre-rung receipt", () => {
    render(<FilingDeclarationCard declaration={base} />);
    expect(screen.queryByTestId("filing-lane-apportionment_gl")).not.toBeInTheDocument();
    expect(
      screen.queryByTestId("filing-lane-supersession_reversal")
    ).not.toBeInTheDocument();
    expect(screen.getByTestId("filing-declaration-card")).toBeInTheDocument();
  });
});
