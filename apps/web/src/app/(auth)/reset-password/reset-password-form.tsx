"use client";

import * as React from "react";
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
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircle, CheckCircle2, Lock } from "lucide-react";
import { cn } from "@/lib/utils";
import { api, ApiError, endpoints } from "@/lib/api-client";

/**
 * P101/A14 — the password-reset confirm form. The token from the emailed
 * link (the single-use capability, 30-minute TTL) is read from the query
 * string; the user only chooses the new password. The backend's password
 * floor is 12 characters (the same floor as registration).
 */
export function ResetPasswordForm() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token") ?? "";
  const [newPassword, setNewPassword] = React.useState("");
  const [confirmPassword, setConfirmPassword] = React.useState("");
  const [error, setError] = React.useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const [done, setDone] = React.useState(false);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);

    if (newPassword !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }
    if (!token) {
      setError("This reset link is incomplete — request a fresh link.");
      return;
    }

    setIsSubmitting(true);
    try {
      await api.post<{ message: string; email: string }>(
        endpoints.auth.passwordResetConfirm,
        { token, new_password: newPassword }
      );
      setDone(true);
    } catch (err) {
      if (err instanceof ApiError) {
        // the typed token errors (expired / used / superseded / policy)
        // surface with the backend's own message — it names the next step
        setError(
          err.message || "Could not reset the password. Please try again."
        );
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
            Set your new password
          </CardDescription>
        </CardHeader>
        <CardContent>
          {done ? (
            <div className="space-y-4" role="status">
              <Alert className="rounded-sm border-success bg-success/10">
                <CheckCircle2 className="h-4 w-4" />
                <AlertDescription>
                  Your password has been reset. Every other session on the
                  account was signed out — sign in with your new password to
                  continue.
                </AlertDescription>
              </Alert>
              <Link
                href="/login"
                className="block w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim text-center py-2 text-sm font-medium"
              >
                Sign in
              </Link>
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
                  htmlFor="newPassword"
                >
                  New password
                </label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                  <Input
                    id="newPassword"
                    type="password"
                    name="newPassword"
                    required
                    minLength={12}
                    autoComplete="new-password"
                    className={cn(
                      "pl-10 rounded-sm border-border bg-surface",
                      "focus-visible:ring-accent-primary/50"
                    )}
                    placeholder="At least 12 characters"
                    disabled={isSubmitting}
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <label
                  className="text-sm font-medium text-text-secondary"
                  htmlFor="confirmPassword"
                >
                  Confirm new password
                </label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                  <Input
                    id="confirmPassword"
                    type="password"
                    name="confirmPassword"
                    required
                    minLength={12}
                    autoComplete="new-password"
                    className={cn(
                      "pl-10 rounded-sm border-border bg-surface",
                      "focus-visible:ring-accent-primary/50"
                    )}
                    placeholder="Re-enter the new password"
                    disabled={isSubmitting}
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                  />
                </div>
              </div>

              <Button
                type="submit"
                className="w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                disabled={isSubmitting || !token}
                aria-busy={isSubmitting}
              >
                {isSubmitting ? (
                  <span className="flex items-center gap-2">
                    <span className="w-4 h-4 border-2 border-void/30 border-t-void rounded-full animate-spin" />
                    Resetting...
                  </span>
                ) : (
                  "Reset password"
                )}
              </Button>

              <p className="text-center text-sm text-text-secondary">
                Didn&apos;t request this?{" "}
                <Link
                  href="/login"
                  className="text-accent-primary hover:text-accent-primary-dim underline-offset-4 hover:underline"
                >
                  Back to sign in
                </Link>
              </p>
            </form>
          )}
        </CardContent>
      </Card>
    </main>
  );
}
