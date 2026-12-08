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
import { useAuth } from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";

export default function LoginPage() {
  const [error, setError] = React.useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  // P136/H-02: the typed mfa_required 401 branches the form into the
  // second-factor step (the email + password stay — the resubmit rides
  // the same credentials plus the code)
  const [mfaStep, setMfaStep] = React.useState(false);
  const router = useRouter();
  const { login } = useAuth();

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
      // off-site right after authentication. Absolute URLs, protocol-
      // relative //host and anything not starting with / go to the
      // dashboard.
      const params = new URLSearchParams(window.location.search);
      const requested = params.get("redirect") || "/dashboard";
      const redirect =
        requested.startsWith("/") && !requested.startsWith("//")
          ? requested
          : "/dashboard";

      router.push(redirect);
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
        if (mfaStep && (err.code === "invalid_totp" || err.code === "mfa_locked")) {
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
          <form onSubmit={handleSubmit} className="space-y-4">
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
                  id="password"
                  type="password"
                  name="password"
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

            {/* P136/H-02: the second-factor step — revealed by the typed
                mfa_required refusal; the resubmit carries totp_code */}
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
                    inputMode="numeric"
                    pattern="[0-9]{6}"
                    maxLength={6}
                    required
                    autoFocus
                    className={cn(
                      "pl-10 rounded-sm border-border bg-surface",
                      "focus-visible:ring-accent-primary/50"
                    )}
                    placeholder="123456"
                    disabled={isSubmitting}
                  />
                </div>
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
