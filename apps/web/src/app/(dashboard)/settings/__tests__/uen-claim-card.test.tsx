/**
 * P247 — the UEN claim position web surface (the web UI trio's
 * second row, per docs/REMEDIATION_PLAN_2026-12-18_P247.md): the
 * UenClaimCard component tests — the P240/P241 backend family's
 * member surface productized (audit 1's LSG16-M06: the claim
 * lifecycle shown, not shell-only).
 *
 * The postures: VERIFIED (the evidence record), PENDING (the
 * reservation + the window countdown + the filing-gate
 * disclosure), EXPIRED (the computed state), LEGACY (the pre-rung
 * holding), and the honest absent/loading states.
 */
import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { UenClaimCard } from "../components/uen-claim-card";

const { __useUenClaimPosition } = vi.hoisted(() => ({
  __useUenClaimPosition: vi.fn(),
}));

vi.mock("@/hooks/use-organisation", () => ({
  useUenClaimPosition: __useUenClaimPosition,
}));

const VERIFIED = {
  uen_claim: {
    claim_id: "claim-1",
    claim_status: "VERIFIED",
    uen: "53012345A",
    claim_uen: "53012345A",
    entity_name: "LedgerSG Pte Ltd",
    claimed_at: "2026-01-01T10:00:00+08:00",
    expires_at: null,
    days_remaining: null,
    evidence_reference: "ACRA-2026-0001",
    verified_at: "2026-01-02T09:00:00+08:00",
    released_at: null,
    window_days: 30,
    legacy_reservation: false,
  },
};

const PENDING = {
  uen_claim: {
    ...VERIFIED.uen_claim,
    claim_status: "PENDING",
    evidence_reference: null,
    verified_at: null,
    expires_at: "2026-01-31T10:00:00+08:00",
    days_remaining: 12,
  },
};

const EXPIRED = {
  uen_claim: {
    ...PENDING.uen_claim,
    claim_status: "EXPIRED",
    days_remaining: 0,
  },
};

const LEGACY = {
  uen_claim: {
    claim_id: null,
    claim_status: "LEGACY",
    uen: "53012345A",
    claim_uen: null,
    entity_name: "LedgerSG Pte Ltd",
    claimed_at: null,
    expires_at: null,
    days_remaining: null,
    evidence_reference: null,
    verified_at: null,
    released_at: null,
    window_days: null,
    legacy_reservation: true,
  },
};

function renderCard() {
  const qc = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={qc}>
      <UenClaimCard orgId="org-1" />
    </QueryClientProvider>
  );
}

beforeEach(() => {
  __useUenClaimPosition.mockReset();
});

describe("UenClaimCard (P247 — the claim position's member surface)", () => {
  it("r1 — the VERIFIED posture: the badge + the evidence record", () => {
    __useUenClaimPosition.mockReturnValue({ data: VERIFIED, isLoading: false });
    renderCard();
    expect(screen.getByText("VERIFIED")).toBeTruthy();
    // the evidence record: the operator's verification reference + date
    expect(screen.getByText(/ACRA-2026-0001/)).toBeTruthy();
    expect(screen.getByText(/the claim carries its operator evidence/i)).toBeTruthy();
    // the org's own UEN shown
    expect(screen.getByText(/53012345A/)).toBeTruthy();
    // the verified posture does NOT render the filing-gate warning
    expect(screen.queryByText(/filing gate|cannot file/i)).toBeNull();
  });

  it("r2 — the PENDING posture: the reservation copy + the window countdown + the filing-gate disclosure", () => {
    __useUenClaimPosition.mockReturnValue({ data: PENDING, isLoading: false });
    renderCard();
    expect(screen.getByText("PENDING")).toBeTruthy();
    // the honest copy: a reservation, not a verified identity
    expect(screen.getByText(/not a verified identity/i)).toBeTruthy();
    // the window countdown
    expect(screen.getByText(/12 days/i)).toBeTruthy();
    // the filing-gate disclosure (the statutory posture, never a
    // silent surprise at File time)
    // the disclosure appears TWICE by design: the posture copy names
    // the policy, the amber band carries the File-time refusal
    expect(
      screen.getAllByText(/filing gate/i).length
    ).toBe(2);
    // no evidence record on PENDING — the operator shell verifies
    expect(screen.queryByText(/ACRA-2026-0001/)).toBeNull();
  });

  it("r3 — the EXPIRED posture: the computed state (the past-window reservation)", () => {
    __useUenClaimPosition.mockReturnValue({ data: EXPIRED, isLoading: false });
    renderCard();
    expect(screen.getByText("EXPIRED")).toBeTruthy();
    expect(screen.getByText(/0 days/i)).toBeTruthy();
    // the expired posture names the re-claim path
    expect(screen.getByText(/re-claims through/i)).toBeTruthy();
  });

  it("r4 — the LEGACY bridge: the pre-rung holding disclosure", () => {
    __useUenClaimPosition.mockReturnValue({ data: LEGACY, isLoading: false });
    renderCard();
    expect(screen.getByText("LEGACY")).toBeTruthy();
    // the pre-rung holding: the org's own UEN, no claim row
    expect(screen.getByText(/53012345A/)).toBeTruthy();
    expect(screen.getByText(/a pre-rung holding/i)).toBeTruthy();
  });

  it("r5 — the loading state: the skeleton, never a fabricated position", () => {
    __useUenClaimPosition.mockReturnValue({ data: undefined, isLoading: true });
    const { container } = renderCard();
    expect(screen.queryByText(/VERIFIED|PENDING|EXPIRED/i)).toBeNull();
    expect(container.querySelector('[data-slot="card"]') ?? container.firstChild).toBeTruthy();
  });
});
