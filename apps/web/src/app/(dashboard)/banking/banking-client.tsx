"use client";

import * as React from "react";
import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Plus, Landmark, CreditCard, ArrowLeftRight, Loader2, AlertTriangle, Building2, Upload, Pencil, UserX } from "lucide-react";
import { useAuth } from "@/providers/auth-provider";
import { toast } from "@/hooks/use-toast";
import { useBankAccounts, useDeactivateBankAccount } from "@/hooks/use-banking";
import { formatOpeningBalance, type BankAccount } from "@/shared/schemas/bank-account";
import { PaymentList } from "./components/payment-list";
import { PaymentFilters } from "./components/payment-filters";
import { ReceivePaymentForm } from "./components/receive-payment-form";
import { MakePaymentForm } from "./components/make-payment-form";
import { TransactionList } from "./components/transaction-list";
import { TransactionFilters, type TransactionFilters as TransactionFiltersType } from "./components/transaction-filters";
import { ReconciliationSummary } from "./components/reconciliation-summary";
import { ImportTransactionsForm } from "./components/import-transactions-form";
import { ReconcileForm } from "./components/reconcile-form";
import { BankAccountDialog } from "./components/bank-account-dialog";
import type { BankTransaction } from "@/shared/schemas";

export function BankingClient() {
  const { currentOrg, isLoading: authLoading } = useAuth();
  const orgId = currentOrg?.id ?? null;

  // P9/B-3b: the invoice detail's Record Payment deep link
  // (?receive=1&…) must LAND on the payments tab — the params are read in
  // PaymentsTab, which never mounts while the accounts tab is default.
  const searchParams = useSearchParams();
  const defaultTab = searchParams.get("receive") === "1" ? "payments" : "accounts";

  const { data: accountsData, isLoading, error } = useBankAccounts(orgId, {
    is_active: true,
  });

  if (authLoading) {
    return (
      <div role="status" aria-live="polite" className="flex items-center justify-center h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-accent-primary" aria-hidden />
        <span className="sr-only">Loading banking…</span>
      </div>
    );
  }

  if (!orgId) {
    return (
      <div className="flex items-center justify-center h-[60vh]">
        <div className="text-center">
          <AlertTriangle className="h-12 w-12 text-warning mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-text-primary mb-2">
            No Organisation Selected
          </h2>
          <p className="text-text-secondary">
            Please select an organisation to view banking
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-text-primary">
            Banking
          </h1>
          <p className="text-sm text-text-secondary mt-1">
            Manage bank accounts, payments, and reconciliation
          </p>
        </div>
      </div>

      {/* Tabs */}
      <Tabs defaultValue={defaultTab} className="w-full">
        <TabsList className="grid w-full max-w-md grid-cols-3">
          <TabsTrigger value="accounts" className="gap-2">
            <Building2 className="h-4 w-4" />
            Accounts
          </TabsTrigger>
          <TabsTrigger value="payments" className="gap-2">
            <CreditCard className="h-4 w-4" />
            Payments
          </TabsTrigger>
          <TabsTrigger value="transactions" className="gap-2">
            <ArrowLeftRight className="h-4 w-4" />
            Transactions
          </TabsTrigger>
        </TabsList>

        {/* Bank Accounts Tab */}
        <TabsContent value="accounts">
          <BankAccountsTab
            accountsData={accountsData}
            isLoading={isLoading}
            error={error}
          />
        </TabsContent>

        {/* Payments Tab */}
        <TabsContent value="payments">
          <PaymentsTab />
        </TabsContent>

        {/* Bank Transactions Tab */}
        <TabsContent value="transactions">
          <BankTransactionsTab />
        </TabsContent>
      </Tabs>
    </div>
  );
}

// ============================================
// BANK ACCOUNTS TAB
// ============================================

interface BankAccountsTabProps {
  accountsData: { results: BankAccount[]; count: number } | undefined;
  isLoading: boolean;
  error: Error | null;
}

function BankAccountsTab({ accountsData, isLoading, error }: BankAccountsTabProps) {
  // P11/L-1: Edit/Deactivate are banking-manager acts — members saw the
  // buttons and got 403 error toasts (the backend gates can_manage_banking).
  const { hasPermission } = useAuth();
  const canManageBanking = hasPermission("can_manage_banking");
  const { currentOrg } = useAuth();
  const orgId = currentOrg?.id ?? null;
  const [showAccountDialog, setShowAccountDialog] = useState(false);
  // P10/M-6: row-level corrections — Edit opens the dialog prefilled;
  // Deactivate is confirm-gated (the contacts pattern).
  const [editing, setEditing] = useState<BankAccount | null>(null);
  const [deactivating, setDeactivating] = useState<BankAccount | null>(null);

  let content: React.ReactNode;
  if (isLoading) {
    content = (
      <Card className="border-border bg-carbon rounded-sm">
        <CardContent className="py-12">
          <div
            role="status"
            aria-live="polite"
            data-testid="accounts-loading-skeleton"
            className="flex items-center justify-center"
          >
            <Loader2 className="h-8 w-8 animate-spin text-accent-primary" aria-hidden />
            <span className="sr-only">Loading bank accounts…</span>
          </div>
        </CardContent>
      </Card>
    );
  } else if (error) {
    content = (
      <Card className="border-border bg-carbon rounded-sm">
        <CardContent className="py-12">
          <div className="text-center">
            <AlertTriangle className="h-12 w-12 text-alert mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-text-primary mb-2">
              Failed to load bank accounts
            </h3>
            <p className="text-text-secondary">Please try refreshing the page</p>
          </div>
        </CardContent>
      </Card>
    );
  } else if (!accountsData || accountsData.count === 0) {
    content = (
      <Card className="border-border bg-carbon rounded-sm">
        <CardContent className="py-12">
          <div className="text-center">
            <Landmark className="h-12 w-12 text-text-muted mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-text-primary mb-2">
              No bank accounts
            </h3>
            <p className="text-text-secondary mb-4">
              Add your first bank account to start tracking transactions
            </p>
            <Button
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              onClick={() => setShowAccountDialog(true)}
            >
              <Plus className="h-4 w-4 mr-2" />
              Add Bank Account
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  } else {
    content = (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="font-display text-lg text-text-primary">
          Bank Accounts ({accountsData.count})
        </CardTitle>
        <Button
          size="sm"
          type="button"
          className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
          onClick={() => setShowAccountDialog(true)}
        >
          <Plus className="h-4 w-4 mr-2" />
          Add Account
        </Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {accountsData.results.map((account) => (
            <div
              key={account.id}
              className="flex items-center justify-between gap-4 p-4 rounded-sm border border-border bg-surface hover:border-accent-primary/50 transition-colors"
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-medium text-text-primary">
                    {account.account_name}
                  </span>
                  {account.is_default && (
                    <Badge variant="outline" className="text-xs rounded-sm">
                      Default
                    </Badge>
                  )}
                </div>
                <div className="text-sm text-text-secondary">
                  {account.bank_name} &bull; {account.account_number}
                </div>
                {account.paynow_type && (
                  <div className="flex items-center gap-1 mt-1">
                    <Badge variant="secondary" className="text-xs rounded-sm">
                      PayNow
                    </Badge>
                    <span className="text-xs text-text-muted">
                      {account.paynow_type}
                    </span>
                  </div>
                )}
              </div>
              <div className="text-right">
                {/* P310 (Wave D1, the audits' H-03/H-07 row): the */}
                {/* ledger-derived CURRENT balance is the card's headline */}
                {/* figure; the opening balance stays labeled as the */}
                {/* opening figure (never shown as the account's balance). */}
                <div className="font-mono text-lg font-medium text-text-primary tabular-nums">
                  S$ {formatOpeningBalance(account.current_balance)}
                </div>
                <div className="text-xs text-text-muted">
                  {account.currency} &bull; Opening{" "}
                  {formatOpeningBalance(account.opening_balance)}
                </div>
              </div>
              <div className="flex flex-col sm:flex-row gap-1 shrink-0">
                {canManageBanking && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    className="rounded-sm border-border h-8"
                    aria-label={`Edit ${account.account_name}`}
                    onClick={() => setEditing(account)}
                  >
                    <Pencil className="h-3.5 w-3.5" aria-hidden />
                    Edit
                  </Button>
                )}
                {canManageBanking && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    className="rounded-sm border-border h-8 text-alert hover:text-alert"
                    aria-label={`Deactivate ${account.account_name}`}
                    onClick={() => setDeactivating(account)}
                  >
                    <UserX className="h-3.5 w-3.5" aria-hidden />
                    Deactivate
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
    );
  }

  // The dialog is reachable from every branch (the empty state's CTA too).
  // The key forces a remount when switching edit targets so the prefill
  // initializer reruns with the right account.
  return (
    <>
      {content}
      {orgId && (
        <BankAccountDialog
          key={editing?.id ?? "new"}
          open={showAccountDialog || !!editing}
          onOpenChange={(open) => {
            if (!open) {
              setShowAccountDialog(false);
              setEditing(null);
            }
          }}
          orgId={orgId}
          account={editing}
        />
      )}

      {/* P10/M-6: deactivate confirm (the contacts pattern) */}
      <Dialog
        open={!!deactivating}
        onOpenChange={(open) => !open && setDeactivating(null)}
      >
        <DialogContent className="border-border bg-carbon rounded-sm max-w-md">
          <DialogHeader>
            <DialogTitle className="font-display text-xl text-text-primary">
              Deactivate bank account
            </DialogTitle>
            <DialogDescription>
              Deactivate this account? {deactivating?.account_name} will be
              hidden from the accounts list and payment forms; existing
              transactions and reconciliations keep their history.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              className="rounded-sm border-border"
              onClick={() => setDeactivating(null)}
            >
              Cancel
            </Button>
            <DeactivateAccountButton
              orgId={orgId ?? ""}
              accountId={deactivating?.id ?? ""}
              onDone={() => setDeactivating(null)}
            />
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  );
}

function DeactivateAccountButton({
  orgId,
  accountId,
  onDone,
}: {
  orgId: string;
  accountId: string;
  onDone: () => void;
}) {
  const deactivate = useDeactivateBankAccount(orgId, accountId);
  return (
    <Button
      type="button"
      className="rounded-sm bg-alert text-void hover:bg-alert/90"
      disabled={deactivate.isPending}
      onClick={() => {
        deactivate.mutateAsync().then(onDone).catch((err) => {
          toast({
            title: "Deactivate failed",
            description: err instanceof Error ? err.message : "Please try again.",
            variant: "error",
          });
        });
      }}
    >
      {deactivate.isPending ? (
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
      ) : (
        "Deactivate"
      )}
    </Button>
  );
}

// ============================================
// PAYMENTS TAB (Implemented)
// ============================================

function PaymentsTab() {
  const { currentOrg } = useAuth();
  const orgId = currentOrg?.id ?? null;
  const [showMakeForm, setShowMakeForm] = useState(false);
  // P9/B-3b: the invoice detail's Record Payment action deep-links here
  // prefilled (?receive=1&contact=…&document=…&amount=…).
  // P17/FE-M2: derived during render (no cascading setState in an effect —
  // the react.dev "derive state during render" contract; the URL params
  // are fixed for a page view, so first-render derivation is exact).
  const searchParams = useSearchParams();
  const prefillContact = searchParams.get("receive") === "1" ? searchParams.get("contact") : null;
  const prefillDocument = searchParams.get("document") ?? "";
  const prefillAmount = searchParams.get("amount") ?? "";
  const [prefill, setPrefill] = useState<{
    contactId: string;
    allocations: { document_id: string; allocated_amount: string }[];
  } | null>(
    prefillContact
      ? {
          contactId: prefillContact,
          allocations: prefillDocument
            ? [{ document_id: prefillDocument, allocated_amount: prefillAmount }]
            : [],
        }
      : null
  );
  const [showReceiveForm, setShowReceiveForm] = useState(prefill !== null);
  const [paymentFilters, setPaymentFilters] = useState<{
    payment_type?: "RECEIVED" | "MADE";
    is_reconciled?: boolean | null;
    date_from?: string;
    date_to?: string;
  }>({
    payment_type: undefined,
    is_reconciled: null,
  });

  if (!orgId) {
    return (
      <Card className="border-border bg-carbon rounded-sm">
        <CardContent className="py-12 text-center">
          <AlertTriangle className="h-12 w-12 text-warning mx-auto mb-4" />
          <p className="text-text-secondary">No organisation selected</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      {/* Receive-payment modal — P19/FE-H1: the hand-rolled fixed div
          (no focus trap, no Escape, no dialog semantics) replaced with
          the Radix Dialog primitive the repo's own discipline mandates. */}
      {showReceiveForm && (
        <Dialog
          open
          onOpenChange={(open) => {
            if (!open) {
              setShowReceiveForm(false);
              setPrefill(null);
            }
          }}
        >
          <DialogContent
            aria-label="Receive Payment"
            aria-describedby={undefined}
            className="max-w-2xl max-h-[90vh] overflow-y-auto p-0 border-0 bg-transparent shadow-none"
          >
            {/* P285/A5 (reports 4 F-M02 note, 6 L02): the sr-only
                DialogTitle satisfies Radix's accessible-name contract
                (the form renders its own visual header inside — the
                warning is gone, the label stays). P298/Wave D (report
                2's L-02): aria-describedby={undefined} closes the
                Description half of the same warning — the form-titled
                dialogs intentionally carry no description. */}
            <DialogTitle className="sr-only">Receive Payment</DialogTitle>
            <ReceivePaymentForm
              orgId={orgId}
              initialContactId={prefill?.contactId}
              initialAllocations={prefill?.allocations}
              onSuccess={() => {
                setShowReceiveForm(false);
                setPrefill(null);
              }}
              onCancel={() => {
                setShowReceiveForm(false);
                setPrefill(null);
              }}
            />
          </DialogContent>
        </Dialog>
      )}

      {/* P9/B-5: the Make Payment button finally has its form (the state
          existed but nothing rendered from it). P19/FE-H1: Radix Dialog. */}
      {showMakeForm && (
        <Dialog
          open
          onOpenChange={(open) => {
            if (!open) setShowMakeForm(false);
          }}
        >
          <DialogContent
            aria-label="Make Payment"
            aria-describedby={undefined}
            className="max-w-2xl max-h-[90vh] overflow-y-auto p-0 border-0 bg-transparent shadow-none"
          >
            {/* P298/Wave D (report 2's L-02): the description-less
                dialog declares itself (aria-describedby={undefined})
                — the Radix warning dies, the sr-only title stays. */}
            <DialogTitle className="sr-only">Make Payment</DialogTitle>
            <MakePaymentForm
              orgId={orgId}
              onSuccess={() => setShowMakeForm(false)}
              onCancel={() => setShowMakeForm(false)}
            />
          </DialogContent>
        </Dialog>
      )}

      <PaymentFilters 
        filters={{
          payment_type: paymentFilters.payment_type === undefined ? "ALL" : paymentFilters.payment_type,
          is_reconciled: paymentFilters.is_reconciled,
          date_from: paymentFilters.date_from,
          date_to: paymentFilters.date_to,
        }}
        onChange={(newFilters) => {
          setPaymentFilters({
            payment_type: newFilters.payment_type === "ALL" ? undefined : newFilters.payment_type,
            is_reconciled: newFilters.is_reconciled,
            date_from: newFilters.date_from,
            date_to: newFilters.date_to,
          });
        }}
      />
      
      <Card className="border-border bg-carbon rounded-sm">
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle className="font-display text-lg text-text-primary">
            Payments
          </CardTitle>
          <div className="flex gap-2">
            <Button
              onClick={() => setShowReceiveForm(true)}
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
            >
              <Plus className="h-4 w-4 mr-2" />
              Receive Payment
            </Button>
            <Button
              onClick={() => setShowMakeForm(true)}
              variant="outline"
              className="rounded-sm"
            >
              <Plus className="h-4 w-4 mr-2" />
              Make Payment
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <PaymentList orgId={orgId} filters={paymentFilters} />
        </CardContent>
      </Card>
    </div>
  );
}

// ============================================
// BANK TRANSACTIONS TAB (Implemented)
// ============================================

function BankTransactionsTab() {
  const { currentOrg } = useAuth();
  const orgId = currentOrg?.id ?? null;

  const [showImportForm, setShowImportForm] = useState(false);
  const [showReconcileForm, setShowReconcileForm] = useState(false);
  const [selectedTransaction, setSelectedTransaction] = useState<BankTransaction | null>(null);

  const [transactionFilters, setTransactionFilters] = useState<TransactionFiltersType>({
    bank_account_id: undefined,
    is_reconciled: null,
    unreconciled_only: false,
    date_from: undefined,
    date_to: undefined,
  });

  const { data: accountsData } = useBankAccounts(orgId, { is_active: true });
  const bankAccounts = accountsData?.results || [];

  if (!orgId) {
    return (
      <Card className="border-border bg-carbon rounded-sm">
        <CardContent className="py-12 text-center">
          <AlertTriangle className="h-12 w-12 text-warning mx-auto mb-4" />
          <p className="text-text-secondary">No organisation selected</p>
        </CardContent>
      </Card>
    );
  }

  const handleTransactionClick = (transaction: BankTransaction) => {
    setSelectedTransaction(transaction);
    setShowReconcileForm(true);
  };

  const handleCloseReconcileForm = () => {
    setShowReconcileForm(false);
    setSelectedTransaction(null);
  };

  return (
    <div className="space-y-4">
      {/* Import Modal — P19/FE-H1: Radix Dialog. */}
      {showImportForm && (
        <Dialog
          open
          onOpenChange={(open) => {
            if (!open) setShowImportForm(false);
          }}
        >
          <DialogContent
            aria-label="Import Statement"
            aria-describedby={undefined}
            className="max-w-lg max-h-[90vh] overflow-y-auto p-0 border-0 bg-transparent shadow-none"
          >
            {/* P298/Wave D (report 2's L-02): the description-less
                dialog declares itself (aria-describedby={undefined})
                — the Radix warning dies, the sr-only title stays. */}
            <DialogTitle className="sr-only">Import Statement</DialogTitle>
            <ImportTransactionsForm
              orgId={orgId}
              onSuccess={() => setShowImportForm(false)}
              onCancel={() => setShowImportForm(false)}
            />
          </DialogContent>
        </Dialog>
      )}

      {/* Reconcile Modal — P19/FE-H1: Radix Dialog. */}
      {showReconcileForm && selectedTransaction && (
        <Dialog
          open
          onOpenChange={(open) => {
            if (!open) handleCloseReconcileForm();
          }}
        >
          <DialogContent
            aria-label="Reconcile Transaction"
            aria-describedby={undefined}
            className="max-w-2xl max-h-[90vh] overflow-y-auto p-0 border-0 bg-transparent shadow-none"
          >
            {/* P298/Wave D (report 2's L-02): the description-less
                dialog declares itself (aria-describedby={undefined})
                — the Radix warning dies, the sr-only title stays. */}
            <DialogTitle className="sr-only">
              Reconcile Transaction
            </DialogTitle>
            <ReconcileForm
              transaction={selectedTransaction}
              orgId={orgId}
              onClose={handleCloseReconcileForm}
            />
          </DialogContent>
        </Dialog>
      )}

      {/* Reconciliation Summary */}
      <ReconciliationSummary
        orgId={orgId}
        bankAccountId={transactionFilters.bank_account_id}
      />

      {/* Transaction Filters */}
      <TransactionFilters
        filters={transactionFilters}
        onChange={setTransactionFilters}
        bankAccounts={bankAccounts}
      />

      {/* Transaction List Card */}
      <Card className="border-border bg-carbon rounded-sm">
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle className="font-display text-lg text-text-primary">
            Bank Transactions
          </CardTitle>
          <Button
            onClick={() => setShowImportForm(true)}
            className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
          >
            <Upload className="h-4 w-4 mr-2" />
            Import Statement
          </Button>
        </CardHeader>
        <CardContent>
          <TransactionList
            orgId={orgId}
            filters={transactionFilters}
            onTransactionClick={handleTransactionClick}
            onImportClick={() => setShowImportForm(true)}
          />
        </CardContent>
      </Card>
    </div>
  );
}

export default BankingClient;
