-- rung v1.2.67 (P221): IGDS evidence triple + append_event + vocab
ALTER TABLE core.organisation ADD COLUMN igds_approval_reference VARCHAR(100);
ALTER TABLE core.organisation ADD COLUMN igds_approval_date DATE;
ALTER TABLE core.organisation ADD COLUMN igds_attestation_text VARCHAR(500);

ALTER TABLE core.organisation
    ADD CONSTRAINT chk_igds_evidence
    CHECK (
        (igds_approved = FALSE AND igds_approval_reference IS NULL)
        OR (igds_approved = TRUE AND igds_approval_reference IS NOT NULL)
    ) NOT VALID;

CREATE OR REPLACE FUNCTION audit.append_event(
    p_user_id       uuid,
    p_action        text,
    p_entity_schema text,
    p_entity_table  text,
    p_entity_id     uuid,
    p_org_source_schema text DEFAULT NULL,
    p_org_source_table  text DEFAULT NULL,
    p_org_source_id      uuid  DEFAULT NULL,
    p_old_data      jsonb DEFAULT NULL,
    p_new_data      jsonb DEFAULT NULL,
    p_ip_address    inet  DEFAULT NULL,
    p_user_agent    text  DEFAULT NULL,
    p_request_path  text  DEFAULT NULL
) RETURNS bigint
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, audit, public   -- the log_change discipline (M-6a):
                                                -- never resolve through the caller's path
AS $$
DECLARE
    v_org_id uuid;
    v_id     bigint;
    v_src_schema text;
    v_src_table  text;
    v_src_id     uuid;
    -- P106/H-05: the changed-field diff, the trigger's own semantics
    v_changed TEXT[] := '{}';
    v_key     TEXT;
