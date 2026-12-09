import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { DataSubjectDialog } from "../data-subject-dialog";

/**
 * P102/M-03 — the data-subject dialog (the contacts page's PDPA surface).
 *
 * The consent channel toggles (a live consent renders checked; unchecking
 * withdraws, checking grants), the do-not-contact suppression switch
 * (PATCHes the flag), and the two-step erasure (the IRAS-floor
 * disclosure precedes the redaction; the confirm stays disabled until
 * acknowledged).
 */

const detailFixture = {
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
  do_not_contact: false,
};

const consentsFixture = {
  results: [
    {
      id: "c1a1a1a1-1111-4111-8111-111111111111",
      purpose: "MARKETING",
      channel: "EMAIL",
      granted_at: "2026-12-06T00:00:00Z",
      source: "web-form",
      withdrawn_at: null,
      withdrawn_reason: "",
      superseded_at: null,
      is_live: true,
    },
    {
      id: "c2b2b2b2-2222-4222-8222-222222222222",
      purpose: "MARKETING",
      channel: "SMS",
      granted_at: "2026-12-01T00:00:00Z",
      source: "",
      withdrawn_at: "2026-12-03T00:00:00Z",
      withdrawn_reason: "opt-out",
      superseded_at: null,
      is_live: false,
    },
  ],
  count: 2,
};

const grantMock = vi.fn().mockResolvedValue({});
const withdrawMock = vi.fn().mockResolvedValue({});
const updateMock = vi.fn().mockResolvedValue({});
const eraseMock = vi.fn().mockResolvedValue({
  message: "Contact PII redacted",
  contact: { id: detailFixture.id, name: "Anonymised 7c9e6679", is_active: false },
});

vi.mock("@/hooks/use-contacts", () => ({
  useContact: vi.fn(() => ({ data: detailFixture, isLoading: false })),
  useUpdateContact: () => ({ mutate: updateMock, isPending: false }),
}));

vi.mock("@/hooks/use-pdpa", () => ({
  useConsents: vi.fn(() => ({ data: consentsFixture, isLoading: false })),
  useGrantConsent: () => ({ mutate: grantMock, isPending: false }),
  useWithdrawConsent: () => ({ mutate: withdrawMock, isPending: false }),
  useEraseContact: () => ({ mutate: eraseMock, isPending: false }),
  // P152/H-03: the DNC-check evidence (the registry channels' probe)
  useMarketingClearance: vi.fn(() => ({ data: null, isLoading: false })),
  useRecordDncCheck: () => ({ mutate: vi.fn(), isPending: false }),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    hasPermission: (permission: string) => permission === "can_manage_org",
  }),
}));

vi.mock("@/hooks/use-toast", () => ({
  useToast: () => ({ toast: vi.fn() }),
  toast: vi.fn(),
}));

beforeEach(() => {
  vi.clearAllMocks();
  grantMock.mockResolvedValue({});
  withdrawMock.mockResolvedValue({});
  updateMock.mockResolvedValue({});
  eraseMock.mockResolvedValue({
    message: "Contact PII redacted",
    contact: { id: detailFixture.id, name: "Anonymised 7c9e6679", is_active: false },
  });
});

const renderDialog = () =>
  render(
    <DataSubjectDialog
      orgId="org-1"
      contactId={detailFixture.id}
      contactName={detailFixture.name}
      open
      onOpenChange={() => {}}
    />
  );

describe("DataSubjectDialog — the consent channels", () => {
  it("renders the live EMAIL consent checked and the withdrawn SMS unchecked", () => {
    renderDialog();

    const emailToggle = screen.getByLabelText(/email consent live/i);
    const smsToggle = screen.getByLabelText(/sms no live consent/i);
    expect(emailToggle).toBeChecked();
    expect(smsToggle).not.toBeChecked();
  });

  it("unchecking a live consent withdraws it", async () => {
    const user = userEvent.setup();
    renderDialog();

    await user.click(screen.getByLabelText(/email consent live/i));
    expect(withdrawMock).toHaveBeenCalledWith(
      "c1a1a1a1-1111-4111-8111-111111111111",
      expect.objectContaining({ onSuccess: expect.any(Function) })
    );
  });

  it("checking an unconsented channel grants it", async () => {
    const user = userEvent.setup();
    renderDialog();

    await user.click(screen.getByLabelText(/sms no live consent/i));
    expect(grantMock).toHaveBeenCalledWith(
      "SMS",
      expect.objectContaining({ onSuccess: expect.any(Function) })
    );
  });

  it("the suppression switch PATCHes do_not_contact", async () => {
    const user = userEvent.setup();
    renderDialog();

    await user.click(screen.getByLabelText(/do not contact/i));
    expect(updateMock).toHaveBeenCalledWith(
      { do_not_contact: true },
      expect.anything()
    );
  });
});

describe("DataSubjectDialog — the erasure", () => {
  it("the confirm stays disabled until the disclosure is acknowledged", async () => {
    const user = userEvent.setup();
    renderDialog();

    await user.click(
      screen.getByRole("button", { name: /erase personal data for marina/i })
    );
    const confirm = screen.getByRole("button", { name: /erase personal data for marina/i });
    expect(confirm).toBeDisabled();

    await user.click(screen.getByLabelText(/i understand the redaction/i));
    expect(confirm).toBeEnabled();
  });

  it("the acknowledged confirm fires the erase and the floor copy is disclosed", async () => {
    const user = userEvent.setup();
    renderDialog();

    await user.click(
      screen.getByRole("button", { name: /erase personal data for marina/i })
    );
    // the IRAS-floor disclosure precedes the redaction
    expect(
      screen.getByText(/iras 5-year floor retains the uen/i)
    ).toBeInTheDocument();
    await user.click(screen.getByLabelText(/i understand the redaction/i));
    await user.click(
      screen.getByRole("button", { name: /erase personal data for marina/i })
    );

    await waitFor(() => expect(eraseMock).toHaveBeenCalledTimes(1));
  });
});
