/**
 * P152 / Leg A web — the DNC attestation panel (audit 2's H-03): the
 * data-subject dialog's registry-channel evidence — the operator's
 * statutory DNC-registry check made a system control. The panel shows
 * the attestation status (fresh / stale / missing) and the record
 * action (source + ticket → the dnc-check endpoint).
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { DataSubjectDialog } from "../data-subject-dialog";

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
      channel: "SMS",
      granted_at: "2026-12-01T00:00:00Z",
      source: "web-form",
      withdrawn_at: null,
      withdrawn_reason: "",
      superseded_at: null,
      is_live: true,
    },
  ],
  count: 1,
};

const grantMock = vi.fn().mockResolvedValue({});
const withdrawMock = vi.fn().mockResolvedValue({});
const updateMock = vi.fn().mockResolvedValue({});
const eraseMock = vi.fn().mockResolvedValue({});
const recordMock = vi.fn().mockResolvedValue({});

// the clearance probe's response shape (the P152 backend contract)
let clearanceData: Record<string, unknown> = {
  contact_id: detailFixture.id,
  channel: "SMS",
  cleared: false,
  reasons: ["dnc_check_missing"],
  consent_granted: true,
  do_not_contact: false,
  attestation_required: true,
  dnc_attestation: null,
};

vi.mock("@/hooks/use-contacts", () => ({
  useContact: vi.fn(() => ({ data: detailFixture, isLoading: false })),
  useUpdateContact: () => ({ mutate: updateMock, isPending: false }),
}));

vi.mock("@/hooks/use-pdpa", () => ({
  useConsents: vi.fn(() => ({ data: consentsFixture, isLoading: false })),
  useGrantConsent: () => ({ mutate: grantMock, isPending: false }),
  useWithdrawConsent: () => ({ mutate: withdrawMock, isPending: false }),
  useEraseContact: () => ({ mutate: eraseMock, isPending: false }),
  // P152: the clearance probe (the registry channel's evidence)
  useMarketingClearance: vi.fn(() => ({ data: clearanceData, isLoading: false })),
  // P152: the DNC-check record action
  useRecordDncCheck: () => ({ mutate: recordMock, isPending: false }),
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

describe("DataSubjectDialog — the DNC attestation panel (P152/H-03)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    clearanceData = {
      contact_id: detailFixture.id,
      channel: "SMS",
      cleared: false,
      reasons: ["dnc_check_missing"],
      consent_granted: true,
      do_not_contact: false,
      attestation_required: true,
      dnc_attestation: null,
    };
  });

  it("shows the missing state + the record form when no attestation exists", () => {
    renderDialog();
    expect(screen.getByTestId("dnc-attestation-panel")).toBeTruthy();
    expect(screen.getByText(/no dnc check recorded/i)).toBeTruthy();
    expect(screen.getByLabelText(/source/i)).toBeTruthy();
    expect(screen.getByLabelText(/ticket/i)).toBeTruthy();
    expect(
      screen.getByRole("button", { name: /record dnc check/i })
    ).toBeTruthy();
  });

  it("shows the fresh evidence (the receipt) when the attestation exists", () => {
    clearanceData = {
      ...clearanceData,
      cleared: true,
      reasons: [],
      dnc_attestation: {
        source: "DNC_REGISTRY",
        ticket: "IRAS-2026-0042",
        checked_at: "2026-12-08T10:00:00Z",
        age_days: 1,
      },
    };
    renderDialog();
    expect(screen.getByText(/IRAS-2026-0042/i)).toBeTruthy();
    expect(screen.getByText(/DNC_REGISTRY/i)).toBeTruthy();
    expect(screen.getByText(/1 day old/i)).toBeTruthy();
  });

  it("shows the stale state past the 30-day window", () => {
    clearanceData = {
      ...clearanceData,
      reasons: ["dnc_check_stale"],
      dnc_attestation: {
        source: "DNC_REGISTRY",
        ticket: "IRAS-2025-0042",
        checked_at: "2026-10-01T10:00:00Z",
        age_days: 69,
      },
    };
    renderDialog();
    expect(screen.getByText(/stale/i)).toBeTruthy();
  });

  it("records the check: the source + ticket ride the mutation", async () => {
    const user = userEvent.setup();
    renderDialog();
    // the source input is pre-filled with the registry default — clear it first
    await user.clear(screen.getByLabelText(/source/i));
    await user.type(screen.getByLabelText(/source/i), "DNC_REGISTRY");
    await user.type(screen.getByLabelText(/ticket/i), "IRAS-2026-0042");
    await user.click(screen.getByRole("button", { name: /record dnc check/i }));
    expect(recordMock).toHaveBeenCalledWith(
      expect.objectContaining({
        source: "DNC_REGISTRY",
        ticket: "IRAS-2026-0042",
      }),
      expect.anything()
    );
  });
});
