"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
} from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircle, KeyRound, Lock, Mail } from "lucide-react";
import { cn } from "@/lib/utils";
import { safeRedirect } from "@/lib/safe-redirect";
import { useAuth } from "@/providers/auth-provider";
import { api, ApiError, endpoints } from "@/lib/api-client";
import {
  getPasskeyAssertion,
  parseAssertionOptions,
  webAuthnAvailable,
  type AssertionOptionsJson,
} from "@/lib/webauthn";

export default function LoginPage() {
  const [error, setError] = React.useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  // P136/H-02: the typed mfa_required 401 branches the form into the
  // second-factor step (the email + password stay — the resubmit rides
  // the same credentials plus the code)
  const [mfaStep, setMfaStep] = React.useState(false);
  // P335/L6: when the code step unmounts (mfa_state_changed) focus used
  // to drop to <body> — the next Tab started at Email. The restart is a
  // password resubmit, so focus belongs on the password field, and it
  // can only land once the submit has released the disabled state: the
  // error arm raises a one-shot ref and the isSubmitting effect spends
  // it (a ref, not state — the effect only touches the DOM).
  const passwordRef = React.useRef<HTMLInputElement | null>(null);
  const returnFocusToPassword = React.useRef(false);
  React.useEffect(() => {
    if (!isSubmitting && returnFocusToPassword.current) {
      returnFocusToPassword.current = false;
      passwordRef.current?.focus();
    }
  }, [isSubmitting]);
  // P139/H-02: the typed webauthn_required 401 branches the form into
  // the passkey step (the same credentials stay — the ceremony runs
  // through the browser's Web Authentication API, the finish mints the
  // session)
  const [passkeyStep, setPasskeyStep] = React.useState(false);
  // the passkey ceremony needs the (already password-verified)
  // credentials at button-click time — the form inputs are uncontrolled
  const [passkeyCredentials, setPasskeyCredentials] = React.useState<{
    email: string;
    password: string;
  } | null>(null);
  const router = useRouter();
  const { login, completeLogin } = useAuth();

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    const formData = new FormData(e.currentTarget);
    const email = formData.get("email") as string;
    const password = formData.get("password") as string;
    const totpCode = (formData.get("totp_code") as string | null) || undefined;

    try {
      await login(email, password, mfaStep ? totpCode : undefined);

      // Check for redirect parameter — P16/FE-M1: only same-app paths
      // are honoured. Pushing the param verbatim was an open redirect
      // (CWE-601): /login?redirect=https://phish.example sent the user
      // off-site right after authentication. P201: the shared
      // `safeRedirect` (audits 2026-12-12_3 N-1 / _5 R5-L1) also closes
      // the backslash blind spot — `/\evil.com` normalizes to a
      // protocol-relative hop the old path-only check could not see.
      const params = new URLSearchParams(window.location.search);
      router.push(safeRedirect(params.get("redirect")));
    } catch (err) {
      // Handle API errors
      if (err instanceof ApiError) {
        // P136/H-02: the typed second-factor codes branch the form —
        // mfa_required reveals the code step (the resubmit carries the
        // totp_code); invalid_totp / mfa_locked stay on the code step
        // with their actionable copy (the P101 account_locked
        // precedent: an actionable notice is never masked as a generic
        // wrong-password — a locked user who sees "invalid code" keeps
        // failing and stays locked).
        if (err.code === "mfa_required") {
          setMfaStep(true);
          setError(
            "Enter your authenticator's current code to complete the sign-in."
          );
          return;
        }
        // P139/H-02: the passkey factor — the ceremony branch. The
        // browser's Web Authentication API carries the second factor:
        // begin (the password verdict mints the challenge) → the
        // browser's assertion → the finish mints the session.
        if (err.code === "webauthn_required") {
          if (!webAuthnAvailable()) {
            setError(
              "This account signs in with a passkey — this browser does " +
                "not expose the Web Authentication API. Use a " +
                "passkey-capable browser, or disable the passkey from " +
                "another signed-in device."
            );
            return;
          }
          setPasskeyStep(true);
          setPasskeyCredentials({ email, password });
          setError(
            "This account signs in with a passkey — use yours to complete the sign-in."
          );
          return;
        }
        // P141/register-row-1: the breach-alert forced-reset refusal —
        // terminal for the form (no resubmit around it; the reset flow
        // is the only path forward). The account_locked precedent: the
        // actionable notice is never masked as the generic
        // wrong-password — the forgot-password link below is the
        // escalation's own route.
        if (err.code === "password_reset_required") {
          setError(
            "Your email address appeared in a known data breach and a " +
              "password reset is required before you can sign in. Use the " +
              "Forgot password link to receive a reset email, then sign in " +
              "with your new password."
          );
          return;
        }
        // P157 (audit 1's M-12): the per-org MFA policy's login gate —
        // terminal for the form (the password_reset_required copy class:
        // no resubmit around it). The organisation requires a second
        // factor for this role; the enrolment window story + the
        // manager-rescue remedy ride the refusal's own copy.
        if (err.code === "mfa_enrolment_required") {
          setError(
            err.message ||
              "Your organisation requires two-factor authentication " +
                "for your role. Enable it from Settings after signing in " +
                "within your enrolment window; past it, ask your " +
                "organisation manager to re-save the MFA policy to " +
                "re-issue the window."
          );
          return;
        }
        // P333/C1: the mid-login MFA change — the backend's typed 401
        // from verify_login_code when the confirmed device vanished
        // between the password verdict and the code submit (the
        // fail-CLOSED gate: "start the sign-in again"). Its message
        // does not match the 401 arm's /account locked/ passthrough, so
        // it fell through to the generic wrong-password copy — the
        // same masking class. The mfa_locked branch's own shape: the
        // backend's actionable message renders verbatim.
        if (err.code === "mfa_state_changed") {
          // P334/E2: the remedy is "start the sign-in again" — return
          // the form to the password step so it can be followed (the
          // code input is `required`; leaving mfaStep true made the
          // restart impossible without typing a code the backend no
          // longer reads). A re-enrolled account answers mfa_required
          // on the next submit and the step reappears.
          setMfaStep(false);
          setError(err.message);
          returnFocusToPassword.current = true;
          return;
        }
        // P236/V6 (LSG15-M01, verified live + source): mfa_locked is
        // handled REGARDLESS of mfaStep — the backend's cold-login
        // path gates a locked device BEFORE minting the challenge
        // (auth_service answers mfa_locked first on the no-code
        // submit), so the locked user's FIRST attempt must render the
        // lockout notice, never the generic wrong-password copy (the
        // P101 account_locked precedent's cold-path application).
        // invalid_totp stays mfaStep-gated (the code-step-only code).
        // P330/D1: the passkey arm's typed webauthn_locked (the
        // all-locked credential set answers it on the cold password
        // submit) joins the explicit branch — the lockout notice never
        // depends on the default arm's message passthrough.
        if (
          err.code === "mfa_locked" ||
          err.code === "webauthn_locked" ||
          (mfaStep && err.code === "invalid_totp")
        ) {
          setError(err.message);
          return;
        }
        switch (err.status) {
          case 401:
            // P101/A14: the lockout notice is user-actionable — it must
            // NOT be masked as a generic wrong-password (a locked user
            // who sees "invalid password" keeps failing and stays
            // locked). The backend's account_locked message carries the
            // remaining minutes; every other 401 keeps the normalized
            // no-leak copy.
            setError(
              /account locked/i.test(err.message)
                ? err.message
                : "Invalid email or password. Please try again."
            );
            break;
          case 429:
            setError("Too many login attempts. Please wait and try again later.");
            break;
          default:
            setError(err.message || "An error occurred. Please try again.");
        }
      } else {
        setError("Unable to connect to server. Please check your connection.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  // P139/H-02: the passkey ceremony — begin (the password verdict
  // already happened; the backend mints the assertion challenge for
  // this account) → the browser's assertion → the finish (the JWT pair
  // + the session cookies land; the same redirect the plain login
  // takes).
  async function handlePasskey() {
    if (!passkeyCredentials) return;
    setIsSubmitting(true);
    setError(null);
    try {
      const begin = await api.post<{ public_key: AssertionOptionsJson }>(
        endpoints.auth.webauthnLoginBegin,
        passkeyCredentials
      );
      const assertion = await getPasskeyAssertion(
        parseAssertionOptions(begin.public_key)
      );
      const response = await api.post<{
        user: {
          id: string;
          email: string;
          full_name: string;
          phone?: string;
          is_active: boolean;
          last_login_at?: string;
        };
        tokens: { access: string; access_expires: string };
      }>(endpoints.auth.webauthnAssertionFinish, assertion);
      await completeLogin(response);
      const params = new URLSearchParams(window.location.search);
      router.push(safeRedirect(params.get("redirect")));
    } catch (err) {
      if (err instanceof ApiError) {
        // the typed refusals: webauthn_challenge_expired (restart the
        // ceremony) / the browser's own NotAllowedError shapes
        setError(err.message || "The passkey sign-in failed — try again.");
      } else {
        setError("The passkey sign-in failed — try again.");
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  // P142 (the register's head): the passwordless path — the email
  // field is shared, the password is bypassed (the passkey's possession
  // proof is the ONLY factor; the begin POST carries ONLY the email)
  const [passwordlessBusy, setPasswordlessBusy] = React.useState(false);

  // P142: the alternate submit — begin (the email-only POST; the
  // no-enumeration doctrine's synthesized options make decoy begins
  // die client-side) → the browser's assertion → the finish (the JWT
  // pair + the session cookies land; the same redirect the plain
  // login takes).
  async function handlePasswordless() {
    if (!webAuthnAvailable()) {
      setError(
        "This browser does not expose the Web Authentication API — a " +
          "passkey sign-in needs a passkey-capable browser."
      );
      return;
    }
    const form = document.getElementById("email") as HTMLInputElement | null;
    const email = form?.value?.trim();
    if (!email) {
      setError("Enter your email address first — the passkey sign-in needs it to find your account.");
      return;
    }
    setPasswordlessBusy(true);
    setError(null);
    try {
      const begin = await api.post<{ public_key: AssertionOptionsJson }>(
        endpoints.auth.webauthnPasswordlessBegin,
        { email }
      );
      const assertion = await getPasskeyAssertion(
        parseAssertionOptions(begin.public_key)
      );
      const response = await api.post<{
        user: {
          id: string;
          email: string;
          full_name: string;
          phone?: string;
          is_active: boolean;
          last_login_at?: string;
        };
        tokens: { access: string; access_expires: string };
      }>(endpoints.auth.webauthnAssertionFinish, assertion);
      await completeLogin(response);
      const params = new URLSearchParams(window.location.search);
      router.push(safeRedirect(params.get("redirect")));
    } catch (err) {
      if (err instanceof ApiError) {
        // the typed refusals: account_locked / password_reset_required
        // carry the backend's actionable copy (the P101/P141 doctrine
        // — never masked as a generic failure); every other refusal
        // gets the calm retry copy
        setError(
          err.code === "account_locked" || err.code === "password_reset_required"
            ? err.message
            : err.message || "The passkey sign-in failed — try again."
        );
      } else {
        setError("The passkey sign-in failed — try again.");
      }
    } finally {
      setPasswordlessBusy(false);
    }
  }

  return (
    <main className="min-h-screen flex items-center justify-center bg-void p-4">
      <Card className="w-full max-w-md border-border bg-carbon rounded-sm">
        <CardHeader className="space-y-1 text-center">
          <div className="flex items-center justify-center gap-2 mb-4">
            <div className="w-10 h-10 bg-accent-primary flex items-center justify-center rounded-sm">
              <span className="font-mono font-bold text-void text-xl">L</span>
            </div>
            <h1 className="font-display text-2xl text-text-primary">
              LEDGER<span className="text-accent-primary">SG</span>
            </h1>
          </div>
          <CardDescription className="text-text-secondary">
            Sign in to your account
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} method="post" className="space-y-4">
            {error && (
              <Alert
                variant="destructive"
                className="rounded-sm border-alert bg-alert/10"
              >
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}

            <div className="space-y-2">
              <label
                className="text-sm font-medium text-text-secondary"
                htmlFor="email"
              >
                Email
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <Input
                  id="email"
                  type="email"
                  name="email"
                  autoComplete="username"
                  required
                  className={cn(
                    "pl-10 rounded-sm border-border bg-surface",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  placeholder="you@company.sg"
                  disabled={isSubmitting}
                />
              </div>
            </div>

            <div className="space-y-2">
              <label
                className="text-sm font-medium text-text-secondary"
                htmlFor="password"
              >
                Password
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <Input
                  ref={passwordRef}
                  id="password"
                  type="password"
                  name="password"
                  autoComplete="current-password"
                  required
                  minLength={8}
                  className={cn(
                    "pl-10 rounded-sm border-border bg-surface",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  placeholder="••••••••"
                  disabled={isSubmitting}
                />
              </div>
            </div>

            {/* P139/H-02: the passkey step — revealed by the typed
                webauthn_required refusal; the button runs the browser's
                Web Authentication ceremony (begin → assertion → finish) */}
            {passkeyStep && (
              <div
                className="space-y-3 rounded-sm border border-border bg-surface p-4"
                aria-label="the passkey sign-in step"
                data-testid="passkey-step"
              >
                <p className="text-sm text-text-secondary">
                  Use your passkey to finish signing in — the browser will ask
                  you to confirm it.
                </p>
                <Button
                  type="button"
                  className="w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                  onClick={() => void handlePasskey()}
                  disabled={isSubmitting}
                  aria-busy={isSubmitting}
                  data-testid="passkey-use"
                >
                  {isSubmitting ? (
                    <span className="flex items-center gap-2">
                      <span className="w-4 h-4 border-2 border-void/30 border-t-void rounded-full animate-spin" />
                      Waiting for your passkey...
                    </span>
                  ) : (
                    "Use your passkey"
                  )}
                </Button>
              </div>
            )}

            {/* P136/H-02: the second-factor step — revealed by the typed
                mfa_required refusal; the resubmit carries totp_code.
                P140: the input takes the 6-digit authenticator code OR
                the 128-bit recovery code (the backend's single-use
                fallback — the pre-P140 maxLength=6 physically blocked
                delivering one: a user who lost the authenticator could
                not sign in through the web app). */}
            {mfaStep && (
              <div className="space-y-2">
                <label
                  className="text-sm font-medium text-text-secondary"
                  htmlFor="totp_code"
                >
                  Two-factor code
                </label>
                <div className="relative">
                  <KeyRound className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                  <Input
                    id="totp_code"
                    type="text"
                    name="totp_code"
                    inputMode="text"
                    autoComplete="one-time-code"
                    // P331 (r4's I-01): the 128-bit recovery code is 32
                    // hex chars; a GROUPED entry (spaces/dashes — the
                    // backend normalises them) is longer than the raw
                    // form, so the cap must leave room for the separators.
                    maxLength={64}
                    required
                    autoFocus
                    className={cn(
                      "pl-10 rounded-sm border-border bg-surface",
                      "focus-visible:ring-accent-primary/50"
                    )}
                    placeholder="123456 or a recovery code"
                    disabled={isSubmitting}
                  />
                </div>
                {/* P161 (audit 2's L-02): the validity-window copy — the
                    ±1-step window is the P136-tested domain rule; the
                    user-facing sentence reduces support load (the audit's
                    own fix text: "codes remain valid ~90 s"). The
                    recovery-code rider: single-use (the P140 contract). */}
                <p
                  className="text-xs text-text-muted"
                  data-testid="totp-validity-copy"
                >
                  Authenticator codes stay valid for about 90 seconds
                  after they appear; if the current one fails, wait for
                  the next. A recovery code works once
                  <span data-testid="recovery-single-use-copy">
                    {" "}
                    — each is single-use
                  </span>
                  .
                </p>
              </div>
            )}

            <Button
              type="submit"
              className="w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              disabled={isSubmitting}
              aria-busy={isSubmitting}
            >
              {isSubmitting ? (
                <span className="flex items-center gap-2">
                  <span className="w-4 h-4 border-2 border-void/30 border-t-void rounded-full animate-spin" />
                  Signing in...
                </span>
              ) : (
                "Sign In"
              )}
            </Button>

            {/* P142 (the register's head): the alternate submit — the
                passkey-only path (the email field is shared; the
                password is bypassed; the possession proof is the only
                factor) */}
            <Button
              type="button"
              variant="outline"
              className="w-full rounded-sm border-border bg-surface text-text-primary hover:bg-surface-dim"
              onClick={() => void handlePasswordless()}
              disabled={passwordlessBusy || isSubmitting}
              aria-busy={passwordlessBusy}
              data-testid="passwordless-use"
            >
              {passwordlessBusy ? (
                <span className="flex items-center gap-2">
                  <span className="w-4 h-4 border-2 border-border border-t-accent-primary rounded-full animate-spin" />
                  Waiting for your passkey...
                </span>
              ) : (
                "Use a passkey instead"
              )}
            </Button>

            <div className="flex items-center justify-between text-sm">
              {/* P101/A14: "Forgot password?" RESTORED — the reset
                  endpoint is backend-real now (P10/H-2 removed the link
                  truthfully when no reset flow existed; the P89
                  email-token pattern + the P101 account-security batch
                  close the registered debt). */}
              <Link
                href="/forgot-password"
                className="text-accent-primary hover:text-accent-primary-dim underline-offset-4 hover:underline"
              >
                Forgot password?
              </Link>
              <Link
                href="/register"
                className="text-accent-primary hover:text-accent-primary-dim underline-offset-4 hover:underline"
              >
                Create account
              </Link>
            </div>

            <p className="text-center text-xs text-text-secondary pt-4">
              By signing in, you agree to our Terms of Service and Privacy Policy
            </p>
          </form>
        </CardContent>
      </Card>
    </main>
  );
}
