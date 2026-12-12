"use client";

import { useEffect, useState } from "react";
import QRCode from "qrcode";
import { Loader2, ShieldCheck, ShieldOff } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api, ApiError, endpoints } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";

/**
 * P136/H-02 — the Settings "Two-factor" card: the opt-in TOTP console
 * (audit 2's H-02 first leg). The status row (on or off); the enroll
 * flow (the base32 secret + the provisioning URI shown ONCE — the
 * stored row is Fernet-sealed at rest, this response is the only
 * plaintext view); the QR for the authenticator apps (the qrcode
 * package's SVG rendering — no hand-rolled matrix); the confirm step
 * (a current 6-digit code activates the device); the recovery-code
 * reveal (ONCE, with the store-them-now warning — sha256 hashes are
 * what persist); the deactivate flow requires the password re-auth
 * (a stolen access token alone cannot strip the factor). The typed
 * refusal codes surface inline, honestly — never as a generic toast.
 */

interface MfaStatus {
  enabled: boolean;
  pending: boolean;
}

interface EnrollmentEnvelope {
  secret: string;
  provisioning_uri: string;
}

/** The backend-authored refusal message (ApiError, or the same
 * envelope carried by a plain Error) — a technical/network failure
 * keeps the generic fallback instead of leaking a stack-y string. */
function refusalMessage(err: unknown, fallback: string): string {
  if (err instanceof Error && (err instanceof ApiError || "code" in err)) {
    return err.message;
  }
  return fallback;
}

