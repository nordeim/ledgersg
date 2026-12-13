"use client";

import { optionalUenSchema } from "@/shared/schemas/uen";
import { useEffect, useMemo, useRef, useState } from "react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { TablePagination } from "@/components/ui/table-pagination";
import { Badge } from "@/components/ui/badge";
import { Loader2, Pencil, Search, UserX, Users } from "lucide-react";
import { useAuth } from "@/providers/auth-provider";
import { toast } from "@/hooks/use-toast";
import { DataSubjectDialog } from "./data-subject-dialog";
import {
  useContact,
  useContacts,
  useUpdateContact,
  useDeactivateContact,
  type Contact,
} from "@/hooks/use-contacts";

/**
 * P10/M-5 — the contacts management surface. The backend has full CRUD
 * (list w/ filters, create, GET/PATCH/DELETE-deactivate) and the hooks
 * existed, but no page did: a wrong Peppol ID or email (required for
 * InvoiceNow sends) could never be corrected in-app.
 *
 * List with server-side search (the backend's real filter keys) + type
 * filter; Edit (PATCH allowlist fields); Deactivate (confirm-gated).
 */

type TypeFilter = "all" | "customers" | "suppliers";

/** P26: the page size — the ledger's convention (P24), one consistent
 * control across every list surface. */
const CONTACTS_PAGE_SIZE = 20;

