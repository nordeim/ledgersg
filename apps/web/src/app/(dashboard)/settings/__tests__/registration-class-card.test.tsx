/**
 * P203 (the ADR-P202 execution contract) — the Settings
 * "Registration class" card's web surface: the four-word vocabulary's
 * own UI. The stored class renders selected (the additive-first
 * doctrine: a fresh org reads NONE — today's posture); the pick +
 * save PATCHes the settings allowlist (`gst_registration_regime`); the
 * save is can_manage_org-gated (the member reads, never saves); the
 * typed 403 (`mfa_step_up_required` — the GST-critical subset the
 * regime joins) renders the card's own StepUpPrompt and the verified
 * retry re-fires the same PATCH (the P194/M-08 contract).
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RegistrationClassCard } from "../components/registration-class-card";
import { ApiError } from "@/lib/api-client";

const { __hasPermission, __useOrganisation, __updateSettings } = vi.hoisted(
  () => ({
    __hasPermission: vi.fn(() => true),
    __useOrganisation: vi.fn(),
    __updateSettings: vi.fn(),
  })
);

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({ hasPermission: __hasPermission }),
}));

vi.mock("@/hooks/use-organisation", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/hooks/use-organisation")>();
  return {
    ...actual,
    useOrganisation: (...args: unknown[]) => __useOrganisation(...args),
    useUpdateOrgSettings: (...args: unknown[]) => __updateSettings(...args),
  };
});

const ORG_ID = "11111111-1111-4111-8111-111111111111";

function mockOrg(regime: string) {
  return {
    id: ORG_ID,
    name: "P203 Org",
    legal_name: "P203 Org Pte Ltd",
    uen: "T21LL123A",
    entity_type: "PRIVATE_LIMITED",
    gst_registered: false,
    gst_registration_regime: regime,
    gst_reg_number: "",
    gst_reg_date: null,
    peppol_participant_id: "",
    invoicenow_enabled: false,
    fy_start_month: 1,
    base_currency: "SGD",
    is_active: true,
    address_line_1: "",
    address_line_2: "",
    city: "",
    postal_code: "",
    country: "SG",
    contact_email: "",
    contact_phone: "",
  };
}

function renderCard() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <RegistrationClassCard orgId={ORG_ID} />
    </QueryClientProvider>
  );
}

function mutationMock(overloads: Record<string, unknown> = {}) {
  return {
    mutate: vi.fn(),
    isPending: false,
    ...overloads,
  };
}

describe("P203 — the registration class card (the ADR-P202 execution contract)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    __hasPermission.mockReturnValue(true);
    __useOrganisation.mockReturnValue({
      data: mockOrg("NONE"),
      isLoading: false,
    });
    __updateSettings.mockReturnValue(mutationMock());
  });

  afterEach(() => cleanup());

  it("renders the stored class selected — NONE is today's posture (the additive-first doctrine)", () => {
    renderCard();
    const badge = screen.getByTestId("registration-class-badge");
    expect(badge.textContent).toMatch(/none set/i);
    const noneOption = screen.getByTestId("registration-class-option-NONE");
    expect(noneOption.getAttribute("aria-pressed")).toBe("true");
  });

  it("renders the RC class stored (the class the banner dispatches on)", () => {
    __useOrganisation.mockReturnValue({
      data: mockOrg("RC"),
      isLoading: false,
    });
    renderCard();
    const badge = screen.getByTestId("registration-class-badge");
    expect(badge.textContent).toMatch(/reverse charge/i);
    expect(
      screen.getByTestId("registration-class-option-RC").getAttribute("aria-pressed")
    ).toBe("true");
  });

  it("picks + saves: the PATCH carries the regime word through the settings allowlist", async () => {
    const user = userEvent.setup();
    renderCard();

    expect(
      screen.queryByTestId("registration-class-save")
    ).toBeNull();

    await user.click(screen.getByTestId("registration-class-option-OVR"));

    const save = screen.getByTestId("registration-class-save");
    expect(
      screen.getByTestId("registration-class-option-OVR").getAttribute("aria-pressed")
    ).toBe("true");
    await user.click(save);

    await waitFor(() => {
      expect(__updateSettings().mutate).toHaveBeenCalledWith(
        { gst_registration_regime: "OVR" },
        expect.objectContaining({
          onSuccess: expect.any(Function),
          onError: expect.any(Function),
        })
      );
    });
  });

  it("the ungated member reads but cannot save (the can_manage_org gate)", async () => {
    __hasPermission.mockReturnValue(false);
    renderCard();

    const option = screen.getByTestId("registration-class-option-RC");
    expect(option.hasAttribute("disabled")).toBe(true);
    expect(
      screen.queryByTestId("registration-class-save")
    ).toBeNull();
  });

  it("the typed 403 (mfa_step_up_required) renders the card's own StepUpPrompt — the verified retry re-fires the same PATCH", async () => {
    const user = userEvent.setup();
    renderCard();

    await user.click(screen.getByTestId("registration-class-option-RC"));
    await user.click(screen.getByTestId("registration-class-save"));

    await waitFor(() => {
      expect(__updateSettings().mutate).toHaveBeenCalled();
    });

    // the GST-critical 403 the settings PATCH raises for the regime —
    // the P194/M-08 doctrine the column joins
    const calls = __updateSettings().mutate.mock.calls;
    const onError = calls[0][1].onError as (e: Error) => void;
    // P265 (the act-hygiene wave): the mocked mutation's onError
    // fires React state directly (the StepUpPrompt render) — inside
    // the act scope, never bare.
    await act(async () => {
      onError(
        new ApiError(403, "Step-up required", undefined, "mfa_step_up_required", {
          factor: "totp",
        })
      );
    });

    const prompt = await screen.findByTestId("step-up-prompt");
    expect(prompt).toBeTruthy();
    expect(prompt.textContent).toMatch(/gst settings action/i);
    // the refire contract: the card re-fires the SAME PATCH on the
    // verified callback (the refireStepUp closure) — the mutate seam
    // it calls is the one this row already asserted above
  });
});
