/**
 * P310 (Wave D1) — the bank card's headline figure is the
 * ledger-derived CURRENT balance (the 2026-12-26 audit reports 4/5's
 * H-03/H-07 row, r4 verified live: after a S$327 receipt the card
 * read "S$ 0.00" — the OPENING balance shown as the account's
 * balance). The opening balance stays labeled as the opening figure.
 */
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import { BankingClient } from "../banking-client";

const ACCOUNT = {
  id: "11111111-1111-4111-8111-111111111111",
  org: "org-123",
  account_name: "Operating Account",
  bank_name: "DBS Bank",
  account_number: "1234567890",
  bank_code: "7171",
  branch_code: "001",
  currency: "SGD",
  gl_account: "11111111-1111-4111-8111-111111111111",
  paynow_type: "UEN",
  paynow_id: "12345678A",
  is_default: true,
  is_active: true,
  opening_balance: "0.0000",
  opening_balance_date: "2026-01-01",
  // the ledger-derived live figure — the receipt posted, the card must
  // show it (the audit's exact 0.00-vs-327.00 exhibit)
  current_balance: "327.00",
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-01T00:00:00Z",
} as const;

vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: { id: "org-123", name: "Test Org" },
    isLoading: false,
    hasPermission: (permission: string) => permission === "can_manage_banking",
  }),
}));

vi.mock("@/hooks/use-accounts", () => ({
  useAccounts: () => ({ data: [], isLoading: false }),
}));

vi.mock("@/hooks/use-banking", () => ({
  useBankAccounts: () => ({
    data: { results: [ACCOUNT], count: 1 },
    isLoading: false,
    error: null,
    refetch: () => Promise.resolve({} as never),
  }),
  useCreateBankAccount: () => ({ mutate: vi.fn(), isPending: false }),
  useUpdateBankAccount: () => ({ mutate: vi.fn(), isPending: false }),
  useDeactivateBankAccount: () => ({
    mutateAsync: vi.fn().mockResolvedValue({}),
    isPending: false,
  }),
  usePayments: () => ({
    data: { results: [], count: 0 },
    isLoading: false,
    error: null,
    refetch: () => Promise.resolve({} as never),
  }),
  useBankTransactions: () => ({
    data: { results: [], count: 0 },
    isLoading: false,
    error: null,
    refetch: () => Promise.resolve({} as never),
  }),
  useOrganisation: () => ({ data: undefined, isLoading: false }),
}));

function renderWithProviders() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <BankingClient />
    </QueryClientProvider>,
  );
}

describe("P310 — the bank card's headline is the current balance", () => {
  it("renders the ledger-derived figure as the headline (never the opening balance unlabeled)", () => {
    renderWithProviders();
    // the headline carries the ledger-derived 327.00
    expect(screen.getByText(/S\$ 327\.00/)).toBeInTheDocument();
    // the opening figure is labeled as the opening figure (never the
    // card's headline — the audit's exhibit)
    expect(screen.getByText(/Opening 0\.00/)).toBeInTheDocument();
  });
});
