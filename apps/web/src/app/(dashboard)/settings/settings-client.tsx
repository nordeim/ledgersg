"use client";

import * as React from "react";
import { useState } from "react";
import { AlertTriangle, Building, Loader2, User } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/providers/auth-provider";
import { optionalUenSchema } from "@/shared/schemas/uen";
import { FiscalCard } from "./components/fiscal-card";
import { ChangePasswordCard } from "./components/change-password-card";
import { InvoiceNowSettingsCard } from "./components/invoicenow-settings-card";
import { MembersCard } from "./components/members-card";
import { PrivacyCard } from "./components/privacy-card"; // P102/M-03
import { BreachLogCard } from "./components/breach-log-card"; // P105-A
import { AuditLogCard } from "./components/audit-log-card"; // P105/B
import { PeriodLockOverrideCard } from "./components/period-lock-override-card"; // P133/B — audit 2's M-03 surface
import { SessionsCard } from "./components/sessions-card"; // P105/C
import { MfaCard } from "./components/mfa-card"; // P136/H-02 — the opt-in TOTP console
import { PasskeyCard } from "./components/passkey-card"; // P139/H-02 — the passkey console
import { MfaPolicyCard } from "./components/mfa-policy-card"; // P157 — audit 1's M-12
import { GstClassificationCard } from "./components/gst-classification-card"; // P157 — the reg-34 classification
import { UenClaimCard } from "./components/uen-claim-card"; // P247 — the claim position (the trio's second row)
import { BreakGlassCard } from "./components/break-glass-card"; // P248 — the sole-filer emergency record (the trio's LAST row)
// P203 (the ADR-P202 execution contract) — the registration-class card
import { RegistrationClassCard } from "./components/registration-class-card";
// P194 (audit 2's M-08): the GST toggle's step-up prompt + the enrolment
// panel — the shared surfaces every gated seam renders
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";
import { ApiError } from "@/lib/api-client";
import {
  useOrganisation,
  useUpdateOrganisation,
  useGstRegistration,
  useGstDeregistration,
  type OrganisationUpdate,
} from "@/hooks/use-organisation";

/**
 * Real organisation settings (P6/C-5 — replaced the hardcoded
 * defaultValue cards). Controlled inputs over the real organisation;
 * saves through the PATCH allowlist; GST registration state is driven by
 * the dedicated endpoints (which also seed the GST control accounts).
 */

