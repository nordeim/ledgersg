"use client";

import { Mail, Loader2 } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  useMyInvitations,
  useAcceptInvitation,
} from "@/hooks/use-members";

/**
 * P88/T4 — the dashboard's "Pending invitations" card: the invited
 * member's accept surface. A PENDING member cannot reach org-scoped
 * routes (the P87 design constraint — the middleware's accepted-only
 * gate), so their invitation arrives HERE, on the dashboard's org-less
 * branch (and above the metrics for an already-orged user). Accepting
 * refreshes the auth provider's org list — the new org appears in the
 * switcher without a reload.
 *
 * The card renders NOTHING when there are no pending invitations (the
 * query is cheap, the silence is deliberate).
 */

export function InvitationsCard() {
  const { data, isLoading } = useMyInvitations();
  const acceptInvitation = useAcceptInvitation();

  if (isLoading) {
    return (
      <div
        role="status"
        aria-live="polite"
        className="flex items-center justify-center gap-2 py-6 text-sm text-text-secondary"
      >
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
        Loading invitations…
      </div>
    );
  }

  const invitations = data?.results ?? [];
  if (invitations.length === 0) return null;

  return (
    <Card
      data-testid="invitations-card"
      className="border-accent-primary/40 bg-carbon rounded-sm"
    >
      <CardHeader>
        <div className="flex items-center gap-2">
          <Mail className="h-5 w-5 text-accent-primary" />
          <CardTitle className="font-display text-lg text-text-primary">
            Pending invitations
          </CardTitle>
          <Badge variant="outline" className="text-text-secondary">
            {invitations.length}
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-sm text-text-secondary">
          You have been invited to the organisations below. Accepting gives you
          access immediately.
        </p>
        <ul className="divide-y divide-border border border-border rounded-sm">
          {invitations.map((invitation) => (
            <li
              key={invitation.id}
              className="flex flex-wrap items-center justify-between gap-3 px-4 py-3"
            >
              <div className="min-w-0">
                <p className="text-sm font-medium text-text-primary truncate">
                  {invitation.org.name}
                </p>
                <p className="text-xs text-text-secondary">
                  Invited as{" "}
                  <span className="text-text-primary">{invitation.role.name}</span>
                </p>
              </div>
              <Button
                className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                onClick={() => void acceptInvitation.mutateAsync(invitation.id)}
                disabled={acceptInvitation.isPending}
                aria-label={`Accept invitation to ${invitation.org.name}`}
              >
                {acceptInvitation.isPending && (
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                )}
                Accept invitation
              </Button>
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  );
}
