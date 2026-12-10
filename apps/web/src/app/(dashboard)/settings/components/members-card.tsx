"use client";

import { useState } from "react";
import { Loader2, Users, UserPlus } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { useAuth } from "@/providers/auth-provider";
// P137/H-02 (the second leg): the role-grant step-up surface — the
// typed 403 refusal renders the prompt; the verified retry re-fires
// the same role change.
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";
import { ApiError } from "@/lib/api-client";
import {
  useMembers,
  useRoles,
  useInviteMember,
  useChangeMemberRole,
  useRevokeMember,
  useUnlockMember,
  useWithdrawInvitation,
  type EmailInvitationRow,
  type MembershipRow,
} from "@/hooks/use-members";

/**
 * P88/T3 — the Settings "Members" card: the P87 membership-management
 * endpoints' first frontend consumer. Every member sees the roster
 * (accepted + pending); the invite / role-change / revoke controls are
 * gated on can_manage_users (the Role model's own flag, consumed by the
 * backend's CanManageUsers class — the same gate server-side).
 *
 * P89 — the email-token invitations: the roster table also carries the
 * org's outstanding EMAIL invitations (the envelope's
 * pending_invitations — rows with the Emailed state and the 7-day
 * expiry) with the can_manage_users-gated Withdraw affordance. The
 * typed user_not_found inline error is retired by the backend dispatch
 * (an unregistered email now SUCCEEDS — the invitation is sent).
 */

const selectClasses =
  "h-10 w-full rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary/50 focus:border-accent-primary disabled:cursor-not-allowed disabled:opacity-50";

