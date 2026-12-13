/**
 * P204 — the invoice form's supply-class select (TDD RED first).
 *
 * The P203 forward register's web-polish tail: the form gains the
 * label-associated, register-bound select (the P20/FE-H1 programmatic
 * association idiom — WCAG 1.3.1/4.1.2) over the SALES-side words
 * (STANDARD / REMOTE_SERVICE / LVG — the imported words stay the
 * purchase-side API's own channel). The default keeps every
 * pre-existing flow byte-identical (STANDARD); the picked word
 * threads through the document create payload.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import React from "react";
import { screen, waitFor, render } from "@/__tests__/utils";
import userEvent from "@testing-library/user-event";
import { InvoiceForm } from "../invoice-form";

const createContactMock = vi.fn();
const createInvoiceMock = vi.fn();

vi.mock("@/hooks/use-contacts", () => ({
  useCreateContact: () => ({
    mutateAsync: createContactMock,
  }),
  useContacts: () => ({
    data: {
      results: [
        {
          id: "7c9e6679-7425-40de-944b-e07fc1f90ae7",
          name: "Marina Consulting Group Pte Ltd",
          email: "billing@marina.example.sg",
          is_customer: true,
          is_supplier: false,
          is_active: true,
        },
      ],
      count: 1,
    },
    isLoading: false,
    isError: false,
  }),
}));

vi.mock("@/hooks/use-invoices", () => ({
  useCreateInvoice: () => ({
    mutateAsync: createInvoiceMock,
  }),
}));

vi.mock("@/hooks/use-tax-codes", () => ({
  useTaxCodes: () => ({
    data: [
      { id: "sr-row", code: "SR", name: "Standard-Rated Supply", rate: "0.0900" },
    ],
    isLoading: false,
    isError: false,
  }),
  FALLBACK_TAX_CODES: [
    { id: "SR", code: "SR", name: "SR", rate: "0.09" },
  ],
}));

vi.mock("@/hooks/use-accounts", () => ({
  useAccounts: () => ({
    data: [
      { id: "acc-4000", code: "4000", name: "Sales Revenue", account_type: "REVENUE" },
    ],
    isLoading: false,
  }),
  useRevenueAccounts: () => ({
    data: [
      { id: "acc-4000", code: "4000", name: "Sales Revenue", account_type: "REVENUE" },
    ],
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: { id: "org-1", name: "Test Org" },
    isAuthenticated: true,
    isLoading: false,
  }),
}));

function renderForm(props: Record<string, unknown> = {}) {
  const onSuccess = vi.fn();
  const { InvoiceForm: Form } = { InvoiceForm };
  render(
    React.createElement(Form, {
      onSuccess,
      ...props,
    })
  );
  return { onSuccess };
}

async function fillValidForm(user: ReturnType<typeof userEvent.setup>) {
  await user.click(screen.getByRole("button", { name: /new customer/i }));
  await user.type(screen.getByLabelText("Customer Name"), "Acme Pte Ltd");
  await user.type(screen.getByLabelText("Line 1 description"), "Consulting");
  await user.clear(screen.getByLabelText("Line 1 quantity"));
  await user.type(screen.getByLabelText("Line 1 quantity"), "2");
  await user.clear(screen.getByLabelText("Line 1 unit price"));
  await user.type(screen.getByLabelText("Line 1 unit price"), "100");

  const accountSelect = screen.getByRole("combobox", { name: "Line 1 account" });
  await user.click(accountSelect);
  await user.keyboard("{ArrowDown}{Enter}");
}

describe("InvoiceForm — the supply-class select (P204)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the select label-associated with the three sales-side words", () => {
    renderForm();

    const select = screen.getByLabelText("Supply class");
    expect(select).toBeDefined();
    const options = Array.from(
      (select as HTMLSelectElement).querySelectorAll("option")
    ).map((o) => o.value);
    expect(options).toEqual(["STANDARD", "REMOTE_SERVICE", "LVG"]);
    expect((select as HTMLSelectElement).value).toBe("STANDARD");
  });

  it("the default submit sends the ordinary supply class", async () => {
    const { onSuccess } = renderForm();
    const user = userEvent.setup();
    await fillValidForm(user);

    createContactMock.mockResolvedValueOnce({ id: "contact-uuid-9" });
    createInvoiceMock.mockResolvedValueOnce({ id: "doc-uuid-9", status: "DRAFT" });

    await user.click(screen.getByRole("button", { name: /send invoice/i }));
    await waitFor(() => expect(onSuccess).toHaveBeenCalledWith("doc-uuid-9"));

    const docPayload = createInvoiceMock.mock.calls[0][0];
    expect(docPayload.supply_class).toBe("STANDARD");
  });

  it("picking the remote-service class threads it into the create payload", async () => {
    const { onSuccess } = renderForm();
    const user = userEvent.setup();
    await fillValidForm(user);

    await user.selectOptions(
      screen.getByLabelText("Supply class"),
      "REMOTE_SERVICE"
    );

    createContactMock.mockResolvedValueOnce({ id: "contact-uuid-9" });
    createInvoiceMock.mockResolvedValueOnce({ id: "doc-uuid-9", status: "DRAFT" });

    await user.click(screen.getByRole("button", { name: /send invoice/i }));
    await waitFor(() => expect(onSuccess).toHaveBeenCalledWith("doc-uuid-9"));

    const docPayload = createInvoiceMock.mock.calls[0][0];
    expect(docPayload.supply_class).toBe("REMOTE_SERVICE");
  });
});