BEGIN
    IF p_entity_schema = 'core' AND p_entity_table = 'app_user' THEN
        -- The auth shape: LOGIN/LOGOUT only; entity_id = the acting user;
        -- the org is the user's DEFAULT membership (NULL pre-org). The
        -- auth shape never carries an org-source anchor (its ground
        -- truth is the membership itself) and always carries the actor
        -- (the P11 emission contract).
        IF p_user_id IS NULL THEN
            RAISE EXCEPTION 'audit append: the auth shape requires the acting user'
                USING ERRCODE = '42501';
        END IF;
        IF p_action NOT IN ('LOGIN', 'LOGOUT', 'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED', 'ACCOUNT_UNLOCKED', 'MFA_ENABLED', 'MFA_DISABLED', 'MFA_STEP_UP', 'BREACH_ALERT', 'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED', 'MFA_DEVICE_LOCKED', 'MFA_DEVICE_OPERATOR_UNLOCK') THEN
            RAISE EXCEPTION 'audit append: the core.app_user shape is the auth-shape vocabulary only (LOGIN/LOGOUT/PASSWORD_RESET/EMAIL_VERIFIED/ACCOUNT_LOCKED/ACCOUNT_UNLOCKED/MFA_ENABLED/MFA_DISABLED/MFA_STEP_UP/BREACH_ALERT/MFA_PASSKEY_ADDED/MFA_PASSKEY_REMOVED/MFA_DEVICE_LOCKED/MFA_DEVICE_OPERATOR_UNLOCK)'
                USING ERRCODE = '42501';
        END IF;
        IF p_entity_id IS DISTINCT FROM p_user_id THEN
            RAISE EXCEPTION 'audit append: the auth shape audits the acting user (entity_id = user_id)'
                USING ERRCODE = '42501';
        END IF;
        IF p_org_source_table IS NOT NULL OR p_org_source_id IS NOT NULL THEN
            RAISE EXCEPTION 'audit append: the auth shape takes no org-source anchor'
                USING ERRCODE = '42501';
        END IF;
        SELECT uo.org_id INTO v_org_id
        FROM core.user_organisation uo
        WHERE uo.user_id = p_user_id AND uo.is_default
        LIMIT 1;
    ELSE
        -- The entity-bearing shape: the org is DERIVED from a live
        -- whitelisted row — the audited entity itself (the default; the
        -- log_change trigger's own ground truth), or an explicit
        -- org-source anchor for the two legitimate shapes whose entity
        -- is not a live row: the import-batch emission (entity_id is the
        -- virtual batch id; the anchor is the bank_account the import
        -- targeted) and the unallocate DELETE emission (the allocation
        -- row is already deleted; the anchor is the locked payment). In
        -- every case the org comes from a real row the caller did not
        -- fabricate — the attribution is always TRUE to a live subject.
        IF p_org_source_table IS NOT NULL OR p_org_source_id IS NOT NULL THEN
            IF p_org_source_schema IS NULL OR p_org_source_table IS NULL
               OR p_org_source_id IS NULL THEN
                RAISE EXCEPTION 'audit append: the org-source anchor needs schema, table and id'
                    USING ERRCODE = '42501';
            END IF;
            v_src_schema := p_org_source_schema;
            v_src_table  := p_org_source_table;
            v_src_id     := p_org_source_id;
        ELSE
            v_src_schema := p_entity_schema;
            v_src_table  := p_entity_table;
            v_src_id     := p_entity_id;
        END IF;
        IF (v_src_schema, v_src_table) NOT IN (
            ('banking', 'bank_account'),
            ('banking', 'payment'),
            ('banking', 'payment_allocation'),
            ('banking', 'bank_transaction'),
            -- P96/A13 (v1.2.7): the membership mutations join the
            -- service-level emission surface — the audited row IS the
            -- org-bearing entity (core.user_organisation carries
            -- org_id), so the org derivation stays a live whitelisted
            -- row the caller did not fabricate. The email-invitation
            -- grant emits on its own org-bearing row the same way.
            ('core', 'user_organisation'),
            -- P221 (A3-M05/LSG-04): the org itself joins the whitelist —
            -- the IGDS approval toggle audits on the organisation row
            -- (its own id IS the org_id; the emission anchor is the
            -- audited statutory mutation's own subject).
            ('core', 'organisation'),
            ('core', 'email_invitation'),
            -- P102/M-03 (v1.2.11): the PDPA entities — the consent
            -- lifecycle rows and the subject-rights events on the
            -- contact itself. Both carry org_id on their own row (the
            -- org derivation stays a live whitelisted subject).
            ('core', 'consent_record'),
            ('invoicing', 'contact'),
            -- P103/M-08 (v1.2.12): the InvoiceNow reconciliation entity —
            -- the transmission log's own org-bearing row is the
            -- PEPPOL_ACK emission's org source (the P96 live-row
            -- doctrine; the log carries org_id on its own row).
            ('gst', 'peppol_transmission_log'),
            -- P104/B (v1.2.13): the PDPA breach-log entity — the record's
            -- own org-bearing row is the PDPA_BREACH_LOGGED/UPDATED
            -- emission's org source (the same live-row doctrine; the
            -- log carries org_id on its own row).
            ('core', 'pdpa_breach_log'),
            -- P131/M-03 (v1.2.27): the journal entry — the live
            -- org-bearing subject of the period-lock override evidence
            -- (the §11f override-evidence trigger's org anchor: an
            -- entry's own org_id, the same live-row doctrine; the
            -- dedicated PERIOD_LOCK_OVERRIDE row's entity is the
            -- written line/entry, the org always derives from the
            -- real entry row the caller did not fabricate).
            ('journal', 'entry'),
            -- P186/M-05 (v1.2.51): the filing-reminder delivery
            -- evidence — the outbox row carries org_id on its own
            -- row (the claim/stamp lifecycle's own subject; the
            -- REMINDER_SENT emission's org source, the same
            -- live-row doctrine).
            ('gst', 'reminder_delivery')
        ) THEN
            RAISE EXCEPTION 'audit append: %.% is not an emission-whitelisted table',
                v_src_schema, v_src_table
                USING ERRCODE = '42501';
        END IF;
        -- P221: the organisation row is its own org anchor (its id IS
        -- the org_id — the table carries no org_id column of its own);
        -- every other member derives from its live row's org_id.
        IF (v_src_schema, v_src_table) = ('core', 'organisation') THEN
            v_org_id := v_src_id;
        ELSE
            EXECUTE format('SELECT org_id FROM %I.%I WHERE id = $1', v_src_schema, v_src_table)
            INTO v_org_id
            USING v_src_id;
        END IF;
        IF v_org_id IS NULL THEN
            RAISE EXCEPTION 'audit append: unknown org-source %.% %',
                v_src_schema, v_src_table, v_src_id
                USING ERRCODE = '42501';
        END IF;
    END IF;

    -- P106/H-05: compute the changed-field diff from the old/new
    -- payloads — the audit.log_change trigger has always done this for
    -- UPDATE rows; the append_event writer's INSERT omitted the column
    -- entirely (and it had no default), so every service-level emission
    -- landed changed_fields NULL: who-changed-what unrecoverable for
    -- exactly the investigator-critical rows (the P105 session counted
    -- 246 live NULL rows). Single-sided payloads (CREATE/DELETE shapes)
    -- land '{}' — the trigger's own convention.
    IF p_old_data IS NOT NULL AND p_new_data IS NOT NULL THEN
        FOR v_key IN SELECT jsonb_object_keys(p_new_data) LOOP
            IF p_old_data->v_key IS DISTINCT FROM p_new_data->v_key THEN
                v_changed := array_append(v_changed, v_key);
            END IF;
        END LOOP;
    END IF;

    INSERT INTO audit.event_log (
        org_id, user_id, action, entity_schema, entity_table, entity_id,
        old_data, new_data, changed_fields, ip_address, user_agent, request_path
    ) VALUES (
        v_org_id, p_user_id, p_action, p_entity_schema, p_entity_table,
        p_entity_id, p_old_data, p_new_data, v_changed,
        p_ip_address, left(p_user_agent, 500), left(p_request_path, 500)
    )
    RETURNING id INTO v_id;
    RETURN v_id;
