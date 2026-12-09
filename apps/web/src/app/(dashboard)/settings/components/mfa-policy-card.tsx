"use client";

import { useMemo, useState } from "react";
import { Loader2, ShieldCheck } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";
import { useRoles } from "@/hooks/use-members";
import {
  mfaRolesOf,
  useOrgPolicies,
  useSaveMfaPolicy,
} from "@/hooks/use-policies";

/**
 * P157 (audit 1's M-12) — the Settings "MFA policy" card: the
 * `require_mfa_for_roles` organisation setting's UI (the FIRST
 * consumer of the policy surface). Every member READS the policy
 * (the roster posture — visibility is not admin-gated); the save is
 * can_manage_org-gated (the same gate the backend's PUT rides).
 *
 * The card lists the org's roles (the P88 roles-list data source) as
 * toggles; the save PUTs the checked names. The backend stamps
 * 14-day enrolment windows for every covered factor-less member (the
 * response's stamped count rides the toast); the typed refusals
 * (unknown_role from a stale catalogue, duplicate_role) surface
 * inline.
 *
 * The state shape is the React-idiomatic one: the stored policy IS the
 * rendered source of truth until the user edits (the derived `base` —
 * no effect-synced copy of server data); `edits` holds only the
 * user's uncommitted deltas and resets on save.
 */

export function MfaPolicyCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");

  const { data: policies, isLoading } = useOrgPolicies(orgId);
  const { data: rolesData } = useRoles(orgId);
  const savePolicy = useSaveMfaPolicy(orgId);

  // the catalogue is the P88 merged set (the GLOBAL system seeds + the
  // org's own rows — the live catch: an org whose creation minted
  // org-scoped Owner/Admin/... rows lists BOTH the global seed and the
  // org row under ONE name). The invite dropdown keys by role ID and
  // tolerates the pair; THIS card is NAME-keyed (the policy stores
  // role names) — one toggle per NAME, the duplicate rows collapse.
  const roles = useMemo(() => {
    const seen = new Set<string>();
    return (rolesData?.results ?? []).filter((role) => {
      if (seen.has(role.name)) return false;
      seen.add(role.name);
      return true;
    });
  }, [rolesData?.results]);
  const stored = useMemo(() => mfaRolesOf(policies?.results), [policies?.results]);

  // the stored policy seeds the toggles; `edits` carries only the
  // uncommitted user deltas (null until the first toggle)
  const [edits, setEdits] = useState<Record<string, boolean> | null>(null);
  const [error, setError] = useState<string | null>(null);

  const effective = useMemo(() => {
    const base: Record<string, boolean> = {};
    for (const role of roles) base[role.name] = stored.includes(role.name);
    return edits ? { ...base, ...edits } : base;
  }, [roles, stored, edits]);

  const selected = roles.filter((role) => effective[role.name]).map((r) => r.name);
  const dirty = edits !== null;

  const toggle = (name: string) => {
    if (!canManage) return;
    setEdits({ ...effective, [name]: !effective[name] });
    setError(null);
  };

  const save = () => {
    setError(null);
    savePolicy.mutate(selected, {
      onSuccess: () => setEdits(null),
      onError: (err) => {
        if (err instanceof ApiError) {
          setError(err.message);
        } else {
          setError("The policy could not be saved — try again.");
        }
      },
    });
  };

  return (
    <Card data-testid="mfa-policy-card">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="flex items-center gap-2 text-base">
          <ShieldCheck className="size-4" aria-hidden />
          MFA policy
        </CardTitle>
        {stored.length > 0 && (
          <Badge variant="outline" data-testid="mfa-policy-coverage">
            {stored.length === 1
              ? "1 role requires MFA"
              : `${stored.length} roles require MFA`}
          </Badge>
        )}
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-sm text-text-secondary">
          Members holding a checked role must carry a confirmed second factor
          (an authenticator app or a passkey). Saving stamps a 14-day
          enrolment window for every covered member who has not enrolled
          yet; past it they cannot sign in until they do (the re-save is the
          rescue).
        </p>
        {isLoading ? (
          <div className="flex items-center gap-2 text-sm text-text-secondary">
            <Loader2 className="size-4 animate-spin" aria-hidden /> Loading…
          </div>
        ) : (
          <ul className="grid gap-2 sm:grid-cols-2" data-testid="mfa-policy-roles">
            {roles.map((role) => {
              const isOn = !!effective[role.name];
              return (
                <li key={role.id}>
                  <button
                    type="button"
                    onClick={() => toggle(role.name)}
                    disabled={!canManage || savePolicy.isPending}
                    aria-pressed={isOn}
                    className={
                      "flex w-full items-center justify-between rounded-md border px-3 py-2 text-left text-sm transition-colors " +
                      (isOn
                        ? "border-success bg-success/10"
                        : "border-border bg-surface hover:bg-surface-secondary") +
                      " disabled:cursor-not-allowed disabled:opacity-60"
                    }
                    data-testid={`mfa-policy-role-${role.name}`}
                  >
                    <span>{role.name}</span>
                    <Badge variant={isOn ? "default" : "secondary"}>
                      {isOn ? "Required" : "Optional"}
                    </Badge>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
        {error && (
          <p role="alert" className="text-sm text-alert" data-testid="mfa-policy-error">
            {error}
          </p>
        )}
        {canManage && (
          <div className="flex justify-end">
            <Button
              type="button"
              onClick={save}
              disabled={savePolicy.isPending || !dirty}
              data-testid="mfa-policy-save"
            >
              {savePolicy.isPending && (
                <Loader2 className="mr-2 size-4 animate-spin" aria-hidden />
              )}
              Save policy
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
