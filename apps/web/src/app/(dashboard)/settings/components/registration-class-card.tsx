"use client";

import { useState } from "react";
import { Landmark, Loader2 } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";
import { useAuth } from "@/providers/auth-provider";
import { useOrganisation, useUpdateOrgSettings } from "@/hooks/use-organisation";
import { ApiError } from "@/lib/api-client";

/**
 * P203 (the ADR-P202 execution contract) — the Settings
 * "Registration class" card: the org's `gst_registration_regime`
 * column's UI (the four-word vocabulary the ADR §2 names). The class
 * picks WHICH statutory registration question the Reports banner's
 * monitor answers: NONE keeps the domestic S$1M monitor (today's
 * posture); RC renders the imported-services reverse-charge monitor
 * (IRAS e-Tax Guide *GST: Reverse Charge* 10th ed. §10.1.1 — the
 * imported services + LVG strictly > S$1M in a 12-month period); OVR
 * renders the overseas-vendor B2C monitor (the remote-services guide
 * §2.1 — the declared global turnover > S$1M AND the SG B2C slice >
 * S$100K). Every member reads; the save is step-up-gated server-side
 * (the GST-critical subset — the P194/M-08 doctrine) and the typed
 * 403 renders this card's own StepUpPrompt (the refire re-sends the
 * same PATCH).
 */

const REGIME_LABELS: Record<string, string> = {
  NONE: "Domestic question (none set)",
  DOMESTIC: "Domestic registration",
  RC: "Reverse charge (RC)",
  OVR: "Overseas vendor (OVR)",
};

const OPTIONS: { value: string; label: string; hint: string }[] = [
  {
    value: "NONE",
    label: "Domestic — the S$1M question",
    hint: "The Reports banner tracks the completed-calendar-year domestic S$1M test (today's monitor).",
  },
  {
    value: "RC",
    label: "Reverse charge (RC)",
    hint: "The banner tracks the imported services + low-value goods against the S$1M 12-month reverse-charge threshold.",
  },
  {
    value: "OVR",
    label: "Overseas vendor (OVR)",
    hint: "The banner tracks the B2C remote-services/LVG slice against S$100K on your declared global turnover (S$1M).",
  },
];

export function RegistrationClassCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");

  const { data: org, isLoading } = useOrganisation(orgId);
  const updateSettings = useUpdateOrgSettings(orgId);

  const stored = org?.gst_registration_regime ?? "NONE";
  const [edit, setEdit] = useState<string | null>(null);
  const [stepUp, setStepUp] = useState<{
    factor: "totp" | "webauthn";
  } | null>(null);
  const [enrolment, setEnrolment] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const pick = edit ?? stored;

  const choose = (value: string) => {
    if (!canManage) return;
    setEdit(value);
    setError(null);
  };

  const save = () => {
    setError(null);
    updateSettings.mutate(
      { gst_registration_regime: pick as "NONE" | "DOMESTIC" | "RC" | "OVR" },
      {
        onSuccess: () => setEdit(null),
        onError: (err) => {
          if (err instanceof ApiError) {
            // the P194/M-08 contract: the typed 403 IS the step-up
            // prompt (the window opens; the verified retry re-fires
            // the same PATCH); the enrolment flavour renders the
            // panel instead
            if (err.code === "mfa_step_up_required") {
              setStepUp({
                factor:
                  (err.details?.factor as "totp" | "webauthn") ?? "totp",
              });
              return;
            }
            if (err.code === "mfa_enrolment_required") {
              setEnrolment(true);
              return;
            }
            setError(err.message);
            return;
          }
          setError("The registration class could not be saved — try again.");
        },
      }
    );
  };

  const refireStepUp = () => {
    setStepUp(null);
    save();
  };

  return (
    <Card data-testid="registration-class-card">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="flex items-center gap-2 text-base">
          <Landmark className="size-4" aria-hidden />
          Registration class
        </CardTitle>
        <Badge
          variant={stored === "NONE" ? "secondary" : "default"}
          data-testid="registration-class-badge"
        >
          {REGIME_LABELS[stored] ?? stored}
        </Badge>
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-sm text-text-secondary">
          Which GST registration question this organisation answers — the
          class picks the Reports banner&apos;s monitor. The reverse-charge
          (RC) and overseas-vendor (OVR) regimes assess under their own IRAS
          rules (ADR-P202); an organisation holds at most one class.
        </p>
        {isLoading ? (
          <div className="flex items-center gap-2 text-sm text-text-secondary">
            <Loader2 className="size-4 animate-spin" aria-hidden /> Loading…
          </div>
        ) : (
          <div
            className="grid gap-2 sm:grid-cols-3"
            data-testid="registration-class-options"
          >
            {OPTIONS.map((option) => {
              const isOn = pick === option.value;
              return (
                <button
                  key={option.value}
                  type="button"
                  onClick={() => choose(option.value)}
                  disabled={!canManage || updateSettings.isPending}
                  aria-pressed={isOn}
                  className={
                    "rounded-md border px-3 py-2 text-left text-sm transition-colors " +
                    (isOn
                      ? "border-success bg-success/10"
                      : "border-border bg-surface hover:bg-surface-secondary") +
                    " disabled:cursor-not-allowed disabled:opacity-60"
                  }
                  data-testid={`registration-class-option-${option.value}`}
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
          <p className="text-sm text-alert" data-testid="registration-class-error">
            {error}
          </p>
        )}
        {edit !== null && edit !== stored && (
          <button
            type="button"
            onClick={save}
            disabled={!canManage || updateSettings.isPending}
            className="rounded-sm bg-accent-primary px-3 py-1.5 text-sm text-void disabled:cursor-not-allowed disabled:opacity-60"
            data-testid="registration-class-save"
          >
            {updateSettings.isPending ? "Saving…" : "Save registration class"}
          </button>
        )}
        {stepUp && (
          <StepUpPrompt
            scope="gst_settings"
            factor={stepUp.factor}
            onVerified={refireStepUp}
            onCancel={() => setStepUp(null)}
          />
        )}
        {enrolment && <EnrolmentRequiredPanel onClose={() => setEnrolment(false)} />}
      </CardContent>
    </Card>
  );
}
