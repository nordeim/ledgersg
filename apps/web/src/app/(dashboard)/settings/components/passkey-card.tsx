"use client";

import { useCallback, useEffect, useState } from "react";
import { Loader2, ShieldCheck, ShieldOff } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api, ApiError, endpoints } from "@/lib/api-client";
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import {
  createPasskey,
  parseRegistrationOptions,
  webAuthnAvailable,
  type RegistrationOptionsJson,
} from "@/lib/webauthn";

/**
 * P139/H-02 — the Settings "Security keys & passkeys" card (audit 2's
 * H-02 third leg): the passkey console. The live credential list (one
 * row per registered browser credential — many per user, the
 * multi-device doctrine); the add flow (the backend's options JSON →
 * `navigator.credentials.create` → the finish POST verifies the
 * attestation against the sealed challenge); the per-row remove
 * requires the password re-auth (the TOTP deactivate's own mirror — a
 * stolen access token alone cannot strip the factor). Where the Web
 * Authentication API is absent the card says so honestly instead of
 * rendering a dead button.
 */

interface PasskeyRow {
  id: string;
  created_at: string | null;
  last_used_at: string | null;
  transports: string[];
}

/** The backend-authored refusal message (ApiError, or the same
 * envelope carried by a plain Error) — the mfa-card seam. */
function refusalMessage(err: unknown, fallback: string): string {
  if (err instanceof Error && (err instanceof ApiError || "code" in err)) {
    return err.message;
  }
  return fallback;
}

