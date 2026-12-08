"use client";

import { useState } from "react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { KeyRound, Loader2 } from "lucide-react";
import { api, ApiError, endpoints } from "@/lib/api-client";

interface StepUpPromptProps {
  /** The scope the backend refusal named (filing / payments /
   * exports / role_grants) — carried for the copy + the aria label. */
  scope: string;
  /** Fired after a successful verification — the host re-fires its
   * original mutation unchanged (the window is open). */
  onVerified: () => void;
  onCancel: () => void;
}

/** The backend-authored refusal message (ApiError, or the same
 * envelope carried by a plain Error) — the P136 mfa-card seam. */
function refusalMessage(err: unknown, fallback: string): string {
  if (err instanceof Error && (err instanceof ApiError || "code" in err)) {
    return err.message;
  }
  return fallback;
}

/**
 * P137/H-02 (the second leg): the per-operation step-up surface —
 * rendered by the sensitive flows when the backend answers the typed
 * 403 ``mfa_step_up_required`` (the refusal IS the disclosure: the
 * body carries the window TTL + the scope). The operator enters a
 * fresh authenticator code; "Verify & continue" POSTs
 * /auth/mfa/step-up/ and the host re-fires its original operation
 * (the 5-minute window is open — every sensitive op within it
 * proceeds). The non-MFA actor never sees this surface: the 403 only
 * fires server-side for an MFA-enabled actor.
 */
export function StepUpPrompt({ scope, onVerified, onCancel }: StepUpPromptProps) {
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const scopeLabel = scope.replace("_", " ");

  async function handleVerify() {
    const trimmed = code.trim();
    if (!/^\d{6}$/.test(trimmed)) {
      setError("Enter the 6-digit code from your authenticator app.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await api.post(endpoints.auth.mfaStepUp, { totp_code: trimmed });
      onVerified();
    } catch (err) {
      setError(
        refusalMessage(err, "The verification request failed — try again.")
      );
      setBusy(false);
    }
  }

  return (
    <Alert variant="destructive" className="rounded-sm" data-testid="step-up-prompt">
      <KeyRound className="h-4 w-4" />
      <AlertDescription>
        <p className="font-medium">
          This {scopeLabel} action needs a fresh two-factor code.
        </p>
        <p className="mt-1 text-sm">
          Enter the current code from your authenticator app — verification
          opens a 5-minute window for this kind of action.
        </p>
        <div className="mt-3 flex items-center gap-2">
          <Input
            value={code}
            onChange={(e) => setCode(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") void handleVerify();
            }}
            inputMode="numeric"
            autoComplete="one-time-code"
            placeholder="123456"
            aria-label="Two-factor code"
            maxLength={6}
            className="w-36 rounded-sm font-mono"
            disabled={busy}
            autoFocus
            data-testid="step-up-code"
          />
          <Button
            type="button"
            onClick={() => void handleVerify()}
            disabled={busy}
            className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary/90"
            data-testid="step-up-verify"
          >
            {busy ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Verifying...
              </>
            ) : (
              "Verify & continue"
            )}
          </Button>
          <Button
            type="button"
            variant="outline"
            onClick={onCancel}
            disabled={busy}
            className="rounded-sm"
            data-testid="step-up-cancel"
          >
            Cancel
          </Button>
        </div>
        {error && (
          <p className="mt-2 text-sm text-alert" data-testid="step-up-error">
            {error}
          </p>
        )}
      </AlertDescription>
    </Alert>
  );
}
