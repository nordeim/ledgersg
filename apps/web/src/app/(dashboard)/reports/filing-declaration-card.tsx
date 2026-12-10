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
    </div>
  );
}
