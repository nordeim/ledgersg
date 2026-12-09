"use client";

import { useState } from "react";
import { Loader2, ShieldAlert } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/providers/auth-provider";
import { useToast } from "@/hooks/use-toast";
import { useContact, useUpdateContact } from "@/hooks/use-contacts";
import {
  useConsents,
  useEraseContact,
  useGrantConsent,
  useMarketingClearance,
  useRecordDncCheck,
  useWithdrawConsent,
  type ConsentChannel,
} from "@/hooks/use-pdpa";

/**
 * P102/M-03 — the data-subject dialog (the contacts page's PDPA surface).
 *
 * The consent channel toggles (grant/withdraw — the live marketing
 * consent state per channel), the org-side do_not_contact suppression
 * switch, and the retention-floor-aware erasure (a two-step confirm:
 * the IRAS-floor disclosure precedes the redaction). can_manage_org-
 * gated (the backend gates every mutation the same way).
 */
const CHANNELS: ConsentChannel[] = ["EMAIL", "SMS", "PHONE"];

export function DataSubjectDialog({
  orgId,
  contactId,
  contactName,
  open,
  onOpenChange,
}: {
  orgId: string;
  contactId: string;
  contactName: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");
  const { toast } = useToast();
  const { data: detail } = useContact(orgId, contactId);
  const { data: consentData, isLoading } = useConsents(orgId, contactId);
  const grant = useGrantConsent(orgId, contactId);
  const withdraw = useWithdrawConsent(orgId, contactId);
  const update = useUpdateContact(orgId, contactId);
  const erase = useEraseContact(orgId, contactId);
  // P152/H-03: the DNC-check evidence — the registry channels' probe
  // (SMS stands in for the registry set: the attestation lives on the
  // contact row, shared by SMS + PHONE)
  const clearance = useMarketingClearance(orgId, contactId, "SMS");
  const recordDnc = useRecordDncCheck(orgId, contactId);
  const [dncSource, setDncSource] = useState("DNC_REGISTRY");
  const [dncTicket, setDncTicket] = useState("");
  const [confirmingErase, setConfirmingErase] = useState(false);
  const [eraseAcknowledged, setEraseAcknowledged] = useState(false);

  const rows = consentData?.results ?? [];
  const liveByChannel = new Map(
    rows.filter((r) => r.is_live).map((r) => [r.channel, r.id])
  );
  const doNotContact = detail?.do_not_contact ?? false;

  const toggleChannel = (channel: ConsentChannel) => {
    const liveId = liveByChannel.get(channel);
    if (liveId) {
      withdraw.mutate(liveId, {
        onSuccess: () =>
          toast({ title: `Marketing ${channel} consent withdrawn`, description: contactName }),
        onError: (err) =>
          toast({
            title: "Withdrawal failed",
            description: err instanceof Error ? err.message : "Please try again.",
            variant: "error",
          }),
      });
    } else {
      grant.mutate(channel, {
        onSuccess: () =>
          toast({ title: `Marketing ${channel} consent granted`, description: contactName }),
        onError: (err) =>
          toast({
            title: "Grant failed",
            description: err instanceof Error ? err.message : "Please try again.",
            variant: "error",
          }),
      });
    }
  };

  const toggleSuppression = () => {
    update.mutate(
      { do_not_contact: !doNotContact } as Parameters<typeof update.mutate>[0],
      {
        onSuccess: () =>
          toast({
            title: !doNotContact ? "Contact added to the suppression list" : "Suppression removed",
            description: contactName,
          }),
        onError: (err) =>
          toast({
            title: "Update failed",
            description: err instanceof Error ? err.message : "Please try again.",
            variant: "error",
          }),
      }
    );
  };

  const handleErase = () => {
    erase.mutate(undefined, {
      onSuccess: () => {
        toast({
          title: "Personal data redacted",
          description:
            "The IRAS 5-year floor retains the business identifiers and every financial row.",
        });
        setConfirmingErase(false);
        onOpenChange(false);
      },
      onError: (err) =>
        toast({
          title: "Erasure failed",
          description: err instanceof Error ? err.message : "Please try again.",
          variant: "error",
        }),
    });
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="border-border bg-carbon rounded-sm max-w-lg">
        <DialogHeader>
          <DialogTitle className="font-display text-xl text-text-primary">
            Data subject — {contactName}
          </DialogTitle>
          <DialogDescription>
            The PDPA consent state (marketing channels), the do-not-contact
            suppression, and the data-subject erasure request.
          </DialogDescription>
        </DialogHeader>

        {isLoading ? (
          <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-8 text-sm text-text-secondary">
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
            Loading consent state…
          </div>
        ) : (
          <div className="space-y-4">
            {/* The consent channels */}
            <fieldset className="space-y-2" disabled={!canManage}>
              <legend className="text-xs uppercase tracking-wide text-text-muted">
                Marketing consent
              </legend>
              {CHANNELS.map((channel) => {
                const live = liveByChannel.has(channel);
                const blocked = doNotContact && live;
                return (
                  <label
                    key={channel}
                    htmlFor={`consent-${channel}`}
                    className="flex items-center gap-3 text-sm text-text-primary cursor-pointer"
                  >
                    <input
                      id={`consent-${channel}`}
                      type="checkbox"
                      checked={live}
                      onChange={() => toggleChannel(channel)}
                      disabled={!canManage || grant.isPending || withdraw.isPending}
                      className="h-4 w-4 rounded-sm"
                      aria-describedby={`consent-${channel}-state`}
                    />
                    {channel === "EMAIL" ? "Email " : channel === "SMS" ? "SMS " : "Phone "}
                    <span id={`consent-${channel}-state`} className="text-xs text-text-muted">
                      {blocked
                        ? "consent held, but suppressed"
                        : live
                          ? "consent live"
                          : "no live consent"}
                    </span>
                    {blocked && (
                      <Badge variant="outline" className="rounded-sm text-xs text-alert">
                        suppressed
                      </Badge>
                    )}
                  </label>
                );
              })}
            </fieldset>

            {/* P152/H-03: the DNC-check evidence panel — the operator's
                statutory registry check made a system control. The
                registry channels (SMS + Phone) require the attestation
                freshly (30 days) before the marketing clearance clears. */}
            <div
              data-testid="dnc-attestation-panel"
              className="rounded-sm border border-border bg-surface/40 p-3 space-y-2"
            >
              <p className="text-xs uppercase tracking-wide text-text-muted">
                DNC Registry check (SMS + Phone)
              </p>
              {clearance.data?.dnc_attestation ? (
                <div className="flex items-center gap-2 flex-wrap text-sm text-text-primary">
                  {clearance.data.reasons.includes("dnc_check_stale") ? (
                    <Badge variant="outline" className="rounded-sm text-xs text-alert">
                      stale
                    </Badge>
                  ) : (
                    <Badge variant="outline" className="rounded-sm text-xs text-success">
                      fresh
                    </Badge>
                  )}
                  <span className="font-mono text-xs">
                    {clearance.data.dnc_attestation.source}
                  </span>
                  <span className="font-mono text-xs">
                    {clearance.data.dnc_attestation.ticket}
                  </span>
                  <span className="text-xs text-text-muted">
                    {clearance.data.dnc_attestation.age_days === 1
                      ? "1 day old"
                      : `${clearance.data.dnc_attestation.age_days} days old`}
                    {clearance.data.reasons.includes("dnc_check_stale")
                      ? " — re-check the registry"
                      : ""}
                  </span>
                </div>
              ) : (
                <p className="text-sm text-text-muted">
                  No DNC check recorded — the registry channels&apos; marketing
                  clearance is refused until the statutory check is recorded.
                </p>
              )}
              {canManage && (
                <div className="flex flex-wrap items-end gap-2">
                  <label className="text-xs text-text-muted" htmlFor="dnc-source">
                    Source
                  </label>
                  <input
                    id="dnc-source"
                    className="h-8 w-40 rounded-sm border border-border bg-transparent px-2 text-sm"
                    value={dncSource}
                    onChange={(e) => setDncSource(e.target.value)}
                    aria-label="Source"
                  />
                  <label className="text-xs text-text-muted" htmlFor="dnc-ticket">
                    Ticket
                  </label>
                  <input
                    id="dnc-ticket"
                    className="h-8 w-48 rounded-sm border border-border bg-transparent px-2 text-sm"
                    value={dncTicket}
                    onChange={(e) => setDncTicket(e.target.value)}
                    placeholder="the registry ticket/reference"
                    aria-label="Ticket"
                  />
                  <Button
                    size="sm"
                    variant="outline"
                    disabled={!dncTicket.trim() || recordDnc.isPending}
                    onClick={() =>
                      recordDnc.mutate(
                        { source: dncSource, ticket: dncTicket.trim() },
                        {
                          onSuccess: () => {
                            toast({
                              title: "DNC check recorded",
                              description: contactName,
                            });
                            setDncTicket("");
                          },
                        }
                      )
                    }
                  >
                    Record DNC check
                  </Button>
                </div>
              )}
            </div>

            {/* The suppression switch */}
            <label
              htmlFor="do-not-contact"
              className="flex items-center gap-3 text-sm text-text-primary cursor-pointer"
            >
              <input
                id="do-not-contact"
                type="checkbox"
                checked={doNotContact}
                onChange={toggleSuppression}
                disabled={!canManage || update.isPending}
                className="h-4 w-4 rounded-sm"
                aria-describedby="dnc-hint"
              />
              Do not contact (the org-side DNC suppression)
              <span id="dnc-hint" className="text-xs text-text-muted">
                blocks every marketing channel regardless of consent
              </span>
            </label>

            {/* The erasure */}
            <div className="rounded-sm border border-border p-3 space-y-2">
              <div className="flex items-center gap-2 text-sm text-text-primary">
                <ShieldAlert className="h-4 w-4 text-alert" aria-hidden />
                Data-subject erasure request
              </div>
              {confirmingErase ? (
                <div className="space-y-2">
                  <p className="text-xs text-text-secondary">
                    Redact the personal data (email, phone, address, notes) and
                    anonymise the name? The IRAS 5-year floor retains the UEN,
                    GST registration and Peppol IDs, and every document,
                    payment and journal row this contact anchors.
                  </p>
                  <label htmlFor="erase-ack" className="flex items-start gap-3 text-xs text-text-primary cursor-pointer">
                    <input
                      id="erase-ack"
                      type="checkbox"
                      checked={eraseAcknowledged}
                      onChange={(e) => setEraseAcknowledged(e.target.checked)}
                      className="h-4 w-4 rounded-sm mt-0.5"
                    />
                    I understand the redaction is permanent and the financial
                    records are retained for the statutory 5-year period.
                  </label>
                  <div className="flex gap-2 justify-end">
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="rounded-sm border-border"
                      onClick={() => setConfirmingErase(false)}
                      disabled={erase.isPending}
                    >
                      Cancel
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      className="rounded-sm bg-alert text-void hover:bg-alert/90"
                      onClick={handleErase}
                      disabled={!eraseAcknowledged || erase.isPending}
                      aria-label={`Erase personal data for ${contactName}`}
                    >
                      {erase.isPending ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden />
                      ) : (
                        "Erase personal data"
                      )}
                    </Button>
                  </div>
                </div>
              ) : (
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  className="rounded-sm border-border text-alert hover:text-alert"
                  onClick={() => setConfirmingErase(true)}
                  disabled={!canManage}
                  aria-label={`Erase personal data for ${contactName}`}
                >
                  Erase personal data…
                </Button>
              )}
            </div>
          </div>
        )}

        <DialogFooter>
          <Button
            type="button"
            variant="outline"
            className="rounded-sm border-border"
            onClick={() => onOpenChange(false)}
          >
            Close
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
