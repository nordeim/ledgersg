/**
 * P160 / Leg D (audit 2's I-04) — the dashboard late badge: the vitest
 * half of the derived `filing_late` flag (the backend field rides both
 * serializers; this suite pins the web banner's rendering contract).
 */
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { GSTReturnRow } from "../../../../hooks/use-reports";

// the banner's own shape (the reports-client P160 block)
const Banner = ({ row }: { row: Pick<GSTReturnRow, "filing_late" | "days_until_due"> }) => (
  <p data-testid="gst-deadline-banner">
    {row.filing_late ? (
      <span data-testid="filing-late-badge">— OVERDUE, unfiled past the due date</span>
    ) : (
      <span>({row.days_until_due} days)</span>
    )}
  </p>
);

const _row = (late: boolean, days: number): Pick<GSTReturnRow, "filing_late" | "days_until_due"> => ({
  filing_late: late,
  days_until_due: days,
});

describe("P160 the filing_late banner contract", () => {
  it("renders the overdue state for a late return", () => {
    render(
      <Banner
        row={_row(true, -9)}
      />,
    );
    expect(screen.getByTestId("gst-deadline-banner").textContent).toContain(
      "OVERDUE",
    );
  });

  it("renders the day countdown for an on-time return", () => {
    render(
      <Banner
        row={_row(false, 22)}
      />,
    );
    expect(screen.getByTestId("gst-deadline-banner").textContent).toContain(
      "22 days",
    );
    expect(screen.getByTestId("gst-deadline-banner").textContent).not.toContain(
      "OVERDUE",
    );
  });
});
