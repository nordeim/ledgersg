"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
} from "@/components/ui/card";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { AlertCircle, Lock, Mail, User } from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuth } from "@/providers/auth-provider";
import { useClaimInvitation } from "@/hooks/use-members";
import { ApiError } from "@/lib/api-client";

/**
 * P10/H-2 — the registration page. The login page's "Create account" link
 * was a dead `href="#"` while `POST /api/v1/auth/register/` existed with
 * zero frontend consumers: a brand-new self-serve user could not enter the
 * product (P9's organisation-creation page was unreachable without curl).
 *
 * The backend's password floor is 12 characters (AUTH_PASSWORD_VALIDATORS
 * `min_length: 12`); a fresh registration is org-less by design, so a
 * successful registration routes to the organisation-creation page.
 *
 * P89 — the invite-link claim journey: an email-token invitation's
 * recipient lands here from the emailed link (/register?email=…&token=…):
 * the email prefills, and after a successful registration the token is
 * claimed (the invitation's accept) — a successful claim routes to the
 * dashboard (the claimed org is in the switcher); a typed claim failure
 * (expired / withdrawn / already claimed / email mismatch) surfaces
 * inline and falls back to the standard org-creation route.
 *
 * The `useSearchParams` call sits inside the P10/L-7 Suspense boundary
 * (the banking-page pattern) so prerendering keeps its structural gate.
 */
