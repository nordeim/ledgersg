import { describe, test, expect, vi, beforeEach, type Mock } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ReceivePaymentForm } from "../components/receive-payment-form";
import { useReceivePayment, useBankAccounts } from "@/hooks/use-banking";
import { ApiError } from "@/lib/api-client";

// Mock the hooks
vi.mock("@/hooks/use-banking", () => ({
  useReceivePayment: vi.fn(),
  useBankAccounts: vi.fn(),
}));

// P9/B-3: the contact picker's search hook (customer-side)
vi.mock("@/hooks/use-contacts", () => ({
  useContacts: vi.fn().mockReturnValue({ data: [], isLoading: false }),
}));

// P9/B-3b: the allocation section's document list. P44: the list carries
// the prefilled document as a REAL outstanding invoice — the deep link
// prefills an outstanding invoice of the chosen contact (the production
// truth), and the P44 visible-list guard prunes allocations the list
// does not show. The pre-P44 fixture returned an empty list while
// asserting an allocation rode the payload — the exact invisible-
// allocation hazard class the guard closes.
vi.mock("@/hooks/use-invoices", () => ({
  useInvoices: vi.fn().mockReturnValue({
    data: {
      results: [
        {
          id: "d-55555555-5555-4555-8555-555555555555",
          document_type: "SALES_INVOICE",
          document_number: "INV-000041",
          contact_id: "11111111-1111-4111-8111-111111111111",
          contact_name: "ABC Pte Ltd",
          issue_date: "2026-01-15",
          due_date: "2026-02-14",
          status: "APPROVED",
          status_display: "Approved",
          total_incl: "5400.0000",
          currency: "SGD",
          amount_paid: "400.0000",
          amount_due: "5000.0000",
        },
      ],
      count: 1,
    },
    isLoading: false,
  }),
}));

const mockUseBankAccounts = useBankAccounts as Mock;
const mockUseReceivePayment = useReceivePayment as Mock;

describe("ReceivePaymentForm", () => {
  const orgId = "550e8400-e29b-41d4-a716-446655440001";
  const mockBankAccounts = {
    results: [
      {
        id: "55555555-5555-4555-8555-555555555551",
        account_name: "DBS Operating Account",
        bank_name: "DBS",
      },
      {
        id: "55555555-5555-4555-8555-555555555552",
        account_name: "OCBC Savings",
        bank_name: "OCBC",
      },
    ],
    count: 2,
  };

  const mockMutateAsync = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    
    mockUseBankAccounts.mockReturnValue({
      data: mockBankAccounts,
      isLoading: false,
      error: null,
    });
    
    mockUseReceivePayment.mockReturnValue({
      mutateAsync: mockMutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
  });

  test("renders form fields", () => {
    render(<ReceivePaymentForm orgId={orgId} />);

    // Check for unique elements
    expect(screen.getByRole("heading", { name: /receive payment/i })).toBeInTheDocument();
    expect(
      screen.getByPlaceholderText("Search customers by name…")
    ).toBeInTheDocument();
    expect(screen.getByPlaceholderText("Additional notes...")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /receive payment/i })).toBeInTheDocument();
  });

  test("calls onCancel when cancel button is clicked", () => {
    const onCancel = vi.fn();
    render(<ReceivePaymentForm orgId={orgId} onCancel={onCancel} />);

    const cancelButton = screen.getByRole("button", { name: /cancel/i });
    fireEvent.click(cancelButton);

    expect(onCancel).toHaveBeenCalled();
  });

  test("P9/B-3b: prefilled allocations ride the payload (the Record Payment deep link)", async () => {
    render(
      <ReceivePaymentForm
        orgId={orgId}
        initialContactId="11111111-1111-4111-8111-111111111111"
        initialAllocations={[
          {
            document_id: "d-55555555-5555-4555-8555-555555555555",
            allocated_amount: "5000.00",
          },
        ]}
      />
    );

    // bank account (Radix select — keyboard pattern)
    const user = userEvent.setup();
    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "5000");

    fireEvent.submit(screen.getByRole("button", { name: /receive payment/i }).closest("form")!);

    await waitFor(() => {
      expect(mockMutateAsync).toHaveBeenCalledWith(
        expect.objectContaining({
          contact_id: "11111111-1111-4111-8111-111111111111",
          allocations: [
            {
              document_id: "d-55555555-5555-4555-8555-555555555555",
              allocated_amount: "5000.00",
            },
          ],
        })
      );
    });
  });
});
// ---------------------------------------------------------------------------
// P134 / audit-1 F-01 option (2): the typed-409 confirm-retry flow
// ---------------------------------------------------------------------------

