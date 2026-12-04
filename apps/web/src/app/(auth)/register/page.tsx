import { Suspense } from "react";
import type { Metadata } from "next";
import { Loader2 } from "lucide-react";
import { RegisterForm } from "./register-form";

export const metadata: Metadata = {
  title: "Create account — LedgerSG",
  description: "Create your LedgerSG account",
};

/**
 * The registration page (P10/H-2 — the login page's dead "Create account"
 * link closed). The form lives in register-form.tsx (a client component
 * reading useSearchParams — the P89 invite-link's ?email=…&token=…
 * prefill + claim), and the P10/L-7 Suspense boundary makes the
 * useSearchParams requirement structural (the banking-page pattern: any
 * prerender refactor keeps its gate instead of breaking the build).
 */
export default function RegisterPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center min-h-screen bg-void">
          <Loader2 className="h-8 w-8 animate-spin text-accent-primary" />
        </div>
      }
    >
      <RegisterForm />
    </Suspense>
  );
}
