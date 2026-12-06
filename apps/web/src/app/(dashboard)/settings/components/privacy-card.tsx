"use client";

import { useState } from "react";
import { Download, Loader2, ShieldCheck } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/providers/auth-provider";
import { useToast } from "@/hooks/use-toast";
import { useSubjectAccess, type SubjectAccessReport } from "@/hooks/use-pdpa";

/**
 * P102/M-03 — the "Data & privacy" card (the Settings surface).
 *
 * The subject-access export: the member enters an individual's email and
 * downloads the data the organisation holds about them — the PII
 * profile, the consent history, the document and payment headers
 * (machine-readable JSON, the portability copy). can_export_data-gated;
 * the request is a POST (the identifier never lands in a URL); a
 * stranger's email is always-calm 200 with an empty subject set.
 *
 * P103/M-07b — the integrity block: the export result shows the
 * SHA-256 digest (the tamper-evidence anchor the backend also lands in
 * the append-only DATA_EXPORT audit row — a later dispute re-derives
 * it from the payload).
 */
export function PrivacyCard({ orgId }: { orgId: string | null }) {
  const { hasPermission } = useAuth();
  const canExport = hasPermission("can_export_data");
  const { toast } = useToast();
  const subjectAccess = useSubjectAccess(orgId ?? "");
  const [email, setEmail] = useState("");
  const [report, setReport] = useState<SubjectAccessReport | null>(null);
  const [emailError, setEmailError] = useState<string | null>(null);

  const handleExport = async () => {
    if (!email) {
      // the inline note (not the toast alone): the a11y alert role —
      // screen readers hear the validation without a transient toast.
      setEmailError("The export needs the individual's email address.");
      return;
    }
    setEmailError(null);
    try {
      const data = await subjectAccess.mutateAsync(email.trim());
      setReport(data);
      toast({
        title: data.count > 0 ? `Export ready — ${data.count} subject(s)` : "Export ready — no subjects",
        description:
          data.count > 0
            ? "The JSON below is the individual's data copy (the portability export)."
            : "No contact matches the address — the calm response, no enumeration.",
      });
    } catch (err) {
      toast({
        title: "Export failed",
        description: err instanceof Error ? err.message : "Please try again.",
        variant: "error",
      });
    }
  };

  const downloadJson = () => {
    if (!report) return;
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `ledgersg-subject-access-${report.email.replace(/[^a-zA-Z0-9._-]/g, "_")}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="text-base font-medium text-text-primary">
          Data &amp; privacy
        </CardTitle>
        <ShieldCheck className="h-4 w-4 text-text-muted" aria-hidden />
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-xs text-text-muted">
          PDPA subject access — export the personal data held about an
          individual (the consent history rides along). The IRAS 5-year floor
          governs the financial records; the retention matrix lives in
          docs/PDPA_RETENTION_MATRIX.md.
        </p>
        {!canExport ? (
          <p className="text-xs text-text-secondary">
            Your role does not carry the data-export permission.
          </p>
        ) : (
          <div className="space-y-2">
            <div className="flex gap-2 items-end">
              <Input
                label="Individual's email"
                type="email"
                value={email}
                onChange={(e) => {
                  setEmail(e.target.value);
                  setEmailError(null);
                }}
                placeholder="the.person@example.com"
                className="rounded-sm max-w-sm"
                disabled={subjectAccess.isPending}
              />
              <Button
                type="button"
                className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                onClick={handleExport}
                disabled={subjectAccess.isPending}
              >
                {subjectAccess.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                ) : (
                  "Export"
                )}
              </Button>
            </div>
            {emailError && (
              <p className="text-xs text-alert" role="alert">
                {emailError}
              </p>
            )}
            {report && (
              <div className="space-y-2 rounded-sm border border-border p-3">
                <div className="flex items-center gap-2 text-sm text-text-primary">
                  <Badge variant="outline" className="rounded-sm text-xs">
                    {report.count} subject{report.count === 1 ? "" : "s"}
                  </Badge>
                  <span className="text-xs text-text-muted">
                    generated {new Date(report.generated_at).toLocaleString()}
                  </span>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    className="rounded-sm border-border h-7 ml-auto"
                    onClick={downloadJson}
                    aria-label="Download the subject-access JSON"
                  >
                    <Download className="h-3.5 w-3.5" aria-hidden />
                    JSON
                  </Button>
                </div>
                {report.integrity && (
                  <p
                    className="text-xs text-text-muted break-all"
                    aria-label="The export's integrity digest"
                  >
                    Integrity: SHA-256 {report.integrity.digest}
                  </p>
                )}
                <pre
                  className="text-xs text-text-secondary max-h-40 overflow-auto"
                  aria-label="The subject-access report preview"
                >
                  {JSON.stringify(report, null, 2).slice(0, 1200)}
                  {JSON.stringify(report, null, 2).length > 1200 ? "\n…" : ""}
                </pre>
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
