import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import ContactsClient from "../contacts-client";

/**
 * P205 — the counterparty-classification seam, web half.
 *
 * The P203 monitors read the contact's own columns (the RC counterparty
 * test's `is_gst_registered`; the OVR §3.2 B2C test's `country='SG'` +
 * `is_gst_registered=False`), and the backend now exposes both on the
 * write surfaces — the edit dialog must render them, prefill from the
 * DETAIL payload (the P11/H-1 doctrine), and thread them on save; the
 * row renders the GST badge for a registered contact (the list row
 * now carries the flag — the backend's additive Meta row).
 */

const listRow = {
  id: "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  org_id: "org-1",
  contact_type: "CUSTOMER" as const,
  name: "Marina Consulting Group Pte Ltd",
  is_customer: true,
  is_supplier: false,
  email: "billing@marina.example.sg",
  phone: "+65 6123 4567",
  is_active: true,
  city: "Singapore",
  country: "SG",
  uen: "201912345A",
  peppol_id: "0209-201912345A-1234",
  // P205 in-step: the REAL list-serializer shape (the additive Meta row).
  is_gst_registered: true,
};

// The REAL detail-serializer shape (ContactDetailSerializer — the
// classification pair this wave surfaces).
const contactDetail = {
  ...listRow,
  company_name: "Marina Consulting Group",
  legal_name: "Marina Consulting Group Pte Ltd",
  gst_reg_number: "M90345678X",
  is_gst_registered: true,
  address_line_1: "12 Marina Boulevard #05-01",
  address_line_2: "Marina Bay Financial Centre",
  state_province: "",
  postal_code: "018982",
  default_currency: "SGD",
  payment_terms_days: 30,
  credit_limit: null,
  peppol_scheme_id: "0209",
  notes: "",
  created_at: "2026-11-01T00:00:00Z",
  updated_at: "2026-11-01T00:00:00Z",
};

const updateMock = vi.fn().mockResolvedValue({});
const deactivateMock = vi.fn().mockResolvedValue({});

const contactsMock = vi.fn(() => ({
  data: { results: [listRow], count: 1 },
  isLoading: false,
  isError: false,
}));

vi.mock("@/hooks/use-contacts", () => ({
  useContacts: (...args: unknown[]) => contactsMock(...(args as [])),
  useContact: vi.fn(() => ({
    data: contactDetail,
    isLoading: false,
  })),
  useUpdateContact: () => ({
    mutateAsync: updateMock,
    isPending: false,
  }),
  useDeactivateContact: () => ({
    mutateAsync: deactivateMock,
    isPending: false,
  }),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: { id: "org-1", name: "Test Org" },
    isAuthenticated: true,
    isLoading: false,
    hasPermission: (permission: string) => permission === "can_manage_org",
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
  useSearchParams: () => ({ get: vi.fn(() => null) }),
}));

beforeEach(() => {
  vi.clearAllMocks();
  updateMock.mockResolvedValue({});
  deactivateMock.mockResolvedValue({});
});

describe("P205 — the edit dialog renders the classification pair", () => {
  it("prefills the country and the GST-registered switch from the DETAIL payload", async () => {
    const user = userEvent.setup();
    render(<ContactsClient />);

    await user.click(
      screen.getByRole("button", { name: new RegExp(`edit ${listRow.name}`, "i") })
    );

    expect(await screen.findByLabelText(/country/i)).toHaveValue("SG");
    const gstSwitch = await screen.findByRole("checkbox", {
      name: /gst-registered/i,
    });
    expect(gstSwitch).toBeChecked();
  });

  it("threads the classification pair on save (the flag rides the PATCH)", async () => {
    const user = userEvent.setup();
    render(<ContactsClient />);

    await user.click(
      screen.getByRole("button", { name: new RegExp(`edit ${listRow.name}`, "i") })
    );

    const countryInput = await screen.findByLabelText(/country/i);
    await user.clear(countryInput);
    await user.type(countryInput, "MY");

    const gstSwitch = await screen.findByRole("checkbox", {
      name: /gst-registered/i,
    });
    await user.click(gstSwitch); // the operator's correction: deregistered

    await user.click(screen.getByRole("button", { name: /save changes/i }));

    await waitFor(() => expect(updateMock).toHaveBeenCalledTimes(1));
    const sent = updateMock.mock.calls[0][0];
    expect(sent).toMatchObject({
      country: "MY",
      is_gst_registered: false,
      // The untouched fields ride along with their TRUE values (the
      // P11/H-1 no-blank-overwrite doctrine holds for the new pair).
      uen: "201912345A",
      gst_reg_number: "M90345678X",
    });
  });

  it("renders the GST badge for a registered contact row", async () => {
    // The post-P205 list row carries the flag (the backend's additive
    // Meta row) — the registered row renders the badge.
    contactsMock.mockReturnValue({
      data: {
        results: [
          { ...listRow, name: "P205 Registered Row", is_gst_registered: true },
          { ...listRow, id: "row-2", name: "P205 Plain Row", is_gst_registered: false },
        ],
        count: 2,
      },
      isLoading: false,
      isError: false,
    });
    render(<ContactsClient />);

    expect(await screen.findByText("P205 Registered Row")).toBeInTheDocument();
    expect(screen.getByText("P205 Plain Row")).toBeInTheDocument();
    // The registered row renders the GST badge; the plain row does not —
    // the badge is the flag's own surface, exactly once in the list.
    expect(screen.getAllByText(/gst registered/i).length).toBe(1);
  });
});