export function PasskeyCard() {
  const [rows, setRows] = useState<PasskeyRow[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  // the remove half (the password re-auth)
  const [removing, setRemoving] = useState<PasskeyRow | null>(null);
  const [password, setPassword] = useState("");
  // P194 (audit 2's M-08): the removal is step-up-gated — the 403
  // refusal renders the shared prompt; the verified re-fire runs the
  // same {password} mutation (the TOTP disarm's own parity)
  const [removeStepUp, setRemoveStepUp] = useState(false);
  const [removeStepUpFactor, setRemoveStepUpFactor] = useState<"totp" | "webauthn">("totp");
  // P147 (F-02): the add half's own re-auth (a separate field — the two
  // dialogs never share a half-typed secret)
  const [addPassword, setAddPassword] = useState("");

  const available = webAuthnAvailable();

  const reload = useCallback(() => {
    api
      .get<{ credentials: PasskeyRow[] }>(endpoints.auth.webauthn)
      .then((data) => setRows(data.credentials))
      .catch(() => setLoadError("The passkey list could not be loaded."));
  }, []);

  useEffect(() => {
    reload();
    return () => {
      /* the mount's own cleanup (the single fetch is fire-and-forget
       * on a mounted card — no subscription to tear down) */
    };
  }, [reload]);

  async function handleAdd() {
    setError(null);
    setMessage(null);
    if (!addPassword) {
      setError("Your password is required to add a passkey.");
      return;
    }
    setBusy(true);
    try {
      // P147 (F-02): the register re-auth — the password rides BOTH the
      // begin and the finish (the stolen-token planting closed)
      const begin = await api.post<{ public_key: RegistrationOptionsJson }>(
        endpoints.auth.webauthnRegisterBegin,
        { password: addPassword }
      );
      const payload = await createPasskey(
        parseRegistrationOptions(begin.public_key)
      );
      await api.post(endpoints.auth.webauthnRegisterFinish, {
        ...payload,
        password: addPassword,
      });
      setMessage("Passkey added — sign-in can now use it as your second factor.");
      reload();
    } catch (err) {
      // the browser's own ceremony refusal (NotAllowedError et al.) or
      // the backend's typed webauthn_* envelope
      setError(
        refusalMessage(
          err,
          "The passkey ceremony failed — your browser may not support it."
        )
      );
    } finally {
      setBusy(false);
    }
  }

  async function handleRemove() {
    if (!removing) return;
    setError(null);
    setBusy(true);
    try {
      await api.delete(endpoints.auth.webauthnRemove(removing.id), {
        password,
      });
      setMessage("Passkey removed.");
      setRemoving(null);
      setPassword("");
      setRemoveStepUp(false);
      reload();
    } catch (err) {
      // P194 (audit 2's M-08): the step-up refusal — the removal joins
      // the gated family; the ceremony opens the window and the
      // verified re-fire runs this same mutation unchanged (the TOTP
      // disarm's own parity — a stolen token strips nothing)
      if (err instanceof ApiError && err.code === "mfa_step_up_required") {
        setRemoveStepUp(true);
        setRemoveStepUpFactor(
          err.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
      } else {
        // the typed invalid_credentials refusal — the password re-auth
        setError(refusalMessage(err, "The removal request failed."));
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="text-base font-medium text-text-primary">
          Security keys &amp; passkeys
        </CardTitle>
        {rows && rows.length > 0 ? (
          <ShieldCheck className="h-4 w-4 text-text-muted" aria-hidden />
        ) : (
          <ShieldOff className="h-4 w-4 text-text-muted" aria-hidden />
        )}
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-xs text-text-muted">
          A device-bound second factor (WebAuthn/passkey): the browser or
          security key proves itself cryptographically — no code to type, no
          phishable secret to steal. Approvers and admins are required to
          hold a second factor before being granted the privileged role.
        </p>

        {loadError ? (
          <p className="text-xs text-alert" role="alert">
            {loadError}
          </p>
        ) : rows === null ? (
          <p className="text-xs text-text-muted flex items-center gap-2">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden />{" "}
            Loading passkeys…
          </p>
        ) : (
          <div className="space-y-3">
            {message && (
              <p className="text-xs text-text-secondary" data-testid="passkey-message">
                {message}
              </p>
            )}
            {rows.length === 0 ? (
              <p className="text-xs text-text-secondary" data-testid="passkey-empty">
                No passkeys registered on this account.
              </p>
            ) : (
              <div className="space-y-1" aria-label="the registered passkeys">
                {rows.map((row) => (
                  <div
                    key={row.id}
                    className="flex items-center justify-between gap-2 rounded-sm border border-border bg-surface px-3 py-1.5"
                    data-testid="passkey-row"
                  >
                    <div className="min-w-0">
                      <p className="font-mono text-xs text-text-secondary truncate">
                        {row.id.slice(0, 12)}…
                      </p>
                      <p className="text-[10px] text-text-muted">
                        {row.last_used_at
                          ? `last used ${new Date(row.last_used_at).toLocaleDateString()}`
                          : "never used"}
                      </p>
                    </div>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="rounded-sm border-border h-7"
                      onClick={() => {
                        setRemoving(row);
                        setPassword("");
                        setError(null);
                      }}
                      disabled={busy}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>
            )}
            {error && (
              <p className="text-xs text-alert" role="alert" data-testid="passkey-error">
                {error}
              </p>
            )}
            {removing ? (
              <div className="space-y-2" aria-label="the removal re-auth">
                {removeStepUp && (
                  // P194 (audit 2's M-08): the removal's own ceremony —
                  // the 403 refusal rendered as the shared prompt; the
                  // verified re-fire re-sends the same {password}
                  // mutation (the window is open)
                  <StepUpPrompt
                    scope="passkey_removal"
                    factor={removeStepUpFactor}
                    onVerified={() => void handleRemove()}
                    onCancel={() => setRemoveStepUp(false)}
                  />
                )}
                <label
                  className="text-sm font-medium text-text-secondary"
                  htmlFor="passkey-password"
                >
                  Password (re-auth to remove the passkey)
                </label>
                <Input
                  id="passkey-password"
                  type="password"
                  autoComplete="current-password"
                  className="rounded-sm border-border bg-surface focus-visible:ring-accent-primary/50"
                  placeholder="••••••••"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  disabled={busy}
                />
                <div className="flex gap-2">
                  <Button
                    type="button"
                    className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                    onClick={() => void handleRemove()}
                    disabled={busy || password.length === 0}
                    data-testid="passkey-remove-confirm"
                  >
                    {busy ? (
                      <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                    ) : (
                      "Confirm removal"
                    )}
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    className="rounded-sm border-border"
                    onClick={() => {
                      setRemoving(null);
                      setPassword("");
                      setError(null);
                      setRemoveStepUp(false);
                    }}
                    disabled={busy}
                  >
                    Cancel
                  </Button>
                </div>
              </div>
            ) : available ? (
              <div className="space-y-2" aria-label="the add-passkey re-auth">
                {/* P147 (F-02): the register re-auth — the password is
                    asked BEFORE the browser ceremony */}
                <label
                  className="text-xs font-medium text-text-muted"
                  htmlFor="passkey-add-password"
                >
                  Password (re-auth)
                </label>
                <Input
                  id="passkey-add-password"
                  type="password"
                  autoComplete="current-password"
                  className="rounded-sm border-border bg-surface focus-visible:ring-accent-primary/50"
                  placeholder="••••••••"
                  value={addPassword}
                  onChange={(event) => setAddPassword(event.target.value)}
                  disabled={busy}
                />
              <Button
                type="button"
                className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                onClick={() => void handleAdd()}
                disabled={busy || addPassword.length === 0}
                data-testid="passkey-add"
              >
                {busy ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                ) : (
                  "Add passkey"
                )}
              </Button>
              </div>
            ) : (
              <p className="text-xs text-text-muted">
                This browser does not expose the Web Authentication API — a
                passkey cannot be registered here.
              </p>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
