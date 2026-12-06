import { Suspense } from "react";
import type { Metadata } from "next";
import { Loader2 } from "lucide-react";
import { ResetPasswordForm } from "./reset-password-form";

export const metadata: Metadata = {
  title: "Set a new password — LedgerSG",
  description: "Set your new LedgerSG password",
};

/**
 * The password-reset CONFIRM page (P101/A14 — the account-security batch).
 * The emailed link lands here with its single-use ?token=…: the new-password
 * form posts to /api/v1/auth/password-reset/confirm/ — a successful confirm
 * changes the password, signs out every other session (the H-05 revocation)
 * and routes to the login page to sign in with the new password.
 *
 * The form lives in reset-password-form.tsx (a client component reading the
 * token from useSearchParams — the emailed link is the capability); the
 * Suspense boundary follows the register-page pattern.
 */
export default function ResetPasswordPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center min-h-screen bg-void">
          <Loader2 className="h-8 w-8 animate-spin text-accent-primary" />
        </div>
      }
    >
      <ResetPasswordForm />
    </Suspense>
  );
}
