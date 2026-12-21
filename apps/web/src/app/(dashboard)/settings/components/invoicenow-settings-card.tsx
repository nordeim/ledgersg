"use client";

import { useState } from "react";
import { Loader2, Send } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/providers/auth-provider";
import {
  usePeppolSettings,
  useUpdatePeppolSettings,
  type PeppolSettings,
} from "@/hooks/use-peppol";

/**
 * P10/M-10: the InvoiceNow / Peppol settings card — the GET/PATCH
 * endpoint's first consumer. "Send via InvoiceNow" 400s with "Configure
 * an access point (Peppol settings)…" — that named surface now exists.
 * PATCH is manager-gated server-side; non-managers see a read-only view.
 */

export function InvoiceNowSettingsCard({ orgId }: { orgId: string }) {
  const { data: settings, isLoading } = usePeppolSettings(orgId);

  if (isLoading) {
    return (
      <Card className="border-border bg-carbon rounded-sm">
        <CardContent className="py-10">
          <div
            role="status"
            aria-live="polite"
            data-testid="invoicenow-card-loading"
            className="flex items-center justify-center gap-2 text-sm text-text-secondary"
          >
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
            Loading InvoiceNow settings…
          </div>
        </CardContent>
      </Card>
    );
  }

  if (!settings) {
    return (
      <Card className="border-border bg-carbon rounded-sm">
        <CardContent className="py-6 text-sm text-text-secondary">
          InvoiceNow settings could not be loaded. Please refresh the page.
        </CardContent>
      </Card>
    );
  }

  // The inner form mounts once per payload (keyed) — its useState
  // initialiser prefills from GET, no effect-state round trip.
  return (
    <InvoiceNowForm
      key={`${settings.participant_id}|${settings.retry_attempts}|${settings.status}`}
      orgId={orgId}
      settings={settings}
    />
  );
}

