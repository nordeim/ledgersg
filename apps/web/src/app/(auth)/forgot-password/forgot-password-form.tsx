"use client";

import * as React from "react";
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
import { AlertCircle, CheckCircle2, Mail } from "lucide-react";
import { cn } from "@/lib/utils";
import { api, ApiError, endpoints } from "@/lib/api-client";

/**
 * P101/A14 — the password-reset request form. The backend's always-calm
 * contract (the same 200 for a registered and an unregistered email —
 * no user enumeration) means the success copy is IDENTICAL either way:
 * "if that email is registered, a reset link has been sent".
 */
export function ForgotPasswordForm() {
  const [email, setEmail] = React.useState("");
  const [error, setError] = React.useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const [sent, setSent] = React.useState(false);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      // the always-calm request — the response carries nothing about
      // whether the email is registered (the no-enumeration contract)
      await api.post<{ message: string }>(endpoints.auth.passwordReset, {
        email,
      });
      setSent(true);
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 429) {
          setError(
            "Too many reset requests. Please wait and try again later."
          );
        } else {
          setError(
            err.message || "Could not request the reset. Please try again."
          );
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
            Reset your password
          </CardDescription>
        </CardHeader>
        <CardContent>
          {sent ? (
            <div className="space-y-4" role="status">
              <Alert className="rounded-sm border-success bg-success/10">
                <CheckCircle2 className="h-4 w-4" />
                <AlertDescription>
                  If that email is registered, a password reset link has been
                  sent. The link expires in 30 minutes and can be used once.
                </AlertDescription>
              </Alert>
              <p className="text-center text-sm text-text-secondary">
                Remembered it?{" "}
                <Link
                  href="/login"
                  className="text-accent-primary hover:text-accent-primary-dim underline-offset-4 hover:underline"
                >
                  Sign in
                </Link>
              </p>
            </div>
          ) : (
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
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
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
                    Sending...
                  </span>
                ) : (
                  "Send reset link"
                )}
              </Button>

              <p className="text-center text-sm text-text-secondary">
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
