/**
 * P9/B-5: the Make Payment form — the banking page's "Make Payment" button
 * set showMakeForm state that nothing read (no form existed) while
 * useMakePayment + POST /payments/make/ were real and unconsumed.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MakePaymentForm } from "../components/make-payment-form";
import { useMakePayment, useBankAccounts } from "@/hooks/use-banking";
import { ApiError } from "@/lib/api-client";
import { useContacts } from "@/hooks/use-contacts";

vi.mock("@/hooks/use-banking", () => ({
  useMakePayment: vi.fn(),
  useBankAccounts: vi.fn(),
}));

vi.mock("@/hooks/use-contacts", () => ({
  useContacts: vi.fn(),
}));

// P9/B-3b: the allocation section's document list
vi.mock("@/hooks/use-invoices", () => ({
  useInvoices: vi.fn().mockReturnValue({ data: { results: [], count: 0 } }),
}));

const mockMakePayment = useMakePayment as unknown as ReturnType<typeof vi.fn>;
const mockBankAccounts = useBankAccounts as unknown as ReturnType<typeof vi.fn>;
const mockContacts = useContacts as unknown as ReturnType<typeof vi.fn>;

const SUPPLIER = {
  id: "33333333-3333-4333-8333-333333333333",
  name: "Globex Supplies",
  email: "ap@globex.example",
  contact_type: "SUPPLIER",
  is_active: true,
};

const BANK_ACCOUNT = {
  id: "44444444-4444-4444-8444-444444444444",
  account_name: "DBS Operating",
  bank_name: "DBS",
};

describe("MakePaymentForm (P9/B-5)", () => {
  const orgId = "550e8400-e29b-41d4-a716-446655440001";
  const mutateAsync = vi.fn().mockResolvedValue({});

  beforeEach(() => {
    vi.clearAllMocks();
    mockMakePayment.mockReturnValue({
      mutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
    mockBankAccounts.mockReturnValue({
      data: { results: [BANK_ACCOUNT], count: 1 },
      isLoading: false,
      error: null,
    });
    mockContacts.mockReturnValue({ data: { results: [SUPPLIER], count: 1 }, isLoading: false });
  });

  it("renders with a supplier picker (not a raw UUID input)", () => {
    render(<MakePaymentForm orgId={orgId} />);

    expect(screen.getByRole("heading", { name: /make payment/i })).toBeInTheDocument();
    expect(
      screen.getByRole("combobox", { name: /search supplier/i })
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /make payment/i })).toBeInTheDocument();
  });

  it("submits the payment-make payload with the picked supplier", async () => {
    const onSuccess = vi.fn();
    const user = userEvent.setup();
    render(<MakePaymentForm orgId={orgId} onSuccess={onSuccess} />);

    // pick the supplier (focus opens the dropdown)
    fireEvent.focus(screen.getByRole("combobox", { name: /search supplier/i }));
    // P19/FE-M2: options select on mousedown (before the input blur).
    fireEvent.mouseDown(await screen.findByRole("option", { name: /Globex Supplies/i }));
    await waitFor(() =>
      expect(screen.getByText(/Globex Supplies/)).toBeInTheDocument()
    );

    // bank account (Radix select — keyboard pattern per repo convention)
    await user.click(
      screen.getByRole("combobox", { name: /bank account/i })
    );
    await user.keyboard("{ArrowDown}{Enter}");

    await user.type(screen.getByLabelText("Payment amount"), "250");

    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(mutateAsync).toHaveBeenCalledWith(
        expect.objectContaining({
          contact_id: SUPPLIER.id,
          bank_account_id: BANK_ACCOUNT.id,
          amount: "250.00",
          currency: "SGD",
        })
      );
    });
    await waitFor(() => expect(onSuccess).toHaveBeenCalled());
  });
});

// ---------------------------------------------------------------------------
// P134 / audit-1 F-01 option (2): the typed-409 confirm-retry flow
// ---------------------------------------------------------------------------

describe("MakePaymentForm — P134 filed-period confirm-retry", () => {
  // the first describe's mutateAsync is scoped INSIDE it — this block
  // owns its own mutateAsync wired through the same module-level
  // mockMakePayment.
  const p134MutateAsync = vi.fn().mockResolvedValue({});

  beforeEach(() => {
    vi.clearAllMocks();
    mockMakePayment.mockReturnValue({
      mutateAsync: p134MutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
    mockBankAccounts.mockReturnValue({
      data: { results: [BANK_ACCOUNT], count: 1 },
      isLoading: false,
      error: null,
    });
    mockContacts.mockReturnValue({ data: { results: [SUPPLIER], count: 1 }, isLoading: false });
  });

  const ackDetails = {
    document_id: "77777777-7777-4777-8777-777777777777",
    document_number: "BILL-000010",
    tax_point_moved_to: "2026-02-02",
    filed_period: {
      period_start: "2026-02-01",
      period_end: "2026-02-28",
      status: "FILED",
      return_type: "F5",
    },
  };

  const typed409 = new ApiError(
    409,
    "This allocation moves the document's tax point into an already-filed GST period.",
    undefined,
    "tax_point_filed_period_ack_required",
    ackDetails
  );

  /** The shared submit prep: render + pick supplier + pick bank + type
   * the amount — the form is then one click from the mutation. */
  async function prepareSubmit() {
    const user = userEvent.setup();
    render(<MakePaymentForm orgId="550e8400-e29b-41d4-a716-446655440001" />);

    fireEvent.focus(screen.getByRole("combobox", { name: /search supplier/i }));
    fireEvent.mouseDown(await screen.findByRole("option", { name: /Globex Supplies/i }));
    await waitFor(() =>
      expect(screen.getByText(/Globex Supplies/)).toBeInTheDocument()
    );

    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "250");
    return user;
  }

  it("the typed 409 renders the confirm surface (the refusal IS the disclosure)", async () => {
    p134MutateAsync.mockClear();
    p134MutateAsync.mockRejectedValueOnce(typed409);

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
    });
    expect(screen.getByText(/BILL-000010/)).toBeInTheDocument();
    expect(screen.getByText(/2026-02-02/)).toBeInTheDocument();
    expect(screen.getByText(/2026-02-01 to 2026-02-28/)).toBeInTheDocument();
    expect(screen.getByText(/amendment flow \(F7\)/)).toBeInTheDocument();
    // the first attempt carried NO acknowledgement flag
    expect(p134MutateAsync).toHaveBeenCalledWith(
      expect.objectContaining({ acknowledge_filed_period: false })
    );
  });

  it("the acknowledged retry carries acknowledge_filed_period: true", async () => {
    p134MutateAsync.mockClear();
    p134MutateAsync.mockRejectedValueOnce(typed409);
    p134MutateAsync.mockResolvedValueOnce({});

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
    });

    await user.click(screen.getByTestId("filed-period-confirm-acknowledge"));

    await waitFor(() => {
      expect(p134MutateAsync).toHaveBeenCalledTimes(2);
    });
    expect(p134MutateAsync).toHaveBeenLastCalledWith(
      expect.objectContaining({ acknowledge_filed_period: true })
    );
    await waitFor(() => {
      expect(screen.queryByTestId("filed-period-confirm")).not.toBeInTheDocument();
    });
  });

  it("cancel dismisses the confirm — nothing retried", async () => {
    p134MutateAsync.mockClear();
    p134MutateAsync.mockRejectedValueOnce(typed409);

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
    });
    await user.click(screen.getByTestId("filed-period-confirm-cancel"));

    await waitFor(() => {
      expect(screen.queryByTestId("filed-period-confirm")).not.toBeInTheDocument();
    });
    expect(p134MutateAsync).toHaveBeenCalledTimes(1);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// P137/H-02 (the second leg) — the payments step-up branch