export function RegisterForm() {
  const [error, setError] = React.useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  // P197 (the verified-email gates): the post-register state — the
  // register mints NO session (the login ceremony is verified-gated),
  // so the page's answer is the verify-then-sign-in copy. The account
  // exists behind the calm 201; the emailed link is the user's path.
  const [verificationSent, setVerificationSent] = React.useState(false);
  // P154 (audit 2's M-03): the verification-gated claim state — the
  // accept-panel's claim can hit the typed email_not_verified refusal;
  // the panel names the emailed verify step and offers the retry
  // (the invitation is NOT consumed by the refusal — it stays
  // outstanding until claimed or withdrawn).
  const [needsVerification, setNeedsVerification] = React.useState(false);
  const [isClaiming, setIsClaiming] = React.useState(false);
  const router = useRouter();
  const searchParams = useSearchParams();
  const { register, user } = useAuth();
  const claimInvitation = useClaimInvitation();

  // the emailed link's prefill + single-use claim token
  const invitedEmail = searchParams.get("email") ?? "";
  const inviteToken = searchParams.get("token") ?? "";
  const [email, setEmail] = React.useState(invitedEmail);
  const [fullName, setFullName] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [confirmPassword, setConfirmPassword] = React.useState("");

  // P197: an AUTHENTICATED member re-opening the invitation link sees
  // the ACCEPT panel — the outstanding invitation's claim home (the
  // post-verify journey: register → verify → sign in → re-open this
  // link → accept). The unauthenticated registrant sees the form.
  // P199 (mirror-found): the panel keys on the INVITEE's identity, not
  // any live session — a different signed-in user (the e2e owner's
  // cookies riding the same browser context, or an operator opening
  // someone else's link) must keep the register form; flipping to the
  // panel mid-fill unmounted the form under the specs (and would
  // strand a real second registrant the same way).
  const showAcceptPanel = Boolean(
    user &&
      inviteToken &&
      user.email.toLowerCase() === invitedEmail.toLowerCase(),
  );

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setIsSubmitting(true);
    try {
      await register(email, password, fullName);
      // P197: the register answered the calm 201 — NO session, NO
      // auto-login (the verified gate retired the chain; the login
      // ceremony follows the emailed link). The page owns the
      // verify-then-sign-in copy; the invitation (if any) stays
      // outstanding for the post-sign-in accept panel.
      setVerificationSent(true);
    } catch (err) {
      if (err instanceof ApiError) {
        switch (err.status) {
          case 429:
            setError(
              "Too many registration attempts. Please wait and try again later."
            );
            break;
          default:
            setError(
              err.message || "Registration failed. Please try again."
            );
        }
      } else {
        setError("Unable to connect to server. Please check your connection.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  // P197/P154: the accept-the-invitation claim — the AUTHENTICATED,
  // VERIFIED member clicking the outstanding invitation's claim (the
  // re-opened link). The typed email_not_verified refusal (an edge:
  // the member signed in before following the verify link) keeps the
  // P154 copy + retry; the other typed claim errors surface inline.
  const handleAcceptInvitation = async () => {
    if (!inviteToken) return;
    setError(null);
    setIsClaiming(true);
    try {
      await claimInvitation.mutateAsync(inviteToken);
      router.push("/dashboard");
    } catch (claimError) {
      if (
        claimError instanceof ApiError &&
        claimError.code === "email_not_verified"
      ) {
        setNeedsVerification(true);
        return;
      }
      setError(
        claimError instanceof Error
          ? claimError.message
          : "Could not accept the invitation."
      );
    } finally {
      setIsClaiming(false);
    }
  };

  // P154 (audit 2's M-03): the post-verification claim retry — the
  // emailed verification link was followed (the user's proof); the
  // outstanding invitation token is claimed again. Same routing and
  // error semantics as the register-time claim.
  const handleClaimRetry = async () => {
    if (!inviteToken) return;
    setError(null);
    setIsClaiming(true);
    try {
      await claimInvitation.mutateAsync(inviteToken);
      router.push("/dashboard");
    } catch (claimError) {
      if (
        claimError instanceof ApiError &&
        claimError.code === "email_not_verified"
      ) {
        setError(
          "Still unverified — follow the verification link we emailed you, then try again."
        );
        return;
      }
      setError(
        claimError instanceof Error
          ? claimError.message
          : "Could not accept the invitation."
      );
    } finally {
      setIsClaiming(false);
    }
  };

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
            {inviteToken
              ? "Create your account to accept the invitation"
              : "Create your account"}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {verificationSent ? (
            // P197 (the verified-email gates): the post-register panel —
            // the register answered the calm 201 and minted NO session
            // (the login ceremony is verified-gated); the emailed link is
            // the user's path. The invited registrant's copy names the
            // re-open-the-link accept step (the invitation stays open).
            <div className="space-y-4" data-testid="verify-then-claim-panel">
              <Alert
                variant="default"
                className="rounded-sm border-accent-primary bg-accent-primary/10"
              >
                <Mail className="h-4 w-4" />
                <AlertTitle>Check your email</AlertTitle>
                <AlertDescription>
                  We sent a verification link to {email}. Follow it to verify
                  your address, then sign in.
                  {inviteToken
                    ? " Your invitation stays open — after signing in, re-open the invitation link from your email to accept it."
                    : ""}
                </AlertDescription>
              </Alert>
              <Link
                href="/login"
                className="text-sm text-accent-primary underline-offset-4 hover:underline block text-center"
              >
                Already verified? Sign in
              </Link>
            </div>
          ) : needsVerification ? (
            // P154 (audit 2's M-03): the verification panel — the claim
            // was gated (the typed email_not_verified refusal); the
            // invitation is still outstanding, the verify step is the
            // remedy, and the retry accepts. P197: the refusal fires
            // from the ACCEPT panel (the authenticated member signed in
            // before following the verify link) — this branch overrides
            // the accept panel until the retry succeeds.
            <div className="space-y-4" data-testid="verify-then-claim-panel">
              <Alert
                variant="destructive"
                className="rounded-sm border-alert bg-alert/10"
              >
                <AlertCircle className="h-4 w-4" />
                <AlertTitle>Verify your email to accept the invitation</AlertTitle>
                <AlertDescription>
                  Your account was created, and the invitation to join is
                  still waiting. We sent a verification link to {email} —
                  follow it, then accept the invitation below.
                </AlertDescription>
              </Alert>
              {error && (
                <p className="text-sm text-alert" role="alert">
                  {error}
                </p>
              )}
              <Button
                type="button"
                onClick={handleClaimRetry}
                disabled={isClaiming}
                className="w-full"
              >
                {isClaiming ? "Accepting…" : "I've verified — accept the invitation"}
              </Button>
            </div>
          ) : showAcceptPanel ? (
            // P197: the AUTHENTICATED member re-opening the invitation
            // link — the outstanding invitation's accept home (the
            // post-verify journey's last step: register → verify →
            // sign in → re-open this link → accept).
            <div className="space-y-4" data-testid="accept-invitation-panel">
              <Alert
                variant="default"
                className="rounded-sm border-accent-primary bg-accent-primary/10"
              >
                <Mail className="h-4 w-4" />
                <AlertTitle>Accept the invitation</AlertTitle>
                <AlertDescription>
                  You&apos;re signed in as {user?.email}. Accept the invitation to join
                  the organisation.
                </AlertDescription>
              </Alert>
              {error && (
                <p className="text-sm text-alert" role="alert">
                  {error}
                </p>
              )}
              <Button
                type="button"
                onClick={handleAcceptInvitation}
                disabled={isClaiming}
                className="w-full"
              >
                {isClaiming ? "Accepting…" : "I've verified — accept the invitation"}
              </Button>
            </div>
          ) : (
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
                htmlFor="fullName"
              >
                Full Name
              </label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <Input
                  id="fullName"
                  type="text"
                  name="fullName"
                  required
                  maxLength={255}
                  className={cn(
                    "pl-10 rounded-sm border-border bg-surface",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  placeholder="Tan Ah Kow"
                  disabled={isSubmitting}
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                />
              </div>
            </div>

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
                  required
                  className={cn(
                    "pl-10 rounded-sm border-border bg-surface",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  placeholder="you@company.sg"
                  disabled={isSubmitting}
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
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
                  id="password"
                  type="password"
                  name="password"
                  required
                  minLength={12}
                  className={cn(
                    "pl-10 rounded-sm border-border bg-surface",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  placeholder="At least 12 characters"
                  disabled={isSubmitting}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
            </div>

            <div className="space-y-2">
              <label
                className="text-sm font-medium text-text-secondary"
                htmlFor="confirmPassword"
              >
                Confirm Password
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <Input
                  id="confirmPassword"
                  type="password"
                  name="confirmPassword"
                  required
                  minLength={12}
                  className={cn(
                    "pl-10 rounded-sm border-border bg-surface",
                    "focus-visible:ring-accent-primary/50"
                  )}
                  placeholder="Re-enter your password"
                  disabled={isSubmitting}
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                />
              </div>
            </div>

            <Button
              type="submit"
              className="w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              disabled={isSubmitting}
              aria-busy={isSubmitting}
            >
              {isSubmitting ? (
                <span className="flex items-center gap-2">
                  <span className="w-4 h-4 border-2 border-void/30 border-t-void rounded-full animate-spin" />
                  Creating account...
                </span>
              ) : (
                "Create Account"
              )}
            </Button>

            <p className="text-center text-sm text-text-secondary">
              Already have an account?{" "}
              <Link
                href="/login"
                className="text-accent-primary hover:text-accent-primary-dim underline-offset-4 hover:underline"
              >
                Sign in
              </Link>
            </p>
          </form>
          )}
        </CardContent>
      </Card>
    </main>
  );
}
