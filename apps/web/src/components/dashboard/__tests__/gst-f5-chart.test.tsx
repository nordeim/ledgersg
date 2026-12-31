/**
 * LEDGERSG GST F5 CHART — the recharts size-warning pin (P336/E4)
 *
 * recharts' ResponsiveContainer renders ONCE with its `initialDimension`
 * sentinel ({ width: -1, height: -1 }) before its ResizeObserver measures
 * the wrapper, and warns on any non-positive size. On the unmodified tree
 * every mount logged "The width(-1) and height(-1) of chart should be
 * greater than 0" in a real browser — although the chart box was sized
 * (422x200 at 1280x800, measured in Chromium).
 *
 * jsdom has no layout engine (the box measures 0x0 and the post-measurement
 * render would warn with a genuine 0x0 — a test-environment artefact, not
 * the browser defect pinned here), so the test gives the chart box its
 * real-browser size before rendering.
 */

import { describe, it, expect, vi, afterEach } from "vitest";
import { render, screen } from "@/__tests__/utils";
import { GSTF5Chart } from "../gst-f5-chart";

const SIZE_WARNING = /of chart should be greater than 0/;

// the chart box as measured in Chromium at 1280x800 (the P336/E4 capture)
const CHART_BOX = {
  width: 422,
  height: 200,
  top: 0,
  left: 0,
  right: 422,
  bottom: 200,
  x: 0,
  y: 0,
  toJSON: () => ({}),
} as DOMRect;

afterEach(() => {
  vi.restoreAllMocks();
});

describe("GSTF5Chart — the recharts size warning (P336/E4)", () => {
  it("mounts without recharts' 'width(-1) and height(-1) of chart' warning", () => {
    vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockReturnValue(
      CHART_BOX
    );
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});

    render(<GSTF5Chart gstPayable="1,000.00" />);

    const sizeWarnings = warn.mock.calls
      .map(([message]) => String(message))
      .filter((message) => SIZE_WARNING.test(message));
    expect(sizeWarnings.map((message) => message.split("\n")[0])).toEqual(
      []
    );
  });

  it("keeps the data-table toggle and the screen-reader summary", () => {
    render(<GSTF5Chart gstPayable="1,000.00" />);

    expect(
      screen.getByRole("button", { name: /show data table view/i })
    ).toBeInTheDocument();
    expect(screen.getByText(/Box 8 Net GST Payable/)).toBeInTheDocument();
  });
});
