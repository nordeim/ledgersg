/**
 * InvoiceLineRow Tests (TDD — P3/D-1 wiring, D-3 server-effective rates)
 *
 * Validates:
 * - the per-line Account select is populated from the org's accounts and
 *   is required for submission (backend `add_line` contract)
 * - the tax-code select renders the SERVER-RESOLVED rows (code + effective
 *   rate) when provided, falling back to the static list otherwise
 * - the preview uses the server rate in force, not the hardcoded 9% map
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import React from "react";
import { screen, waitFor, render } from "@/__tests__/utils";
import userEvent from "@testing-library/user-event";
import { useForm, FormProvider } from "react-hook-form";
import { InvoiceLineRow } from "../invoice-line-row";
import { createEmptyInvoice, type InvoiceInput } from "@/shared/schemas/invoice";
import { FALLBACK_TAX_CODES, type ResolvedTaxCode } from "@/hooks/use-tax-codes";

function TestFormProvider({ children }: { children: React.ReactNode }) {
  const methods = useForm<InvoiceInput>({
    defaultValues: createEmptyInvoice(),
    mode: "onChange",
  });
  return <FormProvider {...methods}>{children}</FormProvider>;
}

const accounts = [
  { id: "acc-4000", code: "4000", name: "Sales Revenue" },
  { id: "acc-4100", code: "4100", name: "Service Revenue" },
];

const serverTaxCodes: ResolvedTaxCode[] = [
  { id: "sr-row", code: "SR", name: "Standard-Rated Supply", rate: "0.0800", is_reverse_charge: false, is_residual_input_tax: false },
  { id: "zr-row", code: "ZR", name: "Zero-Rated Supply", rate: "0.0000", is_reverse_charge: false, is_residual_input_tax: false },
];

function renderLineRow(props: Partial<Parameters<typeof InvoiceLineRow>[0]> = {}) {
  const onRemove = vi.fn();
  const utils = render(
    <TestFormProvider>
      <InvoiceLineRow
        index={0}
        isGSTRegistered={true}
        onRemove={onRemove}
        accounts={accounts}
        taxCodes={serverTaxCodes}
        {...props}
      />
    </TestFormProvider>
  );
  return { ...utils, onRemove };
}

describe("InvoiceLineRow", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the per-line account select populated with the org accounts", async () => {
    renderLineRow();

    const accountSelect = screen.getByRole("combobox", { name: "Line 1 account" });
    expect(accountSelect).toBeInTheDocument();

    const user = userEvent.setup();
    await user.click(accountSelect);
    expect(await screen.findByText("4000 · Sales Revenue")).toBeInTheDocument();
    expect(screen.getByText("4100 · Service Revenue")).toBeInTheDocument();
  });

  it("renders server-resolved tax codes with their effective rates", async () => {
    renderLineRow();

    const taxSelect = screen.getByRole("combobox", { name: "Line 1 tax code" });
    const user = userEvent.setup();
    await user.click(taxSelect);

    // Radix renders the selected label in the trigger AND the option list
    const srOptions = await screen.findAllByText(/SR · 8%/);
    expect(srOptions.length).toBeGreaterThanOrEqual(1);
    expect(await screen.findAllByText(/ZR · 0%/)).toHaveLength(1);
  });

  it("falls back to the static tax-code list when no server rows are provided", async () => {
    renderLineRow({ taxCodes: undefined });

    const taxSelect = screen.getByRole("combobox", { name: "Line 1 tax code" });
    const user = userEvent.setup();
    await user.click(taxSelect);

    const srOptions = await screen.findAllByText("SR");
    expect(srOptions.length).toBeGreaterThanOrEqual(1);
  });

  it("previews GST at the server rate in force (8% for a 2023-dated SR line)", async () => {
    renderLineRow();

    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Line 1 description"), "Consulting");
    await user.clear(screen.getByLabelText("Line 1 quantity"));
    await user.type(screen.getByLabelText("Line 1 quantity"), "1");
    await user.clear(screen.getByLabelText("Line 1 unit price"));
    await user.type(screen.getByLabelText("Line 1 unit price"), "100");

    await waitFor(
      () => expect(screen.getByLabelText("Line 1 total").textContent).toBe("108.00"),
      { timeout: 3000 }
    );
  });
});

// ── P86/F-12: the BCRS per-line toggle (RED-first batch) ─────────────────────
//
// The audit finding: is_bcrs_deposit is fully supported API-side (the GST
// engine, the serializers, the F5 exclusion, the Peppol mapping) and the
// plumbing reaches this row (the memo passes it to calculateLineGST) — but
// there was NO UI affordance: zero BCRS references in the form or the row's
// rendered JSX. These tests pin the affordance: an accessible per-line
// checkbox that drives the exemption and carries through the form state.
describe("InvoiceLineRow — BCRS deposit toggle (P86/F-12)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders an accessible BCRS deposit checkbox for each line", () => {
    renderLineRow();
    // the real <input type="checkbox"> + label contract (keyboard-operable)
    expect(screen.getByRole("checkbox", { name: /BCRS deposit/i })).toBeVisible();
  });

  it("defaults unchecked and computes GST normally for an SR line", async () => {
    renderLineRow();
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Line 1 description"), "Consulting");
    await user.clear(screen.getByLabelText("Line 1 quantity"));
    await user.type(screen.getByLabelText("Line 1 quantity"), "1");
    await user.clear(screen.getByLabelText("Line 1 unit price"));
    await user.type(screen.getByLabelText("Line 1 unit price"), "100");

    await waitFor(
      () => expect(screen.getByLabelText("Line 1 total").textContent).toBe("108.00"),
      { timeout: 3000 }
    );
    expect(screen.getByRole("checkbox", { name: /BCRS deposit/i })).not.toBeChecked();
  });

  it("checking the toggle makes the line GST-exempt (total 100.00, not 108.00)", async () => {
    renderLineRow();
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Line 1 description"), "Renovation deposit");
    await user.clear(screen.getByLabelText("Line 1 quantity"));
    await user.type(screen.getByLabelText("Line 1 quantity"), "1");
    await user.clear(screen.getByLabelText("Line 1 unit price"));
    await user.type(screen.getByLabelText("Line 1 unit price"), "100");

    await waitFor(
      () => expect(screen.getByLabelText("Line 1 total").textContent).toBe("108.00"),
      { timeout: 3000 }
    );

    // the toggle: check it → the BCRS exemption zeroes the GST slice
    await user.click(screen.getByRole("checkbox", { name: /BCRS deposit/i }));

    await waitFor(
      () => expect(screen.getByLabelText("Line 1 total").textContent).toBe("100.00"),
      { timeout: 3000 }
    );
    expect(screen.getByRole("checkbox", { name: /BCRS deposit/i })).toBeChecked();
  });

  it("describes the BCRS deposit semantics via an accessible hint", () => {
    renderLineRow();
    // the hint explains the statutory treatment (GST-exempt by law)
    expect(screen.getByText(/GST-exempt/i)).toBeVisible();
  });

  // ── P87/F-15: the hint must be PROGRAMMATICALLY associated ──────────────
  // The P86 plan's own spec ("aria-describedby the hint") was never wired:
  // the hint paragraph carries an id that nothing references. The
  // accessible-description contract is what a screen reader actually reads
  // — text presence alone (the P86 assertion) is not the association.
  it("associates the GST-exempt hint with the checkbox (aria-describedby)", () => {
    renderLineRow();
    const checkbox = screen.getByRole("checkbox", { name: /BCRS deposit/i });
    expect(checkbox).toHaveAccessibleDescription(/GST-exempt/i);
  });
});

// ── P347: the tax-code statutory flags (P346's API surface, consumed) ────────
// The API has carried is_reverse_charge / is_residual_input_tax since P346;
// the web type now mirrors them and the line row renders the statutory
// hints (the P86 BCRS pattern — the hint tells the operator what the
// selected code MEANS; the preview keeps using the resolved rate).
describe("InvoiceLineRow — the statutory flag hints (P347)", () => {
  const flaggedTaxCodes: ResolvedTaxCode[] = [
    { id: "sr-row", code: "SR", name: "Standard-Rated Supply", rate: "0.0900", is_reverse_charge: false, is_residual_input_tax: false },
    { id: "rs-row", code: "RS", name: "Reverse Charge", rate: "0.0900", is_reverse_charge: true, is_residual_input_tax: false },
    // the live list can shadow rows beyond the sales union (the historical
    // cast in use-tax-codes acknowledges this) — a residual row must hint.
    { id: "txre-row", code: "TX-RE" as ResolvedTaxCode["code"], name: "Residual Input Tax", rate: "0.0900", is_reverse_charge: false, is_residual_input_tax: true },
  ];

  async function selectTaxCode(option: RegExp) {
    const taxSelect = screen.getByRole("combobox", { name: "Line 1 tax code" });
    const user = userEvent.setup();
    await user.click(taxSelect);
    await user.click(await screen.findByRole("option", { name: option }));
    return taxSelect;
  }

  it("renders the reverse-charge hint when an RC code is selected", async () => {
    renderLineRow({ taxCodes: flaggedTaxCodes });
    await selectTaxCode(/RS · 9%/);
    expect(await screen.findByText(/Reverse charge — the recipient self-assesses GST/i)).toBeInTheDocument();
  });

  it("renders no reverse-charge hint for a standard code", async () => {
    renderLineRow({ taxCodes: flaggedTaxCodes });
    // the empty line defaults to SR — no hint without a selection change
    expect(screen.queryByText(/Reverse charge/i)).not.toBeInTheDocument();
  });

  it("renders the residual input-tax hint for a residual code", async () => {
    renderLineRow({ taxCodes: flaggedTaxCodes });
    await selectTaxCode(/TX-RE · 9%/);
    expect(await screen.findByText(/Residual input tax — rides the apportionment recovery/i)).toBeInTheDocument();
  });

  it("the fallback list flags RS as reverse charge and nothing else", () => {
    const rs = FALLBACK_TAX_CODES.find((tc) => tc.code === "RS");
    expect(rs?.is_reverse_charge).toBe(true);
    expect(rs?.is_residual_input_tax).toBe(false);
    const sr = FALLBACK_TAX_CODES.find((tc) => tc.code === "SR");
    expect(sr?.is_reverse_charge).toBe(false);
    expect(FALLBACK_TAX_CODES.every((tc) => tc.is_residual_input_tax === false)).toBe(true);
  });

  it("wires the hint into the select's accessible description", async () => {
    renderLineRow({ taxCodes: flaggedTaxCodes });
    const taxSelect = await selectTaxCode(/RS · 9%/);
    await waitFor(() =>
      expect(taxSelect.getAttribute("aria-describedby")).toContain("line-1-rc-hint")
    );
    expect(document.getElementById("line-1-rc-hint")).not.toBeNull();
  });
});
