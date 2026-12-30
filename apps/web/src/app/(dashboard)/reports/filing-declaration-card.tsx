/**
 * P151 / Leg B — the FilingDeclarationCard: the FILED record's own
 * receipt (audit 2's H-02): the myTax confirmation, the
 * computed-snapshot SHA-256 (the tamper evidence — recomputable by
 * anyone from the declaration's own snapshot), and the
 * overrides/amendments counts. Quiet when there is no declaration
 * (the honest pre-rung state).
 */

export interface FilingDeclaration {
  filer: string;
  filed_at: string;
  boxes: Record<string, string | null>;
  computed_snapshot: Record<string, string | null>;
  snapshot_sha256: string;
  overrides?: Array<{
    box: string;
    computed: string | null;
    filed: string | null;
    reason: string;
    filer: string;
    at: string;
  }>;
  filing_reference: string;
  amendments?: Array<{
    reason: string;
    filer: string | null;
    at: string;
    previous_status: string;
  }>;
  // P334/E5 (report 4's L-13): the two GL lanes the backend threads
  // onto the declaration at filing — each posts, or skips with a reason
  apportionment_gl?: FilingLedgerLane;
  supersession_reversal?: FilingLedgerLane;
}

export interface FilingLedgerLane {
  posted: boolean;
  skip_reason?: string;
  direction?: string | null;
  entry_id?: string;
  entry_date?: string;
}

export function FilingDeclarationCard({
  declaration,
}: {
  declaration: FilingDeclaration | null;
}) {
  if (!declaration) return null;

  const hash = declaration.snapshot_sha256 ?? "";
  const shortHash = hash.length > 16 ? `${hash.slice(0, 8)}…${hash.slice(-8)}` : hash;
  const overrides = declaration.overrides ?? [];
  const amendments = declaration.amendments ?? [];
  // P334/E5: only the lanes the declaration actually carries render
  const lanes = (
    [
      {
        key: "apportionment_gl",
        label: "Box-7 apportionment adjustment",
        lane: declaration.apportionment_gl,
      },
      {
        key: "supersession_reversal",
        label: "F7 supersession reversal",
        lane: declaration.supersession_reversal,
      },
    ] as const
  ).filter((item): item is typeof item & { lane: FilingLedgerLane } => Boolean(item.lane));
  // P176 (audit 1's H-03 residual): a FILED record with NO myTax
  // acknowledgement (a legacy row, or a direct service-construction —
  // the API boundary now refuses new blank references) must never LOOK
  // fully-filed: the display names the missing statutory evidence.
  const confirmed = Boolean(declaration.filing_reference);

  return (
    <div
      data-testid="filing-declaration-card"
      className="rounded-sm border border-border bg-surface/60 px-2 py-1.5 text-xs"
    >
      <p className="font-medium text-text-primary">
        Filing declaration (the filed record&rsquo;s receipt)
      </p>
      <dl className="mt-1 grid grid-cols-1 gap-x-4 gap-y-0.5 text-text-secondary sm:grid-cols-2">
        <div className="flex items-center justify-between gap-2">
          <dt>myTax confirmation</dt>
          <dd
            className="font-mono text-text-primary"
            data-testid="filing-declaration-confirmation"
          >
            {declaration.filing_reference || "—"}
            {!confirmed && (
              <span
                data-testid="filing-unconfirmed-chip"
                title="No myTax acknowledgement was recorded for this filing — the statutory evidence is missing (new filings require it)"
                className="ml-1 rounded-sm border border-alert px-1 text-[10px] uppercase tracking-wide text-alert"
              >
                unconfirmed
              </span>
            )}
          </dd>
        </div>
        <div className="flex items-center justify-between gap-2">
          <dt>Computed-snapshot SHA-256</dt>
          <dd
            className="font-mono text-text-primary"
            title={hash}
            data-testid="filing-declaration-hash"
          >
            {shortHash}
          </dd>
        </div>
        <div className="flex items-center justify-between gap-2">
          <dt>Box overrides</dt>
          <dd className="font-mono text-text-primary">
            {overrides.length === 1
              ? "1 box override"
              : `${overrides.length} box overrides`}
          </dd>
        </div>
        <div className="flex items-center justify-between gap-2">
          <dt>Amendments</dt>
          <dd className="font-mono text-text-primary">
            {amendments.length === 1
              ? "1 amendment"
              : `${amendments.length} amendments`}
          </dd>
        </div>
      </dl>
      <p className="mt-1 text-text-secondary">
        The SHA-256 covers the computed snapshot (the subledger&rsquo;s
        word at filing) — recompute it from the declaration to verify
        the record against your myTax receipt.
      </p>
      {lanes.length > 0 ? (
        <div className="mt-1.5 border-t border-border pt-1.5">
          <p className="font-medium text-text-primary">GST ledger lanes</p>
          {/* P335/C7: term/definition pairs are valid only inside a <dl>
              (or its div children) — the P334 card emitted bare <dt>/<dd>
              in a sibling div. */}
          <dl className="mt-1 space-y-1">
            {lanes.map(({ key, label, lane }) => (
              <div
                key={key}
                data-testid={`filing-lane-${key}`}
                data-posted={lane.posted ? "true" : "false"}
                className="flex flex-wrap items-center justify-between gap-2"
              >
                <dt className="text-text-secondary">{label}</dt>
                <dd
                  className={
                    lane.posted
                      ? "font-mono text-text-primary"
                      : "rounded-sm border border-warning bg-warning/10 px-1.5 py-0.5 font-mono text-warning"
                  }
                >
                  {lane.posted
                    ? `posted${lane.direction ? ` — ${lane.direction}` : ""}`
                    : `not posted — ${lane.skip_reason ?? "unknown reason"}`}
                </dd>
              </div>
            ))}
          </dl>
          {lanes.some(({ lane }) => !lane.posted) ? (
            <p className="text-text-secondary" data-testid="filing-lane-warning">
              A lane that did not post leaves the GST ledger out of step
              with the filed return — reconcile account 1600 against the
              filed Box 7 before relying on the ledger.
            </p>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