// ─────────────────────────────────────────────────────────────────────────────

describe("MakePaymentForm — P137 step-up prompt (the payments seam)", () => {
  const p137MutateAsync = vi.fn().mockResolvedValue({});

  beforeEach(() => {
    vi.clearAllMocks();
    mockMakePayment.mockReturnValue({
      mutateAsync: p137MutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
    mockBankAccounts.mockReturnValue({
      data: { results: [BANK_ACCOUNT], count: 1 },
      isLoading: false,
      error: null,
    });
    mockContacts.mockReturnValue({
      data: { results: [SUPPLIER], count: 1 }, isLoading: false,
    });
  });

  /** The shared submit prep (the P134 describe's own shape). */
  async function prepareSubmit() {
    const user = userEvent.setup();
    render(<MakePaymentForm orgId="550e8400-e29b-41d4-a716-446655440001" />);

    fireEvent.focus(screen.getByRole("combobox", { name: /search supplier/i }));
    fireEvent.mouseDown(await screen.findByRole("option", { name: /Globex Supplies/i }));
    await waitFor(() =>
      expect(screen.getByText(/Globex Supplies/)).toBeInTheDocument()
    );

    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "250");
    return user;
  }

  const typed403 = new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "payments" }
  );

  it("the typed 403 refusal renders the step-up prompt (the refusal IS the disclosure)", async () => {
    p137MutateAsync.mockClear();
    p137MutateAsync.mockRejectedValueOnce(typed403);

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    expect(screen.getByText(/payments action needs a fresh/i)).toBeInTheDocument();
  });

  it("the verified retry re-fires the same mutation (no flags ride the retry)", async () => {
    p137MutateAsync.mockClear();
    p137MutateAsync.mockRejectedValueOnce(typed403);
    p137MutateAsync.mockResolvedValueOnce({});

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    // the prompt posts the step-up itself (the component suite pins
    // that seam); here the verified retry re-fires the payment
    await user.type(screen.getByTestId("step-up-code"), "123456");

    // stub the step-up POST through the api module the prompt uses
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi.spyOn(apiMod.api, "post").mockResolvedValueOnce({});
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      await waitFor(() => {
        expect(p137MutateAsync).toHaveBeenCalledTimes(2);
      });
    } finally {
      postSpy.mockRestore();
    }
  });

  it("cancel dismisses the prompt (nothing re-fired)", async () => {
    p137MutateAsync.mockClear();
    p137MutateAsync.mockRejectedValueOnce(typed403);

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    await user.click(screen.getByTestId("step-up-cancel"));

    await waitFor(() => {
      expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    });
    expect(p137MutateAsync).toHaveBeenCalledTimes(1);
  });

  it("P174: a second typed 403 on the verified retry re-opens the prompt (never a silent dead end)", async () => {
    // P174 (the banking sid-seam web half): before the fix the retry's
    // catch closed the prompt with no seam feedback when the backend
    // refused again (the window expired mid-retry) — the user's only
    // surface was the hook's generic failure toast. The retry's catch
    // now re-arms the typed-403 branch: the refusal IS the disclosure.
    p137MutateAsync.mockClear();
    p137MutateAsync.mockRejectedValueOnce(typed403); // the first refusal → the prompt
    p137MutateAsync.mockRejectedValueOnce(typed403); // the retry's second refusal

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    await user.type(screen.getByTestId("step-up-code"), "123456");
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi.spyOn(apiMod.api, "post").mockResolvedValueOnce({});
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      // the retry fired (call 2) and met the same typed refusal —
      // the prompt must come BACK, never close silently
      await waitFor(() => {
        expect(p137MutateAsync).toHaveBeenCalledTimes(2);
      });
      await waitFor(() => {
        expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
      });
    } finally {
      postSpy.mockRestore();
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// P176 / Leg A — the 409-acknowledge retry matrix completion (the receive
// form's own rows mirrored: the typed-403 acknowledge re-arm, the
// verified-retry 409 surface, the duplicate-Alert gate)
// ─────────────────────────────────────────────────────────────────────────────

describe("MakePaymentForm — P176 the acknowledge-retry matrix", () => {
  const p176MutateAsync = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    mockMakePayment.mockReturnValue({
      mutateAsync: p176MutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
    mockBankAccounts.mockReturnValue({
      data: { results: [BANK_ACCOUNT], count: 1 },
      isLoading: false,
      error: null,
    });
    mockContacts.mockReturnValue({
      data: { results: [SUPPLIER], count: 1 },
      isLoading: false,
    });
    p176MutateAsync.mockResolvedValue({});
  });

  const ackDetails = {
    document_id: "77777777-7777-4777-8777-777777777777",
    document_number: "BILL-000010",
    tax_point_moved_to: "2026-02-02",
    filed_period: {
      period_start: "2026-02-01",
      period_end: "2026-02-28",
      status: "FILED",
      return_type: "F5",
    },
  };

  const typed409 = new ApiError(
    409,
    "This allocation moves the document's tax point into an already-filed GST period.",
    undefined,
    "tax_point_filed_period_ack_required",
    ackDetails
  );

  const typed403 = new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "payments" }
  );

  /** The shared submit prep (the P134/P137 describes' own shape). */
  async function prepareSubmit() {
    const user = userEvent.setup();
    render(<MakePaymentForm orgId="550e8400-e29b-41d4-a716-446655440001" />);

    fireEvent.focus(screen.getByRole("combobox", { name: /search supplier/i }));
    fireEvent.mouseDown(await screen.findByRole("option", { name: /Globex Supplies/i }));
    await waitFor(() =>
      expect(screen.getByText(/Globex Supplies/)).toBeInTheDocument()
    );

    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "250");
    return user;
  }

  it("P176: the acknowledge retry's typed 403 re-opens the step-up prompt (the P175 blast-radius fix)", async () => {
    p176MutateAsync.mockRejectedValueOnce(typed409); // the first attempt → the confirm
    p176MutateAsync.mockRejectedValueOnce(typed403); // the acknowledge retry → the 403

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
    });

    await user.click(screen.getByTestId("filed-period-confirm-acknowledge"));

    await waitFor(() => {
      expect(p176MutateAsync).toHaveBeenCalledTimes(2);
    });
    expect(p176MutateAsync).toHaveBeenLastCalledWith(
      expect.objectContaining({ acknowledge_filed_period: true })
    );
    // the prompt opens — the refusal IS the disclosure, never silence
    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
  });

  it("P176: the verified retry's typed 409 renders the confirm surface (no second click)", async () => {
    p176MutateAsync.mockRejectedValueOnce(typed403); // the first attempt → the prompt
    p176MutateAsync.mockRejectedValueOnce(typed409); // the verified retry → the 409

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    await user.type(screen.getByTestId("step-up-code"), "123456");
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi.spyOn(apiMod.api, "post").mockResolvedValueOnce({});
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      await waitFor(() => {
        expect(p176MutateAsync).toHaveBeenCalledTimes(2);
      });
      // the confirm surface renders the refusal's own disclosure
      await waitFor(() => {
        expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
      });
      expect(screen.getByText(/2026-02-02/)).toBeInTheDocument();
    } finally {
      postSpy.mockRestore();
    }
  });

  it("P176: the inline failure Alert does not render for the typed 403 (the duplicate-feedback gate)", async () => {
    p176MutateAsync.mockRejectedValueOnce(typed403);
    mockMakePayment.mockReturnValue({
      mutateAsync: p176MutateAsync,
      isError: true,
      isLoading: false,
      error: typed403,
    });

    await prepareSubmit();
    expect(screen.queryByText(/failed to make payment/i)).not.toBeInTheDocument();

    await userEvent.setup().click(screen.getByRole("button", { name: /make payment/i }));
    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    // still quiet — the prompt IS the feedback for this code
    expect(screen.queryByText(/failed to make payment/i)).not.toBeInTheDocument();
  });

  it("P176: the inline failure Alert renders for a generic error (the honest guard)", async () => {
    const genericError = new Error("the network is down");
    p176MutateAsync.mockRejectedValueOnce(genericError);
    mockMakePayment.mockReturnValue({
      mutateAsync: p176MutateAsync,
      isError: true,
      isLoading: false,
      error: genericError,
    });

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(p176MutateAsync).toHaveBeenCalledTimes(1);
    });
    expect(screen.getByText(/failed to make payment/i)).toBeInTheDocument();
  });

  it("P177: the enrolment refusal renders the enrolment-required panel (the login-page copy class)", async () => {
    // The registered forward item (the five-surface batch), mirrored
    // from the receive-payment twin: the typed 403
    // mfa_enrolment_required refusal renders the persistent enrolment
    // panel (the enrolment-window story + the manager-rescue remedy).
    // Today: nothing persistent renders (the P176 Alert gate
    // suppresses the inline surface for this code and no prompt
    // opens).
    const enrolment403 = new ApiError(
      403,
        "Your organisation requires two-factor authentication for your " +
        "role. Enable it within your enrolment window; past it, ask your " +
        "organisation manager to re-save the MFA policy to re-issue the " +
        "window.",
      undefined,
      "mfa_enrolment_required"
    );
    p176MutateAsync.mockRejectedValueOnce(enrolment403);

    const user = await prepareSubmit();
    await user.click(screen.getByRole("button", { name: /make payment/i }));

    await waitFor(() => {
      expect(p176MutateAsync).toHaveBeenCalledTimes(1);
    });
    await waitFor(() => {
      expect(
        screen.getByTestId("mfa-enrolment-required")
      ).toBeInTheDocument();
    });
    expect(
      screen.getByText(/within your enrolment window/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/organisation manager to re-save the MFA policy/i)
    ).toBeInTheDocument();
    // no code prompt for a member with no factor
    expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    await user.click(screen.getByTestId("mfa-enrolment-close"));
    await waitFor(() => {
      expect(
        screen.queryByTestId("mfa-enrolment-required")
      ).not.toBeInTheDocument();
    });
  });
});