function InvoiceNowForm({
  orgId,
  settings,
}: {
  orgId: string;
  settings: PeppolSettings;
}) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");
  const update = useUpdatePeppolSettings(orgId);

  const [form, setForm] = useState({
    enabled: settings.enabled,
    participant_id: settings.participant_id ?? "",
    access_point_provider: settings.access_point_provider ?? "",
    // P274: the AP onboarding pair that reads back (the key/client are
    // write-only — the form's empty string means "unchanged")
    access_point_url: settings.access_point_url ?? "",
    access_point_legal_entity_id: settings.access_point_legal_entity_id ?? "",
    access_point_api_key: "",
    access_point_client_id: "",
    auto_transmit: settings.auto_transmit,
    retry_attempts: String(settings.retry_attempts),
  });

  const retryValue = Number.parseInt(form.retry_attempts, 10);
  const retryInvalid =
    Number.isNaN(retryValue) || retryValue < 0 || retryValue > 10;
  // P274: the client-side mirrors of the backend's own typed
  // refusals (ap_url_must_be_https / ap_legal_entity_id_not_numeric)
  const urlInvalid =
    form.access_point_url !== "" && !form.access_point_url.startsWith("https://");
  const entityIdInvalid =
    form.access_point_legal_entity_id !== "" &&
    !/^\d+$/.test(form.access_point_legal_entity_id.trim());

  const handleSave = () => {
    if (retryInvalid || urlInvalid || entityIdInvalid) return;
    // P274: the AP onboarding pair that reads back always rides the
    // PATCH; the WRITE-ONLY pair (api key / client id) rides only
    // when the operator typed one — an empty box never clears the
    // stored secret (the backend has no read-back to prefill).
    update.mutate({
      enabled: form.enabled,
      participant_id: form.participant_id,
      access_point_provider: form.access_point_provider,
      auto_transmit: form.auto_transmit,
      retry_attempts: retryValue,
      access_point_url: form.access_point_url,
      access_point_legal_entity_id: form.access_point_legal_entity_id,
      ...(form.access_point_api_key !== ""
        ? { access_point_api_key: form.access_point_api_key }
        : {}),
      ...(form.access_point_client_id !== ""
        ? { access_point_client_id: form.access_point_client_id }
        : {}),
    });
  };

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader>
        <div className="flex items-center gap-2">
          <Send className="h-5 w-5 text-accent-primary" aria-hidden />
          <CardTitle className="font-display text-lg text-text-primary">
            InvoiceNow / Peppol
          </CardTitle>
          {settings.is_configured ? (
            <Badge className="bg-success text-void rounded-sm">Configured</Badge>
          ) : (
            <Badge variant="outline" className="rounded-sm text-text-muted">
              Not configured
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="text-sm text-text-secondary">
          InvoiceNow sends invoices over the Peppol network. Enable it,
          set your participant ID, and configure the access point the
          transmissions run through.
        </p>

        <div className="space-y-3">
          <label
            htmlFor="peppol-enabled"
            className="flex items-center gap-3 text-sm text-text-primary cursor-pointer"
          >
            <input
              id="peppol-enabled"
              type="checkbox"
              checked={form.enabled}
              onChange={(e) =>
                setForm((f) => ({ ...f, enabled: e.target.checked }))
              }
              disabled={!canManage || update.isPending}
              className="h-4 w-4 rounded-sm"
            />
            Enable InvoiceNow
          </label>

          <div className="grid gap-4 md:grid-cols-2">
            <Input
              label="Peppol participant ID"
              placeholder="0209-201912345A-1234"
              value={form.participant_id}
              onChange={(e) =>
                setForm((f) => ({ ...f, participant_id: e.target.value }))
              }
              disabled={!canManage || update.isPending}
            />
            <Input
              label="Access point provider"
              placeholder="Storecove"
              value={form.access_point_provider}
              onChange={(e) =>
                setForm((f) => ({ ...f, access_point_provider: e.target.value }))
              }
              disabled={!canManage || update.isPending}
            />
            <Input
              label="Retry attempts"
              type="number"
              min={0}
              max={10}
              value={form.retry_attempts}
              onChange={(e) =>
                setForm((f) => ({ ...f, retry_attempts: e.target.value }))
              }
              disabled={!canManage || update.isPending}
            />
            {/* P274 (R1-MED-01's AP arm): the four AP onboarding inputs —
                the P263 typed secure-onboarding path was unreachable
                from the only UI surface (the backend serializer has
                carried the fields since P263). */}
            <Input
              label="Access point URL (HTTPS only)"
              placeholder="https://api.storecove.com"
              type="url"
              value={form.access_point_url}
              onChange={(e) =>
                setForm((f) => ({ ...f, access_point_url: e.target.value }))
              }
              disabled={!canManage || update.isPending}
              aria-invalid={urlInvalid || undefined}
            />
            {urlInvalid ? (
              <p className="text-xs text-alert md:col-span-2" role="alert">
                The access point URL must be HTTPS — it carries the API key
                (a plaintext endpoint is never acceptable).
              </p>
            ) : null}
            <Input
              label="Access point API key (write-only)"
              placeholder={settings.is_configured ? "•••• stored — type to replace" : "the AP-issued secret"}
              type="password"
              value={form.access_point_api_key}
              onChange={(e) =>
                setForm((f) => ({ ...f, access_point_api_key: e.target.value }))
              }
              disabled={!canManage || update.isPending}
            />
            <Input
              label="Access point client ID (write-only)"
              placeholder={settings.is_configured ? "•••• stored — type to replace" : "the AP-issued client id"}
              type="password"
              value={form.access_point_client_id}
              onChange={(e) =>
                setForm((f) => ({ ...f, access_point_client_id: e.target.value }))
              }
              disabled={!canManage || update.isPending}
            />
            <Input
              label="Access point legal entity ID (numeric)"
              placeholder="123456"
              inputMode="numeric"
              value={form.access_point_legal_entity_id}
              onChange={(e) =>
                setForm((f) => ({
                  ...f,
                  access_point_legal_entity_id: e.target.value,
                }))
              }
              disabled={!canManage || update.isPending}
              aria-invalid={entityIdInvalid || undefined}
            />
            {entityIdInvalid ? (
              <p className="text-xs text-alert md:col-span-2" role="alert">
                The access point legal entity ID must be numeric (the
                Storecove legalEntityId contract).
              </p>
            ) : null}
          </div>

          <label
            htmlFor="peppol-auto-transmit"
            className="flex items-center gap-3 text-sm text-text-primary cursor-pointer"
          >
            <input
              id="peppol-auto-transmit"
              type="checkbox"
              checked={form.auto_transmit}
              onChange={(e) =>
                setForm((f) => ({ ...f, auto_transmit: e.target.checked }))
              }
              disabled={!canManage || update.isPending}
              className="h-4 w-4 rounded-sm"
            />
            Auto-transmit approved invoices
          </label>
        </div>

        {retryInvalid && (
          <p className="text-sm text-alert" role="alert">
            Retry attempts must be a whole number between 0 and 10.
          </p>
        )}

        {canManage && (
          <Button
            type="button"
            onClick={handleSave}
            disabled={
              update.isPending ||
              retryInvalid ||
              // P285/A4 (report 4 F-L01): the invalid AP pair disables
              // Save too — `handleSave` already guards the click, but a
              // disabled control is the visible affordance the operator
              // reads (the input's own red hint names the reason).
              urlInvalid ||
              entityIdInvalid
            }
            className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
          >
            {update.isPending && (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            )}
            Save InvoiceNow settings
          </Button>
        )}
      </CardContent>
    </Card>
  );
}
