/**
 * Tax Code Hooks - LedgerSG Frontend (P3/D-3)
 *
 * Provides the invoice form with the tax-code rate rows IN FORCE on the
 * document's date — the P2 backend contract
 * (`GET /api/v1/{org}/gst/tax-codes/?effective_on=YYYY-MM-DD`, one row per
 * code, org rows shadowing system rows). The client-side preview then uses
 * the server-resolved rate instead of the hardcoded 9% map, so backdated
 * documents (SR was 8% in 2023) and org-custom rates preview correctly.
 *
 * Fallback contract: when there is no org id or the API is unreachable
 * (backend-less default e2e runs), `data` stays undefined and callers fall
 * back to the static list — green by default.
 */

import { useQuery } from "@tanstack/react-query";
import { api, endpoints } from "@/lib/api-client";
import { TAX_CODES, type TaxCode } from "@/shared/schemas/invoice";

export interface ResolvedTaxCode {
  id: string;
  code: TaxCode;
  name: string;
  rate: string;
  /**
   * P347 (surfacing P346's API flags): the statutory nature of the code.
   * A reverse-charge line is a statutory InvoiceNow exclusion and is
   * excluded from the apportionment numerator/denominator; a residual
   * code rides the apportionment recovery rate. The API has carried
   * both since P346 — the web type now mirrors them so the line row
   * can render the statutory hints (the P86 BCRS pattern).
   */
  is_reverse_charge: boolean;
  is_residual_input_tax: boolean;
}

/** Static fallback mirroring the schema's TAX_CODES with today's rates. */
export const FALLBACK_TAX_CODES: ResolvedTaxCode[] = TAX_CODES.map((code) => ({
  id: code, // no server row behind it — id is the code itself
  code,
  name: code,
  rate:
    code === "SR" || code === "TX" || code === "BL" || code === "RS"
      ? "0.09"
      : "0",
  // P347: the truthful static flags — RS is the reverse-charge sales
  // code; the static list carries no residual (purchase-side) code.
  is_reverse_charge: code === "RS",
  is_residual_input_tax: false,
}));

export function useTaxCodes(orgId: string | null, effectiveOn?: string) {
  return useQuery({
    queryKey: [orgId, "tax-codes", effectiveOn ?? "today"],
    queryFn: async () => {
      const base = endpoints.gst(orgId as string).taxCodes;
      const url = effectiveOn ? `${base}?effective_on=${effectiveOn}` : base;
      const response = await api.get<{
        results: Array<{
          id: string;
          code: string;
          name: string;
          rate: string;
          is_reverse_charge: boolean;
          is_residual_input_tax: boolean;
        }>;
        count: number;
      }>(url);
      // P347: map the statutory flags explicitly (the pre-P347 bare cast
      // dropped them on the floor); the code keeps the historical cast —
      // a live org list can shadow system rows beyond the sales union.
      return response.results.map(
        (row) =>
          ({
            id: row.id,
            code: row.code as TaxCode,
            name: row.name,
            rate: row.rate,
            is_reverse_charge: Boolean(row.is_reverse_charge),
            is_residual_input_tax: Boolean(row.is_residual_input_tax),
          }) as ResolvedTaxCode
      );
    },
    enabled: !!orgId,
    // Rate history is small and date-keyed; a stale list would show the
    // wrong rates for a changed document date.
    staleTime: 0,
  });
}
