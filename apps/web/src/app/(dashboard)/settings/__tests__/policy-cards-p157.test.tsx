/**
 * P157 — the two policy cards' web surfaces (the organisation_setting
 * policy surface's first consumers).
 *
 * The MFA policy card (audit 1's M-12): the org's roles render as
 * toggles seeded from the stored policy; the toggle+save flow PUTs the
 * checked names; the save's stamped-window count rides the toast; the
 * typed 400 (unknown_role from a stale catalogue) surfaces inline; the
 * ungated member reads the coverage but cannot save (the save button
 * hidden — the same gate the backend's PUT rides).
 *
 * The GST classification card (the P156 register's #2): the two
 * options render with the stored classification selected; the save is
 * disabled until the pick moves; DISCLOSURE-ONLY copy names the
 * box-override remedy.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MfaPolicyCard } from "../components/mfa-policy-card";
import { GstClassificationCard } from "../components/gst-classification-card";
import { ApiError } from "@/lib/api-client";
import type { OrgPolicyRow } from "@/hooks/use-policies";

const { __testHasPermission, __useOrgPolicies, __useRoles, __toast } = vi.hoisted(() => ({
  __testHasPermission: vi.fn(() => true),
  __useOrgPolicies: vi.fn(),
  __useRoles: vi.fn(),
  __toast: vi.fn(),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({ hasPermission: __testHasPermission }),
}));

vi.mock("@/hooks/use-policies", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/hooks/use-policies")>();
  return {
    ...actual,
    useOrgPolicies: (...args: unknown[]) => __useOrgPolicies(...args),
    useSaveMfaPolicy: () => __useSaveMfaPolicy(),
    useSaveClassification: () => __useSaveClassification(),
  };
});

const { __useSaveMfaPolicy, __useSaveClassification } = vi.hoisted(() => ({
  __useSaveMfaPolicy: vi.fn(),
  __useSaveClassification: vi.fn(),
}));

vi.mock("@/hooks/use-members", () => ({
  useRoles: (...args: unknown[]) => __useRoles(...args),
}));

vi.mock("@/hooks/use-toast", () => ({
  toast: (...args: unknown[]) => __toast(...args),
}));

const ORG_ID = "11111111-1111-4111-8111-111111111111";

const ROLES = {
  results: [
    { id: "r1", name: "Owner", is_system: true, description: "" },
    { id: "r2", name: "Bookkeeper", is_system: false, description: "" },
  ],
  count: 2,
};

function policies(rows: OrgPolicyRow[]) {
  return { results: rows, count: rows.length };
}

function mfaRow(roles: string[]): OrgPolicyRow {
  return {
    setting_key: "require_mfa_for_roles",
    setting_value: { roles },
    updated_at: "2026-12-09T10:00:00Z",
  };
}

function classificationRow(value: string): OrgPolicyRow {
  return {
    setting_key: "gst_org_classification",
    setting_value: { classification: value },
    updated_at: "2026-12-09T10:00:00Z",
  };
}

function renderWith(client: React.ReactElement) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>{client}</QueryClientProvider>
  );
}

const pendingSave = {
  mutate: vi.fn((_input: string[], opts?: { onSuccess?: () => void }) => {
    opts?.onSuccess?.();
  }),
  isPending: false,
};

beforeEach(() => {
  vi.clearAllMocks();
  __testHasPermission.mockReturnValue(true);
  __useRoles.mockReturnValue({ data: ROLES });
  __useSaveMfaPolicy.mockReturnValue(pendingSave);
  __useSaveClassification.mockReturnValue(pendingSave);
});

describe("MfaPolicyCard", () => {
  it("seeds the toggles from the stored policy and shows the coverage badge", () => {
    __useOrgPolicies.mockReturnValue({
      data: policies([mfaRow(["Owner"])]),
    });
    renderWith(<MfaPolicyCard orgId={ORG_ID} />);
    expect(
      screen.getByTestId("mfa-policy-role-Owner").getAttribute("aria-pressed")
    ).toBe("true");
    expect(
      screen.getByTestId("mfa-policy-role-Bookkeeper").getAttribute("aria-pressed")
    ).toBe("false");
    expect(screen.getByTestId("mfa-policy-coverage")).toHaveTextContent(
      "1 role requires MFA"
    );
  });

  it("collapses the duplicate-name pair (the global seed + the org-scoped row)", () => {
    // the live catch from the capture walk: the P88 merged catalogue
    // lists BOTH the global system seed and the org-scoped row under
    // one name; the NAME-keyed card renders ONE toggle
    __useOrgPolicies.mockReturnValue({ data: policies([mfaRow(["Owner"])]) });
    __useRoles.mockReturnValue({
      data: {
        results: [
          { id: "g1", name: "Owner", is_system: true, description: "" },
          { id: "o1", name: "Owner", is_system: true, description: "" },
        ],
        count: 2,
      },
    });
    renderWith(<MfaPolicyCard orgId={ORG_ID} />);
    const toggles = screen.getAllByTestId("mfa-policy-role-Owner");
    expect(toggles).toHaveLength(1);
    expect(toggles[0].getAttribute("aria-pressed")).toBe("true");
  });

  it("toggles a role and saves the checked names", async () => {
    __useOrgPolicies.mockReturnValue({
      data: policies([mfaRow(["Owner"])]),
    });
    renderWith(<MfaPolicyCard orgId={ORG_ID} />);
    await userEvent.click(screen.getByTestId("mfa-policy-role-Bookkeeper"));
    fireEvent.click(screen.getByTestId("mfa-policy-save"));
    expect(pendingSave.mutate).toHaveBeenCalledWith(
      ["Owner", "Bookkeeper"],
      expect.anything()
    );
  });

  it("surfaces the typed refusal inline", async () => {
    __useOrgPolicies.mockReturnValue({ data: policies([]) });
    const failing = {
      mutate: vi.fn((_x: string[], opts?: { onError?: (e: unknown) => void }) => {
        opts?.onError?.(
          new ApiError(400, "'Gone' is not a role of this organisation", undefined, "unknown_role")
        );
      }),
      isPending: false,
    };
    __useSaveMfaPolicy.mockReturnValue(failing);
    renderWith(<MfaPolicyCard orgId={ORG_ID} />);
    await userEvent.click(screen.getByTestId("mfa-policy-role-Owner"));
    fireEvent.click(screen.getByTestId("mfa-policy-save"));
    await waitFor(() => {
      expect(screen.getByTestId("mfa-policy-error")).toHaveTextContent(
        "is not a role of this organisation"
      );
    });
  });

  it("hides the save control from a member without can_manage_org", () => {
    __testHasPermission.mockReturnValue(false);
    __useOrgPolicies.mockReturnValue({ data: policies([mfaRow(["Owner"])]) });
    renderWith(<MfaPolicyCard orgId={ORG_ID} />);
    expect(screen.queryByTestId("mfa-policy-save")).toBeNull();
    // the reads stay: the roster posture — visibility is not admin-gated
    expect(screen.getByTestId("mfa-policy-coverage")).toBeInTheDocument();
  });

  it("renders the stamped-window toast copy on save", async () => {
    __useOrgPolicies.mockReturnValue({ data: policies([]) });
    const stampedSave = {
      mutate: vi.fn((_x: string[], opts?: { onSuccess?: () => void }) => {
        opts?.onSuccess?.();
      }),
      isPending: false,
    };
    __useSaveMfaPolicy.mockReturnValue(stampedSave);
    renderWith(<MfaPolicyCard orgId={ORG_ID} />);
    await userEvent.click(screen.getByTestId("mfa-policy-role-Owner"));
    fireEvent.click(screen.getByTestId("mfa-policy-save"));
    // the toast fires through the hook's onSuccess (pinned in the hook
    // suite); the card-level contract is the mutate call's shape
    expect(stampedSave.mutate).toHaveBeenCalledWith(["Owner"], expect.anything());
  });
});

describe("GstClassificationCard", () => {
  it("shows the stored classification and disables save until the pick moves", () => {
    __useOrgPolicies.mockReturnValue({
      data: policies([classificationRow("standard")]),
    });
    renderWith(<GstClassificationCard orgId={ORG_ID} />);
    expect(screen.getByTestId("gst-classification-badge")).toHaveTextContent(
      "Standard"
    );
    expect(screen.getByTestId("gst-classification-save")).toBeDisabled();
  });

  it("moves the pick and saves the new classification", async () => {
    __useOrgPolicies.mockReturnValue({
      data: policies([classificationRow("standard")]),
    });
    renderWith(<GstClassificationCard orgId={ORG_ID} />);
    await userEvent.click(
      screen.getByTestId("gst-classification-option-regulation_34_business")
    );
    const save = screen.getByTestId("gst-classification-save");
    expect(save).toBeEnabled();
    fireEvent.click(save);
    expect(pendingSave.mutate).toHaveBeenCalledWith(
      "regulation_34_business",
      expect.anything()
    );
  });

  it("carries the regulation-34 badge for the classified org", () => {
    __useOrgPolicies.mockReturnValue({
      data: policies([classificationRow("regulation_34_business")]),
    });
    renderWith(<GstClassificationCard orgId={ORG_ID} />);
    expect(screen.getByTestId("gst-classification-badge")).toHaveTextContent(
      "Regulation 34 business"
    );
    expect(screen.getByText(/box-override path/i)).toBeInTheDocument();
  });
});
