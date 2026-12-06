"use client";

import * as React from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircle, CheckCircle2, Loader2 } from "lucide-react";
import { api, ApiError, endpoints } from "@/lib/api-client";

type Phase = "confirming" | "verified" | "failed";

/**
 * P101/A14 — the email-verification landing flow: the emailed link's
 * single-use token is confirmed on landing (the link IS the user's
 * action). A typed failure (expired / used / superseded) renders the
 * backend's message; an incomplete link says so plainly.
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
              <p className="text-center text-sm text-text-secondary">
                Need a fresh link?{" "}
                <Link
                  href="/login"
                  className="text-accent-primary hover:text-accent-primary-dim underline-offset-4 hover:underline"
                >
                  Sign in
                </Link>{" "}
                and request one from your profile.
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </main>
  );
}
