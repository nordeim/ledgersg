import { Suspense } from "react";
import type { Metadata } from "next";
import { Loader2 } from "lucide-react";
import { VerifyEmailClient } from "./verify-email-client";

export const metadata: Metadata = {
  title: "Confirm your email — LedgerSG",
  description: "Confirm your LedgerSG email address",
};

/**
 * The email-verification landing page (P101/A14 — the account-security
 * batch). The verification email's single-use link lands here with its
 * ?token=…: the client confirms on landing (POST
 * /api/v1/auth/verify-email/confirm/) and renders the result — verified,
 * already-used, expired, or an incomplete link.
 *
 * The client lives in verify-email-client.tsx (a client component reading
 * the token from useSearchParams); the Suspense boundary follows the
 * register-page pattern.
 */
export default function VerifyEmailPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center min-h-screen bg-void">
          <Loader2 className="h-8 w-8 animate-spin text-accent-primary" />
        </div>
      }
    >
      <VerifyEmailClient />
    </Suspense>
  );
}
