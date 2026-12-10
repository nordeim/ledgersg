"use client";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { ShieldAlert } from "lucide-react";

interface EnrolmentRequiredPanelProps {
  /** Fired when the operator closes the panel — the refusal is
   * terminal for the operation, not the session; the close is the
   * honest affordance (never a dead-end surface the operator must
   * reload away). */
  onClose: () => void;
}

/**
 * P177 (the registered forward item — the five-surface batch): the
 * enrolment-flavour refusal's persistent surface.
 *
 * The typed 403 ``mfa_enrolment_required`` fires when the org's MFA
 * policy requires a second factor for the actor's role and the actor
 * has NO device yet (the P157 per-org policy gate). The login page
 * renders the enrolment-window copy; the five step-up-gated dashboard
 * surfaces (receive payment, make payment, file/pay GST return, the
 * audit-log export, the role grants) had NOTHING persistent: the
 * P175/P176 toast skips + the inline Alert gates left a vanishing
 * toast as the only feedback. This panel is the login-page branch's
 * dashboard twin — the enrolment-window story + the manager-rescue
 * remedy (the P157 copy class), rendered by every host that can meet
 * the refusal.
 *
 * The panel deliberately renders NO code input: the member has no
 * factor yet — a TOTP field would be a dead end (the login branch's
 * own doctrine).
 */
export function EnrolmentRequiredPanel({
  onClose,
}: EnrolmentRequiredPanelProps) {
  return (
    <Alert
      variant="destructive"
      className="rounded-sm"
      role="alert"
      data-testid="mfa-enrolment-required"
    >
      <ShieldAlert className="h-4 w-4" />
      <AlertDescription>
        <p className="font-medium">
          Your organisation requires two-factor authentication for this
          action.
        </p>
        <p className="mt-1 text-sm">
          Enable it in Settings — Two-factor authentication — within your
          enrolment window; past the window, ask your organisation manager
          to re-save the MFA policy to re-issue it.
        </p>
        <Button
          type="button"
          variant="outline"
          size="sm"
          className="mt-3 rounded-sm"
          onClick={onClose}
          data-testid="mfa-enrolment-close"
        >
          Close
        </Button>
      </AlertDescription>
    </Alert>
  );
}