export default function ContactsClient() {
  const { currentOrg } = useAuth();
  const orgId = currentOrg?.id ?? "";

  const [search, setSearch] = useState("");
  const [offset, setOffset] = useState(0);
  const [typeFilter, setTypeFilter] = useState<TypeFilter>("all");
  const [editing, setEditing] = useState<Contact | null>(null);
  const [deactivating, setDeactivating] = useState<Contact | null>(null);
  // P102/M-03: the data-subject dialog (the PDPA surface)
  const [dataSubject, setDataSubject] = useState<Contact | null>(null);

  // P11/M-3: debounce via useEffect with the cleanup — the old useMemo
  // "debounce" returned a cleanup that was never invoked (it is the memo
  // VALUE), so every keystroke fired a request, stale intermediate values
  // landed, and timers survived unmount. The ContactPicker pattern.
  //
  // P27/FE-H1: the page restart fires ONLY on a debounced VALUE
  // CHANGE. The pre-P27 timer body called setOffset(0)
  // unconditionally — including on the effect's MOUNT-run (~300ms
  // after mount, doubled under React StrictMode) — so a Next click
  // inside that window silently reverted to the cached page 1: no
  // refetch, no feedback, the click simply lost. The last-committed-
  // value ref is read and written ONLY inside the timer callback (an
  // event, never during render — the react-hooks/refs contract): on
  // mount "" === "", so nothing fires; the two state sets batch into
  // ONE render (the P11/M-3 single-call debounce contract).
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const lastDebounced = useRef("");
  useEffect(() => {
    const timer = setTimeout(() => {
      const next = search.trim();
      setDebouncedSearch(next);
      if (next !== lastDebounced.current) {
        lastDebounced.current = next; // a NEW search restarts the paging
        setOffset(0);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [search]);

  // P27/FE-M3: the org-switch reset during render (the P25/FE-L3
  // ledger contract) — switching org mid-pagination must never
  // dispatch the new org at the previous offset.
  const [lastOrgId, setLastOrgId] = useState(orgId);
  if (orgId !== lastOrgId) {
    setLastOrgId(orgId);
    setOffset(0);
  }

  const filters = useMemo(() => {
    const base: Record<string, boolean | string> = {};
    if (debouncedSearch) base.search = debouncedSearch;
    if (typeFilter === "customers") base.is_customer = true;
    if (typeFilter === "suppliers") base.is_supplier = true;
    return base;
  }, [debouncedSearch, typeFilter]);

  // P26: the envelope ({results, count}) + the page param — the page
  // renders the shared control with the truthful total (the pre-P26
  // hook unwrapped results and the count was unavailable). A new search
  // or filter restarts the paging (batched into the debounce tick / the
  // filter click — never a separate effect).
  const { data, isLoading, isError } = useContacts(orgId, filters, {
    limit: CONTACTS_PAGE_SIZE,
    offset,
  });
  const contacts = data?.results ?? [];
  const contactCount = data?.count ?? 0;

  return (
    <div className="space-y-4" data-testid="contacts-client">
      {/* Toolbar */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative flex-1 max-w-sm">
          <Search
            className="h-4 w-4 absolute left-3 top-1/2 -translate-y-1/2 text-text-muted"
            aria-hidden
          />
          <Input
            aria-label="Search contacts"
            placeholder="Search by name, email or UEN…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="rounded-sm pl-9"
          />
        </div>
        <div className="flex gap-1 rounded-sm border border-border p-1" role="group" aria-label="Filter by type">
          {(["all", "customers", "suppliers"] as const).map((t) => (
            <Button
              key={t}
              type="button"
              variant="ghost"
              size="sm"
              aria-pressed={typeFilter === t}
              className={
                typeFilter === t
                  ? "rounded-sm bg-surface text-accent-primary h-8"
                  : "rounded-sm text-text-secondary h-8"
              }
              onClick={() => {
                setTypeFilter(t);
                setOffset(0); // a new filter restarts the paging
              }}
            >
              {t === "all" ? "All" : t === "customers" ? "Customers only" : "Suppliers only"}
            </Button>
          ))}
        </div>
      </div>

      {/* List */}
      {isLoading ? (
        <div role="status" aria-live="polite" className="flex items-center gap-2 text-sm text-text-secondary py-12 justify-center">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
          Loading contacts…
        </div>
      ) : isError ? (
        <Card className="border-border bg-carbon rounded-sm">
          <CardContent className="py-12 text-center text-sm text-alert">
            Failed to load contacts. Please try again.
          </CardContent>
        </Card>
      ) : !contacts || contacts.length === 0 ? (
        <Card className="border-border bg-carbon rounded-sm">
          <CardContent className="py-12 text-center space-y-2">
            <Users className="h-8 w-8 mx-auto text-text-muted" aria-hidden />
            <p className="text-sm text-text-secondary">No contacts yet.</p>
            <p className="text-xs text-text-muted">
              Contacts are created when you invoice a new customer (or add one
              in the payment forms) — manage them here.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-2" data-testid="contacts-list">
          {contacts.map((contact) => (
            <ContactRow
              key={contact.id}
              contact={contact}
              onEdit={() => setEditing(contact)}
              onDeactivate={() => setDeactivating(contact)}
              onDataSubject={() => setDataSubject(contact)}
            />
          ))}
        </div>
      )}

      {/* P26: the shared page control (only when there is something to
          page — the empty state shows no controls). */}
      {contactCount > 0 && (
        <TablePagination
          offset={offset}
          limit={CONTACTS_PAGE_SIZE}
          count={contactCount}
          onPageChange={setOffset}
        />
      )}

      {/* P11/H-1: the edit dialog prefills from the DETAIL payload — the
      list row never carried uen/peppol_id/address/gst_reg_number, so the
      dialog used to prefill those blank and an unconditional save erased
      them. key={editing.id} resets dialog state per row (the P10 banking
      pattern). */}
      {editing && (
        <EditContactDialog
          key={editing.id}
          orgId={orgId}
          contactId={editing.id}
          contactName={editing.name}
          open={!!editing}
          onOpenChange={(open) => !open && setEditing(null)}
        />
      )}

      {/* P102/M-03: the data-subject dialog (the consent channels + the
          suppression switch + the erasure) */}
      {dataSubject && (
        <DataSubjectDialog
          orgId={orgId}
          contactId={dataSubject.id}
          contactName={dataSubject.name}
          open={!!dataSubject}
          onOpenChange={(open) => !open && setDataSubject(null)}
        />
      )}

      {/* Deactivate confirm (the void-reason dialog pattern) */}
      <Dialog open={!!deactivating} onOpenChange={(open) => !open && setDeactivating(null)}>
        <DialogContent className="border-border bg-carbon rounded-sm max-w-md">
          <DialogHeader>
            <DialogTitle className="font-display text-xl text-text-primary">
              Deactivate contact
            </DialogTitle>
            <DialogDescription>
              Deactivate this contact? {deactivating?.name} will no longer be
              selectable in pickers; existing documents keep their history.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              className="rounded-sm border-border"
              onClick={() => setDeactivating(null)}
            >
              Cancel
            </Button>
            <DeactivateButton
              orgId={orgId}
              contactId={deactivating?.id ?? ""}
              onDone={() => setDeactivating(null)}
            />
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}

function ContactRow({
  contact,
  onEdit,
  onDeactivate,
  onDataSubject,
}: {
  contact: Contact;
  onEdit: () => void;
  onDeactivate: () => void;
  onDataSubject: () => void;
}) {
  // P11/L-1: corrections (edit/deactivate) are manager acts — members
  // saw the buttons and got 403 error toasts (the backend gates them).
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");

  return (
    <div className="flex items-center justify-between gap-3 rounded-sm border border-border bg-carbon p-4">
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-sm font-medium text-text-primary truncate">
            {contact.name}
          </span>
          <Badge variant="outline" className="rounded-sm text-xs">
            {contact.contact_type === "BOTH"
              ? "Customer + Supplier"
              : contact.contact_type === "SUPPLIER"
                ? "Supplier"
                : "Customer"}
          </Badge>
          {!contact.is_active && (
            <Badge variant="outline" className="rounded-sm text-xs text-text-muted">
              Inactive
            </Badge>
          )}
          {contact.peppol_id && (
            <Badge variant="outline" className="rounded-sm text-xs text-accent-primary">
              Peppol
            </Badge>
          )}
          {/* P205: the counterparty-classification badge — the P203
              monitors' own read column, visible at list glance (the
              registered counterparty is excluded from the RC/OVR
              thresholds). */}
          {contact.is_gst_registered && (
            <Badge variant="outline" className="rounded-sm text-xs text-accent-primary">
              GST registered
            </Badge>
          )}
        </div>
        <div className="text-xs text-text-secondary mt-1 flex flex-wrap gap-x-3">
          {contact.email && <span>{contact.email}</span>}
          {contact.uen && <span>UEN {contact.uen}</span>}
          {contact.peppol_id && <span>Peppol ID {contact.peppol_id}</span>}
        </div>
      </div>
      <div className="flex gap-1 shrink-0">
        {canManage && (
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="rounded-sm border-border h-8"
            aria-label={`Data subject settings for ${contact.name}`}
            onClick={onDataSubject}
          >
            Data subject
          </Button>
        )}
        {canManage && (
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="rounded-sm border-border h-8"
            aria-label={`Edit ${contact.name}`}
            onClick={onEdit}
          >
            <Pencil className="h-3.5 w-3.5" aria-hidden />
            Edit
          </Button>
        )}
        {contact.is_active && canManage && (
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="rounded-sm border-border h-8 text-alert hover:text-alert"
            aria-label={`Deactivate ${contact.name}`}
            onClick={onDeactivate}
          >
            <UserX className="h-3.5 w-3.5" aria-hidden />
            Deactivate
          </Button>
        )}
      </div>
    </div>
  );
}

function DeactivateButton({
  orgId,
  contactId,
  onDone,
}: {
  orgId: string;
  contactId: string;
  onDone: () => void;
}) {
  const deactivate = useDeactivateContact(orgId, contactId);
  return (
    <Button
      type="button"
      className="rounded-sm bg-alert text-void hover:bg-alert/90"
      disabled={deactivate.isPending}
      onClick={() => {
        deactivate.mutateAsync().then(onDone).catch((err) => {
          toast({
            title: "Deactivate failed",
            description: err instanceof Error ? err.message : "Please try again.",
            variant: "error",
          });
        });
      }}
    >
      {deactivate.isPending ? (
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
      ) : (
        "Deactivate"
      )}
    </Button>
  );
}

const EDIT_FIELDS = [
  { key: "name", label: "Name", type: "text" },
  { key: "email", label: "Email", type: "email" },
  { key: "phone", label: "Phone", type: "tel" },
  { key: "uen", label: "UEN", type: "text" },
  { key: "gst_reg_number", label: "GST Registration No", type: "text" },
  { key: "peppol_id", label: "Peppol ID", type: "text" },
  { key: "address_line_1", label: "Address Line 1", type: "text" },
  { key: "postal_code", label: "Postal Code", type: "text" },
  // P205: the OVR belonging test's own column — the country the
  // monitors' SQL reads (c.country = 'SG'); the edit dialog was its
  // only missing write surface (the backend PATCH has carried it
  // since P11).
  { key: "country", label: "Country (ISO 2-letter code)", type: "text" },
] as const;

function EditContactDialog({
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
  // P11/H-1: prefill from the DETAIL endpoint — the list row's serializer
  // never carried uen/peppol_id/address_line_1/postal_code/gst_reg_number,
  // so those inputs prefilled blank and an unconditional eight-field save
  // erased the stored values with a success toast (Peppol ID loss breaks
  // InvoiceNow). The banking-dialog remount pattern above resets state.
  const { data: detail, isLoading } = useContact(orgId, contactId);

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="border-border bg-carbon rounded-sm max-w-lg">
        <DialogHeader>
          <DialogTitle className="font-display text-xl text-text-primary">
            Edit contact
          </DialogTitle>
          <DialogDescription>
            Correct the details — the Peppol ID is what InvoiceNow transmissions
            address.
          </DialogDescription>
        </DialogHeader>
        {isLoading || !detail ? (
          <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-10 text-sm text-text-secondary">
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
            Loading contact…
          </div>
        ) : (
          <EditContactForm
            orgId={orgId}
            contactId={contactId}
            contactName={contactName}
            detail={detail}
            onOpenChange={onOpenChange}
          />
        )}
      </DialogContent>
    </Dialog>
  );
}

function EditContactForm({
  orgId,
  contactId,
  contactName,
  detail,
  onOpenChange,
}: {
  orgId: string;
  contactId: string;
  contactName: string;
  detail: Contact;
  onOpenChange: (open: boolean) => void;
}) {
  const update = useUpdateContact(orgId, contactId);
  const [form, setForm] = useState<Record<string, string>>(() =>
    Object.fromEntries(
      EDIT_FIELDS.map(({ key }) => [
        key,
        (detail as unknown as Record<string, string>)[key] ?? "",
      ])
    )
  );
  // P205: the counterparty-classification switch — the P203 monitors'
  // own read column (the RC counterparty test / the OVR §3.2 B2C
  // test), finally operable from the dialog; preffilled from the
  // DETAIL payload (the P11/H-1 doctrine — never the list row's
  // absence).
  const [isGstRegistered, setIsGstRegistered] = useState(
    Boolean(detail.is_gst_registered)
  );
  const [error, setError] = useState<string | null>(null);

  const handleSave = async () => {
    setError(null);
    // P19/FE-L8: the UEN edit field validates with the shared ACRA schema
    // (the create path always did) — a typo'd UEN surfaced only as a
    // backend 400 toast after save.
    if (!optionalUenSchema.safeParse(form.uen ?? "").success) {
      setError("UEN format is invalid (8-9 digits + letter, or T/S + 2 digits + 2 letters + 4 digits + letter).");
      return;
    }
    try {
      // The fields ride along with their TRUE prefilled values — a blank
      // only ever means the user cleared it. The classification switch
      // rides the same PATCH (P205): the flag the monitors read is the
      // operator's own correction surface.
      await update.mutateAsync({
        ...form,
        is_gst_registered: isGstRegistered,
      } as Parameters<typeof update.mutateAsync>[0]);
      toast({ title: "Contact updated", description: contactName });
      onOpenChange(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save. Please try again.");
    }
  };

  return (
    <>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {EDIT_FIELDS.map(({ key, label, type }) => (
          <Input
            key={key}
            label={label}
            type={type}
            value={form[key]}
            onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))}
            disabled={update.isPending}
          />
        ))}
        <div className="sm:col-span-2">
          <label
            htmlFor="contact-gst-registered"
            className="flex items-center gap-2 text-sm text-text-primary"
          >
            <input
              id="contact-gst-registered"
              type="checkbox"
              checked={isGstRegistered}
              onChange={(e) => setIsGstRegistered(e.target.checked)}
              disabled={update.isPending}
              className="h-4 w-4 rounded-sm border-border accent-accent-primary"
            />
            GST-registered
          </label>
          <p className="text-xs text-text-muted mt-1">
            The counterparty is registered for Singapore GST — registered
            counterparties are excluded from the reverse-charge and OVR
            B2C thresholds.
          </p>
        </div>
      </div>
      {error && (
        <p className="text-sm text-alert" role="alert">
          {error}
        </p>
      )}
      <DialogFooter>
        <Button
          type="button"
          variant="outline"
          className="rounded-sm border-border"
          onClick={() => onOpenChange(false)}
          disabled={update.isPending}
        >
          Cancel
        </Button>
        <Button
          type="button"
          className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
          onClick={handleSave}
          disabled={update.isPending}
        >
          {update.isPending ? (
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
          ) : (
            "Save Changes"
          )}
        </Button>
      </DialogFooter>
    </>
  );
}