export function MfaCard() {
  const [status, setStatus] = useState<MfaStatus | null>(null);
  const [statusError, setStatusError] = useState<string | null>(null);

  // the enrollment half (the pending device + its one-time plaintext)
  const [enrollment, setEnrollment] = useState<EnrollmentEnvelope | null>(null);
  const [qrSvg, setQrSvg] = useState<string | null>(null);
  const [code, setCode] = useState("");
  const [recoveryCodes, setRecoveryCodes] = useState<string[] | null>(null);

  // the deactivate half (the password re-auth)
  const [showDisable, setShowDisable] = useState(false);
  const [password, setPassword] = useState("");
  const [disabledMessage, setDisabledMessage] = useState<string | null>(null);

  // P190 (AUD-08): the disarm seam is step-up-gated — the 403 branch
  // renders the shared ceremony; onVerified re-fires the same mutation
  const [deactivateStepUp, setDeactivateStepUp] = useState(false);
  const [deactivateStepUpFactor, setDeactivateStepUpFactor] = useState<"totp" | "webauthn">("totp");

  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let cancelled = false;
    api
      .get<MfaStatus>(endpoints.auth.mfa)
      .then((data) => {
        if (!cancelled) setStatus(data);
      })
      .catch(() => {
        if (!cancelled)
          setStatusError("The two-factor status could not be loaded.");
      });
    return () => {
      cancelled = true;
    };
  }, []);

  async function handleBegin() {
    setError(null);
    if (!password) {
      setError("Your password is required to start the enrollment.");
      return;
    }
    setBusy(true);
    try {
      // P147 (F-02): the enroll re-auth — the password rides the POST
      const payload = await api.post<EnrollmentEnvelope>(endpoints.auth.mfa, {
        password,
      });
      // the QR rides the same handler — one async flow, no effect dance;
      // a QR failure degrades to the manual-entry path (the secret below)
      let svg: string | null = null;
      try {
        svg = await QRCode.toString(payload.provisioning_uri, {
          type: "svg",
          margin: 1,
          width: 160,
        });
      } catch {
        svg = null;
      }
      setQrSvg(svg);
      setEnrollment(payload);
    } catch (err) {
      setError(refusalMessage(err, "The enrollment request failed."));
    } finally {
      setBusy(false);
    }
  }

  async function handleConfirm() {
    setError(null);
    setBusy(true);
    try {
      // P147 (F-02): the confirm re-auth — the same password rides the
      // activation (the arming seam mirrors the disarm)
      const payload = await api.post<{ recovery_codes: string[] }>(
        endpoints.auth.mfaConfirm,
        { code, password }
      );
      setRecoveryCodes(payload.recovery_codes);
      setEnrollment(null);
      setQrSvg(null);
      setCode("");
      setStatus({ enabled: true, pending: false });
    } catch (err) {
      // the typed invalid_totp (P201: the unified word) / the device lockout notice
      setError(refusalMessage(err, "The confirm request failed."));
    } finally {
      setBusy(false);
    }
  }

  async function handleDeactivate() {
    setError(null);
    setBusy(true);
    try {
      await api.post(endpoints.auth.mfaDeactivate, { password });
      setDisabledMessage(
        "Two-factor authentication is off — sign-in no longer asks for a code."
      );
      setShowDisable(false);
      setPassword("");
      setStatus({ enabled: false, pending: false });
      setDeactivateStepUp(false);
    } catch (err) {
      // P190 (AUD-08): the step-up refusal — the disable seam joins the
      // gated family; the ceremony opens the window and the verified
      // re-fire runs this same mutation unchanged
      if (err instanceof ApiError && err.code === "mfa_step_up_required") {
        setDeactivateStepUp(true);
        setDeactivateStepUpFactor(
          err.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
      } else {
        // the typed invalid_credentials refusal — the password re-auth
        setError(refusalMessage(err, "The disable request failed."));
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="text-base font-medium text-text-primary">
          Two-factor authentication
        </CardTitle>
        {status?.enabled ? (
          <ShieldCheck className="h-4 w-4 text-text-muted" aria-hidden />
        ) : (
          <ShieldOff className="h-4 w-4 text-text-muted" aria-hidden />
        )}
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-xs text-text-muted">
          An authenticator-app second factor on sign-in (TOTP). Opt-in,
          per-account: with it on, a phished password alone does not reach
          the filing and payment surfaces. Disabling it re-asks for your
          password.
        </p>

        {statusError ? (
          <p className="text-xs text-alert" role="alert">
            {statusError}
          </p>
        ) : status === null ? (
          <p className="text-xs text-text-muted flex items-center gap-2">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden />{" "}
            Loading two-factor status…
          </p>
        ) : recoveryCodes ? (
          <div className="space-y-2" aria-label="the recovery-code reveal">
            <p className="text-xs text-alert" role="alert">
              Recovery codes are shown only once — store them now. Each is
              single-use (for signing in when the authenticator is not at
              hand); only their hashes persist.
            </p>
            <div className="space-y-1">
              {recoveryCodes.map((recoveryCode) => (
                <p
                  key={recoveryCode}
                  className="font-mono text-xs text-text-primary rounded-sm border border-border bg-surface px-3 py-1.5 break-all"
                >
                  {recoveryCode}
                </p>
              ))}
            </div>
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="rounded-sm border-border h-7"
              onClick={() => setRecoveryCodes(null)}
            >
              I have saved my codes
            </Button>
          </div>
        ) : enrollment ? (
          <div className="space-y-3" aria-label="the enrollment step">
            <div className="space-y-2">
              <p className="text-xs text-text-secondary">
                Scan the QR with your authenticator app (Google
                Authenticator, Authy, 1Password, …) — or enter the secret
                manually:
              </p>
              {qrSvg ? (
                <div
                  className="rounded-sm border border-border bg-void p-3 w-fit [&>svg]:h-40 [&>svg]:w-40"
                  role="img"
                  aria-label="the enrollment QR code — scanned by the authenticator app"
                  dangerouslySetInnerHTML={{ __html: qrSvg }}
                />
              ) : (
                <p className="text-xs text-text-muted">
                  The QR could not be rendered — enter the secret manually.
                </p>
              )}
              <div className="space-y-1">
                <label
                  className="text-xs font-medium text-text-muted"
                  htmlFor="mfa-secret"
                >
                  Secret (manual entry)
                </label>
                <Input
                  id="mfa-secret"
                  type="text"
                  readOnly
                  className={cn(
                    "rounded-sm border-border bg-surface font-mono text-xs",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  value={enrollment.secret}
                />
                <p className="font-mono text-[10px] text-text-muted break-all">
                  {enrollment.provisioning_uri}
                </p>
              </div>
            </div>
            <div className="space-y-2">
              <label
                className="text-sm font-medium text-text-secondary"
                htmlFor="mfa-step-password"
              >
                Password (re-auth)
              </label>
              <Input
                id="mfa-step-password"
                type="password"
                autoComplete="current-password"
                className={cn(
                  "rounded-sm border-border bg-surface",
                  "focus-visible:ring-accent-primary/50"
                )}
                placeholder="••••••••"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                disabled={busy}
              />
            </div>
            <div className="space-y-2">
              <label
                className="text-sm font-medium text-text-secondary"
                htmlFor="mfa-code"
              >
                Verification code
              </label>
              <Input
                id="mfa-code"
                type="text"
                inputMode="numeric"
                pattern="[0-9]{6}"
                autoComplete="one-time-code"
                maxLength={6}
                className={cn(
                  "rounded-sm border-border bg-surface",
                  "focus-visible:ring-accent-primary/50"
                )}
                placeholder="123456"
                value={code}
                onChange={(event) => setCode(event.target.value)}
                disabled={busy}
              />
            </div>
            {error && (
              <p className="text-xs text-alert" role="alert">
                {error}
              </p>
            )}
            <div className="flex gap-2">
              <Button
                type="button"
                className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                onClick={handleConfirm}
                disabled={busy || code.length < 6 || password.length === 0}
              >
                {busy ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                ) : (
                  "Confirm activation"
                )}
              </Button>
              <Button
                type="button"
                variant="outline"
                className="rounded-sm border-border"
                onClick={() => {
                  setEnrollment(null);
                  setQrSvg(null);
                  setCode("");
                  setError(null);
                }}
                disabled={busy}
              >
                Cancel
              </Button>
            </div>
          </div>
        ) : status.enabled ? (
          <div className="space-y-2">
            <p className="text-xs text-text-secondary">
              Two-factor authentication is on — sign-in asks for your
              authenticator&rsquo;s current code (or a recovery code).
            </p>
            {disabledMessage && (
              <p className="text-xs text-text-secondary">{disabledMessage}</p>
            )}
            {showDisable ? (
              <div className="space-y-2" aria-label="the disable re-auth">
                <label
                  className="text-sm font-medium text-text-secondary"
                  htmlFor="mfa-password"
                >
                  Password
                </label>
                <Input
                  id="mfa-password"
                  type="password"
                  autoComplete="current-password"
                  className={cn(
                    "rounded-sm border-border bg-surface",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  placeholder="••••••••"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  disabled={busy}
                />
                {error && (
                  <p className="text-xs text-alert" role="alert">
                    {error}
                  </p>
                )}
                <div className="flex gap-2">
                  <Button
                    type="button"
                    className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                    onClick={handleDeactivate}
                    disabled={busy || password.length === 0}
                  >
                    {busy ? (
                      <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                    ) : (
                      "Confirm disable"
                    )}
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    className="rounded-sm border-border"
                    onClick={() => {
                      setShowDisable(false);
                      setPassword("");
                      setError(null);
                    }}
                    disabled={busy}
                  >
                    Cancel
                  </Button>
                </div>
                {deactivateStepUp && (
                  // P190 (AUD-08): the disable seam's own ceremony — the
                  // 403 refusal rendered as the shared prompt; the verified
                  // re-fire re-posts the same {password} mutation (the
                  // window is open)
                  <StepUpPrompt
                    scope="mfa_deactivate"
                    factor={deactivateStepUpFactor}
                    onVerified={() => void handleDeactivate()}
                    onCancel={() => setDeactivateStepUp(false)}
                  />
                )}
              </div>
            ) : (
              <Button
                type="button"
                variant="outline"
                size="sm"
                className="rounded-sm border-border h-7"
                onClick={() => {
                  setShowDisable(true);
                  setDisabledMessage(null);
                  setError(null);
                }}
              >
                Disable two-factor
              </Button>
            )}
          </div>
        ) : (
          <div className="space-y-2">
            <p className="text-xs text-text-secondary">
              Two-factor authentication is off.
            </p>
            {disabledMessage && (
              <p className="text-xs text-text-secondary">{disabledMessage}</p>
            )}
            {error && (
              <p className="text-xs text-alert" role="alert">
                {error}
              </p>
            )}
            {/* P147 (F-02): the enroll re-auth — the raw secret rides the
                enroll response, so the dialog asks the password first */}
            <div className="space-y-1">
              <label
                className="text-xs font-medium text-text-muted"
                htmlFor="mfa-enroll-password"
              >
                Password (re-auth)
              </label>
              <Input
                id="mfa-enroll-password"
                type="password"
                autoComplete="current-password"
                className={cn(
                  "rounded-sm border-border bg-surface",
                  "focus-visible:ring-accent-primary/50"
                )}
                placeholder="••••••••"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                disabled={busy}
              />
            </div>
            <Button
              type="button"
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              onClick={handleBegin}
              disabled={busy || password.length === 0}
            >
              {busy ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
              ) : (
                "Enable two-factor"
              )}
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