export function MembersCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_users");

  const { data, isLoading, isError } = useMembers(orgId);
  const { data: rolesData } = useRoles(orgId);
  const inviteMember = useInviteMember(orgId);
  const changeRole = useChangeMemberRole(orgId);
  const revokeMember = useRevokeMember(orgId);
  const unlockMember = useUnlockMember(orgId);
  const withdrawInvitation = useWithdrawInvitation(orgId);

  const members = data?.results ?? [];
  const emailInvitations = data?.pending_invitations ?? [];
  const roles = rolesData?.results ?? [];

  // the invite form (email + role), the role-change dialog's target +
  // picked role, the revoke dialog's target, and the inline form error
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRoleId, setInviteRoleId] = useState("");
  const [inviteError, setInviteError] = useState<string | null>(null);
  const [roleTarget, setRoleTarget] = useState<MembershipRow | null>(null);
  const [rolePick, setRolePick] = useState("");
  const [revokeTarget, setRevokeTarget] = useState<MembershipRow | null>(null);
  const [withdrawTarget, setWithdrawTarget] = useState<EmailInvitationRow | null>(null);
  // P104/A — the unlock dialog's target (the lockout is the
  // credential-stuffing defense; the confirm copy says so honestly)
  const [unlockTarget, setUnlockTarget] = useState<MembershipRow | null>(null);

  const handleInvite = async () => {
    setInviteError(null);
    if (!inviteEmail.trim() || !inviteRoleId) return;
    try {
      await inviteMember.mutateAsync({
        email: inviteEmail.trim(),
        role_id: inviteRoleId,
      });
      setInviteEmail("");
      setInviteRoleId("");
    } catch (error) {
      // the typed backend errors surface inline (already_member /
      // invitation_already_sent / role_not_in_org — user_not_found is
      // retired by the P89 dispatch: an unregistered email SUCCEEDS now)
      setInviteError(
        error instanceof Error ? error.message : "Could not send the invitation."
      );
    }
  };

  // P137/H-02 (the second leg): the role-grant step-up state — the
  // audit's "role grants" seam (any membership role change by an
  // MFA-enabled actor); the typed 403 refusal renders the prompt
  // inside the dialog, the verified retry re-fires the same change.
  const [roleStepUp, setRoleStepUp] = useState(false);
  // P177 (the five-surface batch): the enrolment-flavour refusal's
  // persistent surface — the login-page P157 copy class (the panel
  // renders inside the dialog, the state retained like the prompt).
  const [roleEnrolmentRequired, setRoleEnrolmentRequired] = useState(false);
  // P139/H-02: the refusal's own factor disclosure (details.factor)
  const [roleStepUpFactor, setRoleStepUpFactor] = useState<"totp" | "webauthn">(
    "totp"
  );

  const handleRoleSave = async () => {
    if (!roleTarget || !rolePick) return;
    setRoleStepUp(false);
    setRoleEnrolmentRequired(false);
    let stepUpRefusal = false;
    try {
      await changeRole.mutateAsync({
        membershipId: roleTarget.id,
        roleId: rolePick,
      });
    } catch (error) {
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        stepUpRefusal = true;
        setRoleStepUp(true);
        setRoleStepUpFactor(
          error.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
        return;
      }
      // P177 (the five-surface batch): the enrolment flavour — the
      // panel renders inside the dialog (the state retained, the
      // refusal IS the disclosure); no code prompt for a member with
      // no factor.
      if (error instanceof ApiError && error.code === "mfa_enrolment_required") {
        stepUpRefusal = true;
        setRoleEnrolmentRequired(true);
        return;
      }
      // a non-step-up failure closes the dialog as before
    } finally {
      if (!stepUpRefusal) {
        setRoleTarget(null);
        setRolePick("");
      }
    }
  };

  // P137 (the second leg): the verified retry — the window is open,
  // the same role change re-fires unchanged. P175: the retry re-arms
  // the typed-403 branch (the P174 banking-forms' doctrine) — a
  // SECOND refusal re-opens the prompt with the dialog state
  // retained, never the generic toast's silent dead end (and never
  // the unhandled rejection the bare try/finally produced); every
  // other error keeps the hook's toast surface and the teardown.
  const handleRoleStepUpVerified = async () => {
    if (!roleTarget || !rolePick) return;
    setRoleStepUp(false);
    let stepUpRefusal = false;
    try {
      await changeRole.mutateAsync({
        membershipId: roleTarget.id,
        roleId: rolePick,
      });
    } catch (error) {
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        stepUpRefusal = true;
        setRoleStepUp(true);
        setRoleStepUpFactor(
          error.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
        return;
      }
    } finally {
      if (!stepUpRefusal) {
        setRoleTarget(null);
        setRolePick("");
      }
    }
  };

  const handleRevoke = async () => {
    if (!revokeTarget) return;
    try {
      await revokeMember.mutateAsync(revokeTarget.id);
    } finally {
      setRevokeTarget(null);
    }
  };

  // P104/A — the unlock flow: the ACCOUNT_UNLOCKED equivalent on the
  // web (the backend emits the audit row; the roster re-fetches the
  // lock state through the query invalidation)
  const handleUnlock = async () => {
    if (!unlockTarget) return;
    try {
      await unlockMember.mutateAsync(unlockTarget.id);
    } finally {
      setUnlockTarget(null);
    }
  };

  const handleWithdraw = async () => {
    if (!withdrawTarget) return;
    try {
      await withdrawInvitation.mutateAsync(withdrawTarget.id);
    } finally {
      setWithdrawTarget(null);
    }
  };

  const openRoleDialog = (row: MembershipRow) => {
    setRoleTarget(row);
    setRolePick(row.role.id);
  };

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader>
        <div className="flex items-center gap-2">
          <Users className="h-5 w-5 text-accent-primary" />
          <CardTitle className="font-display text-lg text-text-primary">
            Members
          </CardTitle>
          {members.length > 0 && (
            <Badge variant="outline" className="text-text-secondary">
              {data?.count ?? members.length}
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-6">
        {isLoading ? (
          <div
            role="status"
            aria-live="polite"
            className="flex items-center justify-center gap-2 py-10 text-sm text-text-secondary"
          >
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
            Loading members…
          </div>
        ) : isError ? (
          <p className="py-6 text-center text-sm text-text-secondary">
            Could not load the members roster. Please try again.
          </p>
        ) : members.length === 0 ? (
          <p className="py-6 text-center text-sm text-text-secondary">
            No members yet — invite your first member below.
          </p>
        ) : (
          <div className="overflow-x-auto border border-border rounded-sm">
            <table className="w-full text-sm">
              <caption className="sr-only">Organisation members</caption>
              <thead className="bg-surface border-b border-border">
                <tr>
                  <th
                    scope="col"
                    className="px-4 py-3 text-left text-xs font-medium text-text-secondary uppercase"
                  >
                    Email
                  </th>
                  <th
                    scope="col"
                    className="px-4 py-3 text-left text-xs font-medium text-text-secondary uppercase"
                  >
                    Name
                  </th>
                  <th
                    scope="col"
                    className="px-4 py-3 text-left text-xs font-medium text-text-secondary uppercase"
                  >
                    Role
                  </th>
                  <th
                    scope="col"
                    className="px-4 py-3 text-left text-xs font-medium text-text-secondary uppercase"
                  >
                    State
                  </th>
                  {canManage && (
                    <th
                      scope="col"
                      className="px-4 py-3 text-left text-xs font-medium text-text-secondary uppercase"
                    >
                      Actions
                    </th>
                  )}
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {members.map((row) => (
                  <tr key={row.id} className="hover:bg-surface/50 transition-colors">
                    <td className="px-4 py-3 text-text-primary">
                      {row.user_email}
                    </td>
                    <td className="px-4 py-3 text-text-primary">
                      {row.user_full_name}
                    </td>
                    <td className="px-4 py-3 text-text-primary">
                      {row.role.name}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-1.5">
                        {row.is_active ? (
                          <Badge className="bg-success text-void">Active</Badge>
                        ) : (
                          <Badge variant="outline" className="text-text-secondary">
                            Pending
                          </Badge>
                        )}
                        {row.user_locked && (
                          <Badge
                            variant="outline"
                            className="text-alert border-alert"
                            data-testid={`locked-badge-${row.id}`}
                          >
                            Locked
                          </Badge>
                        )}
                      </div>
                    </td>
                    {canManage && (
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <Button
                            variant="outline"
                            className="rounded-sm border-border text-text-primary hover:bg-surface"
                            onClick={() => openRoleDialog(row)}
                            disabled={changeRole.isPending}
                          >
                            Change role
                          </Button>
                          <Button
                            variant="outline"
                            className="rounded-sm border-border text-alert hover:text-alert hover:bg-alert/10"
                            onClick={() => setRevokeTarget(row)}
                            disabled={revokeMember.isPending}
                          >
                            {row.is_active ? "Remove" : "Withdraw"}
                          </Button>
                          {row.user_locked && (
                            <Button
                              variant="outline"
                              className="rounded-sm border-border text-text-primary hover:bg-surface"
                              onClick={() => setUnlockTarget(row)}
                              disabled={unlockMember.isPending}
                              data-testid={`unlock-button-${row.id}`}
                            >
                              Unlock
                            </Button>
                          )}
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
                {/* P89 — the org's outstanding EMAIL invitations: rows with
                    the Emailed state (no account exists yet — the token
                    was delivered to the invitee's inbox) */}
                {emailInvitations.map((invitation) => (
                  <tr
                    key={`email-${invitation.id}`}
                    className="hover:bg-surface/50 transition-colors"
                  >
                    <td className="px-4 py-3 text-text-primary">
                      {invitation.email}
                    </td>
                    <td className="px-4 py-3 text-text-secondary">
                      No account yet
                    </td>
                    <td className="px-4 py-3 text-text-primary">
                      {invitation.role.name}
                    </td>
                    <td className="px-4 py-3">
                      <Badge variant="outline" className="text-text-secondary">
                        Emailed
                      </Badge>
                    </td>
                    {canManage && (
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <span className="text-xs text-text-secondary">
                            expires {invitation.expires_at.slice(0, 10)}
                          </span>
                          <Button
                            variant="outline"
                            className="rounded-sm border-border text-alert hover:text-alert hover:bg-alert/10"
                            onClick={() => setWithdrawTarget(invitation)}
                            disabled={withdrawInvitation.isPending}
                          >
                            Withdraw invitation
                          </Button>
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {canManage && (
          <form
            className="grid gap-4 md:grid-cols-[2fr_1fr_auto] md:items-end border-t border-border pt-6"
            onSubmit={(e) => {
              e.preventDefault();
              void handleInvite();
            }}
          >
            <div className="space-y-2">
              <Input
                label="Invitee email"
                type="email"
                placeholder="colleague@example.com"
                value={inviteEmail}
                onChange={(e) => setInviteEmail(e.target.value)}
                error={inviteError ?? undefined}
              />
            </div>
            <div className="space-y-2">
              <label
                htmlFor="invite-role"
                className="block text-sm font-medium text-text-primary"
              >
                Role to assign
              </label>
              <select
                id="invite-role"
                className={selectClasses}
                value={inviteRoleId}
                onChange={(e) => setInviteRoleId(e.target.value)}
              >
                <option value="">Select a role…</option>
                {roles.map((role) => (
                  <option key={role.id} value={role.id}>
                    {role.name}
                  </option>
                ))}
              </select>
            </div>
            <Button
              type="submit"
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              disabled={inviteMember.isPending || !inviteEmail.trim() || !inviteRoleId}
            >
              {inviteMember.isPending ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <UserPlus className="mr-2 h-4 w-4" aria-hidden />
              )}
              Send invitation
            </Button>
          </form>
        )}
      </CardContent>

      {/* the role-change dialog */}
      <Dialog open={roleTarget !== null} onOpenChange={(open) => !open && setRoleTarget(null)}>
        <DialogContent className="border-border bg-carbon">
          <DialogHeader>
            <DialogTitle className="font-display text-lg text-text-primary">
              Change role
            </DialogTitle>
            <DialogDescription className="text-text-secondary">
              {roleTarget ? (
                <>
                  Pick the new role for{" "}
                  <span className="text-text-primary">{roleTarget.user_email}</span>
                  {" "}({roleTarget.role.name} today).
                </>
              ) : null}
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-2 py-2">
            <label
              htmlFor="role-pick"
              className="block text-sm font-medium text-text-primary"
            >
              New role
            </label>
            <select
              id="role-pick"
              className={selectClasses}
              value={rolePick}
              onChange={(e) => setRolePick(e.target.value)}
            >
              {roles.map((role) => (
                <option key={role.id} value={role.id}>
                  {role.name}
                </option>
              ))}
            </select>
          </div>
          {/* P137/H-02 (the second leg): the role-grant step-up prompt —
              the typed 403 refusal's own surface, in-dialog; the verified
              retry re-fires the same role change. */}
          {roleStepUp && (
            <StepUpPrompt
              factor={roleStepUpFactor}
              scope="role_grants"
              onVerified={() => void handleRoleStepUpVerified()}
              onCancel={() => setRoleStepUp(false)}
            />
          )}
          {/* P177 (the five-surface batch): the enrolment-flavour
              refusal's persistent surface (the login-page P157 copy
              class) — rendered beside the prompt's own slot. */}
          {roleEnrolmentRequired && (
            <EnrolmentRequiredPanel
              onClose={() => setRoleEnrolmentRequired(false)}
            />
          )}
          <DialogFooter className="gap-2">
            <Button
              variant="outline"
              className="rounded-sm border-border"
              onClick={() => setRoleTarget(null)}
            >
              Cancel
            </Button>
            <Button
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              onClick={() => void handleRoleSave()}
              disabled={changeRole.isPending || !rolePick}
            >
              {changeRole.isPending && (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              )}
              Save role
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* the revoke / withdraw confirm dialog */}
      <Dialog open={revokeTarget !== null} onOpenChange={(open) => !open && setRevokeTarget(null)}>
        <DialogContent className="border-border bg-carbon">
          <DialogHeader>
            <DialogTitle className="font-display text-lg text-text-primary">
              Remove member
            </DialogTitle>
            <DialogDescription className="text-text-secondary">
              {revokeTarget ? (
                <>
                  {revokeTarget.is_active
                    ? "This revokes the membership and ends their access to this organisation. "
                    : "This withdraws the pending invitation. "}
                  <span className="text-text-primary">
                    {revokeTarget.user_email}
                  </span>
                  {revokeTarget.is_active ? " loses access immediately." : " will not be able to join."}
                </>
              ) : null}
            </DialogDescription>
          </DialogHeader>
          <DialogFooter className="gap-2">
            <Button
              variant="outline"
              className="rounded-sm border-border"
              onClick={() => setRevokeTarget(null)}
            >
              Cancel
            </Button>
            <Button
              className="rounded-sm bg-alert text-void hover:bg-alert/90"
              onClick={() => void handleRevoke()}
              disabled={revokeMember.isPending}
            >
              {revokeMember.isPending && (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              )}
              Remove member
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* P104/A — the admin-unlock confirm dialog: the lockout IS the
          credential-stuffing defense (five wrong passwords lock the
          account for fifteen minutes); the copy says so honestly —
          unlocking is the operator's deliberate choice */}
      <Dialog open={unlockTarget !== null} onOpenChange={(open) => !open && setUnlockTarget(null)}>
        <DialogContent className="border-border bg-carbon">
          <DialogHeader>
            <DialogTitle className="font-display text-lg text-text-primary">
              Unlock account
            </DialogTitle>
            <DialogDescription className="text-text-secondary">
              {unlockTarget ? (
                <>
                  The five-failed-logins lockout is the credential-stuffing
                  defense.{" "}
                  <span className="text-text-primary">
                    {unlockTarget.user_email}
                  </span>{" "}
                  is currently locked out of signing in; unlocking clears the
                  lock and resets the failure counter immediately. Confirm
                  you know why they were locked before proceeding.
                </>
              ) : null}
            </DialogDescription>
          </DialogHeader>
          <DialogFooter className="gap-2">
            <Button
              variant="outline"
              className="rounded-sm border-border"
              onClick={() => setUnlockTarget(null)}
            >
              Cancel
            </Button>
            <Button
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              onClick={() => void handleUnlock()}
              disabled={unlockMember.isPending}
              data-testid="confirm-unlock"
            >
              {unlockMember.isPending && (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              )}
              Unlock account
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* P89 — the email-invitation withdraw confirm dialog */}
      <Dialog open={withdrawTarget !== null} onOpenChange={(open) => !open && setWithdrawTarget(null)}>
        <DialogContent className="border-border bg-carbon">
          <DialogHeader>
            <DialogTitle className="font-display text-lg text-text-primary">
              Withdraw invitation
            </DialogTitle>
            <DialogDescription className="text-text-secondary">
              {withdrawTarget ? (
                <>
                  This withdraws the emailed invitation for{" "}
                  <span className="text-text-primary">{withdrawTarget.email}</span>.
                  The registration link they received stops working immediately.
                </>
              ) : null}
            </DialogDescription>
          </DialogHeader>
          <DialogFooter className="gap-2">
            <Button
              variant="outline"
              className="rounded-sm border-border"
              onClick={() => setWithdrawTarget(null)}
            >
              Cancel
            </Button>
            <Button
              className="rounded-sm bg-alert text-void hover:bg-alert/90"
              onClick={() => void handleWithdraw()}
              disabled={withdrawInvitation.isPending}
            >
              {withdrawInvitation.isPending && (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              )}
              Withdraw invitation
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  );
}
