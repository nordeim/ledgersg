"use client";

import { useState } from "react";
import { Loader2, MonitorSmartphone } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { useToast } from "@/hooks/use-toast";
import { useSessions, useRevokeSession, type SessionRow } from "@/hooks/use-sessions";

/**
 * P105/C — the Settings "Sessions" card: the user-session read surface
 * (the "where am I signed in" console — the account-security seam the
 * P101 batch left open). The caller's OWN active sessions (the
 * outstanding refresh tokens, only the not-yet-blacklisted rows) with
 * the current device marked; the Sign-out button per row is the
 * stale-device console. The current session's row carries no revoke
 * affordance — the Sign out button (the logout endpoint) owns that
 * flow; the typed current_session_refused surfaces inline if a stale
 * race reaches the backend.
 */

export function SessionsCard() {
  const { toast } = useToast();
  const { data, isLoading, isError } = useSessions();
  const revokeSession = useRevokeSession();

  const sessions = data?.results ?? [];
  const [revokeTarget, setRevokeTarget] = useState<SessionRow | null>(null);
  const [revokeError, setRevokeError] = useState<string | null>(null);

  const handleRevoke = async () => {
    if (!revokeTarget) return;
    setRevokeError(null);
    try {
      await revokeSession.mutateAsync(revokeTarget.jti);
      toast({
        title: "Session signed out",
        description: "That device's refresh token is blacklisted — its session ends at its next renewal.",
      });
      setRevokeTarget(null);
    } catch (err) {
      // the typed current_session_refused (a stale race — this row was
      // actually the live cookie) surfaces inline, honestly
      setRevokeError(err instanceof Error ? err.message : "The revoke request failed.");
    }
  };

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="text-base font-medium text-text-primary">
          Sessions
        </CardTitle>
        <MonitorSmartphone className="h-4 w-4 text-text-muted" aria-hidden />
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-xs text-text-muted">
          Where this account is signed in — every active session is one
          outstanding refresh token. Signing out a session blacklists its
          token immediately (the device&rsquo;s next renewal fails); the
          current device is marked and carries no revoke button — use Sign
          out.
        </p>
        {isLoading ? (
          <p className="text-xs text-text-muted flex items-center gap-2">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden /> Loading sessions…
          </p>
        ) : isError ? (
          <p className="text-xs text-alert" role="alert">
            The session list could not be loaded.
          </p>
        ) : sessions.length === 0 ? (
          <p className="text-xs text-text-secondary" aria-label="the empty state">
            No active sessions — the account&rsquo;s refresh tokens are all
            expired or signed out.
          </p>
        ) : (
          <div className="space-y-1" aria-label="the active sessions">
            {sessions.map((row) => (
              <div
                key={row.jti}
                className="flex flex-wrap items-center gap-2 rounded-sm border border-border px-3 py-2 text-xs"
                aria-label="active session row"
              >
                {row.is_current ? (
                  <Badge variant="outline" className="rounded-sm">
                    This device
                  </Badge>
                ) : null}
                <span className="text-text-secondary">
                  signed in {new Date(row.created_at).toLocaleString()}
                </span>
                <span className="text-text-muted">
                  · expires {new Date(row.expires_at).toLocaleString()}
                </span>
                {!row.is_current && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    className="rounded-sm border-border h-7 ml-auto"
                    onClick={() => {
                      setRevokeError(null);
                      setRevokeTarget(row);
                    }}
                    aria-label="Sign out this session"
                  >
                    Sign out
                  </Button>
                )}
              </div>
            ))}
          </div>
        )}
        <Dialog open={revokeTarget !== null} onOpenChange={(open) => !open && setRevokeTarget(null)}>
          <DialogContent className="border-border bg-carbon">
            <DialogHeader>
              <DialogTitle className="font-display text-lg text-text-primary">
                Sign out this session?
              </DialogTitle>
              <DialogDescription className="text-text-secondary">
                The session&rsquo;s refresh token is blacklisted immediately —
                the device loses access at its next renewal. The audit-grade
                events it wrote stay (the trail is append-only).
              </DialogDescription>
            </DialogHeader>
            {revokeError && (
              <p className="text-xs text-alert" role="alert">
                {revokeError}
              </p>
            )}
            <DialogFooter className="gap-2">
              <Button
                type="button"
                variant="outline"
                className="rounded-sm border-border"
                onClick={() => setRevokeTarget(null)}
              >
                Cancel
              </Button>
              <Button
                type="button"
                className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                onClick={handleRevoke}
                disabled={revokeSession.isPending}
              >
                {revokeSession.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                ) : (
                  "Sign out session"
                )}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </CardContent>
    </Card>
  );
}
