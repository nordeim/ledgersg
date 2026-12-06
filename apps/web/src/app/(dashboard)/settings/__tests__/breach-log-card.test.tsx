/**
 * P105-A — the DPO breach-log console's web surface: the records list
 * (the member read — the KEPT-either-way s26 trail), the log form's
 * typed inline errors, the s26B assessment flow, and the member-read /
 * manager-write contract (an ungated viewer sees the records but no
 * write affordances).
 */

import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BreachLogCard } from "../components/breach-log-card";
import type { BreachLogRow } from "@/hooks/use-pdpa";

const { __testHasPermission, __mocks } = vi.hoisted(() => ({
  __testHasPermission: vi.fn(() => true),
  __mocks: {
    list: vi.fn(),
    log: vi.fn(),
    assess: vi.fn(),
    toast: vi.fn(),
  },
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({ hasPermission: __testHasPermission }),
}));

vi.mock("@/hooks/use-pdpa", () => ({
  useBreachLog: () => __mocks.list(),
  useLogBreach: () => ({ mutateAsync: __mocks.log, isPending: false }),
  useAssessBreach: () => ({ mutateAsync: __mocks.assess, isPending: false }),
}));

vi.mock("@/components/ui/toast", () => ({
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  toast: (props: any) => <div data-testid="toast">{props.title}</div>,
}));

const ORG_ID = "11111111-1111-4111-8111-111111111111";

const ROW: BreachLogRow = {
  id: "33333333-3333-4333-8333-333333333333",
  reported_by_email: "dpo@ledgersg.sg",
  discovered_at: "2026-12-01T09:30:00Z",
  breach_class: "UNAUTHORISED_DISCLOSURE",
  affected_count: 640,
  is_significant_scale: true,
  description: "Misdirected statement envelope to the wrong customer.",
  containment_action: "Recalled; recipient confirmed destruction.",
  assessment_outcome: null,
  pdpc_notified_at: null,
  individuals_notified_at: null,
  status: "OPEN",
  created_at: "2026-12-01T09:35:00Z",
  updated_at: "2026-12-01T09:35:00Z",
};

const renderCard = () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <BreachLogCard orgId={ORG_ID} />
    </QueryClientProvider>
  );
};

beforeEach(() => {
  vi.clearAllMocks();
  __testHasPermission.mockReturnValue(true);
  __mocks.list.mockReturnValue({
    data: { results: [ROW], count: 1 },
    isLoading: false,
    isError: false,
  });
});

describe("P105-A: the breach-log card (the DPO console)", () => {
  it("renders the breach records for every member (the member read)", () => {
    renderCard();

    expect(screen.getByText(/Data-breach log/i)).toBeInTheDocument();
    // the select's options also carry the class strings — scope to the record row
    const row = screen.getByLabelText(/breach record UNAUTHORISED_DISCLOSURE/i);
    expect(within(row).getByText("OPEN")).toBeInTheDocument();
    expect(within(row).getByTestId("significant-scale")).toHaveTextContent(/PDPC duty/);
    expect(within(row).getByText(/Misdirected statement envelope/i)).toBeInTheDocument();
    expect(within(row).getByText(/dpo@ledgersg.sg/)).toBeInTheDocument();
  });

  it("renders the honest scope copy (the platform records, it does not detect)", () => {
    renderCard();

    expect(
      screen.getByText(/it does not detect breaches/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/not-notifiable/i)).toBeInTheDocument();
  });

  it("gates the log form + assess button on can_manage_org (the ungated viewer)", () => {
    __testHasPermission.mockReturnValue(false);
    renderCard();

    expect(screen.queryByLabelText("Log the suspected breach")).not.toBeInTheDocument();
    expect(screen.queryByLabelText("Record the s26B assessment")).not.toBeInTheDocument();
    expect(
      screen.getByText(/does not carry the manage-organisation permission/i)
    ).toBeInTheDocument();
    // the records themselves stay readable (the member read)
    expect(screen.getByLabelText(/breach record UNAUTHORISED_DISCLOSURE/i)).toBeInTheDocument();
  });

  it("surfaces the typed validation errors inline (the required description)", async () => {
    renderCard();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText(/Description/i), "A brief description.");
    await user.click(screen.getByLabelText("Log the suspected breach"));

    expect(screen.getByRole("alert")).toHaveTextContent(/discovery date\/time is required/i);
  });

  it("logs the breach through the mutation (the OPEN record)", async () => {
    __mocks.log.mockResolvedValue(ROW);
    renderCard();
    const user = userEvent.setup();

    await user.type(screen.getByLabelText(/Discovered at/i), "2026-12-01T09:30");
    await user.type(screen.getByLabelText(/Description/i), "Misdirected envelope.");
    await user.type(screen.getByLabelText(/Affected individuals/i), "4");
    await user.click(screen.getByLabelText("Log the suspected breach"));

    expect(__mocks.log).toHaveBeenCalledWith(
      expect.objectContaining({
        breach_class: "UNAUTHORISED_DISCLOSURE",
        affected_count: 4,
        description: "Misdirected envelope.",
      })
    );
  });

  it("assesses the record through the PATCH flow (the KEPT-either-way copy)", async () => {
    __mocks.assess.mockResolvedValue({ ...ROW, assessment_outcome: "NOT_NOTIFIABLE", status: "ASSESSED" });
    renderCard();
    const user = userEvent.setup();

    await user.click(screen.getByLabelText("Record the s26B assessment"));
    expect(screen.getByText(/Record the s26B assessment/i)).toBeInTheDocument();
    expect(screen.getByText(/KEPT either way/i)).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Record assessment" }));
    expect(__mocks.assess).toHaveBeenCalledWith(
      expect.objectContaining({ id: ROW.id, assessment_outcome: "NOT_NOTIFIABLE" })
    );
  });

  it("renders the calm empty state when there are no records", () => {
    __mocks.list.mockReturnValue({
      data: { results: [], count: 0 },
      isLoading: false,
      isError: false,
    });
    renderCard();

    expect(screen.getByLabelText("the empty state")).toHaveTextContent(
      /No breach records for this organisation/i
    );
  });
});
