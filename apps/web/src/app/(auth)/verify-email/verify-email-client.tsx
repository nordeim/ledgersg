"use client";

import * as React from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircle, CheckCircle2, Loader2 } from "lucide-react";
import { api, ApiError, endpoints } from "@/lib/api-client";

type Phase = "confirming" | "verified" | "failed";
type ResendState = "idle" | "sending" | "sent" | "error";

/**
 * P101/A14 — the email-verification landing flow: the emailed link's
 * single-use token is confirmed on landing (the link IS the user's
 * action). A typed failure (expired / used / superseded) renders the
 * backend's message; an incomplete link says so plainly.
 *
 * P104/C — the re-send surface: the failed state carried a FALSE
 * affordance ("Sign in and request one from your profile" — the
 * profile has no such control). The landing page the user arrives on
 * with a dead link is the natural surface for the always-calm re-send:
 * the email input + the Re-send button call
 * POST /api/v1/auth/verify-email/ and render the identical 200 copy
 * whether or not the address is registered — the calm contract is the
 * feature (no registered/unregistered distinction in ANY state).
 */
export function VerifyEmailClient() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token") ?? "";
  const [phase, setPhase] = React.useState<Phase>(
    token ? "confirming" : "failed"
  );
  const [message, setMessage] = React.useState<string | null>(
    token ? null : "This verification link is incomplete — use the link from the email."
  );

  const [resendEmail, setResendEmail] = React.useState("");
  const [resendState, setResendState] = React.useState<ResendState>("idle");
  const [resendMessage, setResendMessage] = React.useState<string | null>(
    null
  );

  React.useEffect(() => {
    if (!token) {
      return;
    }
    let cancelled = false;
    (async () => {
      try {
        await api.post<{ message: string; email: string }>(
          endpoints.auth.verifyEmailConfirm,
          { token }
        );
        if (!cancelled) {
          setPhase("verified");
          setMessage(null);
        }
      } catch (err) {
        if (cancelled) {
          return;
        }
        setPhase("failed");
        setMessage(
          err instanceof ApiError
            ? err.message
            : "Unable to connect to server. Please check your connection."
        );
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [token]);

  const onResend = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!resendEmail || resendState === "sending") {
      return;
    }
    setResendState("sending");
    setResendMessage(null);
    try {
      const resp = await api.post<{ message: string }>(
        endpoints.auth.verifyEmail,
        { email: resendEmail }
      );
      // the ALWAYS-CALM 200 copy, rendered verbatim (the calm contract
      // is the feature — no registered/unregistered distinction)
      setResendState("sent");
      setResendMessage(resp.message);
    } catch (err) {
      setResendState("error");
      setResendMessage(
        err instanceof ApiError
          ? err.message
          : "Unable to connect to server. Please check your connection."
      );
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
        </CardHeader>
        <CardContent>
          {phase === "confirming" && (
            <div className="flex flex-col items-center gap-3 py-4" role="status">
              <Loader2 className="h-8 w-8 animate-spin text-accent-primary" />
              <p className="text-sm text-text-secondary">
                Confirming your email address...
              </p>
            </div>
          )}
          {phase === "verified" && (
            <div className="space-y-4" role="status">
              <Alert className="rounded-sm border-success bg-success/10">
                <CheckCircle2 className="h-4 w-4" />
                <AlertDescription>
                  Your email address is confirmed. The verified flag now shows
                  on your profile.
                </AlertDescription>
              </Alert>
              <Link
                href="/login"
                className="block w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim text-center py-2 text-sm font-medium"
              >
                Sign in
              </Link>
            </div>
          )}
          {phase === "failed" && (
            <div className="space-y-4">
              <Alert
                variant="destructive"
                className="rounded-sm border-alert bg-alert/10"
              >
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>{message}</AlertDescription>
              </Alert>
              {/* P104/C: the honest re-send surface — the false "request
                  one from your profile" affordance retired; the calm
                  re-send lives HERE (the page the dead link lands on) */}
              <form onSubmit={onResend} className="space-y-3" noValidate>
                <label
                  htmlFor="resend-email"
                  className="block text-sm font-medium text-text-secondary"
                >
                  Need a fresh link? Enter your email:
                </label>
                <input
                  id="resend-email"
                  type="email"
                  autoComplete="email"
                  required
                  value={resendEmail}
                  onChange={(e) => setResendEmail(e.target.value)}
                  disabled={resendState === "sending"}
                  placeholder="you@example.com"
                  className="w-full rounded-sm border border-border bg-void px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-primary/50 disabled:opacity-50"
                />
                <button
                  type="submit"
                  disabled={
                    resendState === "sending" || resendEmail.trim() === ""
                  }
                  className="w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim py-2 text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {resendState === "sending" ? "Sending..." : "Re-send verification link"}
                </button>
                {resendState === "sent" && resendMessage && (
                  <p
                    className="text-sm text-success"
                    role="status"
                    data-testid="resend-sent"
                  >
                    {resendMessage}
                  </p>
                )}
                {resendState === "error" && resendMessage && (
                  <p
                    className="text-sm text-alert"
                    role="alert"
                    data-testid="resend-error"
                  >
                    {resendMessage}
                  </p>
                )}
              </form>
              <p className="text-center text-sm text-text-secondary">
                Already verified?{" "}
                <Link
                  href="/login"
                  className="text-accent-primary hover:text-accent-primary-dim underline-offset-4 hover:underline"
                >
                  Sign in
                </Link>
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </main>
  );
}
