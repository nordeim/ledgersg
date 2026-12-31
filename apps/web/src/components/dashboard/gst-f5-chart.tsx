"use client";

import * as React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";

// Brutalist color palette for charts
const CHART_COLORS = {
  primary: "#00E585",
  secondary: "#D4A373",
  alert: "#FF3333",
  warning: "#FFB347",
  muted: "#666666",
};

// P336/E4: the chart box's fixed height — mirrors the wrapper's `h-[200px]`
// below (the class stays a literal; Tailwind's scanner cannot see a
// template string). It seeds recharts' pre-measurement render.
const CHART_BOX_HEIGHT = 200;
const INITIAL_DIMENSION = { width: -1, height: CHART_BOX_HEIGHT };

// GST F5 Box data structure
interface F5BoxData {
  box: string;
  label: string;
  value: number;
  color: string;
}

interface GSTF5ChartProps {
  /** The real Net GST (Box 8) from the dashboard metrics. */
  gstPayable: string;
}

// P12/A-6: hoisted out of the component — a component defined during render
// remounts its subtree on every parent render (react-hooks/static-components).
const CustomTooltip = ({
  active,
  payload,
}: {
  active?: boolean;
  payload?: Array<{ payload: F5BoxData }>;
}) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    return (
      <Card className="border-border bg-carbon p-3 rounded-sm shadow-none border">
        <p className="font-mono text-xs text-text-secondary">{data.label}</p>
        <p className="font-mono text-lg text-accent-primary">
          S$ {data.value.toLocaleString()}
        </p>
      </Card>
    );
  }
  return null;
};

export function GSTF5Chart({ gstPayable }: GSTF5ChartProps) {
  const [showTable, setShowTable] = React.useState(false);

  // P9/D-2: only real data renders. The pre-P9 chart hardcoded Box 1
  // (150,000) / Box 2 (25,000) and defaulted output/input tax
  // (15,000 / 2,550) — invented figures on a compliance-facing chart.
  // The dashboard payload carries Net GST only; the per-box F5 detail
  // lives in Reports → GST F5 (real returns with real boxes).
  const net = parseFloat(gstPayable.replace(/,/g, ""));
  const chartData: F5BoxData[] = [
    {
      box: "Box 8",
      label: "Net GST",
      value: Number.isFinite(net) ? net : 0,
      color: net < 0 ? CHART_COLORS.primary : CHART_COLORS.alert,
    },
  ];

  return (
    <div className="space-y-4">
      {/* Chart Toggle for Accessibility */}
      <div className="flex justify-end">
        <button
          onClick={() => setShowTable(!showTable)}
          className="text-xs text-text-secondary hover:text-accent-primary underline"
          aria-label={showTable ? "Show chart view" : "Show data table view"}
        >
          {showTable ? "Show Chart" : "Show Data Table"}
        </button>
      </div>

      {showTable ? (
        /* Accessible Data Table Alternative */
        <div
          role="table"
          aria-label="GST F5 Return Breakdown"
          className="border border-border rounded-sm"
        >
          {/* P20/FE-M4: a real ARIA row owning the columnheader cells —
              the old rowheader-as-container is an invalid owned structure
              (ARIA requires table > row > columnheader); browsers pruned
              it, defeating the accessible-table fallback. */}
          <div role="row" className="grid grid-cols-3 border-b border-border bg-surface text-xs font-medium text-text-secondary">
            <div role="columnheader" className="p-2 border-r border-border">Box</div>
            <div role="columnheader" className="p-2 border-r border-border">Description</div>
            <div role="columnheader" className="p-2 text-right">Amount</div>
          </div>
          {chartData.map((row) => (
            <div
              key={row.box}
              role="row"
              className="grid grid-cols-3 border-b border-border last:border-0 text-sm"
            >
              <div role="cell" className="p-2 border-r border-border font-mono text-text-primary">
                {row.box}
              </div>
              <div role="cell" className="p-2 border-r border-border text-text-secondary">
                {row.label}
              </div>
              <div
                role="cell"
                className={cn(
                  "p-2 text-right font-mono",
                  row.box === "Box 8" ? "text-alert font-bold" : "text-text-primary"
                )}
              >
                S$ {row.value.toLocaleString(undefined, { minimumFractionDigits: 2 })}
              </div>
            </div>
          ))}
        </div>
      ) : (
        /* Visual Chart */
        <div className="h-[200px] w-full">
          <ResponsiveContainer
            width="100%"
            height="100%"
            // P336/E4: recharts' ResponsiveContainer renders ONCE with its
            // `initialDimension` sentinel ({ width: -1, height: -1 }) BEFORE
            // its ResizeObserver measures the wrapper, and warns on any
            // non-positive size — so every mount logged "The width(-1) and
            // height(-1) of chart should be greater than 0" although the box
            // was sized (422x200 at 1280x800, measured in Chromium). The box
            // height is a known constant, so seeding it satisfies the check
            // truthfully. The width stays the sentinel: the provider renders
            // null until BOTH dimensions are positive, so nothing paints at
            // a guessed size — the chart still waits for the real measure.
            initialDimension={INITIAL_DIMENSION}
          >
            <BarChart
              data={chartData}
              margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
            >
              <XAxis
                dataKey="box"
                tick={{
                  fill: "#A0A0A0",
                  fontSize: 10,
                  fontFamily: "JetBrains Mono",
                }}
                axisLine={{ stroke: "#2A2A2A" }}
                tickLine={{ stroke: "#2A2A2A" }}
              />
              <YAxis
                tick={{
                  fill: "#A0A0A0",
                  fontSize: 10,
                  fontFamily: "JetBrains Mono",
                }}
                axisLine={{ stroke: "#2A2A2A" }}
                tickLine={{ stroke: "#2A2A2A" }}
                tickFormatter={(value: number) =>
                  value >= 1000 ? `S$${(value / 1000).toFixed(0)}k` : `S$${value}`
                }
              />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="value" radius={[0, 0, 0, 0]}>
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Screen Reader Summary */}
      <div className="sr-only" aria-live="polite">
        GST F5: Box 8 Net GST Payable S${gstPayable}. The per-box breakdown
        (Boxes 1-14) is available in Reports, GST F5.
      </div>
    </div>
  );
}
