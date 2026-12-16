-- rung v1.2.66 (P220): resolver GUC-binding + EXECUTE hygiene
CREATE OR REPLACE FUNCTION core.resolve_enforced_mfa_bindings(
    p_user_id UUID
)
RETURNS TABLE(
    org_id     UUID,
    org_name   VARCHAR(255),
    role_name  VARCHAR(50)
)
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, core  -- the M-6a discipline: never resolve through the caller's path
AS $$
    SELECT uo.org_id,
           o.name,
           r.name
    FROM core.user_organisation uo
    JOIN core.organisation o ON o.id = uo.org_id
    JOIN core.role r ON r.id = uo.role_id
    JOIN core.organisation_setting s ON s.org_id = uo.org_id
    JOIN LATERAL jsonb_array_elements_text(
             CASE WHEN jsonb_typeof(s.setting_value -> 'roles') = 'array'
                  THEN s.setting_value -> 'roles'
                  ELSE '[]'::jsonb
             END
         ) AS listed(listed_role) ON r.name = listed.listed_role
    WHERE uo.user_id = p_user_id
      -- P220 (report 4 LSG-L02): the argument is never trusted over
      -- the caller's own identity — a non-NULL app.current_user_id that
      -- MISMATCHES the argument answers the EMPTY set (indistinguishable
      -- from "no bindings"; an error text would itself disclose the
      -- enforcement state); a NULL GUC (the operator/CLI path with no
      -- login context) keeps the argument path — the documented
      -- trusted-caller contract.
      AND (
            core.current_user_id() IS NULL
            OR uo.user_id = core.current_user_id()
      )
      AND uo.accepted_at IS NOT NULL
      AND s.setting_key = 'require_mfa_for_roles'
$$;

COMMENT ON FUNCTION core.resolve_enforced_mfa_bindings
    IS 'P207 (v1.2.62) + P220 (v1.2.66): the org-policy MFA consult resolver — the caller''s accepted org/role bindings in knob-on orgs (R8-H3: the RLS-invisible organisation_setting read under the app role on auth routes; SECURITY DEFINER, owned by the schema-loading superuser, the pinned search_path — the audit.append_event discipline). Returns only the GUC-matching caller''s own binding rows (a non-NULL app.current_user_id that mismatches the argument answers the empty set — the argument is never trusted over the caller''s own identity, LSG-L02); a NULL GUC keeps the argument path (the trusted-caller contract). No cross-tenant disclosure.';

REVOKE EXECUTE ON FUNCTION core.resolve_enforced_mfa_bindings(UUID)
    FROM PUBLIC;
GRANT EXECUTE ON FUNCTION core.resolve_enforced_mfa_bindings(UUID)
    TO ledgersg_app;
