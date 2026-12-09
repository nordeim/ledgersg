"use client";

import { useState } from "react";
import { Building2, Loader2 } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";
import { classificationOf, useOrgPolicies, useSaveClassification } from "@/hooks/use-policies";

/**
 * P157 (the P156 forward register's #2) — the Settings "GST
 * classification" card: the `gst_org_classification` policy key's UI.
 * DISCLOSURE-ONLY by design (the P156 decision holds): the
 * classification drives the F5 apportionment workings' reg-34 caveat
 * (the live notice vs the generic one); the computed figures never
 * move — a regulation 34 business overrides Box 7 through the
 * REVIEWED box-override path, which stays the remedy. Every member
 * reads; the save is can_manage_org-gated (the backend PUT's gate).
 */

const STANDARD = "standard";
const REG_34 = "regulation_34_business";

export function GstClassificationCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");

  const { data: policies, isLoading } = useOrgPolicies(orgId);
  const saveClassification = useSaveClassification(orgId);

  // the stored classification IS the rendered pick until the user
  // edits (the derived shape — no effect-synced copy of server data);
  // `edit` holds only the uncommitted delta and resets on save
  const stored = classificationOf(policies?.results);
  const [edit, setEdit] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const pick = edit ?? stored;

  const choose = (value: string) => {
    if (!canManage) return;
    setEdit(value);
    setError(null);
  };

  const save = () => {
    setError(null);
    saveClassification.mutate(pick, {
      onSuccess: () => setEdit(null),
      onError: (err) => {
        if (err instanceof ApiError) setError(err.message);
        else setError("The classification could not be saved — try again.");
      },
    });
  };

  return (
    <Card data-testid="gst-classification-card">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="flex items-center gap-2 text-base">
          <Building2 className="size-4" aria-hidden />
          GST classification
        </CardTitle>
        <Badge
          variant={stored === REG_34 ? "default" : "secondary"}
          data-testid="gst-classification-badge"
        >
          {stored === REG_34 ? "Regulation 34 business" : "Standard"}
        </Badge>
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-sm text-text-secondary">
          Whether the business is a regulation 34 business (IRAS partial-
          exemption guide para 5.1 — banks, insurers, pawnbrokers, debt
          factors and the like). The classification drives the F5
          apportionment disclosure only — the computed figures never
          change; a regulation 34 business overrides Box 7 through the
          reviewed box-override path.
        </p>
        {isLoading ? (
          <div className="flex items-center gap-2 text-sm text-text-secondary">
            <Loader2 className="size-4 animate-spin" aria-hidden /> Loading…
          </div>
        ) : (
          <div className="grid gap-2 sm:grid-cols-2" data-testid="gst-classification-options">
            {[
              { value: STANDARD, label: "Standard business", hint: "The reg-33 numerator treatment applies when the Regulation 35 Test passes." },
              { value: REG_34, label: "Regulation 34 business", hint: "The reg-33 numerator treatment does not apply; override Box 7 via the reviewed path." },
            ].map((option) => {
              const isOn = pick === option.value;
              return (
                <button
                  key={option.value}
                  type="button"
                  onClick={() => choose(option.value)}
                  disabled={!canManage || saveClassification.isPending}
                  aria-pressed={isOn}
                  className={
                    "rounded-md border px-3 py-2 text-left text-sm transition-colors " +
                    (isOn
                      ? "border-success bg-success/10"
                      : "border-border bg-surface hover:bg-surface-secondary") +
                    " disabled:cursor-not-allowed disabled:opacity-60"
                  }
                  data-testid={`gst-classification-option-${option.value}`}
                >
                  <span className="font-medium">{option.label}</span>
                  <span className="mt-1 block text-xs text-text-secondary">
                    {option.hint}
                  </span>
                </button>
              );
            })}
          </div>
        )}
        {error && (
          <p role="alert" className="text-sm text-alert" data-testid="gst-classification-error">
            {error}
          </p>
        )}
        {canManage && (
          <div className="flex justify-end">
            <Button
              type="button"
              onClick={save}
              disabled={saveClassification.isPending || pick === stored}
              data-testid="gst-classification-save"
            >
              {saveClassification.isPending && (
                <Loader2 className="mr-2 size-4 animate-spin" aria-hidden />
              )}
              Save classification
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
