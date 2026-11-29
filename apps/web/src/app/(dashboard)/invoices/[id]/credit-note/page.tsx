import { ArrowLeft } from "lucide-react";
import Link from "next/link";

import { CreditNoteForm } from "./credit-note-form";

/**
 * The credit-note creation page (P45/FE-P45-M1) — the route the invoice
 * detail's "Issue credit note" CTA opens. The `{ id }` param is the
 * ORIGINAL invoice's id: a credit note corrects a specific tax invoice
 * (the P14/H-4 contract), so the form's whole identity derives from it.
 */
export default async function NewCreditNotePage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link
          href={`/invoices/${id}`}
          aria-label="Back to the invoice"
          className="inline-flex h-10 w-10 items-center justify-center border border-border text-text-secondary hover:bg-surface"
        >
          <ArrowLeft className="h-4 w-4" />
        </Link>
        <div>
          <h1 className="font-display text-2xl font-bold text-text-primary">
            New Credit Note
          </h1>
          <p className="text-sm text-text-secondary">
            Issue a credit note correcting a specific invoice.
          </p>
        </div>
      </div>
      <CreditNoteForm originalId={id} />
    </div>
  );
}