export function SettingsClient() {
  const { currentOrg, user, isLoading: authLoading } = useAuth();
  const orgId = currentOrg?.id ?? null;

  const { data: org, isLoading, isError } = useOrganisation(orgId);
  const updateOrganisation = useUpdateOrganisation(orgId as string);
  const registerGst = useGstRegistration(orgId as string);
  const deregisterGst = useGstDeregistration(orgId as string);

  const [form, setForm] = useState<OrganisationUpdate>({});
  // P194 (audit 2's M-08): the GST toggle is step-up-gated — the typed
  // 403 renders the shared prompt; the verified re-fire re-runs the same
  // mutation. The enrolment flavour renders the panel instead.
  const [gstStepUp, setGstStepUp] = useState<"register" | "deregister" | null>(null);
  const [gstStepUpFactor, setGstStepUpFactor] = useState<"totp" | "webauthn">("totp");
  const [gstEnrolment, setGstEnrolment] = useState(false);
  // P19/FE-L8: the org UEN edit's client-side validation error (declared
  // with the other hooks — the first cut landed below an early return and
  // tripped rules-of-hooks).
  const [uenError, setUenError] = useState<string | null>(null);
  const [gstNumber, setGstNumber] = useState(org?.gst_reg_number ?? "");
  const [gstDate, setGstDate] = useState(org?.gst_reg_date ?? "");

  // P8/S-2: local edits survive background refetches — the reset fires
  // only when the user's own save lands (the org values change). The old
  // updated_at-keyed effect wiped in-flight edits whenever GST
  // register/deregister invalidated the org query.
  const handleSaveSuccess = () => {
    setForm({});
  };

  // P264/Wave G (the eslint-config-next 16.4.6 alignment, the
  // react-hooks v6 set-state-in-effect rule): the server-value mirror
  // uses the React-documented "adjusting state during render" pattern
  // (react.dev/learn/you-might-not-need-an-effect) — the fields seed
  // from the server values at mount (the useState initializers) and
  // the reset fires exactly when the SERVER values change (a save
  // landing); local edits survive background refetches unchanged (the
  // P8/S-2 contract), and no cascading effect render exists.
  const [prevGstNumber, setPrevGstNumber] = useState(org?.gst_reg_number);
  const [prevGstDate, setPrevGstDate] = useState(org?.gst_reg_date);
  if (org?.gst_reg_number !== prevGstNumber) {
    setPrevGstNumber(org?.gst_reg_number);
    setGstNumber(org?.gst_reg_number ?? "");
  }
  if (org?.gst_reg_date !== prevGstDate) {
    setPrevGstDate(org?.gst_reg_date);
    setGstDate(org?.gst_reg_date ?? "");
  }

  // P7/F-12: an authenticated user with no organisation is not a load
  // failure — a disabled query reports isLoading=false and the old
  // `isError || !org` branch rendered "Failed to load settings" for a
  // legitimately org-less user.
  if (authLoading) {
    return (
      <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-24 text-text-secondary">
        <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
        <span>Loading settings…</span>
      </div>
    );
  }

  if (!currentOrg) {
    return (
      <Card className="border-border bg-carbon">
        <CardContent className="flex flex-col items-center gap-3 py-16">
          <Building className="h-8 w-8 text-accent-secondary" />
          <p className="font-medium text-text-primary">No organisation selected</p>
          <p className="text-sm text-text-secondary">
            Create or select an organisation to manage its settings.
          </p>
        </CardContent>
      </Card>
    );
  }

  if (isLoading) {
    return (
      <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-24 text-text-secondary">
        <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
        <span>Loading settings…</span>
      </div>
    );
  }

  if (isError || !org) {
    return (
      <Card className="border-border bg-carbon">
        <CardContent className="flex flex-col items-center gap-3 py-16">
          <AlertTriangle className="h-8 w-8 text-alert" />
          <p className="font-medium text-text-primary">
            Failed to load settings
          </p>
          <p className="text-sm text-text-secondary">
            The organisation details could not be loaded from the server.
          </p>
        </CardContent>
      </Card>
    );
  }

  const value = (key: keyof OrganisationUpdate): string =>
    (form[key] ?? (org as unknown as Record<string, unknown>)[key] ?? "") as string;

  const setValue = (key: keyof OrganisationUpdate, v: string) =>
    setForm((prev) => ({ ...prev, [key]: v }));

  const handleSave = () => {
    if (Object.keys(form).length === 0) return;
    // P19/FE-L8: the org UEN edit validates with the shared ACRA schema
    // (the create path validates via uenSchema.safeParse).
    if (!optionalUenSchema.safeParse(value("uen")).success) {
      setUenError("UEN format is invalid.");
      return;
    }
    setUenError(null);
    updateOrganisation.mutate(form, { onSuccess: handleSaveSuccess });
  };

  // P194 (audit 2's M-08): the GST toggle's typed-403 branch — the
  // prompt renders, the verified re-fire re-runs the pending direction
  // (the window is open); the enrolment flavour renders the panel
  const gstMutationErrorHandler =
    (which: "register" | "deregister") => (error: Error) => {
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        setGstStepUp(which);
        setGstStepUpFactor(
          error.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
      } else if (
        error instanceof ApiError &&
        error.code === "mfa_enrolment_required"
      ) {
        setGstEnrolment(true);
      }
    };

  const refireGstStepUp = () => {
    const which = gstStepUp;
    setGstStepUp(null);
    if (which === "register") {
      registerGst.mutate(
        { gst_reg_number: gstNumber, gst_reg_date: gstDate },
        { onError: gstMutationErrorHandler("register") }
      );
    } else if (which === "deregister") {
      deregisterGst.mutate(undefined, {
        onError: gstMutationErrorHandler("deregister"),
      });
    }
  };

  const handleRegister = () => {
    if (!gstNumber || !gstDate) return;
    registerGst.mutate(
      { gst_reg_number: gstNumber, gst_reg_date: gstDate },
      { onError: gstMutationErrorHandler("register") }
    );
  };

  return (
    <div className="space-y-6">
      {/* Organisation Settings */}
      <Card className="border-border bg-carbon rounded-sm">
        <CardHeader>
          <div className="flex items-center gap-2">
            <Building className="h-5 w-5 text-accent-primary" />
            <CardTitle className="font-display text-lg text-text-primary">
              Organisation
            </CardTitle>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <Input
              label="Company Name"
              value={value("name")}
              onChange={(e) => setValue("name", e.target.value)}
            />
            <Input
              label="Legal Name"
              value={value("legal_name")}
              onChange={(e) => setValue("legal_name", e.target.value)}
            />
            <Input
              label="UEN"
              value={value("uen")}
              onChange={(e) => setValue("uen", e.target.value)}
              error={uenError ?? undefined}
            />
            {/* P11/M-5: the DB column is CHAR(3) — free text sent 4+
            chars into a DataError 500; the backend now 400s, and the input
            tells the truth up front. */}
            <Input
              label="Base Currency"
              maxLength={3}
              value={value("base_currency")}
              onChange={(e) => setValue("base_currency", e.target.value.toUpperCase())}
            />
            <Input
              label="Address Line 1"
              value={value("address_line_1")}
              onChange={(e) => setValue("address_line_1", e.target.value)}
            />
            <Input
              label="Address Line 2"
              value={value("address_line_2")}
              onChange={(e) => setValue("address_line_2", e.target.value)}
            />
            <Input
              label="City"
              value={value("city")}
              onChange={(e) => setValue("city", e.target.value)}
            />
            <Input
              label="Postal Code"
              value={value("postal_code")}
              onChange={(e) => setValue("postal_code", e.target.value)}
            />
            <Input
              label="Contact Email"
              value={value("contact_email")}
              onChange={(e) => setValue("contact_email", e.target.value)}
            />
            <Input
              label="Contact Phone"
              value={value("contact_phone")}
              onChange={(e) => setValue("contact_phone", e.target.value)}
            />
          </div>
          <Button
            onClick={handleSave}
            disabled={
              updateOrganisation.isPending || Object.keys(form).length === 0
            }
            className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
          >
            {updateOrganisation.isPending && (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            )}
            Save Changes
          </Button>
        </CardContent>
      </Card>

      {/* P88/T3: the members-management card — the P87 endpoints' first
          frontend consumer (roster + permission-gated invite / role-change /
          revoke controls). */}
      <MembersCard orgId={currentOrg.id} />

      {/* P157 (audit 1's M-12): the org's own MFA policy — the
          require_mfa_for_roles setting's UI (the FIRST consumer of the
          policy surface). Every member reads; the save is
          can_manage_org-gated. */}
      <MfaPolicyCard orgId={currentOrg.id} />

      {/* P157 (the P156 forward register's #2): the GST classification
          (the reg-34 org setting) — DISCLOSURE-ONLY: drives the F5
          apportionment workings' caveat; the box-override path stays
          the remedy. */}
      <GstClassificationCard orgId={currentOrg.id} />

      {/* P247 (the web UI trio's second row): the UEN claim
          position — the P240/P241 lifecycle's member surface
          (audit 1's LSG16-M06 productization). DISCLOSURE-ONLY:
          the lifecycle actions ride the operator shell. */}
      <UenClaimCard orgId={currentOrg.id} />

      {/* P248 (the web UI trio's LAST row): the sole-filer
          break-glass record — the P241 family's member surface
          (audit 3's LSG17-M04). The record action is the filer's
          own; the review/revocation ride the operator shell. */}
      <BreakGlassCard orgId={currentOrg.id} />

      {/* P203 (the ADR-P202 execution contract): the registration
          class — the four-word vocabulary; the Reports banner's
          monitor dispatches on it. */}
      <RegistrationClassCard orgId={currentOrg.id} />

      {/* GST Registration */}
      <Card className="border-border bg-carbon rounded-sm">
        <CardHeader>
          <div className="flex items-center gap-2">
            <Building className="h-5 w-5 text-accent-primary" />
            <CardTitle className="font-display text-lg text-text-primary">
              GST Registration
            </CardTitle>
            {org.gst_registered ? (
              <Badge className="bg-success text-void">Registered</Badge>
            ) : (
              <Badge className="bg-surface text-text-secondary border border-border">
                Not Registered
              </Badge>
            )}
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* P194 (audit 2's M-08): the GST toggle's step-up prompt — the
              typed 403 refusal's own surface (the window opens, the
              pending direction re-fires); the enrolment flavour renders
              the panel instead. */}
          {gstStepUp && (
            <StepUpPrompt
              scope="gst_registration"
              factor={gstStepUpFactor}
              onVerified={refireGstStepUp}
              onCancel={() => setGstStepUp(null)}
            />
          )}
          {gstEnrolment && (
            <EnrolmentRequiredPanel onClose={() => setGstEnrolment(false)} />
          )}
          {org.gst_registered ? (
            <>
              <div className="grid gap-4 md:grid-cols-2">
                <Input
                  label="GST Registration No"
                  value={gstNumber}
                  onChange={(e) => setGstNumber(e.target.value)}
                  disabled
                />
                <Input
                  label="Registration Date"
                  value={gstDate}
                  onChange={(e) => setGstDate(e.target.value)}
                  disabled
                />
              </div>
              <Button
                variant="outline"
                onClick={() =>
                  deregisterGst.mutate(undefined, {
                    onError: gstMutationErrorHandler("deregister"),
                  })
                }
                disabled={deregisterGst.isPending}
                className="rounded-sm border-border text-alert hover:text-alert hover:bg-alert/10"
              >
                {deregisterGst.isPending && (
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                )}
                Deregister from GST
              </Button>
            </>
          ) : (
            <>
              <p className="text-sm text-text-secondary">
                Register the organisation for GST. This seeds the GST input
                and output control accounts in your chart of accounts.
              </p>
              <div className="grid gap-4 md:grid-cols-2">
                <Input
                  label="GST Registration No"
                  placeholder="M90345678"
                  value={gstNumber}
                  onChange={(e) => setGstNumber(e.target.value)}
                />
                <Input
                  label="Registration Date"
                  type="date"
                  value={gstDate}
                  onChange={(e) => setGstDate(e.target.value)}
                />
              </div>
              <Button
                onClick={handleRegister}
                disabled={
                  registerGst.isPending || !gstNumber || !gstDate
                }
                className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              >
                {registerGst.isPending && (
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                )}
                Register for GST
              </Button>
            </>
          )}
        </CardContent>
      </Card>

      {/* P10/M-10: InvoiceNow / Peppol — the surface the invoice
          detail's "Configure an access point (Peppol settings)" 400
          names (its first consumer). */}
      <InvoiceNowSettingsCard orgId={currentOrg.id} />

      {/* P10/M-8: fiscal years & periods — the control surface the
          invoice-approval error points at. */}
      <FiscalCard orgId={currentOrg.id} />

      {/* P102/M-03: the PDPA subject-access export (the data &
          privacy card — the portability copy). */}
      <PrivacyCard orgId={currentOrg.id} />

      {/* P105-A: the PDPA s26 data-breach log (the DPO console — the
          P104/B backend's first web consumer). */}
      <BreachLogCard orgId={currentOrg.id} />

      {/* P105-B: the audit trail (the first web reader of
          audit.event_log — the governance console, manager-gated in the
          card AND the backend). */}
      <AuditLogCard orgId={currentOrg.id} />

      {/* Period-lock overrides (P133/B — audit 2's M-03's UI half): the
          PERIOD_LOCK_OVERRIDE evidence rows with their tickets, the
          operator-contract governance read, manager-gated). */}
      <PeriodLockOverrideCard orgId={currentOrg.id} />

      {/* User Profile (read-only view of the signed-in user) */}
      <Card className="border-border bg-carbon rounded-sm">
        <CardHeader>
          <div className="flex items-center gap-2">
            <User className="h-5 w-5 text-accent-primary" />
            <CardTitle className="font-display text-lg text-text-primary">
              User Profile
            </CardTitle>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <Input label="Full Name" value={user?.full_name ?? ""} disabled />
            <Input label="Email" value={user?.email ?? ""} disabled />
          </div>
          {/* P10/M-9: the "Profile editing is handled by your account
              settings" line was a lie — no such surface existed. The
              real change-password affordance is the card below. */}
        </CardContent>
      </Card>

      {/* P10/M-9: change password — the backend endpoint is real (revokes
          every session); this is its first consumer. */}
      <ChangePasswordCard />

      {/* P105/C: the sessions console (the "where am I signed in"
          surface — the per-device sign-out the bulk revoke never had). */}
      <SessionsCard />

      {/* P136/H-02: the opt-in TOTP console (audit 2's H-02 first
          leg) — the enroll/confirm/recovery-code/deactivate flows ride
          the /auth/mfa/ endpoints. */}
      <MfaCard />

      {/* P139/H-02: the passkey console (audit 2's H-02 third leg) —
          the add/remove flows ride the /auth/webauthn/ endpoints; the
          ceremony itself runs through the browser's Web Authentication
          API (the CDP virtual authenticator in the e2e layer proves the
          whole journey). */}
      <PasskeyCard />
    </div>
  );
}
