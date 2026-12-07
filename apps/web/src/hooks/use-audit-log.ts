import { useQuery } from "@tanstack/react-query";
import { api, endpoints } from "@/lib/api-client";

/**
 * P105/B — the audit-log read hooks (the FIRST web reader of
 * audit.event_log).
 *
 * The governance console's seams: the paginated trail read
 * (`?limit=N&offset=M` — the P24 envelope `results`/`count`/`next`/
 * `previous`) with the action + entity_table filters. can_manage_org-
 * gated on the backend; the hooks themselves are plain org-scoped
 * reads (the card mounts only for managers — the gated affordance
 * doctrine).
 */

export interface AuditEventRow {
  id: number;
  action: string;
  entity_schema: string;
  entity_table: string;
  entity_id: string;
  actor_email: string | null;
  changed_fields: string[] | null;
  ip_address: string | null;
  user_agent: string;
  request_path: string;
  old_data: Record<string, unknown> | null;
  new_data: Record<string, unknown> | null;
  created_at: string;
}

export interface AuditLogResponse {
  results: AuditEventRow[];
  count: number;
  next: string | null;
  previous: string | null;
  // P127/H-05 (audit 2): the host-level changed_fields disclosure
  // window (the backend setting AUDIT_CHANGED_FIELDS_FROM, surfaced in
  // BOTH envelope shapes). null = full coverage (no disclosure).
  field_level_deltas_from?: string | null;
}

export interface AuditLogFilters {
  action?: string;
  entityTable?: string;
  limit?: number;
  offset?: number;
}

/** The org's audit trail (newest first — the governance read). */
export function useAuditLog(orgId: string | null, filters: AuditLogFilters = {}) {
  const params = new URLSearchParams();
  if (filters.action) params.set("action", filters.action);
  if (filters.entityTable) params.set("entity_table", filters.entityTable);
  if (filters.limit !== undefined) params.set("limit", String(filters.limit));
  if (filters.offset !== undefined) params.set("offset", String(filters.offset));
  const qs = params.toString();

  return useQuery({
    queryKey: ["audit-log", orgId, filters],
    queryFn: () =>
      api.get<AuditLogResponse>(`${endpoints.auditLog(orgId ?? "").log}${qs ? `?${qs}` : ""}`),
    enabled: Boolean(orgId),
  });
}
