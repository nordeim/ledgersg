import { Suspense } from "react";
import type { Metadata } from "next";
import { Loader2 } from "lucide-react";
import { ForgotPasswordForm } from "./forgot-password-form";

export const metadata: Metadata = {
  title: "Reset your password — LedgerSG",
  description: "Request a LedgerSG password reset link",
};

/**
 * The password-reset REQUEST page (P101/A14 — the account-security batch).
 * The login page's "Forgot password?" link (removed truthfully by P10/H-2
 * when no reset flow existed) routes here: the email form posts to the
 * always-calm /api/v1/auth/password-reset/ endpoint (identical 200 for
 * registered and unregistered emails — no user enumeration) and the page
 * shows the same calm copy either way.
 *
 * The form lives in forgot-password-form.tsx (a client component); the
 * Suspense boundary follows the register-page pattern.
 */
export default function ForgotPasswordPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center min-h-screen bg-void">
          <Loader2 className="h-8 w-8 animate-spin text-accent-primary" />
        </div>
      }
    >
      <ForgotPasswordForm />
    </Suspense>
  );
}
