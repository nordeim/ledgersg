"use client";

import { useCallback, useEffect, useRef, useState } from "react";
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
 *
 * P337 (the audit reports' L-02, the web half of the P336/C6 seam): the
 * recovery-code REGENERATION for an enabled device — the standing count
 * (the status surface's ``recovery_codes_remaining``), the inline
 * confirmation, the step-up-gated re-mint through the shared ceremony,
 * and the one-time reveal of the fresh set (Copy all / Download).
 */

interface MfaStatus {
  enabled: boolean;
  pending: boolean;
  /** P334/D3: the unused, unrevoked codes on the live device (0 when
   * the factor is off) — the standing count the re-mint refreshes. */
  recovery_codes_remaining: number;
}

interface EnrollmentEnvelope {
  secret: string;
  provisioning_uri: string;
}

/** P336/C6: the re-mint's response — the raw codes appear here ONCE
 * (digests are what persist), beside the honest standing count. */
interface RegenerateEnvelope {
  recovery_codes: string[];
  remaining: number;
}

const NEW_CODES_TITLE_ID = "mfa-new-recovery-codes-title";
const REGENERATE_TITLE_ID = "mfa-regenerate-title";

/** The backend-authored refusal message (ApiError, or the same
 * envelope carried by a plain Error) — a technical/network failure
 * keeps the generic fallback instead of leaking a stack-y string. */
function refusalMessage(err: unknown, fallback: string): string {
  if (err instanceof Error && (err instanceof ApiError || "code" in err)) {
    return err.message;
  }
  return fallback;
}

/**
 * P337: the one-time reveal of a REGENERATED set — a labelled region
 * that takes focus on arrival (the operator is told where the codes
 * are), with Copy all (its "Copied" announced through aria-live), a
 * .txt download via a Blob, and the shown-once warning. The codes live
 * only in the host's memory: dismissing the panel — or leaving the
 * card — clears them for good (no surface can read them back).
 */
function RegeneratedCodesPanel({
  codes,
  onDismiss,
}: {
  codes: string[];
  onDismiss: () => void;
}) {
  const panelRef = useRef<HTMLDivElement>(null);
  const [copied, setCopied] = useState(false);
  const [copyFailed, setCopyFailed] = useState(false);

  // focus moves to the panel when the codes arrive (tabIndex -1 keeps
  // the region out of the tab order while staying programmatically
  // focusable)
  useEffect(() => {
    panelRef.current?.focus();
  }, []);

  async function handleCopyAll() {
    try {
      await navigator.clipboard.writeText(codes.join("\n"));
      setCopied(true);
      setCopyFailed(false);
    } catch {
      // a missing or refused clipboard (an insecure context, a
      // permission denial) is said plainly — the codes stay on screen
      // to copy by hand
      setCopyFailed(true);
    }
  }

  function handleDownload() {
    const blob = new Blob([`${codes.join("\n")}\n`], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "ledgersg-recovery-codes.txt";
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
  }

  return (
    <div
      ref={panelRef}
      role="region"
      aria-labelledby={NEW_CODES_TITLE_ID}
      tabIndex={-1}
      data-testid="mfa-new-recovery-codes"
      className="space-y-2 rounded-sm border border-border bg-surface p-3 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-primary/50"
    >
      <p
        id={NEW_CODES_TITLE_ID}
        className="text-xs font-medium text-text-primary"
      >
        Your new recovery codes
      </p>
      <p className="text-xs text-alert">
        These codes are shown once and will not be shown again — store
        them somewhere safe now. Each signs you in once when your
        authenticator is not at hand; every recovery code you had before
        has stopped working.
      </p>
      <ul className="grid grid-cols-1 gap-1 sm:grid-cols-2">
        {codes.map((recoveryCode) => (
          <li
            key={recoveryCode}
            className="rounded-sm border border-border bg-void px-3 py-1.5 font-mono text-xs break-all text-text-primary"
          >
            {recoveryCode}
          </li>
        ))}
      </ul>
      <div className="flex flex-wrap gap-2">
        <Button
          type="button"
          variant="outline"
          size="sm"
          className="rounded-sm border-border h-7"
          aria-live="polite"
          onClick={() => void handleCopyAll()}
        >
          {copied ? "Copied" : "Copy all"}
        </Button>
        <Button
          type="button"
          variant="outline"
          size="sm"
          className="rounded-sm border-border h-7"
          onClick={handleDownload}
        >
          Download
        </Button>
        <Button
          type="button"
          variant="outline"
          size="sm"
          className="rounded-sm border-border h-7"
          onClick={onDismiss}
        >
          I have saved my codes
        </Button>
      </div>
      {copyFailed && (
        <p className="text-xs text-alert" role="alert">
          The codes could not be copied automatically — select them and
          copy them by hand.
        </p>
      )}
    </div>
  );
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

  // P337: the recovery-code regeneration — the reports page's F7 request
  // lane (P336/E1) carried to this card. The mutation fires first; the
  // typed 403 renders the shared ceremony with the refusal's own copy as
  // the note; Verify re-fires the SAME bodyless mutation; a second 403
  // re-opens the ceremony with the backend's remedy copy; and the typed
  // 403 never reaches the generic error line (this card has no toast
  // layer — the prompt IS the feedback, the P174/P177 doctrine).
  const [showRegenerate, setShowRegenerate] = useState(false);
  const [regenerateStepUp, setRegenerateStepUp] = useState(false);
  const [regenerateStepUpFactor, setRegenerateStepUpFactor] =
    useState<"totp" | "webauthn">("totp");
  const [regenerateStepUpNote, setRegenerateStepUpNote] = useState<string | null>(null);
  const [regenerateError, setRegenerateError] = useState<string | null>(null);
  // the fresh set lives in THIS state only — shown once, never re-read
  // (digests are what persist); a dismissed panel or an unmount clears it
  const [regeneratedCodes, setRegeneratedCodes] = useState<string[] | null>(null);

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

  // P337: the standing figure's refresh after a re-mint. QUIET by
  // design — the fresh codes are already on screen (shown once) and must
  // never be hidden behind a status error; the response's own
  // ``remaining`` already covers the figure if this read fails.
  const refreshStatus = useCallback(() => {
    api
      .get<MfaStatus>(endpoints.auth.mfa)
      .then((data) => setStatus(data))
      .catch(() => {
        // the figure keeps the response's own count
      });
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
      // the revealed set IS the live set — the figure starts at its size
      setStatus({
        enabled: true,
        pending: false,
        recovery_codes_remaining: payload.recovery_codes.length,
      });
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
      // the disarm takes the recovery set with it (the status surface's
      // own disabled shape carries 0)
      setStatus({ enabled: false, pending: false, recovery_codes_remaining: 0 });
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

  function openRegenerate() {
    setShowRegenerate(true);
    setRegenerateStepUp(false);
    setRegenerateStepUpNote(null);
    setRegenerateError(null);
  }

  function closeRegenerate() {
    setShowRegenerate(false);
    setRegenerateStepUp(false);
    setRegenerateStepUpNote(null);
    setRegenerateError(null);
  }

  async function handleRegenerate() {
    setRegenerateError(null);
    setBusy(true);
    try {
      // P336/C6: the re-mint takes no body — the step-up window is the
      // whole credential (a window-less call answers the typed 403)
      const payload = await api.post<RegenerateEnvelope>(
        endpoints.auth.mfaRegenerateRecoveryCodes
      );
      setRegeneratedCodes(payload.recovery_codes);
      closeRegenerate();
      // the figure: the response's own honest count at once, then the
      // status surface (the standing count's source of truth)
      setStatus((current) =>
        current
          ? { ...current, recovery_codes_remaining: payload.remaining }
          : current
      );
      refreshStatus();
    } catch (err) {
      if (err instanceof ApiError && err.code === "mfa_step_up_required") {
        // the window-less refusal: the ceremony opens the window, the
        // verified re-fire runs this same mutation unchanged
        setRegenerateStepUpFactor(
          err.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
        setRegenerateStepUpNote(err.message);
        setRegenerateStepUp(true);
      } else if (err instanceof ApiError && err.status === 429) {
        // the per-user budget (5/minute) — a plain wait, not a fault
        setRegenerateError("Too many attempts — try again in a minute.");
      } else {
        // every other refusal: the typed envelope's own message inline
        setRegenerateError(
          refusalMessage(err, "The recovery codes could not be regenerated.")
        );
      }
    } finally {
      setBusy(false);
    }
  }

  function handleRegenerateStepUpVerified() {
    // the window is open: the ceremony yields back to the lane and the
    // SAME mutation re-fires (a second 403 re-opens the ceremony with
    // the backend's remedy copy as the note)
    setRegenerateStepUp(false);
    setRegenerateStepUpNote(null);
    void handleRegenerate();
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
            {/* P337: the standing count — the status surface's own
                recovery_codes_remaining (the older fixtures omit it, so
                the figure renders only when the field is a number) */}
            {typeof status.recovery_codes_remaining === "number" && (
              <p
                className="text-xs text-text-muted"
                data-testid="mfa-recovery-codes-remaining"
              >
                Recovery codes remaining: {status.recovery_codes_remaining}
              </p>
            )}
            {disabledMessage && (
              <p className="text-xs text-text-secondary">{disabledMessage}</p>
            )}
            {regeneratedCodes && (
              <RegeneratedCodesPanel
                codes={regeneratedCodes}
                onDismiss={() => setRegeneratedCodes(null)}
              />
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
            ) : showRegenerate ? (
              // P337: the inline confirmation — the destructive truth said
              // plainly before anything fires; the step-up ceremony (the
              // 403 branch) takes the place of the buttons while it is up,
              // so there is exactly one Cancel on screen at a time
              <div
                className="space-y-2"
                role="group"
                aria-labelledby={REGENERATE_TITLE_ID}
              >
                <p
                  id={REGENERATE_TITLE_ID}
                  className="text-xs font-medium text-text-primary"
                >
                  Regenerate recovery codes?
                </p>
                <p className="text-xs text-text-secondary">
                  All of your existing recovery codes stop working
                  immediately. You will be asked for a fresh two-factor
                  code, and a new set of recovery codes will be shown once.
                </p>
                {regenerateError && (
                  <p className="text-xs text-alert" role="alert">
                    {regenerateError}
                  </p>
                )}
                {regenerateStepUp ? (
                  <StepUpPrompt
                    scope="recovery_codes"
                    factor={regenerateStepUpFactor}
                    note={regenerateStepUpNote ?? undefined}
                    testId="mfa-regenerate-step-up-prompt"
                    onVerified={handleRegenerateStepUpVerified}
                    onCancel={() => setRegenerateStepUp(false)}
                  />
                ) : (
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                      loading={busy}
                      onClick={() => void handleRegenerate()}
                    >
                      {busy ? "Regenerating…" : "Regenerate codes"}
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      className="rounded-sm border-border"
                      onClick={closeRegenerate}
                      disabled={busy}
                    >
                      Cancel
                    </Button>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex gap-2">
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
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  className="rounded-sm border-border h-7"
                  onClick={openRegenerate}
                >
                  Regenerate recovery codes
                </Button>
              </div>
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