describe("ReceivePaymentForm — P134 filed-period confirm-retry", () => {
  // the first describe's mockMutateAsync is scoped INSIDE it — this
  // block owns its own mutateAsync wired through the same module-level
  // mockUseReceivePayment.
  const p134MutateAsync = vi.fn();
  const orgId = "550e8400-e29b-41d4-a716-446655440001";

  beforeEach(() => {
    vi.clearAllMocks();
    mockUseBankAccounts.mockReturnValue({
      data: {
        results: [
          {
            id: "55555555-5555-4555-8555-555555555551",
            account_name: "DBS Operating Account",
            bank_name: "DBS",
          },
        ],
        count: 1,
      },
      isLoading: false,
      error: null,
    });
    mockUseReceivePayment.mockReturnValue({
      mutateAsync: p134MutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
    p134MutateAsync.mockResolvedValue({});
  });

  const ackDetails = {
    document_id: "55555555-5555-4555-8555-555555555555",
    document_number: "INV-000041",
    tax_point_moved_to: "2026-01-15",
    filed_period: {
      period_start: "2026-01-01",
      period_end: "2026-01-31",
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

  test("the typed 409 renders the confirm surface (the refusal IS the disclosure)", async () => {
    p134MutateAsync.mockRejectedValueOnce(typed409);

    render(
      <ReceivePaymentForm
        orgId={orgId}
        initialContactId="11111111-1111-4111-8111-111111111111"
        initialAllocations={[
          {
            document_id: "d-55555555-5555-4555-8555-555555555555",
            allocated_amount: "5000.00",
          },
        ]}
      />
    );

    const user = userEvent.setup();
    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "5000");

    fireEvent.submit(screen.getByRole("button", { name: /receive payment/i }).closest("form")!);

    // the confirm surface renders the refusal's own disclosure: the
    // filed period + the moved-to date + the F7 remedy copy.
    await waitFor(() => {
      expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
    });
    // getAllByText: the allocation list ALSO shows the document number —
    // the confirm's own paragraph is one of them.
    expect(screen.getAllByText(/INV-000041/).length).toBeGreaterThan(0);
    expect(screen.getByText(/2026-01-15/)).toBeInTheDocument();
    expect(screen.getByText(/2026-01-01 to 2026-01-31/)).toBeInTheDocument();
    expect(screen.getByText(/amendment flow \(F7\)/)).toBeInTheDocument();
    // the first attempt carried NO acknowledgement flag
    expect(p134MutateAsync).toHaveBeenCalledWith(
      expect.objectContaining({ acknowledge_filed_period: false })
    );
  });

  test("the acknowledged retry carries acknowledge_filed_period: true", async () => {
    p134MutateAsync.mockRejectedValueOnce(typed409);
    p134MutateAsync.mockResolvedValueOnce({});

    render(
      <ReceivePaymentForm
        orgId={orgId}
        initialContactId="11111111-1111-4111-8111-111111111111"
        initialAllocations={[
          {
            document_id: "d-55555555-5555-4555-8555-555555555555",
            allocated_amount: "5000.00",
          },
        ]}
      />
    );

    const user = userEvent.setup();
    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "5000");

    fireEvent.submit(screen.getByRole("button", { name: /receive payment/i }).closest("form")!);

    await waitFor(() => {
      expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
    });

    await user.click(screen.getByTestId("filed-period-confirm-acknowledge"));

    // the retry carries the flag; the confirm dismisses on success.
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

  test("cancel dismisses the confirm — nothing retried", async () => {
    p134MutateAsync.mockRejectedValueOnce(typed409);

    render(
      <ReceivePaymentForm
        orgId={orgId}
        initialContactId="11111111-1111-4111-8111-111111111111"
        initialAllocations={[
          {
            document_id: "d-55555555-5555-4555-8555-555555555555",
            allocated_amount: "5000.00",
          },
        ]}
      />
    );

    const user = userEvent.setup();
    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "5000");

    fireEvent.submit(screen.getByRole("button", { name: /receive payment/i }).closest("form")!);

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

describe("ReceivePaymentForm — P137 step-up prompt (the payments seam)", () => {
  const p137MutateAsync = vi.fn();
  const orgId = "550e8400-e29b-41d4-a716-446655440001";

  beforeEach(() => {
    vi.clearAllMocks();
    mockUseBankAccounts.mockReturnValue({
      data: {
        results: [
          {
            id: "55555555-5555-4555-8555-555555555551",
            account_name: "DBS Operating Account",
            bank_name: "DBS",
          },
        ],
        count: 1,
      },
      isLoading: false,
      error: null,
    });
    mockUseReceivePayment.mockReturnValue({
      mutateAsync: p137MutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
    p137MutateAsync.mockResolvedValue({});
  });

  const typed403 = new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "payments" }
  );

  /** The shared submit prep (the P134 describe's own shape). */
  async function prepareSubmit() {
    render(
      <ReceivePaymentForm
        orgId={orgId}
        initialContactId="11111111-1111-4111-8111-111111111111"
        initialAllocations={[
          {
            document_id: "d-55555555-5555-4555-8555-555555555555",
            allocated_amount: "5000.00",
          },
        ]}
      />
    );

    const user = userEvent.setup();
    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "5000");
    return user;
  }

  test("the typed 403 refusal renders the step-up prompt", async () => {
    p137MutateAsync.mockRejectedValueOnce(typed403);

    await prepareSubmit();
    fireEvent.submit(screen.getByRole("button", { name: /receive payment/i }).closest("form")!);

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    expect(screen.getByText(/payments action needs a fresh/i)).toBeInTheDocument();
  });

  test("the verified retry re-fires the same mutation (no flags ride the retry)", async () => {
    p137MutateAsync.mockRejectedValueOnce(typed403);
    p137MutateAsync.mockResolvedValueOnce({});

    const user = await prepareSubmit();
    fireEvent.submit(screen.getByRole("button", { name: /receive payment/i }).closest("form")!);

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    // the prompt posts the step-up itself; here the verified retry
    // re-fires the payment through the api spy
    await user.type(screen.getByTestId("step-up-code"), "123456");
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

  test("P174: a second typed 403 on the verified retry re-opens the prompt (never a silent dead end)", async () => {
    // P174 (the banking sid-seam web half): before the fix the retry's
    // catch closed the prompt with no seam feedback when the backend
    // refused again — the refusal now re-opens it (the P137 doctrine).
    p137MutateAsync.mockClear();
    p137MutateAsync.mockRejectedValueOnce(typed403); // the first refusal → the prompt
    p137MutateAsync.mockRejectedValueOnce(typed403); // the retry's second refusal

    const user = await prepareSubmit();
    fireEvent.submit(
      screen.getByRole("button", { name: /receive payment/i }).closest("form")!
    );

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
// P176 / Leg A — the 409-acknowledge retry matrix completion (the P175
// blast-radius fix: the typed-403 toast skip removed the acknowledge path's
// only feedback without adding the prompt handling the other retries got;
// the verified-retry 409 gap; the duplicate-Alert gate)
// ─────────────────────────────────────────────────────────────────────────────

describe("ReceivePaymentForm — P176 the acknowledge-retry matrix", () => {
  const p176MutateAsync = vi.fn();
  const orgId = "550e8400-e29b-41d4-a716-446655440001";

  beforeEach(() => {
    vi.clearAllMocks();
    mockUseBankAccounts.mockReturnValue({
      data: {
        results: [
          {
            id: "55555555-5555-4555-8555-555555555551",
            account_name: "DBS Operating Account",
            bank_name: "DBS",
          },
        ],
        count: 1,
      },
      isLoading: false,
      error: null,
    });
    mockUseReceivePayment.mockReturnValue({
      mutateAsync: p176MutateAsync,
      isError: false,
      isLoading: false,
      error: null,
    });
    p176MutateAsync.mockResolvedValue({});
  });

  const ackDetails = {
    document_id: "55555555-5555-4555-8555-555555555555",
    document_number: "INV-000041",
    tax_point_moved_to: "2026-01-15",
    filed_period: {
      period_start: "2026-01-01",
      period_end: "2026-01-31",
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
    render(
      <ReceivePaymentForm
        orgId={orgId}
        initialContactId="11111111-1111-4111-8111-111111111111"
        initialAllocations={[
          {
            document_id: "d-55555555-5555-4555-8555-555555555555",
            allocated_amount: "5000.00",
          },
        ]}
      />
    );

    const user = userEvent.setup();
    await user.click(screen.getByRole("combobox", { name: /bank account/i }));
    await user.keyboard("{ArrowDown}{Enter}");
    await user.type(screen.getByLabelText("Payment amount"), "5000");
    return user;
  }

  test("P176: the acknowledge retry's typed 403 re-opens the step-up prompt (the P175 blast-radius fix)", async () => {
    // The P175 toast skip removed the generic failure toast from this
    // path; the bare catch left the confirm disappearing with ZERO
    // feedback — the exact "silent dead end" class P175 claimed to have
    // eliminated. The prompt must open.
    p176MutateAsync.mockRejectedValueOnce(typed409); // the first attempt → the confirm
    p176MutateAsync.mockRejectedValueOnce(typed403); // the acknowledge retry → the 403

    const user = await prepareSubmit();
    fireEvent.submit(
      screen.getByRole("button", { name: /receive payment/i }).closest("form")!
    );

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

  test("P176: the verified retry's typed 409 renders the confirm surface (no second click)", async () => {
    // The step-up window is fresh after the verify; the gate passes and
    // the crossing check can fire — the confirm surface must render on
    // the RETRY, not only on a fresh first attempt.
    p176MutateAsync.mockRejectedValueOnce(typed403); // the first attempt → the prompt
    p176MutateAsync.mockRejectedValueOnce(typed409); // the verified retry → the 409

    const user = await prepareSubmit();
    fireEvent.submit(
      screen.getByRole("button", { name: /receive payment/i }).closest("form")!
    );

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
      expect(screen.getByText(/2026-01-15/)).toBeInTheDocument();
    } finally {
      postSpy.mockRestore();
    }
  });

  test("P176: the inline failure Alert does not render for the typed 403 (the duplicate-feedback gate)", async () => {
    // The P175 toast skip fixed the TOAST duplication; the inline
    // isError Alert still renders ALONGSIDE the prompt (two red panels).
    // The gate: a typed step-up refusal renders the prompt, never the
    // generic Alert.
    p176MutateAsync.mockRejectedValueOnce(typed403);
    mockUseReceivePayment.mockReturnValue({
      mutateAsync: p176MutateAsync,
      isError: true,
      isLoading: false,
      error: typed403,
    });

    await prepareSubmit();
    // the Alert is quiet even with isError=true (the typed-code gate)
    expect(screen.queryByText(/failed to receive payment/i)).not.toBeInTheDocument();

    fireEvent.submit(
      screen.getByRole("button", { name: /receive payment/i }).closest("form")!
    );
    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    // still quiet — the prompt IS the feedback for this code
    expect(screen.queryByText(/failed to receive payment/i)).not.toBeInTheDocument();
  });

  test("P176: the inline failure Alert renders for a generic error (the honest guard)", async () => {
    const genericError = new Error("the network is down");
    p176MutateAsync.mockRejectedValueOnce(genericError);
    mockUseReceivePayment.mockReturnValue({
      mutateAsync: p176MutateAsync,
      isError: true,
      isLoading: false,
      error: genericError,
    });

    await prepareSubmit();
    fireEvent.submit(
      screen.getByRole("button", { name: /receive payment/i }).closest("form")!
    );

    await waitFor(() => {
      expect(p176MutateAsync).toHaveBeenCalledTimes(1);
    });
    // a non-typed failure keeps its surface (never a silent swallow)
    expect(screen.getByText(/failed to receive payment/i)).toBeInTheDocument();
  });

  test("P177: the enrolment refusal renders the enrolment-required panel (the login-page copy class)", async () => {
    // The registered forward item (the five-surface batch): the typed
    // 403 mfa_enrolment_required refusal — an MFA-policy-gated org
    // whose actor has NO device — renders the persistent enrolment
    // panel (the enrolment-window story + the manager-rescue remedy),
    // never a vanishing toast as the only feedback. Today: nothing
    // persistent renders (the P176 Alert gate suppresses the inline
    // surface for this code and no prompt opens).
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
    fireEvent.submit(
      screen.getByRole("button", { name: /receive payment/i }).closest("form")!
    );

    await waitFor(() => {
      expect(p176MutateAsync).toHaveBeenCalledTimes(1);
    });
    // the panel renders — the refusal IS the disclosure
    await waitFor(() => {
      expect(
        screen.getByTestId("mfa-enrolment-required")
      ).toBeInTheDocument();
    });
    // the enrolment-window story + the manager-rescue remedy (the
    // login-page P157 copy class)
    expect(
      screen.getByText(/within your enrolment window/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/organisation manager to re-save the MFA policy/i)
    ).toBeInTheDocument();
    // the step-up prompt does NOT render (the member has no factor —
    // the code input would be a dead end)
    expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    // the panel closes (the honest affordance)
    await user.click(screen.getByTestId("mfa-enrolment-close"));
    await waitFor(() => {
      expect(
        screen.queryByTestId("mfa-enrolment-required")
      ).not.toBeInTheDocument();
    });
  });

  test("P177: the acknowledge retry's enrolment refusal renders the panel (every retry path)", async () => {
    // The P176 pattern doctrine: every retry path handles the typed
    // refusals it can meet. The acknowledge retry (the typed-409
    // confirm surface's "I understand, proceed") can meet the
    // enrolment refusal — the panel renders there too.
    const enrolment403 = new ApiError(
      403,
        "Your organisation requires two-factor authentication for your " +
        "role.",
      undefined,
      "mfa_enrolment_required"
    );
    p176MutateAsync.mockRejectedValueOnce(typed409); // the first attempt → the confirm
    p176MutateAsync.mockRejectedValueOnce(enrolment403); // the acknowledge retry → enrolment

    await prepareSubmit();
    fireEvent.submit(
      screen.getByRole("button", { name: /receive payment/i }).closest("form")!
    );

    await waitFor(() => {
      expect(screen.getByTestId("filed-period-confirm")).toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId("filed-period-confirm-acknowledge"));

    await waitFor(() => {
      expect(p176MutateAsync).toHaveBeenCalledTimes(2);
    });
    await waitFor(() => {
      expect(
        screen.getByTestId("mfa-enrolment-required")
      ).toBeInTheDocument();
    });
  });
});