END;
$$;

COMMENT ON FUNCTION audit.append_event IS $doc$
The SECURITY DEFINER-only writer for audit.event_log (v1.2.4 §19): the org
is DERIVED from a live whitelisted subject row — the entity row's own
org (or, for the import-batch and post-delete shapes, the explicit
bank_account/payment anchor), the acting user's default membership for
the LOGIN/LOGOUT auth shape — never a caller-supplied parameter, never
the tenant context. Direct INSERT by non-superuser roles is policy-denied
(no INSERT policy); this function is the only write path for the runtime
role, alongside the audit.log_change trigger.

P106 (v1.2.14): the writer computes the changed-field diff from the
old/new payloads (the trigger's own semantics) and lands it in
changed_fields — the pre-P106 INSERT omitted the column, and the
column carried no default, so every service-level emission landed
changed_fields NULL.
$doc$;


-- ──────────────────────────────────────────────
-- P107. The breach clock's existing-database upgrade path (fresh
-- installs get the pair inline in the CREATE TABLE above; a v1.2.14
-- host re-runs THIS block — ADD COLUMN IF NOT EXISTS is a no-op on a
-- second pass, and the columns are deliberately nullable: pre-P107
-- rows carry NULL by design — the honest history, nothing was
-- assessable for them).
-- P110 (v1.2.18): the pair is to_regclass-GUARDED — the table itself
-- is created far below (the P104 end-of-file entity convention), so
-- an UNGUARDED ALTER is a forward reference that ABORTS a fresh load
-- under the Docker entrypoint's own ON_ERROR_STOP contract (the
-- postgres docker-entrypoint runs every initdb .sql through
-- `psql -v ON_ERROR_STOP=1` under `set -Eeo pipefail`; reproduced
-- live: exit 3 at this line with 30 of 35 objects loaded, the initdb
-- chain dead, the restart loop then SKIPPING initdb on the
-- PG_VERSION-carrying volume — a silently-broken stack). A fresh load
-- skips with a NOTICE; an existing host still gets its ALTERs.
-- ──────────────────────────────────────────────

DO $$
BEGIN
    IF to_regclass('core.pdpa_breach_log') IS NOT NULL THEN
        ALTER TABLE core.pdpa_breach_log
            ADD COLUMN IF NOT EXISTS assessed_notifiable_at TIMESTAMPTZ;
        ALTER TABLE core.pdpa_breach_log
            ADD COLUMN IF NOT EXISTS pdpc_due_at TIMESTAMPTZ;
    ELSE
        RAISE NOTICE 'P107 block skipped: core.pdpa_breach_log not created yet (fresh load — the inline CREATE below carries the pair)';

ALTER TABLE audit.event_log DROP CONSTRAINT chk_event_log_action;
ALTER TABLE audit.event_log ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE',
        'UPDATE',
        'DELETE',
        'APPROVE',
        'VOID',
        'REVERSE',
        'FILE',
        'SEND',
        'RECONCILE',
        'LOGIN',
        'LOGOUT',
        'EXPORT',
        'IMPORT',
        'SETTINGS_CHANGE',
        'PASSWORD_RESET',
        'EMAIL_VERIFIED',
        'ACCOUNT_LOCKED',
        'CONSENT_GRANT',
        'CONSENT_WITHDRAW',
        'DATA_EXPORT',
        'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED',
        'PDPA_BREACH_LOGGED',
        'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED',
        'MFA_DISABLED',
        'MFA_STEP_UP',
        'BREACH_ALERT',
        'MFA_PASSKEY_ADDED',
        'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        'RECOVERY_CODE_USED',
        'IGDS_APPROVAL_DECLARED',
        'IGDS_APPROVAL_WITHDRAWN',
        'MFA_DEVICE_LOCKED',
        'MFA_DEVICE_OPERATOR_UNLOCK'
    ));
