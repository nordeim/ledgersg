"use client";

import { useState } from "react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { KeyRound, Loader2 } from "lucide-react";
import { api, ApiError, endpoints } from "@/lib/api-client";
import {
  getPasskeyAssertion,
  parseAssertionOptions,
  type AssertionOptionsJson,
} from "@/lib/webauthn";

interface StepUpPromptProps {
  /** The scope the backend refusal named (filing / payments /
   * gst_payment / exports / role_grants) — carried for the copy + the aria label. */
  scope: string;
  /**
   * P139/H-02: the refusal's own factor disclosure (details.factor —
   * "totp" | "webauthn"). The totp factor renders the code input;
   * the webauthn factor runs the browser's passkey ceremony (the
   * authenticated assertion pair opens the same window).
   * Defaults to "totp" (the P137 surface).
   */
  factor?: "totp" | "webauthn";
  /** Fired after a successful verification — the host re-fires its
   * original mutation unchanged (the window is open). */
  onVerified: () => void;
  onCancel: () => void;
  /**
   * P335/L4: the backend's own refusal copy (the typed 403's message).
   * On a repeat refusal after a successful verify it is the only place
   * the remedy ("re-login is the remedy") reaches the operator — the
   * hook skips the toast for every MFA-flavoured code.
   */
  note?: string;
  /**
   * P336/E1 (the 2026-12-30 audit's WEB I-3): the lane's own root test
   * id. Several lanes share one scope ("filing": file, extend the F7
   * deadline, request an F7) and therefore one prompt copy — under the
   * single generic id a test could not tell WHICH lane's prompt was open.
   * A lane that passes an id replaces the generic root id on its own
   * instance (the inner controls keep theirs — scope a query to the
   * lane's root to reach them). Unset: the generic id, as before.
   */
  testId?: string;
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
export function StepUpPrompt({
  scope,
  factor = "totp",
  note,
  testId,
  onVerified,
  onCancel,
}: StepUpPromptProps) {
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const scopeLabel = scope.replace("_", " ");

  // P139/H-02: the webauthn factor's own ceremony — the authenticated
  // begin mints the step_up-kind challenge, the browser asserts, the
  // finish stamps the window (the same 5-minute TTL); the host re-fires
  // its mutation unchanged.
  // P202 (the R5-I2 stamp): the scope rides BOTH finish POSTs — the
  // crown jewels (filing / role_grants) demand a window stamped for
  // themselves, and this prompt already holds the scope the 403
  // disclosed.
  async function handlePasskeyVerify() {
    setBusy(true);
    setError(null);
    try {
      const begin = await api.post<{ public_key: AssertionOptionsJson }>(
        endpoints.auth.webauthnAssertionBegin
      );
      const assertion = await getPasskeyAssertion(
        parseAssertionOptions(begin.public_key)
      );
      await api.post(endpoints.auth.webauthnAssertionFinish, {
        ...assertion,
        scope,
      });
      onVerified();
    } catch (err) {
      setError(
        refusalMessage(err, "The passkey verification failed — try again.")
      );
      setBusy(false);
    }
  }

  async function handleVerify() {
    const trimmed = code.trim();
    if (!/^\d{6}$/.test(trimmed)) {
      setError("Enter the 6-digit code from your authenticator app.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      // P202 (the R5-I2 stamp): the scope rides the POST — the crown
      // jewels (filing / role_grants) demand a window stamped for
      // themselves; the ordinary scopes accept the shared window.
      await api.post(endpoints.auth.mfaStepUp, {
        totp_code: trimmed,
        scope,
      });
      onVerified();
    } catch (err) {
      setError(
        refusalMessage(err, "The verification request failed — try again.")
      );
      setBusy(false);
    }
  }

  return (
    <Alert variant="destructive" className="rounded-sm" data-testid={testId ?? "step-up-prompt"}>
      <KeyRound className="h-4 w-4" />
      <AlertDescription>
        <p className="font-medium">
          This {scopeLabel} action needs a fresh two-factor code.
        </p>
        {note && (
          <p data-testid="step-up-note" className="mt-1 text-sm font-medium">
            {note}
          </p>
        )}
        {factor === "webauthn" ? (
          <p className="mt-1 text-sm">
            Use your passkey — verification opens a 5-minute window for this
            kind of action.
          </p>
        ) : (
          <p className="mt-1 text-sm">
            Enter the current code from your authenticator app — verification
            opens a 5-minute window for this kind of action.
          </p>
        )}
        <div className="mt-3 flex items-center gap-2">
          {factor === "webauthn" ? (
            <Button
              type="button"
              onClick={() => void handlePasskeyVerify()}
              disabled={busy}
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary/90"
              data-testid="step-up-passkey-verify"
            >
              {busy ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Waiting for your passkey...
                </>
              ) : (
                "Use your passkey"
              )}
            </Button>
          ) : (
            <>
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
            </>
          )}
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
