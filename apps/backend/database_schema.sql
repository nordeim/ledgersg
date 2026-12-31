-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║                                                                            ║
-- ║   LEDGERSG — COMPLETE POSTGRESQL 16+ DATABASE SCHEMA                        ║
-- ║   Enterprise-Grade Accounting Software for Singapore SMBs                  ║
-- ║                                                                            ║
-- ║   Version:    1.2.109                                                     ║
-- ║   DB Engine:  PostgreSQL 16+                                               ║
-- ║   Precision:  NUMERIC(19,4) for all monetary values                        ║
-- ║   Encoding:   UTF-8                                                        ║
-- ║   Collation:  en_SG.UTF-8 (Singapore English)                              ║
-- ║                                                                            ║
-- ║   Design Decisions:                                                        ║
-- ║   • Shared-database, shared-schema multi-tenancy with org_id on all tables ║
-- ║   • Row-Level Security (RLS) via session variable app.current_org_id       ║
-- ║   • UUID primary keys (gen_random_uuid(), native PG13+)                    ║
-- ║   • NUMERIC(19,4) for ALL monetary columns (mirrors Python Decimal)        ║
-- ║   • Immutable audit log (append-only, no UPDATE/DELETE grants)             ║
-- ║   • Double-entry integrity enforced via triggers + constraints             ║
-- ║   • Singapore GST tax codes seeded per IRAS classification                 ║
-- ║   • GST F5 Return: the 21-box model (15 primary + LVG/marketplace + IGDS)   ║
-- ║   • Chart of Accounts aligned with SFRS for Small Entities                 ║
-- ║                                                                            ║
-- ║   Execution Order:                                                         ║
-- ║    §0  Prerequisites & Extensions                                          ║
-- ║    §1  Schema Creation                                                     ║
-- ║    §2  Utility Functions (RLS helpers, naming, etc.)                        ║
-- ║    §3  Core Schema (Organisation, Users, Roles, Fiscal Periods)            ║
-- ║    §4  COA Schema (Chart of Accounts)                                      ║
-- ║    §5  GST Schema (Tax Codes, Rates)                                       ║
-- ║    §6  Journal Schema (General Ledger)                                     ║
-- ║    §7  Invoicing Schema (Contacts, Documents, Lines)                       ║
-- ║    §8  Banking Schema (Accounts, Payments, Reconciliation)                 ║
-- ║    §9  Audit Schema (Immutable Event Log)                                  ║
-- ║    §10 Stored Procedures (GST Calc, Journal Validation, F5 Return)         ║
-- ║    §11 Triggers (Audit, Balance Check, Timestamps, Sequences)              ║
-- ║    §12 Row-Level Security Policies                                         ║
-- ║    §13 Indexes (Performance-Critical)                                      ║
-- ║    §14 Seed Data (Tax Codes, Default CoA Template, Currencies)             ║
-- ║    §15 Application Roles & Grants                                          ║
-- ║                                                                            ║
-- ╚══════════════════════════════════════════════════════════════════════════════╝


-- ============================================================================
-- §0  PREREQUISITES & EXTENSIONS
-- ============================================================================
-- Run as superuser (postgres) on a freshly created database.
--
-- CREATE DATABASE ledgersg
--     WITH ENCODING = 'UTF8'
--          LC_COLLATE = 'en_US.UTF-8'
--          LC_CTYPE = 'en_US.UTF-8'
--          TEMPLATE = template0;
--
-- \c ledgersg

-- P236 (v1.2.77, LSG11-L05): fail-closed load path — without this
-- psql's default ON_ERROR_STOP=off CONTINUES past any failing
-- statement (the PG-version guard's own exception aborts only its
-- DO block, and a plain `psql -f` kept loading 11,000+ lines onto an
-- unsupported server). Every repo-documented load path already
-- passes -v ON_ERROR_STOP=1; this header extends the guarantee to
-- the bare `psql -f database_schema.sql` invocation. Harmless to
-- non-psql runners: the line is a psql meta-command the schema's
-- text-pinning tests read as a comment-adjacent line, and the file
-- is only ever EXECUTED by psql (the initdb chain, the SKILL, the
-- DEPLOYMENT guide — the psycopg paths read the file as TEXT, never
-- executing it whole).
\set ON_ERROR_STOP on

-- P332 (the 2026-12-29 audit report 4's S-4 — the P330 incident's own
-- class, closed mechanically): this file opens with DROP SCHEMA …
-- CASCADE ×7 (§1). A load over a database that ALREADY carries the
-- LedgerSG schemas destroys its data. The guard probes pg_tables BEFORE
-- anything else and REFUSES a populated database — ON_ERROR_STOP aborts
-- the load, nothing is touched — unless the operator passes
--   psql -v ledgersg_force_reload=1 -f database_schema.sql
-- (the deliberate reload). Every documented load path is a FRESH
-- database (the setup script, the docker initdb chain, the drill's
-- scratch volumes); the §16/§17/§15c section re-grants are sed-extracted
-- and never execute this head. Gate: tests/security/
-- test_schema_reload_guard_p332.py (a real-PG rehearsal on a scratch
-- database — the sentinel survives the refused load).
-- P334: the flag's VALUE is checked too — the P332 probe asked only
-- whether the variable was DEFINED, so `-v ledgersg_force_reload=0` (or
-- `=false`, the shape a compose default `${LEDGERSG_FORCE_RELOAD:-0}`
-- produces) took the FORCE branch. The nested \if below admits only a
-- truthy value (1/true/yes/on); a non-boolean aborts under
-- ON_ERROR_STOP, the safe direction. Gate:
-- tests/security/test_schema_reload_guard_value_p334.py.
SELECT EXISTS (
    SELECT 1 FROM pg_tables
    WHERE schemaname IN ('core', 'coa', 'gst', 'journal', 'invoicing',
                         'banking', 'audit')
) AS ledger_schema_populated \gset
\if :ledger_schema_populated
    -- P334: "force" means DEFINED and TRUTHY. The P332 probe asked only
    -- whether the variable was defined, so `-v ledgersg_force_reload=0`
    -- (the shape a compose default `${LEDGERSG_FORCE_RELOAD:-0}` produces)
    -- took the force branch and destroyed the populated volume.
    \set ledgersg_force_requested 0
    \if :{?ledgersg_force_reload}
        \if :ledgersg_force_reload
            \set ledgersg_force_requested 1
        \endif
    \endif
    \if :ledgersg_force_requested
        \echo 'LEDGERSG: ledgersg_force_reload is set — reloading OVER a populated database (the DROP SCHEMA block below destroys its data).'
    \else
        \echo 'LEDGERSG: REFUSED — this database already carries the LedgerSG schemas and database_schema.sql opens with DROP SCHEMA ... CASCADE. Load it into a FRESH database, or re-run with -v ledgersg_force_reload=1 to reload deliberately. Nothing was touched.'
        DO $$
        BEGIN
            RAISE EXCEPTION
                'P332 populated-database guard: refusing to DROP a populated database (pass -v ledgersg_force_reload=1 to reload deliberately)';
        END $$;
    \endif
\endif

-- Extensions required
CREATE EXTENSION IF NOT EXISTS "pg_trgm";      -- Trigram search for contact/invoice lookups
CREATE EXTENSION IF NOT EXISTS "btree_gist";    -- GiST index support for exclusion constraints
CREATE EXTENSION IF NOT EXISTS "pgcrypto";      -- Additional crypto functions (optional, UUID is native)

-- Verify PostgreSQL version (must be 16+)
DO $$
BEGIN
    IF current_setting('server_version_num')::int < 160000 THEN
        RAISE EXCEPTION 'LedgerSG requires PostgreSQL 16 or higher. Current version: %',
            current_setting('server_version');
    END IF;
END $$;


-- ============================================================================
-- §1  SCHEMA CREATION
-- ============================================================================
-- Logical separation by domain. All schemas share the same database
-- for cross-schema FK references and transactional integrity.

DROP SCHEMA IF EXISTS audit     CASCADE;
DROP SCHEMA IF EXISTS banking   CASCADE;
DROP SCHEMA IF EXISTS invoicing CASCADE;
DROP SCHEMA IF EXISTS journal   CASCADE;
DROP SCHEMA IF EXISTS gst       CASCADE;
DROP SCHEMA IF EXISTS coa       CASCADE;
DROP SCHEMA IF EXISTS core      CASCADE;

CREATE SCHEMA core;         -- Organisation, users, roles, fiscal periods, settings
CREATE SCHEMA coa;          -- Chart of Accounts
CREATE SCHEMA gst;          -- GST tax codes, rates, returns
CREATE SCHEMA journal;      -- General Ledger (immutable double-entry)
CREATE SCHEMA invoicing;    -- Contacts, sales/purchase invoices, credit/debit notes
CREATE SCHEMA banking;      -- Bank accounts, payments, reconciliation
CREATE SCHEMA audit;        -- Immutable audit trail

COMMENT ON SCHEMA core      IS 'Tenant management: organisations, users, roles, fiscal configuration';
COMMENT ON SCHEMA coa       IS 'Chart of Accounts aligned with Singapore SFRS for Small Entities';
COMMENT ON SCHEMA gst       IS 'GST tax codes, computation, F5/F7 returns, InvoiceNow status';
COMMENT ON SCHEMA journal   IS 'Immutable double-entry general ledger';
COMMENT ON SCHEMA invoicing IS 'Sales & purchase documents: invoices, credit/debit notes, POs, quotes';
COMMENT ON SCHEMA banking   IS 'Bank accounts, payment recording, reconciliation';
COMMENT ON SCHEMA audit     IS 'Append-only audit log for regulatory compliance (5-year IRAS retention)';


-- ============================================================================
-- §2  UTILITY FUNCTIONS
-- ============================================================================

-- ──────────────────────────────────────────────
-- 2a. RLS Helper: Get current org_id from session
-- ──────────────────────────────────────────────
-- Django middleware will SET LOCAL app.current_org_id = '<uuid>' per transaction.
-- This function safely retrieves it, returning NULL if not set (denying all access).

CREATE OR REPLACE FUNCTION core.current_org_id()
RETURNS UUID
LANGUAGE sql
STABLE               -- Same result within a single statement/transaction
PARALLEL SAFE
AS $$
    SELECT NULLIF(current_setting('app.current_org_id', true), '')::UUID
$$;

COMMENT ON FUNCTION core.current_org_id()
    IS 'Returns the org_id set via SET LOCAL app.current_org_id for RLS policies. Returns NULL if unset.';


-- ──────────────────────────────────────────────
-- 2b. RLS Helper: Get current user_id from session
-- ──────────────────────────────────────────────

CREATE OR REPLACE FUNCTION core.current_user_id()
RETURNS UUID
LANGUAGE sql
STABLE
PARALLEL SAFE
AS $$
    SELECT NULLIF(current_setting('app.current_user_id', true), '')::UUID
$$;

COMMENT ON FUNCTION core.current_user_id()
    IS 'Returns the user_id set via SET LOCAL app.current_user_id for audit/RLS. Returns NULL if unset.';


-- ──────────────────────────────────────────────
-- 2c. Updated-at trigger function (reusable)
-- ──────────────────────────────────────────────

CREATE OR REPLACE FUNCTION core.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

COMMENT ON FUNCTION core.set_updated_at()
    IS 'Generic trigger function to auto-set updated_at on row modification.';


-- ============================================================================
-- §3  CORE SCHEMA — Organisation, Users, Roles, Fiscal Periods
-- ============================================================================

-- ──────────────────────────────────────────────
-- 3a. Organisation (Tenant Root)
-- ──────────────────────────────────────────────
-- The central tenant entity. Every business entity in LedgerSG is an organisation.
-- Sole proprietorships, partnerships, LLPs, and Pte Ltds are all modelled here.

CREATE TABLE core.organisation (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name                VARCHAR(255) NOT NULL,
    legal_name          VARCHAR(255),                -- Official registered name (may differ from trading name)
    uen                 VARCHAR(20) UNIQUE,           -- ACRA Unique Entity Number (e.g., 202301234A)
    entity_type         VARCHAR(50) NOT NULL
        CHECK (entity_type IN ('SOLE_PROPRIETORSHIP', 'PARTNERSHIP', 'PRIVATE_LIMITED', 'LIMITED_LIABILITY_PARTNERSHIP', 'PUBLIC_LIMITED', 'NON_PROFIT', 'OTHER')),

    -- GST Configuration
    gst_registered      BOOLEAN NOT NULL DEFAULT FALSE,
    gst_reg_number      VARCHAR(20),                  -- Format: M90312345A (only if gst_registered = TRUE)
    gst_reg_date        DATE,                         -- Effective date of GST registration
    gst_dereg_date      DATE,                         -- P95/A12: end of GST registration — the service guard rejects GST charging after this date
    -- P111 (v1.2.19): the IRAS-assigned prescribed accounting period
    -- offset. NULL = calendar-aligned periods (the default behaviour,
    -- unchanged); 0-11 = the registrant's quarter anchor month-1 (the
    -- IRAS "Changing GST Accounting Periods" doctrine — special
    -- periods can start any month of the year; the offset is an
    -- IRAS assignment, never an operator whim).
    gst_prescribed_offset_months SMALLINT
        CONSTRAINT chk_gst_prescribed_offset CHECK (
            gst_prescribed_offset_months IS NULL
            OR (gst_prescribed_offset_months >= 0 AND gst_prescribed_offset_months <= 11)
        ),
    -- P111 (v1.2.19): the Import GST Deferment Scheme approval (IRAS
    -- e-Tax Guide "GST: Import GST Deferment Scheme"): an IGDS
    -- business declares the deferred import GST + the import value in
    -- the F5's IGDS section (Boxes 18-21); a NON-IGDS filer leaves
    -- those boxes blank ("The form GST F5 Return has fifteen boxes
    -- that you must fill" — the general-filer shape). An IGDS
    -- business is GST-registered by construction.
    igds_approved      BOOLEAN NOT NULL DEFAULT FALSE
        CONSTRAINT chk_igds_requires_gst CHECK (igds_approved = FALSE OR gst_registered = TRUE),
    -- P221 (v1.2.67): the IGDS approval evidence triple (A3-M05/LSG-04)
    igds_approval_reference VARCHAR(100),
    igds_approval_date     DATE,
    igds_attestation_text  VARCHAR(500),
    gst_scheme          VARCHAR(30) DEFAULT 'STANDARD'
        CHECK (gst_scheme IN ('standard', 'cash', 'margin', 'STANDARD', 'CASH', 'MARGIN')),  -- Accounting basis for GST
    gst_filing_frequency VARCHAR(15) NOT NULL DEFAULT 'QUARTERLY'
        CHECK (gst_filing_frequency IN ('monthly', 'quarterly', 'semi_annual', 'MONTHLY', 'QUARTERLY', 'SEMI_ANNUAL')),

    -- InvoiceNow / Peppol Configuration (P106: the SGUEN-prefixed IMDA form)
    peppol_participant_id VARCHAR(64),                -- Peppol network identifier (e.g., 0195:SGUEN202301234A)
    peppol_scheme_id    VARCHAR(10) DEFAULT '0195',   -- 0195 = Singapore UEN scheme
    invoicenow_enabled  BOOLEAN NOT NULL DEFAULT FALSE,
    invoicenow_ap_id    VARCHAR(100),                 -- Access Point provider identifier

    -- Financial Year Configuration
    fy_start_month      SMALLINT NOT NULL DEFAULT 1   -- 1=Jan, 4=Apr, 7=Jul, etc.
        CHECK (fy_start_month BETWEEN 1 AND 12),

    -- Base Currency & Locale
    base_currency       CHAR(3) NOT NULL DEFAULT 'SGD',
    timezone            VARCHAR(50) NOT NULL DEFAULT 'Asia/Singapore',
    date_format         VARCHAR(20) NOT NULL DEFAULT 'DD/MM/YYYY',

    -- Business Address
    address_line_1      VARCHAR(255),
    address_line_2      VARCHAR(255),
    city                VARCHAR(100),
    state               VARCHAR(100),
    postal_code         VARCHAR(10),
    country             CHAR(2) NOT NULL DEFAULT 'SG',

    -- Contact
    phone               VARCHAR(30),
    email               VARCHAR(255),
    contact_email       VARCHAR(255),
    contact_phone       VARCHAR(50),
    website             VARCHAR(255),

    -- Logo / Branding (path to S3/MinIO object)
    logo_url            VARCHAR(500),

    -- Lifecycle
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,
    deleted_by          UUID,

    -- Constraint: GST fields must be populated if GST-registered
    CONSTRAINT chk_gst_consistency CHECK (
        (gst_registered = FALSE)
        OR
        (gst_registered = TRUE AND gst_reg_number IS NOT NULL AND gst_reg_date IS NOT NULL)
    )
);

COMMENT ON TABLE core.organisation
    IS 'Root tenant entity. Each business in LedgerSG is an organisation with isolated data.';
COMMENT ON COLUMN core.organisation.uen
    IS 'ACRA Unique Entity Number — primary business identifier in Singapore.';
COMMENT ON COLUMN core.organisation.gst_scheme
    IS 'GST accounting method: standard (accrual), cash (payment basis), margin (second-hand goods).';
COMMENT ON COLUMN core.organisation.peppol_participant_id
    IS 'Peppol network ID for InvoiceNow. Format: schemeID:identifier (e.g., 0195:202301234A).';

CREATE TRIGGER trg_organisation_updated_at
BEFORE UPDATE ON core.organisation
FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

-- ============================================
-- ORGANISATION PEPPOL FIELD EXTENSIONS
-- Added: 2026-03-08
-- ============================================

-- P95/A12 (v1.2.6): the GST deregistration date — the dead guard at
-- document_service.py (a getattr on a column that never existed) goes
-- live with this column.
ALTER TABLE core.organisation
ADD COLUMN IF NOT EXISTS gst_dereg_date DATE;
COMMENT ON COLUMN core.organisation.gst_dereg_date
    IS 'End of GST registration; charging GST on documents dated after this is rejected.';

ALTER TABLE core.organisation
ADD COLUMN IF NOT EXISTS access_point_provider VARCHAR(100) DEFAULT '',
ADD COLUMN IF NOT EXISTS access_point_api_url VARCHAR(500),
ADD COLUMN IF NOT EXISTS access_point_api_key VARCHAR(255),
ADD COLUMN IF NOT EXISTS access_point_client_id VARCHAR(100),
ADD COLUMN IF NOT EXISTS auto_transmit BOOLEAN DEFAULT FALSE,
ADD COLUMN IF NOT EXISTS transmission_retry_attempts SMALLINT DEFAULT 3;


COMMENT ON COLUMN core.organisation.access_point_provider IS 'IMDA-accredited Access Point provider';
COMMENT ON COLUMN core.organisation.access_point_api_url IS 'AP provider API endpoint URL';
COMMENT ON COLUMN core.organisation.access_point_api_key IS 'AP provider API key (should be encrypted at application level)';

-- ──────────────────────────────────────────────
-- 3b. App User (Authentication & Identity)
-- ──────────────────────────────────────────────
-- Represents a human user of the system. Linked to orgs via user_organisation.
-- Password hashing is handled by Django (not stored here as raw text).

CREATE TABLE core.app_user (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email               VARCHAR(255) NOT NULL UNIQUE,
    password            VARCHAR(128) NOT NULL,            -- Django hashed password
    full_name           VARCHAR(150) NOT NULL,
    phone               VARCHAR(30),
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    is_staff            BOOLEAN NOT NULL DEFAULT FALSE,   -- For admin access
    is_superuser        BOOLEAN NOT NULL DEFAULT FALSE,   -- For platform-level admin
    last_login          TIMESTAMPTZ,                      -- Standard Django field
    date_joined         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    password_changed_at TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,
    -- P101/A14 (v1.2.10): the account-security state — the lockout pair
    -- (the consecutive-failure counter and the lock expiry the login
    -- gate consults) and the email-verification stamp (NULL until the
    -- user proves control of the mailbox via the verification token).
    failed_login_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until         TIMESTAMPTZ,
    email_verified_at    TIMESTAMPTZ,
    -- P229 (V10, v1.2.72): the access-revocation cutoff — the resource-
    -- layer check (CORSJWTAuthentication.get_user) refuses an access
    -- token whose iat (int epoch seconds) names a second STRICTLY
    -- before the whole second of this instant (floored; a same-second mint
    -- survives — the JWT iat claim carries whole seconds, the residual
    -- window shrinks from the TTL to under one second; a missing iat
    -- claim is refused outright — SimpleJWT always sets it). The epoch
    -- default means every pre-rung token passes; the stamp is opt-in
    -- per security event (_blacklist_all_user_tokens: the MFA
    -- arm/disarm, the password change, the email-token reset — the
    -- logout-everywhere family; the per-session revoke_session rider
    -- stays TTL-riding, REGISTERED).
    access_revoked_before TIMESTAMPTZ NOT NULL DEFAULT '1970-01-01 00:00:00+00'
);

COMMENT ON TABLE core.app_user
    IS 'Application user identity. Password hash managed by Django auth system.';

CREATE TRIGGER trg_app_user_updated_at
    BEFORE UPDATE ON core.app_user
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

-- ──────────────────────────────────────────────
-- P101/A14 (v1.2.10): the existing-database upgrade path for the three
-- account-security columns (fresh installs get them inline in the
-- CREATE TABLE above). Idempotent by ADD COLUMN IF NOT EXISTS.
-- ──────────────────────────────────────────────
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS failed_login_attempts INTEGER NOT NULL DEFAULT 0;
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS locked_until TIMESTAMPTZ;
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS email_verified_at TIMESTAMPTZ;


-- ──────────────────────────────────────────────
-- 3c. Role (Organisation-Level Permissions)
-- ──────────────────────────────────────────────

CREATE TABLE core.role (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID REFERENCES core.organisation(id) ON DELETE CASCADE,  -- NULL for system roles
    name                VARCHAR(50) NOT NULL,
    description         TEXT,
    -- Granular permission flags
    can_manage_org      BOOLEAN NOT NULL DEFAULT FALSE,  -- Edit org settings, invite users
    can_manage_users    BOOLEAN NOT NULL DEFAULT FALSE,  -- Assign roles
    can_manage_coa      BOOLEAN NOT NULL DEFAULT FALSE,  -- Edit chart of accounts
    can_create_invoices BOOLEAN NOT NULL DEFAULT FALSE,  -- Create/edit draft invoices
    can_approve_invoices BOOLEAN NOT NULL DEFAULT FALSE, -- Approve invoices (creates journal entry)
    can_void_invoices   BOOLEAN NOT NULL DEFAULT FALSE,  -- Void approved invoices
    can_create_journals BOOLEAN NOT NULL DEFAULT FALSE,  -- Manual journal entries
    can_manage_banking  BOOLEAN NOT NULL DEFAULT FALSE,  -- Bank accounts, reconciliation
    can_file_gst        BOOLEAN NOT NULL DEFAULT FALSE,  -- GST returns
    can_view_reports    BOOLEAN NOT NULL DEFAULT FALSE,  -- Financial reports
    can_export_data     BOOLEAN NOT NULL DEFAULT FALSE,  -- Data export/download
    -- P102/M-03 (v1.2.11): the PDPA masking flag — the read-scoped
    -- control over contact PII (email/phone/fax). FALSE for the Viewer
    -- system role (the read-only reports role never needs the
    -- communication channels); TRUE for every other system seed.
    can_view_contact_pii BOOLEAN NOT NULL DEFAULT TRUE,  -- Unmasked contact email/phone/fax
    is_system           BOOLEAN NOT NULL DEFAULT FALSE,  -- System-defined (cannot be deleted)
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,
    UNIQUE(org_id, name)
);

COMMENT ON TABLE core.role
    IS 'Permission roles assignable to users within an organisation context.';


-- ──────────────────────────────────────────────
-- 3d. User ↔ Organisation (Many-to-Many with Role)
-- ──────────────────────────────────────────────
-- A user can belong to multiple organisations (e.g., accountant managing multiple clients).
-- Each membership carries a role defining permissions within that org.

CREATE TABLE core.user_organisation (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    role_id             UUID NOT NULL REFERENCES core.role(id) ON DELETE RESTRICT,
    is_default          BOOLEAN NOT NULL DEFAULT FALSE,  -- Default org for this user on login
    invited_at          TIMESTAMPTZ,
    invited_by          UUID REFERENCES core.app_user(id),
    accepted_at         TIMESTAMPTZ,
    accepted_by         UUID REFERENCES core.app_user(id),
    revoked_at          TIMESTAMPTZ,
    revoked_by          UUID REFERENCES core.app_user(id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,
    UNIQUE(user_id, org_id)
);

COMMENT ON TABLE core.user_organisation
    IS 'Links users to organisations with a role. One user can serve multiple orgs.';


-- ──────────────────────────────────────────────
-- 3e. Fiscal Year
-- ──────────────────────────────────────────────
-- Singapore businesses can have any financial year-end (e.g., Dec 31, Mar 31).
-- Each fiscal year has 12 periods + optional period 13 for adjustments.

CREATE TABLE core.fiscal_year (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    label               VARCHAR(30) NOT NULL,            -- e.g., 'FY2025', 'FY2025/26'
    start_date          DATE NOT NULL,
    end_date            DATE NOT NULL,
    is_closed           BOOLEAN NOT NULL DEFAULT FALSE,  -- Once closed, no new entries allowed
    is_locked           BOOLEAN NOT NULL DEFAULT FALSE,  -- Locked for editing but not yet closed
    closed_at           TIMESTAMPTZ,
    closed_by           UUID REFERENCES core.app_user(id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,

    CONSTRAINT chk_fy_dates CHECK (end_date > start_date),
    CONSTRAINT chk_fy_max_duration CHECK (end_date <= start_date + INTERVAL '18 months'),
    UNIQUE(org_id, label),
    UNIQUE(org_id, start_date)  -- Prevent overlapping fiscal years
);

COMMENT ON TABLE core.fiscal_year
    IS 'Fiscal years per organisation. Singapore allows any FY end date.';


-- ──────────────────────────────────────────────
-- 3f. Fiscal Period (Months within a Fiscal Year)
-- ──────────────────────────────────────────────

CREATE TABLE core.fiscal_period (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fiscal_year_id      UUID NOT NULL REFERENCES core.fiscal_year(id) ON DELETE CASCADE,
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    period_number       SMALLINT NOT NULL,                -- 1-12 (or 13 for adjustment period)
    label               VARCHAR(50),                       -- e.g., 'Jan 2024'
    start_date          DATE NOT NULL,
    end_date            DATE NOT NULL,
    is_open             BOOLEAN NOT NULL DEFAULT TRUE,    -- Only open periods accept entries
    is_adjustment       BOOLEAN NOT NULL DEFAULT FALSE,   -- Period 13: year-end adjustments only

    -- Locking / Closing Audit Trail
    locked_at           TIMESTAMPTZ,                      -- When period was locked (preliminary close)
    locked_by           UUID REFERENCES core.app_user(id),
    closed_at           TIMESTAMPTZ,                      -- When period was finally closed
    closed_by           UUID REFERENCES core.app_user(id),

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,

    CONSTRAINT chk_period_number CHECK (period_number BETWEEN 1 AND 13),
    CONSTRAINT chk_period_dates CHECK (end_date >= start_date),
    UNIQUE(fiscal_year_id, period_number),
    UNIQUE(org_id, start_date, end_date)
);

COMMENT ON TABLE core.fiscal_period
    IS 'Monthly periods within a fiscal year. Period 13 is for year-end adjustments.';
COMMENT ON COLUMN core.fiscal_period.locked_at
    IS 'Timestamp when the period was locked for editing (preliminary close).';
COMMENT ON COLUMN core.fiscal_period.locked_by
    IS 'User who locked the period.';
COMMENT ON COLUMN core.fiscal_period.closed_at
    IS 'Timestamp when the period was finally closed.';
COMMENT ON COLUMN core.fiscal_period.closed_by
    IS 'User who performed the final period close.';


-- ──────────────────────────────────────────────
-- 3g. Currency (Reference Table)
-- ──────────────────────────────────────────────

CREATE TABLE core.currency (
    code                CHAR(3) PRIMARY KEY,              -- ISO 4217 (SGD, USD, MYR, etc.)
    name                VARCHAR(100) NOT NULL,
    symbol              VARCHAR(5) NOT NULL,
    decimal_places      SMALLINT NOT NULL DEFAULT 2,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE
);

COMMENT ON TABLE core.currency
    IS 'ISO 4217 currency reference. SGD is the base for all Singapore reporting.';


-- ──────────────────────────────────────────────
-- 3h. Exchange Rate (Daily Rates for Multi-Currency)
-- ──────────────────────────────────────────────
-- IRAS requires consistent rate source. We store rates relative to SGD.
-- Rate = 1 unit of foreign currency in SGD (e.g., 1 USD = 1.3500 SGD)

CREATE TABLE core.exchange_rate (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    currency_code       CHAR(3) NOT NULL REFERENCES core.currency(code),
    rate_date           DATE NOT NULL,
    rate                NUMERIC(12,6) NOT NULL,           -- 1 foreign unit = X SGD
    source              VARCHAR(50) DEFAULT 'manual',     -- 'manual', 'mas', 'oanda', etc.
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_rate_positive CHECK (rate > 0),
    UNIQUE(org_id, currency_code, rate_date)
);

COMMENT ON TABLE core.exchange_rate
    IS 'Daily exchange rates per org. IRAS requires consistent rate source per invoice date.';
COMMENT ON COLUMN core.exchange_rate.rate
    IS '1 unit of foreign currency = X SGD. E.g., 1 USD = 1.3500 SGD → rate = 1.350000';


-- ──────────────────────────────────────────────
-- 3i. Document Sequence (Auto-Numbering)
-- ──────────────────────────────────────────────
-- Each org + document type gets an independent sequence counter.
-- Uses SELECT ... FOR UPDATE to guarantee gap-free sequential numbering.

CREATE TABLE core.document_sequence (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    document_type       VARCHAR(30) NOT NULL,              -- e.g., 'SALES_INVOICE', 'PURCHASE_INVOICE'
    prefix              VARCHAR(20) NOT NULL DEFAULT '',   -- e.g., 'INV-', 'PO-', 'CN-'
    next_number         BIGINT NOT NULL DEFAULT 1,
    padding             SMALLINT NOT NULL DEFAULT 5,       -- Zero-pad width (e.g., 5 → 00001)
    fiscal_year_reset   BOOLEAN NOT NULL DEFAULT FALSE,    -- Reset numbering each FY?
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_next_number_positive CHECK (next_number > 0),
    UNIQUE(org_id, document_type)
);

COMMENT ON TABLE core.document_sequence
    IS 'Auto-numbering sequences per org per document type. Thread-safe via row-level locking.';

CREATE TRIGGER trg_document_sequence_updated_at
    BEFORE UPDATE ON core.document_sequence
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();


-- ──────────────────────────────────────────────
-- 3j. Organisation Settings (Key-Value Config)
-- ──────────────────────────────────────────────
-- Flexible settings store for org-level configuration that doesn't
-- warrant its own column on the organisation table.

CREATE TABLE core.organisation_setting (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    setting_key         VARCHAR(100) NOT NULL,
    setting_value       JSONB NOT NULL DEFAULT '{}',
    description         TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE(org_id, setting_key)
);

COMMENT ON TABLE core.organisation_setting
    IS 'Key-value settings per org (e.g., invoice footer text, default payment terms).';

CREATE TRIGGER trg_org_setting_updated_at
    BEFORE UPDATE ON core.organisation_setting
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();


-- ──────────────────────────────────────────────
-- 3k. Post-Creation Constraints (Circular Refs)
-- ──────────────────────────────────────────────

ALTER TABLE core.organisation
    ADD CONSTRAINT fk_organisation_deleted_by
    FOREIGN KEY (deleted_by) REFERENCES core.app_user(id);


-- ============================================================================
-- §4  COA SCHEMA — Chart of Accounts
-- ============================================================================
-- Aligned with Singapore SFRS for Small Entities structure.
-- Hierarchical via parent_id self-reference.

-- ──────────────────────────────────────────────
-- 4a. Account Type (Classification)
-- ──────────────────────────────────────────────

CREATE TABLE coa.account_type (
    id                  SMALLINT PRIMARY KEY,
    code                VARCHAR(20) NOT NULL UNIQUE,      -- 'ASSET', 'LIABILITY', etc.
    name                VARCHAR(50) NOT NULL,
    normal_balance      VARCHAR(6) NOT NULL
        CHECK (normal_balance IN ('DEBIT', 'CREDIT')),
    classification      VARCHAR(20) NOT NULL
        CHECK (classification IN ('BALANCE_SHEET', 'INCOME_STATEMENT')),
    display_order       SMALLINT NOT NULL,
    is_debit_positive   BOOLEAN NOT NULL                  -- TRUE for Assets/Expenses, FALSE for Liabilities/Equity/Revenue
);

COMMENT ON TABLE coa.account_type
    IS 'Fixed classification of account types. System-defined, not org-specific.';


-- ──────────────────────────────────────────────
-- 4b. Account Sub-Type (Granular Classification)
-- ──────────────────────────────────────────────

CREATE TABLE coa.account_sub_type (
    id                  SMALLINT PRIMARY KEY,
    account_type_id     SMALLINT NOT NULL REFERENCES coa.account_type(id),
    code                VARCHAR(30) NOT NULL UNIQUE,
    name                VARCHAR(80) NOT NULL,
    description         TEXT,
    display_order       SMALLINT NOT NULL
);

COMMENT ON TABLE coa.account_sub_type
    IS 'Sub-classification (e.g., Current Asset, Fixed Asset, Current Liability). System-defined.';


-- ──────────────────────────────────────────────
-- 4c. Account (The Chart of Accounts Itself)
-- ──────────────────────────────────────────────

CREATE TABLE coa.account (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    code                VARCHAR(10) NOT NULL,              -- Hierarchical code: '1000', '1100', '4000'
    name                VARCHAR(150) NOT NULL,
    account_type        VARCHAR(50),                       -- Added for model alignment
    description         TEXT,
    account_type_id     SMALLINT REFERENCES coa.account_type(id),
    account_sub_type_id SMALLINT REFERENCES coa.account_sub_type(id),
    parent_id           UUID REFERENCES coa.account(id),  -- Self-reference for hierarchy
    currency            CHAR(3) NOT NULL DEFAULT 'SGD' REFERENCES core.currency(code),
    tax_code_default    VARCHAR(10),                       -- Default GST tax code for this account

    -- Flags
    is_system           BOOLEAN NOT NULL DEFAULT FALSE,    -- Locked system accounts (GST Output, Retained Earnings)
    is_header           BOOLEAN NOT NULL DEFAULT FALSE,    -- Header/group account (cannot post to directly)
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    is_bank             BOOLEAN NOT NULL DEFAULT FALSE,    -- Links to a bank account in banking schema
    is_control          BOOLEAN NOT NULL DEFAULT FALSE,    -- AR/AP control accounts (system-managed)

    -- Tracking
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,

    -- Constraints
    CONSTRAINT uq_account_org_code UNIQUE(org_id, code),
    CONSTRAINT chk_code_format CHECK (code ~ '^[0-9]{3,10}$'),  -- Numeric codes only
    CONSTRAINT chk_no_post_to_header CHECK (
        -- Header accounts cannot be control or bank accounts
        (is_header = FALSE) OR (is_header = TRUE AND is_bank = FALSE AND is_control = FALSE)
    )
);

COMMENT ON TABLE coa.account
    IS 'Chart of Accounts per organisation. Aligned with SFRS for Small Entities classifications.';
COMMENT ON COLUMN coa.account.is_system
    IS 'System-defined accounts (e.g., GST Output, GST Input, Retained Earnings) cannot be deleted.';
COMMENT ON COLUMN coa.account.is_control
    IS 'Control accounts (AR, AP) receive postings only from sub-ledger documents, not manual journals.';
COMMENT ON COLUMN coa.account.tax_code_default
    IS 'Default tax code auto-populated when this account is selected on an invoice line.';

CREATE TRIGGER trg_account_updated_at
    BEFORE UPDATE ON coa.account
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();


-- ============================================================================
-- §5  GST SCHEMA — Tax Codes, Rates, Returns
-- ============================================================================

-- ──────────────────────────────────────────────
-- 5a. Tax Code
-- ──────────────────────────────────────────────
-- Singapore IRAS-classified GST tax codes.
-- Supports rate history via effective_from/effective_to for rate change compliance.

CREATE TABLE gst.tax_code (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID REFERENCES core.organisation(id) ON DELETE CASCADE, -- NULL for global system codes
    code                VARCHAR(10) NOT NULL,
    name                VARCHAR(150),                      -- Added for model alignment
    description         VARCHAR(150) NOT NULL,
    rate                NUMERIC(5,4) NOT NULL,             -- 0.0900 for 9%, 0.0000 for 0%
    is_gst_charged      BOOLEAN NOT NULL DEFAULT TRUE,     -- Added for model alignment
    is_input            BOOLEAN NOT NULL DEFAULT FALSE,    -- TRUE = purchase tax code
    is_output           BOOLEAN NOT NULL DEFAULT FALSE,    -- TRUE = sales tax code
    is_claimable        BOOLEAN NOT NULL DEFAULT TRUE,     -- FALSE for blocked input tax (BL)
    is_reverse_charge   BOOLEAN NOT NULL DEFAULT FALSE,    -- TRUE for reverse charge (RS)
    -- P109 (v1.2.17): residual input tax — IRAS e-Tax Guide "GST: Partial
    -- Exemption and Input Tax Recovery" para 2.4: input tax that cannot be
    -- directly identified as incurred in the making of either taxable or
    -- exempt supplies; apportioned by the standard method (the rate lives
    -- on gst.return). A residual code is is_claimable = FALSE (fail-closed:
    -- no attribution, no claim) and carries f5_purchase_box = 5 (residual
    -- purchases BELONG in Box 5 — the TX-E contrast, P108).
    is_residual_input_tax BOOLEAN NOT NULL DEFAULT FALSE,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    effective_from      DATE NOT NULL DEFAULT '2024-01-01',
    effective_to        DATE,                               -- NULL = currently active

    -- GST F5 Return mapping
    -- Which box(es) this tax code contributes to
    f5_supply_box       SMALLINT,                          -- Box 1, 2, or 3 (for output codes)
    f5_purchase_box     SMALLINT,                          -- Box 5 (for input codes)
    f5_tax_box          SMALLINT,                          -- Box 6 (output tax) or Box 7 (input tax)

    display_order       SMALLINT NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ,

    CONSTRAINT chk_rate_range CHECK (rate >= 0 AND rate <= 1),
    CONSTRAINT chk_io_flag CHECK (
        -- A tax code must be input, output, or both — but not neither (except for 'NA')
        is_input = TRUE OR is_output = TRUE OR code = 'NA'
    ),
    -- Unique code per effective period (allows historical rates)
    UNIQUE(org_id, code, effective_from)
);

COMMENT ON COLUMN gst.tax_code.is_residual_input_tax
    IS 'P109 (v1.2.17): TRUE for residual (mixed-use) input-tax codes (the TX-RE split) — the GST is apportioned between taxable and exempt supplies by the standard method (taxable/total supplies, the whole percent) at return compute, never claimed by code. Fail-closed: without an attribution the code never claims Box 7.';

COMMENT ON TABLE gst.tax_code
    IS 'IRAS-classified GST tax codes with rate history. Supports 9% rate and future changes.';
COMMENT ON COLUMN gst.tax_code.f5_supply_box
    IS 'Maps to GST F5 supply boxes: 1=Standard-Rated, 2=Zero-Rated, 3=Exempt.';
COMMENT ON COLUMN gst.tax_code.f5_purchase_box
    IS 'Maps to GST F5 Box 5: Total value of taxable purchases.';
COMMENT ON COLUMN gst.tax_code.f5_tax_box
    IS 'Maps to Box 6 (output tax) or Box 7 (claimable input tax) on GST F5.';


-- ──────────────────────────────────────────────
-- 5b. GST Return (GST F5 / F7 / F8)
-- ──────────────────────────────────────────────
-- Stores computed GST return data aligned with IRAS GST F5 form structure.
-- All 21 boxes modelled as separate NUMERIC(19,4) columns (the 15 primary
-- F5 boxes + the LVG/marketplace and IGDS sections — the P111 doctrine).

CREATE TABLE gst.return (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    return_type         VARCHAR(5) NOT NULL DEFAULT 'F5'
        CHECK (return_type IN ('F5', 'F7', 'F8')),
    period_start        DATE NOT NULL,
    period_end          DATE NOT NULL,
    filing_due_date     DATE NOT NULL,

    -- ═══════════════════════════════════════════
    -- GST F5 Boxes (per IRAS specification)
    -- All values in SGD, NUMERIC(19,4) precision
    -- ═══════════════════════════════════════════

    -- SUPPLIES
    box1_std_rated_supplies         NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Standard-rated supplies (excl. GST)
    box2_zero_rated_supplies        NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Zero-rated supplies
    box3_exempt_supplies            NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Exempt supplies
    box4_total_supplies             NUMERIC(19,4) NOT NULL DEFAULT 0,  -- = Box 1 + 2 + 3 (auto-computed)

    -- PURCHASES
    box5_total_taxable_purchases    NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Total taxable purchases

    -- TAX
    box6_output_tax                 NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Output tax due (9% of Box 1)
    box7_input_tax_claimable        NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Input tax claimable
    box8_net_gst                    NUMERIC(19,4) NOT NULL DEFAULT 0,  -- = Box 6 - Box 7 (payable if +ve)

    -- SCHEMES (for eligible businesses)
    box9_imports_under_schemes      NUMERIC(19,4) NOT NULL DEFAULT 0,  -- MES/3PL/etc.
    box10_tourist_refund            NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Tourist refund scheme
    box11_bad_debt_relief           NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Bad debt relief claimed
    box12_pre_reg_input_tax         NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Pre-registration input tax

    -- REVENUE
    box13_total_revenue             NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Total revenue for the period

    -- REVERSE CHARGE
    box14_reverse_charge_supplies   NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Value of RC supplies
    box15_electronic_marketplace    NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Marketplace digital services

    -- P99/A11 (v1.2.8): the current IRAS F5 form's Boxes 16-21 — the
    -- low-value-goods / imported-goods half the pre-P99 schema omitted.
    -- 16/17/19/21 are MANUAL boxes (captured at filing with override
    -- evidence — no computed source exists for them in the subledger);
    -- 18/20 are DERIVED server-side exactly like box4/box8.
    box16_lvg_marketplace           NUMERIC(19,4) NOT NULL DEFAULT 0,  -- LVG supplied as redeliverer/marketplace operator (value)
    box17_lvg_own_supply            NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Filer's own imported LVG supplies (value)
    box18_net_gst_copy              NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Net GST per Box 8 (auto-computed)
    box19_deferred_import_gst       NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Deferred import GST payable (manual)
    box20_total_tax                 NUMERIC(19,4) NOT NULL DEFAULT 0,  -- = Box 18 + Box 19 (auto-computed)
    box21_imports_under_scheme      NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Value of goods imported under the scheme (manual)

    -- P109 (v1.2.17): the partial-exemption apportionment block — the
    -- stored workings the 2026-12-06 audits' M-02 asked for. Statutory
    -- basis: IRAS e-Tax Guide "GST: Partial Exemption and Input Tax
    -- Recovery" — residual input tax (para 2.4) apportioned by the
    -- standard method (Value of taxable supplies / Value of total
    -- supplies), the ratio "rounded off to the nearest whole number"
    -- (para 7.2); the De Minimis rule (reg 28, para 3.2): exempt
    -- supplies ≤ an average of $40,000 a month AND ≤ 5% of total
    -- taxable+exempt supplies → all input tax claimable (the flag
    -- DISCLOSES, never auto-claims — the longer-period test and the
    -- reg 26/27 exclusions are operator determinations).
    residual_input_tax              NUMERIC(19,4) NOT NULL DEFAULT 0,  -- The period's residual-code GST pool (the two-truths raw figure)
    apportionment_rate              SMALLINT,                          -- The standard-method recovery rate: the WHOLE percent (IRAS para 7.2). NULL = no supplies, no basis (fail-closed)
    apportioned_input_tax           NUMERIC(19,4) NOT NULL DEFAULT 0,  -- residual × rate/100 — the claimable portion feeding Box 7
    de_minimis_satisfied            BOOLEAN NOT NULL DEFAULT FALSE,     -- The reg-28 flag (disclosure only)
    legacy_fallback_rows           INTEGER NOT NULL DEFAULT 0,        -- P120: unstamped rows read via the transaction-currency fallback (disclosure only)
    -- P183 (v1.2.49, audit 2's H-03 / audit 1's AUD-06 — ADR-P183):
    -- Box 13's basis moved to the P&L (the GL journal read on
    -- REVENUE-typed accounts); the pre-P183 document-sum survives as
    -- the disclosed reconciliation basis + the variance (the P120
    -- legacy_fallback_rows disclosure pattern).
    box13_document_basis    NUMERIC(19,4) NOT NULL DEFAULT 0,  -- The pre-P183 document-sum basis (the sales-side supply-box aggregation — the disclosed reconciliation figure)
    box13_gl_variance       NUMERIC(19,4) NOT NULL DEFAULT 0,  -- box13_total_revenue − box13_document_basis (the disclosed divergence: journal-only revenue, non-REVENUE document lines, the tax-point/entry-date window difference)
    -- P228 (W1, v1.2.71): the STORED out-of-scope figure — the compute-side
    -- OOS accumulation, persisted (the legacy_fallback_rows precedent).
    -- The P227 read-time derivation (OOS = GL − basis − variance) was FALSE
    -- on legacy pre-P183 rows (the v1.2.49 rung added the basis/variance
    -- pair as DEFAULT 0 with no backfill — a legacy row derived its ENTIRE
    -- revenue as out-of-scope); a legacy row and a computed pure-OS row are
    -- stored-shape-identical, so only the compute can know, and only if it
    -- persists. Legacy rows keep DEFAULT 0 (the honest never-computed
    -- posture); computed rows disclose the true figure.
    box13_out_of_scope      NUMERIC(19,4) NOT NULL DEFAULT 0,  -- The out-of-scope supplies figure (SALES-side, no F5 supply box — the P226 LSG10-L03 reconciling item, stored at compute)

    -- STATUS & AUDIT
    status              VARCHAR(20) NOT NULL DEFAULT 'DRAFT'
        -- P232 (v1.2.74): 'EXPIRED' joins the set — the F7 request
        -- tombstone (IRAS: an unfiled request is deleted after its
        -- 14-day window; the tombstone preserves the revision history
        -- the statutory-record doctrine demands — never a DELETE).
        CHECK (status IN ('DRAFT', 'COMPUTED', 'REVIEWED', 'FILED', 'AMENDED', 'EXPIRED')),
    computed_at         TIMESTAMPTZ,
    reviewed_at         TIMESTAMPTZ,
    reviewed_by         UUID REFERENCES core.app_user(id),
    filed_at            TIMESTAMPTZ,
    filed_by            UUID REFERENCES core.app_user(id),
    iras_confirmation   VARCHAR(50),                       -- IRAS acknowledgement number
    -- P231 (v1.2.73): the F7 supersession lineage — the amendment-
    -- request lifecycle's own triple (LSG9-M03; ADR-P231). The
    -- successor-owned link keeps the statutory source row immutable
    -- post-filing; NULL = a pre-rung row (the honest legacy state).
    -- P232 (v1.2.74): the inline REFERENCES is GONE — the named
    -- DO-block FK below (fk_gst_return_source_return, ON DELETE SET NULL)
    -- is the sole constraint (a fresh install previously landed a
    -- duplicate auto-named NO-ACTION FK beside the named one).
    source_return_id    UUID,                              -- the FILED record this F7 corrects (F5/F7/F8 — the period's latest filing)
    requested_at        TIMESTAMPTZ,                       -- the F7 request's own clock anchor (the 14-day window runs from the request)
    revision_no         INTEGER,                           -- the period's F7 amendment sequence (1-based, stamped under the source row lock)
    -- P149 (v1.2.38): the payment rung (audit 1's M-10 / audit report
    -- _3's F-13, the registered completion) — the settlement evidence
    -- on the FILED statutory record; one-shot (NULL = unpaid), the
    -- lifecycle status is NEVER mutated by a payment.
    paid_at             TIMESTAMPTZ,
    payment_amount      NUMERIC(19,4),
    payment_reference   VARCHAR(100),
    -- P282 (v1.2.96): the statutory retention floor (LSG26-M05's
    -- ledger-families arm) — retention_until is DERIVED by the
    -- trg_return_retention_floor trigger (period_end + 5 years, the
    -- IRAS record-keeping doctrine; never a writable value);
    -- legal_hold is the owner's hold (blocks even a past-floor
    -- purge until released).
    retention_until     DATE,
    legal_hold          BOOLEAN NOT NULL DEFAULT FALSE,
    notes               TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_return_dates CHECK (period_end > period_start),
    CONSTRAINT chk_box4_total CHECK (
        status = 'DRAFT' OR box4_total_supplies = box1_std_rated_supplies + box2_zero_rated_supplies + box3_exempt_supplies
    ),
    CONSTRAINT chk_box8_net CHECK (
        status = 'DRAFT' OR box8_net_gst = box6_output_tax - box7_input_tax_claimable
    ),
    -- P99/A11 (v1.2.8): the derived-box identities for the F5 form's
    -- Boxes 18/20 — same status-gated discipline as box4/box8 above.
    -- P111 (v1.2.19): the IGDS-aware pair — Boxes 18-21 are the IGDS
    -- section of the F5 (the e-Tax Guide's Appendix D); a NON-IGDS
    -- filer's return leaves them blank (the fifteen-box general shape,
    -- all four at zero), an IGDS filer's return carries the identities.
    -- The org's igds_approved flag lives on core.organisation (out of
    -- this table's CHECK scope), so the constraint accepts EITHER the
    -- derived identity (the IGDS shape) OR the all-zero blank (the
    -- non-IGDS shape); the service layer gates which shape applies and
    -- the REVIEWED-gated box override stays the operator's escape hatch.
    CONSTRAINT chk_box18_net CHECK (
        status = 'DRAFT'
        OR box18_net_gst_copy = box8_net_gst
        OR (box18_net_gst_copy = 0 AND box20_total_tax = 0 AND box19_deferred_import_gst = 0)
    ),
    CONSTRAINT chk_box20_total CHECK (
        status = 'DRAFT'
        OR box20_total_tax = box18_net_gst_copy + box19_deferred_import_gst
        OR (box18_net_gst_copy = 0 AND box20_total_tax = 0 AND box19_deferred_import_gst = 0)
    ),
    -- P109 (v1.2.17): the recovery rate is the whole percent (IRAS
    -- para 7.2 — "rounded off to the nearest whole number")
    CONSTRAINT chk_apportionment_rate CHECK (
        apportionment_rate IS NULL OR (apportionment_rate >= 0 AND apportionment_rate <= 100)
    )
);

-- P231 (v1.2.73): the unique-constraint SPLIT (LSG9-M03 — the F7
-- supersession redesign). The pre-P231 table-level UNIQUE(org_id,
-- return_type, period_start, period_end) blocked successive F7s
-- outright: the historical FILED F7 and the next correction's ACTIVE
-- draft could never coexist, and the service's idempotence returned
-- the TERMINAL row on a second request (the audit's live
-- reproduction). The split preserves the old semantics for F5/F8
-- byte-for-byte and frees the F7 to one-ACTIVE-per-period:
--   (a) uq_gst_return_f5_f8_period — one F5 (or F8) per period per
--       type, ANY status (the pre-P231 behaviour exactly);
--   (b) uq_gst_return_f7_active — ONE ACTIVE (DRAFT/COMPUTED/
--       REVIEWED) F7 per period, unlimited historical (FILED/
--       AMENDED) F7s: the successive-supersession contract
--       (F5→F7→F7 produces distinct linked records).
-- The P201 overlap trigger needs no change (non-F5 rows pass
-- through by design — F7s share the amended source's window).
CREATE UNIQUE INDEX IF NOT EXISTS uq_gst_return_f5_f8_period
    ON gst."return" (org_id, return_type, period_start, period_end)
    WHERE return_type IN ('F5', 'F8');
-- P282 (v1.2.96): the retention STAMP's own home — retention_until
-- is DERIVED on every INSERT/UPDATE (period_end + 5 years, the IRAS
-- five-year record-keeping doctrine; never a writable value, never
-- an app-side stamp a raw insert could skip). The DELETION policy
-- (the floor + the hold + the authorised-purge carve-out) lives in
-- gst.prevent_filed_return_mutation — the guard's own doctrine
-- home (the P282 carve-out arm there).
CREATE OR REPLACE FUNCTION gst.return_retention_stamp()
RETURNS trigger AS $$
BEGIN
    NEW.retention_until := NEW.period_end + INTERVAL '5 years';
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_return_retention_floor ON gst."return";
DROP TRIGGER IF EXISTS trg_return_retention_stamp ON gst."return";
CREATE TRIGGER trg_return_retention_stamp
    BEFORE INSERT OR UPDATE ON gst."return"
    FOR EACH ROW EXECUTE FUNCTION gst.return_retention_stamp();

CREATE UNIQUE INDEX IF NOT EXISTS uq_gst_return_f7_active
    ON gst."return" (org_id, period_start, period_end)
    WHERE return_type = 'F7' AND status IN ('DRAFT', 'COMPUTED', 'REVIEWED');

COMMENT ON TABLE gst.return
    IS 'GST F5/F7/F8 return data per IRAS specification. All 21 boxes of the current F5 form mapped as typed columns (boxes 16-21 added v1.2.8/P99).';

CREATE TRIGGER trg_gst_return_updated_at
    BEFORE UPDATE ON gst.return
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

-- ──────────────────────────────────────────────
-- P99/A11 (v1.2.8): gst.return Boxes 16-21 — the
-- existing-database upgrade path (fresh installs get the columns
-- inline in the CREATE TABLE above). The two derived-box CHECKs are
-- added after the columns so an upgraded COMPUTED/FILED row is only
-- re-validated on its NEXT write — the pre-existing rows carry
-- box18=box8=0/box20=box19=0 defaults that satisfy the identities
-- whenever box8/box19 themselves are the pre-existing defaults, and a
-- row whose box8 was overridden historically gets recomputed by the
-- service layer on its next transition (the FILED rows are the
-- statutory record and are never rewritten — the CHECK re-arms for
-- them at the next amendment cycle's INSERT, not via this ALTER).
-- ──────────────────────────────────────────────
ALTER TABLE gst.return
ADD COLUMN IF NOT EXISTS box16_lvg_marketplace      NUMERIC(19,4) NOT NULL DEFAULT 0,
ADD COLUMN IF NOT EXISTS box17_lvg_own_supply       NUMERIC(19,4) NOT NULL DEFAULT 0,
ADD COLUMN IF NOT EXISTS box18_net_gst_copy        NUMERIC(19,4) NOT NULL DEFAULT 0,
ADD COLUMN IF NOT EXISTS box19_deferred_import_gst NUMERIC(19,4) NOT NULL DEFAULT 0,
ADD COLUMN IF NOT EXISTS box20_total_tax            NUMERIC(19,4) NOT NULL DEFAULT 0,
ADD COLUMN IF NOT EXISTS box21_imports_under_scheme NUMERIC(19,4) NOT NULL DEFAULT 0;

COMMENT ON COLUMN gst.return.box16_lvg_marketplace
    IS 'A11/Box 16: value of imported low-value goods supplied as redeliverer / electronic-marketplace operator (manual, filed with evidence)';
COMMENT ON COLUMN gst.return.box17_lvg_own_supply
    IS 'A11/Box 17: value of the filer own supply of imported low-value goods subject to GST (manual, filed with evidence)';
COMMENT ON COLUMN gst.return.box18_net_gst_copy
    IS 'A11/Box 18: net GST per Box 8 (derived — server-side, like box4/box8)';
COMMENT ON COLUMN gst.return.box19_deferred_import_gst
    IS 'A11/Box 19: deferred import GST payable (manual, filed with evidence)';
COMMENT ON COLUMN gst.return.box20_total_tax
    IS 'A11/Box 20: total tax to be paid to / claimed from IRAS = Box 18 + Box 19 (derived)';
COMMENT ON COLUMN gst.return.box21_imports_under_scheme
    IS 'A11/Box 21: total value of goods imported under the scheme (manual, filed with evidence)';

-- P111 (v1.2.19): the IGDS-aware re-add — a NON-IGDS filer's return
-- leaves Boxes 18/19/20/21 blank (the fifteen-box general-filer shape);
-- the constraint accepts the derived identity OR the all-zero blank.
ALTER TABLE gst.return DROP CONSTRAINT IF EXISTS chk_box18_net;
ALTER TABLE gst.return
    ADD CONSTRAINT chk_box18_net CHECK (
        status = 'DRAFT'
        OR box18_net_gst_copy = box8_net_gst
        OR (box18_net_gst_copy = 0 AND box20_total_tax = 0 AND box19_deferred_import_gst = 0)
    );
ALTER TABLE gst.return DROP CONSTRAINT IF EXISTS chk_box20_total;
ALTER TABLE gst.return
    ADD CONSTRAINT chk_box20_total CHECK (
        status = 'DRAFT'
        OR box20_total_tax = box18_net_gst_copy + box19_deferred_import_gst
        OR (box18_net_gst_copy = 0 AND box20_total_tax = 0 AND box19_deferred_import_gst = 0)
    );


-- ──────────────────────────────────────────────
-- 5c. GST Threshold Monitor (for Non-Registered Businesses)
-- ──────────────────────────────────────────────
-- The P182 statutory basis (ADR-P182): the completed calendar-year taxable
-- turnover (capital-asset-excluded, strict > S$1M) + the operator-declared
-- evidenced forecast, against the IRAS compulsory-registration threshold.

CREATE TABLE gst.threshold_snapshot (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    snapshot_date       DATE NOT NULL,
    rolling_12m_revenue NUMERIC(12,4) NOT NULL DEFAULT 0,
    threshold_amount    NUMERIC(12,4) NOT NULL DEFAULT 1000000.0000,  -- S$1,000,000
    threshold_pct       NUMERIC(5,2) NOT NULL DEFAULT 0,              -- Current % of threshold
    alert_level         VARCHAR(20) NOT NULL DEFAULT 'NONE'
        CHECK (alert_level IN ('NONE', 'WATCH', 'WARNING', 'CRITICAL')),
    -- P182 (v1.2.48, audit 2's H-02 — the ADR-P182 statutory basis):
    -- the registration monitor's evidence row now records the
    -- STATUTORY basis alongside the informational run-rate.
    -- statutory_cy_revenue: the completed CALENDAR YEAR's taxable
    --   turnover (Box 1 + Box 2 basis, capital-asset sales excluded,
    --   the strict > S$1m IRAS retrospective test) — the CRITICAL
    --   driver; threshold_pct carries THIS basis's pct (the column's
    --   own "the retrospective basis" comment stays true — the
    --   calendar year IS the retrospective basis now).
    -- forecast_amount: the operator-declared evidenced 12-month
    --   forecast that drove the WARNING level (NULL when none — the
    --   refusal-to-invent doctrine; the declaration itself lives in
    --   core.organisation_setting under gst_registration_forecast,
    --   its audit trail is the §11a DB trigger).
    -- rolling_12m_revenue keeps its own true name: the informational
    --   run-rate (the WATCH notify band's driver, never statutory).
    statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0,
    forecast_amount      NUMERIC(12,4),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE(org_id, snapshot_date)
);

COMMENT ON TABLE gst.threshold_snapshot
    IS 'Monthly turnover snapshot for non-GST-registered businesses. The P182 statutory basis: the completed calendar-year taxable turnover (capital-asset-excluded, strict > S$1M), the operator-declared evidenced forecast, and the informational rolling run-rate, against the IRAS compulsory-registration threshold.';


-- ============================================================================
-- §6  JOURNAL SCHEMA — General Ledger (Immutable Double-Entry)
-- ============================================================================

-- ──────────────────────────────────────────────
-- 6a. Journal Entry (Header)
-- ──────────────────────────────────────────────
-- IMMUTABLE: Once posted, entries cannot be edited — only reversed.
-- Corrections are made by creating a reversal entry with a link.

CREATE TABLE journal.entry (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    entry_number        BIGINT NOT NULL,                   -- Sequential per org (gap-free)
    entry_date          DATE NOT NULL,

    -- Source linkage
    source_type         VARCHAR(30) NOT NULL
        CHECK (source_type IN (
            'MANUAL', 'SALES_INVOICE', 'PURCHASE_INVOICE',
            'SALES_CREDIT_NOTE', 'PURCHASE_CREDIT_NOTE',
            'SALES_DEBIT_NOTE', 'PURCHASE_DEBIT_NOTE',
            'PAYMENT_RECEIVED', 'PAYMENT_MADE',
            'BANK_FEE', 'FX_REVALUATION',
            'YEAR_END', 'OPENING_BALANCE', 'REVERSAL',
            'GST_APPORTIONMENT'
        )),
    source_id           UUID,                              -- FK to originating document (if any)

    -- Description
    reference           VARCHAR(100),                      -- External reference (cheque no., bank ref)
    narration           TEXT NOT NULL,                      -- Mandatory description of the entry

    -- Fiscal period linkage
    fiscal_year_id      UUID NOT NULL REFERENCES core.fiscal_year(id),
    fiscal_period_id    UUID NOT NULL REFERENCES core.fiscal_period(id),

    -- Reversal tracking
    is_reversed         BOOLEAN NOT NULL DEFAULT FALSE,
    reversed_by_id      UUID REFERENCES journal.entry(id), -- Points to the reversing entry
    reversal_of_id      UUID REFERENCES journal.entry(id), -- Points to the original reversed entry

    -- Immutability
    posted_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    posted_by           UUID NOT NULL REFERENCES core.app_user(id),

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_entry_org_number UNIQUE(org_id, entry_number),
    CONSTRAINT chk_reversal_consistency CHECK (
        (is_reversed = FALSE AND reversed_by_id IS NULL)
        OR
        (is_reversed = TRUE AND reversed_by_id IS NOT NULL)
    )
);

COMMENT ON TABLE journal.entry
    IS 'Immutable journal entry header. Corrections only via reversal entries. Core of double-entry GL.';
COMMENT ON COLUMN journal.entry.entry_number
    IS 'Gap-free sequential number per org. Generated via core.document_sequence with row locking.';
COMMENT ON COLUMN journal.entry.source_type
    IS 'Origin of the journal entry. System-generated entries link back to invoices/payments.';


-- ──────────────────────────────────────────────
-- 6b. Journal Line (Detail)
-- ──────────────────────────────────────────────
-- Each line represents one debit OR one credit (never both on the same line).

CREATE TABLE journal.line (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entry_id            UUID NOT NULL REFERENCES journal.entry(id) ON DELETE CASCADE,
    org_id              UUID NOT NULL REFERENCES core.organisation(id),  -- Denormalized for RLS
    line_number         SMALLINT NOT NULL,
    account_id          UUID NOT NULL REFERENCES coa.account(id),
    description         VARCHAR(500),

    -- Amounts in TRANSACTION currency
    debit               NUMERIC(19,4) NOT NULL DEFAULT 0,
    credit              NUMERIC(19,4) NOT NULL DEFAULT 0,

    -- GST
    tax_code_id         UUID REFERENCES gst.tax_code(id),
    tax_amount          NUMERIC(19,4) NOT NULL DEFAULT 0,

    -- Multi-currency support
    currency            CHAR(3) NOT NULL DEFAULT 'SGD' REFERENCES core.currency(code),
    exchange_rate       NUMERIC(12,6) NOT NULL DEFAULT 1.000000,

    -- Amounts in BASE currency (SGD) — for reporting
    base_debit          NUMERIC(19,4) NOT NULL DEFAULT 0,
    base_credit         NUMERIC(19,4) NOT NULL DEFAULT 0,

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Each line must be purely debit or purely credit (or zero for memo lines)
    CONSTRAINT chk_debit_xor_credit CHECK (
        (debit >= 0 AND credit >= 0)
        AND NOT (debit > 0 AND credit > 0)
    ),
    CONSTRAINT chk_base_debit_xor_credit CHECK (
        (base_debit >= 0 AND base_credit >= 0)
        AND NOT (base_debit > 0 AND base_credit > 0)
    ),
    CONSTRAINT chk_exchange_rate_positive CHECK (exchange_rate > 0),
    UNIQUE(entry_id, line_number)
);

COMMENT ON TABLE journal.line
    IS 'Individual debit/credit line within a journal entry. Each line posts to one GL account.';
COMMENT ON COLUMN journal.line.base_debit
    IS 'Debit amount converted to SGD at the entry date exchange rate. Used for all reporting.';


-- ============================================================================
-- §7  INVOICING SCHEMA — Contacts, Documents, Lines
-- ============================================================================

-- ──────────────────────────────────────────────
-- 7a. Contact (Customers & Suppliers)
-- ──────────────────────────────────────────────

CREATE TABLE invoicing.contact (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    contact_type        VARCHAR(10)
        CHECK (contact_type IN ('CUSTOMER', 'SUPPLIER', 'BOTH')),
    name                VARCHAR(255) NOT NULL,
    company_name        VARCHAR(255),                      -- Added for model alignment
    legal_name          VARCHAR(255),
    uen                 VARCHAR(20),                       -- Singapore UEN (if applicable)
    gst_reg_number      VARCHAR(20),
    is_gst_registered   BOOLEAN NOT NULL DEFAULT FALSE,
    is_customer         BOOLEAN NOT NULL DEFAULT TRUE,     -- Added for model alignment
    is_supplier         BOOLEAN NOT NULL DEFAULT FALSE,    -- Added for model alignment
    tax_code_default    VARCHAR(10),                       -- Default tax code for this contact

    -- Communication
    email               VARCHAR(255),
    phone               VARCHAR(30),
    fax                 VARCHAR(30),
    website             VARCHAR(255),

    -- Address
    address_line_1      VARCHAR(255),
    address_line_2      VARCHAR(255),
    city                VARCHAR(100),
    state_province      VARCHAR(100),
    postal_code         VARCHAR(20),
    country             CHAR(2) NOT NULL DEFAULT 'SG',

    -- Financial Defaults
    default_currency    CHAR(3) NOT NULL DEFAULT 'SGD' REFERENCES core.currency(code),
    payment_terms_days  SMALLINT NOT NULL DEFAULT 30,      -- Net X days
    credit_limit        NUMERIC(19,4),                     -- Optional credit limit in SGD

    -- Control Accounts (which AR/AP account to use)
    receivable_account_id UUID REFERENCES coa.account(id), -- Defaults to standard AR
    payable_account_id  UUID REFERENCES coa.account(id),   -- Defaults to standard AP

    -- InvoiceNow / Peppol
    peppol_id           VARCHAR(64),                       -- Contact's Peppol participant ID
    peppol_scheme_id    VARCHAR(10),

    -- Lifecycle
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    notes               TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE invoicing.contact
    IS 'Customers and suppliers. A contact can be both. Each has independent financial defaults.';

CREATE TRIGGER trg_contact_updated_at
    BEFORE UPDATE ON invoicing.contact
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();


-- ──────────────────────────────────────────────
-- 7b. Custom ENUM Types for Invoicing
-- ──────────────────────────────────────────────

CREATE TYPE invoicing.doc_type AS ENUM (
    'SALES_INVOICE',
    'SALES_CREDIT_NOTE',
    'SALES_DEBIT_NOTE',
    'PURCHASE_INVOICE',
    'PURCHASE_CREDIT_NOTE',
    'PURCHASE_DEBIT_NOTE',
    'PURCHASE_ORDER',
    'SALES_QUOTE'
);

CREATE TYPE invoicing.doc_status AS ENUM (
    'DRAFT',
    'APPROVED',
    'SENT',
    'PARTIALLY_PAID',
    'PAID',
    'OVERDUE',
    'VOID'
);


-- ──────────────────────────────────────────────
-- 7c. Document (Unified Invoice / Credit Note / PO / Quote)
-- ──────────────────────────────────────────────

CREATE TABLE invoicing.document (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    document_type       invoicing.doc_type NOT NULL,
    document_number     VARCHAR(30) NOT NULL,
    document_date       DATE NOT NULL,
    -- P108 (v1.2.16) — the time-of-supply basis (IRAS's e-Tax Guide
    -- "GST: Time of Supply Rules": a supply is treated as made at the
    -- EARLIER of invoice issuance or payment receipt). Stamped at the
    -- issue date on approval; a pre-invoice deposit payment moves it
    -- back to the payment date (the receipt period owns the output
    -- tax). NULL = pre-P108 row — every read path COALESCEs to
    -- document_date (the honest history).
    tax_point_date      DATE,
    due_date            DATE,

    -- Parties
    contact_id          UUID NOT NULL REFERENCES invoicing.contact(id) ON DELETE RESTRICT,

    -- Currency
    currency            CHAR(3) NOT NULL DEFAULT 'SGD' REFERENCES core.currency(code),
    exchange_rate       NUMERIC(12,6) NOT NULL DEFAULT 1.000000,

    -- Computed Totals (all NUMERIC(19,4))
    subtotal            NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Sum of line amounts (excl. GST)
    total_discount      NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Sum of line discounts
    total_gst           NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Sum of line GST amounts
    total_amount        NUMERIC(19,4) NOT NULL DEFAULT 0,  -- subtotal + total_gst
    amount_paid         NUMERIC(19,4) NOT NULL DEFAULT 0,  -- Running total of payments received
    amount_due          NUMERIC(19,4) GENERATED ALWAYS AS (total_amount - amount_paid) STORED,  -- Auto-computed

    -- Base currency equivalents (for multi-currency reporting)
    base_subtotal       NUMERIC(19,4) NOT NULL DEFAULT 0,
    base_total_gst      NUMERIC(19,4) NOT NULL DEFAULT 0,
    base_total_amount   NUMERIC(19,4) NOT NULL DEFAULT 0,

    -- Status
    status              invoicing.doc_status NOT NULL DEFAULT 'DRAFT',

    -- References
    reference           VARCHAR(100),                      -- Customer PO number, external ref
    internal_notes      TEXT,                               -- Private notes (not printed)
    customer_notes      TEXT,                               -- Printed on invoice

    -- Tax Invoice Compliance
    -- IRAS Reg 11: Tax invoices must include specific fields
    is_tax_invoice      BOOLEAN NOT NULL DEFAULT FALSE,    -- TRUE only if org is GST-registered
    tax_invoice_label   VARCHAR(50),                       -- 'Tax Invoice', 'Simplified Tax Invoice', 'Invoice'

    -- InvoiceNow / Peppol
    peppol_message_id   UUID,
    invoicenow_status   VARCHAR(20) DEFAULT 'NOT_APPLICABLE'
        CHECK (invoicenow_status IN (
            'NOT_APPLICABLE', 'PENDING', 'QUEUED', 'TRANSMITTED',
            'DELIVERED', 'FAILED', 'REJECTED'
        )),
    invoicenow_sent_at  TIMESTAMPTZ,
    invoicenow_error    TEXT,

    -- Linked Journal Entry (created on APPROVE, set to NULL on VOID's new reversal)
    journal_entry_id    UUID REFERENCES journal.entry(id),

    -- Document Relationships
    related_document_id UUID REFERENCES invoicing.document(id),  -- Credit note → original invoice

    -- Lifecycle
    approved_at         TIMESTAMPTZ,
    approved_by         UUID REFERENCES core.app_user(id),
    voided_at           TIMESTAMPTZ,
    voided_by           UUID REFERENCES core.app_user(id),
    void_reason         TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Constraints
    CONSTRAINT uq_doc_org_type_number UNIQUE(org_id, document_type, document_number),
    CONSTRAINT chk_exchange_rate_positive CHECK (exchange_rate > 0),
    CONSTRAINT chk_amounts_non_negative CHECK (
        subtotal >= 0 AND total_gst >= 0 AND total_amount >= 0 AND amount_paid >= 0
    ),
    -- NOTE: amount_due is GENERATED ALWAYS AS (total_amount - amount_paid) STORED
    -- No CHECK constraint needed — PostgreSQL computes it automatically
    CONSTRAINT chk_void_reason CHECK (
        (status != 'VOID') OR (status = 'VOID' AND void_reason IS NOT NULL)
    ),
    -- P100/A18 (v1.2.9): the legal number is allocated at APPROVAL. A
    -- DRAFT fiscal document carries a non-legal DRAFT-<hex> reference
    -- (drafts never consume the issued series — IRAS expects tax
    -- invoices serially numbered with gaps explainable); an
    -- APPROVED/settled fiscal document MUST carry its legal number (the
    -- journal, the emailed tax-invoice PDF, and the Peppol transmission
    -- all sit behind these statuses). The NON-fiscal types (SALES_QUOTE,
    -- PURCHASE_ORDER) keep creation-time numbering — their number is the
    -- customer-facing identifier by design (the quote PDF heading, the
    -- conversion reference) and no IRAS seriality duty attaches. SENT
    -- and VOID each accept BOTH histories: pre-approval rows (the
    -- DRAFT→SENT transition) carry their reference; post-approval rows
    -- (an InvoiceNow-transmitted document restored to SENT on
    -- unallocation, a voided-after-issue row) retain their legal number;
    -- a voided-as-draft row never had one.
    CONSTRAINT chk_document_number_allocation CHECK (
        document_type IN ('SALES_QUOTE', 'PURCHASE_ORDER')
        OR (status = 'DRAFT'
            AND document_number LIKE 'DRAFT-%')
        OR (status IN ('APPROVED', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
            AND document_number NOT LIKE 'DRAFT-%')
        OR status IN ('SENT', 'VOID')
    )
);

COMMENT ON TABLE invoicing.document
    IS 'Unified document model for invoices, credit/debit notes, POs, and quotes.';
COMMENT ON COLUMN invoicing.document.is_tax_invoice
    IS 'Per IRAS Reg 11: only GST-registered businesses may issue Tax Invoices.';
COMMENT ON COLUMN invoicing.document.invoicenow_status
    IS 'Peppol InvoiceNow transmission status. NOT_APPLICABLE for non-participating orgs.';

CREATE TRIGGER trg_document_updated_at
    BEFORE UPDATE ON invoicing.document
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

-- ──────────────────────────────────────────────
-- P100/A18 (v1.2.9): invoicing.document number-at-approval — the
-- existing-database upgrade path (fresh installs get the constraint
-- inline in the CREATE TABLE above). The DRAFT fiscal rows of a legacy
-- database carry legal numbers (the pre-v1.2.9 draft-creation
-- allocation) — those numbers were never LEGALLY issued (the journal,
-- the emailed PDF, and the Peppol transmission are all gated behind
-- APPROVED), so renumbering them to DRAFT- references loses nothing;
-- SENT rows are LEFT UNTOUCHED (both histories are lawful — a legacy
-- SENT row carries its creation-time number, a post-approval
-- transmission keeps it); the sequence counter is NOT rewound
-- (historical gaps stay explainable as pre-v1.2.9 legacy and never
-- recur). The UPDATE is idempotent by its own WHERE; the constraint is
-- (re-)added after the data honours it.
-- ──────────────────────────────────────────────
UPDATE invoicing.document
SET    document_number = 'DRAFT-' || upper(substr(replace(id::text, '-', ''), 1, 12))
WHERE  document_type IN (
           'SALES_INVOICE', 'SALES_CREDIT_NOTE', 'SALES_DEBIT_NOTE',
           'PURCHASE_INVOICE', 'PURCHASE_CREDIT_NOTE', 'PURCHASE_DEBIT_NOTE'
       )
  AND status = 'DRAFT'
  AND document_number NOT LIKE 'DRAFT-%';

ALTER TABLE invoicing.document
    DROP CONSTRAINT IF EXISTS chk_document_number_allocation;
ALTER TABLE invoicing.document
    ADD CONSTRAINT chk_document_number_allocation CHECK (
        document_type IN ('SALES_QUOTE', 'PURCHASE_ORDER')
        OR (status = 'DRAFT'
            AND document_number LIKE 'DRAFT-%')
        OR (status IN ('APPROVED', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
            AND document_number NOT LIKE 'DRAFT-%')
        OR status IN ('SENT', 'VOID')
    );


-- ──────────────────────────────────────────────
-- 7d. Document Line (Invoice Line Items)
-- ──────────────────────────────────────────────
-- GST is calculated per line, then summed. Per IRAS guidance.

CREATE TABLE invoicing.document_line (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id         UUID NOT NULL REFERENCES invoicing.document(id) ON DELETE CASCADE,
    org_id              UUID NOT NULL REFERENCES core.organisation(id),  -- Denormalized for RLS
    line_number         SMALLINT NOT NULL,
    description         VARCHAR(500) NOT NULL,
    account_id          UUID NOT NULL REFERENCES coa.account(id),

    -- Quantity & Pricing
    quantity            NUMERIC(19,4) NOT NULL DEFAULT 1,
    unit_of_measure     VARCHAR(20) DEFAULT 'EA',          -- EA, HR, KG, etc.
    unit_price          NUMERIC(19,4) NOT NULL,

    -- Discount
    discount_pct        NUMERIC(5,2) NOT NULL DEFAULT 0
        CHECK (discount_pct >= 0 AND discount_pct <= 100),
    discount_amount     NUMERIC(19,4) NOT NULL DEFAULT 0,

    -- GST (computed, stored for performance and audit)
    tax_code_id         UUID NOT NULL REFERENCES gst.tax_code(id),
    tax_rate            NUMERIC(5,4) NOT NULL,              -- Snapshot of rate at creation time
    is_tax_inclusive    BOOLEAN NOT NULL DEFAULT FALSE,     -- TRUE if unit_price includes GST

    -- Computed amounts (all NUMERIC(19,4))
    line_amount         NUMERIC(19,4) NOT NULL,             -- qty × unit_price × (1 - disc%) — before GST
    gst_amount          NUMERIC(19,4) NOT NULL,             -- GST on this line
    total_amount        NUMERIC(19,4) NOT NULL,             -- line_amount + gst_amount

    -- Base currency equivalents
    base_line_amount    NUMERIC(19,4) NOT NULL DEFAULT 0,
    base_gst_amount     NUMERIC(19,4) NOT NULL DEFAULT 0,
    base_total_amount   NUMERIC(19,4) NOT NULL DEFAULT 0,

    -- BCRS Deposit (effective 1 Apr 2026 — Singapore Beverage Container Recycling Scheme)
    is_bcrs_deposit     BOOLEAN NOT NULL DEFAULT FALSE,     -- TRUE if S$0.10 container deposit

    -- Optional: inventory item reference (future module)
    item_id             UUID,
    item_code           VARCHAR(30),

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_docline_doc_lineno UNIQUE(document_id, line_number),
    CONSTRAINT chk_quantity_positive CHECK (quantity > 0),
    CONSTRAINT chk_total_consistency CHECK (
        -- Allow small rounding tolerance (±0.01)
        ABS(total_amount - (line_amount + gst_amount)) < 0.01
    )
);

COMMENT ON TABLE invoicing.document_line
    IS 'Individual line items on an invoice. GST computed per line per IRAS requirements.';
COMMENT ON COLUMN invoicing.document_line.tax_rate
    IS 'Snapshot of the GST rate at the time this line was created. Preserved for audit/historical accuracy.';
COMMENT ON COLUMN invoicing.document_line.is_bcrs_deposit
    IS 'BCRS deposit flag (S$0.10 per container). BCRS deposits are NOT subject to GST and must NOT appear in GST F5 returns. Per IRAS: "A BCRS deposit is not payment received for a supply of goods or services."';


-- ──────────────────────────────────────────────
-- 7e. Document Attachment
-- ──────────────────────────────────────────────

CREATE TABLE invoicing.document_attachment (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id         UUID NOT NULL REFERENCES invoicing.document(id) ON DELETE CASCADE,
    org_id              UUID NOT NULL REFERENCES core.organisation(id),
    file_name           VARCHAR(255) NOT NULL,
    file_type           VARCHAR(50) NOT NULL,               -- MIME type
    file_size_bytes     BIGINT NOT NULL,
    storage_path        VARCHAR(500) NOT NULL,              -- S3/MinIO object key
    uploaded_by         UUID NOT NULL REFERENCES core.app_user(id),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE invoicing.document_attachment
    IS 'File attachments linked to invoices/documents. Stored externally in S3/MinIO.';


-- ──────────────────────────────────────────────
-- 7f. Peppol Transmission Log (InvoiceNow)
-- ──────────────────────────────────────────────
-- NOTE: Moved from §5 to §7 to satisfy FK dependency on invoicing.document.
-- Immutable log of InvoiceNow/Peppol transmission attempts.
-- Enables retry tracking and audit trail for e-invoicing.

CREATE TABLE gst.peppol_transmission_log (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    document_id         UUID NOT NULL REFERENCES invoicing.document(id) ON DELETE RESTRICT,
    attempt_number      SMALLINT NOT NULL DEFAULT 1,
    status              VARCHAR(20) NOT NULL
        CHECK (status IN ('PENDING', 'TRANSMITTING', 'DELIVERED', 'FAILED', 'REJECTED')),
    peppol_message_id   UUID,
    access_point_id     VARCHAR(100),
    request_hash        VARCHAR(64),                        -- SHA-256 of XML payload
    response_code       VARCHAR(20),
    error_code          VARCHAR(50),
    error_message       TEXT,
    transmitted_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    response_at         TIMESTAMPTZ,

    CONSTRAINT chk_attempt_positive CHECK (attempt_number > 0)
);

COMMENT ON TABLE gst.peppol_transmission_log
    IS 'Immutable log of InvoiceNow/Peppol transmission attempts. Each row = one attempt. Enables retry tracking and audit trail.';

-- Performance indexes
CREATE INDEX idx_peppol_log_doc ON gst.peppol_transmission_log(document_id, attempt_number);
CREATE INDEX idx_peppol_log_org ON gst.peppol_transmission_log(org_id, transmitted_at DESC);
CREATE INDEX idx_peppol_log_status ON gst.peppol_transmission_log(status)
WHERE status IN ('PENDING', 'FAILED');

-- ============================================
-- PEPPOL TRANSMISSION LOG EXTENSIONS
-- For InvoiceNow Phase 1 Implementation
-- Added: 2026-03-08
-- ============================================

-- Add new fields for enhanced tracking
ALTER TABLE gst.peppol_transmission_log 
ADD COLUMN IF NOT EXISTS xml_payload_hash VARCHAR(64),
ADD COLUMN IF NOT EXISTS access_point_provider VARCHAR(100),
ADD COLUMN IF NOT EXISTS mlr_status VARCHAR(50),
ADD COLUMN IF NOT EXISTS mlr_received_at TIMESTAMPTZ,
ADD COLUMN IF NOT EXISTS iras_submission_id VARCHAR(100);

COMMENT ON COLUMN gst.peppol_transmission_log.xml_payload_hash IS 'SHA-256 hash of complete XML payload for audit trail';
COMMENT ON COLUMN gst.peppol_transmission_log.access_point_provider IS 'IMDA-accredited AP provider name (e.g., Storecove)';
COMMENT ON COLUMN gst.peppol_transmission_log.mlr_status IS 'Message Level Response status from AP';
COMMENT ON COLUMN gst.peppol_transmission_log.mlr_received_at IS 'Timestamp when MLR received from AP';
COMMENT ON COLUMN gst.peppol_transmission_log.iras_submission_id IS 'IRAS submission reference for 5th corner reporting';

-- ============================================
-- ORGANISATION PEPPOL SETTINGS
-- Added: 2026-03-08
-- ============================================

CREATE TABLE IF NOT EXISTS gst.organisation_peppol_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    
    -- Access Point Configuration
    access_point_provider VARCHAR(100) NOT NULL DEFAULT '',
    access_point_api_url VARCHAR(500),
    access_point_api_key VARCHAR(255), -- Plaintext at rest (M-7c honesty fix;
                                       -- envelope encryption is the registered P16 item)
    access_point_client_id VARCHAR(100),
    access_point_legal_entity_id VARCHAR(100), -- P81: the Storecove legalEntityId (DocumentSubmission's mandatory field)
    
    -- Transmission Settings
    auto_transmit BOOLEAN NOT NULL DEFAULT FALSE,
    transmission_retry_attempts SMALLINT NOT NULL DEFAULT 3,
    
    -- Status
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    configured_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_transmission_at TIMESTAMPTZ,
    
    -- Constraints
    CONSTRAINT chk_retry_positive CHECK (transmission_retry_attempts > 0),
    CONSTRAINT chk_one_settings_per_org UNIQUE (org_id)
);

COMMENT ON TABLE gst.organisation_peppol_settings IS 'Peppol/InvoiceNow configuration per organisation. One row per org.';

-- P81: the legalEntityId column (the real Storecove DocumentSubmission
-- contract's mandatory field). Additive, idempotent — safe on a reload
-- over a pre-P81 table (the CREATE TABLE IF NOT EXISTS above skips it).
ALTER TABLE gst.organisation_peppol_settings
ADD COLUMN IF NOT EXISTS access_point_legal_entity_id VARCHAR(100);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_peppol_settings_org 
ON gst.organisation_peppol_settings(org_id) 
WHERE is_active = TRUE;

-- NOTE: Permissions granted in §15 Application Roles & Grants


-- ============================================================================
-- §8  BANKING SCHEMA — Accounts, Payments, Reconciliation
-- ============================================================================

-- ──────────────────────────────────────────────
-- 8a. Bank Account
-- ──────────────────────────────────────────────

CREATE TABLE banking.bank_account (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    account_name        VARCHAR(150) NOT NULL,              -- "DBS Current Account"
    bank_name           VARCHAR(100) NOT NULL,              -- "DBS Bank Ltd"
    account_number      VARCHAR(30) NOT NULL,
    bank_code           VARCHAR(20),                        -- SWIFT/BIC
    branch_code         VARCHAR(20),
    currency            CHAR(3) NOT NULL DEFAULT 'SGD' REFERENCES core.currency(code),
    gl_account_id       UUID NOT NULL REFERENCES coa.account(id),  -- Linked GL account (1100, 1110, etc.)

    -- PayNow (Singapore instant payment)
    paynow_type         VARCHAR(10)                        -- 'UEN', 'MOBILE', 'NRIC'
        CHECK (paynow_type IS NULL OR paynow_type IN ('UEN', 'MOBILE', 'NRIC')),
    paynow_id           VARCHAR(20),                       -- The PayNow proxy ID

    -- Status
    is_default          BOOLEAN NOT NULL DEFAULT FALSE,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    opening_balance     NUMERIC(19,4) NOT NULL DEFAULT 0,
    opening_balance_date DATE,

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE(org_id, account_number)
);

COMMENT ON TABLE banking.bank_account
    IS 'Organisation bank accounts. Each links to a GL account in the Chart of Accounts.';

CREATE TRIGGER trg_bank_account_updated_at
    BEFORE UPDATE ON banking.bank_account
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();


-- ──────────────────────────────────────────────
-- 8b. Payment (Received & Made)
-- ──────────────────────────────────────────────

CREATE TABLE banking.payment (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    -- P294 (v1.2.100, report 5 L-01 open half): ON DELETE RESTRICT —
    -- the statutory payment record is never org-delete-cascadable (the
    -- v1.2.98 journal.entry precedent; no code path deletes orgs —
    -- the lifecycle is soft-deactivate)
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    payment_type        VARCHAR(15) NOT NULL
        CHECK (payment_type IN ('RECEIVED', 'MADE')),      -- Money in vs. money out
    payment_number      VARCHAR(30) NOT NULL,               -- Auto-generated
    payment_date        DATE NOT NULL,
    contact_id          UUID NOT NULL REFERENCES invoicing.contact(id),
    bank_account_id     UUID NOT NULL REFERENCES banking.bank_account(id),

    -- Amount
    currency            CHAR(3) NOT NULL DEFAULT 'SGD' REFERENCES core.currency(code),
    exchange_rate       NUMERIC(12,6) NOT NULL DEFAULT 1.000000,
    amount              NUMERIC(19,4) NOT NULL,
    base_amount         NUMERIC(19,4) NOT NULL,             -- SGD equivalent
    fx_gain_loss        NUMERIC(19,4) NOT NULL DEFAULT 0,   -- FX difference at settlement

    -- Payment Method
    payment_method      VARCHAR(20) NOT NULL DEFAULT 'BANK_TRANSFER'
        CHECK (payment_method IN (
            'BANK_TRANSFER', 'CHEQUE', 'CASH', 'PAYNOW',
            'CREDIT_CARD', 'GIRO', 'OTHER'
        )),
    payment_reference   VARCHAR(100),                       -- Cheque no., transaction ref, etc.

    -- Journal Link
    journal_entry_id    UUID REFERENCES journal.entry(id),

    -- Status
    is_reconciled       BOOLEAN NOT NULL DEFAULT FALSE,
    is_voided           BOOLEAN NOT NULL DEFAULT FALSE,

    notes               TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_payment_amount_positive CHECK (amount > 0),
    UNIQUE(org_id, payment_type, payment_number)
);

COMMENT ON TABLE banking.payment
    IS 'Payment records for money received from customers or paid to suppliers.';

CREATE TRIGGER trg_payment_updated_at
    BEFORE UPDATE ON banking.payment
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();


-- ──────────────────────────────────────────────
-- 8c. Payment Allocation (Payment ↔ Document Matching)
-- ──────────────────────────────────────────────
-- A single payment can be allocated across multiple invoices.
-- A single invoice can have multiple partial payments.

CREATE TABLE banking.payment_allocation (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL REFERENCES core.organisation(id),
    payment_id UUID NOT NULL REFERENCES banking.payment(id) ON DELETE CASCADE,
    document_id UUID NOT NULL REFERENCES invoicing.document(id) ON DELETE RESTRICT,
    allocated_amount NUMERIC(19,4) NOT NULL,
    base_allocated_amount NUMERIC(19,4) NOT NULL, -- SGD equivalent
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_allocated_positive CHECK (allocated_amount > 0),
    UNIQUE(payment_id, document_id)
);

COMMENT ON TABLE banking.payment_allocation
IS 'Maps payments to invoices. Supports partial payments and split allocations.';

CREATE TRIGGER trg_payment_allocation_updated_at
    BEFORE UPDATE ON banking.payment_allocation
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

-- ──────────────────────────────────────────────
-- 8d. Bank Transaction (Imported Bank Feed)
-- ──────────────────────────────────────────────
-- 8d. Bank Transaction (Imported Bank Feed)
-- ──────────────────────────────────────────────

CREATE TABLE banking.bank_transaction (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    bank_account_id     UUID NOT NULL REFERENCES banking.bank_account(id),
    transaction_date    DATE NOT NULL,
    value_date          DATE,
    description         TEXT NOT NULL,
    reference           VARCHAR(100),

    -- Amount: positive = money in (credit), negative = money out (debit)
    amount              NUMERIC(19,4) NOT NULL,
    running_balance     NUMERIC(19,4),                      -- Bank-reported running balance

    -- Reconciliation
    is_reconciled       BOOLEAN NOT NULL DEFAULT FALSE,
    reconciled_at       TIMESTAMPTZ,
    matched_payment_id  UUID REFERENCES banking.payment(id),
    matched_journal_id  UUID REFERENCES journal.entry(id),

    -- Import metadata
    import_batch_id     UUID,
    import_source       VARCHAR(50),                        -- 'CSV', 'OFX', 'MT940', 'API'
    external_id         VARCHAR(100),                       -- Bank's transaction reference

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE banking.bank_transaction
    IS 'Imported bank feed transactions for reconciliation matching.';

CREATE TRIGGER trg_bank_transaction_updated_at
    BEFORE UPDATE ON banking.bank_transaction
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();


-- ============================================================================
-- §9  AUDIT SCHEMA — Immutable Event Log
-- ============================================================================
-- CRITICAL: This table is APPEND-ONLY.
-- No UPDATE or DELETE grants are ever given to the application role.
-- IRAS requires 5-year record retention.

CREATE TABLE audit.event_log (
    id                  BIGSERIAL PRIMARY KEY,
    -- P11/M-8: nullable — LOGIN/LOGOUT rows for users with no organisation
    -- yet (pre-org logins) legitimately have no org context. Every
    -- table-triggered row always carries the row's org_id.
    org_id              UUID,
    user_id             UUID,                              -- NULL for system-generated events
    session_id          VARCHAR(64),                       -- Django session or JWT jti

    -- What happened
    action              VARCHAR(30) NOT NULL
        CONSTRAINT chk_event_log_action CHECK (action IN (
            'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
            'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
            'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
            -- P101/A14 (v1.2.10): the account-security vocabulary — the
            -- auth-shape rows audit.append_event admits on core.app_user
            -- (the P11 LOGIN/LOGOUT precedent, additive).
            'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
            -- P102/M-03 (v1.2.11): the PDPA vocabulary — the consent
            -- lifecycle and the subject-rights events on the entity-bearing
            -- shapes (consent_record / contact), additive.
            'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
            -- P103/M-08 (v1.2.12): the InvoiceNow reconciliation word —
            -- the IRAS/MLR acknowledgment ingested on the transmission
            -- log's own org-bearing row (additive).
            'PEPPOL_ACK',
            -- P104/A+B (v1.2.13): the account-security + PDPA words —
            -- the admin unlock console's ACCOUNT_UNLOCKED (on the
            -- core.app_user auth shape, the P101 precedent) and the
            -- breach-log pair on core.pdpa_breach_log's own org-bearing
            -- row (additive).
            'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
            -- P131/M-03 (v1.2.27): the period-lock override evidence
            -- word — the dedicated action the §11f override-evidence
            -- trigger emits through audit.append_event (additive).
            'PERIOD_LOCK_OVERRIDE',
            -- P136/H-02 (v1.2.31): the MFA vocabulary — the TOTP
            -- lifecycle words on the auth shape (the P101 precedent,
            -- additive).
            'MFA_ENABLED', 'MFA_DISABLED',
            -- P137/H-02 (v1.2.32): the step-up window's word + the
            -- breach-alert screen's word (the auth shape, the P101
            -- precedent, additive).
            'MFA_STEP_UP', 'BREACH_ALERT',
            -- P139/H-02 (v1.2.33): the passkey lifecycle words — the
            -- registration + removal rows on the auth shape (the P101
            -- precedent, additive). P142: the device-ceremony twins of
            -- the TOTP pair.
            'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
            -- P194 (v1.2.54, report 1's M-3): the device-lock evidence word
            -- — every escalating-ladder lock emits it (the notify-the-user
            -- evidence surface; additive).
            'MFA_DEVICE_LOCKED',
            -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence
            -- word — the mfa_unlock_totp_device command and its committed unlock
            -- (the §12.6 operator-shell recovery channel; additive).
            'MFA_DEVICE_OPERATOR_UNLOCK',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P211 (v1.2.65): the recovery-code consume word (the single-
        -- source doctrine).
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary —
        -- the approval toggle own typed evidence words (the single-
        -- source doctrine: every action-CHECK list identical).
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
        )),
    entity_schema       VARCHAR(30) NOT NULL,              -- 'invoicing', 'journal', 'gst', etc.
    entity_table        VARCHAR(50) NOT NULL,              -- 'document', 'entry', 'return', etc.
    entity_id           UUID NOT NULL,                     -- PK of the affected row

    -- Change data
    old_data            JSONB,                             -- Before state (NULL for CREATE)
    new_data            JSONB,                             -- After state (NULL for DELETE)
    -- P106/H-05: the diff is structurally present on every row — the
    -- append_event writer computes it from old/new (single-sided
    -- payloads land '{}'), and the NOT NULL + default pair makes the
    -- pre-P106 NULL class impossible (the trigger path always wrote
    -- its own v_changed loop).
    changed_fields      TEXT[] NOT NULL DEFAULT '{}',      -- Array of field names that changed

    -- Context
    ip_address          INET,
    user_agent          TEXT,
    request_path        VARCHAR(500),

    -- Immutable timestamp
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()

    -- NOTE: No updated_at — this table is append-only
);

-- Partition by creation time for performance at scale.
-- In production, consider range-partitioning by YEAR.

COMMENT ON TABLE audit.event_log
    IS 'Immutable, append-only audit trail. IRAS requires 5-year retention. No UPDATE/DELETE grants.';

-- Performance indexes
CREATE INDEX idx_audit_org_date ON audit.event_log (org_id, created_at DESC);
CREATE INDEX idx_audit_entity ON audit.event_log (entity_schema, entity_table, entity_id);
CREATE INDEX idx_audit_user ON audit.event_log (user_id, created_at DESC);
CREATE INDEX idx_audit_action ON audit.event_log (action, created_at DESC);

-- P295 (v1.2.101): the recovery-completion idempotency — the partial
-- unique index on the completion link (docs/REMEDIATION_PLAN_2026-12-23_P295.md
-- §1 Wave D). The --verify recovery arm (RETENTION_PURGE_RECOVERED)
-- carried idempotency only at the application layer (the
-- check-then-emit guard); the DB layer now decides: one recovery row
-- per completed purge row, ever. Partial on the recovery action alone
-- (the same link value under any other action word coexists — never
-- over-blocking the trail); NULL completes (any other recovery-shaped
-- row without the link) coexist by the NULLs-are-distinct rule.
CREATE UNIQUE INDEX uq_event_log_recovery_completes
    ON audit.event_log ((new_data ->> 'completes'))
    WHERE action = 'RETENTION_PURGE_RECOVERED';


-- ──────────────────────────────────────────────
-- 9b. Org-Scoped Audit View (for normal users)
-- ──────────────────────────────────────────────
-- Normal users see only their org's events via this view.
-- Platform auditors query the base table directly with a privileged role.

CREATE OR REPLACE VIEW audit.org_event_log AS
    SELECT *
    FROM audit.event_log
    WHERE org_id = core.current_org_id();

COMMENT ON VIEW audit.org_event_log
    IS 'Org-scoped audit view. Normal users use this view (filtered by session org_id). '
       'Platform auditors use audit.event_log directly with a privileged role.';


-- ============================================================================
-- §10  STORED PROCEDURES
-- ============================================================================
-- NOTE: Functions querying tables must be marked STABLE, not IMMUTABLE
-- per PostgreSQL documentation on function volatility categories.

-- ──────────────────────────────────────────────
-- 10a. GST Calculation Engine
-- ──────────────────────────────────────────────
-- Pure function: computes GST for a given amount and tax code.
-- Mirrors the Python GSTCalculator for consistency.

CREATE OR REPLACE FUNCTION gst.calculate(
    p_amount            NUMERIC(19,4),
    p_tax_code          VARCHAR(10),
    p_is_inclusive       BOOLEAN DEFAULT FALSE,
    p_rate_date          DATE DEFAULT CURRENT_DATE
)
RETURNS TABLE (
    net_amount          NUMERIC(19,4),
    gst_amount          NUMERIC(19,4),
    gross_amount        NUMERIC(19,4),
    applied_rate        NUMERIC(5,4)
)
LANGUAGE plpgsql
STABLE                  -- ← FIXED: Was IMMUTABLE; queries gst.tax_code table
PARALLEL SAFE
AS $$
DECLARE
    v_rate NUMERIC(5,4);
BEGIN
    -- Look up the applicable rate for the given date
    SELECT tc.rate INTO v_rate
    FROM gst.tax_code tc
    WHERE tc.code = p_tax_code
        AND tc.is_active = TRUE
        AND tc.effective_from <= p_rate_date
        AND (tc.effective_to IS NULL OR tc.effective_to >= p_rate_date)
    ORDER BY tc.effective_from DESC
    LIMIT 1;

    -- Default to 0 if tax code not found
    IF v_rate IS NULL THEN
        v_rate := 0;
    END IF;

    applied_rate := v_rate;

    IF v_rate = 0 THEN
        net_amount   := ROUND(p_amount, 4);
        gst_amount   := 0;
        gross_amount := ROUND(p_amount, 4);
        RETURN NEXT;
        RETURN;
    END IF;

    IF p_is_inclusive THEN
        -- GST-inclusive: extract using tax fraction
        -- For 9%: GST = Amount × 9/109
        gst_amount   := ROUND(p_amount * v_rate / (1 + v_rate), 4);
        net_amount   := ROUND(p_amount - gst_amount, 4);
        gross_amount := ROUND(p_amount, 4);
    ELSE
        -- GST-exclusive: add on top
        net_amount   := ROUND(p_amount, 4);
        gst_amount   := ROUND(p_amount * v_rate, 4);
        gross_amount := ROUND(net_amount + gst_amount, 4);
    END IF;

    RETURN NEXT;
END;
$$;

COMMENT ON FUNCTION gst.calculate
    IS 'Core GST calculation. STABLE (not IMMUTABLE) because it queries gst.tax_code for rate lookup. Returns net, GST, and gross amounts at NUMERIC(19,4) precision.';


-- ──────────────────────────────────────────────
-- 10b. Invoice Line GST Calculation
-- ──────────────────────────────────────────────

CREATE OR REPLACE FUNCTION gst.calculate_line(
    p_quantity          NUMERIC(19,4),
    p_unit_price        NUMERIC(19,4),
    p_discount_pct      NUMERIC(5,2),
    p_tax_code          VARCHAR(10),
    p_is_inclusive       BOOLEAN DEFAULT FALSE,
    p_rate_date          DATE DEFAULT CURRENT_DATE
)
RETURNS TABLE (
    line_amount         NUMERIC(19,4),
    gst_amount          NUMERIC(19,4),
    total_amount        NUMERIC(19,4),
    applied_rate        NUMERIC(5,4)
)
LANGUAGE plpgsql
STABLE                  -- ← FIXED: Delegates to gst.calculate() which is STABLE
PARALLEL SAFE
AS $$
DECLARE
    v_line_amount NUMERIC(19,4);
    v_result RECORD;
BEGIN
    -- Calculate line amount: qty × price × (1 - disc/100)
    v_line_amount := ROUND(
        p_quantity * p_unit_price * (1 - COALESCE(p_discount_pct, 0) / 100.0),
        4
    );

    -- Delegate to core GST calculation
    SELECT g.net_amount, g.gst_amount, g.gross_amount, g.applied_rate
    INTO v_result
    FROM gst.calculate(v_line_amount, p_tax_code, p_is_inclusive, p_rate_date) g;

    line_amount  := v_result.net_amount;
    gst_amount   := v_result.gst_amount;
    total_amount := v_result.gross_amount;
    applied_rate := v_result.applied_rate;

    RETURN NEXT;
END;
$$;

COMMENT ON FUNCTION gst.calculate_line
    IS 'Calculates GST for an invoice line item. STABLE: delegates to gst.calculate() which queries rate table.';


-- ──────────────────────────────────────────────
-- 10c. Next Document Number (Thread-Safe)
-- ──────────────────────────────────────────────

CREATE OR REPLACE FUNCTION core.next_document_number(
    p_org_id            UUID,
    p_document_type     VARCHAR(30)
)
RETURNS VARCHAR(30)
LANGUAGE plpgsql
AS $$
DECLARE
    v_prefix    VARCHAR(20);
    v_next      BIGINT;
    v_padding   SMALLINT;
    v_number    VARCHAR(30);
BEGIN
    -- Lock the sequence row for this org + type (prevents concurrent gaps)
    SELECT prefix, next_number, padding
    INTO v_prefix, v_next, v_padding
    FROM core.document_sequence
    WHERE org_id = p_org_id AND document_type = p_document_type
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'No document sequence configured for org % type %',
            p_org_id, p_document_type;
    END IF;

    -- Build the number string: PREFIX + zero-padded number
    v_number := v_prefix || LPAD(v_next::TEXT, v_padding, '0');

    -- Increment
    UPDATE core.document_sequence
    SET next_number = next_number + 1,
        updated_at = NOW()
    WHERE org_id = p_org_id AND document_type = p_document_type;

    RETURN v_number;
END;
$$;

COMMENT ON FUNCTION core.next_document_number
IS 'Thread-safe sequential document number generator. Uses SELECT FOR UPDATE to prevent gaps.';

-- ──────────────────────────────────────────────
-- 10c2. Get Next Document Number (Raw)
-- ──────────────────────────────────────────────
-- Returns just the next sequential number (without prefix)
-- Used by banking module for payment numbering

CREATE OR REPLACE FUNCTION core.get_next_document_number(
    p_org_id UUID,
    p_document_type VARCHAR(30)
)
RETURNS BIGINT
LANGUAGE plpgsql
AS $$
DECLARE
    v_next BIGINT;
BEGIN
    -- Lock the sequence row for this org + type (prevents concurrent gaps)
    SELECT next_number
    INTO v_next
    FROM core.document_sequence
    WHERE org_id = p_org_id AND document_type = p_document_type
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'No document sequence configured for org % type %',
            p_org_id, p_document_type;
    END IF;

    -- Increment
    UPDATE core.document_sequence
    SET next_number = next_number + 1,
        updated_at = NOW()
    WHERE org_id = p_org_id AND document_type = p_document_type;

    RETURN v_next;
END;
$$;

COMMENT ON FUNCTION core.get_next_document_number
IS 'Returns next sequential number (without prefix) for banking payment numbering.';

-- ──────────────────────────────────────────────
-- 10d. Validate Journal Entry Balance
-- ──────────────────────────────────────────────
-- 10d. Validate Journal Entry Balance
-- ──────────────────────────────────────────────
-- Called after all lines are inserted for an entry.
-- Ensures total debits = total credits in base currency.
-- P236 (v1.2.77, LSG11-M02/LSG15-M02): TWO further arms — the
-- per-line base-vs-transaction consistency (base = round(transaction
-- × rate, 4): a one-sided transaction line with balanced zero base
-- columns previously COMMITted — the audit's live probe) and the
-- per-currency transaction balance (every NON-BASE currency group
-- balances in its own currency; the base group is exempt — the P96
-- FX rounding line is one-sided in the base group BY DESIGN).

CREATE OR REPLACE FUNCTION journal.validate_balance(
    p_entry_id UUID
)
RETURNS BOOLEAN
LANGUAGE plpgsql
AS $$
DECLARE
    v_total_debit   NUMERIC(19,4);
    v_total_credit  NUMERIC(19,4);
    v_diff          NUMERIC(19,4);
    v_bad_line      RECORD;
    v_bad_group     RECORD;
    v_base_currency CHAR(3);
BEGIN
    SELECT COALESCE(SUM(base_debit), 0),
           COALESCE(SUM(base_credit), 0)
    INTO v_total_debit, v_total_credit
    FROM journal.line
    WHERE entry_id = p_entry_id;

    v_diff := ABS(v_total_debit - v_total_credit);

    -- P96/A17 (v1.2.7): the balance contract is EXACT. The pre-v1.2.7
    -- 0.0001 tolerance waved real imbalances through (the independent
    -- audit's probe P7 committed a 100.0001/100.0000 entry) while
    -- multi-line FX conversions could STILL exceed it (per-line 4-dp
    -- money() rounding leaves up to n x 0.00005 of residue). The
    -- service layer (create_entry) now posts the FX conversion residue
    -- as an explicit rounding line on 6990 Rounding Difference — the
    -- trigger accepts nothing but exact equality on either side.
    IF v_diff <> 0 THEN
        RAISE EXCEPTION 'Journal entry % is UNBALANCED. Debit=%, Credit=%, Diff=%',
            p_entry_id, v_total_debit, v_total_credit, v_diff;
    END IF;

    -- P236 arm 2 (v1.2.77): per-line base-vs-transaction consistency.
    -- base_debit must equal round(debit x exchange_rate, 4) and
    -- base_credit must equal round(credit x exchange_rate, 4) — the
    -- money() ROUND_HALF_UP discipline the service posts (PG's
    -- round(numeric, 4) is half-away-from-zero on the non-negative
    -- operands the chk_* constraints guarantee). A forged line whose
    -- base columns disagree with its transaction columns is refused
    -- at COMMIT (previously only the base-total arm ran — a one-sided
    -- transaction pair with zero base columns slid through).
    FOR v_bad_line IN
        SELECT line_number, currency, debit, credit, exchange_rate,
               base_debit, base_credit
        FROM journal.line
        WHERE entry_id = p_entry_id
          AND (base_debit <> round(debit * exchange_rate, 4)
               OR base_credit <> round(credit * exchange_rate, 4))
    LOOP
        RAISE EXCEPTION
            'Journal entry % line % (%): the base columns disagree with the transaction columns — base must equal round(transaction x rate, 4) (base_debit=% vs %, base_credit=% vs %).',
            p_entry_id, v_bad_line.line_number, v_bad_line.currency,
            v_bad_line.base_debit, round(v_bad_line.debit * v_bad_line.exchange_rate, 4),
            v_bad_line.base_credit, round(v_bad_line.credit * v_bad_line.exchange_rate, 4);
    END LOOP;

    -- P236 arm 3 (v1.2.77): per-currency transaction balance. Every
    -- NON-BASE currency group must balance in its own currency (the
    -- P82 doctrine — "a foreign-currency entry now balances in BOTH
    -- dimensions"). The base-currency group is EXEMPT: the P96 FX
    -- rounding line is one-sided in the base group BY DESIGN (it
    -- closes the conversion residue the foreign lines' base columns
    -- carry); with arms 1+2 holding, the base group's transaction
    -- imbalance provably equals that residue and nothing else.
    SELECT o.base_currency INTO v_base_currency
    FROM core.organisation o
    JOIN journal.entry e ON e.org_id = o.id
    WHERE e.id = p_entry_id;

    FOR v_bad_group IN
        SELECT currency, SUM(debit) AS d, SUM(credit) AS c
        FROM journal.line
        WHERE entry_id = p_entry_id
          AND currency <> v_base_currency
        GROUP BY currency
        HAVING SUM(debit) <> SUM(credit)
    LOOP
        RAISE EXCEPTION
            'Journal entry % is UNBALANCED in % — the transaction columns must balance within the entry per currency (debit=%, credit=%).',
            p_entry_id, v_bad_group.currency, v_bad_group.d, v_bad_group.c;
    END LOOP;

    RETURN TRUE;
END;
$$;

COMMENT ON FUNCTION journal.validate_balance
    IS 'Validates that a journal entry balances (debits = credits in base currency, per-line base = round(transaction x rate, 4), and per-currency transaction balance for non-base currencies). Raises exception if not.';


-- ──────────────────────────────────────────────
-- 10d-ext-a. Period-Window Backstop (P236, v1.2.77)
-- ──────────────────────────────────────────────
-- LSG11-M03/LSG15-M03: no DB constraint tied journal.entry.entry_date
-- to its fiscal period's window — a direct SQL INSERT (or an app-level
-- bug) could post an entry dated outside the period it references.
-- The service auto-detects the period from the date (P82) and
-- validates a provided one; this trigger is the DB-level backstop
-- (the P234/P235 doctrine: service gates + DB backstop).

CREATE OR REPLACE FUNCTION journal.enforce_period_date_window()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_start DATE;
    v_end   DATE;
BEGIN
    SELECT start_date, end_date INTO v_start, v_end
    FROM core.fiscal_period
    WHERE id = NEW.fiscal_period_id;

    IF v_start IS NULL THEN
        RAISE EXCEPTION
            'Journal entry % references a fiscal period that does not exist (%).',
            NEW.id, NEW.fiscal_period_id;
    END IF;

    IF NEW.entry_date < v_start OR NEW.entry_date > v_end THEN
        RAISE EXCEPTION
            'Journal entry % is dated % but its fiscal period runs % to % — the entry date must lie inside the referenced fiscal period''s window.',
            NEW.id, NEW.entry_date, v_start, v_end;
    END IF;

    RETURN NEW;
END;
$$;

COMMENT ON FUNCTION journal.enforce_period_date_window
    IS 'BEFORE INSERT OR UPDATE backstop: journal.entry.entry_date must lie within the referenced fiscal period''s [start_date, end_date] window (P236, v1.2.77).';


-- ──────────────────────────────────────────────
-- 10d-ext-b. Posting-Txid INSERT Force (P236, v1.2.77)
-- ──────────────────────────────────────────────
-- LSG11-L01: journal.entry.posting_txid carried DEFAULT txid_current()
-- but was client-writable at INSERT (the P227 immutability trigger
-- guards UPDATE only) — a forged lineage value persisted as immutable
-- false evidence. This BEFORE INSERT trigger coerces the value to the
-- ACTUAL posting transaction id unconditionally: the honest DEFAULT's
-- value is byte-identical, and the backfill sentinel 0 becomes a
-- BACKFILL-ONLY artifact (the v1.2.69 rung's UPDATE ... WHERE
-- posting_txid IS NULL path on upgraded hosts — the only legal mint).

CREATE OR REPLACE FUNCTION journal.force_posting_txid()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.posting_txid := txid_current();
    RETURN NEW;
END;
$$;

COMMENT ON FUNCTION journal.force_posting_txid
    IS 'BEFORE INSERT backstop: journal.entry.posting_txid is always the ACTUAL posting transaction id (txid_current()) — a client-supplied lineage value never persists (P236, v1.2.77).';

DROP TRIGGER IF EXISTS trg_journal_entry_period_window ON journal.entry;
CREATE TRIGGER trg_journal_entry_period_window
    BEFORE INSERT OR UPDATE ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.enforce_period_date_window();

DROP TRIGGER IF EXISTS trg_journal_entry_txid_force ON journal.entry;
CREATE TRIGGER trg_journal_entry_txid_force
    BEFORE INSERT ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.force_posting_txid();


-- ──────────────────────────────────────────────
-- 10d-ext. Journal Balance Validation Trigger (DEFERRED)
-- ──────────────────────────────────────────────
-- Uses CONSTRAINT TRIGGER with DEFERRABLE INITIALLY DEFERRED so that
-- balance is checked at COMMIT time, after all lines are inserted.

CREATE OR REPLACE FUNCTION journal.validate_entry_balance_on_line()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    PERFORM journal.validate_balance(NEW.entry_id);
    RETURN NEW;
END;
$$;

COMMENT ON FUNCTION journal.validate_entry_balance_on_line()
    IS 'Deferred trigger function: validates journal entry balance after all lines are inserted.';


-- ──────────────────────────────────────────────
-- 10e. Compute GST F5 Return from Journal Data
-- ──────────────────────────────────────────────

CREATE OR REPLACE FUNCTION gst.compute_f5_return(
    p_org_id            UUID,
    p_period_start      DATE,
    p_period_end        DATE,
    -- P156 (v1.2.42, audit 1's M-09): the reg 29(3) incidental-exempt
    -- declaration for the period — deducted from the DENOMINATOR
    -- (the formula's N2/N3). The twin creates its own row, so the
    -- operator's declaration must arrive as an input (0 = none).
    p_incidental_exempt NUMERIC DEFAULT 0
)
RETURNS UUID
LANGUAGE plpgsql
AS $$
DECLARE
    v_return_id     UUID;
    v_box1          NUMERIC(19,4) := 0;
    v_box2          NUMERIC(19,4) := 0;
    v_box3          NUMERIC(19,4) := 0;
    v_exempt_reg33  NUMERIC(19,4) := 0;
    v_reg35         BOOLEAN := FALSE;
    v_box5          NUMERIC(19,4) := 0;
    v_box6          NUMERIC(19,4) := 0;
    v_box7          NUMERIC(19,4) := 0;
    v_box9          NUMERIC(19,4) := 0;
    v_box10         NUMERIC(19,4) := 0;
    v_box11         NUMERIC(19,4) := 0;
    v_box12         NUMERIC(19,4) := 0;
    v_box13         NUMERIC(19,4) := 0;
    -- P183 (v1.2.49, ADR-P183): the disclosed reconciliation pair —
    -- the pre-P183 document-sum basis + the GL-figure variance
    v_box13_document_basis NUMERIC(19,4) := 0;
    v_box13_gl_variance    NUMERIC(19,4) := 0;
    -- P226 (v1.2.69, report 2's LSG10-L03): the out-of-scope
    -- document-sum — the KNOWN reconciling item subtracted before the
    -- variance (an OS supply is revenue the GL read includes but no
    -- F5 supply box can carry — explained divergence, never a
    -- REVIEWED-forcing variance)
    v_box13_out_of_scope   NUMERIC(19,4) := 0;
    v_box14         NUMERIC(19,4) := 0;
    v_box15         NUMERIC(19,4) := 0;
    -- P109 (v1.2.17): the partial-exemption apportionment — the standard
    -- method (IRAS e-Tax Guide "GST: Partial Exemption and Input Tax
    -- Recovery" para 7.1/7.2): residual input tax apportioned by
    -- (value of taxable supplies / value of total supplies), the ratio
    -- rounded to the nearest whole percent; the De Minimis rule (reg 28,
    -- para 3.2) disclosed as a flag, never auto-claimed.
    v_residual      NUMERIC(19,4) := 0;
    v_taxable       NUMERIC(19,4) := 0;
    v_total         NUMERIC(19,4) := 0;
    v_non_reg33     NUMERIC(19,4) := 0;
    v_rate          SMALLINT;
    v_apportioned   NUMERIC(19,4) := 0;
    v_months        SMALLINT := 1;
    v_de_minimis    BOOLEAN := FALSE;
    v_filing_due    DATE;
    -- P193 (v1.2.53, report 2's H-03): the IGDS gate the Python truth
    -- carries — the 18/20 derivation below consults the org's own
    -- igds_approved, so the general filer's form keeps the fifteen-box
    -- shape (the pre-rung twin derived the pair for EVERY org).
    v_igds          BOOLEAN := FALSE;
    -- P148 (v1.2.37): the RC aggregation (the P95 deemed-supply + the
    -- P145 basis exclusion)
    v_rc_value     NUMERIC(19,4) := 0;
    v_rc_gst       NUMERIC(19,4) := 0;
BEGIN
    -- Filing due date: one month after period end
    v_filing_due := (p_period_end + INTERVAL '1 month')::DATE;

    -- ═══════════════════════════════════════════
    -- NOTE: ALL queries below exclude BCRS deposit lines
    -- BCRS deposits are NOT supplies and must NOT appear in any F5 box
    -- ═══════════════════════════════════════════

    -- ═══════════════════════════════════════════
    -- SALES DOCUMENTS (Invoices + Debit Notes, minus Credit Notes)
    -- ═══════════════════════════════════════════

    -- Box 1: Standard-rated supplies (value excl. GST)
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE')
                THEN COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            WHEN d.document_type = 'SALES_CREDIT_NOTE'
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box1
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE', 'SALES_CREDIT_NOTE')
        AND tc.f5_supply_box = 1
        AND dl.is_bcrs_deposit = FALSE;           -- ← BCRS exclusion

    -- Box 2: Zero-rated supplies
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE')
                THEN COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            WHEN d.document_type = 'SALES_CREDIT_NOTE'
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box2
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE', 'SALES_CREDIT_NOTE')
        AND tc.f5_supply_box = 2
        AND dl.is_bcrs_deposit = FALSE;

    -- Box 3: Exempt supplies
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE')
                THEN COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            WHEN d.document_type = 'SALES_CREDIT_NOTE'
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box3
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE', 'SALES_CREDIT_NOTE')
        AND tc.f5_supply_box = 3
        AND dl.is_bcrs_deposit = FALSE;

    -- P156 (v1.2.42, audit 1's M-09): the regulation-33 portion of the
    -- exempt supplies — the same shape as Box 3 restricted to the codes
    -- the seed marks is_reg33_exempt (ES33; the P123 catalogue split
    -- the compute finally consumes). Box 3 keeps EVERY exempt supply
    -- (the F5 box rule); this figure rides its own column and the
    -- numerator of the apportionment formula when the Regulation 35
    -- Test passes (IRAS e-Tax Guide "GST: Partial Exemption and Input
    -- Tax Recovery" (9th ed.), paras 4.1-4.2 + 7.1(d)(i)).
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE')
                THEN COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            WHEN d.document_type = 'SALES_CREDIT_NOTE'
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE 0
        END
    ), 0)
    INTO v_exempt_reg33
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE', 'SALES_CREDIT_NOTE')
        AND tc.f5_supply_box = 3
        AND tc.is_reg33_exempt = TRUE
        AND dl.is_bcrs_deposit = FALSE;

    -- ═══════════════════════════════════════════
    -- PURCHASE DOCUMENTS
    -- ═══════════════════════════════════════════

    -- Box 5: Total taxable purchases
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type = 'PURCHASE_INVOICE'
                THEN COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            WHEN d.document_type IN ('PURCHASE_CREDIT_NOTE', 'PURCHASE_DEBIT_NOTE')
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box5
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('PURCHASE_INVOICE', 'PURCHASE_DEBIT_NOTE', 'PURCHASE_CREDIT_NOTE')
        AND tc.f5_purchase_box = 5
        AND dl.is_bcrs_deposit = FALSE;

    -- ═══════════════════════════════════════════
    -- TAX AMOUNTS
    -- ═══════════════════════════════════════════

    -- Box 6: Output tax due
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE')
                THEN COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
            WHEN d.document_type = 'SALES_CREDIT_NOTE'
                THEN -COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box6
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE', 'SALES_CREDIT_NOTE')
        AND tc.f5_tax_box = 6
        AND dl.is_bcrs_deposit = FALSE;

    -- Box 7: Input tax claimable (only claimable codes, exclude blocked)
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type = 'PURCHASE_INVOICE'
                THEN COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
            WHEN d.document_type IN ('PURCHASE_CREDIT_NOTE', 'PURCHASE_DEBIT_NOTE')
                THEN -COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box7
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('PURCHASE_INVOICE', 'PURCHASE_DEBIT_NOTE', 'PURCHASE_CREDIT_NOTE')
        AND tc.f5_tax_box = 7
        AND tc.is_claimable = TRUE
        AND dl.is_bcrs_deposit = FALSE;

    -- ═══════════════════════════════════════════
    -- P109 (v1.2.17): the residual input-tax pool — the mixed-use codes
    -- (is_residual_input_tax) never claim Box 7 by code (is_claimable =
    -- FALSE above); the claim is the standard method's job, applied after
    -- every box is known.
    -- ═══════════════════════════════════════════

    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type = 'PURCHASE_INVOICE'
                THEN COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
            WHEN d.document_type IN ('PURCHASE_CREDIT_NOTE', 'PURCHASE_DEBIT_NOTE')
                THEN -COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
            ELSE 0
        END
    ), 0)
    INTO v_residual
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('PURCHASE_INVOICE', 'PURCHASE_DEBIT_NOTE', 'PURCHASE_CREDIT_NOTE')
        AND tc.is_residual_input_tax = TRUE
        AND dl.is_bcrs_deposit = FALSE;

    -- the standard method (IRAS para 7.1): taxable = Box 1 + Box 2,
    -- total = Box 1 + Box 2 + Box 3 (out-of-scope supplies never
    -- entered the boxes — the guide's numerator/denominator); the
    -- ratio rounds to the nearest WHOLE percent (para 7.2; ROUND on
    -- numeric is half-away-from-zero — identical to the Python
    -- Decimal ROUND_HALF_UP on the non-negative domain).
    -- P148 (v1.2.37): the P145 RC-excluded basis — the RC value
    -- leaves the numerator AND the denominator (IRAS "GST: Partial
    -- Exemption and Input Tax Recovery" (6th ed.), N1 under the
    -- formula; the RC guide (2nd ed.) fn to §4.1.4 — the Python
    -- truth's own exclusion)
    -- P156 (v1.2.42, audit 1's M-09): the completed standard method —
    -- the Regulation 35 Test (IRAS e-Tax Guide (9th ed.), para 6.2:
    -- the NON-reg-33 exempt supplies do not exceed 5% of the period's
    -- taxable + exempt total, the fn-4 basis = the P145 N1-excluded
    -- taxable) selects the formula branch (para 7.1(d)(i)/(ii)):
    --   satisfied  → numerator = taxable + regulation 33 exempt
    --   failed     → numerator = taxable alone
    -- and the reg 29(3) incidental-exempt declaration leaves the
    -- DENOMINATOR (the formula's N2/N3) in BOTH branches. The ratio
    -- still rounds to the nearest WHOLE percent (para 7.2).
    -- P228 (W3, v1.2.71): the ORDERING INVARIANT — v_box1 here is the
    -- PRE-RC document sum (the RC deemed-supply joins Box 1 AFTER this
    -- block, at the P95 step below), which is exactly the RC-EXCLUDED
    -- basis the P145 N1 rule demands. The pre-P228 body subtracted
    -- v_rc_value from v_box1 five times here — the variable was still
    -- its := 0 initializer at this point (its only assignment is the
    -- later SELECT INTO), so the terms were always 0 and the result
    -- was correct only by symmetric staleness; a future edit moving
    -- only one of the two RC statements would have silently
    -- double-excluded or double-included RC. The dead terms are gone;
    -- the pre-RC reading is the explicit intent.
    v_non_reg33 := v_box3 - v_exempt_reg33;
    v_reg35 := (
        v_box1 + v_box2 + v_box3 > 0
        AND v_non_reg33 <= 0.05 * (v_box1 + v_box2 + v_box3)
    );
    IF v_reg35 THEN
        v_taxable := v_box1 + v_box2 + v_exempt_reg33;
    ELSE
        v_taxable := v_box1 + v_box2;
    END IF;
    v_total   := v_box1 + v_box2 + v_box3 - p_incidental_exempt;
    IF v_total > 0 THEN
        v_rate := ROUND(v_taxable / v_total * 100);
        v_apportioned := ROUND(v_residual * v_rate / 100, 2);
        v_box7 := v_box7 + v_apportioned;
    ELSE
        -- no supplies in the period: no attribution basis (fail-closed)
        v_rate := NULL;
        v_apportioned := 0;
    END IF;

    -- the De Minimis rule (reg 28, para 3.2): the total value of exempt
    -- supplies does not exceed an average of $40,000 a month AND 5% of
    -- the total taxable+exempt supplies. The flag DISCLOSES only — never
    -- an auto-claim (the longer-period test and the reg 26/27 exclusions
    -- are operator determinations; the box-override path is the remedy).
    v_months := (EXTRACT(YEAR FROM p_period_end) - EXTRACT(YEAR FROM p_period_start)) * 12
              + (EXTRACT(MONTH FROM p_period_end) - EXTRACT(MONTH FROM p_period_start)) + 1;
    IF v_box3 > 0 AND v_total > 0 THEN
        v_de_minimis := (v_box3 <= 40000 * v_months) AND (v_box3 <= 0.05 * v_total);
    END IF;


    -- ═══════════════════════════════════════════
    -- SPECIAL SCHEME BOXES (9-12, 15)
    -- For eligible businesses. Most SMBs will have these as 0.
    -- ═══════════════════════════════════════════

    -- Box 9: Goods imported under MES / 3PL / other approved schemes
    -- P148 (v1.2.37): MANUAL-ONLY (the Python truth's own shape — the
    -- pre-rung twin filled it from ZP purchases, a divergence; the
    -- approved-scheme imports are an operator determination)
    v_box9 := 0;

    -- Box 10: Tourist refund scheme — populated via manual entries
    -- v_box10 remains 0 unless manual journal entries exist

    -- Box 11: Bad debt relief claimed — populated via manual entries
    -- v_box11 remains 0 unless manual entries exist

    -- Box 12: Pre-registration input tax claimed — one-time claim
    -- v_box12 remains 0 unless manual entries exist

    -- ═══════════════════════════════════════════
    -- Box 13: the P&L operating revenue (P183 / ADR-P183 — the GL
    -- journal read on REVENUE-typed accounts); the document-sum below
    -- survives as the DISCLOSED reconciliation basis
    -- ═══════════════════════════════════════════

    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE')
                THEN COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            WHEN d.document_type = 'SALES_CREDIT_NOTE'
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box13_document_basis
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    -- P148 (v1.2.37): only the MAPPED supply lines (Boxes 1/2/3) are
    -- revenue — the out-of-scope line never enters Box 13 (the Python
    -- truth's INNER JOIN + supply-box shape)
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
        AND tc.f5_supply_box IN (1, 2, 3)
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE', 'SALES_CREDIT_NOTE')
        AND dl.is_bcrs_deposit = FALSE;            -- ← BCRS is NOT revenue

    -- The statutory figure: the GL journal read on REVENUE-typed
    -- accounts (the seeded type-4 family — the FK path with the
    -- account_type VARCHAR fallback), netted base_credit - base_debit
    -- (the SGD base columns), the entry date within the window (the
    -- Python truth's _gl_revenue — one implementation basis, one
    -- truth). The IRAS exclusions ride the COA: the type-7
    -- OTHER_INCOME family (grants, disposal gains) and the
    -- asset/liability families never match; journal-only revenue
    -- (manual journals crediting revenue accounts) IS included — the
    -- P&L truth the document-sum can never see.
    SELECT COALESCE(SUM(jl.base_credit - jl.base_debit), 0)
    INTO v_box13
    FROM journal.line jl
    JOIN journal.entry je ON je.id = jl.entry_id
    JOIN coa.account a ON a.id = jl.account_id
    LEFT JOIN coa.account_type at ON at.id = a.account_type_id
    WHERE je.org_id = p_org_id
        AND je.entry_date BETWEEN p_period_start AND p_period_end
        AND COALESCE(at.code, a.account_type) = 'REVENUE';

    -- P226 (v1.2.69, report 2's LSG10-L03): the out-of-scope
    -- document-sum — the SALES-side lines whose tax code carries NO
    -- supply box (the OS family; NULL boxes never enter the
    -- document-sum basis above). Revenue to the GL, invisible to the
    -- F5 boxes: the KNOWN reconciling item. Credit notes net it
    -- identically (the same sign convention the basis carries).
    -- P227 (V3+V4): the SELECT INTO moved ABOVE the variance
    -- assignment (the pre-P227 order computed the variance while
    -- v_box13_out_of_scope was still its := 0 initializer — the OOS
    -- subtraction was dead code and the stored variance read the OOS
    -- revenue as UNEXPLAINED), and the tc.is_output filter DROPPED
    -- (the Python compute's document-side definition is the one truth:
    -- a SALES line mis-coded with an input-side code is a reconciling
    -- item on BOTH sides alike — calculation_service.py's own arm).
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE')
                THEN COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            WHEN d.document_type = 'SALES_CREDIT_NOTE'
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE 0
        END
    ), 0)
    INTO v_box13_out_of_scope
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
        AND tc.f5_supply_box IS NULL
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND d.document_type IN ('SALES_INVOICE', 'SALES_DEBIT_NOTE', 'SALES_CREDIT_NOTE')
        AND dl.is_bcrs_deposit = FALSE;

    v_box13_gl_variance := v_box13 - v_box13_document_basis - v_box13_out_of_scope;

    -- Box 14: Reverse charge supplies — P148 (v1.2.37): the RC
    -- aggregation computes BOTH the value (Box 14) and the output tax
    -- (the P95 deemed-supply: the RC value ALSO enters Box 1 and the
    -- RC output tax Box 6 — the Python truth's own shape)
    -- P158 (v1.2.43, audit 1's L-08): the document-type sign — the
    -- buyer's PURCHASE_DEBIT_NOTE records credit due from the supplier
    -- (IRAS "Invoicing Customers": it "must show the same details
    -- required for credit notes"), so its RC contribution nets like
    -- the credit note's. The pre-existing gap (the Python truth nets
    -- *_CREDIT_NOTE RC lines while this block summed them positively)
    -- closes in the same arm — the two truths, one basis.
    SELECT COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('PURCHASE_CREDIT_NOTE', 'PURCHASE_DEBIT_NOTE')
                THEN -COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
            ELSE COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)
        END
    ), 0),
    COALESCE(SUM(
        CASE
            WHEN d.document_type IN ('PURCHASE_CREDIT_NOTE', 'PURCHASE_DEBIT_NOTE')
                THEN -COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
            ELSE COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
        END
    ), 0)
    INTO v_rc_value, v_rc_gst
    FROM invoicing.document d
    JOIN invoicing.document_line dl ON dl.document_id = d.id
    JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
    WHERE d.org_id = p_org_id
        AND COALESCE(d.tax_point_date, d.document_date) BETWEEN p_period_start AND p_period_end
        AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
        AND tc.is_reverse_charge = TRUE
        AND dl.is_bcrs_deposit = FALSE;

    v_box14 := v_rc_value;
    -- the P95 deemed-supply: the RC value joins Box 1 and its output
    -- tax Box 6 (the pre-rung twin fed Box 14 alone, understating
    -- Boxes 1/6/8 for an RC business)
    v_box1 := v_box1 + v_rc_value;
    v_box6 := v_box6 + v_rc_gst;

    -- Box 15: Supplies made under electronic marketplace provisions
    -- v_box15 remains 0 for most SMBs (marketplace operator obligation)

    -- ═══════════════════════════════════════════
    -- INSERT THE RETURN (all 21 boxes — the current IRAS F5 form)
    -- ═══════════════════════════════════════════

    -- P193 (v1.2.53, report 2's H-03): the org's own IGDS approval is
    -- the 18/20 gate (the Python truth's `if igds_approved:` shape,
    -- carried to the twin's final derivation).
    SELECT COALESCE(o.igds_approved, FALSE)
      INTO v_igds
      FROM core.organisation o
     WHERE o.id = p_org_id;

    -- P148 (v1.2.37): the recompute replaces the period's row (the
    -- pre-rung twin tripped the UNIQUE on a second call). A FILED
    -- return is never touched — the UNIQUE stays the fail-closed
    -- refusal for a filed period (the Python truth's own posture).
    DELETE FROM gst.return
    WHERE org_id = p_org_id
      AND return_type = 'F5'
      AND period_start = p_period_start
      AND period_end = p_period_end
      AND status = 'COMPUTED';

    INSERT INTO gst.return (
        org_id, return_type, period_start, period_end, filing_due_date,
        box1_std_rated_supplies,
        box2_zero_rated_supplies,
        box3_exempt_supplies,
        box4_total_supplies,
        box5_total_taxable_purchases,
        box6_output_tax,
        box7_input_tax_claimable,
        box8_net_gst,
        box9_imports_under_schemes,
        box10_tourist_refund,
        box11_bad_debt_relief,
        box12_pre_reg_input_tax,
        box13_total_revenue,
        box13_document_basis,
        box13_gl_variance,
        box13_out_of_scope,
        box14_reverse_charge_supplies,
        box15_electronic_marketplace,
        box18_net_gst_copy,
        box20_total_tax,
        residual_input_tax,
        apportionment_rate,
        apportioned_input_tax,
        de_minimis_satisfied,
        exempt_reg33_supplies,
        exempt_incidental_supplies,
        reg35_test_satisfied,
        status,
        computed_at
    ) VALUES (
        p_org_id, 'F5', p_period_start, p_period_end, v_filing_due,
        v_box1,
        v_box2,
        v_box3,
        v_box1 + v_box2 + v_box3,               -- Box 4 = 1+2+3
        v_box5,
        v_box6,
        v_box7,                                 -- includes the apportioned residual (P109)
        v_box6 - v_box7,                         -- Box 8 = 6-7 (after the apportionment)
        v_box9,
        v_box10,
        v_box11,
        v_box12,
        v_box13,
        v_box13_document_basis,
        v_box13_gl_variance,
        v_box13_out_of_scope,                    -- P228: the STORED OOS truth
        v_box14,
        v_box15,
        CASE WHEN v_igds THEN v_box6 - v_box7 ELSE 0 END,
                                                -- P99/A11 + P193: Box 18 = Box 8
                                                -- for an IGDS org ONLY (report 2's
                                                -- H-03: the general filer leaves
                                                -- the IGDS section blank)
        CASE WHEN v_igds THEN (v_box6 - v_box7) + 0 ELSE 0 END,
                                                -- Box 20 = Box 18 + Box 19 (0 —
                                                -- manual box), same IGDS gate
        v_residual,                              -- P109: the stored workings
        v_rate,
        v_apportioned,
        v_de_minimis,
        v_exempt_reg33,                          -- P156: the reg-33 split
        p_incidental_exempt,                     -- P156: the reg 29(3) declaration
        v_reg35,                                 -- P156: the Regulation 35 Test
        'COMPUTED',
        NOW()
    )
    RETURNING id INTO v_return_id;

    RETURN v_return_id;
END;
$$;

COMMENT ON FUNCTION gst.compute_f5_return
    IS 'Computes all 21 boxes of the current GST F5 return. Excludes BCRS deposit lines. Boxes 10-12, 15, 16, 17, 19, 21 default to 0 (populated via manual entries for special schemes — the A11 filing capture); boxes 18/20 are the derived pair (v1.2.8/P99).';


-- ──────────────────────────────────────────────
-- 10f. Generate Fiscal Periods for a Fiscal Year
-- ──────────────────────────────────────────────

CREATE OR REPLACE FUNCTION core.generate_fiscal_periods(
    p_fiscal_year_id UUID
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
DECLARE
    v_org_id        UUID;
    v_start_date    DATE;
    v_end_date      DATE;
    v_period_start  DATE;
    v_period_end    DATE;
    v_period_num    SMALLINT := 1;
BEGIN
    SELECT fy.org_id, fy.start_date, fy.end_date
    INTO v_org_id, v_start_date, v_end_date
    FROM core.fiscal_year fy
    WHERE fy.id = p_fiscal_year_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Fiscal year % not found', p_fiscal_year_id;
    END IF;

    v_period_start := v_start_date;

    -- Generate monthly periods
    WHILE v_period_start < v_end_date AND v_period_num <= 12 LOOP
        -- Period ends at end of month or fiscal year end, whichever is earlier
        v_period_end := LEAST(
            (v_period_start + INTERVAL '1 month' - INTERVAL '1 day')::DATE,
            v_end_date
        );

        INSERT INTO core.fiscal_period (
            fiscal_year_id, org_id, period_number,
            start_date, end_date, is_open, is_adjustment
        ) VALUES (
            p_fiscal_year_id, v_org_id, v_period_num,
            v_period_start, v_period_end, TRUE, FALSE
        );

        v_period_num := v_period_num + 1;
        v_period_start := (v_period_end + INTERVAL '1 day')::DATE;
    END LOOP;

    -- Generate period 13 (adjustment period — same dates as last regular period)
    INSERT INTO core.fiscal_period (
        fiscal_year_id, org_id, period_number,
        start_date, end_date, is_open, is_adjustment
    ) VALUES (
        p_fiscal_year_id, v_org_id, 13,
        v_end_date, v_end_date, FALSE, TRUE  -- Single-day period
    );
END;
$$;

COMMENT ON FUNCTION core.generate_fiscal_periods
    IS 'Auto-generates 12 monthly periods + 1 adjustment period for a fiscal year.';


-- ─────────────────────────────────────────────
-- 10b. P207 (v1.2.62) — the org-policy MFA resolver (R8-H3)
-- ─────────────────────────────────────────────
-- The 2026-12-13 audit 4's HIGH finding: the org-policy MFA consult
-- (`enforced_mfa_bindings`) reads `core.organisation_setting` for the
-- `require_mfa_for_roles` knob rows — on the AUTH routes the middleware
-- sets ONLY `app.current_user_id` (no org GUC), and the table's generic
-- SELECT policy is `org_id = core.current_org_id()`, so under the
-- documented `ledgersg_app` serving role the policy query returns NO
-- rows and `bindings` is empty — a factor-less member of a knob-listed
-- role, past the 14-day grace window, is treated as having no enforcing
-- bindings at login/refresh (the fail-open gap in the control meant for
-- otherwise-unprivileged roles).
-- The fix is the audit's own named shape: a narrowly-scoped SECURITY
-- DEFINER resolver that returns ONLY the caller's accepted org/role
-- binding rows — the exact triple the refusal's own disclosure already
-- names (org_id / org_name / role_name), so no new tenant data surfaces;
-- a foreign user's consult returns nothing for other tenants' orgs. The
-- existing RLS policy is UNTOUCHED (the audit's "do not weaken" row).
-- The definer discipline is the audit.append_event precedent (M-6a):
-- owned by the schema-loading superuser (which bypasses RLS — the §19
-- doctrine documents the same for audit.log_change), the pinned
-- search_path, STABLE (a read-only consult).
-- FUNCTION ONLY: no table, no policy, no trigger, no index — the census
-- HOLDS at 42/141 (the P134 role-rung precedent: a function lives in
-- pg_proc, moving neither the information_schema.tables count nor the
-- pg_policies count).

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


-- ============================================================================
-- §11  TRIGGERS
-- ============================================================================

-- ──────────────────────────────────────────────
-- 11a. Generic Audit Trigger Function
-- ──────────────────────────────────────────────
-- Attaches to tables requiring audit logging.
-- Captures old/new state as JSONB, detects changed fields.

CREATE OR REPLACE FUNCTION audit.log_change()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
    v_action        VARCHAR(30);
    v_old_data      JSONB := NULL;
    v_new_data      JSONB := NULL;
    v_changed       TEXT[] := '{}';
    v_org_id        UUID;
    v_entity_id     UUID;
    v_key           TEXT;
BEGIN
    -- Determine action
    IF TG_OP = 'INSERT' THEN
        v_action    := 'CREATE';
        v_new_data  := to_jsonb(NEW);
        
        -- Special case: tables without org_id — P132/M-01 makes the
        -- fallback NAME-GUARDED: only core.organisation anchors its own
        -- id (the row IS the org); every other org-less table
        -- (core.app_user, …) anchors NULL — the honest shape the
        -- schema's own comment sanctions for pre-org rows (never a
        -- wrong UUID in the org column).
        BEGIN
            v_org_id := NEW.org_id;
        EXCEPTION WHEN undefined_column THEN
            IF TG_TABLE_NAME = 'organisation' THEN
                v_org_id := NEW.id;
            ELSE
                v_org_id := NULL;
            END IF;
        END;
        
        v_entity_id := NEW.id;
    ELSIF TG_OP = 'UPDATE' THEN
        v_action    := 'UPDATE';
        v_old_data  := to_jsonb(OLD);
        v_new_data  := to_jsonb(NEW);
        
        BEGIN
            v_org_id := NEW.org_id;
        EXCEPTION WHEN undefined_column THEN
            IF TG_TABLE_NAME = 'organisation' THEN
                v_org_id := NEW.id;
            ELSE
                v_org_id := NULL;
            END IF;
        END;
        
        v_entity_id := NEW.id;

        -- Detect changed fields
        FOR v_key IN SELECT jsonb_object_keys(v_new_data) LOOP
            IF v_old_data->v_key IS DISTINCT FROM v_new_data->v_key THEN
                v_changed := array_append(v_changed, v_key);
            END IF;
        END LOOP;
    ELSIF TG_OP = 'DELETE' THEN
        v_action    := 'DELETE';
        v_old_data  := to_jsonb(OLD);
        
        BEGIN
            v_org_id := OLD.org_id;
        EXCEPTION WHEN undefined_column THEN
            IF TG_TABLE_NAME = 'organisation' THEN
                v_org_id := OLD.id;
            ELSE
                v_org_id := NULL;
            END IF;
        END;
        
        v_entity_id := OLD.id;
    END IF;

    -- P132/M-01: the app_user redaction — the password-change FACT
    -- stays auditable (v_changed was computed on the FULL rows in the
    -- UPDATE branch above); the payload pair drops the hash (the P97
    -- envelope doctrine: no credential at rest — and never in the
    -- immutable trail).
    IF TG_TABLE_NAME = 'app_user' THEN
        v_old_data := v_old_data - 'password';
        v_new_data := v_new_data - 'password';
    END IF;

    -- P133/M-01: the token_hash redaction — the same doctrine for the
    -- single-use token artifacts: the sha256 hex of a claim/reset/
    -- verification token never lands in the immutable trail (the
    -- consumption/expiry FACTS ride changed_fields, computed on the
    -- FULL rows above). gst.peppol_transmission_log.request_hash is a
    -- payload DIGEST, not a credential — it rides unredacted by
    -- design (the rung comment names the distinction).
    IF TG_TABLE_NAME IN ('email_invitation',
                         'password_reset_token',
                         'email_verification_token') THEN
        v_old_data := v_old_data - 'token_hash';
        v_new_data := v_new_data - 'token_hash';
    END IF;

    -- P136/H-02: the MFA redaction — the same doctrine for the TOTP
    -- artifacts: the sealed secret + the recovery code_hash never land
    -- in the immutable trail (the activation/consumption FACTS ride
    -- changed_fields, computed on the FULL rows above).
    IF TG_TABLE_NAME = 'totp_device' THEN
        v_old_data := v_old_data - 'secret';
        v_new_data := v_new_data - 'secret';
    END IF;
    IF TG_TABLE_NAME = 'totp_recovery_code' THEN
        v_old_data := v_old_data - 'code_hash';
        v_new_data := v_new_data - 'code_hash';
    END IF;

    -- P139/H-02: the passkey redaction — the SEALED server challenge
    -- never lands in the immutable trail (a challenge at rest is a
    -- live secret until its ceremony consumes it); the COSE public key
    -- rides redacted too (it is public by design, but it is bulk and
    -- useless to the trail — the consumption FACTS ride
    -- changed_fields on the FULL rows above).
    IF TG_TABLE_NAME = 'webauthn_challenge' THEN
        v_old_data := v_old_data - 'challenge';
        v_new_data := v_new_data - 'challenge';
    END IF;
    IF TG_TABLE_NAME = 'webauthn_credential' THEN
        v_old_data := v_old_data - 'public_key';
        v_new_data := v_new_data - 'public_key';
    END IF;

    -- Insert audit record
    -- P11/M-8: the INSERT reads the AuditContextMiddleware's per-request
    -- variables (app.client_ip / app.user_agent / app.request_path) into
    -- the context columns — the columns existed but were never populated,
    -- so every row carried NULL ip/user-agent/path. current_setting(..., true)
    -- is NULL when unset (management commands, background jobs) and NULLIF
    -- guards the empty-string edge ('' cannot cast to INET).
    INSERT INTO audit.event_log (
        org_id, user_id, action,
        entity_schema, entity_table, entity_id,
        old_data, new_data, changed_fields,
        ip_address, user_agent, request_path,
        created_at
    ) VALUES (
        v_org_id,
        core.current_user_id(),
        v_action,
        TG_TABLE_SCHEMA,
        TG_TABLE_NAME,
        v_entity_id,
        v_old_data,
        v_new_data,
        v_changed,
        NULLIF(current_setting('app.client_ip', true), '')::INET,
        NULLIF(current_setting('app.user_agent', true), ''),
        NULLIF(current_setting('app.request_path', true), ''),
        NOW()
    );

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$;

COMMENT ON FUNCTION audit.log_change()
    IS 'Generic audit trigger. Captures before/after state as JSONB with changed field detection.';


-- ──────────────────────────────────────────────
-- 11b. Attach Audit Triggers to Critical Tables
-- ──────────────────────────────────────────────

-- Organisation changes
CREATE TRIGGER trg_audit_organisation
    AFTER INSERT OR UPDATE OR DELETE ON core.organisation
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Invoice document changes
CREATE TRIGGER trg_audit_document
    AFTER INSERT OR UPDATE OR DELETE ON invoicing.document
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Invoice line changes
CREATE TRIGGER trg_audit_document_line
    AFTER INSERT OR UPDATE OR DELETE ON invoicing.document_line
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Journal entries (should only be INSERT, never UPDATE/DELETE)
CREATE TRIGGER trg_audit_journal_entry
    AFTER INSERT ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Journal lines (should only be INSERT)
CREATE TRIGGER trg_audit_journal_line
    AFTER INSERT ON journal.line
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- GST returns (P119: DELETE coverage too — a statutory row's delete is
-- refused by the §11e guard before it ever reaches here, so every
-- surviving DELETE audit row is a legitimately deletable non-statutory
-- row, and its audit row is the surviving evidence)
DROP TRIGGER IF EXISTS trg_audit_gst_return ON gst.return;
CREATE TRIGGER trg_audit_gst_return
    AFTER INSERT OR UPDATE OR DELETE ON gst.return
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Payments
CREATE TRIGGER trg_audit_payment
    AFTER INSERT OR UPDATE OR DELETE ON banking.payment
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Contact changes
CREATE TRIGGER trg_audit_contact
    AFTER INSERT OR UPDATE OR DELETE ON invoicing.contact
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- P126 (v1.2.26, audit 1's M-03): the audit-coverage extension —
-- the six tables the audit named ("Chart-of-accounts edits, tax-code
-- edits, fiscal year/period state, and organisation GST settings …
-- have no audit trigger"). Each rides the SAME generic SECURITY
-- DEFINER audit.log_change() (action, snapshots, the changed-field
-- diff, the org resolved from the row, the actor from the request
-- GUCs) and re-adds via DROP+CREATE — the §13 ladder's re-run
-- idempotence contract (the P119 pattern). No function change: the
-- org-less fallback already covers system rows (NULL org_id audits
-- as NULL — the tax-code and role system rows).

-- Chart-of-accounts edits (the auditor's who-changed-the-account-type)
DROP TRIGGER IF EXISTS trg_audit_account ON coa.account;
CREATE TRIGGER trg_audit_account
    AFTER INSERT OR UPDATE OR DELETE ON coa.account
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Tax-code edits (the rate table behind every statutory box)
DROP TRIGGER IF EXISTS trg_audit_tax_code ON gst.tax_code;
CREATE TRIGGER trg_audit_tax_code
    AFTER INSERT OR UPDATE OR DELETE ON gst.tax_code
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Fiscal year state
DROP TRIGGER IF EXISTS trg_audit_fiscal_year ON core.fiscal_year;
CREATE TRIGGER trg_audit_fiscal_year
    AFTER INSERT OR UPDATE OR DELETE ON core.fiscal_year
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Fiscal period state (the audit's own "who closed a period")
DROP TRIGGER IF EXISTS trg_audit_fiscal_period ON core.fiscal_period;
CREATE TRIGGER trg_audit_fiscal_period
    AFTER INSERT OR UPDATE OR DELETE ON core.fiscal_period
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Memberships (grants, role changes, removals — the security
-- surface; complementary to the app-level critical emission, which
-- carries the actor + IP through the SECURITY DEFINER writer)
DROP TRIGGER IF EXISTS trg_audit_user_organisation ON core.user_organisation;
CREATE TRIGGER trg_audit_user_organisation
    AFTER INSERT OR UPDATE OR DELETE ON core.user_organisation
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Roles (the permission definitions themselves)
DROP TRIGGER IF EXISTS trg_audit_role ON core.role;
CREATE TRIGGER trg_audit_role
    AFTER INSERT OR UPDATE OR DELETE ON core.role
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- P131 (v1.2.27, audit 2's M-01 — the first ladder rung): the four
-- banking/invoicing tables the audit's own ladder named next. The
-- banking domain closes here (payment was covered since the P11 era):
-- bank_account (the reconciliation anchor — every import + statement
-- mutation now reconstructable), bank_transaction (the imported
-- statement rows — direct writers leave evidence now), and
-- payment_allocation (the cash-application mutations — the
-- allocate/unallocate movements). The invoicing remainder:
-- document_attachment (the document's supporting files). Each rides
-- the SAME generic SECURITY DEFINER audit.log_change() and re-adds via
-- DROP+CREATE — the §13 ladder's re-run idempotence contract (the
-- P119/P126 pattern). DB audit coverage: 14 → 18 tables.

-- Bank accounts (the import + reconciliation anchor)
DROP TRIGGER IF EXISTS trg_audit_bank_account ON banking.bank_account;
CREATE TRIGGER trg_audit_bank_account
    AFTER INSERT OR UPDATE OR DELETE ON banking.bank_account
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Imported statement rows (the bank_transaction feed)
DROP TRIGGER IF EXISTS trg_audit_bank_transaction ON banking.bank_transaction;
CREATE TRIGGER trg_audit_bank_transaction
    AFTER INSERT OR UPDATE OR DELETE ON banking.bank_transaction
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Payment allocations (the cash-application movements)
DROP TRIGGER IF EXISTS trg_audit_payment_allocation ON banking.payment_allocation;
CREATE TRIGGER trg_audit_payment_allocation
    AFTER INSERT OR UPDATE OR DELETE ON banking.payment_allocation
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Document attachments (the invoicing remainder)
DROP TRIGGER IF EXISTS trg_audit_document_attachment ON invoicing.document_attachment;
CREATE TRIGGER trg_audit_document_attachment
    AFTER INSERT OR UPDATE OR DELETE ON invoicing.document_attachment
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- P132 (v1.2.28, audit 2's M-01 — the second ladder rung): the six
-- core/gst tables the P131 §4 register named next. The core domain:
-- app_user (the auth-identity mutations — a direct-SQL writer on the
-- user row leaves evidence now, org-anchored NULL per the name-guarded
-- org-less fallback, with the password hash REDACTED from the payload:
-- the change FACT rides changed_fields, the hash never lands in the
-- trail — the P97 envelope doctrine), exchange_rate (the FX globals —
-- the FX history is reconstructable), document_sequence (the
-- gap-free numbering), organisation_setting (the key-value config).
-- The gst-domain remainder: threshold_snapshot (the registration-
-- threshold evidence) and organisation_peppol_settings (the Peppol
-- credentials row — the SEALED envelope rides the payload; the
-- plaintext never does). core.currency is EXCLUDED by design
-- (registered forward): its PK is code CHAR(3), not a UUID — the
-- row shape needs a deliberate design call, not a trigger. Each rides
-- the SAME generic SECURITY DEFINER audit.log_change() and re-adds
-- via DROP+CREATE — the §13 ladder's re-run idempotence contract
-- (the P119/P126/P131 pattern). DB audit coverage: 18 → 24 tables.

-- The CREATE OR REPLACE above re-creates the shared writer: the §17g
-- search_path PIN rides with it here (idempotent — an existing host
-- applying the §13 rung keeps the M-6a pin; §17g's ALTER below is
-- the fresh-install path, this one the rung path).
ALTER FUNCTION audit.log_change() SET search_path = pg_catalog, audit, public;

-- The application user (the auth identity — org-less, redacted)
DROP TRIGGER IF EXISTS trg_audit_app_user ON core.app_user;
CREATE TRIGGER trg_audit_app_user
    AFTER INSERT OR UPDATE OR DELETE ON core.app_user
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Exchange rates (the FX globals)
DROP TRIGGER IF EXISTS trg_audit_exchange_rate ON core.exchange_rate;
CREATE TRIGGER trg_audit_exchange_rate
    AFTER INSERT OR UPDATE OR DELETE ON core.exchange_rate
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Document sequences (the gap-free numbering)
DROP TRIGGER IF EXISTS trg_audit_document_sequence ON core.document_sequence;
CREATE TRIGGER trg_audit_document_sequence
    AFTER INSERT OR UPDATE OR DELETE ON core.document_sequence
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Organisation settings (the key-value config)
DROP TRIGGER IF EXISTS trg_audit_organisation_setting ON core.organisation_setting;
CREATE TRIGGER trg_audit_organisation_setting
    AFTER INSERT OR UPDATE OR DELETE ON core.organisation_setting
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- GST threshold snapshots (the registration-threshold evidence)
DROP TRIGGER IF EXISTS trg_audit_threshold_snapshot ON gst.threshold_snapshot;
CREATE TRIGGER trg_audit_threshold_snapshot
    AFTER INSERT OR UPDATE OR DELETE ON gst.threshold_snapshot
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Peppol settings (the credentials row — the envelope rides sealed)
DROP TRIGGER IF EXISTS trg_audit_organisation_peppol_settings ON gst.organisation_peppol_settings;
CREATE TRIGGER trg_audit_organisation_peppol_settings
    AFTER INSERT OR UPDATE OR DELETE ON gst.organisation_peppol_settings
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();


-- ──────────────────────────────────────────────
-- 11c. Prevent Journal Entry Mutation Trigger
-- ──────────────────────────────────────────────
-- Journal entries are immutable. Only the is_reversed flag may be updated.

CREATE OR REPLACE FUNCTION journal.prevent_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    -- Allow only is_reversed and reversed_by_id to change
    -- P95/A08: the FULL header is immutable. The pre-P95 trigger pinned
    -- only entry_number/entry_date/narration/source_type/source_id/
    -- posted_by — the independent audit's P8 probe updated reference,
    -- posted_at and fiscal_period_id (including a CROSS-ORG period) and
    -- flipped is_reversed/reversed_by_id without any reversal entry.
    IF OLD.entry_number IS DISTINCT FROM NEW.entry_number
       OR OLD.entry_date IS DISTINCT FROM NEW.entry_date
       OR OLD.narration IS DISTINCT FROM NEW.narration
       OR OLD.source_type IS DISTINCT FROM NEW.source_type
       OR OLD.source_id IS DISTINCT FROM NEW.source_id
       OR OLD.posted_by IS DISTINCT FROM NEW.posted_by
       OR OLD.reference IS DISTINCT FROM NEW.reference
       OR OLD.posted_at IS DISTINCT FROM NEW.posted_at
       OR OLD.fiscal_year_id IS DISTINCT FROM NEW.fiscal_year_id
       OR OLD.fiscal_period_id IS DISTINCT FROM NEW.fiscal_period_id
       OR OLD.org_id IS DISTINCT FROM NEW.org_id
       OR OLD.reversal_of_id IS DISTINCT FROM NEW.reversal_of_id
       -- P227 (V2): the txid lineage seal's identity column joins the
       -- immutable family — an app-role actor must not re-stamp
       -- posting_txid = txid_current() in the same transaction as a
       -- line INSERT (the re-stamp defeats the v1.2.69 seal). The
       -- NULL-allowance arm keeps the v1.2.69 rung's fresh-load
       -- backfill (NULL -> sentinel 0) legal: the ONLY UPDATE on
       -- journal.entry in this file is that backfill, and it runs
       -- after the column exists (the fresh-load window carries no
       -- other entry UPDATE); post-rung rows are NOT NULL, so live
       -- databases get the full guard.
       OR (OLD.posting_txid IS NOT NULL
           AND OLD.posting_txid IS DISTINCT FROM NEW.posting_txid)
    THEN
        RAISE EXCEPTION 'Journal entry % is immutable. Create a reversal instead.', OLD.id;
    END IF;

    -- The ONLY mutable pair: the legitimate reversal transition.
    -- is_reversed may only move FALSE -> TRUE, and reversed_by_id may
    -- only be set to the reversal entry that itself reverses THIS entry
    -- (reversal_of_id = OLD.id) — a bare self-pointing flip is rejected.
    IF NOT OLD.is_reversed THEN
        IF NEW.is_reversed THEN
            IF NEW.reversed_by_id IS NULL THEN
                RAISE EXCEPTION 'Journal entry % cannot be flagged reversed without its reversal entry.', OLD.id;
            END IF;
            IF NOT EXISTS (
                SELECT 1 FROM journal.entry r
                WHERE r.id = NEW.reversed_by_id AND r.reversal_of_id = OLD.id
            ) THEN
                RAISE EXCEPTION 'Journal entry % may only be reversed by its own reversal entry (reversal_of_id mismatch).', OLD.id;
            END IF;
        END IF;
    ELSE
        -- already reversed: the pair is frozen (no un-reversing, no
        -- re-pointing)
        IF OLD.is_reversed IS DISTINCT FROM NEW.is_reversed
           OR OLD.reversed_by_id IS DISTINCT FROM NEW.reversed_by_id
        THEN
            RAISE EXCEPTION 'Journal entry % is already reversed; the reversal pair is immutable.', OLD.id;
        END IF;
    END IF;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_journal_entry_immutable
    BEFORE UPDATE ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.prevent_mutation();


-- ──────────────────────────────────────────────
-- 11d. Prevent Journal Line Mutation/Deletion
-- ──────────────────────────────────────────────

CREATE OR REPLACE FUNCTION journal.prevent_line_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'Journal lines are immutable. Create a reversal entry instead.';
    ELSIF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Journal lines cannot be deleted. Create a reversal entry instead.';
    END IF;
    RETURN NULL;
END;
$$;

CREATE TRIGGER trg_journal_line_immutable
    BEFORE UPDATE OR DELETE ON journal.line
    FOR EACH ROW EXECUTE FUNCTION journal.prevent_line_mutation();

-- Balance check constraint trigger (DEFERRABLE — fires at transaction commit)
CREATE CONSTRAINT TRIGGER trg_journal_line_balance_check
    AFTER INSERT ON journal.line
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    EXECUTE FUNCTION journal.validate_entry_balance_on_line();


-- ──────────────────────────────────────────────
-- 11e. The Statutory-Record DB-Immutability Layer (P119, v1.2.20)
-- ──────────────────────────────────────────────
-- Audit 1 (2026-12-07) finding H-02 (High, Verified at the DB layer):
-- the journal's immutability triggers stopped at the journal — a FILED
-- gst.return row could be rewritten and deleted at SQL level (with no
-- DELETE audit row), journal.entry HEADERS were deletable (only the
-- lines were protected), and posted invoicing documents carried only
-- application-layer protection. This section extends the same
-- DB-enforced contract to every statutory record. Every statement is
-- idempotent (CREATE OR REPLACE + DROP TRIGGER IF EXISTS) — a v1.2.19
-- host re-runs this block and the §15 REVOKE pair (the §13 ladder rung
-- in docs/DEPLOYMENT.md).

-- (1) gst.return — the filed record is the statutory truth of what was
-- submitted to IRAS. UPDATE: only the amendment transition may touch a
-- FILED/AMENDED row (FILED→AMENDED + the notes trail, byte-identical
-- otherwise — amend_return's own write shape). DELETE: a direct
-- statement is refused for a statutory row; the org-level FK CASCADE
-- (test/GC cleanup) still passes — separated by pg_trigger_depth(),
-- verified live on PG 16/17: a direct DELETE fires this trigger at
-- depth 1, an FK-cascade delete at depth ≥ 2.
CREATE OR REPLACE FUNCTION gst.prevent_filed_return_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.status = 'EXPIRED' AND pg_trigger_depth() <= 1 THEN
            RAISE EXCEPTION
                'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it cannot be deleted — the tombstone preserves the revision history (the successor F7 is the live request for the period).';
        END IF;
        IF OLD.status IN ('FILED', 'AMENDED') AND pg_trigger_depth() <= 1 THEN
            -- P282 (v1.2.96): the AUTHORISED PURGE — the sole
            -- deletion path past the statutory record's permanence
            -- (past the five-year retention floor, not on legal
            -- hold, the purge command's session setting; the audit
            -- row rides the command).
            -- P285/E3 (v1.2.97): the GUC's own gate — the carve-out
            -- now requires the RETENTION ROLE alongside the setting
            -- (the GUC is settable by any session; only the
            -- provisioned operator role holds the grant), and the
            -- floor comparison rides the Singapore civil date
            -- ((now() AT TIME ZONE 'Asia/Singapore')::date — the
            -- app.sgt_date() shape), never the DB timezone's
            -- now()::date.
            IF current_setting('app.retention_purge', true) = 'authorised'
               AND pg_has_role(session_user, 'ledgersg_retention', 'member')
               AND OLD.legal_hold = FALSE
               AND OLD.retention_until IS NOT NULL
               AND OLD.retention_until <= (now() AT TIME ZONE 'Asia/Singapore')::date
            THEN
                RETURN OLD;
            END IF;
            RAISE EXCEPTION
                'A % gst.return row is the statutory record of what was filed with IRAS; it cannot be deleted (corrections go through the amendment flow; the sole exception is the authorised post-floor purge — P282).', OLD.status;
        END IF;
        RETURN OLD;
    END IF;

    IF OLD.status = 'EXPIRED' THEN
        RAISE EXCEPTION
            'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it is terminal and never mutates — the successor F7 is the live request for the period.';
    END IF;

    IF OLD.status IN ('FILED', 'AMENDED') THEN
        -- P282 (v1.2.96): the retention METADATA arm — the derived
        -- stamp + the legal hold are NEVER statutory evidence (the
        -- stamp is computed; the hold is the owner's administrative
        -- flag). An UPDATE that changes only these (+ updated_at)
        -- passes before the evidence comparisons below: the hold's
        -- own toggle path + the rung's own back-fill.
        IF (to_jsonb(OLD) - 'retention_until' - 'legal_hold' - 'updated_at')
            IS NOT DISTINCT FROM
           (to_jsonb(NEW) - 'retention_until' - 'legal_hold' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        -- P336/C4 (v1.2.109, the 2026-12-31_1 report's GST-02): the
        -- transition carries the SAME append-only conditions the
        -- AMENDED-row arm below enforces — the notes may only GROW by
        -- a literal prefix and the filing declaration may only GAIN
        -- entries (JSONB containment). The pre-P336 arm excluded
        -- filing_declaration from the comparison with no containment
        -- test: the statutory declaration could be REWRITTEN across
        -- the transition.
        IF OLD.status = 'FILED'
           AND NEW.status = 'AMENDED'
           AND left(NEW.notes, length(COALESCE(OLD.notes, '')))
               IS NOT DISTINCT FROM COALESCE(OLD.notes, '')
           AND (
               (OLD.filing_declaration IS NULL AND NEW.filing_declaration IS NULL)
               OR (
                   OLD.filing_declaration IS NOT NULL
                   AND OLD.filing_declaration <@ NEW.filing_declaration
               )
           )
           AND (to_jsonb(OLD) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        IF OLD.paid_at IS NULL
           AND (to_jsonb(OLD) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        -- P232 (v1.2.74): the AMENDED-row evidence append —
        -- APPEND-ONLY, enforced at the DB level (the P119 doctrine:
        -- a rewrite is refused): the notes string may only GROW (a
        -- LITERAL prefix append — P233/v1.2.75: the prefix test is
        -- left()/IS NOT DISTINCT FROM, never a LIKE pattern; a
        -- wildcard character inside the historical notes must not
        -- open a rewrite window, and the NULL→text introduction is
        -- sanctioned by the explicit zero-length-prefix argument,
        -- the zero-notes shape of the service stamp) and the
        -- declaration may only GAIN entries (JSONB containment —
        -- the old object must stay whole inside the new one); a
        -- NULL pair stays NULL (an introduction is refused). The
        -- service stamp (the supersession evidence) is the shape
        -- this sanctions.
        IF OLD.status = 'AMENDED'
           AND NEW.status = 'AMENDED'
           AND left(NEW.notes, length(COALESCE(OLD.notes, '')))
               IS NOT DISTINCT FROM COALESCE(OLD.notes, '')
           AND (
               (OLD.filing_declaration IS NULL AND NEW.filing_declaration IS NULL)
               OR (
                   OLD.filing_declaration IS NOT NULL
                   AND OLD.filing_declaration <@ NEW.filing_declaration
               )
           )
           AND (to_jsonb(OLD) - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION
            'A % gst.return row is the statutory record; only the amendment transition (FILED to AMENDED + the notes trail), the one-shot payment recording, or the append-only AMENDED-row evidence (P232) may touch it.', OLD.status;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_gst_return_statutory_immutable ON gst.return;
CREATE TRIGGER trg_gst_return_statutory_immutable
    BEFORE UPDATE OR DELETE ON gst.return
    FOR EACH ROW EXECUTE FUNCTION gst.prevent_filed_return_mutation();

-- (2) journal.entry headers join their lines in the immutability
-- contract — a correction is a reversal entry, never a delete. The
-- journal.line org FK is RESTRICT (an org carrying entries cannot be
-- deleted at all), so no legitimate cascade path exists; the depth
-- check keeps the guard future-proof for any that arrives.
CREATE OR REPLACE FUNCTION journal.prevent_entry_deletion()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF pg_trigger_depth() <= 1 THEN
        RAISE EXCEPTION
            'Journal entries are immutable, headers included — a correction is a reversal entry, never a delete.';
    END IF;
    RETURN OLD;
END;
$$;

DROP TRIGGER IF EXISTS trg_journal_entry_no_delete ON journal.entry;
CREATE TRIGGER trg_journal_entry_no_delete
    BEFORE DELETE ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.prevent_entry_deletion();

-- (3) posted document lines are frozen — once the document leaves
-- DRAFT its figures are the issued record (tax invoice, credit note),
-- EXCEPT the FX base-stamping pair (base_line_amount/base_gst_amount):
-- the P82 stamp in JournalService.post_invoice runs after the header's
-- APPROVED save, so the base columns are the one legitimate
-- post-approval line writer (freezing them too needs the
-- stamp-before-status reorder — registered forward). Everything else
-- (the line's own amounts, tax code, quantity, description) is
-- immutable once issued.
CREATE OR REPLACE FUNCTION invoicing.prevent_line_mutation_when_posted()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF (to_jsonb(OLD) - 'base_line_amount' - 'base_gst_amount' - 'base_total_amount' - 'updated_at')
       IS DISTINCT FROM
       (to_jsonb(NEW) - 'base_line_amount' - 'base_gst_amount' - 'base_total_amount' - 'updated_at')
       AND EXISTS (
        SELECT 1 FROM invoicing.document d
        WHERE d.id = NEW.document_id AND d.status <> 'DRAFT'
    ) THEN
        RAISE EXCEPTION
            'Document lines are frozen once the document leaves DRAFT — a correction is a credit note, never a line edit.';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_document_line_posted_immutable ON invoicing.document_line;
CREATE TRIGGER trg_document_line_posted_immutable
    BEFORE UPDATE ON invoicing.document_line
    FOR EACH ROW EXECUTE FUNCTION invoicing.prevent_line_mutation_when_posted();

-- (4) the legal document number is allocated at approval and is
-- immutable afterwards (IRAS sequential numbering). The status machine,
-- payment columns and void fields stay free — only the number is
-- frozen.
CREATE OR REPLACE FUNCTION invoicing.prevent_number_mutation_when_posted()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF OLD.document_number IS DISTINCT FROM NEW.document_number
       AND NOT (
           NEW.status = 'APPROVED'
           AND OLD.status IN ('DRAFT', 'SENT')
       )
    THEN
        RAISE EXCEPTION
            'The legal document number is allocated at approval and is immutable afterwards (IRAS sequentiality).';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_document_number_immutable ON invoicing.document;
CREATE TRIGGER trg_document_number_immutable
    BEFORE UPDATE ON invoicing.document
    FOR EACH ROW EXECUTE FUNCTION invoicing.prevent_number_mutation_when_posted();


-- ──────────────────────────────────────────────
-- 11f. The GST Period-Lock DB Trigger (P121, v1.2.22)
-- ──────────────────────────────────────────────
-- Audit 2 (2026-12-07) finding H-04 (High): "The GST period lock is
-- application code, not a database trigger — any writer that skips
-- the guard can back-post into a filed period." The service guard
-- (apps/gst/services/period_lock.py::assert_not_gst_locked) covers the
-- three posting paths (JournalService.create_entry, document approve,
-- document void; the payment void transitively); THIS layer is the
-- storage backstop: a writer that skips the guard (a shell, a
-- migration, a future service that forgets the guard) can no longer
-- change the ledger basis inside a FILED/AMENDED period — the filed
-- F5's statutory figures keep matching its ledger. The privileged
-- override is the §11e bypass pattern: a session GUC the service
-- layer NEVER sets (SET ledgersg.period_lock_override = 'on' — the
-- documented operator path for maintenance / voluntary-disclosure
-- corrections). Every statement is idempotent (CREATE OR REPLACE +
-- DROP TRIGGER IF EXISTS) — a v1.2.21 host re-runs this block (the
-- §13 ladder rung in docs/DEPLOYMENT.md).
--
-- P131 (v1.2.27, audit 2's M-03): the override seam gained its
-- attribution + evidence pair (the "dedicated alerting seam" the
-- audit asked for):
--   (1) the TICKET — ledgersg.period_lock_override_ticket, a session
--       GUC the override session MUST set to a non-empty ticket
--       reference; an override without a ticket is REFUSED (an
--       unattributable override never reaches the ledger). The
--       operator contract is the GUC PAIR:
--         SET ledgersg.period_lock_override = 'on';
--         SET ledgersg.period_lock_override_ticket = '<ticket>';
--   (2) the EVIDENCE — trg_period_lock_override_evidence (AFTER
--       INSERT OR UPDATE on journal.line + AFTER INSERT OR UPDATE OF
--       entry_date, org_id on journal.entry — the same event set the
--       gate covers): when the override GUC is on, every written row
--       emits a dedicated audit.event_log row (action
--       PERIOD_LOCK_OVERRIDE) through the SECURITY DEFINER writer
--       audit.append_event, org-anchored on the journal entry (the
--       live org-bearing subject — for a line its parent entry, for
--       an entry itself; the AFTER timing makes the row visible to
--       the org-source SELECT — the BEFORE timing would not see an
--       INSERT's row), new_data carrying the ticket + the write
--       facts, the actor from core.current_user_id() (NULL for a
--       pure psql maintenance session — the honest shape). The
--       emission is ATOMIC with the write (the same transaction —
--       the P126 critical-emission doctrine by construction); the
--       GUC-off path is a no-op (one current_setting read per row).
CREATE OR REPLACE FUNCTION core.enforce_gst_period_lock()
RETURNS trigger AS $$
DECLARE
    v_org_id uuid;
    v_date date;
BEGIN
    -- the privileged seam (the §11e bypass pattern): the application
    -- layer never sets this GUC — only a maintenance session does
    IF current_setting('ledgersg.period_lock_override', true) = 'on' THEN
        -- P131/M-03: the attribution gate — an override session MUST
        -- carry a ticket reference; an unattributable override is
        -- refused (fail-closed: legitimate correction and misuse must
        -- be distinguishable, which requires the record to exist)
        IF NULLIF(btrim(current_setting(
                'ledgersg.period_lock_override_ticket', true)), '') IS NULL THEN
            RAISE EXCEPTION
                'GST-locked: the period-lock override requires a ticket reference — SET ledgersg.period_lock_override_ticket = ''<ticket>'' alongside the override (an unattributable override is refused; the override write is recorded in the audit trail with its ticket)'
                USING ERRCODE = 'check_violation';
        END IF;
        RETURN NEW;
    END IF;

    IF TG_TABLE_NAME = 'entry' THEN
        v_org_id := NEW.org_id;
        v_date := NEW.entry_date;
    ELSE
        SELECT e.org_id, e.entry_date
          INTO v_org_id, v_date
          FROM journal.entry e
         WHERE e.id = NEW.entry_id;
    END IF;

    IF EXISTS (
        SELECT 1
          FROM gst.return r
         WHERE r.org_id = v_org_id
           AND r.status IN ('FILED', 'AMENDED')
           AND v_date BETWEEN r.period_start AND r.period_end
    ) THEN
        RAISE EXCEPTION
            'GST-locked: the period containing % is covered by a FILED/AMENDED F5 return — corrections go through the amendment flow, not back-posting (journal.%.%)',
            v_date, TG_TABLE_NAME, NEW.id
            USING ERRCODE = 'check_violation';
    END IF;

    RETURN NEW;
END $$ LANGUAGE plpgsql;

-- every posting fact: a new line, or a change to an existing line,
-- dated inside a locked period re-bases the ledger — refused
DROP TRIGGER IF EXISTS tg_enforce_gst_period_lock ON journal.line;
CREATE TRIGGER tg_enforce_gst_period_lock
    BEFORE INSERT OR UPDATE ON journal.line
    FOR EACH ROW
    EXECUTE FUNCTION core.enforce_gst_period_lock();

-- the entry itself: creating an entry dated inside a locked period
-- is refused at the header (no orphan headers — the earliest write
-- fails, so a skipped-guard writer leaves nothing behind); re-dating
-- / re-orging an existing entry re-bases its whole posting — the same
-- refusal
DROP TRIGGER IF EXISTS tg_enforce_gst_period_lock ON journal.entry;
CREATE TRIGGER tg_enforce_gst_period_lock
    BEFORE INSERT OR UPDATE OF entry_date, org_id ON journal.entry
    FOR EACH ROW
    EXECUTE FUNCTION core.enforce_gst_period_lock();

-- P131 (v1.2.27, audit 2's M-03): the override EVIDENCE emission —
-- fires on the same event set the gate covers, AFTER the row lands
-- (the org-anchor SELECT must see the row). The function is a no-op
-- when the override GUC is off.
CREATE OR REPLACE FUNCTION audit.period_lock_override_evidence()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_ticket  text;
    v_entry_id uuid;
    v_org_id  uuid;
    v_entry_date date;
    v_moved_from date;
BEGIN
    -- the no-op path: the GUC is UNSET for every ordinary session, and
    -- current_setting(..., true) returns NULL there — a bare <> 'on'
    -- comparison is NULL (not TRUE) and falls THROUGH the guard, emitting
    -- a bogus evidence row on every ordinary journal write. IS DISTINCT
    -- FROM is the NULL-safe form (the P131 test matrix's own live catch).
    IF current_setting('ledgersg.period_lock_override', true) IS DISTINCT FROM 'on' THEN
        RETURN NULL;  -- the no-op path: no override, no evidence row
    END IF;

    v_ticket := NULLIF(btrim(current_setting(
        'ledgersg.period_lock_override_ticket', true)), '');

    IF TG_TABLE_NAME = 'line' THEN
        -- the line has no entry_date of its own — the parent entry is
        -- the write's org-bearing subject (and its date is the fact)
        v_entry_id := NEW.entry_id;
        SELECT e.org_id, e.entry_date INTO v_org_id, v_entry_date
          FROM journal.entry e
         WHERE e.id = NEW.entry_id;
    ELSE
        v_entry_id  := NEW.id;
        v_org_id    := NEW.org_id;
        v_entry_date := NEW.entry_date;
        -- OLD exists only on UPDATE firings — an INSERT has no prior
        -- row to move from (the written date IS the fact)
        IF TG_OP = 'UPDATE' THEN
            v_moved_from := OLD.entry_date;  -- the re-dating pair
        ELSE
            v_moved_from := NULL;
        END IF;
    END IF;

    -- the dedicated row: action PERIOD_LOCK_OVERRIDE on the written
    -- row, org-anchored on the journal entry (the live org-bearing
    -- subject), the ticket + the write facts in new_data. The
    -- append_event writer derives the org from the SAME entry row —
    -- the attribution is always TRUE to a live subject.
    PERFORM audit.append_event(
        core.current_user_id(),
        'PERIOD_LOCK_OVERRIDE',
        'journal', TG_TABLE_NAME, NEW.id,
        'journal', 'entry', v_entry_id,
        NULL,
        jsonb_build_object(
            'ticket', v_ticket,
            'table', TG_TABLE_NAME,
            'row_id', NEW.id,
            'entry_id', v_entry_id,
            'entry_date', to_jsonb(v_entry_date),
            'moved_from', to_jsonb(v_moved_from),
            'override_guc', 'on'
        )
    );
    RETURN NULL;  -- an AFTER trigger: nothing to return
END;
$$;

COMMENT ON FUNCTION audit.period_lock_override_evidence()
    IS 'P131/M-03: the period-lock override evidence emitter — every write that lands under the ledgersg.period_lock_override GUC emits a dedicated PERIOD_LOCK_OVERRIDE audit row (with the ticket reference) through the SECURITY DEFINER writer; a no-op when the override is off.';

DROP TRIGGER IF EXISTS trg_period_lock_override_evidence ON journal.line;
CREATE TRIGGER trg_period_lock_override_evidence
    AFTER INSERT OR UPDATE ON journal.line
    FOR EACH ROW
    EXECUTE FUNCTION audit.period_lock_override_evidence();

DROP TRIGGER IF EXISTS trg_period_lock_override_evidence ON journal.entry;
CREATE TRIGGER trg_period_lock_override_evidence
    AFTER INSERT OR UPDATE OF entry_date, org_id ON journal.entry
    FOR EACH ROW
    EXECUTE FUNCTION audit.period_lock_override_evidence();


-- ============================================================================
-- §12  ROW-LEVEL SECURITY POLICIES
-- ============================================================================
-- Multi-tenant data isolation enforced at the database level.
-- Django middleware sets: SET LOCAL app.current_org_id = '<uuid>';
-- Every query is automatically filtered to the current tenant.

-- ──────────────────────────────────────────────
-- Helper: Apply RLS to a table with org_id column
-- ──────────────────────────────────────────────

-- Enable RLS and create policies for all tenant-scoped tables.
-- We use a DO block for DRY application.

DO $$
DECLARE
    v_table RECORD;
BEGIN
    -- List of all tables that have an org_id column and need RLS
    FOR v_table IN
        SELECT schemaname, tablename
        FROM (VALUES
            -- NOTE: core.organisation is handled separately below (uses 'id' not 'org_id')
            ('core', 'fiscal_year'),
            ('core', 'fiscal_period'),
            ('core', 'exchange_rate'),
            ('core', 'document_sequence'),
            ('core', 'organisation_setting'),
            ('coa', 'account'),
            ('gst', 'return'),
            ('gst', 'threshold_snapshot'),
            ('gst', 'peppol_transmission_log'),
            ('journal', 'entry'),
            ('journal', 'line'),
            ('invoicing', 'contact'),
            ('invoicing', 'document'),
            ('invoicing', 'document_line'),
            ('invoicing', 'document_attachment'),
            ('banking', 'bank_account'),
            ('banking', 'payment'),
            ('banking', 'payment_allocation'),
            ('banking', 'bank_transaction')
        ) AS t(schemaname, tablename)
    LOOP
        -- Enable RLS
        EXECUTE format(
            'ALTER TABLE %I.%I ENABLE ROW LEVEL SECURITY',
            v_table.schemaname, v_table.tablename
        );

        -- Force RLS even for table owner (defense in depth)
        EXECUTE format(
            'ALTER TABLE %I.%I FORCE ROW LEVEL SECURITY',
            v_table.schemaname, v_table.tablename
        );

        -- SELECT policy: user can only see rows belonging to their org
        EXECUTE format(
            'CREATE POLICY rls_select_%s ON %I.%I FOR SELECT USING (org_id = core.current_org_id())',
            v_table.tablename, v_table.schemaname, v_table.tablename
        );

        -- INSERT policy: user can only insert rows into their org
        EXECUTE format(
            'CREATE POLICY rls_insert_%s ON %I.%I FOR INSERT WITH CHECK (org_id = core.current_org_id())',
            v_table.tablename, v_table.schemaname, v_table.tablename
        );

        -- UPDATE policy: user can only update rows belonging to their org
        EXECUTE format(
            'CREATE POLICY rls_update_%s ON %I.%I FOR UPDATE USING (org_id = core.current_org_id())',
            v_table.tablename, v_table.schemaname, v_table.tablename
        );

        -- DELETE policy: user can only delete rows belonging to their org
        EXECUTE format(
            'CREATE POLICY rls_delete_%s ON %I.%I FOR DELETE USING (org_id = core.current_org_id())',
            v_table.tablename, v_table.schemaname, v_table.tablename
        );

        RAISE NOTICE 'RLS enabled on %.%', v_table.schemaname, v_table.tablename;
    END LOOP;
END $$;

-- Special case: core.organisation — the tenant root (id, not org_id).
-- P103/M-06: this block previously created the unhardened four-policy
-- set that §17 immediately dropped and recreated in the P95/A04
-- hardened form (last-writer-wins made this block dead weight on
-- every fresh load — the audit's M-06 dead-DDL class). The single
-- source for core.organisation's four policies is §17's block; the
-- RLS enable/force for the root lives in §17 too.

-- Global reference tables: no RLS needed
-- core.currency, coa.account_type, coa.account_sub_type (true globals).
-- core.role and gst.tax_code carry org_id and ARE tenant-scoped — §17 (v1.2.0)
-- completes their policies (system rows + org rows).


-- ============================================================================
-- §13  INDEXES (Performance-Critical)
-- ============================================================================
-- Focused on the most common query patterns:
-- - Invoice lists (by org, status, date)
-- - Journal queries (by org, account, period)
-- - Contact search (by name, text search)
-- - GST return computation (by org, date range, tax code)
-- - Bank reconciliation (by org, bank account, date)

-- ── Core ──
CREATE INDEX idx_user_org_user ON core.user_organisation(user_id);
CREATE INDEX idx_user_org_org ON core.user_organisation(org_id);
-- P286/D2 (report 4's F-M01 schema half): the one-default invariant,
-- STRUCTURAL — at most ONE is_default membership per user (the
-- P285/C3 demotion made it behavioural; the index makes it a database
-- fact; the _assign_owner_role demote-then-create order is the index's
-- own precondition).
CREATE UNIQUE INDEX uq_user_organisation_one_default
    ON core.user_organisation (user_id) WHERE is_default;
CREATE INDEX idx_fiscal_year_org ON core.fiscal_year(org_id, start_date);
CREATE INDEX idx_fiscal_period_org ON core.fiscal_period(org_id, start_date, end_date);
CREATE INDEX idx_exchange_rate_lookup ON core.exchange_rate(org_id, currency_code, rate_date DESC);

-- ── Chart of Accounts ──
CREATE INDEX idx_account_org ON coa.account(org_id, code);
CREATE INDEX idx_account_parent ON coa.account(parent_id) WHERE parent_id IS NOT NULL;
CREATE INDEX idx_account_type ON coa.account(org_id, account_type_id);

-- ── GST ──
CREATE INDEX idx_tax_code_lookup ON gst.tax_code(code, effective_from DESC)
    WHERE is_active = TRUE;
CREATE INDEX idx_gst_return_org ON gst.return(org_id, period_start, period_end);

-- ── Journal ──
CREATE INDEX idx_journal_entry_org_date ON journal.entry(org_id, entry_date DESC);
CREATE INDEX idx_journal_entry_source ON journal.entry(source_type, source_id)
    WHERE source_id IS NOT NULL;
CREATE INDEX idx_journal_entry_period ON journal.entry(org_id, fiscal_period_id);
CREATE INDEX idx_journal_line_entry ON journal.line(entry_id);
CREATE INDEX idx_journal_line_account ON journal.line(account_id, org_id);
CREATE INDEX idx_journal_line_tax_code ON journal.line(tax_code_id)
    WHERE tax_code_id IS NOT NULL;

-- ── Invoicing ──
CREATE INDEX idx_contact_org_name ON invoicing.contact(org_id, name);
CREATE INDEX idx_contact_org_type ON invoicing.contact(org_id, contact_type);
CREATE INDEX idx_contact_search ON invoicing.contact
    USING gin (name gin_trgm_ops);  -- Trigram search for fuzzy matching

CREATE INDEX idx_document_org_status ON invoicing.document(org_id, status, document_date DESC);
CREATE INDEX idx_document_org_type ON invoicing.document(org_id, document_type, document_date DESC);
CREATE INDEX idx_document_contact ON invoicing.document(contact_id);
CREATE INDEX idx_document_due_date ON invoicing.document(org_id, due_date)
    WHERE status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID');  -- For aging reports
CREATE INDEX idx_document_invoicenow ON invoicing.document(org_id, invoicenow_status)
    WHERE invoicenow_status NOT IN ('NOT_APPLICABLE');

CREATE INDEX idx_document_line_doc ON invoicing.document_line(document_id);
CREATE INDEX idx_document_line_tax ON invoicing.document_line(tax_code_id);
CREATE INDEX idx_document_line_account ON invoicing.document_line(account_id);

-- Composite index for GST F5 computation (the heaviest query)
CREATE INDEX idx_docline_gst_compute ON invoicing.document_line(org_id, tax_code_id)
    INCLUDE (base_line_amount, base_gst_amount);

-- ── Banking ──
CREATE INDEX idx_bank_account_org ON banking.bank_account(org_id);
CREATE INDEX idx_payment_org_date ON banking.payment(org_id, payment_date DESC);
CREATE INDEX idx_payment_contact ON banking.payment(contact_id);
CREATE INDEX idx_payment_alloc_payment ON banking.payment_allocation(payment_id);
CREATE INDEX idx_payment_alloc_document ON banking.payment_allocation(document_id);
CREATE INDEX idx_bank_txn_account_date ON banking.bank_transaction(bank_account_id, transaction_date DESC);
CREATE INDEX idx_bank_txn_unreconciled ON banking.bank_transaction(bank_account_id, transaction_date)
    WHERE is_reconciled = FALSE;  -- For reconciliation UI


-- ============================================================================
-- §14  SEED DATA
-- ============================================================================

-- ──────────────────────────────────────────────
-- 14a. System Roles
-- ──────────────────────────────────────────────

-- P210/X-4 (v1.2.64, the external API authorization audit finding 4):
-- the five global-role INSERTs are the GUARDED form — the audit live
-- substrate carried TWO identical NULL-org Owner rows (seeded 11
-- minutes apart: Postgres UNIQUE(org, name) treats NULL orgs as
-- DISTINCT, so a re-run of the block silently appended the whole five
-- again). The WHERE NOT EXISTS guard makes the re-run a no-op; the
-- other seed families carry explicit PKs whose re-run fails LOUD
-- (duplicate-key) — the roles family was the silent-duplicate outlier.
-- Existing substrates carrying pre-P210 duplicates keep their rows
-- (the guard prevents the class, never performs surgery).
INSERT INTO core.role (name, description, is_system,
    can_manage_org, can_manage_users, can_manage_coa,
    can_create_invoices, can_approve_invoices, can_void_invoices,
    can_create_journals, can_manage_banking, can_file_gst,
    can_view_reports, can_export_data, can_view_contact_pii
)
SELECT 'Owner', 'Business owner with full access',
    TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE
WHERE NOT EXISTS (SELECT 1 FROM core.role WHERE org_id IS NULL AND name = 'Owner');

INSERT INTO core.role (name, description, is_system,
    can_manage_org, can_manage_users, can_manage_coa,
    can_create_invoices, can_approve_invoices, can_void_invoices,
    can_create_journals, can_manage_banking, can_file_gst,
    can_view_reports, can_export_data, can_view_contact_pii
)
SELECT 'Admin', 'Administrator — manages settings and users',
    TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE
WHERE NOT EXISTS (SELECT 1 FROM core.role WHERE org_id IS NULL AND name = 'Admin');

INSERT INTO core.role (name, description, is_system,
    can_manage_org, can_manage_users, can_manage_coa,
    can_create_invoices, can_approve_invoices, can_void_invoices,
    can_create_journals, can_manage_banking, can_file_gst,
    can_view_reports, can_export_data, can_view_contact_pii
)
SELECT 'Accountant', 'Full accounting access without org management',
    TRUE, FALSE, FALSE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE
WHERE NOT EXISTS (SELECT 1 FROM core.role WHERE org_id IS NULL AND name = 'Accountant');

INSERT INTO core.role (name, description, is_system,
    can_manage_org, can_manage_users, can_manage_coa,
    can_create_invoices, can_approve_invoices, can_void_invoices,
    can_create_journals, can_manage_banking, can_file_gst,
    can_view_reports, can_export_data, can_view_contact_pii
)
SELECT 'Bookkeeper', 'Day-to-day transaction entry',
    TRUE, FALSE, FALSE, FALSE, TRUE, FALSE, FALSE, TRUE, TRUE, FALSE, TRUE, FALSE, TRUE
WHERE NOT EXISTS (SELECT 1 FROM core.role WHERE org_id IS NULL AND name = 'Bookkeeper');

INSERT INTO core.role (name, description, is_system,
    can_manage_org, can_manage_users, can_manage_coa,
    can_create_invoices, can_approve_invoices, can_void_invoices,
    can_create_journals, can_manage_banking, can_file_gst,
    can_view_reports, can_export_data, can_view_contact_pii
)
SELECT 'Viewer', 'Read-only access to reports and documents',
    TRUE, FALSE, FALSE, FALSE, FALSE, FALSE, FALSE, FALSE, FALSE, FALSE, TRUE, FALSE, FALSE
WHERE NOT EXISTS (SELECT 1 FROM core.role WHERE org_id IS NULL AND name = 'Viewer');


-- ──────────────────────────────────────────────
-- 14b. Account Types (Fixed — System-Wide)
-- ──────────────────────────────────────────────

INSERT INTO coa.account_type (id, code, name, normal_balance, classification, display_order, is_debit_positive) VALUES
    (1, 'ASSET',      'Asset',      'DEBIT',  'BALANCE_SHEET',      1, TRUE),
    (2, 'LIABILITY',   'Liability',  'CREDIT', 'BALANCE_SHEET',      2, FALSE),
    (3, 'EQUITY',      'Equity',     'CREDIT', 'BALANCE_SHEET',      3, FALSE),
    (4, 'REVENUE',     'Revenue',    'CREDIT', 'INCOME_STATEMENT',   4, FALSE),
    (5, 'COGS',        'Cost of Goods Sold', 'DEBIT', 'INCOME_STATEMENT', 5, TRUE),
    (6, 'EXPENSE',     'Expense',    'DEBIT',  'INCOME_STATEMENT',   6, TRUE),
    (7, 'OTHER_INCOME','Other Income','CREDIT','INCOME_STATEMENT',   7, FALSE),
    (8, 'OTHER_EXPENSE','Other Expense','DEBIT','INCOME_STATEMENT',  8, TRUE);


-- ──────────────────────────────────────────────
-- 14c. Account Sub-Types
-- ──────────────────────────────────────────────

INSERT INTO coa.account_sub_type (id, account_type_id, code, name, display_order) VALUES
    -- Assets
    (101, 1, 'CURRENT_ASSET',       'Current Asset',                1),
    (102, 1, 'CASH_AND_BANK',       'Cash and Bank',                2),
    (103, 1, 'ACCOUNTS_RECEIVABLE', 'Accounts Receivable',          3),
    (104, 1, 'INVENTORY',           'Inventory',                    4),
    (105, 1, 'PREPAID',             'Prepaid Expenses',             5),
    (106, 1, 'FIXED_ASSET',         'Fixed Asset',                  6),
    (107, 1, 'ACCUM_DEPRECIATION',  'Accumulated Depreciation',     7),
    (108, 1, 'OTHER_ASSET',         'Other Asset',                  8),

    -- Liabilities
    (201, 2, 'CURRENT_LIABILITY',    'Current Liability',           1),
    (202, 2, 'ACCOUNTS_PAYABLE',     'Accounts Payable',            2),
    (203, 2, 'TAX_PAYABLE',          'Tax Payable',                 3),
    (204, 2, 'ACCRUED_LIABILITY',    'Accrued Liabilities',         4),
    (205, 2, 'LONG_TERM_LIABILITY',  'Long-Term Liability',         5),
    (206, 2, 'OTHER_LIABILITY',      'Other Liability',             6),

    -- Equity
    (301, 3, 'OWNER_EQUITY',        'Owner''s Equity / Share Capital', 1),
    (302, 3, 'RETAINED_EARNINGS',   'Retained Earnings',           2),
    (303, 3, 'DRAWINGS',            'Owner''s Drawings',            3),
    (304, 3, 'OTHER_EQUITY',        'Other Equity',                4),

    -- Revenue
    (401, 4, 'OPERATING_REVENUE',   'Operating Revenue',           1),
    (402, 4, 'SERVICE_REVENUE',     'Service Revenue',             2),

    -- COGS
    (501, 5, 'DIRECT_COSTS',        'Direct Costs',                1),

    -- Expenses
    (601, 6, 'PAYROLL',             'Payroll & Employee Benefits',  1),
    (602, 6, 'OPERATING_EXPENSE',   'Operating Expense',            2),
    (603, 6, 'ADMIN_EXPENSE',       'Administrative Expense',       3),
    (604, 6, 'SELLING_EXPENSE',     'Selling & Marketing Expense',  4),
    (605, 6, 'FINANCIAL_EXPENSE',   'Financial Expense',            5),
    (606, 6, 'DEPRECIATION',        'Depreciation & Amortisation',  6),

    -- Other Income
    (701, 7, 'NON_OPERATING_INCOME','Non-Operating Income',         1),

    -- Other Expense
    (801, 8, 'NON_OPERATING_EXPENSE','Non-Operating Expense',       1);


-- ──────────────────────────────────────────────
-- 14d. Currencies (Key Currencies for Singapore SMBs)
-- ──────────────────────────────────────────────

INSERT INTO core.currency (code, name, symbol, decimal_places, is_active) VALUES
    ('SGD', 'Singapore Dollar',     'S$',  2, TRUE),
    ('USD', 'US Dollar',            'US$', 2, TRUE),
    ('EUR', 'Euro',                 '€',   2, TRUE),
    ('GBP', 'British Pound',        '£',   2, TRUE),
    ('MYR', 'Malaysian Ringgit',    'RM',  2, TRUE),
    ('IDR', 'Indonesian Rupiah',    'Rp',  0, TRUE),   -- No cents
    ('THB', 'Thai Baht',            '฿',   2, TRUE),
    ('PHP', 'Philippine Peso',      '₱',   2, TRUE),
    ('VND', 'Vietnamese Dong',      '₫',   0, TRUE),   -- No cents
    ('CNY', 'Chinese Yuan',         '¥',   2, TRUE),
    ('JPY', 'Japanese Yen',         '¥',   0, TRUE),   -- No cents
    ('KRW', 'South Korean Won',     '₩',   0, TRUE),   -- No cents
    ('HKD', 'Hong Kong Dollar',     'HK$', 2, TRUE),
    ('TWD', 'New Taiwan Dollar',    'NT$', 2, TRUE),
    ('AUD', 'Australian Dollar',    'A$',  2, TRUE),
    ('NZD', 'New Zealand Dollar',   'NZ$', 2, TRUE),
    ('INR', 'Indian Rupee',         '₹',   2, TRUE),
    ('AED', 'UAE Dirham',           'AED', 2, TRUE),
    ('CHF', 'Swiss Franc',          'CHF', 2, TRUE),
    ('CAD', 'Canadian Dollar',      'C$',  2, TRUE);


-- ──────────────────────────────────────────────
-- 14e. GST Tax Codes (Singapore IRAS Classification)
-- ──────────────────────────────────────────────
-- Current rate: 9% effective 1 Jan 2024.
-- Historical rates preserved for audit compliance.

-- ── OUTPUT (Sales) Tax Codes ──
-- P123 (v1.2.24, audit 1's M-01): every seed row sets is_gst_charged
-- and name EXPLICITLY — the blind NOT NULL DEFAULT TRUE on
-- is_gst_charged landed on every pre-P123 system row (the exempt and
-- out-of-scope codes were indistinguishable from the 9% ones, and the
-- ?is_gst_charged=false API filter returned nothing), and name was
-- NULL everywhere. DS/ES33/ESN33 are the vendor-verified additions
-- (NetSuite's Singapore GST implementation of the IRAS list — the
-- IRAS primary page is not fetchable from this sandbox; NG does NOT
-- exist in the sourced catalogue and is not added, matching the
-- audit's own "Assumed pending confirmation" caveat).
INSERT INTO gst.tax_code (
    code, name, description, rate,
    is_gst_charged, is_input, is_output, is_claimable, is_reverse_charge,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    -- Standard-Rated Supply @ 9%
    ('SR',   'Standard-Rated Supply',
            'Standard-Rated Supply (9%)',                      0.0900,
     TRUE, FALSE, TRUE, TRUE, FALSE,
     '2024-01-01', NULL,
     1, NULL, 6,
     10),

    -- Deemed Supply (P123: a supply the GST Act deems to have taken
    -- place with no goods/services provided — gift, disposal without
    -- consideration. A standard-rated supply in the return: the P120
    -- RC doctrine's own boxes — Box 1 the deemed supply, Box 6 the
    -- output tax)
    ('DS',   'Deemed Supply',
            'Deemed Supply (9%)',                              0.0900,
     TRUE, FALSE, TRUE, TRUE, FALSE,
     '2024-01-01', NULL,
     1, NULL, 6,
     15),

    -- Zero-Rated Supply (exports, international services)
    ('ZR',   'Zero-Rated Supply',
            'Zero-Rated Supply (0%)',                          0.0000,
     TRUE, FALSE, TRUE, TRUE, FALSE,
     '2024-01-01', NULL,
     2, NULL, NULL,
     20),

    -- Exempt Supply (financial services, residential property)
    ('ES',   'Exempt Supply',
            'Exempt Supply',                                  0.0000,
     FALSE, FALSE, TRUE, TRUE, FALSE,
     '2024-01-01', NULL,
     3, NULL, NULL,
     30),

    -- Exempt Supply under Regulation 33 (P123: the Peppol mapper's
    -- ES33/ESN33 split, vendor-verified — Reg 33 exempt supplies)
    ('ES33', 'Exempt Supply (Regulation 33)',
            'Exempt Supply under Regulation 33',              0.0000,
     FALSE, FALSE, TRUE, TRUE, FALSE,
     '2024-01-01', NULL,
     3, NULL, NULL,
     32),

    -- Exempt Supply NOT under Regulation 33 (P123)
    ('ESN33','Exempt Supply (Non-Regulation 33)',
            'Exempt Supply not covered under Regulation 33',  0.0000,
     FALSE, FALSE, TRUE, TRUE, FALSE,
     '2024-01-01', NULL,
     3, NULL, NULL,
     34),

    -- Out-of-Scope Supply (not subject to GST)
    ('OS',   'Out-of-Scope Supply',
            'Out-of-Scope Supply',                            0.0000,
     FALSE, FALSE, TRUE, TRUE, FALSE,
     '2024-01-01', NULL,
     NULL, NULL, NULL,
     40);

-- ── INPUT (Purchase) Tax Codes ──
INSERT INTO gst.tax_code (
    code, name, description, rate,
    is_gst_charged, is_input, is_output, is_claimable, is_reverse_charge,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    -- Taxable Purchase @ 9% (claimable)
    ('TX',   'Taxable Purchase',
            'Taxable Purchase (9%)',                          0.0900,
     TRUE, TRUE, FALSE, TRUE, FALSE,
     '2024-01-01', NULL,
     NULL, 5, 7,
     50),

    -- Import Supply (P123: IM joins the SYSTEM catalogue — audit 1's
    -- M-01: "IM exists only in the Python seed, so it is created per
    -- org and is absent from the system rows" — importers no longer
    -- depend on the org-creation seed to have a code)
    ('IM',   'Import Supply',
            'Imported goods (GST paid at customs)',           0.0900,
     TRUE, TRUE, FALSE, TRUE, FALSE,
     '2024-01-01', NULL,
     NULL, 5, 7,
     52),

    -- Taxable Purchase — Input Tax Denied (non-claimable)
    -- P108 (v1.2.16, R1-M-03): f5_purchase_box drops 5 → NULL —
    -- IRAS's completing guide: disallowed-expense purchases do NOT
    -- belong in Box 5; the label's semantics win (the TX-RE residual
    -- split for partially-exempt filers stays forward with the
    -- apportionment table)
    ('TX-E', 'Taxable Purchase — Input Tax Denied',
            'Taxable Purchase — Input Tax Denied',            0.0900,
     TRUE, TRUE, FALSE, FALSE, FALSE,
     '2024-01-01', NULL,
     NULL, NULL, NULL,
     55),

    -- Blocked Input Tax (motor car, medical, etc.)
    ('BL',   'Blocked Input Tax',
            'Blocked Input Tax (Reg 26/27)',                  0.0900,
     TRUE, TRUE, FALSE, FALSE, FALSE,
     '2024-01-01', NULL,
     NULL, NULL, NULL,
     60),

    -- Zero-Rated Purchase (imports under approved schemes)
    ('ZP',   'Zero-Rated Purchase',
            'Zero-Rated Purchase',                            0.0000,
     TRUE, TRUE, FALSE, TRUE, FALSE,
     '2024-01-01', NULL,
     NULL, 5, NULL,
     70),

    -- Major Exporter Scheme import (P123: goods imported under the
    -- Major Exporter / Third Party Logistics schemes — the GST is
    -- SUSPENDED at customs, so no charge event: Box 5 the purchase,
    -- no tax box)
    ('ME',   'Major Exporter Scheme Import',
            'Import under Major Exporter Scheme (GST suspended)', 0.0000,
     FALSE, TRUE, FALSE, TRUE, FALSE,
     '2024-01-01', NULL,
     NULL, 5, NULL,
     72),

    -- Exempt Purchase
    ('EP',   'Exempt Purchase',
            'Exempt Purchase',                                0.0000,
     FALSE, TRUE, FALSE, FALSE, FALSE,
     '2024-01-01', NULL,
     NULL, NULL, NULL,
     80),

    -- Out-of-Scope Purchase
    ('OP',   'Out-of-Scope Purchase',
            'Out-of-Scope Purchase',                          0.0000,
     FALSE, TRUE, FALSE, FALSE, FALSE,
     '2024-01-01', NULL,
     NULL, NULL, NULL,
     90),

    -- Reverse Charge (imported services by RC businesses). P120
    -- (v1.2.21, audit 1 H-01): is_claimable FALSE — reverse charge
    -- applies ONLY to businesses not entitled to full input-tax
    -- recovery, so the RC input tax is NEVER claimable by code (the
    -- fail-closed default); it rides the P109 residual pool (the
    -- idempotent P120 block below sets is_residual_input_tax TRUE for
    -- fresh installs) and the standard method apportions the claim.
    -- The self-charge mechanics (Box 14 / Box 1 / Box 6) are unchanged.
    ('RS',   'Reverse Charge',
            'Reverse Charge (9%)',                             0.0900,
     TRUE, TRUE, FALSE, FALSE, TRUE,
     '2024-01-01', NULL,
     NULL, 5, 7,
     95),

    -- P158 (v1.2.43, audit 1's L-07): the attributable-RC code — the
    -- IRAS e-Tax Guide "GST: Reverse Charge Tax on Imported Services"
    -- §4.1: imported services DIRECTLY attributable to the making of
    -- taxable supplies claim their input tax IN FULL; only the
    -- mixed-use portion rides the residual pool (RS — the P120
    -- fail-closed default stands, the audit's "conservative
    -- direction"). A SYSTEM row: filers opt in by use (the TX-RE
    -- precedent); the org-creation seed deliberately stops at its 8
    -- core codes.
    ('RS-AT', 'Reverse Charge — Attributable',
            'RC on imported services directly attributable to taxable '
            'supplies — claims in full (IRAS §4.1); mixed-use stays on RS.',
            0.0900,
     TRUE, TRUE, FALSE, TRUE, TRUE,
     '2024-01-01', NULL,
     NULL, 5, 7,
     96);

-- ── P109 (v1.2.17): the TX-RE residual code — the audit split ──
-- Residual (mixed-use) input tax for partially-exempt businesses: Box 5
-- YES (residual purchases belong there — the TX-E contrast), Box 7 NEVER
-- by code (is_claimable FALSE, fail-closed) — the claim is the standard
-- method's job (gst.return.apportionment_rate). A SYSTEM row (org_id
-- NULL): the org-creation seed deliberately stops at its 8 core codes;
-- partially-exempt filers opt in by using the code.
INSERT INTO gst.tax_code (
    code, name, description, rate,
    is_gst_charged, is_input, is_output, is_claimable, is_reverse_charge,
    is_residual_input_tax,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    ('TX-RE', 'Residual Input Tax',
              'Residual Input Tax (Apportioned)',              0.0900,
     TRUE, TRUE, FALSE, FALSE, FALSE,
     TRUE,
     '2024-01-01', NULL,
     NULL, 5, 7,
     57);

-- ── P120 (v1.2.21): the RS reverse-charge attribution — audit 1 H-01 ──
-- Reverse charge applies ONLY to businesses not entitled to full
-- input-tax recovery (a partially-exempt filer): the RC input tax is
-- NEVER claimable by code (is_claimable FALSE, fail-closed — the
-- audit's own fix wording: "default RC input tax to not claimable
-- until attributed") and rides the P109 residual pool, apportioned at
-- return compute by the standard method (gst.return.apportionment_rate:
-- taxable/total supplies, the whole-percent rate). The self-charge
-- mechanics (Box 14 the RC amount, Box 1 the deemed supply, Box 6 the
-- output tax) are UNCHANGED. The seed above plants is_claimable FALSE
-- for fresh installs; THIS block re-seeds the system row AND every
-- org-scoped RS copy on existing hosts (a v1.2.20 host re-runs it via
-- the §13 ladder rung in docs/DEPLOYMENT.md; the WHERE makes the
-- second pass a no-op).
UPDATE gst.tax_code
   SET is_claimable = FALSE,
       is_residual_input_tax = TRUE
 WHERE code = 'RS'
   AND (is_claimable = TRUE OR is_residual_input_tax = FALSE);

-- ── SPECIAL: Non-Applicable (for non-GST-registered businesses) ──
INSERT INTO gst.tax_code (
    code, name, description, rate,
    is_gst_charged, is_input, is_output, is_claimable, is_reverse_charge,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    ('NA',   'Not Applicable',
            'Not Applicable (Non-GST Registered)',            0.0000,
     FALSE, FALSE, FALSE, FALSE, FALSE,
     '2024-01-01', NULL,
     NULL, NULL, NULL,
     100);

-- ── P123 (v1.2.24): the catalogue correction — audit 1's M-01 ──
-- Existing hosts re-run this block via the §13 ladder rung: the blind
-- is_gst_charged DEFAULT TRUE landed on EVERY pre-P123 system row and
-- name was NULL everywhere. The per-code VALUES join repairs both
-- (org-scoped copies were seeded from the service constant with the
-- correct values — untouched). Idempotent: the WHERE makes the
-- second pass a no-op. Historical rate bands join by code and share
-- the code's semantics.
UPDATE gst.tax_code AS t
   SET is_gst_charged = v.is_gst_charged,
       name = v.name
  FROM (VALUES
    ('SR',    TRUE,  'Standard-Rated Supply'),
    ('DS',    TRUE,  'Deemed Supply'),
    ('ZR',    TRUE,  'Zero-Rated Supply'),
    ('ES',    FALSE, 'Exempt Supply'),
    ('ES33',  FALSE, 'Exempt Supply (Regulation 33)'),
    ('ESN33', FALSE, 'Exempt Supply (Non-Regulation 33)'),
    ('OS',    FALSE, 'Out-of-Scope Supply'),
    ('TX',    TRUE,  'Taxable Purchase'),
    ('IM',    TRUE,  'Import Supply'),
    ('TX-E',  TRUE,  'Taxable Purchase — Input Tax Denied'),
    ('BL',    TRUE,  'Blocked Input Tax'),
    ('ZP',    TRUE,  'Zero-Rated Purchase'),
    ('ME',    FALSE, 'Major Exporter Scheme Import'),
    ('EP',    FALSE, 'Exempt Purchase'),
    ('OP',    FALSE, 'Out-of-Scope Purchase'),
    ('RS',    TRUE,  'Reverse Charge'),
    ('TX-RE', TRUE,  'Residual Input Tax'),
    ('NA',    FALSE, 'Not Applicable')
  ) AS v(code, is_gst_charged, name)
 WHERE t.code = v.code
   AND t.org_id IS NULL
   AND (t.is_gst_charged IS DISTINCT FROM v.is_gst_charged
        OR t.name IS DISTINCT FROM v.name);

-- ── HISTORICAL: 8% rate (1 Jan 2023 to 31 Dec 2023) for retrospective lookups ──
INSERT INTO gst.tax_code (
    code, description, rate,
    is_input, is_output, is_claimable, is_reverse_charge,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    ('SR',   'Standard-Rated Supply (8%)',                     0.0800,
     FALSE, TRUE, TRUE, FALSE,
     '2023-01-01', '2023-12-31',
     1, NULL, 6,
     10),
    ('TX',   'Taxable Purchase (8%)',                          0.0800,
     TRUE, FALSE, TRUE, FALSE,
     '2023-01-01', '2023-12-31',
     NULL, 5, 7,
     50);

-- ── HISTORICAL: 7% rate (1 Jul 2007 to 31 Dec 2022) ──
INSERT INTO gst.tax_code (
    code, description, rate,
    is_input, is_output, is_claimable, is_reverse_charge,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    ('SR',   'Standard-Rated Supply (7%)',                     0.0700,
     FALSE, TRUE, TRUE, FALSE,
     '2007-07-01', '2022-12-31',
     1, NULL, 6,
     10),
    ('TX',   'Taxable Purchase (7%)',                          0.0700,
     TRUE, FALSE, TRUE, FALSE,
     '2007-07-01', '2022-12-31',
     NULL, 5, 7,
     50);

-- ── P131 (v1.2.27): the historical bands for EVERY positive-rate system
-- code (audit 1's F-06) — the 8% era. The seed above plants the bands for
-- SR and TX only; these two blocks complete the census for the six
-- remaining positive-rate codes: DS, IM, TX-E, BL, RS, TX-RE. Every row
-- mirrors its code's current-row semantics (the IO/claim/RC flags, the
-- F5 boxes, the P120 residual posture for RS — a back-dated RC line
-- still rides the residual pool, never claimable by code) at the
-- historical rate: a back-dated document on ANY positive-rate code now
-- resolves a rate row in force on its document date (the
-- get_tax_code_by_code sibling-band rule: org rows win, else system,
-- the latest in-force effective_from). A v1.2.26 host re-runs the
-- guarded §13-ladder rung in the P131 block near the end of this file
-- (the WHERE NOT EXISTS anti-join is the idempotence — the
-- UNIQUE(org_id, code, effective_from) constraint does NOT catch
-- duplicate system rows: NULL org_id rows are distinct).
INSERT INTO gst.tax_code (
    code, description, rate,
    is_input, is_output, is_claimable, is_reverse_charge,
    is_residual_input_tax,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    ('DS',   'Deemed Supply (8%)',                             0.0800,
     FALSE, TRUE, TRUE, FALSE, FALSE,
     '2023-01-01', '2023-12-31',
     1, NULL, 6,
     15),
    ('IM',   'Import Supply (8%)',                             0.0800,
     TRUE, FALSE, TRUE, FALSE, FALSE,
     '2023-01-01', '2023-12-31',
     NULL, 5, 7,
     52),
    ('TX-E', 'Taxable Purchase — Input Tax Denied (8%)',       0.0800,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     '2023-01-01', '2023-12-31',
     NULL, NULL, NULL,
     55),
    ('BL',   'Blocked Input Tax (8%)',                         0.0800,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     '2023-01-01', '2023-12-31',
     NULL, NULL, NULL,
     60),
    ('RS',   'Reverse Charge (8%)',                            0.0800,
     TRUE, FALSE, FALSE, TRUE, TRUE,
     '2023-01-01', '2023-12-31',
     NULL, 5, 7,
     95),
    ('RS-AT','Reverse Charge — Attributable (8%)',           0.0800,
     TRUE, FALSE, TRUE, TRUE, FALSE,
     '2023-01-01', '2023-12-31',
     NULL, 5, 7,
     96),
    ('TX-RE','Residual Input Tax (8%)',                        0.0800,
     TRUE, FALSE, FALSE, FALSE, TRUE,
     '2023-01-01', '2023-12-31',
     NULL, 5, 7,
     57);

-- ── P131 (v1.2.27): the 7% era — the same six codes ──
INSERT INTO gst.tax_code (
    code, description, rate,
    is_input, is_output, is_claimable, is_reverse_charge,
    is_residual_input_tax,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
) VALUES
    ('DS',   'Deemed Supply (7%)',                             0.0700,
     FALSE, TRUE, TRUE, FALSE, FALSE,
     '2007-07-01', '2022-12-31',
     1, NULL, 6,
     15),
    ('IM',   'Import Supply (7%)',                             0.0700,
     TRUE, FALSE, TRUE, FALSE, FALSE,
     '2007-07-01', '2022-12-31',
     NULL, 5, 7,
     52),
    ('TX-E', 'Taxable Purchase — Input Tax Denied (7%)',       0.0700,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     '2007-07-01', '2022-12-31',
     NULL, NULL, NULL,
     55),
    ('BL',   'Blocked Input Tax (7%)',                         0.0700,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     '2007-07-01', '2022-12-31',
     NULL, NULL, NULL,
     60),
    ('RS',   'Reverse Charge (7%)',                            0.0700,
     TRUE, FALSE, FALSE, TRUE, TRUE,
     '2007-07-01', '2022-12-31',
     NULL, 5, 7,
     95),
    ('RS-AT','Reverse Charge — Attributable (7%)',           0.0700,
     TRUE, FALSE, TRUE, TRUE, FALSE,
     '2007-07-01', '2022-12-31',
     NULL, 5, 7,
     96),
    ('TX-RE','Residual Input Tax (7%)',                        0.0700,
     TRUE, FALSE, FALSE, FALSE, TRUE,
     '2007-07-01', '2022-12-31',
     NULL, 5, 7,
     57);


-- ──────────────────────────────────────────────
-- 14f. Default Chart of Accounts Template
-- ──────────────────────────────────────────────
-- This is a TEMPLATE stored as a function, not directly in a table.
-- Called when a new organisation is created to seed their COA.
-- Aligned with SFRS for Small Entities classification.

CREATE OR REPLACE FUNCTION core.seed_default_chart_of_accounts(
    p_org_id UUID,
    p_is_gst_registered BOOLEAN DEFAULT FALSE
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
BEGIN
    -- ═══════════════════════════════════════════
    -- ASSETS (1000-1999)
    -- ═══════════════════════════════════════════

    -- Header: Current Assets
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, is_header, is_system) VALUES
        (p_org_id, '1000', 'Current Assets', 1, 101, TRUE, TRUE);

    -- Cash & Bank
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id, is_bank)
    SELECT p_org_id, v.code, v.name, 1, 102,
           (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '1000'), v.is_bank
    FROM (VALUES
        ('1010', 'Cash on Hand',             FALSE),
        ('1020', 'Petty Cash',               FALSE),
        ('1100', 'Bank Account — SGD',       TRUE),
        ('1110', 'Bank Account — USD',       TRUE),
        ('1120', 'Bank Account — Other',     TRUE)
    ) AS v(code, name, is_bank);

    -- Accounts Receivable
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id, is_system, is_control)
    SELECT p_org_id, v.code, v.name, 1, 103,
           (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '1000'), v.is_system, v.is_control
    FROM (VALUES
        ('1200', 'Accounts Receivable',           TRUE, TRUE),
        ('1210', 'Accounts Receivable — Foreign',  FALSE, TRUE)
    ) AS v(code, name, is_system, is_control);

    -- Inventory
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id) VALUES
        (p_org_id, '1300', 'Inventory', 1, 104,
         (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '1000'));

    -- Prepaid
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id)
    SELECT p_org_id, v.code, v.name, 1, 105,
           (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '1000')
    FROM (VALUES
        ('1400', 'Prepaid Expenses'),
        ('1410', 'Deposits Paid')
    ) AS v(code, name);

    -- GST Input Tax Account (only for GST-registered)
    IF p_is_gst_registered THEN
        INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id, is_system, tax_code_default) VALUES
            (p_org_id, '1600', 'GST Input Tax', 1, 101,
             (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '1000'),
             TRUE, 'TX');
    END IF;

    -- Header: Non-Current Assets
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, is_header, is_system) VALUES
        (p_org_id, '1500', 'Non-Current Assets', 1, 106, TRUE, TRUE);

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id)
    SELECT p_org_id, v.code, v.name, 1, v.sub_type,
           (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '1500')
    FROM (VALUES
        ('1510', 'Office Equipment',                  106),
        ('1520', 'Furniture & Fittings',              106),
        ('1530', 'Computer Equipment',                106),
        ('1540', 'Motor Vehicles',                    106),
        ('1550', 'Leasehold Improvements',            106),
        ('1560', 'Intangible Assets',                 108),
        ('1710', 'Accumulated Depreciation — Office Equipment',    107),
        ('1720', 'Accumulated Depreciation — Furniture & Fittings',107),
        ('1730', 'Accumulated Depreciation — Computer Equipment',  107),
        ('1740', 'Accumulated Depreciation — Motor Vehicles',      107),
        ('1750', 'Accumulated Depreciation — Leasehold Improvements', 107)
    ) AS v(code, name, sub_type);

    -- ═══════════════════════════════════════════
    -- LIABILITIES (2000-2999)
    -- ═══════════════════════════════════════════

    -- Header: Current Liabilities
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, is_header, is_system) VALUES
        (p_org_id, '2000', 'Current Liabilities', 2, 201, TRUE, TRUE);

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id, is_system, is_control)
    SELECT p_org_id, v.code, v.name, 2, v.sub_type,
           (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '2000'),
           v.is_system, v.is_control
    FROM (VALUES
        ('2100', 'Accounts Payable',                  202, TRUE, TRUE),
        ('2110', 'Accounts Payable — Foreign',         202, FALSE, TRUE),
        ('2200', 'Accrued Expenses',                   204, FALSE, FALSE),
        ('2300', 'Income Tax Payable',                 203, TRUE, FALSE),
        ('2400', 'CPF Payable',                        203, FALSE, FALSE),
        ('2410', 'Skills Development Levy Payable',    203, FALSE, FALSE),
        ('2500', 'Other Current Liabilities',          206, FALSE, FALSE),
        ('2510', 'Deposits Received',                  201, FALSE, FALSE),
        ('2520', 'Deferred Revenue',                   201, FALSE, FALSE)
    ) AS v(code, name, sub_type, is_system, is_control);

    -- GST Output Tax Account (only for GST-registered)
    IF p_is_gst_registered THEN
        INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id, is_system, tax_code_default)
        VALUES
            (p_org_id, '2600', 'GST Output Tax', 2, 203,
             (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '2000'),
             TRUE, 'SR'),
            (p_org_id, '2610', 'GST Payable / Receivable', 2, 203,
             (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '2000'),
             TRUE, NULL);
    END IF;

    -- Header: Non-Current Liabilities
    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, is_header) VALUES
        (p_org_id, '2700', 'Non-Current Liabilities', 2, 205, TRUE);

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, parent_id)
    SELECT p_org_id, v.code, v.name, 2, 205,
           (SELECT id FROM coa.account WHERE org_id = p_org_id AND code = '2700')
    FROM (VALUES
        ('2710', 'Bank Loan'),
        ('2720', 'Hire Purchase Payable'),
        ('2730', 'Director''s Loan'),
        ('2740', 'Other Long-Term Liabilities')
    ) AS v(code, name);

    -- ═══════════════════════════════════════════
    -- EQUITY (3000-3999)
    -- ═══════════════════════════════════════════

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, is_system)
    SELECT p_org_id, v.code, v.name, 3, v.sub_type, v.is_system
    FROM (VALUES
        ('3000', 'Share Capital / Owner''s Equity',   301, TRUE),
        ('3100', 'Retained Earnings',                  302, TRUE),
        ('3200', 'Current Year Earnings',              302, TRUE),
        ('3300', 'Owner''s Drawings',                  303, FALSE),
        ('3400', 'Dividends Paid',                     304, FALSE),
        ('3500', 'Other Reserves',                     304, FALSE)
    ) AS v(code, name, sub_type, is_system);

    -- ═══════════════════════════════════════════
    -- REVENUE (4000-4999)
    -- ═══════════════════════════════════════════

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, tax_code_default)
    SELECT p_org_id, v.code, v.name, 4, v.sub_type,
           CASE WHEN p_is_gst_registered THEN v.tax_code ELSE 'NA' END
    FROM (VALUES
        ('4000', 'Sales Revenue',                      401, 'SR'),
        ('4100', 'Service Revenue',                    402, 'SR'),
        ('4200', 'Other Operating Revenue',            401, 'SR'),
        ('4300', 'Discount Allowed',                   401, 'SR')
    ) AS v(code, name, sub_type, tax_code);

    -- ═══════════════════════════════════════════
    -- COST OF GOODS SOLD (5000-5999)
    -- ═══════════════════════════════════════════

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, tax_code_default)
    SELECT p_org_id, v.code, v.name, 5, 501,
           CASE WHEN p_is_gst_registered THEN v.tax_code ELSE 'NA' END
    FROM (VALUES
        ('5000', 'Cost of Goods Sold',                 'TX'),
        ('5100', 'Purchase Discounts',                 'TX'),
        ('5200', 'Freight & Delivery — Inward',       'TX'),
        ('5300', 'Direct Labour',                      'OP'),
        ('5400', 'Subcontractor Costs',                'TX')
    ) AS v(code, name, tax_code);

    -- ═══════════════════════════════════════════
    -- EXPENSES (6000-6999)
    -- ═══════════════════════════════════════════

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, tax_code_default)
    SELECT p_org_id, v.code, v.name, 6, v.sub_type,
           CASE WHEN p_is_gst_registered THEN v.tax_code ELSE 'NA' END
    FROM (VALUES
        -- Payroll (out-of-scope for GST)
        ('6000', 'Salaries & Wages',                   601, 'OP'),
        ('6010', 'CPF Contributions — Employer',      601, 'OP'),
        ('6020', 'Skills Development Levy',            601, 'OP'),
        ('6030', 'Foreign Worker Levy',                601, 'OP'),
        ('6040', 'Staff Benefits',                     601, 'TX'),
        ('6050', 'Staff Training',                     601, 'TX'),
        ('6060', 'Director''s Fees',                   601, 'OP'),
        ('6070', 'Bonus & Commission',                 601, 'OP'),

        -- Operating Expenses
        ('6100', 'Rental Expense',                     602, 'TX'),
        ('6110', 'Utilities',                          602, 'TX'),
        ('6120', 'Cleaning & Maintenance',             602, 'TX'),
        ('6200', 'Office Supplies',                    603, 'TX'),
        ('6210', 'Printing & Stationery',              603, 'TX'),
        ('6220', 'Postage & Courier',                  603, 'TX'),
        ('6300', 'Telecommunications',                 603, 'TX'),
        ('6310', 'Internet & Software Subscriptions',  603, 'TX'),
        ('6400', 'Insurance',                          603, 'TX'),
        ('6500', 'Professional Fees — Accounting',    603, 'TX'),
        ('6510', 'Professional Fees — Legal',         603, 'TX'),
        ('6520', 'Professional Fees — Consulting',    603, 'TX'),
        ('6530', 'Company Secretary Fees',             603, 'TX'),
        ('6600', 'Advertising & Marketing',            604, 'TX'),
        ('6610', 'Entertainment',                      604, 'TX'),
        ('6620', 'Travel & Transport',                 604, 'TX'),
        ('6630', 'Motor Vehicle Expenses',             604, 'BL'),  -- Blocked input tax (S-plate)
        ('6700', 'Bank Charges',                       605, 'EP'),  -- Exempt (financial service)
        ('6710', 'Interest Expense',                   605, 'EP'),
        ('6720', 'Credit Card Fees',                   605, 'TX'),
        ('6800', 'Depreciation',                       606, 'OP'),  -- Out-of-scope (no supply)
        ('6810', 'Amortisation',                       606, 'OP'),
        ('6900', 'Bad Debt Expense',                   602, 'OP'),
        ('6910', 'Repairs & Maintenance',              602, 'TX'),
        ('6950', 'Miscellaneous Expenses',             602, 'TX'),
        ('6980', 'Penalties & Fines',                  602, 'OP'),  -- Not deductible / no GST
        ('6990', 'Rounding Difference',                602, 'OP')
    ) AS v(code, name, sub_type, tax_code);

    -- ═══════════════════════════════════════════
    -- OTHER INCOME (7000-7999)
    -- ═══════════════════════════════════════════

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, tax_code_default)
    SELECT p_org_id, v.code, v.name, 7, 701,
           CASE WHEN p_is_gst_registered THEN v.tax_code ELSE 'NA' END
    FROM (VALUES
        ('7000', 'Interest Income',                    'ES'),  -- Exempt supply
        ('7100', 'Dividend Income',                    'OS'),  -- Out-of-scope
        ('7200', 'Rental Income',                      'SR'),
        ('7300', 'Government Grants & Subsidies',      'OS'),
        ('7400', 'Gain on Disposal of Assets',         'OS'),
        ('7500', 'Foreign Exchange Gain',              'OS'),
        ('7600', 'Other Income',                       'OS')
    ) AS v(code, name, tax_code);

    -- ═══════════════════════════════════════════
    -- OTHER EXPENSES (8000-8999)
    -- ═══════════════════════════════════════════

    INSERT INTO coa.account (org_id, code, name, account_type_id, account_sub_type_id, tax_code_default)
    SELECT p_org_id, v.code, v.name, 8, 801,
           CASE WHEN p_is_gst_registered THEN v.tax_code ELSE 'NA' END
    FROM (VALUES
        ('8000', 'Loss on Disposal of Assets',         'OS'),
        ('8100', 'Foreign Exchange Loss',              'OS'),
        ('8200', 'Income Tax Expense',                 'OP'),
        ('8300', 'Other Expenses',                     'OS')
    ) AS v(code, name, tax_code);

    -- ═══════════════════════════════════════════
    -- SEED DOCUMENT SEQUENCES
    -- ═══════════════════════════════════════════

    INSERT INTO core.document_sequence (org_id, document_type, prefix, next_number, padding) VALUES
        (p_org_id, 'SALES_INVOICE',          'INV-',  1, 5),
        (p_org_id, 'SALES_CREDIT_NOTE',      'CN-',   1, 5),
        (p_org_id, 'SALES_DEBIT_NOTE',       'DN-',   1, 5),
        (p_org_id, 'PURCHASE_INVOICE',       'BILL-', 1, 5),
        (p_org_id, 'PURCHASE_CREDIT_NOTE',   'PCN-',  1, 5),
        (p_org_id, 'PURCHASE_DEBIT_NOTE',    'PDN-',  1, 5),
        (p_org_id, 'PURCHASE_ORDER',         'PO-',   1, 5),
        (p_org_id, 'SALES_QUOTE',            'QT-',   1, 5),
        (p_org_id, 'JOURNAL_ENTRY',          'JE-',   1, 6),
        (p_org_id, 'PAYMENT_RECEIVED',       'REC-',  1, 5),
        (p_org_id, 'PAYMENT_MADE',           'PAY-',  1, 5);

    -- ═══════════════════════════════════════════
    -- ACCOUNT TYPE VARCHAR BACKFILL (P9/C-4)
    -- The account_type VARCHAR(50) is the column the API filter reads
    -- (coa/services.list_accounts); the inserts above only set the FK.
    -- Without this backfill the seeded 4000-series revenue accounts are
    -- invisible to ?account_type=REVENUE — the invoice form's
    -- posting-account dropdown is empty on every fresh org.
    -- ═══════════════════════════════════════════

    UPDATE coa.account AS a
       SET account_type = at.code
      FROM coa.account_type AS at
     WHERE at.id = a.account_type_id
       AND a.org_id = p_org_id
       AND a.account_type IS DISTINCT FROM at.code;

END;
$$;

COMMENT ON FUNCTION core.seed_default_chart_of_accounts
    IS 'Seeds a complete Singapore-aligned Chart of Accounts for a new organisation.';


-- ============================================================================
-- §15  APPLICATION ROLES & GRANTS
-- ============================================================================
-- Two PostgreSQL database roles:
--   1. ledgersg_owner — Owns all objects (used for migrations/DDL)
--   2. ledgersg_app   — Application role (used by Django via connection pool)
--
-- The app role gets DML access but no DDL.
-- RLS policies ensure tenant isolation.

-- Create roles (idempotent, P122 / audit 1's M-05): NOLOGIN — the
-- schema file ships NO password at all (the published placeholder is
-- GONE; a deployment that loaded it unrotated left the roles
-- reachable by anyone who could reach port 5432). The login
-- capability + the password arrive ONLY from the bootstrap seam
-- below (psql meta-variables): without them the roles stay NOLOGIN —
-- the deployment is unreachable (fail-closed), never open with a
-- known password. The production boot guard (ledgersg.E096) refuses
-- to serve when the placeholder still authenticates.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'ledgersg_owner') THEN
        CREATE ROLE ledgersg_owner NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'ledgersg_app') THEN
        CREATE ROLE ledgersg_app NOLOGIN;
    END IF;
END $$;

-- The bootstrap seam (P122): pass the passwords AT LOAD TIME —
--   LEDGERSG_APP_PASSWORD=… LEDGERSG_OWNER_PASSWORD=… \
--   psql --set=app_password="$LEDGERSG_APP_PASSWORD" \
--        --set=owner_password="$LEDGERSG_OWNER_PASSWORD" -f this_file.sql
-- (the Docker path: docker-initdb/03-app-role.sh from the required
-- POSTGRES_APP_PASSWORD). Both blocks are psql meta-commands —
-- absent variables skip the ALTERs and the roles stay NOLOGIN.
\if :{?owner_password}
ALTER ROLE ledgersg_owner WITH LOGIN PASSWORD :'owner_password';
\endif
\if :{?app_password}
ALTER ROLE ledgersg_app WITH LOGIN PASSWORD :'app_password';
\endif

-- Schema usage grants
GRANT USAGE ON SCHEMA core, coa, gst, journal, invoicing, banking, audit
    TO ledgersg_app;

-- Table-level grants
-- P230 OPERATOR WARNING: this blanket block is re-runnable, but the
-- v1.2.72 rung narrows FOUR of its grants (the LSG10-I04 revokes) --
-- re-applying THIS BLOCK ALONE silently restores the blanket shape
-- (DELETE on core.app_user; full DML on core.currency,
-- coa.account_type, coa.account_sub_type). ANY re-run of this block
-- MUST be followed by the v1.2.72 REVOKE quartet below (and the
-- audit-log REVOKE pair above -- the same post-conditions class):
--   REVOKE DELETE ON core.app_user FROM ledgersg_app;
--   REVOKE INSERT, UPDATE, DELETE ON core.currency FROM ledgersg_app;
--   REVOKE INSERT, UPDATE, DELETE ON coa.account_type FROM ledgersg_app;
--   REVOKE INSERT, UPDATE, DELETE ON coa.account_sub_type FROM ledgersg_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA
    core, coa, gst, journal, invoicing, banking
    TO ledgersg_app;

-- AUDIT: Append-only — NO UPDATE or DELETE
-- P332 (r4's S-5): the table-level INSERT grant is REVOKED — both writers
-- (audit.append_event + the audit.log_change trigger) are SECURITY DEFINER;
-- a direct insert was RLS-refused anyway. The append-only guarantee no
-- longer depends on policy state. Held volumes: the §13 v1.2.108 rung.
GRANT SELECT ON audit.event_log TO ledgersg_app;
GRANT SELECT ON audit.org_event_log TO ledgersg_app;
-- Explicitly revoke UPDATE/DELETE on audit log
REVOKE UPDATE, DELETE ON audit.event_log FROM ledgersg_app;

-- Sequence grants
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA
    core, coa, gst, journal, invoicing, banking, audit
    TO ledgersg_app;

-- Function execution grants
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA core, gst, journal, audit
    TO ledgersg_app;

-- P220 (v1.2.66, report 4 LSG-L02) — the MFA resolver
-- function-specific EXECUTE hygiene: the blanket grant above leaves
-- the default PUBLIC execute riding under it (any role on the
-- DB could consult the resolver); the pair narrows the consult to the
-- serving role alone (the owner keeps it implicitly as the
-- schema-loading superuser). FUNCTION ONLY — the census HOLDS at
-- 42/141 (the P134 role-rung precedent).
REVOKE EXECUTE ON FUNCTION core.resolve_enforced_mfa_bindings(UUID)
    FROM PUBLIC;
GRANT EXECUTE ON FUNCTION core.resolve_enforced_mfa_bindings(UUID)
    TO ledgersg_app;

-- Default grants for future tables (created by migrations)
ALTER DEFAULT PRIVILEGES IN SCHEMA core, coa, gst, journal, invoicing, banking
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO ledgersg_app;

ALTER DEFAULT PRIVILEGES IN SCHEMA audit
    GRANT SELECT, INSERT ON TABLES TO ledgersg_app;

ALTER DEFAULT PRIVILEGES IN SCHEMA core, coa, gst, journal, invoicing, banking, audit
    GRANT USAGE, SELECT ON SEQUENCES TO ledgersg_app;

-- P119 (v1.2.20) — the statutory-record DELETE privileges: the serving
-- role can never delete a filed return or a journal entry, even before
-- the §11e triggers are consulted (audit 1 H-02's fix leg 3 —
-- belt-and-braces under the triggers; a REVOKE beats a trigger for the
-- "no privilege at all" posture). invoicing.document's DELETE stays
-- granted: the P114 PDPA hard-erase path legitimately deletes
-- past-retention-floor documents as this role (retention-gated and
-- fail-closed in the application layer).
REVOKE DELETE ON gst.return FROM ledgersg_app;
REVOKE DELETE ON journal.entry FROM ledgersg_app;

-- P286/D1 (report 5's H-04 extension): the six auth-table DELETE
-- REVOKEs (totp_device, totp_recovery_code, webauthn_credential,
-- webauthn_challenge, password_reset_token,
-- email_verification_token) live in the §P286 RUNG section at the
-- FILE END — the auth tables are created later than this §15 block
-- (the grants-before-objects ordering the P285 wave's own footer
-- blocks learned).

-- ============================================================================
-- SCHEMA VERIFICATION
-- ============================================================================
-- Quick sanity check to verify all schemas and key objects exist.

DO $$
DECLARE
    v_schema_count INT;
    v_table_count  INT;
    v_func_count   INT;
    v_tax_codes    INT;
    v_currencies   INT;
    v_roles        INT;
BEGIN
    SELECT count(*) INTO v_schema_count
    FROM information_schema.schemata
    WHERE schema_name IN ('core', 'coa', 'gst', 'journal', 'invoicing', 'banking', 'audit');

    SELECT count(*) INTO v_table_count
    FROM information_schema.tables
    WHERE table_schema IN ('core', 'coa', 'gst', 'journal', 'invoicing', 'banking', 'audit')
        AND table_type = 'BASE TABLE';

    SELECT count(*) INTO v_func_count
    FROM information_schema.routines
    WHERE routine_schema IN ('core', 'gst', 'journal', 'audit');

    SELECT count(*) INTO v_tax_codes FROM gst.tax_code;
    SELECT count(*) INTO v_currencies FROM core.currency;
    SELECT count(*) INTO v_roles FROM core.role;

    RAISE NOTICE '';
    RAISE NOTICE '══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  LEDGERSG DATABASE SCHEMA — INSTALLATION COMPLETE';
    RAISE NOTICE '══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  Schemas created:        %', v_schema_count;
    RAISE NOTICE '  Tables created:         %', v_table_count;
    RAISE NOTICE '  Functions created:       %', v_func_count;
    RAISE NOTICE '  GST tax codes seeded:    % (incl. historical rates)', v_tax_codes;
    RAISE NOTICE '  Currencies seeded:       %', v_currencies;
    RAISE NOTICE '  System roles seeded:     %', v_roles;
    RAISE NOTICE '══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  Next steps:';
    RAISE NOTICE '    1. Change ledgersg_owner and ledgersg_app passwords';
    RAISE NOTICE '    2. Create your first organisation via Django admin';
    RAISE NOTICE '    3. The system will auto-seed CoA via';
    RAISE NOTICE '       core.seed_default_chart_of_accounts(org_id, gst_registered)';
    RAISE NOTICE '══════════════════════════════════════════════════════════════';
    RAISE NOTICE '';
END $$;


-- ============================================================================
-- §15b  JWT TOKEN BLACKLIST (v1.0.2 — H-05 remediation)
-- ============================================================================
-- djangorestframework-simplejwt token_blacklist app tables, hand-written
-- to honour SQL-First (the app's bundled migrations are never executed).
-- Field layout mirrors rest_framework_simplejwt.token_blacklist.models.

CREATE TABLE IF NOT EXISTS public.token_blacklist_outstandingtoken (
    id          BIGSERIAL PRIMARY KEY,
    user_id     UUID NULL REFERENCES core.app_user(id) ON DELETE SET NULL,
    jti         VARCHAR(255) NOT NULL UNIQUE,
    token       TEXT NOT NULL,
    created_at  TIMESTAMPTZ NULL,
    expires_at  TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_outstandingtoken_user_id
    ON public.token_blacklist_outstandingtoken(user_id);

CREATE TABLE IF NOT EXISTS public.token_blacklist_blacklistedtoken (
    id             BIGSERIAL PRIMARY KEY,
    token_id       BIGINT NOT NULL UNIQUE
                   REFERENCES public.token_blacklist_outstandingtoken(id)
                   ON DELETE CASCADE,
    blacklisted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Application role access (tokens are user-scoped, not org-scoped: no RLS)
GRANT SELECT, INSERT, UPDATE, DELETE ON
    public.token_blacklist_outstandingtoken,
    public.token_blacklist_blacklistedtoken
    TO ledgersg_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ledgersg_app;


-- ============================================================================
-- §15c  DJANGO FRAMEWORK TABLES (v1.2.1 — P17 fresh-host remediation;
--       v1.2.2 — P18 completion: the ENABLE_ADMIN opt-in surface)
-- ============================================================================
-- django.contrib tables, hand-written to honour SQL-First (the app's
-- bundled migrations are never executed — MIGRATE = False).
--
-- WHY (P17): the pytest teardown of transactional tests runs the `flush`
-- command, whose post_migrate signal (auth's create_permissions) queries
-- django_content_type. On every environment built by the documented
-- setup (schema load only) these tables did not exist — the teardown
-- ERRORED on every transactional test. Long-lived dev environments had
-- the tables from an early `manage.py migrate`; a fresh clone exposed
-- the gap (verified live on the P17 fresh-host rebuild: "relation
-- django_content_type does not exist" at teardown).
--
-- WHY (P18, v1.2.2): the P17 ENABLE_ADMIN gate (config/urls.py mounts
-- /admin/ only when the knob is on — dev default TRUE, production
-- FALSE) needs django_session (admin login) and django_admin_log (the
-- LogEntry audit writes). A schema-only host with the opt-in enabled
-- 500ed on first admin use. The API itself never touches sessions
-- (JWT + HttpOnly refresh cookies), so the flush path is unchanged —
-- these two tables close the admin surface only. The django_celery_beat
-- tables stay intentionally omitted (no beat in the documented runtime;
-- enabling DatabaseScheduler requires a documented maintenance decision).
--
-- Layout mirrors django.contrib.contenttypes.models.ContentType,
-- django.contrib.auth.models.Permission, the migrations recorder,
-- django.contrib.sessions.models.Session and
-- django.contrib.admin.models.LogEntry (user FK → core.app_user's UUID
-- pk, the schema's convention; content_type FK nullable per SET_NULL).
-- Framework rows are global (no RLS, no org column) — same posture as
-- the §15b token tables.

CREATE TABLE IF NOT EXISTS public.django_content_type (
    id          BIGSERIAL PRIMARY KEY,
    app_label   VARCHAR(100) NOT NULL,
    model       VARCHAR(100) NOT NULL,
    CONSTRAINT django_content_type_app_label_model_key UNIQUE (app_label, model)
);

CREATE TABLE IF NOT EXISTS public.auth_permission (
    id              BIGSERIAL PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    content_type_id BIGINT NOT NULL
                    REFERENCES public.django_content_type(id)
                    DEFERRABLE INITIALLY DEFERRED,
    codename        VARCHAR(100) NOT NULL,
    CONSTRAINT auth_permission_content_type_id_codename_key
        UNIQUE (content_type_id, codename)
);

CREATE TABLE IF NOT EXISTS public.django_migrations (
    id      BIGSERIAL PRIMARY KEY,
    app     VARCHAR(255) NOT NULL,
    name    VARCHAR(255) NOT NULL,
    applied TIMESTAMPTZ NOT NULL,
    CONSTRAINT django_migrations_app_name_key UNIQUE (app, name)
);

-- v1.2.2: the ENABLE_ADMIN opt-in surface (P18/BE-L1). Layout mirrors
-- Django 6's contrib sessions/admin migrations exactly.
CREATE TABLE IF NOT EXISTS public.django_session (
    session_key  VARCHAR(40) NOT NULL PRIMARY KEY,
    session_data TEXT        NOT NULL,
    expire_date  TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS django_session_expire_date
    ON public.django_session (expire_date);

CREATE TABLE IF NOT EXISTS public.django_admin_log (
    id              BIGSERIAL PRIMARY KEY,
    action_time     TIMESTAMPTZ NOT NULL,
    object_id       TEXT NULL,
    object_repr     VARCHAR(200) NOT NULL,
    action_flag     SMALLINT NOT NULL
                    CONSTRAINT django_admin_log_action_flag_check
                        CHECK (action_flag >= 0),
    change_message  TEXT NOT NULL,
    content_type_id BIGINT NULL REFERENCES public.django_content_type(id)
                    DEFERRABLE INITIALLY DEFERRED,
    user_id         UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS django_admin_log_content_type_id
    ON public.django_admin_log (content_type_id);
CREATE INDEX IF NOT EXISTS django_admin_log_user_id
    ON public.django_admin_log (user_id);

-- Framework role access (flush + post_migrate read/write these; the
-- admin opt-in writes sessions + LogEntry rows)
GRANT SELECT, INSERT, UPDATE, DELETE ON
    public.django_content_type,
    public.auth_permission,
    public.django_migrations,
    public.django_session,
    public.django_admin_log
    TO ledgersg_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ledgersg_app;

-- P95 (v1.2.6) — the beat container's tables. The P94 compose added the
-- beat service with the pinned DatabaseScheduler
-- (CELERY_BEAT_SCHEDULER, config/settings/base.py), but §15c had
-- deliberately omitted the django_celery_beat tables ("no beat in the
-- documented runtime" — a decision the P94 compose outran): the
-- scheduler reads its models at boot, so the beat container crash-loops
-- on a fresh volume ("relation ... django_celery_beat_* does not
-- exist"). The DDL below is rendered from the pinned package's own
-- migration chain (sqlmigrate 0001..0019 on a scratch database, dumped
-- with pg_dump) — the SQL-First framework-table precedent (§15c).
CREATE TABLE IF NOT EXISTS public.django_celery_beat_crontabschedule (
    id           integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    minute       varchar(240) NOT NULL,
    hour         varchar(96)  NOT NULL,
    day_of_week  varchar(64)  NOT NULL,
    day_of_month varchar(124) NOT NULL,
    month_of_year varchar(64) NOT NULL,
    timezone     varchar(63)  NOT NULL
);
CREATE TABLE IF NOT EXISTS public.django_celery_beat_intervalschedule (
    id     integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    every  integer NOT NULL,
    period varchar(24) NOT NULL
);
CREATE TABLE IF NOT EXISTS public.django_celery_beat_solarschedule (
    id        integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    event     varchar(24) NOT NULL,
    latitude  numeric(9,6) NOT NULL,
    longitude numeric(9,6) NOT NULL,
    CONSTRAINT django_celery_beat_solar_event_lat_lon_uniq
        UNIQUE (event, latitude, longitude)
);
CREATE TABLE IF NOT EXISTS public.django_celery_beat_clockedschedule (
    id           integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    clocked_time timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS public.django_celery_beat_periodictask (
    id              integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    name            varchar(200) NOT NULL UNIQUE,
    task            varchar(200) NOT NULL,
    args            text NOT NULL,
    kwargs          text NOT NULL,
    queue           varchar(200),
    exchange        varchar(200),
    routing_key     varchar(200),
    priority        integer,
    headers         text NOT NULL,
    expires         timestamptz,
    expire_seconds  integer
        CONSTRAINT django_celery_beat_pt_expire_seconds_chk
        CHECK (expire_seconds >= 0),
    enabled         boolean NOT NULL,
    last_run_at     timestamptz,
    total_run_count integer NOT NULL
        CONSTRAINT django_celery_beat_pt_total_run_count_chk
        CHECK (total_run_count >= 0),
    date_changed    timestamptz NOT NULL,
    description     text NOT NULL,
    one_off         boolean NOT NULL,
    start_time      timestamptz,
    crontab_id      integer
        REFERENCES public.django_celery_beat_crontabschedule(id)
        DEFERRABLE INITIALLY DEFERRED,
    interval_id     integer
        REFERENCES public.django_celery_beat_intervalschedule(id)
        DEFERRABLE INITIALLY DEFERRED,
    solar_id        integer
        REFERENCES public.django_celery_beat_solarschedule(id)
        DEFERRABLE INITIALLY DEFERRED,
    clocked_id      integer
        REFERENCES public.django_celery_beat_clockedschedule(id)
        DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE IF NOT EXISTS public.django_celery_beat_periodictasks (
    ident       smallint PRIMARY KEY,
    last_update timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS django_celery_beat_pt_crontab_idx
    ON public.django_celery_beat_periodictask (crontab_id);
CREATE INDEX IF NOT EXISTS django_celery_beat_pt_interval_idx
    ON public.django_celery_beat_periodictask (interval_id);
CREATE INDEX IF NOT EXISTS django_celery_beat_pt_solar_idx
    ON public.django_celery_beat_periodictask (solar_id);
CREATE INDEX IF NOT EXISTS django_celery_beat_pt_clocked_idx
    ON public.django_celery_beat_periodictask (clocked_id);

-- Framework access: the beat scheduler (worker/beat containers, the
-- systemd deployment) reads AND writes these tables as ledgersg_app.
GRANT SELECT, INSERT, UPDATE, DELETE ON
    public.django_celery_beat_crontabschedule,
    public.django_celery_beat_intervalschedule,
    public.django_celery_beat_solarschedule,
    public.django_celery_beat_clockedschedule,
    public.django_celery_beat_periodictask,
    public.django_celery_beat_periodictasks
    TO ledgersg_app;


-- ============================================================================
-- §16  MONETARY CAPACITY WIDENING (v1.1.0 — H-03 remediation, 2026-11-21)
-- ============================================================================
--
-- WHY: NUMERIC(10,4) capped every monetary value at S$999,999.9999
-- (6 integer digits). The Singapore GST registration threshold is S$1M
-- turnover, so every GST-registered organisation's F5 Box 13 (total
-- revenue) could overflow, as could any >= S$1M invoice line, document
-- total, or journal debit/credit ("numeric field overflow … must round
-- to an absolute value less than 10^6" — verified live).
--
-- WHAT: all 47 monetary columns (the fresh-load DDL above already defines
-- them as NUMERIC(19,4); max value ~10^15) — this section is the IN-PLACE
-- migration for databases initialised on schema <= v1.0.2.
--
-- HOW (safe, non-destructive):
--   * ALTER COLUMN … TYPE on NUMERIC only rewrites the column metadata
--     when the value range is widened — no data conversion, no data loss.
--   * invoicing.document.amount_due is a GENERATED ALWAYS AS
--     (total_amount - amount_paid) STORED column: PostgreSQL refuses to
--     alter a column a generated column depends on, so it is dropped and
--     re-added with the identical expression AFTER its inputs are widened
--     (sequence verified on a live database before shipping).
--
-- Idempotent guard: the whole block is a no-op once no NUMERIC(10,4)
-- columns remain. Run connected as a role that owns the tables (e.g.
-- ledgersg / postgres in dev).

DO $$
DECLARE
    remaining integer;
BEGIN
    SELECT COUNT(*) INTO remaining
    FROM information_schema.columns
    WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')
      AND data_type = 'numeric' AND numeric_precision = 10 AND numeric_scale = 4;

    IF remaining = 0 THEN
        RAISE NOTICE '§16: no NUMERIC(10,4) columns remain — already widened, skipping.';
    ELSE
        -- invoicing.document.amount_due (GENERATED) — drop, widen inputs, re-add
        ALTER TABLE invoicing.document DROP COLUMN amount_due;
-- BANKING
-- banking.bank_account (1 columns)
ALTER TABLE banking.bank_account ALTER COLUMN opening_balance TYPE NUMERIC(19,4);
-- banking.bank_transaction (2 columns)
ALTER TABLE banking.bank_transaction ALTER COLUMN amount TYPE NUMERIC(19,4);
ALTER TABLE banking.bank_transaction ALTER COLUMN running_balance TYPE NUMERIC(19,4);
-- banking.payment (3 columns)
ALTER TABLE banking.payment ALTER COLUMN amount TYPE NUMERIC(19,4);
ALTER TABLE banking.payment ALTER COLUMN base_amount TYPE NUMERIC(19,4);
ALTER TABLE banking.payment ALTER COLUMN fx_gain_loss TYPE NUMERIC(19,4);
-- banking.payment_allocation (2 columns)
ALTER TABLE banking.payment_allocation ALTER COLUMN allocated_amount TYPE NUMERIC(19,4);
ALTER TABLE banking.payment_allocation ALTER COLUMN base_allocated_amount TYPE NUMERIC(19,4);
-- GST
-- gst.return (15 columns)
ALTER TABLE gst.return ALTER COLUMN box10_tourist_refund TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box11_bad_debt_relief TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box12_pre_reg_input_tax TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box13_total_revenue TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box14_reverse_charge_supplies TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box15_electronic_marketplace TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box1_std_rated_supplies TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box2_zero_rated_supplies TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box3_exempt_supplies TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box4_total_supplies TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box5_total_taxable_purchases TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box6_output_tax TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box7_input_tax_claimable TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box8_net_gst TYPE NUMERIC(19,4);
ALTER TABLE gst.return ALTER COLUMN box9_imports_under_schemes TYPE NUMERIC(19,4);
-- INVOICING
-- invoicing.contact (1 columns)
ALTER TABLE invoicing.contact ALTER COLUMN credit_limit TYPE NUMERIC(19,4);
-- invoicing.document (8 columns)
ALTER TABLE invoicing.document ALTER COLUMN amount_paid TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document ALTER COLUMN base_subtotal TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document ALTER COLUMN base_total_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document ALTER COLUMN base_total_gst TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document ALTER COLUMN subtotal TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document ALTER COLUMN total_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document ALTER COLUMN total_discount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document ALTER COLUMN total_gst TYPE NUMERIC(19,4);
-- invoicing.document_line (9 columns)
ALTER TABLE invoicing.document_line ALTER COLUMN base_gst_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN base_line_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN base_total_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN discount_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN gst_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN line_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN quantity TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN total_amount TYPE NUMERIC(19,4);
ALTER TABLE invoicing.document_line ALTER COLUMN unit_price TYPE NUMERIC(19,4);
-- JOURNAL
-- journal.line (5 columns)
ALTER TABLE journal.line ALTER COLUMN base_credit TYPE NUMERIC(19,4);
ALTER TABLE journal.line ALTER COLUMN base_debit TYPE NUMERIC(19,4);
ALTER TABLE journal.line ALTER COLUMN credit TYPE NUMERIC(19,4);
ALTER TABLE journal.line ALTER COLUMN debit TYPE NUMERIC(19,4);
ALTER TABLE journal.line ALTER COLUMN tax_amount TYPE NUMERIC(19,4);
        ALTER TABLE invoicing.document ADD COLUMN amount_due NUMERIC(19,4)
            GENERATED ALWAYS AS (total_amount - amount_paid) STORED;
        RAISE NOTICE '§16: widened % monetary column(s) to NUMERIC(19,4).', remaining;
    END IF;
END
$$;

-- Verification: must return 0 after the migration.
-- SELECT COUNT(*) FROM information_schema.columns
-- WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')
--   AND data_type = 'numeric' AND numeric_precision = 10 AND numeric_scale = 4;


-- ============================================================================
-- §17  RLS COMPLETION (v1.2.0 — H-6 + M-6a remediation, 2026-11-26)
-- ============================================================================
-- The 2026-11-24 independent audit (H-6, live pg_class evidence) found six
-- tenant-data tables without working RLS: core.organisation (policies existed
-- but RLS was never ENABLED — inert), core.user_organisation, core.role,
-- gst.organisation_peppol_settings, gst.tax_code and audit.event_log. This
-- section completes the coverage, idempotently (safe to re-run on a live DB;
-- count-then-skip guards on every ALTER).
--
-- DESIGN TRADEOFFS (documented for the next auditor):
--   * core.organisation + core.user_organisation allow NULL-context reads:
--     the login route, the org-list route (GET /auth/me) and the middleware's
--     pre-context membership check all run BEFORE any org context exists.
--     The APPLICATION layer (membership checks in the services/middleware)
--     remains the gate on those routes; RLS still enforces org-scoped
--     UPDATE/DELETE and (for organisation) a permissive INSERT (org creation
--     precedes context — P14/C-1 sets the context inside the creation
--     transaction for the seed writes).
--   * core.role + gst.tax_code: `org_id IS NULL OR org_id = current` — both
--     carry SYSTEM rows (org_id NULL, shared reference data) alongside
--     org-scoped rows (rate history / custom roles).
--   * audit.event_log: strict org scope on SELECT/UPDATE/DELETE. INSERT stays
--     open to the definer trigger (audit rows are written by table triggers,
--     not by the application role directly).

-- ──────────────────────────────────────────────
-- 17a. core.organisation — enable RLS (the §12 policies were inert)
-- ──────────────────────────────────────────────
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'organisation' AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.organisation ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.organisation FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§17: RLS enabled on core.organisation';
    ELSE
        RAISE NOTICE '§17: core.organisation already has RLS — skipping';
    END IF;
END
$$;

-- Bootstrap-aware policies: NULL-context SELECT (login / org list / org
-- creation), permissive INSERT (creation precedes context), org-scoped
-- UPDATE/DELETE.
DROP POLICY IF EXISTS rls_select_organisation ON core.organisation;
DROP POLICY IF EXISTS rls_insert_organisation ON core.organisation;
DROP POLICY IF EXISTS rls_update_organisation ON core.organisation;
DROP POLICY IF EXISTS rls_delete_organisation ON core.organisation;

-- P95/A04: the NULL-context read-all branch is GONE. The organisation
-- row is readable only through the org context (the create_organisation
-- flow's transaction-local set_config) or the caller's OWN membership —
-- a session with no context reads ZERO organisation rows (the auditor's
-- P1 probe read every tenant, plaintext AP key included).
CREATE POLICY rls_select_organisation ON core.organisation
    FOR SELECT USING (
        id = core.current_org_id()       -- org-scoped reads (incl. the
                                          -- creation flow's set_config)
        OR id IN (SELECT org_id FROM core.user_organisation
                  WHERE user_id = core.current_user_id())
    );
CREATE POLICY rls_insert_organisation ON core.organisation
    FOR INSERT WITH CHECK (TRUE);           -- org creation precedes context
CREATE POLICY rls_update_organisation ON core.organisation
    FOR UPDATE USING (id = core.current_org_id())
    WITH CHECK (id = core.current_org_id());
CREATE POLICY rls_delete_organisation ON core.organisation
    FOR DELETE USING (id = core.current_org_id());

-- ──────────────────────────────────────────────
-- 17b. core.user_organisation — membership rows
-- ──────────────────────────────────────────────
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'user_organisation' AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.user_organisation ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.user_organisation FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§17: RLS enabled on core.user_organisation';
    ELSE
        RAISE NOTICE '§17: core.user_organisation already has RLS — skipping';
    END IF;
END
$$;

-- The middleware's membership verification runs BEFORE the org context is
-- set (it must read the row to decide) — NULL-context SELECT is required;
-- writes are org-scoped.
DROP POLICY IF EXISTS rls_select_user_organisation ON core.user_organisation;
DROP POLICY IF EXISTS rls_insert_user_organisation ON core.user_organisation;
DROP POLICY IF EXISTS rls_update_user_organisation ON core.user_organisation;
DROP POLICY IF EXISTS rls_delete_user_organisation ON core.user_organisation;

-- P95/A04: membership rows are readable only through the org context or
-- the caller's own user id — never through a NULL context. The
-- middleware sets app.current_user_id BEFORE the membership
-- verification (the early-user-context contract, see §17b note below).
CREATE POLICY rls_select_user_organisation ON core.user_organisation
    FOR SELECT USING (
        org_id = core.current_org_id()
        OR user_id = core.current_user_id()
    );
CREATE POLICY rls_insert_user_organisation ON core.user_organisation
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_user_organisation ON core.user_organisation
    FOR UPDATE USING (org_id = core.current_org_id())
    WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_delete_user_organisation ON core.user_organisation
    FOR DELETE USING (org_id = core.current_org_id());

-- ──────────────────────────────────────────────
-- 17c. core.role — system roles (org_id NULL) + org roles
-- ──────────────────────────────────────────────
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'role' AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.role ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.role FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§17: RLS enabled on core.role';
    ELSE
        RAISE NOTICE '§17: core.role already has RLS — skipping';
    END IF;
END
$$;

DROP POLICY IF EXISTS rls_select_role ON core.role;
DROP POLICY IF EXISTS rls_insert_role ON core.role;
DROP POLICY IF EXISTS rls_update_role ON core.role;
DROP POLICY IF EXISTS rls_delete_role ON core.role;

-- NULL-context SELECT (same tradeoff class as 17b): the middleware's
-- pre-context role attach (request.org_role, used by the permission
-- gates) runs BEFORE the org context exists — it reads the membership's
-- role through the same connection. The application layer's membership
-- check remains the gate; role rows carry names + flags, not user data.
-- P95/A04: same fail-closed shape — system roles (org_id IS NULL) stay
-- visible to every authenticated caller, org roles only through the org
-- context or the caller's own membership. A NULL context reads system
-- roles and nothing else.
CREATE POLICY rls_select_role ON core.role
    FOR SELECT USING (
        org_id IS NULL
        OR org_id = core.current_org_id()
        OR org_id IN (SELECT org_id FROM core.user_organisation
                      WHERE user_id = core.current_user_id())
    );
CREATE POLICY rls_insert_role ON core.role
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_role ON core.role
    FOR UPDATE USING (org_id IS NULL OR org_id = core.current_org_id())
    WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_delete_role ON core.role
    FOR DELETE USING (org_id = core.current_org_id());

-- ──────────────────────────────────────────────
-- 17d. gst.organisation_peppol_settings — strict org scope
-- ──────────────────────────────────────────────
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'gst' AND c.relname = 'organisation_peppol_settings' AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE gst.organisation_peppol_settings ENABLE ROW LEVEL SECURITY;
        ALTER TABLE gst.organisation_peppol_settings FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§17: RLS enabled on gst.organisation_peppol_settings';
    ELSE
        RAISE NOTICE '§17: gst.organisation_peppol_settings already has RLS — skipping';
    END IF;
END
$$;

DROP POLICY IF EXISTS rls_select_organisation_peppol_settings ON gst.organisation_peppol_settings;
DROP POLICY IF EXISTS rls_insert_organisation_peppol_settings ON gst.organisation_peppol_settings;
DROP POLICY IF EXISTS rls_update_organisation_peppol_settings ON gst.organisation_peppol_settings;
DROP POLICY IF EXISTS rls_delete_organisation_peppol_settings ON gst.organisation_peppol_settings;

CREATE POLICY rls_select_organisation_peppol_settings ON gst.organisation_peppol_settings
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_organisation_peppol_settings ON gst.organisation_peppol_settings
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_organisation_peppol_settings ON gst.organisation_peppol_settings
    FOR UPDATE USING (org_id = core.current_org_id())
    WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_delete_organisation_peppol_settings ON gst.organisation_peppol_settings
    FOR DELETE USING (org_id = core.current_org_id());

-- ──────────────────────────────────────────────
-- 17e. gst.tax_code — system rows (rate history) + org rows
-- ──────────────────────────────────────────────
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'gst' AND c.relname = 'tax_code' AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE gst.tax_code ENABLE ROW LEVEL SECURITY;
        ALTER TABLE gst.tax_code FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§17: RLS enabled on gst.tax_code';
    ELSE
        RAISE NOTICE '§17: gst.tax_code already has RLS — skipping';
    END IF;
END
$$;

DROP POLICY IF EXISTS rls_select_tax_code ON gst.tax_code;
DROP POLICY IF EXISTS rls_insert_tax_code ON gst.tax_code;
DROP POLICY IF EXISTS rls_update_tax_code ON gst.tax_code;
DROP POLICY IF EXISTS rls_delete_tax_code ON gst.tax_code;

CREATE POLICY rls_select_tax_code ON gst.tax_code
    FOR SELECT USING (org_id IS NULL OR org_id = core.current_org_id());
CREATE POLICY rls_insert_tax_code ON gst.tax_code
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_tax_code ON gst.tax_code
    FOR UPDATE USING (org_id IS NULL OR org_id = core.current_org_id())
    WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_delete_tax_code ON gst.tax_code
    FOR DELETE USING (org_id = core.current_org_id());

-- ──────────────────────────────────────────────
-- 17f. audit.event_log — strict org scope; the INSERT and SELECT
-- policies carry the P64 scoping (v1.2.3 §18 — the §17 fresh-load
-- form and the §18 in-place form are byte-identical)
-- ──────────────────────────────────────────────
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'audit' AND c.relname = 'event_log' AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE audit.event_log ENABLE ROW LEVEL SECURITY;
        ALTER TABLE audit.event_log FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§17: RLS enabled on audit.event_log';
    ELSE
        RAISE NOTICE '§17: audit.event_log already has RLS — skipping';
    END IF;
END
$$;

DROP POLICY IF EXISTS rls_select_event_log ON audit.event_log;
DROP POLICY IF EXISTS rls_insert_event_log ON audit.event_log;
DROP POLICY IF EXISTS rls_update_event_log ON audit.event_log;
DROP POLICY IF EXISTS rls_delete_event_log ON audit.event_log;

CREATE POLICY rls_select_event_log ON audit.event_log
    FOR SELECT USING (
        org_id = core.current_org_id()
        OR (org_id IS NULL AND core.current_org_id() IS NULL)
    );
-- P64/BE-M1 (the second face): the SELECT policy's NULL branch is REQUIRED for
-- the ORM's INSERT ... RETURNING id (Django's PK fetch): the pre-org LOGIN/
-- LOGOUT emission (P11/M-8) inserts a NULL-org row with no tenant context,
-- and the RETURNING read is governed by the SELECT policy — under the old
-- org-only USING the read was rejected and the emission's try/except
-- swallowed it, so pre-org auth rows NEVER landed in production (proven
-- live, session 148; the suite ran as the superuser, RLS off, and never saw
-- it). The only readers of this table are the ORM's own RETURNING and ops
-- (no API endpoint reads audit.event_log — verified); no user-facing read
-- surface widens.
-- P64/BE-M1: the INSERT forgery closed. WITH CHECK (TRUE) let the runtime
-- role ledgersg_app fabricate audit rows for ANY org (proven live, session
-- 148: a forged foreign-org row landed as id 322). The scoped check keeps
-- the two legitimate shapes and rejects everything else: the pre-org
-- LOGIN/LOGOUT row (P11/M-8 — org_id NULL with no tenant context, the
-- first branch) and the org-attributed write under the tenant context
-- (the banking emission sites + the fixed auth emission — the second
-- branch). The SECURITY DEFINER trigger (audit.log_change, owned by the
-- schema-loading SUPERUSER) bypasses RLS and is unaffected.
CREATE POLICY rls_insert_event_log ON audit.event_log
    FOR INSERT WITH CHECK (
        (org_id IS NULL AND core.current_org_id() IS NULL)
        OR org_id = core.current_org_id()
    );
CREATE POLICY rls_update_event_log ON audit.event_log
    FOR UPDATE USING (FALSE);      -- the audit trail is append-only
CREATE POLICY rls_delete_event_log ON audit.event_log
    FOR DELETE USING (FALSE);      -- 5-year retention, no deletions

-- ──────────────────────────────────────────────
-- 17g. M-6a: pin the SECURITY DEFINER audit function's search_path
-- (privilege-escalation hardening — the function must resolve names through
-- a pinned path, never the caller's)
-- ──────────────────────────────────────────────
ALTER FUNCTION audit.log_change() SET search_path = pg_catalog, audit, public;

-- Verification (run manually after loading):
--   SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
--   WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit')
--     AND c.relkind = 'r' AND c.relrowsecurity
--   ORDER BY 1;   -- every tenant table must appear

-- ============================================================================
-- §18  AUDIT INSERT POLICY SCOPING (v1.2.3 — P64/BE-M1 remediation,
-- 2026-12-01)
-- ============================================================================
-- The INSERT forgery surface, closed. Pre-v1.2.3 the INSERT policy was
-- WITH CHECK (TRUE) — the runtime role ledgersg_app (bound by this table's
-- FORCE RLS) could fabricate audit rows for ANY org: proven live in session
-- 148 (a forged foreign-org row landed as id 322, then was cleaned). And
-- the second face of the same finding: the ORM's INSERT ... RETURNING id
-- is governed by the SELECT policy, so the pre-org LOGIN/LOGOUT row
-- (org_id NULL, no tenant context — the P11/M-8 emission shape) could
-- never land in production under the app role (the emission's try/except
-- silently swallowed the rejection; the suite ran as the superuser, RLS
-- off, and never saw it).
--
-- The remediation scopes BOTH policies around the two legitimate shapes:
--   the pre-org auth row     (org_id NULL,    no tenant context)
--   the org-scoped emission (org_id = the tenant context)
-- and rejects everything else (foreign-org forgeries above all). The
-- SECURITY DEFINER trigger (audit.log_change, owned by the schema-loading
-- SUPERUSER) bypasses RLS and is unaffected.
--
-- This block is IDEMPOTENT (the §15c/§16/§17 precedent: DROP IF EXISTS +
-- CREATE): safe to apply to any v1.2.2 database in place, and a no-op
-- re-create on a fresh load (§17f's fresh-load form above is
-- byte-identical). The standing gate:
-- apps/backend/tests/security/test_audit_log_insert_policy_p64.py.
--
-- Verification (run manually after applying):
--   SELECT with_check FROM pg_policies
--     WHERE schemaname='audit' AND tablename='event_log'
--       AND policyname='rls_insert_event_log';
--   -- expected: ((org_id IS NULL AND (current_org_id() IS NULL)) OR
--   --            (org_id = current_org_id()))  — the pg_policies rendering
--
-- P103/M-06: the byte-identical DROP+CREATE pair that lived here is
-- REMOVED — §17f's fresh-load form is the single source of both the
-- SELECT and the INSERT policy (this section is now the rationale
-- documentation; §19 still drops the INSERT policy and replaces the
-- write path with the SECURITY DEFINER writer — the documented
-- lifecycle). The single-source gate:
-- apps/backend/tests/security/test_schema_rls_generator_drift_p103.py.


-- ============================================================================
-- §19  AUDIT SECURITY-DEFINER WRITER (v1.2.4 — P65/BE-M1 remediation,
-- 2026-12-01)
-- ============================================================================
-- The write-surface closure, completing §18. Two app-role-reachable shapes
-- remained open under the scoped INSERT policy (both executed live in
-- session 150): (a) the NULL-org noise forgery — a direct INSERT with
-- org_id NULL and an arbitrary action/entity/payload landed under the NULL
-- branch (row id 716, then cleaned); (b) the context-setting bypass —
-- set_config('app.current_org_id', X) followed by an INSERT whose org_id
-- matches X landed (the §18 policy's own scoped branch, satisfied by a
-- SELF-SET context: the ground truth the policy compares against is
-- caller-controllable).
--
-- The full closure (registered since P64): SECURITY DEFINER-only writers.
-- audit.append_event is the ONLY INSERT path for the runtime role, and the
-- org is DERIVED from non-forgeable ground truth — never a parameter, never
-- the context:
--   • the entity-bearing shape (the 9 banking emission sites): the org is
--     DERIVED from a live whitelisted row — the audited entity itself
--     (the default; exactly what the log_change trigger reads from
--     NEW.org_id), or an explicit org-source ANCHOR for the two shapes
--     whose entity is not a live row: the import-batch emission
--     (entity_id is the virtual batch id; the anchor is the bank_account
--     the import targeted) and the unallocate DELETE emission (the
--     allocation row is already deleted; the anchor is the locked
--     payment). The org-source row is whitelisted (banking.bank_account,
--     banking.payment, banking.payment_allocation, banking.bank_transaction
--     — the four tables the emission sites write about;
--     format('%I.%I') is applied only after the pair passes the
--     whitelist, so the dynamic SQL is bounded) and must exist.
--   • the auth shape (core.app_user — the _emit_auth_audit sites): the org
--     is the user's DEFAULT membership (NULL for the pre-org shape, the
--     P11/M-8 contract); the shape is constrained to LOGIN/LOGOUT with
--     entity_id = the acting user and user_id NOT NULL.
-- With the org derived from a live subject row, an audit row's org
-- attribution can no longer be FALSE. The honest residual: a compromised
-- app role can still fabricate EVENTS about subjects it can name (the DB
-- layer cannot witness what the app layer did) — the fabrication is
-- bounded to the subject's own org and the CHECK vocabulary. That is the
-- strongest DB-layer-closable statement.
--
-- The INSERT policy is DROPPED: with RLS FORCE and no INSERT policy,
-- direct INSERT by any non-superuser role is denied. The SELECT policy
-- stays byte-identical (§18's form — the read side is unchanged). The
-- SECURITY DEFINER trigger (audit.log_change, owned by the schema-loading
-- SUPERUSER) keeps its own path, unaffected — the P64 verification.
--
-- This block is IDEMPOTENT (the §15c/§16/§17/§18 precedent): CREATE OR
-- REPLACE FUNCTION + DROP POLICY IF EXISTS — safe to apply to any v1.2.3
-- database in place, and a no-op re-run on a fresh load (the §17f form
-- creates the INSERT policy, §18 scopes it, §19 drops it and creates the
-- writer; the end state is identical on both paths). The standing gate:
-- apps/backend/tests/security/test_audit_log_secdef_writers_p65.py.
--
-- Verification (run manually after applying):
--   SELECT policyname FROM pg_policies
--     WHERE schemaname='audit' AND tablename='event_log' AND cmd='INSERT';
--   -- expected: 0 rows (no INSERT policy — the definer path is the only write)
--   SELECT p.proconfig FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
--     WHERE n.nspname='audit' AND p.proname='append_event';
--   -- expected: {search_path=pg_catalog, audit, public} (the log_change pin)

DROP POLICY IF EXISTS rls_insert_event_log ON audit.event_log;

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
        -- The auth shape: the auth-shape vocabulary below; entity_id = the
        -- acting user; the org is the user's DEFAULT membership (NULL
        -- pre-org). The auth shape never carries an org-source anchor
        -- (its ground truth is the membership itself) and always carries
        -- the actor (the P11 emission contract).
        -- P331 (v1.2.107, r4's L-06): the word RECOVERY_CODE_USED joins
        -- the auth-shape whitelist — the CHECK vocabulary carried it
        -- since the MFA rungs while THIS list lagged, so the service
        -- layer's emission was refused 42501 and dropped on the
        -- fail-open leg (a burned recovery code left no evidence). The
        -- lesson the p222 doctrine already names for the CHECK list,
        -- now pinned for this list too (tests/security/
        -- test_recovery_code_audit_p331.py a4/a5: the LIVE whitelist
        -- carries every action the MFA service emits on this shape).
        IF p_user_id IS NULL THEN
            RAISE EXCEPTION 'audit append: the auth shape requires the acting user'
                USING ERRCODE = '42501';
        END IF;
        IF p_action NOT IN ('LOGIN', 'LOGOUT', 'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED', 'ACCOUNT_UNLOCKED', 'MFA_ENABLED', 'MFA_DISABLED', 'MFA_STEP_UP', 'BREACH_ALERT', 'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED', 'MFA_DEVICE_LOCKED', 'MFA_DEVICE_OPERATOR_UNLOCK', 'RECOVERY_CODE_USED') THEN
            RAISE EXCEPTION 'audit append: the core.app_user shape is the auth-shape vocabulary only (LOGIN/LOGOUT/PASSWORD_RESET/EMAIL_VERIFIED/ACCOUNT_LOCKED/ACCOUNT_UNLOCKED/MFA_ENABLED/MFA_DISABLED/MFA_STEP_UP/BREACH_ALERT/MFA_PASSKEY_ADDED/MFA_PASSKEY_REMOVED/MFA_DEVICE_LOCKED/MFA_DEVICE_OPERATOR_UNLOCK/RECOVERY_CODE_USED)'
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
        -- v1.2.90 (P274 — R16-M02's determinism arm): the default-org
        -- read resolves DETERMINISTICALLY (the newest default wins) —
        -- the unordered LIMIT 1 picked an arbitrary row when a user
        -- held multiple defaults (the pre-P274 service shape).
        SELECT uo.org_id INTO v_org_id
        FROM core.user_organisation uo
        WHERE uo.user_id = p_user_id AND uo.is_default
        ORDER BY uo.accepted_at DESC, uo.created_at DESC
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
            ('gst', 'reminder_delivery'),
            -- P240/M06-deeper (v1.2.79): the claim-then-verify UEN
            -- lifecycle row — the org-bearing subject of the
            -- UEN_CLAIM_VERIFIED/TRANSFERRED/RELEASED emissions (the
            -- claim carries org_id on its own row, the same live-row
            -- doctrine; the reservation evidence's own subject).
            ('core', 'uen_claim'),
            -- P241/M07-deeper (v1.2.80): the sole-filer break-glass
            -- record — the org-bearing subject of the
            -- FILING_BREAK_GLASS_CREATED/USED/REVIEWED/REVOKED
            -- emissions (the record carries org_id on its own row,
            -- the same live-row doctrine; the emergency grant's own
            -- subject).
            ('core', 'filing_break_glass'),
            -- P249/LSG16-H03 (v1.2.85): the InvoiceNow coverage
            -- ledger — the org-bearing subject of the coverage
            -- declaration/lifecycle emissions (the row carries
            -- org_id on its own row, the same live-row doctrine).
            ('gst', 'invoicenow_coverage_document')
        ) THEN
            RAISE EXCEPTION 'audit append: %.% is not an emission-whitelisted table',
                v_src_schema, v_src_table
                USING ERRCODE = '42501';
        END IF;
        -- P221: the organisation row is its own org anchor (its id IS
        -- the org_id — the table carries no org_id column of its own);
        -- every other member derives from its live row's org_id.
        -- P223 (report 6's LSG8-M09): the branch SELECTS the live row
        -- — the existence check every other whitelisted member carries
        -- (a bogus UUID must RAISE the unknown-org refusal below,
        -- never land a row anchored to a nonexistent organisation; the
        -- bare assignment was the P221 regression the audit traced).
        IF (v_src_schema, v_src_table) = ('core', 'organisation') THEN
            SELECT id INTO v_org_id FROM core.organisation WHERE id = v_src_id;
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
    END IF;
END
$$;


-- ──────────────────────────────────────────────
-- P111. The prescribed-period + IGDS upgrade path (fresh installs get
-- both columns inline in the CREATE TABLE above; a v1.2.18 host
-- re-runs THIS block — every statement idempotent: ADD COLUMN IF NOT
-- EXISTS is a no-op on a second pass, and the DO-block constraint
-- re-adds ride the duplicate_object handler [PostgreSQL has no ADD
-- CONSTRAINT IF NOT EXISTS — the P104 precedent]).
-- ──────────────────────────────────────────────

ALTER TABLE core.organisation
    ADD COLUMN IF NOT EXISTS gst_prescribed_offset_months SMALLINT;
ALTER TABLE core.organisation
    ADD COLUMN IF NOT EXISTS igds_approved BOOLEAN NOT NULL DEFAULT FALSE;

DO $$
BEGIN
    ALTER TABLE core.organisation
        ADD CONSTRAINT chk_gst_prescribed_offset CHECK (
            gst_prescribed_offset_months IS NULL
            OR (gst_prescribed_offset_months >= 0 AND gst_prescribed_offset_months <= 11)
        );
EXCEPTION
    WHEN duplicate_object THEN NULL;  -- the constraint already exists
END
$$;

DO $$
BEGIN
    ALTER TABLE core.organisation
        ADD CONSTRAINT chk_igds_requires_gst CHECK (
            igds_approved = FALSE OR gst_registered = TRUE
        );
EXCEPTION
    WHEN duplicate_object THEN NULL;  -- the constraint already exists
END
$$;


-- ──────────────────────────────────────────────
-- P108. The tax-point + TX-E upgrade path (fresh installs get both
-- inline above — the column in the CREATE TABLE, the seed's NULL box
-- in the INSERT; a v1.2.15 host re-runs THIS block — every statement
-- idempotent: ADD COLUMN IF NOT EXISTS is a no-op on a second pass,
-- and the UPDATE re-writes the same NULL).
-- ──────────────────────────────────────────────

ALTER TABLE invoicing.document
    ADD COLUMN IF NOT EXISTS tax_point_date DATE;

COMMENT ON COLUMN invoicing.document.tax_point_date
    IS 'The time-of-supply basis (P108, v1.2.16): the IRAS earlier-of rule — invoice issuance or payment receipt, whichever is EARLIER. Stamped at the issue date on approval; a pre-invoice deposit payment moves it back to the payment date at allocation (the receipt period owns the output tax). NULL = pre-P108 row: every read path COALESCEs to document_date.';

-- P108/C1: the TX-E semantics fix on existing hosts (the seed's own
-- shape above). The UPDATE is org-agnostic: the tax codes are seeded
-- per-organisation with this exact code/description pair, and rows
-- the operator renamed deliberately do NOT match (the honest
-- opt-out — a renamed code is an operator decision, not drift).
UPDATE gst.tax_code
   SET f5_purchase_box = NULL
 WHERE code = 'TX-E'
   AND description = 'Taxable Purchase — Input Tax Denied';


-- ─────────────────────────────────────────
-- P109. The partial-exemption apportionment upgrade path (fresh
-- installs get everything inline above — the is_residual_input_tax
-- column and the TX-RE seed in the CREATE/INSERT blocks, the four
-- gst.return attribution columns in the CREATE TABLE; a v1.2.16 host
-- re-runs THIS block — every statement idempotent: ADD COLUMN IF NOT
-- EXISTS is a no-op on a second pass, and the guarded INSERT skips a
-- seeded TX-RE row).
-- ─────────────────────────────────────────

ALTER TABLE gst.tax_code
    ADD COLUMN IF NOT EXISTS is_residual_input_tax BOOLEAN NOT NULL DEFAULT FALSE;

-- the TX-RE system seed for existing hosts. The guard is required:
-- the UNIQUE(org_id, code, effective_from) constraint does NOT catch
-- a duplicate system row (NULL org_id rows are distinct in
-- PostgreSQL), so the WHERE NOT EXISTS is the idempotence.
INSERT INTO gst.tax_code (
    code, description, rate,
    is_input, is_output, is_claimable, is_reverse_charge,
    is_residual_input_tax,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
)
SELECT 'TX-RE', 'Residual Input Tax (Apportioned)', 0.0900,
       TRUE, FALSE, FALSE, FALSE,
       TRUE,
       DATE '2024-01-01', NULL,
       NULL, 5, 7,
       57
WHERE NOT EXISTS (
    SELECT 1 FROM gst.tax_code
     WHERE code = 'TX-RE' AND org_id IS NULL
);

ALTER TABLE gst.return
    ADD COLUMN IF NOT EXISTS residual_input_tax NUMERIC(19,4) NOT NULL DEFAULT 0;
ALTER TABLE gst.return
    ADD COLUMN IF NOT EXISTS apportionment_rate SMALLINT;
ALTER TABLE gst.return
    ADD COLUMN IF NOT EXISTS apportioned_input_tax NUMERIC(19,4) NOT NULL DEFAULT 0;
ALTER TABLE gst.return
    ADD COLUMN IF NOT EXISTS de_minimis_satisfied BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE gst.return
    ADD COLUMN IF NOT EXISTS legacy_fallback_rows INTEGER NOT NULL DEFAULT 0;  -- P120 (v1.2.21): audit 2's H-02 — the FX-fallback disclosure

-- the whole-percent bound (a no-op re-add on hosts that already
-- carry it from the CREATE TABLE; PostgreSQL has no
-- ADD CONSTRAINT IF NOT EXISTS, so the duplicate_object handler is
-- the idempotence — the P104 DO-block precedent)
DO $$
BEGIN
    ALTER TABLE gst.return
        ADD CONSTRAINT chk_apportionment_rate CHECK (
            apportionment_rate IS NULL
            OR (apportionment_rate >= 0 AND apportionment_rate <= 100)
        );
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;


-- ──────────────────────────────────────────────
-- P106c. The audit-trail diff's existing-database upgrade path
-- (fresh installs get the NOT NULL DEFAULT '{}' column inline in the
-- CREATE TABLE above + the diff-computing append_event above; a
-- v1.2.13 host re-runs THIS block — every statement idempotent: the
-- backfill is a no-op on a second pass, SET DEFAULT re-sets the same
-- default, SET NOT NULL on an already-NOT-NULL column succeeds, and
-- CREATE OR REPLACE re-installs the same function body).
-- ──────────────────────────────────────────────

-- the backfill first: the pre-P106 NULL rows (the P105 session's live
-- count: 246) become the honest empty diff — nothing was knowable for
-- them, and '{}' is the column's own convention for "no diff".
UPDATE audit.event_log
   SET changed_fields = '{}'
 WHERE changed_fields IS NULL;

ALTER TABLE audit.event_log
    ALTER COLUMN changed_fields SET DEFAULT '{}';

ALTER TABLE audit.event_log
    ALTER COLUMN changed_fields SET NOT NULL;


-- ──────────────────────────────────────────────
-- P125. The SGD base-amount history backfill (v1.2.25 — audit 2's
-- H-02 "backfilling history" leg; fresh installs get every line
-- stamped at posting — the P82 journal path — so this block is a
-- no-op on a fresh host; a pre-P82/v1.2.24 host re-runs THIS block:
-- the UPDATE is idempotent by construction — once a row is stamped,
-- the WHERE no longer matches it).
-- ──────────────────────────────────────────────

-- P125 (v1.2.25): an unstamped line (base_line_amount NULL/0 with a
-- non-zero line_amount — the exact row the F5 compute's COALESCE
-- fallback reads, the legacy_fallback_rows count) on an SGD document
-- carries its OWN correct SGD base amounts (the 1.0 rate:
-- line_amount IS the base). Unstamped lines on FX documents are
-- deliberately NOT stamped — the historical rate is unknowable
-- post-hoc, and inventing one would misstate history the other way;
-- those rows stay governed by the legacy_fallback_rows count + the
-- P125 REVIEWED filing gate.
UPDATE invoicing.document_line dl
   SET base_line_amount  = dl.line_amount,
       base_gst_amount   = COALESCE(dl.gst_amount, 0),
       base_total_amount = COALESCE(dl.total_amount, 0)
 WHERE COALESCE(dl.base_line_amount, 0) = 0
   AND COALESCE(dl.line_amount, 0) <> 0
   AND EXISTS (SELECT 1
                 FROM invoicing.document d
                WHERE d.id = dl.document_id
                  AND d.currency = 'SGD');


-- ──────────────────────────────────────────────
-- P131. The historical rate bands' existing-database upgrade path
-- (v1.2.27 — audit 1's F-06; fresh installs get the six codes' bands
-- inline in the §14e seed blocks above — a v1.2.26 host re-runs THIS
-- block: the guarded INSERT's WHERE NOT EXISTS anti-join is the
-- idempotence — the UNIQUE(org_id, code, effective_from) constraint
-- does NOT catch duplicate system rows because NULL org_id rows are
-- distinct in PostgreSQL, so the anti-join IS the guard).
-- ──────────────────────────────────────────────

-- the 8% era (1 Jan 2023 → 31 Dec 2023) for the six codes that
-- previously carried no history
INSERT INTO gst.tax_code (
    code, description, rate,
    is_input, is_output, is_claimable, is_reverse_charge,
    is_residual_input_tax,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
)
SELECT v.code, v.description, v.rate,
       v.is_input, v.is_output, v.is_claimable, v.is_reverse_charge,
       v.is_residual,
       v.effective_from, v.effective_to,
       v.s_box, v.p_box, v.t_box,
       v.display_order
  FROM (VALUES
    ('DS',    'Deemed Supply (8%)',                       0.0800,
     FALSE, TRUE, TRUE, FALSE, FALSE,
     DATE '2023-01-01', DATE '2023-12-31', 1, NULL, 6, 15),
    ('IM',    'Import Supply (8%)',                       0.0800,
     TRUE, FALSE, TRUE, FALSE, FALSE,
     DATE '2023-01-01', DATE '2023-12-31', NULL, 5, 7, 52),
    ('TX-E',  'Taxable Purchase — Input Tax Denied (8%)', 0.0800,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     DATE '2023-01-01', DATE '2023-12-31', NULL, NULL, NULL, 55),
    ('BL',    'Blocked Input Tax (8%)',                  0.0800,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     DATE '2023-01-01', DATE '2023-12-31', NULL, NULL, NULL, 60),
    ('RS',    'Reverse Charge (8%)',                     0.0800,
     TRUE, FALSE, FALSE, TRUE, TRUE,
     DATE '2023-01-01', DATE '2023-12-31', NULL, 5, 7, 95),
    ('RS-AT', 'Reverse Charge — Attributable (8%)',       0.0800,
     TRUE, FALSE, TRUE, TRUE, FALSE,
     DATE '2023-01-01', DATE '2023-12-31', NULL, 5, 7, 96),
    ('TX-RE', 'Residual Input Tax (8%)',                 0.0800,
     TRUE, FALSE, FALSE, FALSE, TRUE,
     DATE '2023-01-01', DATE '2023-12-31', NULL, 5, 7, 57),
    -- the 7% era (1 Jul 2007 → 31 Dec 2022) — the same six codes
    ('DS',    'Deemed Supply (7%)',                       0.0700,
     FALSE, TRUE, TRUE, FALSE, FALSE,
     DATE '2007-07-01', DATE '2022-12-31', 1, NULL, 6, 15),
    ('IM',    'Import Supply (7%)',                       0.0700,
     TRUE, FALSE, TRUE, FALSE, FALSE,
     DATE '2007-07-01', DATE '2022-12-31', NULL, 5, 7, 52),
    ('TX-E',  'Taxable Purchase — Input Tax Denied (7%)', 0.0700,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     DATE '2007-07-01', DATE '2022-12-31', NULL, NULL, NULL, 55),
    ('BL',    'Blocked Input Tax (7%)',                  0.0700,
     TRUE, FALSE, FALSE, FALSE, FALSE,
     DATE '2007-07-01', DATE '2022-12-31', NULL, NULL, NULL, 60),
    ('RS',    'Reverse Charge (7%)',                     0.0700,
     TRUE, FALSE, FALSE, TRUE, TRUE,
     DATE '2007-07-01', DATE '2022-12-31', NULL, 5, 7, 95),
    ('RS-AT', 'Reverse Charge — Attributable (7%)',       0.0700,
     TRUE, FALSE, TRUE, TRUE, FALSE,
     DATE '2007-07-01', DATE '2022-12-31', NULL, 5, 7, 96),
    ('TX-RE', 'Residual Input Tax (7%)',                 0.0700,
     TRUE, FALSE, FALSE, FALSE, TRUE,
     DATE '2007-07-01', DATE '2022-12-31', NULL, 5, 7, 57)
  ) AS v(code, description, rate,
         is_input, is_output, is_claimable, is_reverse_charge,
         is_residual, effective_from, effective_to,
         s_box, p_box, t_box, display_order)
 WHERE NOT EXISTS (
     SELECT 1 FROM gst.tax_code t
      WHERE t.code = v.code
        AND t.org_id IS NULL
        AND t.effective_from = v.effective_from
 );


-- ============================================================================
-- §20  EMAIL-TOKEN INVITATIONS (v1.2.5 — P89 remediation, 2026-12-04)
-- ============================================================================
-- The P87 invite model's registered boundary, closed: invite_member
-- resolved the email to an EXISTING core.app_user and raised typed
-- user_not_found otherwise — a manager inviting a colleague without a
-- LedgerSG account received an error instead of an invitation. P89 ships
-- the email-token flow: an unregistered email gets a core.email_invitation
-- row (the capability token stored as sha256 hex — the raw token is
-- delivered by email ONLY, never returned to the inviter), a 7-day expiry,
-- and a single-use claim. The claim lives on the AUTH namespace
-- (/api/v1/auth/email-invitations/claim/ — the P87 accept-surface
-- constraint: the claimer has no org context), and requires BOTH the
-- token (proof the email was received — registration carries no email
-- verification, so email-match alone would be claimable by a squatter)
-- AND the authenticated user's email matching the invitation's email.
-- The claim creates core.user_organisation in the ACCEPTED state (the
-- token IS the acceptance proof) and carries the P85 membership-cache
-- invalidation (the grant site, the org-creation precedent).
--
-- Policy shape (the §17b user_organisation precedent): the SELECT policy
-- allows the NULL-context pre-position read (the auth namespace reads its
-- rows without an org context; the application layer's email binding
-- remains the gate there) OR the org-scoped read; the write policies are
-- org-scoped. One outstanding invitation per (org, email): the PARTIAL
-- unique index over unclaimed, unrevoked rows — after a claim or a
-- withdraw, a fresh invitation may be sent.
--
-- This block is IDEMPOTENT (the §15c/§16/§17/§18/§19 precedent): CREATE
-- TABLE IF NOT EXISTS + DROP POLICY IF EXISTS — safe to apply to any
-- v1.2.4 database in place, and a no-op re-run on a fresh load. The
-- standing gates: apps/backend/tests/core/test_email_invitations_p89.py
-- + tests/core/test_email_invitation_endpoints_p89.py.

CREATE TABLE IF NOT EXISTS core.email_invitation (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id          UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    email           VARCHAR(254) NOT NULL,                -- stored lowercased (the claim match is case-insensitive)
    role_id         UUID NOT NULL REFERENCES core.role(id) ON DELETE RESTRICT,
    token_hash      CHAR(64) NOT NULL UNIQUE,             -- sha256 hex of the single-use token
    invited_by      UUID REFERENCES core.app_user(id),
    invited_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at      TIMESTAMPTZ NOT NULL,                 -- invite time + 7 days (the service constant)
    accepted_at     TIMESTAMPTZ,
    accepted_by     UUID REFERENCES core.app_user(id),
    revoked_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- one outstanding invitation per (org, email) while unclaimed + unrevoked;
-- a claimed or withdrawn invitation frees the pair for a fresh invite
CREATE UNIQUE INDEX IF NOT EXISTS uq_email_invitation_outstanding
    ON core.email_invitation(org_id, email)
    WHERE accepted_at IS NULL AND revoked_at IS NULL;

CREATE INDEX IF NOT EXISTS idx_email_invitation_email
    ON core.email_invitation(email);

COMMENT ON TABLE core.email_invitation
    IS 'Email-token invitations for unregistered users (P89): the capability row — the sha256 token hash, the 7-day expiry, the single-use claim creating an accepted core.user_organisation on the auth namespace.';

-- §17-pattern RLS: enable + force (idempotent)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'email_invitation'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.email_invitation ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.email_invitation FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§20: RLS enabled on core.email_invitation';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_email_invitation ON core.email_invitation;
DROP POLICY IF EXISTS rls_insert_email_invitation ON core.email_invitation;
DROP POLICY IF EXISTS rls_update_email_invitation ON core.email_invitation;
DROP POLICY IF EXISTS rls_delete_email_invitation ON core.email_invitation;

CREATE POLICY rls_select_email_invitation ON core.email_invitation
    FOR SELECT USING (
        core.current_org_id() IS NULL       -- the pre-context auth-namespace claim read
        OR org_id = core.current_org_id()
    );
CREATE POLICY rls_insert_email_invitation ON core.email_invitation
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_email_invitation ON core.email_invitation
    FOR UPDATE USING (org_id = core.current_org_id())
    WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_delete_email_invitation ON core.email_invitation
    FOR DELETE USING (org_id = core.current_org_id());

-- ============================================================================
-- P101/A14 (v1.2.10) — THE ACCOUNT-SECURITY TABLES
-- ============================================================================
-- The A14 remediation's capability rows, the P89 email_invitation shape
-- exactly: the single-use token stored as its sha256 hex (the raw token
-- is delivered by email ONLY — never in any API payload), a short TTL,
-- a one-live-token-per-user partial unique index (a fresh request
-- REVOKES the outstanding row first — the service seam; the index
-- backstops the race), and §17-pattern RLS scoped to the AUTH namespace
-- (the request/confirm surfaces run AllowAny with no org context — the
-- NULL-context reads and writes; the tenant context never touches these
-- rows, so a tenant-scoped session can neither read nor forge a token).
-- No DELETE policy: rows live as security records (used/revoked stamps
-- are the lifecycle; the P89 doctrine).
--
-- The standing gates: apps/backend/tests/security/test_account_security_p101.py.

-- ──────────────────────────────────────────────
-- P101a. The password-reset capability
-- ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS core.password_reset_token (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    token_hash   CHAR(64) NOT NULL UNIQUE,             -- sha256 hex of the single-use token
    expires_at   TIMESTAMPTZ NOT NULL,                 -- request time + 30 minutes (the service constant)
    used_at      TIMESTAMPTZ,                          -- the single-use stamp
    revoked_at   TIMESTAMPTZ,                          -- superseded by a fresher request
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- one LIVE token per user while unused + unrevoked; a fresh request
-- revokes the predecessor at the service seam, the index backstops races
CREATE UNIQUE INDEX IF NOT EXISTS uq_password_reset_live
    ON core.password_reset_token(user_id)
    WHERE used_at IS NULL AND revoked_at IS NULL;

COMMENT ON TABLE core.password_reset_token
    IS 'Password-reset capability rows (P101/A14): the sha256 token hash, the 30-minute TTL, the single-use stamp — the raw token is delivered by email only; a successful confirm revokes every outstanding refresh token (the H-05 doctrine).';

-- §17-pattern RLS: enable + force (idempotent)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'password_reset_token'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.password_reset_token ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.password_reset_token FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§20: RLS enabled on core.password_reset_token';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_password_reset_token ON core.password_reset_token;
DROP POLICY IF EXISTS rls_insert_password_reset_token ON core.password_reset_token;
DROP POLICY IF EXISTS rls_update_password_reset_token ON core.password_reset_token;

CREATE POLICY rls_select_password_reset_token ON core.password_reset_token
    FOR SELECT USING (
        core.current_org_id() IS NULL               -- the auth-namespace claim read
        OR core.current_user_id() = user_id        -- the owner own row
    );
CREATE POLICY rls_insert_password_reset_token ON core.password_reset_token
    FOR INSERT WITH CHECK (core.current_org_id() IS NULL);
CREATE POLICY rls_update_password_reset_token ON core.password_reset_token
    FOR UPDATE USING (core.current_org_id() IS NULL);
-- no DELETE policy — the residue doctrine (records, not rows, are the lifecycle)

-- ──────────────────────────────────────────────
-- P101b. The email-verification capability
-- ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS core.email_verification_token (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    token_hash   CHAR(64) NOT NULL UNIQUE,             -- sha256 hex of the single-use token
    expires_at   TIMESTAMPTZ NOT NULL,                 -- request time + 24 hours (the service constant)
    used_at      TIMESTAMPTZ,                          -- the single-use stamp
    revoked_at   TIMESTAMPTZ,                          -- superseded by a fresher request
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- one LIVE verification token per user while unused + unrevoked
CREATE UNIQUE INDEX IF NOT EXISTS uq_email_verification_live
    ON core.email_verification_token(user_id)
    WHERE used_at IS NULL AND revoked_at IS NULL;

COMMENT ON TABLE core.email_verification_token
    IS 'Email-verification capability rows (P101/A14): the sha256 token hash, the 24-hour TTL, the single-use stamp — the raw token is delivered by email only; registration mints the first, the confirm stamps core.app_user.email_verified_at (the soft-flag contract).';

-- §17-pattern RLS: enable + force (idempotent)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'email_verification_token'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.email_verification_token ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.email_verification_token FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§20: RLS enabled on core.email_verification_token';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_email_verification_token ON core.email_verification_token;
DROP POLICY IF EXISTS rls_insert_email_verification_token ON core.email_verification_token;
DROP POLICY IF EXISTS rls_update_email_verification_token ON core.email_verification_token;

CREATE POLICY rls_select_email_verification_token ON core.email_verification_token
    FOR SELECT USING (
        core.current_org_id() IS NULL               -- the auth-namespace claim read
        OR core.current_user_id() = user_id         -- the owner own row
    );
CREATE POLICY rls_insert_email_verification_token ON core.email_verification_token
    FOR INSERT WITH CHECK (core.current_org_id() IS NULL);
CREATE POLICY rls_update_email_verification_token ON core.email_verification_token
    FOR UPDATE USING (core.current_org_id() IS NULL);
-- no DELETE policy — the residue doctrine

-- ──────────────────────────────────────────────
-- P101c. The audit action vocabulary's existing-database upgrade path
-- (fresh installs get the extended CHECK inline in the CREATE TABLE
-- above; the pre-v1.2.10 database carries the unnamed constraint the
-- DDL engine generated, so the drop list covers both shapes).
-- ──────────────────────────────────────────────
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P194 (v1.2.54, report 1's M-3): the device-lock evidence word
        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P211 (v1.2.65): the recovery-code consume word
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary —
        -- the approval toggle own typed evidence words.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));

-- ============================================================================
-- §21  THE PDPA SURFACE (v1.2.11 — P102/M-03 remediation, 2026-12-06)
-- ============================================================================
-- The independent audit's M-03 ("No dedicated PDPA surface evidenced"):
-- contacts hold names, emails, addresses, UENs — while no consent/DNC
-- records, no subject-access export, no masking policy, and no PII
-- retention schedule existed anywhere. This section lands the data layer
-- of the PDPA batch: the consent records (one live consent per
-- (contact, purpose, channel) — a fresh grant supersedes, a withdrawal
-- stamps), the contact's do-not-contact suppression flag, the role's
-- can_view_contact_pii masking flag (the read-scoped control over the
-- communication channels; the Viewer system seed carries FALSE), and the
-- audit vocabulary's four PDPA words above. The subject-access export,
-- the retention-floor-aware erasure, and the token retention purge live
-- at the service seam (apps/core/services/pdpa_service.py +
-- apps/core/tasks.py); docs/PDPA_RETENTION_MATRIX.md is the inventory +
-- the matrix (pinned by tests/security/test_pdpa_p102.py + the
-- pdpa-doc truth gate).

-- ──────────────────────────────────────────────
-- P102a. The consent records
-- ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS core.consent_record (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id            UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    contact_id        UUID NOT NULL REFERENCES invoicing.contact(id) ON DELETE CASCADE,
    purpose           VARCHAR(20) NOT NULL
        CHECK (purpose IN ('MARKETING')),          -- transactional purpose is statutory/by-contract (no consent needed)
    channel           VARCHAR(10) NOT NULL
        CHECK (channel IN ('EMAIL', 'SMS', 'PHONE')),
    granted_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    source            VARCHAR(50),                   -- the capture channel ('web-form', 'import', …)
    withdrawn_at      TIMESTAMPTZ,                   -- the data subject's (or manager's) withdrawal
    withdrawn_reason  VARCHAR(255),
    superseded_at     TIMESTAMPTZ,                   -- replaced by a fresher grant (the one-live-consent doctrine)
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- one LIVE consent per (contact, purpose, channel) while neither
-- withdrawn nor superseded; the service marks the predecessor, the
-- index backstops the race.
CREATE UNIQUE INDEX IF NOT EXISTS uq_consent_record_live
    ON core.consent_record(contact_id, purpose, channel)
    WHERE withdrawn_at IS NULL AND superseded_at IS NULL;

CREATE INDEX IF NOT EXISTS idx_consent_record_contact
    ON core.consent_record(contact_id);

CREATE TRIGGER trg_consent_record_updated_at
    BEFORE UPDATE ON core.consent_record
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE core.consent_record
    IS 'PDPA consent records (P102/M-03): one live MARKETING consent per (contact, purpose, channel) — a fresh grant supersedes the predecessor, a withdrawal stamps the row (records, not deletes, are the lifecycle); the audit vocabulary carries CONSENT_GRANT/CONSENT_WITHDRAW on this entity.';

-- §17b-pattern RLS (the table is created here, after the §12 loop —
-- the P96 end-of-file entity convention): enable + force (idempotent),
-- then the four org-scoped policies (the §12 shape verbatim).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'consent_record'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.consent_record ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.consent_record FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§21: RLS enabled on core.consent_record';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_consent_record ON core.consent_record;
DROP POLICY IF EXISTS rls_insert_consent_record ON core.consent_record;
DROP POLICY IF EXISTS rls_update_consent_record ON core.consent_record;
DROP POLICY IF EXISTS rls_delete_consent_record ON core.consent_record;

CREATE POLICY rls_select_consent_record ON core.consent_record
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_consent_record ON core.consent_record
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_consent_record ON core.consent_record
    FOR UPDATE USING (org_id = core.current_org_id());
CREATE POLICY rls_delete_consent_record ON core.consent_record
    FOR DELETE USING (org_id = core.current_org_id());

-- ──────────────────────────────────────────────
-- P102a-2. The retention purge (the first enforced matrix row)
--
-- The P101 token tables carry NO DELETE policy by design ("records,
-- not rows, are the lifecycle") — but docs/PDPA_RETENTION_MATRIX.md
-- row 1 makes the purpose-expiry class an enforced retention row: rows
-- expired more than the grace window past are PURGED daily. The purge
-- runs as this SECURITY DEFINER function (the §19 append_event
-- precedent: owned by the schema owner, RLS-exempt by ownership,
-- EXECUTE granted to the runtime role) — the app role can never DELETE
-- the capability rows directly.
-- ──────────────────────────────────────────────
CREATE OR REPLACE FUNCTION core.purge_expired_pdpa_tokens(p_grace_days INT DEFAULT 30)
RETURNS INTEGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, core, public   -- the log_change discipline (M-6a)
AS $$
DECLARE
    v_deleted INT := 0;
    v_total   INT := 0;
BEGIN
    IF p_grace_days < 1 THEN
        RAISE EXCEPTION 'purge_expired_pdpa_tokens: the grace window must be >= 1 day'
            USING ERRCODE = '22023';
    END IF;
    DELETE FROM core.password_reset_token
        WHERE expires_at < NOW() - make_interval(days => p_grace_days);
    GET DIAGNOSTICS v_deleted = ROW_COUNT;
    v_total := v_total + v_deleted;
    DELETE FROM core.email_verification_token
        WHERE expires_at < NOW() - make_interval(days => p_grace_days);
    GET DIAGNOSTICS v_deleted = ROW_COUNT;
    v_total := v_total + v_deleted;
    RETURN v_total;
END;
$$;

COMMENT ON FUNCTION core.purge_expired_pdpa_tokens IS
    'P102/M-03 retention purge: deletes password_reset_token + email_verification_token rows expired more than p_grace_days past (default 30) — the first enforced purpose-expiry row of docs/PDPA_RETENTION_MATRIX.md. SECURITY DEFINER (the §19 writer precedent): the runtime role never DELETEs capability rows directly.';

GRANT EXECUTE ON FUNCTION core.purge_expired_pdpa_tokens(INT) TO ledgersg_app;

-- ──────────────────────────────────────────────
-- P104a. The PDPA breach-notification log (the s26 record surface)
--
-- The P103 forward register's item ("the breach-notification surface
-- — operator-runbook territory"); audit report 2's PDPA-03 row names
-- the gap ("Retention limitation / breach readiness"). PDPA 2020
-- Part 6A (ss 26A–26B): an organisation that becomes aware of a
-- suspected data breach must ASSESS it, KEEP the assessment record
-- even when it concludes "not notifiable", and notify PDPC
-- (significant scale ≥ 500 individuals or significant-harm classes)
-- and the affected individuals (harm classes). This table is the
-- RECORD surface a DPO-operator writes into — the platform records
-- the operator's assessment; it does NOT detect breaches (the honest
-- scope; the detection class is a tenant-side process).
-- ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS core.pdpa_breach_log (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id               UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    reported_by_id       UUID NOT NULL REFERENCES core.app_user(id),
    -- s26's clock starts at DISCOVERY (not at the write of this row)
    discovered_at        TIMESTAMPTZ NOT NULL,
    -- the s26A classes of what happened
    breach_class         VARCHAR(30) NOT NULL
        CHECK (breach_class IN (
            'UNAUTHORISED_ACCESS', 'UNAUTHORISED_DISCLOSURE',
            'LOSS', 'ALTERATION', 'DESTRUCTION'
        )),
    -- the significant-scale test (≥ 500 individuals → PDPC)
    affected_count       INTEGER NOT NULL CHECK (affected_count >= 0),
    description          TEXT NOT NULL,              -- what happened, minimised
    containment_action   TEXT,                        -- what was done about it
    -- the s26B decision: NULL while the assessment is open
    assessment_outcome   VARCHAR(40)
        CHECK (assessment_outcome IN (
            'NOT_NOTIFIABLE', 'NOTIFIABLE_PDPC',
            'NOTIFIABLE_PDPC_INDIVIDUALS'
        )),
    -- the two duty stamps (NULL until each notification duty is met)
    pdpc_notified_at         TIMESTAMPTZ,
    individuals_notified_at  TIMESTAMPTZ,
    -- P107 (v1.2.15): the s26D notification clock (audit 1's M-07) — the
    -- first notifiable assessment stamps the pair; pdpc_due_at is the
    -- statutory deadline (the END of the 3rd calendar day after the
    -- assessment day — PDPA s26D(1)); both NULL until that first
    -- notifiable assessment (pre-existing rows stay NULL — the honest
    -- history; first-notifiable-wins: a re-assessment cannot extend)
    assessed_notifiable_at   TIMESTAMPTZ,
    pdpc_due_at              TIMESTAMPTZ,
    -- the record lifecycle (the assessment record is kept either way)
    status               VARCHAR(10) NOT NULL DEFAULT 'OPEN'
        CHECK (status IN ('OPEN', 'ASSESSED', 'CLOSED')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_pdpa_breach_log_org
    ON core.pdpa_breach_log(org_id, created_at DESC);

CREATE TRIGGER trg_pdpa_breach_log_updated_at
    BEFORE UPDATE ON core.pdpa_breach_log
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE core.pdpa_breach_log
    IS 'PDPA breach-notification log (P104/B, v1.2.13): the s26 record surface — a suspected breach is logged OPEN at discovery, assessed (NOT_NOTIFIABLE / NOTIFIABLE_PDPC / NOTIFIABLE_PDPC_INDIVIDUALS — the significant-scale ≥ 500 test is the affected_count), the two duty stamps track the PDPC + individuals notifications, and the record is KEPT either way (the assessment record survives a not-notifiable conclusion). The platform records the operator''s assessment; it does not detect breaches. Audit vocabulary: PDPA_BREACH_LOGGED / PDPA_BREACH_UPDATED on this row.';

-- §17b-pattern RLS (the consent_record precedent verbatim — the table
-- is created here, after the §12 loop, the P96 end-of-file entity
-- convention): enable + force (idempotent), then the four org-scoped
-- policies.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'pdpa_breach_log'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.pdpa_breach_log ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.pdpa_breach_log FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§21: RLS enabled on core.pdpa_breach_log';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_pdpa_breach_log ON core.pdpa_breach_log;
DROP POLICY IF EXISTS rls_insert_pdpa_breach_log ON core.pdpa_breach_log;
DROP POLICY IF EXISTS rls_update_pdpa_breach_log ON core.pdpa_breach_log;
DROP POLICY IF EXISTS rls_delete_pdpa_breach_log ON core.pdpa_breach_log;

CREATE POLICY rls_select_pdpa_breach_log ON core.pdpa_breach_log
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_pdpa_breach_log ON core.pdpa_breach_log
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_pdpa_breach_log ON core.pdpa_breach_log
    FOR UPDATE USING (org_id = core.current_org_id());
CREATE POLICY rls_delete_pdpa_breach_log ON core.pdpa_breach_log
    FOR DELETE USING (org_id = core.current_org_id());

-- P133 (v1.2.29, audit 2's M-01 — the third ladder rung, THE CLOSE):
-- the transient security-artifact tables the P132 §4 register named
-- next. The token artifacts (email_invitation — org-anchored; the
-- org-less password_reset_token + email_verification_token — the
-- name-guarded NULL anchor) ride the token_hash REDACTION the
-- CREATE OR REPLACE above gained this rung (the sha256 hex never
-- lands in the immutable trail — the P97 envelope doctrine; the
-- consumption/expiry FACTS ride changed_fields). The compliance
-- artifacts: consent_record (the PDPA consent history — grant and
-- withdrawal evidence), pdpa_breach_log (the s26 statutory trail),
-- peppol_transmission_log (the InvoiceNow delivery evidence — its
-- request_hash is a payload DIGEST, not a credential, and rides the
-- payload unredacted by design).
--
-- THE LADDER'S CLOSE — the deliberate exclusions (the final design
-- posture, 32 of 36 domain tables covered after the P136 MFA rung —
-- the two new security-artifact tables carry their trigger by class):
--   audit.event_log       — the trail itself; auditing the trail would recurse
--   core.currency         — CHAR(3) PK, the static ISO-4217 catalogue (rare admin mutations)
--   coa.account_type      — SMALLINT PK, the static reference catalogue (seed data)
--   coa.account_sub_type  — SMALLINT PK, the static reference catalogue (seed data)
-- Their mutations are rare admin operations covered by the app-emit
-- layer; the non-UUID PK shapes would churn the immutable trail's
-- entity_id UUID NOT NULL invariant for one static catalogue each.
-- The register is CLOSED, not parked (new security-artifact tables
-- join their class's trigger + redaction by doctrine — P136).

-- The CREATE OR REPLACE above re-creates the shared writer for the
-- P133 token_hash redaction: the §17g search_path PIN rides with it
-- here (idempotent — the P132 lesson: the rung's CREATE OR REPLACE
-- drops the proconfig unless the ALTER is carried inline).
ALTER FUNCTION audit.log_change() SET search_path = pg_catalog, audit, public;

-- Email invitations (the privilege-grant artifact — token_hash redacted)
DROP TRIGGER IF EXISTS trg_audit_email_invitation ON core.email_invitation;
CREATE TRIGGER trg_audit_email_invitation
    AFTER INSERT OR UPDATE OR DELETE ON core.email_invitation
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Password reset tokens (org-less, token_hash redacted)
DROP TRIGGER IF EXISTS trg_audit_password_reset_token ON core.password_reset_token;
CREATE TRIGGER trg_audit_password_reset_token
    AFTER INSERT OR UPDATE OR DELETE ON core.password_reset_token
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Email verification tokens (org-less, token_hash redacted)
DROP TRIGGER IF EXISTS trg_audit_email_verification_token ON core.email_verification_token;
CREATE TRIGGER trg_audit_email_verification_token
    AFTER INSERT OR UPDATE OR DELETE ON core.email_verification_token
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- PDPA consent records (the consent history)
DROP TRIGGER IF EXISTS trg_audit_consent_record ON core.consent_record;
CREATE TRIGGER trg_audit_consent_record
    AFTER INSERT OR UPDATE OR DELETE ON core.consent_record
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- PDPA breach log (the s26 statutory trail)
DROP TRIGGER IF EXISTS trg_audit_pdpa_breach_log ON core.pdpa_breach_log;
CREATE TRIGGER trg_audit_pdpa_breach_log
    AFTER INSERT OR UPDATE OR DELETE ON core.pdpa_breach_log
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- Peppol transmission log (the delivery evidence)
DROP TRIGGER IF EXISTS trg_audit_peppol_transmission_log ON gst.peppol_transmission_log;
CREATE TRIGGER trg_audit_peppol_transmission_log
    AFTER INSERT OR UPDATE OR DELETE ON gst.peppol_transmission_log
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- ──────────────────────────────────────────────
-- P134 (v1.2.30, audit 1's F-05 — the app-role DB timeouts, the
-- executable half of the request-transaction guardrails)
-- ──────────────────────────────────────────────
-- "One DB transaction spans the entire org-scoped request … Slow
-- external calls hold locks and connections … Fix: KEEP the
-- middleware, but move non-DB I/O to transaction.on_commit hooks or
-- Celery tasks … Set statement_timeout / idle_in_transaction_
-- session_timeout on the app role. Add a query/time budget test for
-- the PDF route." The honest scope census (the P134 §0 ledger):
-- the SMTP half (send_invoice_email_task) and the Peppol AP half
-- (transmit_peppol_invoice_task) already ride Celery, and queue_task
-- itself defers via transaction.on_commit — the P7/P18 groundwork
-- covers the audit's deferral half. This rung lands the DB-level
-- bound the audit names for the KEPT middleware (the C-03 doctrine:
-- SET LOCAL is transaction-scoped, so the request-spanning
-- transaction stays — bounded, now):
--   statement_timeout = '30s'                     — any single OLTP
--     statement beyond 30s is a pathological query (the heaviest
--     live shape — the F5 compute at dev-catalogue scale — completes
--     in well under a second); a FAILURE bound, not a latency target.
--   idle_in_transaction_session_timeout = '60s'  — the request-
--     spanning transaction held across a hung PDF render or an
--     abandoned connection is bounded (an honest WeasyPrint render
--     completes in ~1-3s in dev; 60s catches the pathology).
-- The rung is ROLE-LEVEL ONLY: no table DDL, no policy change (35
-- domain objects / 117 policies unchanged). The dev backend connects
-- as the superuser (ledgersg) — the rung touches only the deployed
-- app-role posture (the rls_smoke stack + the Docker app container,
-- whose queries are sub-second — the generous bounds never bite the
-- honest path). The PDF-route time budget test rides
-- tests/performance/test_pdf_route_time_budget_p134.py; the rung's
-- gates ride tests/security/test_app_role_timeouts_p134.py.
ALTER ROLE ledgersg_app SET statement_timeout = '30s';
ALTER ROLE ledgersg_app SET idle_in_transaction_session_timeout = '60s';

-- ──────────────────────────────────────────────
-- P102b. The contact suppression flag + the role masking flag
-- (idempotent ALTERs — the P99/P100/P101 convention)
-- ──────────────────────────────────────────────
ALTER TABLE invoicing.contact
    ADD COLUMN IF NOT EXISTS do_not_contact BOOLEAN NOT NULL DEFAULT FALSE;
COMMENT ON COLUMN invoicing.contact.do_not_contact
    IS 'The org-side DNC suppression list (P102/M-03): when TRUE every marketing channel is blocked regardless of consent state — the seam the Singapore DNC-registry check starts from.';

ALTER TABLE core.role
    ADD COLUMN IF NOT EXISTS can_view_contact_pii BOOLEAN NOT NULL DEFAULT TRUE;
COMMENT ON COLUMN core.role.can_view_contact_pii
    IS 'The PDPA masking flag (P102/M-03): FALSE masks contact email/phone/fax on every read (the read-only Viewer system seed); the write path rejects masked echoes (the H-04b doctrine).';

-- ──────────────────────────────────────────────
-- P102c. The audit action vocabulary's existing-database upgrade path
-- (fresh installs get the extended CHECK inline in the CREATE TABLE
-- above; the pre-v1.2.11 database carries the v1.2.10 17-word list, so
-- the drop list covers both constraint names as before).
-- P103c (same path, v1.2.12): the list gains PEPPOL_ACK — the shared
-- re-add block above carries the ACCUMULATED vocabulary (the single
-- upgrade source; the drift gate pins it equal to §9's fresh-load form).
-- ──────────────────────────────────────────────

-- ============================================================================
-- §P136  THE MFA/TOTP CORE (v1.2.31 — audit 2's H-02's first leg, 2026-12-08)
-- ============================================================================
-- The independent audit (report 2, H-02, High): "Single-factor
-- authentication only … No TOTP/WebAuthn/passkey … one phished
-- password yields full filing/payment/export control; weakens the PDPA
-- s24 reasonable-protection story for privileged roles." The fix list's
-- FIRST leg — opt-in TOTP — lands its data layer here: the
-- one-device-per-user capability (the Fernet-sealed secret under
-- MFA_ENCRYPTION_KEY — the E098 boot gate guards the envelope; the
-- pending/confirmed lifecycle; the anti-replay timestep counter; the
-- device-scoped 5x/15-min lockout) + the 8-row single-use
-- recovery-code set (sha256 hashes only — the raw codes are shown ONCE
-- at activation; the P101 hash-only doctrine).
--
-- Both tables are the P133 token-artifact class: the audit trigger
-- rides each (the covered census 30 -> 32) + the shared writer's
-- redaction (the sealed secret + the code_hash never ride the
-- immutable trail — the blocks above). The action vocabulary gains
-- MFA_ENABLED / MFA_DISABLED (the auth shape on core.app_user — the
-- P101 precedent; the CHECK + the append_event gate + the re-add
-- ladder blocks above). Domain census: 35 -> 37 objects / 117 -> 123
-- policies.

CREATE TABLE IF NOT EXISTS core.totp_device (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id            UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    secret             TEXT NOT NULL,                  -- the Fernet envelope (enc:<token>) — never plaintext
    confirmed_at       TIMESTAMPTZ,                    -- NULL = a pending enrollment
    revoked_at         TIMESTAMPTZ,                    -- the deactivation stamp (the residue doctrine)
    last_used_at       TIMESTAMPTZ,                    -- the last successful verify
    last_used_counter  BIGINT,                         -- the anti-replay timestep pin (RFC-6238 counter)
    failed_attempts    INTEGER NOT NULL DEFAULT 0,     -- consecutive wrong codes
    locked_until       TIMESTAMPTZ,                    -- the device lockout (5 wrong codes / the escalating ladder)
    lock_count         INTEGER NOT NULL DEFAULT 0,     -- P194 (report 1's M-3): the cumulative lock count — the ladder's key (15 min → 1 h → 24 h; the recovery-code reset clears it)
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- one LIVE device per user (pending or confirmed); a fresh enrollment
-- revokes the PENDING predecessor at the service seam, the index
-- backstops the race; an ENABLED device is never silently replaced
-- (deactivate first — the typed refusal)
CREATE UNIQUE INDEX IF NOT EXISTS uq_totp_device_live
    ON core.totp_device(user_id)
    WHERE revoked_at IS NULL;

COMMENT ON TABLE core.totp_device
    IS 'TOTP device capability rows (P136/H-02): the Fernet-sealed secret, the pending/confirmed lifecycle, the anti-replay timestep counter, the device-scoped 5x/15-min lockout — one live device per user; the secret is sealed under MFA_ENCRYPTION_KEY (the ledgersg.E098 boot gate guards the envelope).';

CREATE TABLE IF NOT EXISTS core.totp_recovery_code (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id    UUID NOT NULL REFERENCES core.totp_device(id) ON DELETE CASCADE,
    user_id      UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    code_hash    CHAR(64) NOT NULL UNIQUE,             -- sha256 hex of the single-use code (never the raw code)
    used_at      TIMESTAMPTZ,                          -- the single-use stamp
    revoked_at   TIMESTAMPTZ,                           -- died with the device (the deactivation kills the set)
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE core.totp_recovery_code
    IS 'TOTP recovery codes (P136/H-02): the 8 single-use rows minted at activation — sha256 hashes only (the raw codes are shown ONCE in the confirm response); consumed in the login code field as the TOTP fallback; the set dies with the device.';

-- §17-pattern RLS: enable + force (idempotent)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'totp_device'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.totp_device ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.totp_device FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§20: RLS enabled on core.totp_device';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_totp_device ON core.totp_device;
DROP POLICY IF EXISTS rls_insert_totp_device ON core.totp_device;
DROP POLICY IF EXISTS rls_update_totp_device ON core.totp_device;

CREATE POLICY rls_select_totp_device ON core.totp_device
    FOR SELECT USING (
        -- v1.2.44 (L-03 SELECT residual): the bare NULL-org branch is
        -- RETIRED — the login path's device read is POST-identification
        -- (the email+password verdict already happened), so the read
        -- carries the user GUC (the service set_config seam, the
        -- organisation-creation precedent) and the owner conjunct is
        -- the ONLY admission. RLS is the isolation layer here.
        core.current_user_id() = user_id        -- the owner own row
    );
CREATE POLICY rls_insert_totp_device ON core.totp_device
    FOR INSERT WITH CHECK (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
CREATE POLICY rls_update_totp_device ON core.totp_device
    FOR UPDATE USING (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
-- no DELETE policy — the residue doctrine (records, not rows, are the lifecycle)

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'totp_recovery_code'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.totp_recovery_code ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.totp_recovery_code FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§20: RLS enabled on core.totp_recovery_code';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_totp_recovery_code ON core.totp_recovery_code;
DROP POLICY IF EXISTS rls_insert_totp_recovery_code ON core.totp_recovery_code;
DROP POLICY IF EXISTS rls_update_totp_recovery_code ON core.totp_recovery_code;

CREATE POLICY rls_select_totp_recovery_code ON core.totp_recovery_code
    FOR SELECT USING (
        -- v1.2.44 (L-03 SELECT residual): the bare NULL-org branch is
        -- RETIRED — the recovery-code fallback read is POST-
        -- identification (the user object exists at the consume seam,
        -- so the read carries the user GUC — the owner conjunct is
        -- the only admission)
        -- the user GUC rides the read own transaction.
        core.current_user_id() = user_id        -- the owner own rows
    );
CREATE POLICY rls_insert_totp_recovery_code ON core.totp_recovery_code
    FOR INSERT WITH CHECK (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
CREATE POLICY rls_update_totp_recovery_code ON core.totp_recovery_code
    FOR UPDATE USING (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
-- no DELETE policy — the residue doctrine

-- The token-artifact class triggers (the P133 doctrine: a security
-- artifact's lifecycle lands the DB trail; the shared writer's
-- redaction carries the sealed secret + the code_hash)
DROP TRIGGER IF EXISTS trg_audit_totp_device ON core.totp_device;
CREATE TRIGGER trg_audit_totp_device
    AFTER INSERT OR UPDATE OR DELETE ON core.totp_device
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

DROP TRIGGER IF EXISTS trg_audit_totp_recovery_code ON core.totp_recovery_code;
CREATE TRIGGER trg_audit_totp_recovery_code
    AFTER INSERT OR UPDATE OR DELETE ON core.totp_recovery_code
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- P138 (the session-284 live catch, re-landed): the explicit app-role
-- grants for the two totp tables — a rung is SELF-CONTAINED regardless
-- of the applying role. A fresh full-file load is covered by §15's
-- ALTER DEFAULT PRIVILEGES (the creator-role doctrine), but a rung
-- applied to a live database by a one-shot script can land the tables
-- without ledgersg_app privileges (observed live: rls_smoke caught the
-- serving role 500ing at the login seam) — the explicit pair below is
-- the belt-and-braces that makes every application path equal.
GRANT SELECT, INSERT, UPDATE, DELETE ON core.totp_device, core.totp_recovery_code TO ledgersg_app;

-- ============================================================================
-- §P137  THE PER-OPERATION MFA STEP-UP + THE BREACH-ALERT ONCE-STAMP
-- (v1.2.32 — audit 2's H-02's second leg, 2026-12-08)
-- ============================================================================
-- Columns + vocabulary ONLY — the domain census is UNCHANGED (37
-- objects / 123 policies / 32 covered tables). The step-up window's
-- stamp: a fresh authenticator code opens the 5-minute window
-- (MFA_STEP_UP_TTL_SECONDS, the service constant); every gate reads
-- the stamp. The breach-alert once-stamp: the login-path screen's
-- dedup — NULL = the user has not yet been alerted for the current
-- corpus. Both words are auth-shape on core.app_user (the P101
-- precedent — the CHECK list + the append_event gate + the re-ADD
-- ladder blocks above).

ALTER TABLE core.totp_device
    ADD COLUMN IF NOT EXISTS last_step_up_at TIMESTAMPTZ;
COMMENT ON COLUMN core.totp_device.last_step_up_at
    IS 'the per-operation step-up window stamp (P137/H-02): set by the step-up verify, read by every seam gate — NULL or older than MFA_STEP_UP_TTL_SECONDS means the gate refuses the typed 403.';

ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS breach_alerted_at TIMESTAMPTZ;
COMMENT ON COLUMN core.app_user.breach_alerted_at
    IS 'the breach-corpus alert once-stamp (P137/H-02): NULL = the user has not yet been alerted for the current corpus — the dedup for the login-path screen + the daily sweep.';

-- the re-ADD ladder (the P101c/P136 doctrine): an existing database
-- whose CHECK constraint predates the two words re-derives the
-- constraint with the vocabulary complete (the drop list covers both
-- named shapes).
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P194 (v1.2.54, report 1's M-3): the device-lock evidence word
        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P211 (v1.2.65): the recovery-code consume word
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary —
        -- the approval toggle own typed evidence words.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));
-- ============================================================================
-- §P139  THE WEBAUTHN/PASSKEY SURFACE (v1.2.33 — audit 2's H-02's third
-- leg, 2026-12-08)
-- ============================================================================
-- The independent audit (report 2, H-02, High): "No
-- TOTP/WebAuthn/passkey … one phished password yields full
-- filing/payment/export control; weakens the PDPA s24
-- reasonable-protection story for privileged roles." The fix list's
-- LAST auth leg — WebAuthn for approvers/admins — lands its data
-- layer here: the browser-credential table (the COSE public key —
-- PUBLIC by design, never sealed; the sign_count monotonic counter —
-- the clone-detection doctrine; the revoke residue) + the
-- challenge table (the Fernet-SEALED server challenge under
-- MFA_ENCRYPTION_KEY — single-use, the 120s TTL, the
-- registration/login/step_up kinds) + the user-level step-up stamp
-- (core.app_user.mfa_step_up_at — the P137 window opened by EITHER
-- factor; the totp device-row stamp stays, written by the totp path).
--
-- Both tables are the P133 token-artifact class: the audit trigger
-- rides each (the covered census 32 -> 34) + the shared writer's
-- redaction (the sealed challenge + the COSE public key never ride
-- the immutable trail). The action vocabulary gains
-- MFA_PASSKEY_ADDED / MFA_PASSKEY_REMOVED (the auth shape on
-- core.app_user — the P101 precedent). Domain census: 37 -> 39
-- objects / 123 -> 129 policies.

CREATE TABLE IF NOT EXISTS core.webauthn_credential (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id            UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    credential_id      TEXT NOT NULL,                  -- the b64url credential id (the browser's handle)
    public_key         TEXT NOT NULL,                  -- the COSE key, b64url — PUBLIC by design, never sealed
    sign_count         BIGINT NOT NULL DEFAULT 0,     -- the monotonic counter (the clone-detection doctrine)
    transports         TEXT,                           -- the comma list (internal/hybrid/usb…) — advisory
    last_used_at       TIMESTAMPTZ,                    -- the last successful assertion
    revoked_at         TIMESTAMPTZ,                    -- the removal stamp (the residue doctrine — no DELETE)
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- a credential id binds ONE live row (a re-registration of the same
-- browser credential is the duplicate refusal); revoked rows keep
-- their residue
CREATE UNIQUE INDEX IF NOT EXISTS uq_webauthn_credential_live
    ON core.webauthn_credential(credential_id)
    WHERE revoked_at IS NULL;

COMMENT ON TABLE core.webauthn_credential
    IS 'WebAuthn credential rows (P139/H-02): the COSE public key (public by design — never sealed), the sign_count monotonic counter (a non-increasing counter is the clone refusal), the revoke residue — one passkey row per browser credential, many per user.';

CREATE TABLE IF NOT EXISTS core.webauthn_challenge (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id       UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    challenge     TEXT NOT NULL,                   -- the Fernet envelope (enc:<token>) — the server challenge is a secret
    kind          TEXT NOT NULL CHECK (kind IN ('registration', 'login', 'step_up', 'passwordless')),
    expires_at    TIMESTAMPTZ NOT NULL,            -- the 120s TTL (WEBAUTHN_CHALLENGE_TTL_SECONDS)
    consumed_at   TIMESTAMPTZ,                      -- the single-use stamp (a finished ceremony consumes)
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


COMMENT ON TABLE core.webauthn_challenge
    IS 'WebAuthn challenge rows (P139/H-02): the Fernet-SEALED server challenge — single-use, 120s TTL, the kind gate (registration/login/step_up/passwordless); a fresh begin supersedes the predecessor of its kind.';

-- P185 (audit 2 finding M-03): the live-challenge DDL backstop — ONE
-- unconsumed challenge row per (user, kind). The pre-P185
-- supersede-on-begin semantic held only at the service seam; two
-- parallel begins could interleave supersede/mint sequences and leave
-- TWO live same-kind challenges (the first client's ceremony dead at
-- its finish). The begin paths now take the AppUser row FOR UPDATE
-- inside ONE atomic block AND the supersede consumes ALL unconsumed
-- same-kind rows (an expired-but-unconsumed row is already dead —
-- the TTL is its own lifecycle; consuming it changes no ceremony
-- outcome and keeps the index predicate IMMUTABLE: NOW() cannot
-- ride an index predicate); this partial-unique index is the DDL
-- backstop for any future begin that skips the lock — the
-- IntegrityError answers as the typed webauthn_challenge_conflict
-- at the seam, never a duplicate-row outcome and never an
-- uncontrolled 500 (the audit's own "that remains an uncontrolled
-- failure" note closed).
CREATE UNIQUE INDEX IF NOT EXISTS uq_webauthn_challenge_live_kind
    ON core.webauthn_challenge(user_id, kind)
    WHERE consumed_at IS NULL;

-- §17-pattern RLS: enable + force (idempotent)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'webauthn_credential'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.webauthn_credential ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.webauthn_credential FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§20: RLS enabled on core.webauthn_credential';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_webauthn_credential ON core.webauthn_credential;
DROP POLICY IF EXISTS rls_insert_webauthn_credential ON core.webauthn_credential;
DROP POLICY IF EXISTS rls_update_webauthn_credential ON core.webauthn_credential;

CREATE POLICY rls_select_webauthn_credential ON core.webauthn_credential
    FOR SELECT USING (
        -- v1.2.44 (L-03 SELECT residual): the bare NULL-org branch is
        -- RETIRED for every post-identification read (the login begin
        -- allow-list, has_live_credential, the registered user list
        -- — every one of them post-identification)
        -- the ONE pre-identification read — the assertion finish
        -- credential-id lookup, where the credential id IS the identity
        -- claim — carries the GUC-set at its seam too (the row user
        -- is resolved from the credential, so the read runs as the
        -- resolved user; the SECURITY DEFINER alternative stays on the
        -- registered forward row).
        core.current_user_id() = user_id        -- the owner own rows
    );
CREATE POLICY rls_insert_webauthn_credential ON core.webauthn_credential
    FOR INSERT WITH CHECK (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
CREATE POLICY rls_update_webauthn_credential ON core.webauthn_credential
    FOR UPDATE USING (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
-- no DELETE policy — the residue doctrine

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'webauthn_challenge'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.webauthn_challenge ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.webauthn_challenge FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§20: RLS enabled on core.webauthn_challenge';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_webauthn_challenge ON core.webauthn_challenge;
DROP POLICY IF EXISTS rls_insert_webauthn_challenge ON core.webauthn_challenge;
DROP POLICY IF EXISTS rls_update_webauthn_challenge ON core.webauthn_challenge;

CREATE POLICY rls_select_webauthn_challenge ON core.webauthn_challenge
    FOR SELECT USING (
        -- v1.2.44 (L-03 SELECT residual): the bare NULL-org branch is
        -- RETIRED — every challenge read (the live-challenge lookup, the
        -- wrong-kind probe) happens with the user already resolved at
        -- the begin (the email+password verdict) or from the credential
        -- row itself; the GUC-set rides each seam.
        core.current_user_id() = user_id
    );
CREATE POLICY rls_insert_webauthn_challenge ON core.webauthn_challenge
    FOR INSERT WITH CHECK (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
CREATE POLICY rls_update_webauthn_challenge ON core.webauthn_challenge
    FOR UPDATE USING (
        core.current_org_id() IS NULL
        -- v1.2.36 (F-07): the user-id conjunct — an org-less
        -- context writes only its OWN rows (the unauthenticated
        -- both-unset shape no longer satisfies the policy)
        AND core.current_user_id() = user_id
    );
-- no DELETE policy — the residue doctrine

-- ──────────────────────────────────────────────
-- P160 (audit 1 L-03, the SELECT residual): the pre-identification
-- claim lookup — the assertion finish credential-id read, where the
-- credential id IS the identity being proven (the SECURITY DEFINER
-- alternative the audit itself registered). The function resolves the
-- credential user (revoked rows included — the caller typed revoked
-- refusal needs the row read; the claim just never lets a revoked
-- row pass silently onward), sets the caller transaction-local user
-- GUC, and returns the user — every SUBSEQUENT read in the finish
-- (the challenge, the gates, the counter update) runs under the
-- owner-conjunct policies. The function reads exactly ONE row by the
-- unique credential id and sets ONLY the user GUC (never the org
-- GUC); the EXECUTE grant is app-role-scoped.
-- ──────────────────────────────────────────────
CREATE OR REPLACE FUNCTION core.claim_webauthn_credential(p_credential_id TEXT)
RETURNS UUID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = core, pg_temp
AS $$
DECLARE
    v_user_id UUID;
BEGIN
    -- P336 (v1.2.109): the LIVE row resolves first — a credential id
    -- that ever names more than one row (the pre-P336 re-registration
    -- shape, or a credential moved between accounts after removal)
    -- must never resolve to a REMOVED row and fail its real owner's
    -- sign-in; the removed rows still resolve (the caller refuses them
    -- typed) when no live row exists.
    SELECT user_id INTO v_user_id
      FROM core.webauthn_credential
     WHERE credential_id = p_credential_id AND revoked_at IS NULL;
    IF v_user_id IS NULL THEN
        SELECT user_id INTO v_user_id
          FROM core.webauthn_credential
         WHERE credential_id = p_credential_id;
    END IF;
    IF v_user_id IS NULL THEN
        RETURN NULL;
    END IF;
    PERFORM set_config('app.current_user_id', v_user_id::TEXT, true);
    RETURN v_user_id;
END;
$$;

COMMENT ON FUNCTION core.claim_webauthn_credential(p_credential_id TEXT)
    IS 'P160/L-03: the assertion-finish pre-identification claim — resolves the credential owner (revoked rows included; the caller refuses them typed) and sets the transaction-local user GUC (the SECURITY DEFINER alternative; reads one row by the unique credential id; the org GUC is never touched).';

GRANT EXECUTE ON FUNCTION core.claim_webauthn_credential(TEXT) TO ledgersg_app;

-- The token-artifact class triggers (the P133 doctrine: a security
-- artifact's lifecycle lands the DB trail; the shared writer's
-- redaction carries the sealed challenge + the COSE key)
DROP TRIGGER IF EXISTS trg_audit_webauthn_credential ON core.webauthn_credential;
CREATE TRIGGER trg_audit_webauthn_credential
    AFTER INSERT OR UPDATE OR DELETE ON core.webauthn_credential
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

DROP TRIGGER IF EXISTS trg_audit_webauthn_challenge ON core.webauthn_challenge;
CREATE TRIGGER trg_audit_webauthn_challenge
    AFTER INSERT OR UPDATE OR DELETE ON core.webauthn_challenge
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- The P138 doctrine (the session-284 live catch): a rung is
-- SELF-CONTAINED regardless of the applying role — the explicit
-- app-role GRANTs for the two webauthn tables.
GRANT SELECT, INSERT, UPDATE, DELETE ON core.webauthn_credential, core.webauthn_challenge TO ledgersg_app;

-- the user-level step-up stamp: BOTH factor paths write it (the totp
-- path keeps the P137 device-row stamp too — the back-compat
-- artifact); require_step_up reads it when the actor holds ANY
-- confirmed second factor.
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS mfa_step_up_at TIMESTAMPTZ;
COMMENT ON COLUMN core.app_user.mfa_step_up_at
    IS 'the user-level step-up window stamp (P139/H-02): written by BOTH factor paths (the totp path also keeps the P137 device-row stamp); read by every seam gate when the actor holds any confirmed second factor — NULL or older than the TTL means the gate refuses.';

-- the re-ADD ladder (the P101c/P136 doctrine): an existing database
-- whose CHECK constraint predates the passkey words re-derives the
-- constraint with the vocabulary complete.
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P194 (v1.2.54, report 1's M-3): the device-lock evidence word
        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P211 (v1.2.65): the recovery-code consume word
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary —
        -- the approval toggle own typed evidence words.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));
-- ============================================================================
-- §P141  THE BREACH-ALERT FORCED-RESET ESCALATION (v1.2.34 — the P140
-- plan's §4 register row 1, 2026-12-09)
-- ============================================================================
-- Column ONLY — the domain census is UNCHANGED (39 objects / 129
-- policies / 34 covered tables; the P137 column-only precedent). The
-- P138 breach-corpus screening's escalation half: the alert trio
-- (the security-alert email + the BREACH_ALERT audit row + the
-- breach_alerted_at once-stamp) now ALSO stamps the forced-reset
-- demand — a corpus-hit user's password is presumed compromised
-- (NIST 800-63B §5.1.1.2: evidence of compromise demands the
-- credential's retirement, not just a notification email), and every
-- login for a flagged user is refused with the typed
-- password_reset_required (AFTER the password verdict — never an
-- oracle; BEFORE the second-factor gates — the password itself is
-- the suspect credential) until a password change clears it:
-- confirm_password_reset (the mailbox-proven path) or
-- change_password (the old-password-proven settings path). The flag
-- deliberately survives unlock_member_account (the operator lockout
-- unlock is a different posture — an operator must never silently
-- dismiss a breach-alert escalation).

ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS password_reset_required_at TIMESTAMPTZ;
COMMENT ON COLUMN core.app_user.password_reset_required_at
    IS 'the breach-alert escalation stamp (P141/register-row-1): NULL = no forced reset demanded; non-NULL = every login is refused with the typed password_reset_required until a password change clears it — written by the alert trio (the login screen + the daily sweep), cleared by BOTH password-change paths (the reset token + the settings change), never by the operator unlock.';

-- v1.2.35 — the P142 passkey passwordless login's rung (constraint-
-- only: core.webauthn_challenge.kind's CHECK admits 'passwordless' —
-- the challenge row's newest kind, minted by begin_passwordless and
-- consumed by the shared finish's login mint; the domain census
-- UNCHANGED at 39 objects / 129 policies / 34 covered tables — no
-- tables, no columns, no policies; the P137 constraint-class
-- precedent). The idempotent ladder rung for existing hosts:
ALTER TABLE core.webauthn_challenge
    DROP CONSTRAINT IF EXISTS webauthn_challenge_kind_check;
ALTER TABLE core.webauthn_challenge
    ADD CONSTRAINT webauthn_challenge_kind_check
    CHECK (kind IN ('registration', 'login', 'step_up', 'passwordless'));
-- v1.2.36 — the P147 MFA write-policy rung (policy-expression-only:
-- the four MFA-table write-policy pairs gain the user-id conjunct —
-- core.totp_device, core.totp_recovery_code, core.webauthn_credential,
-- core.webauthn_challenge, INSERT + UPDATE each). The pre-rung shape
-- (``WITH CHECK (current_org_id() IS NULL)`` alone) let ANY org-less
-- context write ANY user's rows — including the unauthenticated
-- both-unset shape; the service queries are user-scoped (a weakening
-- of the safety net, not a live hole — audit report _3's F-07). The
-- domain census UNCHANGED at 39 objects / 129 policies / 34 covered
-- tables (an expression-only rung — the P137 policy-class precedent).
-- The idempotent ladder rung for existing hosts:
ALTER POLICY rls_insert_totp_device ON core.totp_device
    WITH CHECK (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );
ALTER POLICY rls_update_totp_device ON core.totp_device
    USING (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );
ALTER POLICY rls_insert_totp_recovery_code ON core.totp_recovery_code
    WITH CHECK (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );
ALTER POLICY rls_update_totp_recovery_code ON core.totp_recovery_code
    USING (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );
ALTER POLICY rls_insert_webauthn_credential ON core.webauthn_credential
    WITH CHECK (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );
ALTER POLICY rls_update_webauthn_credential ON core.webauthn_credential
    USING (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );
ALTER POLICY rls_insert_webauthn_challenge ON core.webauthn_challenge
    WITH CHECK (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );
ALTER POLICY rls_update_webauthn_challenge ON core.webauthn_challenge
    USING (
        core.current_org_id() IS NULL
        AND core.current_user_id() = user_id
    );

-- v1.2.37 — the P148 SQL-twin alignment rung (FUNCTION-BODY-ONLY:
-- gst.compute_f5_return aligned with the Python truth on six seams —
-- audit report _3's F-06; the domain census UNCHANGED at 39 objects
-- / 129 policies / 34 covered tables, no table/constraint/policy
-- moves). The aligned seams: (1) the legacy fallback
-- COALESCE(NULLIF(base_line_amount,0), line_amount) in every box sum;
-- (2) the positive status list ('APPROVED','SENT','PARTIALLY_PAID',
-- 'PAID','OVERDUE' — the Python truth's own); (3) the P95
-- deemed-supply (the RC value joins Box 1 + the RC output tax Box 6,
-- not Box 14 alone); (4) Box 13 counts only the MAPPED supply lines
-- (the INNER JOIN + f5_supply_box IN (1,2,3) — out-of-scope never
-- enters revenue); (5) Box 9 manual-only (the ZP fill removed);
-- (6) the P145 RC-excluded apportionment/De Minimis basis + the
-- recompute idempotence (the prior COMPUTED row is replaced; a FILED
-- period still fails closed). The idempotent ladder rung for existing
-- hosts: re-run this function's CREATE OR REPLACE (the whole body
-- above is idempotent).


-- v1.2.38 — the P149 payment + sid-bound step-up rung (COLUMN-ONLY:
-- the domain census UNCHANGED at 39 objects / 129 policies / 34
-- covered tables — no tables, no constraints, no policies).
-- Leg A (audit 1's M-10, the registered completion of the P148
-- product call): gst.return gains the settlement columns — the
-- payment evidence on the FILED statutory record (one-shot; the
-- lifecycle status is never mutated by a payment; the write is the
-- lost-update-safe conditional UPDATE ... WHERE paid_at IS NULL
-- under select_for_update).
-- Leg B (audit 1's M-06b / audit report _3's F-12): core.app_user
-- gains mfa_step_up_sid — the step-up window binds to the session
-- lineage (the sid claim minted once per login, preserved by the
-- refresh rotation): another session's step-up no longer opens the
-- window; the device-row stamp retires from the gate; a sid-less
-- token always refuses (fail-closed — the re-login is the remedy).
-- The idempotent ladder rung for existing hosts:
ALTER TABLE gst.return
    ADD COLUMN IF NOT EXISTS paid_at            TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS payment_amount     NUMERIC(19,4),
    ADD COLUMN IF NOT EXISTS payment_reference  VARCHAR(100);
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS mfa_step_up_sid    VARCHAR(32);
COMMENT ON COLUMN gst.return.paid_at
    IS 'P149/Leg A: the settlement stamp — NULL = unpaid; one-shot (the second payment is the typed refusal; the amendment path is the remedy)';
COMMENT ON COLUMN gst.return.payment_amount
    IS 'P149/Leg A: the recorded payment amount (positive; the operator determination against Box 18)';
COMMENT ON COLUMN gst.return.payment_reference
    IS 'P149/Leg A: the payment evidence reference (GIRO/advice number, <= 100 chars)';
COMMENT ON COLUMN core.app_user.mfa_step_up_sid
    IS 'P149/Leg B: the sid (session-lineage id) whose step-up opened the window — the stamp and the sid must BOTH match the caller; the device-row stamp retired from the gate';


-- v1.2.39 — the P150 privileged-seam MFA enforcement rung (COLUMN-
-- ONLY: the domain census UNCHANGED at 39 objects / 129 policies /
-- 34 covered tables). Audit 2's H-01 — "the single largest residual
-- authentication risk": the factor-less privileged role-holder (the
-- org-creation bootstrap Owner carries every CONTROL flag; the
-- pre-P139 memberships) passes every sensitive seam silently.
-- core.app_user.mfa_enrolment_deadline — the 14-day grandfather:
-- the gate's factor-less path checks the privileged class
-- (UserOrganisation ⋈ Role.is_privileged); past the deadline (or
-- without one) the typed mfa_enrolment_required 403 carries the
-- enrolment remedy; within it the seam passes (the countdown); the
-- unprivileged creation tier stays silent (the zero-regression
-- contract). The step-up-with-factor path is UNCHANGED (the P149
-- sid-bound window).
-- The idempotent ladder rung for existing hosts: the column + the
-- grandfather seed (every factor-less privileged member gets the
-- 14-day window from the upgrade moment).
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS mfa_enrolment_deadline TIMESTAMPTZ;
UPDATE core.app_user
SET    mfa_enrolment_deadline = NOW() + interval '14 days'
WHERE  mfa_enrolment_deadline IS NULL
  AND  NOT EXISTS (SELECT 1 FROM core.totp_device td
                   WHERE td.user_id = core.app_user.id
                     AND td.revoked_at IS NULL
                     AND td.confirmed_at IS NOT NULL)
  AND  NOT EXISTS (SELECT 1 FROM core.webauthn_credential wc
                   WHERE wc.user_id = core.app_user.id
                     AND wc.revoked_at IS NULL)
  AND  EXISTS (SELECT 1 FROM core.user_organisation uo
               JOIN core.role r ON r.id = uo.role_id
               WHERE uo.user_id = core.app_user.id
                 AND (r.can_manage_org OR r.can_manage_users
                      OR r.can_approve_invoices OR r.can_void_invoices
                      OR r.can_file_gst OR r.can_manage_banking
                      OR r.can_export_data));
COMMENT ON COLUMN core.app_user.mfa_enrolment_deadline
    IS 'P150/H-01: the privileged-class MFA enrolment deadline (the 14-day grandfather stamp — written at the bootstrap grant and by the v1.2.39 seed; consulted ONLY by the factor-less privileged path of the step-up gate)';


-- v1.2.40 — the P151 structured filing declaration rung (COLUMN-ONLY:
-- the domain census UNCHANGED at 39 objects / 129 policies / 34
-- covered tables). Audit 2's H-02 (the short-term fix) + M-02: the
-- FILED record's evidence — the boxes as filed, the computed
-- snapshot with its SHA-256, the structured overrides/amendments
-- arrays, the myTax confirmation — moves from the free-text `notes`
-- string to gst."return".filing_declaration (JSONB). The notes
-- line is retained for display; the declaration is the query/hash
-- surface (disputes resolve to receipts, not screenshots). NULL =
-- a pre-rung filing (honestly: no declaration exists; the amendment
-- fallback keeps the notes-only trail for those rows).
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS filing_declaration JSONB;
-- FUNCTION-BODY rider (the census UNCHANGED — the same 129 policies,
-- no new object): prevent_filed_return_mutation's amendment clause
-- gains filing_declaration to its sanctioned column set — the
-- structured amendments array rides the amendment transition's own
-- write (see the function body above for the P151 note).
COMMENT ON COLUMN gst."return".filing_declaration
    IS 'P151/H-02+M-02: the structured filing declaration — boxes as filed, computed_snapshot + snapshot_sha256, overrides[] ({box, computed, filed, reason, filer, at}), amendments[] ({reason, filer, at, previous_status}), filing_reference, filer, filed_at';


-- v1.2.41 — the P152 DNC-check evidence rung (COLUMN-ONLY: the
-- domain census UNCHANGED at 39 objects / 129 policies / 34
-- covered tables). Audit 2's H-03: the DNC Registry check was an
-- operator manual duty, not an enforced control —
-- invoicing."contact".dnc_attestation (JSONB) makes the check a system
-- record: {checked_at, source, ticket, checked_by}; the REGISTRY
-- channels (SMS, PHONE — the DNC Registry covers Singapore
-- telephone numbers; EMAIL is not registry-checkable and keeps the
-- consent + unsubscribe regime) must carry it FRESHLY (30 days)
-- before the marketing clearance clears. The write path is the
-- can_manage_org-gated POST /invoicing/contacts/{id}/dnc-check/
-- with a P96 audit row. NULL = no check recorded (the honest
-- pre-rung state). The gates:
-- tests/security/test_dnc_attestation_p152.py.
ALTER TABLE invoicing."contact"
    ADD COLUMN IF NOT EXISTS dnc_attestation JSONB;
COMMENT ON COLUMN invoicing."contact".dnc_attestation
    IS 'P152/H-03: the DNC-registry check evidence — {checked_at, source, ticket, checked_by}; required freshly (30d) by the marketing clearance for the registry channels (SMS/PHONE)';
-- CONSTRAINT rider (the census UNCHANGED — the same 129 policies): the
-- audit vocabulary gains the DNC_CHECK_RECORDED word (the P131
-- PERIOD_LOCK_OVERRIDE precedent — the drop+re-add form).
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P194 (v1.2.54, report 1's M-3): the device-lock evidence word
        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P211 (v1.2.65): the recovery-code consume word
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary —
        -- the approval toggle own typed evidence words.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));

-- CONSTRAINT rider (the census UNCHANGED — the same 137 policies): the
-- P194 v1.2.54 word — the audit vocabulary gains MFA_DEVICE_LOCKED (the
-- P131 PERIOD_LOCK_OVERRIDE precedent — the drop+re-add form; the inline
-- CREATE TABLE CHECK above carries the same word for fresh installs).
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P211 (v1.2.65): the recovery-code consume word (the single-
        -- source doctrine).
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        -- P194 (v1.2.54, report 1's M-3): the device-lock evidence word
        -- (the escalating ladder's every-lock emission)
        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));

-- v1.2.43 — the P158 attributable-RC catalogue rung (DATA-ONLY:
-- the census UNCHANGED at 39 objects / 129 policies / 34 covered
-- tables; no column, no table — the L-07 remedy the audit names,
-- "add an attributable-RC code"). Audit 1's L-07: all RC input tax
-- was forced through the residual pool (the P120 fail-closed
-- default, is_claimable=FALSE + is_residual_input_tax=TRUE — the
-- audit's own "Verified (conservative)" direction, which STANDS for
-- the mixed-use RS row); the IRAS e-Tax Guide "GST: Reverse Charge
-- Tax on Imported Services" §4.1 allows DIRECT ATTRIBUTION to the
-- making of taxable supplies — the input tax claims IN FULL. The
-- RS-AT system row: is_claimable TRUE, is_residual_input_tax FALSE,
-- is_reverse_charge TRUE, Boxes 5/7 mapped — filers opt in by use
-- (the TX-RE precedent). The 8%/7% band rows ride the P131 ladder
-- block above (the anti-join idempotence: the UNIQUE(org_id, code,
-- effective_from) constraint does NOT catch duplicate system rows
-- because NULL org_id rows are distinct in PostgreSQL, so the
-- WHERE NOT EXISTS anti-join IS the guard). The FUNCTION-BODY rider
-- of the same rung (the L-08 twin flip) lands at the §10 function —
-- CREATE OR REPLACE with an UNCHANGED signature (no overload trap).
-- The gates: tests/gst/test_rc_attribution_p158.py +
-- tests/gst/test_purchase_debit_note_p158.py.
INSERT INTO gst.tax_code (
    code, name, description, rate,
    is_gst_charged, is_input, is_output, is_claimable, is_reverse_charge,
    is_residual_input_tax,
    effective_from, effective_to,
    f5_supply_box, f5_purchase_box, f5_tax_box,
    display_order
)
SELECT v.code, v.name, v.description, v.rate,
       v.is_gst_charged, v.is_input, v.is_output, v.is_claimable,
       v.is_reverse_charge, v.is_residual,
       v.effective_from, v.effective_to,
       v.s_box, v.p_box, v.t_box,
       v.display_order
  FROM (VALUES
    ('RS-AT', 'Reverse Charge — Attributable',
     'RC on imported services directly attributable to taxable '
     'supplies — claims in full (IRAS §4.1); mixed-use stays on RS.',
     0.0900,
     TRUE, TRUE, FALSE, TRUE, TRUE,
     FALSE,
     DATE '2024-01-01', NULL::DATE, NULL::INT, 5, 7, 96)
  ) AS v(code, name, description, rate,
         is_gst_charged, is_input, is_output, is_claimable,
         is_reverse_charge, is_residual,
         effective_from, effective_to,
         s_box, p_box, t_box, display_order)
 WHERE NOT EXISTS (
     SELECT 1 FROM gst.tax_code t
      WHERE t.code = v.code
        AND t.org_id IS NULL
        AND t.effective_from = v.effective_from
 );

-- v1.2.42 — the P156 partial-exemption completion rung (COLUMN-ONLY:
-- the domain census UNCHANGED at 39 objects / 129 policies / 34
-- covered tables). Audit 1's M-09 — the standard method completes
-- against the IRAS e-Tax Guide "GST: Partial Exemption and Input Tax
-- Recovery" (9th ed., published 30 Jan 2026):
-- (a) gst.tax_code.is_reg33_exempt — the P123 ES33/ESN33 catalogue
--     split the compute finally consumes (paras 4.1-4.2 + 7.1(d)(i):
--     reg-33 exempt supplies ride the apportionment NUMERATOR when
--     the Regulation 35 Test passes);
-- (b) gst."return".reg35_test_satisfied — the para 6.2 flag (the
--     NON-reg-33 exempt value does not exceed 5% of the period's
--     taxable + exempt total, the fn-4 N1-excluded basis);
-- (c) gst."return".exempt_incidental_supplies — the operator's reg
--     29(3) self-assessed incidental-exempt declaration (para 9.1's
--     conditions, para 9.3: SELF-ASSESSED), deducted from the
--     DENOMINATOR (the formula's N2/N3), written through the
--     CanFileGST-gated POST /gst/returns/{id}/incidental-exempt/ with
--     the reason >= 10 chars (the P152 DNC-record template); the DB
--     trigger trg_audit_gst_return lands the evidence row;
-- (d) gst."return".exempt_reg33_supplies — the stored reg-33 workings
--     (the disclosure basis + the LPA proposal's annual aggregation
--     input — GET /gst/returns/{id}/lpa-proposal/ computes the para
--     8.9/8.10 longer-period adjustment on the stored rows, a PURE
--     READ on the P153 F7-proposal template).
-- The idempotent seed UPDATE marks the system + org ES33 rows (the
-- P120 RS precedent); ES and ESN33 stay FALSE. The gates:
-- tests/gst/test_partial_exemption_completion_p156.py +
-- tests/gst/test_lpa_proposal_p156.py.
-- FUNCTION-ONLY rider: the twin's new p_incidental_exempt parameter
-- changes the signature, and CREATE OR REPLACE with a different
-- signature creates an OVERLOAD (the pre-P156 3-arg body would keep
-- winning old-arity calls) — the rung drops the stale overload
-- (a fresh load never creates it; the DROP is the existing host's
-- ladder step, the P110 forward-reference guard's sibling).
DROP FUNCTION IF EXISTS gst.compute_f5_return(UUID, DATE, DATE);
ALTER TABLE gst.tax_code
    ADD COLUMN IF NOT EXISTS is_reg33_exempt BOOLEAN NOT NULL DEFAULT FALSE;
UPDATE gst.tax_code SET is_reg33_exempt = TRUE WHERE code = 'ES33';
COMMENT ON COLUMN gst.tax_code.is_reg33_exempt
    IS 'P156/M-09: TRUE for the regulation-33 exempt codes (ES33) — supplies whose input tax is treated as incurred in the making of taxable supplies (IRAS Partial Exemption guide paras 4.1-4.2); they ride the apportionment numerator when the Regulation 35 Test passes. FALSE for ES/ESN33 (the P123 catalogue split).';
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS exempt_reg33_supplies NUMERIC(19,4) NOT NULL DEFAULT 0;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS exempt_incidental_supplies NUMERIC(19,4) NOT NULL DEFAULT 0;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS reg35_test_satisfied BOOLEAN NOT NULL DEFAULT FALSE;
COMMENT ON COLUMN gst."return".exempt_reg33_supplies
    IS 'P156/M-09: the period''s regulation-33 exempt supplies (the ES33 portion of Box 3) — the stored workings basis (Box 3 keeps every exempt supply) and the longer-period adjustment''s annual aggregation input.';
COMMENT ON COLUMN gst."return".exempt_incidental_supplies
    IS 'P156/M-09: the operator''s reg 29(3) self-assessed incidental-exempt declaration — deducted from the apportionment DENOMINATOR (the formula''s N2/N3), never the numerator; written via POST /gst/returns/{id}/incidental-exempt/ (CanFileGST, reason >= 10 chars, <= Box 3).';
COMMENT ON COLUMN gst."return".reg35_test_satisfied
    IS 'P156/M-09: the Regulation 35 Test flag (IRAS guide para 6.2) — the non-reg-33 exempt value does not exceed 5% of the period''s taxable + exempt total (the fn-4 N1-excluded basis). TRUE admits the reg-33 value to the apportionment numerator (para 7.1(d)(i)).';

-- ─────────────────────────────────────────────────────────────────────────────
-- P174a. The beat-sweep RLS discovery functions (audit re-validation's live
-- find: six of the eight seeded beat tasks were RLS-blind under the
-- documented ledgersg_app serving role)
--
-- Every beat sweep's DISCOVERY query ran outside any tenant_context, and
-- every tenant-table SELECT policy is USING (org_id = core.current_org_id())
-- with the GUC NULL on a celery worker — the P17/BE-H3 doctrine's own text:
-- "a worker querying tenant rows sees NOTHING". Under the contained stack
-- (DB_USER=ledgersg_app — the RLS-proving environment) the statutory s26D
-- breach-clock alert, the IRAS-ack SLA alert, the OVERDUE marking, the
-- Peppol status-poll backstop and the turnover snapshots all silently
-- never ran; the pytest suite's own superuser connection was the blind
-- spot. The fix (the §19 purge_expired_pdpa_tokens precedent, verbatim):
-- the DISCOVERY becomes a SECURITY DEFINER function — owned by the schema
-- owner, RLS-exempt by ownership, search_path pinned (M-6a), EXECUTE
-- granted to the runtime role. Only ids cross the boundary (never tenant
-- content) — and the app role is already the RLS trust anchor (it sets its
-- own GUCs per request), so the listers add no privilege the role lacks.
-- Every task BODY keeps its per-org tenant_context loop: the discovery is
-- the only RLS-blind step. A v1.2.44 host re-runs the three CREATE OR
-- REPLACE blocks (idempotent — the §13 ladder).
-- ─────────────────────────────────────────────────────────────────────────────

CREATE OR REPLACE FUNCTION core.list_organisation_ids(
    -- P177 (the F-4 footgun rung): the default is the all-orgs statutory
    -- semantics — the SAFE failure direction. A forgotten argument
    -- over-includes (an extra reminder to a deactivated org), never
    -- under-includes (a statutory alert silently not firing — the exact
    -- death the P174 cycle found). Active-only is the explicit opt-in
    -- (the turnover monitor passes TRUE, TRUE).
    p_active_only BOOLEAN DEFAULT FALSE,
    p_unregistered_only BOOLEAN DEFAULT FALSE
)
RETURNS SETOF UUID
LANGUAGE SQL
SECURITY DEFINER
STABLE
SET search_path = pg_catalog, core, public   -- the log_change discipline (M-6a)
AS $$
    SELECT o.id
    FROM core.organisation o
    WHERE (NOT p_active_only OR o.is_active)
      AND (NOT p_unregistered_only OR NOT o.gst_registered);
$$;

COMMENT ON FUNCTION core.list_organisation_ids IS
    'P174: the beat-sweep org lister — SECURITY DEFINER (the purge precedent) because the org-iterating sweeps run on workers with NULL GUCs, where the RLS SELECT policy admits zero org rows. Only ids cross the boundary; the task bodies open their own tenant_context per org. p_unregistered_only is the turnover monitor''s own filter (the caller cannot apply it — it cannot see orgs). P175: the peppol sweeps pass FALSE (the pre-P174 all-orgs semantics restored — the active-only default was an accidental narrowing; a deactivation is an operational state, not a data freeze); only the turnover sweep uses the active-only filter. P177 (the F-4 footgun rung, schema v1.2.46 FUNCTION-ONLY): p_active_only defaults FALSE — the all-orgs statutory semantics is the default, the safe failure direction (a forgotten argument over-includes a deactivated org''s sweep, never the silently-dead statutory alert the P174 cycle found); active-only is the explicit opt-in. The P174→P176 cycle is itself the proof the TRUE default was a trap: three consecutive sprints had to remember to route around it.';

GRANT EXECUTE ON FUNCTION core.list_organisation_ids(BOOLEAN, BOOLEAN) TO ledgersg_app;

CREATE OR REPLACE FUNCTION gst.list_inflight_transmission_pairs()
RETURNS TABLE(peppol_message_id UUID, org_id UUID)
LANGUAGE SQL
SECURITY DEFINER
STABLE
SET search_path = pg_catalog, gst, public   -- the log_change discipline (M-6a)
AS $$
    SELECT t.peppol_message_id, t.org_id
    FROM gst.peppol_transmission_log t
    WHERE t.status = 'TRANSMITTING'
      AND t.peppol_message_id IS NOT NULL
    ORDER BY t.transmitted_at;
$$;

COMMENT ON FUNCTION gst.list_inflight_transmission_pairs IS
    'P174: the status-poll sweep''s discovery — the TRANSMITTING pairs with a known AP message id, returned past the RLS policy that blinds a NULL-GUC worker. The 200-pair dispatch cap stays in the task (the caller''s own bound).';

GRANT EXECUTE ON FUNCTION gst.list_inflight_transmission_pairs() TO ledgersg_app;

CREATE OR REPLACE FUNCTION core.list_overdue_breach_org_ids()
RETURNS SETOF UUID
LANGUAGE SQL
SECURITY DEFINER
STABLE
SET search_path = pg_catalog, core, public   -- the log_change discipline (M-6a)
AS $$
    SELECT DISTINCT b.org_id
    FROM core.pdpa_breach_log b
    WHERE b.assessment_outcome IN ('NOTIFIABLE_PDPC', 'NOTIFIABLE_PDPC_INDIVIDUALS')
      AND b.pdpc_notified_at IS NULL
      AND b.pdpc_due_at < NOW();
$$;

COMMENT ON FUNCTION core.list_overdue_breach_org_ids IS
    'P174: the PDPA s26D breach-clock sweep''s discovery — the orgs holding a notifiable, unnotified breach past its statutory deadline, returned past the RLS policy that blinds a NULL-GUC worker (the statutory alert never fired in the app-role deployment shape).';

GRANT EXECUTE ON FUNCTION core.list_overdue_breach_org_ids() TO ledgersg_app;

-- ─────────────────────────────────────────────────────────────────────────────
-- P178. The Box 13 statutory CHECK rung (v1.2.47, CONSTRAINT-ONLY —
-- the census UNCHANGED at 39/129/34; audit 1's M-08 residual leg).
-- The FILED/AMENDED record is the statutory record of what was
-- transcribed to myTax; IRAS accepts no negative value in Box 13.
-- The P146 service gates (the negative-override entry refusal + the
-- filing-boundary refusal) are the first guard; this CHECK is the
-- belt-and-braces pin — a future service regression, a migrations
-- drift, or a manual psql session cannot persist a negative Box 13
-- onto the statutory record. DRAFT/COMPUTED/REVIEWED rows may
-- legitimately carry a negative COMPUTED box13 (the credit-note-heavy
-- period's honest position) that the filing boundary then refuses —
-- the rung must not break the compute path (the P146 doctrine: the
-- refusal IS the disclosure, at the statutory boundary only).
-- Idempotence: PostgreSQL has no ADD CONSTRAINT IF NOT EXISTS — the
-- duplicate_object handler is the idempotence (the P104 DO-block
-- precedent). Apply as the schema-loading SUPERUSER (the §13 role
-- rule).
-- ─────────────────────────────────────────────────────────────────────────────
DO $$
BEGIN
    ALTER TABLE gst.return
        ADD CONSTRAINT chk_box13_nonnegative CHECK (
            status NOT IN ('FILED', 'AMENDED')
            OR box13_total_revenue >= 0
        );
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;


-- ─────────────────────────────────────────────────────────────────────────────
-- P182. The registration monitor's statutory-basis rung (v1.2.48,
-- ADDITIVE-ONLY — audit 2's H-02, ADR-P182; the census UNCHANGED at
-- 39/129/34: no new tables, no new policies, no new constraints).
-- gst.threshold_snapshot gains the two statutory-evidence columns:
-- statutory_cy_revenue (the completed calendar year's taxable
-- turnover, capital-asset sales excluded — the strict > S$1m IRAS
-- retrospective test, the CRITICAL driver; threshold_pct carries
-- THIS basis's pct) and forecast_amount (the operator-declared
-- evidenced 12-month forecast that drove the WARNING level — NULL
-- when none; the declaration lives in core.organisation_setting
-- under gst_registration_forecast, its trail is the §11a trigger).
-- rolling_12m_revenue keeps its own true name (the informational
-- run-rate — the WATCH notify band's driver, never a statutory
-- basis). The service layer (turnover_monitor_service) ships in the
-- same release — schema + code together.
-- Idempotence: ADD COLUMN IF NOT EXISTS is natively idempotent.
-- ─────────────────────────────────────────────────────────────────────────────
ALTER TABLE gst.threshold_snapshot
    ADD COLUMN IF NOT EXISTS statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS forecast_amount NUMERIC(12,4);


-- ─────────────────────────────────────────────────────────────────────────────
-- P183. The F5 Box-13 P&L-sourcing rung (v1.2.49, ADDITIVE-ONLY —
-- audit 2's H-03 / audit 1's AUD-06, ADR-P183; the census UNCHANGED
-- at 39/129/34: no new tables, no new policies, no new constraints).
-- gst."return" gains the two disclosed reconciliation columns:
-- box13_document_basis (the pre-P183 document-sum — the sales-side
-- supply-box aggregation the characterization suites pin, kept as
-- the disclosed basis) and box13_gl_variance (the GL figure minus
-- the document basis — the disclosed divergence; a non-zero variance
-- WARNs through the P120 legacy_fallback_rows pattern: the service
-- log + the serializer warnings array + the F5 panel note). Box 13's
-- own column (box13_total_revenue) carries the GL figure — the P&L
-- operating revenue per ADR-P183 (journal lines on REVENUE-typed
-- accounts, base_credit − base_debit, entry_date within the F5
-- window). The supply-side boxes (1–8, 14) are UNCHANGED — one
-- return, two statutes. The service layer
-- (calculation_service + the SQL twin compute_f5_return) ships in
-- the same release — schema + code together.
-- Idempotence: ADD COLUMN IF NOT EXISTS is natively idempotent.
-- ─────────────────────────────────────────────────────────────────────────────
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS box13_gl_variance NUMERIC(19,4) NOT NULL DEFAULT 0;


-- P185. The ceremony-serialization rung (v1.2.50, INDEX-ONLY —
-- audit 2 finding M-03; the census UNCHANGED at 39/129/34: no new
-- tables, no new columns, no new policies, ONE partial-unique index).
-- core.webauthn_challenge gains uq_webauthn_challenge_live_kind:
-- ONE unconsumed challenge row per (user, kind). The begin paths
-- take the AppUser row FOR UPDATE inside ONE transaction.atomic()
-- block AND the supersede consumes ALL unconsumed same-kind rows
-- (an expired-but-unconsumed row is already dead — the TTL is its
-- own lifecycle; consuming it keeps the index predicate IMMUTABLE:
-- NOW() cannot ride an index predicate). This index is the DDL
-- backstop for any future begin that skips the lock — the
-- IntegrityError answers as the typed webauthn_challenge_conflict
-- at the seam. The TOTP side needs NO new index: uq_totp_device_live
-- (one live device per user) already backstops the enrollment create
-- (the typed mfa_enrolment_conflict at the seam).
-- Idempotence: CREATE UNIQUE INDEX IF NOT EXISTS is natively
-- idempotent. NOTE: a host whose challenge rows already carry
-- duplicate unconsumed (user, kind) pairs (a pre-P185 race residue)
-- must resolve them first — SELECT user_id, kind, count(*) FROM
-- core.webauthn_challenge WHERE consumed_at IS NULL GROUP BY 1, 2
-- HAVING count(*) > 1; — the supersede UPDATE (consumed_at = NOW()
-- on all but the newest per pair) is the documented recovery; a
-- fresh load carries no such rows by construction.
-- ─────────────────────────────────────────────────────────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_webauthn_challenge_live_kind
    ON core.webauthn_challenge(user_id, kind)
    WHERE consumed_at IS NULL;


-- P186. The filing-reminder delivery outbox (v1.2.51, ADDITIVE-ONLY —
-- audit 2's M-05; the FIRST new table since P139: the census moves
-- 39/129/34 -> 40/133/35 — one table, its four policies, its
-- P133-class trigger). gst.reminder_delivery is the durable delivery
-- evidence the stateless dedup never had: UNIQUE(return_id,
-- milestone_day, recipient_email) — the audit's own dedup triple;
-- claim-first (INSERT ... ON CONFLICT DO NOTHING), send, then stamp
-- sent_at; a 15-minute claim lease (claim_expires_at) recovers a
-- crashed worker's half-sent ceremony (an expired unstamped claim is
-- re-claimable; a stamped row is NEVER re-claimable — the evidence
-- is final). The milestone key is the SET MEMBER (14 / 3 / -1), not
-- the calendar date: a re-run on ANY day dedupes the same milestone.
-- The §17b four-policy RLS block (the P104/P136/P139 hand-created
-- convention — the §12 generator set stays at its historical 19).
-- Idempotence: every statement below is CREATE IF NOT EXISTS /
-- DROP+CREATE — safe to re-run on any post-§17 host.
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS gst.reminder_delivery (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    return_id        UUID NOT NULL REFERENCES gst."return"(id) ON DELETE CASCADE,
    org_id           UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    milestone_day    SMALLINT NOT NULL
        CHECK (milestone_day IN (14, 3, -1)),   -- the REMINDER_MILESTONE_DAYS set
    recipient_email  VARCHAR(254) NOT NULL,      -- the audit's own dedup triple member
    claimed_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    claim_expires_at TIMESTAMPTZ NOT NULL,        -- the 15-minute crashed-worker lease
    sent_at          TIMESTAMPTZ,                 -- NULL until delivered (the evidence stamp)

    UNIQUE (return_id, milestone_day, recipient_email),
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TRIGGER trg_reminder_delivery_updated_at
    BEFORE UPDATE ON gst.reminder_delivery
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE gst.reminder_delivery
    IS 'Filing-reminder delivery outbox (P186, audit 2 finding M-05): the durable delivery evidence for the daily filing-due reminder sweep — UNIQUE(return_id, milestone_day, recipient_email) makes every retry idempotent (a re-run dedupes what was already delivered; a partial failure retries the failed org without re-sending the succeeded one). The claim lease recovers crashed workers; a stamped row is never re-claimed.';

-- §17b-pattern RLS (the P104/P136/P139 hand-created convention): enable +
-- force (idempotent), then the four org-scoped policies.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'gst' AND c.relname = 'reminder_delivery'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE gst.reminder_delivery ENABLE ROW LEVEL SECURITY;
        ALTER TABLE gst.reminder_delivery FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P186: RLS enabled on gst.reminder_delivery';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_reminder_delivery ON gst.reminder_delivery;
DROP POLICY IF EXISTS rls_insert_reminder_delivery ON gst.reminder_delivery;
DROP POLICY IF EXISTS rls_update_reminder_delivery ON gst.reminder_delivery;
DROP POLICY IF EXISTS rls_delete_reminder_delivery ON gst.reminder_delivery;

CREATE POLICY rls_select_reminder_delivery ON gst.reminder_delivery
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_reminder_delivery ON gst.reminder_delivery
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_reminder_delivery ON gst.reminder_delivery
    FOR UPDATE USING (org_id = core.current_org_id());
CREATE POLICY rls_delete_reminder_delivery ON gst.reminder_delivery
    FOR DELETE USING (org_id = core.current_org_id());

-- The P133-class audit trigger (the delivery-evidence artifact class):
-- the shared writer lands the claim/stamp lifecycle on the immutable
-- trail; the recipient email rides the payload (a filing-capable
-- member's work address — the reminder's own subject).
DROP TRIGGER IF EXISTS trg_audit_reminder_delivery ON gst.reminder_delivery;
CREATE TRIGGER trg_audit_reminder_delivery
    AFTER INSERT OR UPDATE OR DELETE ON gst.reminder_delivery
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- The P138 self-contained-rung convention: the explicit app-role grant
-- (the §15 master block covers fresh loads; this line covers the
-- §13-ladder re-run on an existing host).
GRANT SELECT, INSERT, UPDATE, DELETE ON gst.reminder_delivery TO ledgersg_app;


-- ─────────────────────────────────────────────────────────────────────────────
-- P189. The retained-asset schedule rung (v1.2.52, ADDITIVE-ONLY —
-- audit 2's M-08: "F8 retained-asset GST is a disclosure, not a
-- complete filing workflow … No reviewed model captures
-- retained-asset open market value, historical input tax or
-- going-concern exceptions." The census moves 40/133/35 -> 41/137/35
-- — one table, its four policies, its P133-class trigger, ONE new
-- JSONB column on gst."return"). gst.retained_asset is the F8's
-- schedule: one row per retained business asset (the open market
-- value, the input_tax_claimed boolean — the audit's "historical
-- input tax" — and the going_concern_transfer flag), with
-- UNIQUE(return_id, description) as the typed-duplicate backstop
-- and the $10,000 test computed as the SUM over the CLAIMED class
-- only (IRAS: output tax is due on assets "where input tax was
-- claimed"; the service cross-checks the operator's declared total
-- against this sum). gst."return".retained_asset_declaration (JSONB,
-- NULL = a pre-rung F8 — the honest state, the P151 doctrine) is the
-- operator's three explicit declarations: the stated total, the
-- explicit ZERO declaration (retained_assets_none), and the explicit
-- going-concern EXCEPTION declaration — the audit's "explicit
-- zero/exception declarations and filing-declaration evidence".
-- The checklist is a READ surface (never_blocks_filing — the
-- reg-28/P111 disclosure doctrine); the FILED record is immutable.
-- Idempotence: every statement below is CREATE IF NOT EXISTS /
-- DROP+CREATE / ADD COLUMN IF NOT EXISTS — safe to re-run on any
-- post-§13 host.
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS gst.retained_asset (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id                UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    return_id             UUID NOT NULL REFERENCES gst."return"(id) ON DELETE RESTRICT,
    description           VARCHAR(200) NOT NULL,
    open_market_value     NUMERIC(19,4) NOT NULL CHECK (open_market_value >= 0),
    input_tax_claimed     BOOLEAN NOT NULL,
    going_concern_transfer BOOLEAN NOT NULL DEFAULT FALSE,
    acquired_as_going_concern BOOLEAN NOT NULL DEFAULT FALSE,  -- P195 (report 2's H-06): the INCOMING class — assets obtained via a TOGC JOIN the claimed class in the $10,000 test
    source_document_ref   VARCHAR(120) NOT NULL DEFAULT '',
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (return_id, description)
);

DROP TRIGGER IF EXISTS trg_retained_asset_updated_at ON gst.retained_asset;
CREATE TRIGGER trg_retained_asset_updated_at
    BEFORE UPDATE ON gst.retained_asset
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE gst.retained_asset
    IS 'F8 retained-asset schedule (P189, audit 2 finding M-08): one row per retained business asset on the final return — the open market value, whether input tax was claimed (the historical input-tax fact the $10,000 test scopes to), and the going-concern transfer flag. UNIQUE(return_id, description) is the typed-duplicate backstop; the schedule is the operator''s own inventory (the P111 disclosure doctrine: the platform never invents the figure, never computes the output tax — the supply is filed via the existing Box 1/6 override surface).';

COMMENT ON COLUMN gst.retained_asset.input_tax_claimed
    IS 'P189/M-08, re-aimed P195/H-06: TRUE when input tax on the asset was claimed (or deemed claimed — the MES/A3PL representation rides this flag). This class JOINS acquired_as_going_concern in the $10,000 open-market-value test (IRAS "Cancelling GST Registration": the class is the conjunct — claimed, or obtained as part of a going-concern transfer).';

COMMENT ON COLUMN gst.retained_asset.going_concern_transfer
    IS 'P189/M-08: TRUE when the asset left with the whole-business going-concern transfer to a GST-registered person — the exception class; the exception declaration requires every schedule row flagged.';

COMMENT ON COLUMN gst.retained_asset.acquired_as_going_concern
    IS 'P195 (report 2''s H-06): TRUE when the asset was obtained as part of the business assets transferred to the registrant as a going concern from a GST-registered person — the INCOMING class that JOINS input_tax_claimed in the $10,000 open-market-value test (IRAS "Cancelling GST Registration": assets "on which input tax has been claimed; and any assets which were obtained by you as part of the business assets transferred to you as a going concern"). DISTINCT from the outgoing going_concern_transfer exception flag; the MES/A3PL deemed-claimed class rides input_tax_claimed itself.';

-- P195 (v1.2.55, report 2's H-06): the incoming going-concern fact — the
-- idempotent ADD COLUMN for every post-§13 host re-running this file
-- (fresh installs carry the column inline in the CREATE TABLE above).
-- ADD COLUMN ONLY — the census HOLDS at 41/137/35.
ALTER TABLE gst.retained_asset
    ADD COLUMN IF NOT EXISTS acquired_as_going_concern BOOLEAN NOT NULL DEFAULT FALSE;

-- §17b-pattern RLS (the P104/P136/P139/P186 hand-created convention):
-- enable + force (idempotent), then the four org-scoped policies.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'gst' AND c.relname = 'retained_asset'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE gst.retained_asset ENABLE ROW LEVEL SECURITY;
        ALTER TABLE gst.retained_asset FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P189: RLS enabled on gst.retained_asset';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_retained_asset ON gst.retained_asset;
DROP POLICY IF EXISTS rls_insert_retained_asset ON gst.retained_asset;
DROP POLICY IF EXISTS rls_update_retained_asset ON gst.retained_asset;
DROP POLICY IF EXISTS rls_delete_retained_asset ON gst.retained_asset;

CREATE POLICY rls_select_retained_asset ON gst.retained_asset
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_retained_asset ON gst.retained_asset
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_retained_asset ON gst.retained_asset
    FOR UPDATE USING (org_id = core.current_org_id());
CREATE POLICY rls_delete_retained_asset ON gst.retained_asset
    FOR DELETE USING (org_id = core.current_org_id());

-- The P133-class audit trigger (the statutory-declaration artifact
-- class): the shared writer lands the schedule's lifecycle on the
-- immutable trail.
DROP TRIGGER IF EXISTS trg_audit_retained_asset ON gst.retained_asset;
CREATE TRIGGER trg_audit_retained_asset
    AFTER INSERT OR UPDATE OR DELETE ON gst.retained_asset
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- The declarations column on the return itself (the P151
-- filing_declaration shape: NULL = a pre-rung filing, the honest
-- state; written by POST /gst/returns/{id}/declare-final/).
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS retained_asset_declaration JSONB;

COMMENT ON COLUMN gst."return".retained_asset_declaration
    IS 'P189/M-08: the F8''s three explicit retained-asset declarations — {retained_assets_total_omv, retained_assets_none, going_concern_exception, declared_at, declared_by} — the operator''s filing-declaration evidence (the explicit ZERO and EXCEPTION declarations the audit asked for). NULL = a pre-v1.2.52 F8 (no declaration exists). Written only on DRAFT/REVIEWED F8s; the FILED record is immutable.';

-- The P138 self-contained-rung convention: the explicit app-role
-- grant (the §15 master block covers fresh loads; this line covers
-- the §13-ladder re-run on an existing host).
GRANT SELECT, INSERT, UPDATE, DELETE ON gst.retained_asset TO ledgersg_app;


-- ─────────────────────────────────────────────────────────────────────────────
-- P193. The F5 period-overlap rung (v1.2.53, TRIGGER-ONLY — report 1's
-- H-1 / report 2's H-02: "F5 periods can overlap and re-declare the same
-- supplies. A quarterly F5 was accepted over an already-filed January
-- monthly F5 and recomputed the same S$750 of supplies." IRAS assigns
-- ONE accounting-period pattern per registrant). The trigger is the
-- direct-SQL + race backstop behind the service-level pair
-- (create_return_periods' frequency binding + overlap refusal, and the
-- generate_f5/file_return filed-overlap gates — the service serialises
-- on the org row with SELECT ... FOR UPDATE; the trigger takes the
-- same lock so a bypassing writer cannot race past the pre-check).
-- The predicate: F5-vs-F5 ONLY (F7s share the amended F5's window BY
-- DESIGN — the request_f7 flow's own contract; F8s are their own
-- type), closed intervals (start <= other.end AND end >= other.start
-- — boundary adjacency, a 30 Sep end + 1 Oct start, is NOT overlap).
-- Chosen over the EXCLUDE/btree_gist constraint the audit also named
-- (P201 doc-truth rider: the §1 block DOES load btree_gist — the
-- historical "NO extension dependencies" claim was wrong; the honest
-- ground is the rung ladder's: a trigger body is CREATE OR REPLACE
-- on a live table, an EXCLUDE constraint is a full-table rebuild),
-- and the §11f enforce_gst_period_lock trigger is the
-- standing precedent for DB-level statutory backstops.
-- Idempotence: DROP TRIGGER IF EXISTS + CREATE OR REPLACE — safe to
-- re-run on any post-§13 host.
-- ─────────────────────────────────────────────────────────────────────────────

CREATE OR REPLACE FUNCTION gst.enforce_gst_period_overlap()
RETURNS trigger AS $$
BEGIN
    -- the P201 cross-type scope: F5 candidates refuse against F5
    -- siblings (any status — the create-side contract) AND against
    -- FILED/AMENDED F8 siblings (the final return's segment is the
    -- statutory record — an F5 over it double-declares; audits
    -- 2026-12-12_6 LSG-M-02 / _3 N-5). F7s share the amended F5's
    -- window by design; a LIVE F8 re-derives instead (the P196
    -- doctrine) — the predicate never bites those shapes.
    IF NEW.return_type <> 'F5' THEN
        RETURN NEW;
    END IF;

    -- serialise on the org row (the same lock the service takes): a
    -- racing INSERT blocks here until the sibling's transaction
    -- commits, then the EXISTS below sees it and refuses.
    PERFORM 1 FROM core.organisation WHERE id = NEW.org_id FOR UPDATE;

    IF EXISTS (
        SELECT 1
          FROM gst."return" r
         WHERE r.org_id = NEW.org_id
           AND r.id <> NEW.id
           AND (
                (r.return_type = 'F5')
                OR (
                     r.return_type = 'F8'
                     AND r.status IN ('FILED', 'AMENDED')
                )
           )
           AND r.period_start <= NEW.period_end
           AND r.period_end >= NEW.period_start
    ) THEN
        RAISE EXCEPTION
            'GST-P201: the F5 period %..% overlaps an already-filed return window of this organisation — one accounting-period pattern per registrant (IRAS assigns the pattern; the same supplies can never be declared in two filed returns, an F8 segment included). Create via the service with a non-overlapping start_date.',
            NEW.period_start, NEW.period_end
            USING ERRCODE = 'check_violation';
    END IF;

    RETURN NEW;
END $$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_gst_return_period_overlap ON gst."return";
CREATE TRIGGER trg_gst_return_period_overlap
    BEFORE INSERT OR UPDATE OF org_id, period_start, period_end, return_type
    ON gst."return"
    FOR EACH ROW EXECUTE FUNCTION gst.enforce_gst_period_overlap();


-- P194. The TOTP device-lock ladder rung (v1.2.54, ADD-COLUMN-ONLY —
-- report 1's M-3: "TOTP brute-force: the lockout self-clears and there
-- is no cumulative cap"). The standing 5-strike lock reset its own
-- window every 15 minutes — the audit's arithmetic: 3 accepted codes
-- (±1 step) → 480 guesses/day → ≈ 41 % success per year for an
-- unobserved attacker holding the password. NIST SP 800-63B
-- recommends a cumulative cap on consecutive authenticator failures.
-- The service-level ladder keys on this column: each lock increments
-- ``lock_count`` and escalates the window (lock #1 15 min, #2 60 min,
-- #3+ 24 h — the cap rung); a successful code (or the recovery-code
-- escape) resets the whole ladder. The column is the ONLY change —
-- the census HOLDS at 41 tables / 137 policies / 35 triggers.
-- Idempotence: ADD COLUMN IF NOT EXISTS — safe to re-run on any
-- post-§13 host (never a full-file reload on a live DB).
-- ─────────────────────────────────────────────────────────────────────────────

ALTER TABLE core.totp_device
    ADD COLUMN IF NOT EXISTS lock_count INTEGER NOT NULL DEFAULT 0;

COMMENT ON COLUMN core.totp_device.lock_count
    IS 'P194 (report 1''s M-3): the cumulative lock count — the escalating ladder''s key (15 min → 1 h → 24 h cap; the successful-code/recovery reset clears it).';


-- ─────────────────────────────────────────────────────────────────────────────
-- P197. The generic email-outbox rung (v1.2.56, ADD TABLE ONLY — the
-- standing register's own row [the P128-era "generic-email-outbox
-- dispatcher"], executed with the verified-email gates wave). The
-- census moves 41/137/35 -> 42/141/36 — one table, its four
-- policies, its P133-class trigger. core.email_outbox is the durable
-- TRANSPORT evidence every outbound email kind shares: the six
-- ``EmailMessage(...).send()`` sites (the P101 verification email, the
-- password reset, the P89 invitation, the breach alert, the P186
-- filing reminder, the invoice PDF email) had NO delivery record — a
-- failed send was lost silently. gst.reminder_delivery (P186) stays
-- the filing-reminder BUSINESS evidence (the dedup triple); this
-- table is the send lifecycle itself: PENDING → claim (the 15-minute
-- crashed-worker lease) → SENT (the ``sent_at`` stamp — a stamped row
-- is NEVER re-claimed, the P186 doctrine) with the bounded retry
-- (``attempts`` + ``last_error``; the terminal FAILED). org_id NULL is
-- the HONEST pre-org shape (a verification email to a user with no
-- organisation yet — the P132/M-01 name-guarded NULL, never a wrong
-- UUID); the org-scoped kinds (INVITATION, FILING_REMINDER, INVOICE)
-- carry their org. The policy set is the §17b four-policy block with
-- the P101b auth-namespace OR-arm folded in (org_id = current_org_id()
-- OR the NULL-namespace pair). NO new vocabulary word: the trigger's
-- own CREATE/UPDATE/DELETE rows are the delivery evidence (the outbox
-- row IS the record the REMINDER_SENT emission used to compensate for
-- its absence). Idempotence: every statement below is CREATE IF NOT
-- EXISTS / DROP+CREATE — safe to re-run on any post-§13 host.
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS core.email_outbox (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id           UUID REFERENCES core.organisation(id) ON DELETE SET NULL,
    user_id          UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    kind             VARCHAR(30) NOT NULL CHECK (kind IN (
                         'VERIFICATION_EMAIL', 'PASSWORD_RESET',
                         'INVITATION', 'BREACH_ALERT',
                         'FILING_REMINDER', 'INVOICE',
                         'MFA_DEVICE_LOCKED', 'MFA_DISABLED',
                         'RECOVERY_CODE_USED')),
    recipient_email  VARCHAR(254) NOT NULL,
    subject          VARCHAR(255) NOT NULL,
    body             TEXT NOT NULL,
    status           VARCHAR(10) NOT NULL DEFAULT 'PENDING'
                         CHECK (status IN ('PENDING', 'SENT', 'FAILED')),
    claimed_at       TIMESTAMPTZ,
    claim_expires_at TIMESTAMPTZ,
    attempts         SMALLINT NOT NULL DEFAULT 0,
    last_error       TEXT,
    sent_at          TIMESTAMPTZ,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- the dispatcher's claim path: the unstamped rows only
CREATE INDEX IF NOT EXISTS ix_email_outbox_dispatch
    ON core.email_outbox (status, claim_expires_at)
    WHERE sent_at IS NULL;
-- the recipient audit lookups (who was emailed what, when)
CREATE INDEX IF NOT EXISTS ix_email_outbox_recipient
    ON core.email_outbox (recipient_email, created_at);

CREATE TRIGGER trg_email_outbox_updated_at
    BEFORE UPDATE ON core.email_outbox
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE core.email_outbox
    IS 'Generic email outbox (P197, the standing register''s dispatcher row): the durable TRANSPORT evidence for every outbound email — the PENDING → claim/lease → SENT lifecycle (the P186 doctrine generalized), the bounded retry with the terminal FAILED, the kind vocabulary for the six send sites. org_id NULL is the honest pre-org shape (the P132 name-guarded NULL); gst.reminder_delivery stays the filing-reminder BUSINESS evidence.';

-- §17b-pattern RLS (the P104/P136/P139 hand-created convention) with the
-- P101b auth-namespace OR-arm: the org-scoped rows ride the org window,
-- the pre-org rows (verification/reset/breach) ride the NULL namespace
-- (current_org_id() normalizes '' to NULL — the auth routes).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'email_outbox'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.email_outbox ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.email_outbox FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P197: RLS enabled on core.email_outbox';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_email_outbox ON core.email_outbox;
DROP POLICY IF EXISTS rls_insert_email_outbox ON core.email_outbox;
DROP POLICY IF EXISTS rls_update_email_outbox ON core.email_outbox;
DROP POLICY IF EXISTS rls_delete_email_outbox ON core.email_outbox;

CREATE POLICY rls_select_email_outbox ON core.email_outbox
    FOR SELECT USING (
        org_id = core.current_org_id()
        OR (org_id IS NULL AND core.current_org_id() IS NULL)
    );
CREATE POLICY rls_insert_email_outbox ON core.email_outbox
    FOR INSERT WITH CHECK (
        org_id = core.current_org_id()
        OR (org_id IS NULL AND core.current_org_id() IS NULL)
    );
CREATE POLICY rls_update_email_outbox ON core.email_outbox
    FOR UPDATE USING (
        org_id = core.current_org_id()
        OR (org_id IS NULL AND core.current_org_id() IS NULL)
    );
CREATE POLICY rls_delete_email_outbox ON core.email_outbox
    FOR DELETE USING (
        org_id = core.current_org_id()
        OR (org_id IS NULL AND core.current_org_id() IS NULL)
    );

-- The P133-class audit trigger: the queue/claim/stamp lifecycle lands
-- the immutable trail (CREATE on the queue, UPDATE on the claim and
-- the stamp). org_id NULL anchors NULL — the P132/M-01 name-guarded
-- honest shape for org-less rows.
DROP TRIGGER IF EXISTS trg_audit_email_outbox ON core.email_outbox;
CREATE TRIGGER trg_audit_email_outbox
    AFTER INSERT OR UPDATE OR DELETE ON core.email_outbox
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- The P138 self-contained-rung convention: the explicit app-role grant
-- (the §15 master block covers fresh loads; this line covers the
-- §13-ladder re-run on an existing host).
GRANT SELECT, INSERT, UPDATE, DELETE ON core.email_outbox TO ledgersg_app;


-- ─────────────────────────────────────────────────────────────────────────────
-- P198. The passkey-arm probe-ladder rung (v1.2.57, ADD COLUMN ONLY —
-- the M-2 twin, P194's own forward row: "the webauthn_required
-- login-gate oracle (the M-2 twin on the passkey arm — registered
-- here, out of that wave's scope)"). The P194 answer to M-2 charged
-- the TOTP arm's no-code probe with the device-scoped 5-strike
-- ladder; the passkey branch raised the typed webauthn_required with
-- NO charge — a correct password on a passkey-holding (TOTP-less)
-- account was an UNTHROTTLED password-validity confirmation. The
-- honest mirror: core.webauthn_credential gains the three v1.2.54
-- totp_device ladder columns verbatim — the F() charge + the
-- conditional-UPDATE lock (the P146/F-01a concurrency doctrine), the
-- escalating window keyed on the cumulative lock_count (15 min →
-- 1 h → 24 h cap), the success reset clearing the whole live set's
-- ladder. The charge targets the user's WHOLE live credential set
-- (the SET is the account's passkey factor — one probe budget
-- regardless of the device count); the all-locked probe answers the
-- typed webauthn_locked; the finish gates the PRESENTED locked
-- credential (an unlocked sibling still finishes — the multi-device
-- recovery path the single-device TOTP arm never had). The account
-- lockout counter stays untouched (the password was right — the
-- standing doctrine). The DoS lever is the accepted I-2 class
-- (anyone WITH the password can lock the victim's second factor —
-- the TOTP arm's own accepted trade-off since P136). NO new policy,
-- NO trigger change, NO index — ADD COLUMN moves neither the object
-- nor the policy count: the census HOLDS at 42/141 (the v1.2.54
-- "the census holds" precedent).
-- ─────────────────────────────────────────────────────────────────────────────

ALTER TABLE core.webauthn_credential
    ADD COLUMN IF NOT EXISTS failed_attempts INTEGER NOT NULL DEFAULT 0;
ALTER TABLE core.webauthn_credential
    ADD COLUMN IF NOT EXISTS locked_until TIMESTAMPTZ;
ALTER TABLE core.webauthn_credential
    ADD COLUMN IF NOT EXISTS lock_count INTEGER NOT NULL DEFAULT 0;

COMMENT ON COLUMN core.webauthn_credential.failed_attempts
    IS 'P198 (the M-2 twin): the no-ceremony probe counter — the P194 totp_device mirror (the F() charge on every webauthn_required probe, the set-wide accounting).';
COMMENT ON COLUMN core.webauthn_credential.locked_until
    IS 'P198 (the M-2 twin): the ladder window boundary — the escalating lock (15 min → 1 h → 24 h cap) keyed on lock_count; the finish gates the presented locked credential.';
COMMENT ON COLUMN core.webauthn_credential.lock_count
    IS 'P198 (the M-2 twin): the cumulative lock count — the escalating ladder''s key (a successful assertion resets the user''s whole live set, lock_count included).';


-- ─────────────────────────────────────────────────────────────────────────────
-- P201. The F5↔FILED-F8 cross-type overlap rung (v1.2.58, TRIGGER-
-- BODY-ONLY — audits 2026-12-12_6 LSG-M-02 / _3 N-5 / _4 N-3's family:
-- the project's own P196 control filed an F5 over a FILED F8
-- cleanly — the Feb–Apr segment was already declared in the statutory
-- F8 and the F5 double-declared the same supplies). The sibling
-- predicate of ``gst.enforce_gst_period_overlap`` extends ACROSS
-- TYPES: an F5 candidate (INSERT or window UPDATE) now refuses
-- against F5 siblings of any status AND against FILED/AMENDED **F8**
-- siblings (the final return's segment is the statutory record; it
-- never mutates). F7s stay exempt (the P153 amendment contract) and a
-- LIVE (DRAFT/COMPUTED/REVIEWED) F8 still re-derives (the P196
-- doctrine) — the service-side pair
-- (``_refuse_overlapping_filed_p193`` + the create-side predicate)
-- carries the same cross-type arm, so the trigger stays the
-- direct-SQL/race backstop it has been since v1.2.53.
-- The doc-truth rider: the v1.2.53 comment's "NO extension
-- dependencies" claim is corrected above (the §1 block loads
-- btree_gist; the trigger was chosen for rung ergonomics — CREATE OR
-- REPLACE on a live table vs an EXCLUDE rebuild — not extension
-- availability).
-- TRIGGER-BODY-ONLY: the census HOLDS at 42/141 (a function body
-- moves neither the object nor the policy count).
-- Idempotence: CREATE OR REPLACE — safe to re-run on any post-§13
-- host (never a full-file reload on a live DB).
-- The gates: tests/gst/test_f5_f8_overlap_guard_p201.py.
-- ─────────────────────────────────────────────────────────────────────────────

CREATE OR REPLACE FUNCTION gst.enforce_gst_period_overlap()
RETURNS trigger AS $$
BEGIN
    -- the P201 cross-type scope: F5 candidates refuse against F5
    -- siblings (any status — the create-side contract) AND against
    -- FILED/AMENDED F8 siblings (the final return's segment is the
    -- statutory record — an F5 over it double-declares). F7s share
    -- the amended F5's window by design; a LIVE F8 re-derives instead
    -- (the P196 doctrine) — the predicate never bites those shapes.
    IF NEW.return_type <> 'F5' THEN
        RETURN NEW;
    END IF;

    -- serialise on the org row (the same lock the service takes): a
    -- racing INSERT blocks here until the sibling's transaction
    -- commits, then the EXISTS below sees it and refuses.
    PERFORM 1 FROM core.organisation WHERE id = NEW.org_id FOR UPDATE;

    IF EXISTS (
        SELECT 1
          FROM gst."return" r
         WHERE r.org_id = NEW.org_id
           AND r.id <> NEW.id
           AND (
                (r.return_type = 'F5')
                OR (
                     r.return_type = 'F8'
                     AND r.status IN ('FILED', 'AMENDED')
                )
           )
           AND r.period_start <= NEW.period_end
           AND r.period_end >= NEW.period_start
    ) THEN
        RAISE EXCEPTION
            'GST-P201: the F5 period %..% overlaps an already-filed return window of this organisation — one accounting-period pattern per registrant (IRAS assigns the pattern; the same supplies can never be declared in two filed returns, an F8 segment included). Create via the service with a non-overlapping start_date.',
            NEW.period_start, NEW.period_end
            USING ERRCODE = 'check_violation';
    END IF;

    RETURN NEW;
END $$ LANGUAGE plpgsql;


-- ─────────────────────────────────────────────────────────────────────────────
-- P202. The scope-stamped step-up-window rung (v1.2.59, ADD COLUMN ONLY —
-- report 7's R5-I2, the P201 forward register's first actionable row).
-- The step-up window key gains its third member: the scope the
-- ceremony was opened FOR. Pre-v1.2.59 the window was USER+SESSION-
-- level — ``require_step_up(user_id, scope, sid)`` read
-- ``(mfa_step_up_at, mfa_step_up_sid)`` only, so ONE fresh code
-- opened EVERY gated seam (filing, role grants, MFA deactivation,
-- GST settings…) for 300 s — the GitHub-sudo model the report called
-- acceptable while asking for the high-value seam to demand a window
-- stamped for its scope. The fix: both factor arms (the TOTP confirm
-- and the webauthn step-up finish) accept the optional registry-
-- validated scope and stamp it beside the lineage pair; the gate's
-- coverage rule — a window covers its OWN scope plus every NON-
-- stamped scope, and the two crown jewels (filing / role_grants)
-- demand a window stamped for themselves. A NULL stamp (a pre-change
-- row, an unstamped ceremony) keeps the shared model for ordinary
-- scopes and simply re-steps-up for the stamped pair — fail-closed,
-- additive, non-breaking; the 300 s TTL bounds the deploy-time
-- disruption to nil. NO new policy, NO trigger change, NO index —
-- ADD COLUMN moves neither the object nor the policy count: the
-- census HOLDS at 42/141 (the v1.2.54/v1.2.57 precedents). The gates:
-- tests/security/test_step_up_scope_stamp_p202.py.
-- ─────────────────────────────────────────────────────────────────────────────

ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS mfa_step_up_scope VARCHAR(32);
COMMENT ON COLUMN core.app_user.mfa_step_up_scope
    IS 'P202 (v1.2.59): the step-up scope the ceremony was opened for — filing/role_grants demand a window stamped for themselves; NULL = the shared window (ordinary scopes only)';


-- P203. The RC/OVR regime rung (v1.2.60, ADD COLUMN ONLY ×2 — the
-- ADR-P202 execution contract's schema step,
-- docs/ADR-P202-RC-OVR-regime.md §2). The organisation gains the
-- registration-regime vocabulary ('NONE'/'DOMESTIC'/'RC'/'OVR' —
-- at most ONE regime class per organisation in this first cut, the
-- ADR's own YAGNI rider) and the document gains the supply-class
-- vocabulary ('STANDARD'/'IMPORTED_SERVICE'/'IMPORTED_LVG'/
-- 'REMOTE_SERVICE'/'LVG' — ONE column carrying BOTH assessable
-- sides: the imported classes mark the purchase-side RC assessable,
-- the remote/LVG classes the sales-side OVR B2C slice). The two
-- CHECKs are the DDL's own refusal (the P182 CHECK precedent); the
-- statutory thresholds are cited-then-coded (IRAS e-Tax Guide *GST:
-- Reverse Charge* 10th ed. §10.1.1 — imported services + LVG > S$1M
-- in a 12-month period; the OVR remote-services guide §2.1 — global
-- turnover > S$1M AND B2C remote services/LVG > S$100K) and the F5
-- box mapping is VERIFIED against the 10th ed. §11.1.1 (value →
-- Box 1/5/14, output tax → Box 6, input claim → Box 7) — the F5
-- compute already renders is_reverse_charge rows in exactly that
-- shape (P95/A02), so this rung moves NO box arithmetic. NO new
-- table, NO policy, NO trigger, NO index — ADD COLUMN + CHECK move
-- neither the object nor the policy count: the census HOLDS at
-- 42/141 (the v1.2.54/v1.2.57/v1.2.59 precedents). The gates:
-- tests/core/test_regime_vocabularies_p203.py +
-- tests/gst/test_rc_ovr_regime_p203.py.
-- ─────────────────────────────────────────────────────────────────────────────

ALTER TABLE core.organisation
    ADD COLUMN IF NOT EXISTS gst_registration_regime VARCHAR(16)
        NOT NULL DEFAULT 'NONE';
-- Idempotence: no ADD CONSTRAINT IF NOT EXISTS — the duplicate_object
-- handler is the idempotence (the P104 DO-block precedent).
DO $$
BEGIN
    ALTER TABLE core.organisation
        ADD CONSTRAINT organisation_gst_registration_regime_check
            CHECK (gst_registration_regime
                   IN ('NONE', 'DOMESTIC', 'RC', 'OVR'));
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;
COMMENT ON COLUMN core.organisation.gst_registration_regime
    IS 'P203 (v1.2.60): the org registration-regime class — NONE (default, the domestic question) / DOMESTIC / RC (the imported-services reverse-charge regime) / OVR (the overseas vendor B2C regime); one class per org (ADR-P202)';

ALTER TABLE invoicing.document
    ADD COLUMN IF NOT EXISTS supply_class VARCHAR(16)
        NOT NULL DEFAULT 'STANDARD';
DO $$
BEGIN
    ALTER TABLE invoicing.document
        ADD CONSTRAINT invoice_document_supply_class_check
            CHECK (supply_class
                   IN ('STANDARD', 'IMPORTED_SERVICE', 'IMPORTED_LVG',
                       'REMOTE_SERVICE', 'LVG'));
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;
COMMENT ON COLUMN invoicing.document.supply_class
    IS 'P203 (v1.2.60): the supply class — the imported words mark the purchase-side RC assessable (counterparty not SG-GST-registered), the remote/LVG words the sales-side OVR B2C slice; STANDARD = the ordinary supply';


-- P204. The regime-evidence rung (v1.2.61, ADD COLUMN ONLY ×5 — the
-- P203 forward register's snapshot row, the P182 evidence-table
-- pattern extended to the P203 class monitors,
-- docs/REMEDIATION_PLAN_2026-12-13_P204.md §1 Leg A). The monthly
-- snapshot gains the class evidence alongside the domestic reads:
-- registration_regime (the org's word at snapshot),
-- rc_imported_services_value (the RC monitor's completed-CY
-- imported read), ovr_b2c_remote_value (the OVR monitor's
-- trailing-12-month B2C slice), ovr_global_turnover_declared (the
-- operator's declaration — NULL when none, the P182
-- refusal-to-invent doctrine), regime_alert_level (the class
-- monitor's ladder word — 'NONE' when no class monitor runs). The
-- EXISTING columns keep their domestic meaning for EVERY org (the
-- domestic registration question stays live for RC/OVR orgs too);
-- the CHECKs are the DDL's own refusal (the P182/P203 precedents).
-- NO new table, NO policy, NO trigger, NO index — ADD COLUMN + CHECK
-- move neither the object nor the policy count: the census HOLDS at
-- 42/141 (the v1.2.54/v1.2.57/v1.2.59/v1.2.60 precedents). The
-- gates: tests/gst/test_regime_snapshots_p204.py.
-- ─────────────────────────────────────────────────────────────────────────────

ALTER TABLE gst.threshold_snapshot
    ADD COLUMN IF NOT EXISTS registration_regime VARCHAR(16)
        NOT NULL DEFAULT 'NONE';
-- Idempotence: no ADD CONSTRAINT IF NOT EXISTS — the duplicate_object
-- handler is the idempotence (the P104 DO-block precedent).
DO $$
BEGIN
    ALTER TABLE gst.threshold_snapshot
        ADD CONSTRAINT threshold_snapshot_registration_regime_check
            CHECK (registration_regime
                   IN ('NONE', 'DOMESTIC', 'RC', 'OVR'));
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;
COMMENT ON COLUMN gst.threshold_snapshot.registration_regime
    IS 'P204 (v1.2.61): the org registration-regime class at snapshot — the evidence row context (NONE/DOMESTIC/RC/OVR, the P203 org vocabulary)';

ALTER TABLE gst.threshold_snapshot
    ADD COLUMN IF NOT EXISTS rc_imported_services_value NUMERIC(12,4)
        NOT NULL DEFAULT 0;
COMMENT ON COLUMN gst.threshold_snapshot.rc_imported_services_value
    IS 'P204 (v1.2.61): the RC monitor completed-CY imported-services + LVG read (the §10.1.1(a) retrospective basis, strict > S$1M) — 0 when the org is not RC';

ALTER TABLE gst.threshold_snapshot
    ADD COLUMN IF NOT EXISTS ovr_b2c_remote_value NUMERIC(12,4)
        NOT NULL DEFAULT 0;
COMMENT ON COLUMN gst.threshold_snapshot.ovr_b2c_remote_value
    IS 'P204 (v1.2.61): the OVR monitor trailing-12-month B2C remote-services/LVG slice (the §3.2 non-GST-registered SG-customer test, > S$100K) — 0 when the org is not OVR';

ALTER TABLE gst.threshold_snapshot
    ADD COLUMN IF NOT EXISTS ovr_global_turnover_declared NUMERIC(12,4);
COMMENT ON COLUMN gst.threshold_snapshot.ovr_global_turnover_declared
    IS 'P204 (v1.2.61): the operator-declared global turnover (the ovr_global_turnover_declared policy key) — NULL when none (the refusal-to-invent doctrine: the platform never computes the number it cannot see)';

ALTER TABLE gst.threshold_snapshot
    ADD COLUMN IF NOT EXISTS regime_alert_level VARCHAR(20)
        NOT NULL DEFAULT 'NONE';
DO $$
BEGIN
    ALTER TABLE gst.threshold_snapshot
        ADD CONSTRAINT threshold_snapshot_regime_alert_level_check
            CHECK (regime_alert_level
                   IN ('NONE', 'WATCH', 'WARNING', 'CRITICAL'));
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;
COMMENT ON COLUMN gst.threshold_snapshot.regime_alert_level
    IS 'P204 (v1.2.61): the class monitor ladder word for the org regime (the P182 vocabulary) — the DOMESTIC alert_level column keeps the domestic monitor word for every org (zero drift)';


-- ─────────────────────────────────────────────────────────────────────────────
-- P228. The stored-OOS rung (v1.2.71 — the session 461 find W1,
-- validated at source; ADDITIVE-ONLY, the census HOLDS at 42/141:
-- no new tables/policies, ONE column + the compute_f5_return body
-- edit + the apportionment dead-term removal). gst."return" gains
-- box13_out_of_scope (the compute-side OOS accumulation, persisted
-- — the legacy_fallback_rows precedent): the P227 read-time
-- derivation (OOS = GL − basis − variance) was FALSE on legacy
-- pre-P183 rows (the v1.2.49 rung added the basis/variance pair as
-- DEFAULT 0 with no backfill — a legacy row derived its ENTIRE
-- revenue as out-of-scope; a legacy row and a computed pure-OS row
-- are stored-shape-identical, so no read-time heuristic can
-- separate them). Legacy rows keep DEFAULT 0 (the honest
-- never-computed posture); computed rows disclose the true figure.
-- The compute_f5_return body: the INSERT column list gains
-- box13_out_of_scope (the v_box13_out_of_scope figure the P227
-- ordering fix already computes) + the five dead
-- `(v_box1 - v_rc_value)` apportionment terms REMOVED (W3 — the
-- variable is always 0 at that point; the pre-RC reading is the
-- explicit P145 N1-excluded intent; numerically identity-preserving,
-- pinned by the p148 rate-50 row + the P228 gate).
-- Idempotence: ADD COLUMN IF NOT EXISTS is natively idempotent; the
-- function body re-apply rides the §13 extract-and-apply twin
-- precedent (BOTH live databases).
-- ─────────────────────────────────────────────────────────────────────────────
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS box13_out_of_scope NUMERIC(19,4) NOT NULL DEFAULT 0;


-- ─────────────────────────────────────────────────────────────────────────────
-- P229. The access-revocation + reference-grant rung (v1.2.72 — the
-- session 463 findings X1/X2, validated at source; ADDITIVE-ONLY,
-- the census HOLDS at 42/141: no new tables/policies, ONE column on
-- core.app_user + four §15 REVOKEs).
-- (a) core.app_user.access_revoked_before (X1 — the standing
--     register V10 / R3 LSG9-L01, "the smallest next candidate"
--     per session 462): the resource-layer cutoff. Four security-
--     lifecycle events — the MFA arm (the confirm_enrollment atomic
--     tail), the MFA disarm (deactivate), change_password, and the
--     email-token password reset — all flow through the ONE seam
--     _blacklist_all_user_tokens, which blacklists every outstanding
--     refresh token; the pre-fix posture left the acting sessions
--     ACCESS tokens riding their TTL (60 min dev / 15 min prod). The
--     seam now also stamps the cutoff; CORSJWTAuthentication.get_user
--     refuses an access token whose iat (int epoch seconds) names a
--     second STRICTLY before the whole second of the stamp (floored — a
--     same-second mint survives: the JWT iat claim carries whole
--     seconds, sub-second ordering is beyond the spec; the residual
--     window shrinks from the TTL to under one second; a missing iat
--     claim is refused outright — SimpleJWT always sets it, no live
--     caller regresses). The epoch default (1970-01-01) means every
--     pre-rung token passes — the cutoff is opt-in per event. The
--     per-session revoke_session rider stays TTL-riding (REGISTERED:
--     per-user cutoff semantics cannot name ONE lineage without a
--     per-sid registry).
-- (b) The §15 reference-table revocations (X2 — LSG10-I04, the
--     register second addition): the four RLS-absent reference
--     tables lose every runtime DML privilege the application never
--     exercises — DELETE on core.app_user (no runtime delete path
--     exists anywhere: the PDPA erasure redacts, never deletes the
--     row; register/profile/MFA lifecycle keep INSERT/UPDATE; the
--     ORM full-row SELECT keeps SELECT) and INSERT/UPDATE/DELETE on
--     core.currency, coa.account_type, coa.account_sub_type
--     (schema-seeded reference data, zero runtime writes). The P119
--     precedent (REVOKE beats a trigger for the no-privilege-at-all
--     posture; belt-and-braces under the application layer). The
--     app_user column-level arm is deliberately NOT taken: the
--     Django ORM full-row SELECT (every model field, every load)
--     makes a column allowlist a no-op pin that would break loudly
--     on the next model field — the DELETE revocation is the real
--     narrowing (documented in the P229 plan decision register).
-- Idempotence: ADD COLUMN IF NOT EXISTS and REVOKE are both
-- natively idempotent; the rung re-applies to BOTH live databases
-- via scripts/apply_p229_rung.py (the apply_p228 precedent).
-- The gates: tests/security/test_access_revocation_p229.py (12
-- rows) + tests/security/test_reference_table_grants_p229.py (6
-- rows).
-- ─────────────────────────────────────────────────────────────────────────────
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS access_revoked_before TIMESTAMPTZ
    NOT NULL DEFAULT '1970-01-01 00:00:00+00';

REVOKE DELETE ON core.app_user FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON core.currency FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON coa.account_type FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON coa.account_sub_type FROM ledgersg_app;


-- ─────────────────────────────────────────────────────────────────────────────
-- P241. The sole-filer break-glass record rung (v1.2.80 — the
-- register's next row, M07-deeper: LSG11-M05 / LSG13-M05 / LSG14-M02 /
-- LSG15-M09 — the four reports' filing-governance finding: when strict
-- four-eyes (the P208 require_four_eyes_filing knob) is on and the org
-- has only ONE filing-capable member, today's only escape is the
-- standing org-level downgrade ("the org manager turns the policy
-- off") — unaudited, unexpiring, unreviewed. The reports' recommended
-- fix: "require an explicit time-limited sole-filer break-glass record
-- with expiry and independent review." ADR-P241:
-- docs/REMEDIATION_PLAN_2026-12-17_P241.md). ONE table + THREE
-- policies — the census moves 44/147 → 45/150 (the register's third
-- object move).
-- (a) core.filing_break_glass — the EXPLICIT emergency record,
--     SEPARATE from the org policy row (the knob is the org's standing
--     posture; the record is the per-incident evidence): reason — the
--     justification, required (the deliberate act's own words);
--     status CHECK ∈ ('ACTIVE','EXPIRED','REVOKED') — ACTIVE is the
--     TIME-LIMITED grant (expires_at NOT NULL, the service's window
--     key FILING_BREAK_GLASS_WINDOW_DAYS, default 7 — deliberately
--     shorter than every 14-day grace in the repo: an emergency
--     grant, never a standing policy); EXPIRED the lazy org-scoped
--     sweep at the position read and the filing gate; REVOKED the
--     operator's terminal cancellation. The INDEPENDENT review is
--     METADATA, never a status: reviewed_by + reviewed_at +
--     review_note stamp the operator's post-hoc review (an ACTIVE
--     record stays usable within its window after review — the
--     break-glass use-first-review-after doctrine; the org has no
--     second reviewer BY CONSTRUCTION).
-- (b) the ORG-SCOPED SECURITY DEFINER expiry sweeper — the P144
--     read-only doctrine's own demand (the live-probe shape: a GET's
--     read-only transaction refuses a direct UPDATE, while the
--     SELECT-of-SECURITY-DEFINER form passes — the P240 sweeper
--     precedent re-proven for this rung); org-parameterized (narrower
--     than the P240 global sweep), the pinned search_path, EXECUTE for
--     the app role alone (the §19/p226 doctrine).
-- (c) The RLS posture: enabled + forced, THREE org-scoped policies
--     (SELECT/INSERT/UPDATE) — NO DELETE policy, NO DELETE grant (the
--     record is immutable evidence, the P239/P240 precedent; the
--     master §15 GRANT carries DELETE, so the rung REVOKEs it). The
--     P133-class audit trigger rides beside core.set_updated_at; the
--     explicit ledgersg_app grant follows the P138 self-contained-rung
--     convention (SELECT/INSERT/UPDATE only).
-- (d) The audit vocabulary: the FOUR lifecycle words
--     (FILING_BREAK_GLASS_CREATED — the explicit act;
--     FILING_BREAK_GLASS_USED — the filing that rode the record, the
--     accountability row naming the statutory return;
--     FILING_BREAK_GLASS_REVIEWED — the independent review;
--     FILING_BREAK_GLASS_REVOKED — the cancellation) join EVERY
--     action-CHECK site in-step (the p222 comma-clean doctrine; no
--     new site — this rung's own re-derive below is the ninth). The
--     append_event entity whitelist gains ('core',
--     'filing_break_glass') at its §19 source (the record carries
--     org_id on its own row — the live-row doctrine); the live
--     application re-runs the whole §19 writer (the apply_p241
--     script extracts it from THIS file — the single source of
--     truth).
-- Idempotence: CREATE TABLE IF NOT EXISTS + DROP TRIGGER IF EXISTS —
-- the rung re-applies to BOTH live databases via
-- scripts/apply_p241_rung.py (the apply_p240 precedent; the census
-- probe expects 45/150).
-- The gates: tests/core/test_filing_break_glass_p241.py (the plan's
-- Leg A–D; the P237/P154/P208 floor rows stay green — the count gate,
-- the strict knob and the MFA bars are unchanged and NEVER
-- break-glass-able).
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS core.filing_break_glass (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id       UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    reason       VARCHAR(500) NOT NULL,
    status       VARCHAR(12) NOT NULL DEFAULT 'ACTIVE'
                 CHECK (status IN ('ACTIVE', 'EXPIRED', 'REVOKED')),
    created_by   UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    expires_at   TIMESTAMPTZ NOT NULL,
    reviewed_by  UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    reviewed_at  TIMESTAMPTZ,
    review_note  VARCHAR(500),
    revoked_at   TIMESTAMPTZ,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

DROP TRIGGER IF EXISTS trg_filing_break_glass_updated_at ON core.filing_break_glass;
CREATE TRIGGER trg_filing_break_glass_updated_at
    BEFORE UPDATE ON core.filing_break_glass
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE core.filing_break_glass
    IS 'P241/M07-deeper (v1.2.80): the sole-filer break-glass record — the EXPLICIT, time-limited, expiring, audited, independently reviewed emergency grant (the four reports'' own remedy). One live record per org: ACTIVE is the 7-day grant a sole filing-capable member creates when strict four-eyes (the P208 knob) would otherwise refuse; EXPIRED is the lazy org-scoped sweep; REVOKED is the operator''s terminal cancellation. The review (reviewed_by/reviewed_at/review_note) is METADATA on the record, never a status — the org has no second reviewer BY CONSTRUCTION; the operator shell is the independent-review channel. Immutable evidence — NO DELETE policy, NO DELETE grant, the P239/P240 precedent.';
COMMENT ON COLUMN core.filing_break_glass.reason
    IS 'P241: the justification, required — the deliberate act''s own words (an empty reason is the typed break_glass_reason_required refusal; the record is never a silent default).';
COMMENT ON COLUMN core.filing_break_glass.status
    IS 'P241: ACTIVE is the TIME-LIMITED grant (the lazy sweep flips it to EXPIRED past expires_at); REVOKED is terminal — a cancelled grant never re-opens; EXPIRED is terminal evidence.';
COMMENT ON COLUMN core.filing_break_glass.expires_at
    IS 'P241: the window end — now + FILING_BREAK_GLASS_WINDOW_DAYS (default 7, deliberately shorter than every 14-day grace in the repo: an emergency grant, never a standing policy).';
COMMENT ON COLUMN core.filing_break_glass.review_note
    IS 'P241: the independent reviewer''s note (the operator review stamps reviewed_by/reviewed_at beside it — use-first-review-after; the review never mutates the grant).';

-- (b) the org-scoped SECURITY DEFINER expiry sweeper — the P144
--     read-only doctrine's own demand: the position read is a GET,
--     and every request-spanning transaction the middleware opens
--     for a safe method is SET TRANSACTION READ ONLY — a direct
--     UPDATE inside the read refuses ("cannot execute UPDATE in a
--     read-only transaction", the live-probe shape), while the
--     SELECT-of-SECURITY-DEFINER form passes (the P240
--     release_expired_uen_claims precedent, live-proven again for
--     this rung). The sweeper is ORG-PARAMETERIZED (narrower than
--     the P240 global sweep — only the caller's own org's stale
--     ACTIVE rows flip to EXPIRED; idempotent: a swept record never
--     re-matches; the generic UPDATE rows land through the P133
--     audit trigger). The pinned search_path is the M-6a
--     discipline; EXECUTE is granted to ledgersg_app alone (the
--     §19/p226 doctrine: a SECURITY DEFINER function never carries
--     PUBLIC EXECUTE).
CREATE OR REPLACE FUNCTION core.expire_stale_filing_break_glass(
    p_org_id uuid
)
RETURNS integer
SECURITY DEFINER
SET search_path = pg_catalog, core
LANGUAGE plpgsql
AS $$
DECLARE
    v_expired integer := 0;
BEGIN
    UPDATE core.filing_break_glass
       SET status = 'EXPIRED'
     WHERE org_id = p_org_id
       AND status = 'ACTIVE'
       AND expires_at < NOW();
    GET DIAGNOSTICS v_expired = ROW_COUNT;
    RETURN v_expired;
END;
$$;

COMMENT ON FUNCTION core.expire_stale_filing_break_glass(uuid)
    IS 'P241/M07-deeper (v1.2.80): the lazy expiry sweeper — the org''s ACTIVE records past expires_at flip to EXPIRED. SECURITY DEFINER (the P144 read-only doctrine: the GET position read cannot carry a direct UPDATE; the SELECT-of-function form passes — the P240 precedent), the pinned search_path (M-6a), ORG-PARAMETERIZED (only the caller''s own org — narrower than the P240 global sweep), EXECUTE granted to ledgersg_app alone. Idempotent: a swept record never re-matches.';

GRANT EXECUTE ON FUNCTION core.expire_stale_filing_break_glass(uuid) TO ledgersg_app;
-- The §19 append_event doctrine (the p226 gate): a SECURITY
-- DEFINER function never carries PUBLIC EXECUTE — the app role
-- alone may call the sweeper.
REVOKE EXECUTE ON FUNCTION core.expire_stale_filing_break_glass(uuid) FROM PUBLIC;

-- (c) the RLS posture — enabled + forced, three org-scoped
-- policies, NO DELETE (immutable evidence; absence is the backstop).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'filing_break_glass'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.filing_break_glass ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.filing_break_glass FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P241: RLS enabled on core.filing_break_glass';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_filing_break_glass ON core.filing_break_glass;
DROP POLICY IF EXISTS rls_insert_filing_break_glass ON core.filing_break_glass;
DROP POLICY IF EXISTS rls_update_filing_break_glass ON core.filing_break_glass;

CREATE POLICY rls_select_filing_break_glass ON core.filing_break_glass
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_filing_break_glass ON core.filing_break_glass
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_filing_break_glass ON core.filing_break_glass
    FOR UPDATE USING (org_id = core.current_org_id());

-- The P133-class audit trigger: the shared writer lands the break-glass
-- lifecycle on the immutable trail.
DROP TRIGGER IF EXISTS trg_audit_filing_break_glass ON core.filing_break_glass;
CREATE TRIGGER trg_audit_filing_break_glass
    AFTER INSERT OR UPDATE OR DELETE ON core.filing_break_glass
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

CREATE INDEX IF NOT EXISTS idx_filing_break_glass_org
    ON core.filing_break_glass (org_id, status);

-- The P138 self-contained-rung convention: the explicit app-role grant
-- (the §15 master block covers fresh loads; this line covers the
-- ladder re-run on an existing host). NO DELETE — immutable evidence:
-- the master §15 GRANT carries DELETE, so the rung REVOKEs it (the
-- P229/P239/P240 precedent).
GRANT SELECT, INSERT, UPDATE ON core.filing_break_glass TO ledgersg_app;
REVOKE DELETE ON core.filing_break_glass FROM ledgersg_app;

-- (d) the LIVE vocabulary re-derive (the P209 drop+re-add form): the
-- FOUR lifecycle words join the complete list (every action-CHECK
-- site in the file carries them in-step above — the p222 [-1] parity
-- anchor holds with no new site).
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        'RECOVERY_CODE_USED',
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        'MFA_DEVICE_LOCKED',
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P240 (v1.2.79): the claim-then-verify lifecycle vocabulary —
        -- the operator verify/transfer/release evidence words.
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation.
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));

-- (d cont.) the append_event whitelist: the §19 source above carries
-- ('core','filing_break_glass') for fresh loads; the live application
-- re-runs the whole §19 writer extracted from THIS file (the
-- apply_p241 script — the single source of truth, never a copied
-- body).

-- ─────────────────────────────────────────────────────────────────────────────
-- P242. The re-baseline index rider (v1.2.81 — the register-closure epoch's
-- [PLACEMENT: the DDL region is DEPENDENCY-ORDERED — the block rides AFTER
-- the §P241 rung that creates core.filing_break_glass (a fresh-boot load
-- runs the file top-down; the newest-first convention governs the VERSION
-- CHANGELOG ladder and DEPLOYMENT §13, NOT the executable order — the
-- p110 fresh-boot gate caught the first draft riding above its own table])
-- fresh-eyes audit wave: docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md
-- §2 RB1, proven by execution — the rolled-back live probe landed TWO ACTIVE
-- rows for one org on the unfixed tree). The §P241 rung's own table comment
-- asserts "One live record per org", but the DDL never enforced it: the only
-- guard was create_break_glass's exists() gate — the exact V2/V3 class the four
-- 2026-12-17 external reports filed against the journal invariants (a
-- service-level invariant without its DB backstop, against the repo's own
-- P234/P235 "service gates + DB backstop" doctrine).
--
-- (a) the partial unique index: one LIVE record per org — an ACTIVE row
--     blocks a second ACTIVE row at the DB level (the concurrent-create race,
--     a direct-SQL writer, an app-level bug); an EXPIRED flip or a REVOKED
--     cancellation leaves the predicate and a fresh emergency lands (the
--     index never over-blocks — the P241 re-emergency journey unchanged).
--     The service seam converts the race's unique violation to the typed
--     break_glass_already_active refusal (never a 500).
--
-- The census HOLDS at 45/150 — an index adds NEITHER a table NOR a policy
-- (the first census-HOLD rung with an object change since P204; the rung
-- tests assert the HOLD).
-- Idempotence: CREATE UNIQUE INDEX IF NOT EXISTS.
-- Applied to BOTH live databases via scripts/apply_p242_rung.py (the
-- apply_p241 precedent — the block extracted from this file, the single
-- source of truth).
-- The gates: tests/core/test_break_glass_backstop_p242.py (the rider's
-- own family) + the P241 module's floors.
-- ─────────────────────────────────────────────────────────────────────────────

-- (a) the one-live-record DB backstop
CREATE UNIQUE INDEX IF NOT EXISTS uq_filing_break_glass_one_active
    ON core.filing_break_glass (org_id)
    WHERE status = 'ACTIVE';

COMMENT ON INDEX core.uq_filing_break_glass_one_active
    IS 'P242/RB1 (v1.2.81): the one-live-record invariant''s own DB backstop — ONE ACTIVE break-glass record per org (the table comment''s assertion made DDL). Partial on the ACTIVE status alone: the lazy EXPIRED flip and the operator''s REVOKED cancellation leave the predicate, so a fresh emergency''s create lands (never over-blocking). The service seam converts the race''s unique violation to the typed break_glass_already_active refusal.';


-- ─────────────────────────────────────────────────────────────────────────────
-- P240. The claim-then-verify UEN lifecycle rung (v1.2.79 — the
-- register's next row, M06-deeper: LSG11-M04 / LSG13-M04 / LSG14-M04 /
-- LSG15-M08 — the four reports' global-UEN-uniqueness finding: the UEN
-- is globally unique before any entity-ownership verification — a first
-- registrant can squat a legitimate entity's UEN forever, the
-- deactivated probe org still holds its UEN, and "recovery requires
-- operator intervention with no auditable product path". ADR-P240:
-- docs/REMEDIATION_PLAN_2026-12-17_P240.md). ONE table + THREE
-- policies — the census moves 43/144 → 44/147 (the register's second
-- object move).
-- (a) core.uen_claim — the reservation lifecycle's own evidence
--     trail, SEPARATE from the org row's identity columns (the
--     statutory identity never rewrites; the claim records WHO holds
--     the reservation, WHEN it expires, and WHAT evidence verified
--     it): status CHECK ∈ ('PENDING','VERIFIED','EXPIRED',
--     'RELEASED','TRANSFERRED') — PENDING is the TIME-LIMITED
--     reservation (expires_at NOT NULL, the service's window key),
--     VERIFIED the standing one (evidence_reference + verified_by +
--     verified_at), EXPIRED/RELEASED/TRANSFERRED the audited
--     releases; supersedes_claim_id — the transfer chain (the
--     successor claim names the claim it supersedes — the P239
--     reverses_allocation_id convention; the superseded row's
--     evidence is retained, its reservation drops).
-- (b) core.release_expired_uen_claims() — the cross-boundary lazy
--     sweeper (SECURITY DEFINER, the pinned search_path — the
--     seed_default_chart_of_accounts / audit.append_event precedent:
--     the lazy release must run under the app-role RLS server too,
--     where an org-scoped UPDATE on ANOTHER org's claim row would
--     refuse): every PENDING claim past expires_at flips to EXPIRED
--     and its org's uen reservation releases (SET NULL — the
--     reservation IS the org row's uen, so the UNIQUE constraint
--     and the neutral duplicate gate keep protecting by
--     construction). A LEGACY org (uen set, NO claim row) has
--     nothing to sweep — the pre-rung holding stands (the P239
--     legacy-stamp doctrine).
-- (c) The one-time deactivated sweep: LSG11-M04's own live evidence
--     (the deactivated ZZ-AUDIT-UEN-PROBE still holds 209999999Z) —
--     a DEACTIVATED org's UEN reservation releases (idempotent by
--     construction: is_active = false AND uen IS NOT NULL never
--     re-matches). The deactivation VIEW releases live claims going
--     forward (the release_on_deactivation seam).
-- (d) The RLS posture: enabled + forced, THREE org-scoped policies
--     (SELECT/INSERT/UPDATE) — NO DELETE policy, NO DELETE grant
--     (the lifecycle rows are immutable evidence, the P239
--     precedent; the master §15 GRANT carries DELETE, so the rung
--     REVOKEs it — the p229 narrowing doctrine). The P133-class
--     audit trigger rides beside core.set_updated_at; the explicit
--     ledgersg_app grant follows the P138 self-contained-rung
--     convention (SELECT/INSERT/UPDATE only).
-- (e) The audit vocabulary: the THREE lifecycle words
--     (UEN_CLAIM_VERIFIED / UEN_CLAIM_TRANSFERRED /
--     UEN_CLAIM_RELEASED — the operator verify/transfer/release
--     evidence actions) join EVERY action-CHECK site in-step (the
--     p222 comma-clean doctrine; no new site — the [-1] parity
--     anchor holds); the LIVE constraint re-derives below (the
--     P209 drop+re-add form). The append_event entity whitelist
--     gains ('core','uen_claim') at its §19 source (the claim row
--     carries org_id on its own row — the live-row doctrine); the
--     live application re-runs the whole §19 writer (the
--     apply_p240 script extracts it from THIS file — the single
--     source of truth).
-- Idempotence: CREATE TABLE IF NOT EXISTS + CREATE OR REPLACE
-- FUNCTION + DROP TRIGGER IF EXISTS — the rung re-applies to BOTH
-- live databases via scripts/apply_p240_rung.py (the apply_p239
-- precedent; the census probe expects 44/147).
-- The gates: tests/core/test_uen_claim_lifecycle_p240.py
-- (the plan's Leg A–D; the P237 floor rows stay green — the neutral
-- duplicate copy and the UNIQUE protection are unchanged).
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS core.uen_claim (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id               UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    uen                  VARCHAR(20) NOT NULL,
    entity_name          VARCHAR(255) NOT NULL,
    status               VARCHAR(12) NOT NULL DEFAULT 'PENDING'
                         CHECK (status IN ('PENDING', 'VERIFIED', 'EXPIRED',
                                           'RELEASED', 'TRANSFERRED')),
    evidence_reference   VARCHAR(200),
    claimed_by           UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    verified_by          UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    claimed_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at           TIMESTAMPTZ NOT NULL,
    verified_at          TIMESTAMPTZ,
    released_at          TIMESTAMPTZ,
    supersedes_claim_id  UUID REFERENCES core.uen_claim(id),
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

DROP TRIGGER IF EXISTS trg_uen_claim_updated_at ON core.uen_claim;
CREATE TRIGGER trg_uen_claim_updated_at
    BEFORE UPDATE ON core.uen_claim
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE core.uen_claim
    IS 'P240/M06-deeper (v1.2.79): the claim-then-verify UEN reservation lifecycle — one row per UEN claim against an organisation (claimed at create or re-claim, PENDING with the expires_at window; VERIFIED the operator-evidenced standing reservation; EXPIRED the lazy sweeper release; RELEASED the relinquish/deactivation release; TRANSFERRED the audited dispute/transfer). SEPARATE from the statutory identity: the reservation IS the org row''s uen (the UNIQUE keeps protecting by construction); the claim row carries the WHO/WHEN/WHAT-EVIDENCE trail. Lifecycle rows are immutable evidence — NO DELETE policy, NO DELETE grant, the P239 precedent.';
COMMENT ON COLUMN core.uen_claim.status
    IS 'P240: PENDING is the TIME-LIMITED reservation (the sweeper releases it past expires_at); VERIFIED the standing one (the operator''s evidence); EXPIRED/RELEASED/TRANSFERRED are terminal — a released row''s evidence is retained, never erased.';
COMMENT ON COLUMN core.uen_claim.supersedes_claim_id
    IS 'P240: the transfer chain — the successor claim names the claim it supersedes (which flips to TRANSFERRED in the same transaction, its org''s reservation releasing). The chain is forward-only: a claim never supersedes twice.';
COMMENT ON COLUMN core.uen_claim.evidence_reference
    IS 'P240: the ownership evidence the operator verified against (the ACRA BizFile extract reference etc.) — verified ownership transfers ONLY with evidence and audit (the reports'' acceptance line).';

-- (b) the cross-boundary lazy sweeper — the SECURITY DEFINER release
-- (the lazy expiry materialises at the duplicate gate and the
-- position read; the definer bypasses the cross-org RLS boundary the
-- app-role server would refuse; the pinned search_path is the M-6a
-- discipline; the audit triggers on both tables fire inside the
-- function''s writes — the generic UPDATE rows land through
-- audit.log_change).
CREATE OR REPLACE FUNCTION core.release_expired_uen_claims()
RETURNS integer
SECURITY DEFINER
SET search_path = pg_catalog, core
LANGUAGE plpgsql
AS $$
DECLARE
    v_row       RECORD;
    v_released  integer := 0;
BEGIN
    FOR v_row IN
        SELECT id, org_id, uen FROM core.uen_claim
        WHERE status = 'PENDING' AND expires_at < NOW()
    LOOP
        UPDATE core.uen_claim
           SET status = 'EXPIRED', released_at = NOW()
         WHERE id = v_row.id;
        UPDATE core.organisation
           SET uen = NULL
         WHERE id = v_row.org_id AND uen = v_row.uen;
        v_released := v_released + 1;
    END LOOP;
    RETURN v_released;
END;
$$;

COMMENT ON FUNCTION core.release_expired_uen_claims()
    IS 'P240/M06-deeper (v1.2.79): the lazy expiry sweeper — every PENDING claim past its expires_at flips to EXPIRED and its org''s uen reservation releases (SET NULL). SECURITY DEFINER (the cross-boundary release must run under the app-role RLS server too), the pinned search_path (M-6a), EXECUTE granted to ledgersg_app. Idempotent: a released claim never re-matches. A LEGACY org (no claim row) is never touched — the pre-rung holding stands (the P239 legacy-stamp doctrine).';

GRANT EXECUTE ON FUNCTION core.release_expired_uen_claims() TO ledgersg_app;
-- The §19 append_event doctrine (the p226 gate): a SECURITY
-- DEFINER function never carries PUBLIC EXECUTE — the app role
-- alone may call the sweeper.
REVOKE EXECUTE ON FUNCTION core.release_expired_uen_claims() FROM PUBLIC;

-- (c) the one-time deactivated sweep — LSG11-M04''s own live evidence:
-- the deactivated probe org still holds its UEN. A DEACTIVATED org
-- is not operating; its reservation returns to the pool (idempotent
-- by construction). The trg_audit_organisation trigger lands the
-- generic UPDATE rows for every release.
DO $$
DECLARE
    v_row  RECORD;
BEGIN
    FOR v_row IN
        SELECT id, uen FROM core.organisation
        WHERE is_active = false AND uen IS NOT NULL
    LOOP
        UPDATE core.organisation SET uen = NULL WHERE id = v_row.id;
        RAISE NOTICE '§P240: deactivated org % released its UEN reservation', v_row.id;
    END LOOP;
END $$;

-- (d) the RLS posture — enabled + forced, three org-scoped policies,
-- NO DELETE (immutable evidence; absence is the backstop).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'uen_claim'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.uen_claim ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.uen_claim FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P240: RLS enabled on core.uen_claim';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_uen_claim ON core.uen_claim;
DROP POLICY IF EXISTS rls_insert_uen_claim ON core.uen_claim;
DROP POLICY IF EXISTS rls_update_uen_claim ON core.uen_claim;

CREATE POLICY rls_select_uen_claim ON core.uen_claim
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_uen_claim ON core.uen_claim
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_uen_claim ON core.uen_claim
    FOR UPDATE USING (org_id = core.current_org_id());

-- The P133-class audit trigger: the shared writer lands the claim
-- lifecycle on the immutable trail.
DROP TRIGGER IF EXISTS trg_audit_uen_claim ON core.uen_claim;
CREATE TRIGGER trg_audit_uen_claim
    AFTER INSERT OR UPDATE OR DELETE ON core.uen_claim
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

CREATE INDEX IF NOT EXISTS idx_uen_claim_org
    ON core.uen_claim (org_id, status);
CREATE INDEX IF NOT EXISTS idx_uen_claim_uen
    ON core.uen_claim (uen, status);

-- The P138 self-contained-rung convention: the explicit app-role
-- grant (the §15 master block covers fresh loads; this line covers
-- the ladder re-run on an existing host). NO DELETE — immutable
-- lifecycle evidence: the master §15 GRANT carries DELETE, so the
-- rung REVOKEs it (the P229/P239 precedent).
GRANT SELECT, INSERT, UPDATE ON core.uen_claim TO ledgersg_app;
REVOKE DELETE ON core.uen_claim FROM ledgersg_app;

-- (e) the LIVE vocabulary re-derive (the P209 drop+re-add form): the
-- THREE lifecycle words join the complete list (every action-CHECK
-- site in the file carries them in-step above — the p222 [-1]
-- parity anchor holds).
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        'RECOVERY_CODE_USED',
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        'MFA_DEVICE_LOCKED',
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P240 (v1.2.79): the claim-then-verify lifecycle vocabulary —
        -- the operator verify/transfer/release evidence words.
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation.
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));

-- (e cont.) the append_event whitelist: the §19 source above carries
-- ('core','uen_claim') for fresh loads; the live application re-runs
-- the whole §19 writer extracted from THIS file (the apply_p240
-- script — the single source of truth, never a copied body).

-- ─────────────────────────────────────────────────────────────────────────────
-- P239. The settlement-allocation ledger rung (v1.2.78 — the register's
-- recommended next row, M05-deeper: LSG11-M08 / LSG13-M02 / LSG14-M05 /
-- LSG15-M06, all "Verified live and at source" — the four reports'
-- one-shot pay seam: no partial, over, refund or correction state, no
-- idempotency key, no reconciliation surface. ADR-P239:
-- docs/REMEDIATION_PLAN_2026-12-17_P239.md). ONE table + THREE policies
-- — the census moves 42/141 → 43/144 (the first object move since
-- P197; every rung since held it).
-- (a) gst.settlement_allocation — the append-only ledger, SEPARATE
--     from the statutory amounts (the gst.return boxes and the P149
--     one-shot stamps are never mutated by a ledger write): the
--     idempotency UNIQUE (return_id, idempotency_key) — the
--     duplicate-retry contract (a retried POST answers the SAME row,
--     never a second contribution); allocation_type CHECK ∈
--     ('PAYMENT','REFUND') — the two money directions, amount
--     STRICTLY positive (the TYPE carries the direction, never the
--     sign); status CHECK ∈ ('POSTED','REVERSED') — a REVERSED row
--     contributes zero to the reconciliation but its evidence is
--     RETAINED; reverses_allocation_id — the controlled-correction
--     link (the replacement names the row it supersedes, which
--     flips to REVERSED in the same transaction — the mistaken
--     evidence survives, its contribution drops).
-- (b) gst.enforce_allocation_append_only — the DB-level
--     immutable-evidence guarantee (the audit's "retain immutable
--     evidence"): DELETE always refuses; UPDATE allows ONLY the
--     POSTED→REVERSED status flip (any other column drift refuses —
--     the jsonb-minus-pair comparison; REVERSED is terminal, no
--     resurrection); an INSERT carrying reverses_allocation_id
--     requires the target to be POSTED on the SAME return (the
--     wrong-return and double-reversal forgeries refuse at the
--     source).
-- (c) The RLS posture: enabled + forced, THREE org-scoped policies
--     (SELECT/INSERT/UPDATE) — NO DELETE policy, NO DELETE grant
--     (append-only is the doctrine; the trigger is the backstop,
--     the absent grant is the absence beside it). The P133-class
--     audit trigger rides beside core.set_updated_at; the explicit
--     ledgersg_app grant follows the P138 self-contained-rung
--     convention (SELECT/INSERT/UPDATE only).
-- Idempotence: CREATE TABLE IF NOT EXISTS + CREATE OR REPLACE
-- FUNCTION + DROP TRIGGER IF EXISTS — the rung re-applies to BOTH
-- live databases via scripts/apply_p239_rung.py (the apply_p236
-- precedent; the census probe expects 43/144).
-- The gates: tests/gst/test_settlement_allocation_ledger_p239.py
-- (the plan's Leg A–D; the P237 floor rows stay green — the
-- one-shot /pay/ contract is unchanged).
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS gst.settlement_allocation (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id                UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    return_id             UUID NOT NULL REFERENCES gst."return"(id) ON DELETE RESTRICT,
    idempotency_key       VARCHAR(120) NOT NULL,
    allocation_type       VARCHAR(12) NOT NULL CHECK (allocation_type IN ('PAYMENT', 'REFUND')),
    amount                NUMERIC(19,4) NOT NULL CHECK (amount > 0),
    payment_date          DATE NOT NULL,
    payment_reference     VARCHAR(100) NOT NULL,
    status                VARCHAR(10) NOT NULL DEFAULT 'POSTED' CHECK (status IN ('POSTED', 'REVERSED')),
    reverses_allocation_id UUID REFERENCES gst.settlement_allocation(id),
    recorded_by           UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    recorded_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (return_id, idempotency_key)
);

DROP TRIGGER IF EXISTS trg_settlement_allocation_updated_at ON gst.settlement_allocation;
CREATE TRIGGER trg_settlement_allocation_updated_at
    BEFORE UPDATE ON gst.settlement_allocation
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

COMMENT ON TABLE gst.settlement_allocation
    IS 'P239/M05-deeper (v1.2.78): the append-only settlement-allocation ledger — one row per PAYMENT (money to IRAS) or REFUND (money from IRAS) against a return''s FILED Box-8 liability, each with an idempotency key (UNIQUE (return_id, idempotency_key) — the duplicate-retry contract). SEPARATE from the statutory amounts: a ledger write never mutates gst.return''s boxes or the P149 one-shot stamps. status POSTED contributes to the reconciliation; REVERSED (the controlled-correction flip, the sole legal UPDATE) contributes zero but retains its evidence — DELETE never applies (the enforce_allocation_append_only trigger + the absent DELETE grant/policy).';

COMMENT ON COLUMN gst.settlement_allocation.idempotency_key
    IS 'P239: the caller-supplied retry key — a retried record with the same key answers the SAME row (never a second contribution). The pay seam writes its own deterministic key (pay-seam:{return_id}) so the one-shot stamps and the ledger never diverge.';

COMMENT ON COLUMN gst.settlement_allocation.reverses_allocation_id
    IS 'P239: the controlled-correction link — the replacement row names the mistaken row it supersedes (same return, currently POSTED — enforced at INSERT by the append-only trigger); the target flips to REVERSED in the same transaction. REVERSED is terminal: no row is corrected twice, no resurrection.';

CREATE OR REPLACE FUNCTION gst.enforce_allocation_append_only()
RETURNS trigger AS $$
DECLARE
    v_target_status  TEXT;
    v_target_return   UUID;
BEGIN
    IF TG_OP = 'DELETE' THEN
        -- P282 (v1.2.96): the AUTHORISED PURGE carve-out — the sole
        -- deletion path (past the five-year retention floor, the
        -- separately authorised purge command's session setting; the
        -- audit row rides the command)
        IF current_setting('app.retention_purge', true) = 'authorised' THEN
            RETURN OLD;
        END IF;
        RAISE EXCEPTION
            'gst.settlement_allocation % is append-only — settlement evidence is immutable (P239): DELETE never applies; a mistaken allocation is REVERSED by a correction row (reverses_allocation_id), never erased.',
            OLD.id;
    ELSIF TG_OP = 'UPDATE' THEN
        IF NOT (OLD.status = 'POSTED' AND NEW.status = 'REVERSED') THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — the ONLY legal mutation is the POSTED to REVERSED correction flip (P239); REVERSED is terminal and a POSTED row''s figures are immutable.',
                OLD.id;
        END IF;
        IF to_jsonb(OLD) - 'status' - 'updated_at'
           IS DISTINCT FROM to_jsonb(NEW) - 'status' - 'updated_at'
        THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — a column beside status/updated_at drifted (P239: the correction flip is the sole mutation; amounts, dates and references never rewrite).',
                OLD.id;
        END IF;
        RETURN NEW;
    ELSE  -- INSERT
        IF NEW.reverses_allocation_id IS NOT NULL THEN
            SELECT status, return_id
              INTO v_target_status, v_target_return
              FROM gst.settlement_allocation
             WHERE id = NEW.reverses_allocation_id;
            IF NOT FOUND OR v_target_status <> 'POSTED' OR v_target_return <> NEW.return_id THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation INSERT refused — the reverses target % must be a POSTED row on the SAME return (P239: the wrong-return and double-reversal forgeries refuse at the source).',
                    NEW.reverses_allocation_id;
            END IF;
        END IF;
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_settlement_allocation_append_only ON gst.settlement_allocation;
CREATE TRIGGER trg_settlement_allocation_append_only
    BEFORE INSERT OR UPDATE OR DELETE ON gst.settlement_allocation
    FOR EACH ROW EXECUTE FUNCTION gst.enforce_allocation_append_only();

-- §17b-pattern RLS (the P104/P136/P139/P186 hand-created convention):
-- enable + force (idempotent), then the THREE org-scoped policies
-- (SELECT/INSERT/UPDATE — NO DELETE: absence IS the append-only
-- backstop beside the trigger).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'gst' AND c.relname = 'settlement_allocation'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE gst.settlement_allocation ENABLE ROW LEVEL SECURITY;
        ALTER TABLE gst.settlement_allocation FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P239: RLS enabled on gst.settlement_allocation';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_settlement_allocation ON gst.settlement_allocation;
DROP POLICY IF EXISTS rls_insert_settlement_allocation ON gst.settlement_allocation;
DROP POLICY IF EXISTS rls_update_settlement_allocation ON gst.settlement_allocation;

CREATE POLICY rls_select_settlement_allocation ON gst.settlement_allocation
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_settlement_allocation ON gst.settlement_allocation
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_settlement_allocation ON gst.settlement_allocation
    FOR UPDATE USING (org_id = core.current_org_id());

-- The P133-class audit trigger: the shared writer lands the ledger's
-- lifecycle on the immutable trail.
DROP TRIGGER IF EXISTS trg_audit_settlement_allocation ON gst.settlement_allocation;
CREATE TRIGGER trg_audit_settlement_allocation
    AFTER INSERT OR UPDATE OR DELETE ON gst.settlement_allocation
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

CREATE INDEX IF NOT EXISTS idx_settlement_allocation_return
    ON gst.settlement_allocation (org_id, return_id);

-- The P138 self-contained-rung convention: the explicit app-role
-- grant (the §15 master block covers fresh loads; this line covers
-- the ladder re-run on an existing host). NO DELETE — append-only:
-- the master §15 GRANT carries DELETE, so the rung REVOKEs it (the
-- P229 app_user precedent — the DELETE revocation is the real
-- narrowing beside the trigger).
GRANT SELECT, INSERT, UPDATE ON gst.settlement_allocation TO ledgersg_app;
REVOKE DELETE ON gst.settlement_allocation FROM ledgersg_app;


-- ─────────────────────────────────────────────────────────────────────────────
-- P243. The five-report validation rung (v1.2.82 — the 2026-12-18
-- external audit round: docs/Independent_Code_Review_Audit_Report_
-- 2026-12-18_{1..5}.md, every row validated against the tree and
-- remediated per docs/REMEDIATION_PLAN_2026-12-18_P243.md). FIVE
-- riders — two columns, one partial unique index, one function-body
-- re-create, one deferred constraint trigger — the census HOLDS at
-- 45/150 (none of the five adds a table or a policy; the second
-- census-HOLD rung after P242's index rider).
--
-- PLACEMENT (the P242 lesson, re-learned on this very rung — the
-- p110 fresh-boot gate caught the first draft riding above its own
-- table): the DDL region is DEPENDENCY-ORDERED — this block rides
-- AFTER the §P239 settlement_allocation table and the §P240
-- uen_claim machinery it touches (both above in the dependency
-- chain). Doc-truth (the wave-259 pass): this block no longer
-- sits immediately before the §P236 header — the §P244 ledger
-- rung, the §P245 linkage rung and the §P258 composite-FK block
-- were inserted between them after this rung was written (the
-- apply-family's extraction fences are each block's own trailing
-- separator, the insertion-class fix of that wave).
--
-- (a) core.app_user.token_version — the MONOTONIC EPOCH (ADR-1; the
--     five reports' M01/M02 rows: the floored strict-< cutoff lets a
--     same-second pre-event mint survive every security-lifecycle
--     event, and the unlocked _mint_time_cutoff re-read leaves the
--     refresh mint-span race). The seven-event seam bumps it
--     atomically; both minting surfaces stamp the CURRENT epoch into
--     the tv claim; the resource layer exact-matches (a MISSING tv
--     reads as 0 — the pre-rung token back-compat: existing tokens
--     keep working, the first event kills them). The +1s-stamp
--     alternative was REJECTED: it would refuse the breach-corpus
--     discovery login's own fresh mint (screen_login runs BEFORE
--     generate_tokens — the P137 availability doctrine).
-- (b) gst.settlement_allocation.request_hash — the idempotency
--     PAYLOAD FINGERPRINT (ADR-2; the four reports' M04 rows,
--     LIVE-VERIFIED by report 3's E31: a reused key with a changed
--     amount returned the stale row). The canonical sha256 of the
--     mutable request fields; identical replay answers the original
--     row, a changed payload answers the typed 400
--     idempotency_payload_mismatch (the P252 prose alignment:
--     ValidationError maps to HTTP 400, common/exceptions.py — the
--     typed code IS the contract). Pre-rung rows (NULL hash) answer
--     unchanged — the honest back-compat.
-- (c) uq_settlement_allocation_reverses — the reversal DB backstop
--     (ADR-2; report 4's execution proof: two REFUND rows against
--     one POSTED target both committed). The P242 precedent's exact
--     shape for the correction chain: ONE replacement row per
--     reverses_allocation_id.
-- (d) core.release_expired_uen_claims() — the sweeper concurrency
--     body (ADR-5; the reports' M05/M08 rows): FOR UPDATE SKIP
--     LOCKED on the candidate SELECT + the AND status = 'PENDING'
--     guard on the UPDATE (two concurrent sweepers can no longer
--     double-process one claim).
-- (e) journal.enforce_min_two_lines() — the header-only/zero-line DB
--     backstop (ADR-10; report 4's T9/T10 execution proofs: a
--     header-only entry and an all-zero-line entry committed clean).
--     DEFERRABLE INITIALLY DEFERRED — the lines land in the same
--     transaction, the check fires at commit (COUNT(lines) >= 2 AND
--     SUM(base_debit) > 0). The GC's two-phase JE delete is a DELETE
--     — the INSERT-only trigger never touches it.
-- ─────────────────────────────────────────────────────────────────────────────

ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS token_version INTEGER NOT NULL DEFAULT 0;

COMMENT ON COLUMN core.app_user.token_version
    IS 'P243 (v1.2.82): the monotonic security epoch — bumped atomically by every security-lifecycle event (the six-event blacklist seam + the breach flag; ADR-P243). Both minting surfaces stamp the CURRENT value into the tv claim; the resource layer exact-matches it (a MISSING tv reads as 0 — the pre-rung token back-compat). The same-second residual of the access_revoked_before cutoff''s floored strict-< comparison closes by construction.';

ALTER TABLE gst.settlement_allocation
    ADD COLUMN IF NOT EXISTS request_hash VARCHAR(64);

COMMENT ON COLUMN gst.settlement_allocation.request_hash
    IS 'P243 (v1.2.82): the idempotency payload fingerprint — sha256 of the canonicalised mutable request fields (allocation_type, amount, payment_date, payment_reference, reverses_allocation_id). An identical replay answers the original row; a CHANGED payload answers the typed 400 idempotency_payload_mismatch (never the stale row''s success; ValidationError maps to HTTP 400, the P252 prose alignment). Pre-rung rows carry NULL and answer unchanged (the honest back-compat: the fingerprint compares only when both sides carry one).';

CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_reverses
    ON gst.settlement_allocation (reverses_allocation_id)
    WHERE reverses_allocation_id IS NOT NULL;

COMMENT ON INDEX gst.uq_settlement_allocation_reverses
    IS 'P243 (v1.2.82): the correction chain''s own DB backstop — ONE replacement row per reverses_allocation_id (report _18_4''s execution proof landed two REFUND rows against one POSTED target). The P242 one-active precedent''s exact shape; the service seam converts the genuine race''s unique violation to the typed allocation_already_reversed refusal.';

CREATE OR REPLACE FUNCTION core.release_expired_uen_claims()
RETURNS integer
SECURITY DEFINER
SET search_path = pg_catalog, core
LANGUAGE plpgsql
AS $$
DECLARE
    v_row       RECORD;
    v_released  integer := 0;
BEGIN
    FOR v_row IN
        SELECT id, org_id, uen FROM core.uen_claim
        WHERE status = 'PENDING' AND expires_at < NOW()
        FOR UPDATE SKIP LOCKED
    LOOP
        UPDATE core.uen_claim
           SET status = 'EXPIRED', released_at = NOW()
         WHERE id = v_row.id
           AND status = 'PENDING';
        IF NOT FOUND THEN
            CONTINUE;
        END IF;
        UPDATE core.organisation
           SET uen = NULL
         WHERE id = v_row.org_id AND uen = v_row.uen;
        v_released := v_released + 1;
    END LOOP;
    RETURN v_released;
END;
$$;

COMMENT ON FUNCTION core.release_expired_uen_claims()
    IS 'P240 (v1.2.79) + P243 (v1.2.82): the lazy expiry sweeper — FOR UPDATE SKIP LOCKED on the candidate SELECT (a concurrent sweeper SKIPS the locked rows instead of double-processing them) + the AND status = ''PENDING'' guard on the UPDATE (the exact-once release). P241: called at the WRITE seams only (the read path computes expiry read-only — the P144 doctrine).';

CREATE OR REPLACE FUNCTION journal.enforce_min_two_lines()
RETURNS trigger AS $$
DECLARE
    v_count  integer;
    v_total  numeric;
BEGIN
    SELECT count(*), coalesce(sum(base_debit), 0)
      INTO v_count, v_total
      FROM journal.line
     WHERE entry_id = NEW.id;
    IF v_count < 2 OR v_total <= 0 THEN
        RAISE EXCEPTION
            'journal.entry % is not a journal entry: % line(s), Σbase_debit = % — an entry carries at least two lines and a non-zero total (P243, the service''s own ≥2-line contract made DDL; the header-only and all-zero shapes are permanent statutory debris otherwise — immutable rows that consumed a gap-free entry_number).',
            NEW.id, v_count, v_total;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_journal_entry_min_lines ON journal.entry;
CREATE CONSTRAINT TRIGGER trg_journal_entry_min_lines
    AFTER INSERT ON journal.entry
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION journal.enforce_min_two_lines();

COMMENT ON FUNCTION journal.enforce_min_two_lines()
    IS 'P243 (v1.2.82): the min-lines DB backstop — a deferred constraint trigger (the lines land in the same transaction, the check fires at commit): COUNT(lines) >= 2 AND Σbase_debit > 0. The service/serializer gates keep their typed 400s; this closes the direct-SQL class (report _18_4''s T9/T10 execution proofs).';

DO $$
BEGIN
    RAISE NOTICE '§P243: token_version epoch + settlement fingerprint/backstop + UEN sweeper concurrency + journal min-lines landed (v1.2.82 — the census HOLDS 45/150)';
END $$;


-- ─────────────────────────────────────────────────────────────────────────────
-- P244. The schema-rung ledger rung (v1.2.83 — the five 2026-12-18
-- external audit reports' LSG16-M08 arm 2 / LSG18-M09 arm 2 rows,
-- validated and remediated per docs/REMEDIATION_PLAN_2026-12-18_P244.md).
-- The durable migration ledger a held-volume host reads at boot: which
-- rungs THIS volume carries, the checksum of the file that applied them,
-- and the provenance label. The env-parameterized apply-runner landed
-- at P243; THIS rung lands the ledger it lacked. The census MOVES
-- 45/150 → 46/151 (the register's fourth object move).
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS core.schema_rung_history (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    version     VARCHAR(20)  NOT NULL,
    applied_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    checksum    VARCHAR(64)  NOT NULL,
    applied_by  VARCHAR(100) NOT NULL DEFAULT 'fresh-boot',
    -- one row per rung (the UNIQUE), the identity PK keeps the
    -- arrival order queryable (id ASC = the apply order — the
    -- held-volume upgrade proof's own evidence trail).
    CONSTRAINT uq_schema_rung_version UNIQUE (version)
);

COMMENT ON TABLE core.schema_rung_history IS
    'P244 (v1.2.83): the durable migration ledger — one row per applied rung, the version/checksum/provenance record a held-volume host reads at boot (the E111 drift gate compares the ledger''s MAX(version) against the schema file''s header). The runtime role is SELECT-only (the ledger is written exclusively by the superuser apply path — the append-only evidence doctrine); the fresh-boot seed carries the FRESH-BOOT checksum sentinel, the apply script''s stamp overwrites the row with the live file hash.';

ALTER TABLE core.schema_rung_history ENABLE ROW LEVEL SECURITY;

-- the runtime role witnesses the ledger but never forges it: the
-- §17b convention for a GLOBAL (non-org) metadata table — SELECT
-- granted, the write kinds explicitly REVOKED (the apply path is
-- exclusively the superuser's).
GRANT SELECT ON core.schema_rung_history TO ledgersg_app;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON core.schema_rung_history
    FROM ledgersg_app;

DROP POLICY IF EXISTS schema_rung_history_select
    ON core.schema_rung_history;
CREATE POLICY schema_rung_history_select ON core.schema_rung_history
    FOR SELECT
    TO ledgersg_app
    USING (true);

-- the fresh-boot seed: the file's OWN header rung lands with the
-- sentinel checksum (the apply script family stamps the live hash —
-- a static SQL file cannot hash itself; the E111 gate accepts BOTH
-- forms: the sentinel proves the rung landed, the hash proves the
-- apply path ran).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.83', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

DO $$
BEGIN
    RAISE NOTICE '§P244: the schema_rung_history ledger landed (v1.2.83 — the census MOVES 45/150 → 46/151)';
END $$;


-- ─────────────────────────────────────────────────────────────────────────────
-- P245. The settlement cash/GL linkage rung (v1.2.84 — the 2026-12-18
-- audit reports' LSG16-M03/M03/LSG18-M03 cash half, validated and
-- remediated per docs/REMEDIATION_PLAN_2026-12-18_P245.md). The
-- linked-evidence family: the DB proof that money moved. The census
-- HOLDS 46/151 (columns + partial unique indexes move neither the
-- table count nor the policy count — the P243 precedent).
-- ─────────────────────────────────────────────────────────────────────────────

ALTER TABLE gst.settlement_allocation
    ADD COLUMN IF NOT EXISTS linked_payment_id UUID
        REFERENCES banking.payment(id),
    ADD COLUMN IF NOT EXISTS linked_bank_transaction_id UUID
        REFERENCES banking.bank_transaction(id),
    ADD COLUMN IF NOT EXISTS linked_journal_entry_id UUID
        REFERENCES journal.entry(id),
    ADD COLUMN IF NOT EXISTS linked_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS linked_by VARCHAR(100);

-- the duplicate-cash-reuse backstops (the P242 one-active
-- precedent): one cash object backs at most ONE live allocation —
-- the REVERSED rows keep their historical links (the append-only
-- evidence), a replacement links fresh evidence.
-- P245 (v1.2.84): the append-only trigger's evidence-linkage
-- carve-out — the linked_* family (the cash evidence attachment)
-- may UPDATE on an UNCHANGED row; the declared figures stay frozen
-- (the audit's own distinction: the linkage is evidence, never a
-- mutation of the amounts/dates/references). [P265 note: the
-- carve-out narrows to ATTACH-ONCE in the v1.2.89 rung at the tail
-- of this file — the LAST-occurrence discipline; this historical
-- section stays verbatim.]
CREATE OR REPLACE FUNCTION gst.enforce_allocation_append_only()
RETURNS trigger AS $$
DECLARE
    v_target_status  TEXT;
    v_target_return   UUID;
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION
            'gst.settlement_allocation % is append-only — settlement evidence is immutable (P239): DELETE never applies; a mistaken allocation is REVERSED by a correction row (reverses_allocation_id), never erased.',
            OLD.id;
    ELSIF TG_OP = 'UPDATE' THEN
        -- P245: the cash-evidence linkage carve-out — the status
        -- UNCHANGED and the ONLY drift is the linked_* family (the
        -- evidence attachment: the DB proof that money moved, never
        -- a rewrite of the declared figures).
        IF OLD.status = NEW.status
           AND to_jsonb(OLD) - 'linked_payment_id'
                        - 'linked_bank_transaction_id'
                        - 'linked_journal_entry_id' - 'linked_at'
                        - 'linked_by' - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'linked_payment_id'
                            - 'linked_bank_transaction_id'
                            - 'linked_journal_entry_id' - 'linked_at'
                            - 'linked_by' - 'updated_at'
        THEN
            RETURN NEW;
        END IF;
        IF NOT (OLD.status = 'POSTED' AND NEW.status = 'REVERSED') THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — the ONLY legal mutations are the POSTED to REVERSED correction flip (P239) and the P245 cash-evidence linkage (the status-unchanged linked_* attachment); REVERSED is terminal and a POSTED row''s figures are immutable.',
                OLD.id;
        END IF;
        IF to_jsonb(OLD) - 'status' - 'updated_at'
           IS DISTINCT FROM to_jsonb(NEW) - 'status' - 'updated_at'
        THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — a column beside status/updated_at drifted (P239: the correction flip is the sole figure mutation; the P245 linkage rides its own carve-out); amounts, dates and references never rewrite.',
                OLD.id;
        END IF;
        RETURN NEW;
    ELSE  -- INSERT
        IF NEW.reverses_allocation_id IS NOT NULL THEN
            SELECT status, return_id
              INTO v_target_status, v_target_return
              FROM gst.settlement_allocation
             WHERE id = NEW.reverses_allocation_id;
            IF NOT FOUND OR v_target_status <> 'POSTED' OR v_target_return <> NEW.return_id THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation INSERT refused — the reverses target % must be a POSTED row on the SAME return (P239: the wrong-return and double-reversal forgeries refuse at the source).',
                    NEW.reverses_allocation_id;
            END IF;
        END IF;
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_settlement_allocation_append_only ON gst.settlement_allocation;
CREATE TRIGGER trg_settlement_allocation_append_only
    BEFORE INSERT OR UPDATE OR DELETE ON gst.settlement_allocation
    FOR EACH ROW EXECUTE FUNCTION gst.enforce_allocation_append_only();
CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_payment
    ON gst.settlement_allocation(linked_payment_id)
    WHERE linked_payment_id IS NOT NULL AND status <> 'REVERSED';
CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_bank_txn
    ON gst.settlement_allocation(linked_bank_transaction_id)
    WHERE linked_bank_transaction_id IS NOT NULL
      AND status <> 'REVERSED';
CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_journal
    ON gst.settlement_allocation(linked_journal_entry_id)
    WHERE linked_journal_entry_id IS NOT NULL
      AND status <> 'REVERSED';

COMMENT ON COLUMN gst.settlement_allocation.linked_payment_id IS
    'P245 (v1.2.84): the M03 cash-evidence link — the org-scoped banking.payment (or bank_transaction / journal_entry beside it) that proves money moved for THIS allocation. The at-most-one CHECK + the three partial uniques enforce the single-evidence discipline and the duplicate-cash-reuse refusal (a REVERSED row keeps its historical link; a replacement links fresh evidence). The DECLARED_SETTLED vs CASH_RECONCILED split rides the position read: the linked sums beside the declared sums.';


-- the v1.2.84 fresh-boot seed (the ledger family's convention: each
-- rung's block seeds its own row)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'chk_settlement_cash_one_evidence'
    ) THEN
        ALTER TABLE gst.settlement_allocation
            ADD CONSTRAINT chk_settlement_cash_one_evidence
            CHECK (num_nonnulls(linked_payment_id,
                                linked_bank_transaction_id,
                                linked_journal_entry_id) <= 1);
    END IF;
END $$;

INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.84', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

DO $$
BEGIN
    RAISE NOTICE '§P245: the settlement cash/GL linkage landed (v1.2.84 — the census HOLDS 46/151)';
END $$;


-- P258 (report 5's LSG21-H04 / report 2's composite-key ask): the
-- DB-level settlement backstop — the evidence FKs become ORG-SCOPED
-- composites (the audits' "tenant-composite evidence keys": the
-- service layer validates org match, but the direct-SQL boundary
-- did not — an org-A payment could back org-B's allocation). The
-- single-column FKs the ADD COLUMNs minted are dropped and the
-- composite pair (org_id, linked_*) replaces them; the parents
-- carry the UNIQUE (org_id, id) the composite reference needs (a
-- no-op on parents whose id is already the PK — the composite
-- exists for the FK's org-scope, not a uniqueness change).
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_payment_org_id'
                   AND conrelid = 'banking.payment'::regclass) THEN
        ALTER TABLE banking.payment ADD CONSTRAINT uq_payment_org_id
            UNIQUE (org_id, id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_bank_txn_org_id'
                   AND conrelid = 'banking.bank_transaction'::regclass) THEN
        ALTER TABLE banking.bank_transaction ADD CONSTRAINT uq_bank_txn_org_id
            UNIQUE (org_id, id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_journal_entry_org_id'
                   AND conrelid = 'journal.entry'::regclass) THEN
        ALTER TABLE journal.entry ADD CONSTRAINT uq_journal_entry_org_id
            UNIQUE (org_id, id);
    END IF;
END $$;
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_linked_payment_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_payment_composite_fkey
    FOREIGN KEY (org_id, linked_payment_id)
    REFERENCES banking.payment(org_id, id);
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_linked_bank_transaction_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_bank_txn_composite_fkey
    FOREIGN KEY (org_id, linked_bank_transaction_id)
    REFERENCES banking.bank_transaction(org_id, id);
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_linked_journal_entry_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_journal_composite_fkey
    FOREIGN KEY (org_id, linked_journal_entry_id)
    REFERENCES journal.entry(org_id, id);


-- ─────────────────────────────────────────────────────────────────────────────
-- P236. The journal-invariant backstop rung (v1.2.77 — the four
-- 2026-12-17 independent audit reports reconciled + the session-477
-- fresh-eyes pass, validated at source + live DB; THREE pieces, all
-- trigger-body additions — the census HOLDS at 42/141: no tables, no
-- columns, no policies; constraints and trigger bodies move neither
-- count).
-- (a) journal.validate_balance gains TWO arms (LSG11-M02/LSG15-M02,
--     both DB-executed reproductions in the reports): the per-line
--     base-vs-transaction consistency (base = round(transaction x
--     rate, 4) — the one-sided-transaction forgery with balanced
--     zero base columns previously COMMITted) and the per-currency
--     transaction balance (every NON-BASE currency group balances in
--     its own currency; the base group is exempt — the P96 FX
--     rounding line is one-sided there BY DESIGN).
-- (b) journal.enforce_period_date_window (LSG11-M03/LSG15-M03): the
--     BEFORE INSERT OR UPDATE backstop tying entry_date to the
--     referenced fiscal period's [start_date, end_date] window (the
--     service's own auto-detect predicate, DB-enforced — the
--     P234/P235 service-gates-plus-DB-backstop doctrine).
-- (c) journal.force_posting_txid (LSG11-L01): the BEFORE INSERT
--     coercion — posting_txid is ALWAYS the actual posting
--     transaction id; a client-supplied forged lineage value never
--     persists. The honest DEFAULT's value is byte-identical; the
--     v1.2.69 backfill sentinel 0 becomes a BACKFILL-ONLY artifact
--     (an INSERT-carried 0 is coerced; upgraded legacy rows keep
--     theirs — the rung's UPDATE path is untouched, the §11c
--     immutability trigger still guards every UPDATE).
-- File-truth riders: the END banner re-pins (it had drifted to
-- v1.2.75 while the top banner read v1.2.76 — LSG14-M08/LSG15-L01)
-- and the \set ON_ERROR_STOP on header (LSG11-L05: a plain `psql -f`
-- previously continued past the PG-version guard's failure).
-- The gates: tests/security/test_journal_db_invariants_p236.py (the
-- b1/b2/b3 probe families + the controls + the redesigned P226
-- sentinel row) + tests/invariants/test_reporting_base_basis_p236.py
-- (the B1 base-column basis, riding the same rung's report).
-- Live-database application (the §13 ladder discipline): the
-- canonical bodies live in §10d/§10d-ext-a/§10d-ext-b; this rung
-- re-applies them on upgrade (a fresh load executes the canonical
-- bodies then this rung — identical text, the p227 ladder-order
-- lesson: an older rung never re-defines what a newer rung
-- rewrites).
-- ─────────────────────────────────────────────────────────────────────────────
CREATE OR REPLACE FUNCTION journal.validate_balance(
    p_entry_id UUID
)
RETURNS BOOLEAN
LANGUAGE plpgsql
AS $$
DECLARE
    v_total_debit   NUMERIC(19,4);
    v_total_credit  NUMERIC(19,4);
    v_diff          NUMERIC(19,4);
    v_bad_line      RECORD;
    v_bad_group     RECORD;
    v_base_currency CHAR(3);
BEGIN
    SELECT COALESCE(SUM(base_debit), 0),
           COALESCE(SUM(base_credit), 0)
    INTO v_total_debit, v_total_credit
    FROM journal.line
    WHERE entry_id = p_entry_id;

    v_diff := ABS(v_total_debit - v_total_credit);

    IF v_diff <> 0 THEN
        RAISE EXCEPTION 'Journal entry % is UNBALANCED. Debit=%, Credit=%, Diff=%',
            p_entry_id, v_total_debit, v_total_credit, v_diff;
    END IF;

    FOR v_bad_line IN
        SELECT line_number, currency, debit, credit, exchange_rate,
               base_debit, base_credit
        FROM journal.line
        WHERE entry_id = p_entry_id
          AND (base_debit <> round(debit * exchange_rate, 4)
               OR base_credit <> round(credit * exchange_rate, 4))
    LOOP
        RAISE EXCEPTION
            'Journal entry % line % (%): the base columns disagree with the transaction columns — base must equal round(transaction x rate, 4) (base_debit=% vs %, base_credit=% vs %).',
            p_entry_id, v_bad_line.line_number, v_bad_line.currency,
            v_bad_line.base_debit, round(v_bad_line.debit * v_bad_line.exchange_rate, 4),
            v_bad_line.base_credit, round(v_bad_line.credit * v_bad_line.exchange_rate, 4);
    END LOOP;

    SELECT o.base_currency INTO v_base_currency
    FROM core.organisation o
    JOIN journal.entry e ON e.org_id = o.id
    WHERE e.id = p_entry_id;

    FOR v_bad_group IN
        SELECT currency, SUM(debit) AS d, SUM(credit) AS c
        FROM journal.line
        WHERE entry_id = p_entry_id
          AND currency <> v_base_currency
        GROUP BY currency
        HAVING SUM(debit) <> SUM(credit)
    LOOP
        RAISE EXCEPTION
            'Journal entry % is UNBALANCED in % — the transaction columns must balance within the entry per currency (debit=%, credit=%).',
            p_entry_id, v_bad_group.currency, v_bad_group.d, v_bad_group.c;
    END LOOP;

    RETURN TRUE;
END;
$$;

CREATE OR REPLACE FUNCTION journal.enforce_period_date_window()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_start DATE;
    v_end   DATE;
BEGIN
    SELECT start_date, end_date INTO v_start, v_end
    FROM core.fiscal_period
    WHERE id = NEW.fiscal_period_id;

    IF v_start IS NULL THEN
        RAISE EXCEPTION
            'Journal entry % references a fiscal period that does not exist (%).',
            NEW.id, NEW.fiscal_period_id;
    END IF;

    IF NEW.entry_date < v_start OR NEW.entry_date > v_end THEN
        RAISE EXCEPTION
            'Journal entry % is dated % but its fiscal period runs % to % — the entry date must lie inside the referenced fiscal period''s window.',
            NEW.id, NEW.entry_date, v_start, v_end;
    END IF;

    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION journal.force_posting_txid()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.posting_txid := txid_current();
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_journal_entry_period_window ON journal.entry;
CREATE TRIGGER trg_journal_entry_period_window
    BEFORE INSERT OR UPDATE ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.enforce_period_date_window();

DROP TRIGGER IF EXISTS trg_journal_entry_txid_force ON journal.entry;
CREATE TRIGGER trg_journal_entry_txid_force
    BEFORE INSERT ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.force_posting_txid();


-- ─────────────────────────────────────────────────────────────────────────────
-- P235. The tombstone-backstop rung (v1.2.76 — the session-475
-- fresh-eyes audit over the P234 changes, validated at source + live
-- DB; ONE piece: the immutability trigger widens its terminality to the
-- EXPIRED tombstone; the census HOLDS at 42/141: no new tables, no
-- policies, no constraints — a trigger body moves no count).
-- (a) The tombstone DB-level terminality (the W3 finding): the §11e
--     body guarded FILED/AMENDED only — any UPDATE on an EXPIRED
--     tombstone passed every arm (the service gates were the only
--     defense), and a direct DELETE erased the revision history the
--     retirement code doctrine preserves. The DELETE arm
--     guard widens to ('FILED','AMENDED','EXPIRED') with the
--     own message, and a new UPDATE arm refuses
--     OLD.status = 'EXPIRED' outright: the retired row never
--     recomputes, never extends, never files, never declares, never
--     pays. The retirement write itself is untouched (it lands while
--     OLD.status is still DRAFT/COMPUTED/REVIEWED — the guard reads
--     OLD, never NEW); the successor F7 mint is an INSERT; the
--     supersession stamp never touches EXPIRED sources (its own
--     status filter). Verified: every EXPIRED test fixture is an
--     INSERT (one occurrence repo-wide) — the widening is safe by
--     construction.
-- Consumer-visible: pay_return refuses an EXPIRED row typed
-- (return_expired_unpayable, naming the FILED record as the pay
-- seam); declare_incidental_exempt refuses an EXPIRED row typed
-- (return_expired_undeclarable, before the pool check). The gates:
-- tests/security/test_tombstone_backstop_p235.py +
-- tests/gst/test_tombstone_seams_p235.py.
-- ─────────────────────────────────────────────────────────────────────────────
-- (a) the immutability trigger EXPIRED terminality (the full
-- function is CREATE OR REPLACE — §11e above carries the same body;
-- this re-application upgrades a live host without a reload).
CREATE OR REPLACE FUNCTION gst.prevent_filed_return_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.status = 'EXPIRED' AND pg_trigger_depth() <= 1 THEN
            RAISE EXCEPTION
                'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it cannot be deleted — the tombstone preserves the revision history (the successor F7 is the live request for the period).';
        END IF;
        IF OLD.status IN ('FILED', 'AMENDED') AND pg_trigger_depth() <= 1 THEN
            -- P282 (v1.2.96): the AUTHORISED PURGE — the sole
            -- deletion path past the statutory record's permanence
            -- (past the five-year retention floor, not on legal
            -- hold, the purge command's session setting; the audit
            -- row rides the command).
            -- P285/E3 (v1.2.97): the GUC's own gate — the carve-out
            -- now requires the RETENTION ROLE alongside the setting
            -- (the GUC is settable by any session; only the
            -- provisioned operator role holds the grant), and the
            -- floor comparison rides the Singapore civil date
            -- ((now() AT TIME ZONE 'Asia/Singapore')::date — the
            -- app.sgt_date() shape), never the DB timezone's
            -- now()::date.
            IF current_setting('app.retention_purge', true) = 'authorised'
               AND pg_has_role(session_user, 'ledgersg_retention', 'member')
               AND OLD.legal_hold = FALSE
               AND OLD.retention_until IS NOT NULL
               AND OLD.retention_until <= (now() AT TIME ZONE 'Asia/Singapore')::date
            THEN
                RETURN OLD;
            END IF;
            RAISE EXCEPTION
                'A % gst.return row is the statutory record of what was filed with IRAS; it cannot be deleted (corrections go through the amendment flow; the sole exception is the authorised post-floor purge — P282).', OLD.status;
        END IF;
        RETURN OLD;
    END IF;

    IF OLD.status = 'EXPIRED' THEN
        RAISE EXCEPTION
            'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it is terminal and never mutates — the successor F7 is the live request for the period.';
    END IF;

    IF OLD.status IN ('FILED', 'AMENDED') THEN
        -- P282 (v1.2.96): the retention METADATA arm — the derived
        -- stamp + the legal hold are NEVER statutory evidence (the
        -- stamp is computed; the hold is the owner's administrative
        -- flag). An UPDATE that changes only these (+ updated_at)
        -- passes before the evidence comparisons below: the hold's
        -- own toggle path + the rung's own back-fill.
        IF (to_jsonb(OLD) - 'retention_until' - 'legal_hold' - 'updated_at')
            IS NOT DISTINCT FROM
           (to_jsonb(NEW) - 'retention_until' - 'legal_hold' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        IF OLD.status = 'FILED'
           AND NEW.status = 'AMENDED'
           AND (to_jsonb(OLD) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        IF OLD.paid_at IS NULL
           AND (to_jsonb(OLD) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        -- P232 (v1.2.74): the AMENDED-row evidence append —
        -- APPEND-ONLY, enforced at the DB level (the P119 doctrine:
        -- a rewrite is refused): the notes string may only GROW (a
        -- LITERAL prefix append — P233/v1.2.75: the prefix test is
        -- left()/IS NOT DISTINCT FROM, never a LIKE pattern; a
        -- wildcard character inside the historical notes must not
        -- open a rewrite window, and the NULL→text introduction is
        -- sanctioned by the explicit zero-length-prefix argument,
        -- the zero-notes shape of the service stamp) and the
        -- declaration may only GAIN entries (JSONB containment —
        -- the old object must stay whole inside the new one); a
        -- NULL pair stays NULL (an introduction is refused). The
        -- service stamp (the supersession evidence) is the shape
        -- this sanctions.
        IF OLD.status = 'AMENDED'
           AND NEW.status = 'AMENDED'
           AND left(NEW.notes, length(COALESCE(OLD.notes, '')))
               IS NOT DISTINCT FROM COALESCE(OLD.notes, '')
           AND (
               (OLD.filing_declaration IS NULL AND NEW.filing_declaration IS NULL)
               OR (
                   OLD.filing_declaration IS NOT NULL
                   AND OLD.filing_declaration <@ NEW.filing_declaration
               )
           )
           AND (to_jsonb(OLD) - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION
            'A % gst.return row is the statutory record; only the amendment transition (FILED to AMENDED + the notes trail), the one-shot payment recording, or the append-only AMENDED-row evidence (P232) may touch it.', OLD.status;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_gst_return_statutory_immutable ON gst.return;
CREATE TRIGGER trg_gst_return_statutory_immutable
    BEFORE UPDATE OR DELETE ON gst.return
    FOR EACH ROW EXECUTE FUNCTION gst.prevent_filed_return_mutation();


-- ─────────────────────────────────────────────────────────────────────────────
-- P233. The terminality-and-truth rung (v1.2.75 — the session-471
-- fresh-eyes audit over the P232 changes, validated at source;
-- ONE piece: the evidence-append clause hardens from the LIKE
-- prefix test to the LITERAL prefix test; the census HOLDS at 42/141: no
-- new tables, no policies, no constraints — a trigger body moves no count).
-- (a) The LIKE escape hatch, closed: the v1.2.74 clause tested the
--     append-only notes shape with a LIKE prefix PATTERN (the
--     historical notes concatenated with a % wildcard — a wildcard
--     character (% or _) inside the HISTORICAL notes (operator
--     override text lands in notes at filing) acted as a pattern
--     wildcard, so a REWRITE of the wildcard region passed (the
--     literal tail still matched after the forged text). The
--     literal prefix test —
--     left(NEW.notes, length(COALESCE(OLD.notes, '')))
--         IS NOT DISTINCT FROM COALESCE(OLD.notes, '')
--     — refuses any rewrite whatever the historical region carries;
--     the NULL→text introduction stays sanctioned (the zero-length
--     prefix — the zero-notes shape of the service stamp; previously
--     a '%' pattern accident, now an explicit argument). The JSONB
--     containment half is untouched (sound by inspection).
-- Consumer-visible: the force-recompute resurrection of the EXPIRED
-- tombstone refused (the generate_f5 immutable family); the F8
-- degenerate segment refused typed (f8_degenerate_segment); the
-- create-f8 race answers with the winner; the declaration/schedule
-- gate locks. The gates: tests/gst/test_expired_terminality_p233.py
-- + test_f8_segment_repairs_p233.py.
-- ─────────────────────────────────────────────────────────────────────────────
-- (a) the immutability trigger evidence-append clause — P233
--     (v1.2.75): the trigger re-application site moved FORWARD to
--     the P235 rung above (the EXPIRED-terminality widening landed
--     there; the §11e canonical body + the re-application of the
--     LATEST rung stay code-identical — the p228 invariant). A live
--     host upgrades via scripts/apply_p235_rung.py; a fresh load
--     executes §11e then the P235 rung — both carry the widened
--     body (the p228 identical-bodies row pins the sync).


-- ─────────────────────────────────────────────────────────────────────────────
-- P232. The F8-creation-route rung (v1.2.74 — the register head statutory
-- item LSG9-M04 + the P231-regression repairs, validated at source session
-- 469; the trigger evidence-append clause + the status-CHECK widening +
-- the fresh-install FK dedup; the census HOLDS at 42/141: no new tables, no
-- new policies — constraints and trigger bodies move neither count).
-- (a) The immutability trigger gains its THIRD sanctioned write: an AMENDED
--     gst."return" row may receive the append-only supersession
--     evidence (notes + the amendments array of the declaration, status
--     unchanged) when a later F7 supersedes it — the same
--     evidence-append class the P151/M-02 clause sanctions for the
--     FILED→AMENDED transition. Pre-P232: the amend-then-F7
--     lifecycle filing died as an unhandled 500 (the trigger
--     refused the AMENDED→AMENDED evidence append; the ADR-P231
--     assumption "the source is FILED at stamp time" never covered
--     the P158 amend-first flow).
-- (b) The status CHECK widens with 'EXPIRED' — the F7 request
--     tombstone (IRAS: an unfiled request is deleted after its
--     14-day window; the tombstone preserves the revision history
--     the statutory-record doctrine demands — never a DELETE). The
--     partial unique uq_gst_return_f7_active is untouched: EXPIRED
--     is outside its ACTIVE set by construction, so a retired
--     request successor mints cleanly.
-- (c) The CREATE TABLE source_return_id drops the inline
--     REFERENCES — the named DO-block FK below (v1.2.73,
--     fk_gst_return_source_return, ON DELETE SET NULL) is the sole
--     constraint (pre-P232 a fresh install landed a duplicate
--     auto-named NO-ACTION FK beside the named one; upgraded hosts
--     carried only the named one — fresh vs upgraded diverged).
-- Consumer-visible: the public POST returns/create-f8/ route (the
-- step-up-gated deregistration journey); file_return refuses an
-- undeclared F8 (typed retained_assets_undeclared); a schedule
-- mutation voids the standing declaration; request_f7 retires an
-- expired request and mints the successor (revision N+1, a fresh
-- window); extend_f7_deadline refuses a past date. The gates:
-- tests/gst/test_f8_creation_route_p232.py + test_f7_repairs_p232.py.
-- ─────────────────────────────────────────────────────────────────────────────
-- (a) the immutability trigger evidence-append clause — P233
--     (v1.2.75): the trigger re-application site moved FORWARD to
--     the P233 rung above (the literal-prefix hardening landed
--     there; the §11e canonical body + the re-application of the
--     LATEST rung stay code-identical — the p228 invariant). A
--     live host upgrades via scripts/apply_p233_rung.py; a fresh
--     load executes §11e then the P233 rung — both carry the
--     hardened body (the p228 identical-bodies row pins the sync).
-- (b) the status CHECK widening (the live name return_status_check;
-- idempotent by the drop-first shape)
ALTER TABLE gst."return" DROP CONSTRAINT IF EXISTS return_status_check;
ALTER TABLE gst."return"
    ADD CONSTRAINT return_status_check
    CHECK (status IN ('DRAFT', 'COMPUTED', 'REVIEWED', 'FILED', 'AMENDED', 'EXPIRED'));

-- (c) the fresh-install FK dedup: drop the auto-named inline FK if a
-- pre-P232 fresh load created it (upgraded hosts never had it)
ALTER TABLE gst."return"
    DROP CONSTRAINT IF EXISTS return_source_return_id_fkey;


-- ─────────────────────────────────────────────────────────────────────────────
-- P231. The F7 supersession rung (v1.2.73 — the register's first statutory
-- redesign; LSG9-M03, validated at source session 467; ADDITIVE columns +
-- ONE constraint swap; the census HOLDS at 42/141: no new tables, no new
-- policies — columns and indexes move neither count; the design record:
-- docs/ADR-P231-F7-supersession.md).
-- (a) The lineage triple on gst."return": source_return_id (the FILED
--     record this F7 corrects — an F5, F7 or F8, the period's latest
--     filing, myTax's own lineage truth; the successor-owned link keeps
--     the statutory source row immutable post-filing), requested_at
--     (the request clock's anchor — the IRAS 14-day expiry runs from
--     the REQUEST, never the row's created_at), revision_no (the
--     period's F7 amendment sequence, 1-based, stamped under the
--     source row lock — the successive-supersession identity).
-- (b) The unique-constraint SPLIT: the table-level UNIQUE(org_id,
--     return_type, period_start, period_end) — the auto-named
--     return_org_id_return_type_period_start_period_end_key — is
--     DROPPED and replaced by the two partial uniques (the fresh-load
--     shape at the CREATE TABLE): uq_gst_return_f5_f8_period (the
--     old semantics for F5/F8 byte-for-byte) + uq_gst_return_f7_active
--     (ONE ACTIVE F7 per period, unlimited historical — F5→F7→F7
--     produces distinct linked records). No existing data can violate
--     either partial (both are strictly more permissive than the
--     dropped constraint).
-- (c) The FK on source_return_id is added idempotently (the DO-block
--     guard) — a self-reference; ON DELETE SET NULL mirrors the
--     model's own on_delete (a source row's deletion never cascades
--     into the correction's lineage record).
-- Idempotence: ADD COLUMN IF NOT EXISTS, DROP CONSTRAINT IF EXISTS,
-- CREATE UNIQUE INDEX IF NOT EXISTS, and the guarded ADD CONSTRAINT
-- are all natively idempotent; the rung re-applies to BOTH live
-- databases via scripts/apply_p231_rung.py (the apply_p229
-- precedent).
-- The gates: tests/gst/test_f7_supersession_p231.py (the statutory
-- family) + tests/security/test_seam_hardening_p231.py (the
-- hardening family).
-- ─────────────────────────────────────────────────────────────────────────────
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS source_return_id UUID;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS requested_at TIMESTAMPTZ;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS revision_no INTEGER;

ALTER TABLE gst."return"
    DROP CONSTRAINT IF EXISTS return_org_id_return_type_period_start_period_end_key;

CREATE UNIQUE INDEX IF NOT EXISTS uq_gst_return_f5_f8_period
    ON gst."return" (org_id, return_type, period_start, period_end)
    WHERE return_type IN ('F5', 'F8');
CREATE UNIQUE INDEX IF NOT EXISTS uq_gst_return_f7_active
    ON gst."return" (org_id, period_start, period_end)
    WHERE return_type = 'F7' AND status IN ('DRAFT', 'COMPUTED', 'REVIEWED');

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'fk_gst_return_source_return'
          AND conrelid = 'gst."return"'::regclass
    ) THEN
        ALTER TABLE gst."return"
            ADD CONSTRAINT fk_gst_return_source_return
            FOREIGN KEY (source_return_id)
            REFERENCES gst."return"(id)
            ON DELETE SET NULL;
    END IF;
END $$;


-- ============================================================================
-- VERSION CHANGELOG
-- ============================================================================

-- v1.2.109 (2026-12-31) — the P336 rung (per docs/REMEDIATION_PLAN_2026-12-31_P336.md §1 Wave C, the five new independent
-- reports' schema-side rows): the email_outbox kind CHECK widens by MFA_ENABLED / MFA_PASSKEY_ADDED; the audit schema's default
-- privileges hand future tables SELECT only (INSERT revoked); gst.prevent_filed_return_mutation's FILED→AMENDED arm carries the
-- P232 append-only conditions; core.claim_webauthn_credential resolves the live row first; gst."return".computed_boxes_snapshot
-- is immutable outside the compute (new trigger trg_return_snapshot_immutable); the 1.2.90/1.2.91 ledger rows are stamped
-- fresh-boot. Census-neutral — the census HOLDS 48/158. Applier: scripts/apply_p336_rung.py.

-- v1.2.108 (2026-12-30) — the P332 posture rung (per docs/REMEDIATION_PLAN_2026-12-30_P332.md §1 B, the 2026-12-29 audit report 4's S-1 + S-5, both validated live: ZERO violating rows for chk_igds_evidence on either live database; both audit writers SECURITY DEFINER): core.organisation.chk_igds_evidence — shipped NOT VALID by the P221 grandfathering — is VALIDATED (the pre-existing rows are finally checked; a violating row refuses the rung loudly); the dead table-level INSERT grant of ledgersg_app on audit.event_log is REVOKED (the append-only guarantee no longer depends on RLS policy state). The same revision lands the P332 populated-database GUARD at the file head (r4's S-4 — the P330 incident's own class): a load over a database that already carries the LedgerSG schemas REFUSES unless -v ledgersg_force_reload=1 (a load-time psql guard, no database object). A constraint-validation move and an ACL move are census-blind — the census HOLDS 48/158.
-- v1.2.107 (2026-12-30) — the P331 audit auth-shape vocabulary rung (per docs/REMEDIATION_PLAN_2026-12-30_P331.md §1 A, the 2026-12-29 audit report 4's L-06 lifecycle gap, validated live: the chk_event_log_action CHECK vocabulary has carried RECOVERY_CODE_USED since the MFA rungs while audit.append_event's OWN auth-shape whitelist — the SECURITY DEFINER writer's core.app_user branch — lagged it, so the service layer's emission was refused 42501 and dropped on the fail-open leg: a burned recovery code, the one MFA login lane that left no evidence, stayed unevidenced. The rung re-creates audit.append_event with the word joined to the auth-shape whitelist (the p240/p241/p249/p274 precedent: a vocabulary extension is a function-body rung); the MFA service's consume path emits the row on the default non-critical leg. A function-body move changes neither the object nor the policy count — the census HOLDS 48/158.
-- v1.2.106 (2026-12-29) — the P325 statutory-retention classification rung (per docs/REMEDIATION_PLAN_2026-12-29_P325.md §1 Wave C, the 2026-12-28 audit report 5's L-4 row, validated live: 18 org FKs still CASCADE — the five STATUTORY-EVIDENCE tables move to RESTRICT: core.consent_record [the PDPA consent evidence], core.pdpa_breach_log [the breach assessment records], core.filing_break_glass [the break-glass audit trail], core.uen_claim [the UEN identity-claim evidence], gst.reminder_delivery [the statutory reminder delivery log]; the thirteen cascade-intended config/workspace tables keep the cascade by the documented classification — banking.bank_account, coa.account, core.document_sequence, core.email_invitation, core.exchange_rate, core.fiscal_period, core.fiscal_year, core.organisation_setting, core.role, core.user_organisation, gst.organisation_peppol_settings, gst.tax_code, invoicing.contact — the intended org-teardown shape, and the downstream NO ACTION web [journal.line → coa.account, journal.entry → the fiscal pair] already refuses the deletion for any org with history, so the cascade lane is the EMPTY-org lane only; the ORM PROTECT mirrors land on the five models the same rung). Five FK-action moves change neither the object nor the policy count — the census HOLDS 48/158.
-- v1.2.105 (2026-12-29) — the P324 filing-evidence integrity rung (per docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave A, the 2026-12-28 audit report 5's N-2: the filing declaration's computed_snapshot/overrides/snapshot_sha256 were built from the row the review already overwrote — the statutory evidence recorded REVIEWED figures as "computed" and hashed the wrong baseline). The rung adds the two nullable JSONB evidence columns the fix rides: gst."return".computed_boxes_snapshot (the immutable full-21-box snapshot persisted AT THE COMPUTE, before any review override writes the row) + gst."return".review_evidence (the per-box review-stage override records — box, computed, reviewed, reviewer, reason, at — the r5 audit's own demanded shape). NULL = a pre-rung row (honestly: no compute-time snapshot exists; the declaration falls back to the row-at-filing read with the snapshot_source disclosure — the P151 NULL-declaration tolerance doctrine). Two ADD COLUMNs move neither the object nor the policy count — the census HOLDS 48/158.
-- v1.2.104 (2026-12-27) — the P318 fresh-boot ledger-seed rung (per docs/REMEDIATION_PLAN_2026-12-27_P318.md §1 D: the 2026-12-27 audit report 3's L-01 — the block commented "the v1.2.102 fresh-boot seed" INSERTed 1.2.103, so a fresh boot's rung ledger skipped the 1.2.102 row entirely while an upgraded volume carried it; the E111 numeric-tuple gate was silent either way — the MAX matched the header — but the ledger's own per-rung history was wrong, and the populated-parity drill's schema_rungs comparison would flag it beyond the 102→103 chain). The rung inserts the 1.2.102 FRESH-BOOT row in its own convention block ahead of the 1.2.103 row. A seed-row insert moves neither the object nor the policy count — the census HOLDS 48/158.
-- v1.2.103 (2026-12-27) — the P312 statutory-evidence org-FK RESTRICT rung (per docs/REMEDIATION_PLAN_2026-12-27_P312.md §1 Wave C: gst.threshold_snapshot + banking.bank_transaction org FKs move CASCADE -> RESTRICT — the ADR-P182 turnover evidence and the imported bank-feed evidence; an org with statutory rows refuses deletion, the p286/p294 precedents; the FK-action move is census-blind, the census HOLDS 48/158).
-- v1.2.102 (2026-12-26) — the P310 apportionment-posting rung (per docs/REMEDIATION_PLAN_2026-12-26_P310.md §1 Wave C, the 2026-12-26 audit reports 4/5's H-02/H-03 row, r4 verified live: the F5 apportionment grows Box 7 by the apportioned residual while the GL never re-classes it — the ledger's 1600 misses the apportioned amount exactly, r4's live exhibit 180 vs 264.60); journal.entry.source_type gains 'GST_APPORTIONMENT' — the honest provenance for the filing seam's statutory adjustment entry (Dr 1600 / Cr the residual pool's expense accounts pro-rata, largest-remainder to the exact total; the amendment seam posts its reversal). The CHECK move changes neither the object nor the policy count — the census HOLDS 48/158 (the p294/p295 precedent: an FK/CHECK action move is census-blind).
-- v1.2.101 (2026-12-23) — the P295 recovery-completion rung (per docs/REMEDIATION_PLAN_2026-12-23_P295.md §1 Wave D: the retention-purge recovery row RETENTION_PURGE_RECOVERED carried idempotency ONLY at the application layer — the _recovery_row_claimed check-then-emit guard whose own docstring names the residual "both racers check before either commits"; the register carried the row since P289 with the note "needs its own rung; the duplicate is benign"); the PARTIAL unique index on the completion link ((new_data ->> completes)) WHERE action = RETENTION_PURGE_RECOVERED closes the residual at the DB layer — the same layer that owns every other immutability guarantee on audit.event_log; the emit side catches the unique violation as the already-claimed idempotent outcome (the losing racer of the documented window); the dirty-volume doctrine applies (the rung counts existing duplicates first — 0 creates the index; more answers the duplicate-evidence NOTICE and skips: never deletes a statutory audit row to land a constraint). The census HOLDS 48 objects / 158 policies (an index moves no table, no policy).
-- v1.2.100 (2026-12-23) — the P294 payment-retention rung (per docs/REMEDIATION_PLAN_2026-12-23_P294.md §1 Wave D: banking.payment org FK CASCADE → RESTRICT — report 5 L-01 OPEN half, re-validated at HEAD 4da9efce (the journal.entry twin went RESTRICT at v1.2.98/P286-D3, the banking half stayed); the statutory payment record (IRAS: payment records kept at least 5 years) never reads as org-delete-cascadable; NO code path deletes organisations (verified: zero Organisation-delete sites — the lifecycle is soft-deactivate), so the rung closes the dormant risk exactly the way v1.2.98 closed the GL twin; the §13 rung carries the orphan NOT VALID fallback — a dirty volume never deletes a statutory row to land the constraint). The census HOLDS 48 objects / 158 policies (an FK action move adds no table, no policy).
-- v1.2.99 (2026-12-22) — the P288 recovery-audit rung (per docs/REMEDIATION_PLAN_2026-12-22_P288.md §1 Wave A9: the --verify recovery arm's own action word RETENTION_PURGE_RECOVERED joins chk_event_log_action — the P287 two-phase purge's resumable-publish recovery was an UNAUDITED privileged mutation (ephemeral stdout was its only record — the P126 doctrine violated); every completed recovery now lands its own CRITICAL audit row anchored on the organisation the original purge row carries, with the emit and the filesystem publish riding ONE transaction — an audit outage prevents the publish, a publish failure rolls the emit back). The census HOLDS 48 objects / 158 policies (a CHECK-constraint word moves no table, no policy).
-- v1.2.98 (2026-12-22) — the P286 registered-rung wave (per docs/REMEDIATION_PLAN_2026-12-22_P286.md: the six auth-table DELETE REVOKEs — totp_device, totp_recovery_code, webauthn_credential, webauthn_challenge, password_reset_token, email_verification_token — closing report 5's H-04 extension as a least-privilege REVOKE, no code path deletes them; the one-default partial unique index uq_user_organisation_one_default (user_id) WHERE is_default — report 4's F-M01 schema half, the P285/C3 demotion made structural; journal.entry's org FK CASCADE → RESTRICT — report 5's registered L-01, the immutable GL never reads as org-delete-cascadable, the no-delete trigger stays belt-and-braces). The census HOLDS 48 objects / 158 policies (a REVOKE, an index, and an FK action move no pg_policies rows).
-- v1.2.97 (2026-12-22) — the P285 RLS purge rung (reports 5's M-01/M-02 + 6's H03, per docs/REMEDIATION_PLAN_2026-12-22_P285.md: the coverage DELETE policy rls_delete_invoicenow_coverage — the app role's rebuild sweep becomes REAL under FORCE RLS while a manual declaration stays append-only to the serving role; the three AUTHORISED-PURGE guards gain the ledgersg_retention role gate alongside the app.retention_purge GUC + the floor/hold checks on every child guard + the SGT civil date basis, never now()::date; the ledgersg_retention operator role is provisioned with narrow DELETE grants on the retention families). The census MOVES 48 objects / 157 → 158 policies (ONE DELETE policy).
-- v1.2.96 (2026-12-21) — the P282 retention-floor rung (report 2's LSG26-M05, the ledger families' own retention policy: gst."return" gains retention_until DATE (DERIVED by trg_return_retention_floor — period_end + 5 years, never writable) + legal_hold BOOLEAN NOT NULL DEFAULT FALSE (the owner's hold); the floor trigger refuses a raw DELETE of the FILED statutory record — the pre-filing lifecycle (DRAFT/COMPUTED/REVIEWED) is the app's own, the carve-out (app.retention_purge = 'authorised') is the authorised purge's path, the legal hold blocks even a past-floor purge). The census HOLDS 48 objects / 157 policies (two columns + a trigger move no table, no policy).
-- v1.2.95 (2026-12-21) — the P281 component-composition rung (report 2's LSG26-M03 FIRST fix shape: the coverage document gains the eight per-family amount columns component_{sr,zr,es,os}_{net,gst} NUMERIC(19,4) NULL — the composition preserved for the operator's resolution; the unified identity scan writes them through the build's own desired/diff machinery). The census HOLDS 48 objects / 157 policies (eight columns on an existing table add no table, no policy).
-- v1.2.94 (2026-12-21) — the P280 review-marker rung (the classification honesty, report 2's LSG26-M03: the supply_type CHECK widens to the six-value vocabulary — the four real classes + MIXED_REVIEW_REQUIRED + UNKNOWN_REVIEW_REQUIRED; ck_coverage_gst_only_standard admits MIXED_REVIEW_REQUIRED as a GST-carrying class — the mixed document's SR component is real GST). The census HOLDS 48 objects / 157 policies (two CHECK replacements move no table, no policy).
-- v1.2.93 (2026-12-21) — the P279 supersession rung (the manual declaration's controlled correction, report 2's LSG26-H06: the coverage document gains declaration_status ACTIVE|SUPERSEDED + the supersedes_declaration_id chain + the reason/at/by columns; the P264 unique key narrows to ACTIVE rows; the manual-evidence guard's THIRD carve-out — the one-shot supersession flip, every other column frozen). The census HOLDS 48 objects / 157 policies (columns + a constraint replacement + a trigger-body swap move no table, no policy).
-- v1.2.92 (2026-12-21) — the P278 retention rung (the statutory evidence chain's hardening, report 2's LSG26-M05: TEN FKs flip ON DELETE CASCADE → ON DELETE RESTRICT — gst."return"(org_id), invoicing.document(org_id), gst.peppol_transmission_log(org_id, document_id), gst.retained_asset(org_id, return_id), gst.settlement_allocation(org_id, return_id), gst.invoicenow_coverage_document(org_id, gst_return_id) — an org with live statutory records refuses deletion, the IRAS five-year retention doctrine; the archived-org path is the honest cessation). The census HOLDS 48 objects / 157 policies (a constraint DROP/ADD moves no table, no policy).
-- v1.2.91 (2026-12-20) — the P275 BUILD-side rung (the registered two-way model's landing: the coverage row's persisted content_checksum + build_version columns + the manual-evidence ONE-SHOT upgrade carve-out in the guard trigger). The census HOLDS 48 objects / 157 policies.
-- v1.2.90 (2026-12-20) — the P274 attribution-freeze rung (the eight independent audit reports' DB-01/M01 family: the allocation trigger's linked_at/linked_by tuple is immutable once ANY linked_* FK is attached) + the ordered audit default-org resolution. The census HOLDS 48 objects / 157 policies.
-- v1.2.89 (2026-12-20) — the P265 standing-register rung (the
-- standing-register closure, per
-- docs/REMEDIATION_PLAN_2026-12-20_P265.md): the
-- enforce_allocation_append_only linkage carve-out narrows to
-- ATTACH-ONCE — each linked_* column may fill from NULL exactly
-- once (the fresh P245 cash-evidence attachment) or hold still; a
-- re-point (value → a DIFFERENT value) and an unlink (value → NULL)
-- refuse at the DB (R14 M04's residual — the twin of the service
-- seam's cash_evidence_already_linked typed refusal; the
-- correction row [REVERSED + replacement] is the sole remedy, the
-- P239 doctrine). TRIGGER-BODY-ONLY: the census HOLDS 48/157 (a
-- CREATE OR REPLACE FUNCTION moves no table, no policy).

-- v1.2.88 (2026-12-19) — the P264 PR-merge rung (the PR1 + PR-2/PR3
-- validated merge, per docs/REMEDIATION_PLAN_2026-12-19_P264.md):
-- §P264a the coverage provenance (gst.invoicenow_coverage_document.
-- is_manual + the backfill + the ck_coverage_exclusion_has_reason +
-- the ck_coverage_gst_only_standard CHECKs + the
-- coverage_guard_manual_evidence immutability trigger) and §P264b
-- the bank import identity (the two partial unique indexes
-- uq_bank_txn_external_identity + uq_bank_txn_reference_identity —
-- two namespaces, org_id included). The census HOLDS 48/157 (an
-- ADD COLUMN, two CHECKs, a function, a trigger and two indexes
-- add no tables, no policies).

-- v1.2.87 (2026-12-18) — the P253 TOTP future-window availability rung
-- (the session-509 independent sweep's REGISTERED hygiene tail, per
-- docs/REMEDIATION_PLAN_2026-12-18_P253.md; report 4's LSG18-L06a):
-- ADD COLUMN ONLY — core.totp_device.skipped_window_start, the
-- ONE-SHOT availability exception's state. A +1 (future-skew)
-- acceptance pins the anti-replay counter above the current window
-- (the RFC-6238 ±1 skew window the login/step-up arms accept), which
-- refused the legitimate holder's CURRENT-window code for up to ~30 s
-- (the audit's availability nit). The fix: the future-jump acceptance
-- stamps the skipped window's start; the skipped window's own code
-- verifies EXACTLY once (the _replay_refused exception clears the
-- stamp at its acceptance — the same window's code cannot verify
-- twice); the stamp self-expires across the window roll; the +1 code's
-- own replay still meets the pin equality and refuses. The census
-- HOLDS 48/157 (the P214 app-tier doctrine: an ADD COLUMN adds no
-- table, no policy, no audit-covered object).
-- v1.2.86 (2026-12-18) — the P251 logout access-token scoping rung
-- (the register's last design row, per
-- docs/REMEDIATION_PLAN_2026-12-18_P251.md; the audit family: the
-- five 2026-12-18 reports' "access token survives logout" rows —
-- LSG18-M01 et al): the sid-keyed session revocation artifact —
-- core.session_revoke, one row per logged-out session LINEAGE (the
-- P149 sid claim, minted once per login and preserved by the refresh
-- rotation; every access token in the lineage carries it). Logout
-- writes the row; the resource layer refuses the lineage's access
-- tokens (the typed 401 access_revoked, beside the P243 tv epoch
-- check); the rotation refuses a revoked-lineage refresh token.
-- THE CENSUS MOVES 47/154 → 48/157 (one new core table + its three
-- RLS policies).
-- v1.2.85 (2026-12-18) — the P249 GST InvoiceNow coverage ledger rung
-- (audit 1's LSG16-H03 High, per
-- docs/REMEDIATION_PLAN_2026-12-18_P249.md): the distinct compliance
-- ledger — gst.invoicenow_coverage_document (BOTH directions, Peppol
-- and non-Peppol, the earlier-of deadline, the computed-at-read
-- status, the never-submitted coverage). THE CENSUS MOVES 46/151 →
-- 47/154 (one new gst table + its three RLS policies).
-- v1.2.84 (2026-12-18) — the P245 settlement cash/GL linkage rung
-- (the audit reports' LSG16-M03/M03/LSG18-M03 cash half, per
-- docs/REMEDIATION_PLAN_2026-12-18_P245.md). THE CENSUS HOLDS
-- 46/151 (columns + partial unique indexes move neither count):
-- the linked-evidence column family on gst.settlement_allocation
-- (linked_payment_id / linked_bank_transaction_id /
-- linked_journal_entry_id + the at-most-one CHECK + the three
-- duplicate-reuse partial uniques) + the link_cash_evidence service
-- seam (the org/currency/reuse/refusal family) + the position
-- read's cash arm (DECLARED_SETTLED vs PARTIAL_CASH_LINKED vs
-- CASH_RECONCILED + the unlinked residue + the unmatched-cash
-- figure). Gates: tests/gst/test_settlement_cash_linkage_p245.py.
-- v1.2.83 (2026-12-18) — the P244 schema-rung ledger rung (the P243
-- register's two self-contained rows: docs/REMEDIATION_PLAN_2026-12-18_P244.md).
-- THE CENSUS MOVES 45/150 -> 46/151: the NEW core.schema_rung_history
-- migration ledger (reports _18_1#LSG16-M08 arm 2 / _18_5#LSG18-M09
-- arm 2 — the durable version/checksum/provenance record a
-- held-volume host reads at boot: the five-column table with the
-- UNIQUE version + the identity-PK arrival order, the ONE §17b
-- SELECT policy [GRANT SELECT + the explicit REVOKE of the write
-- kinds + ENABLE RLS — the global-table shape], the fresh-boot
-- FRESH-BOOT sentinel seed, the apply-path stamp family
-- [scripts/apply_p244_rung.py + scripts/_stamp_schema_rung.py])
-- + the E111 rung-drift boot check (the ledger's MAX(version) vs
-- the schema file's header) + the F7 correction boundary batch
-- (the five-year window, the typed f7_correction_window_expired).
-- Gates: tests/security/test_schema_rung_history_p244.py (10 rows).
-- v1.2.82 (2026-12-18) — the P243 five-report validation rung (the
-- 2026-12-18 external audit round's validated rows: the token_version
-- epoch column on core.app_user (the same-second cutoff + refresh
-- mint-span races), the settlement request_hash fingerprint column +
-- the uq_settlement_allocation_reverses partial unique index, the
-- release_expired_uen_claims SKIP LOCKED + status-guard body, and
-- the journal.enforce_min_two_lines deferred constraint trigger). The
-- census HOLDS at 45/150 (no table, no policy — the second
-- census-HOLD rung).
-- v1.2.81 (2026-12-17) — the P242 re-baseline index rider (the audit's RB1:
-- the one-live-record invariant's own DB backstop — the partial unique
-- index uq_filing_break_glass_one_active ON core.filing_break_glass
-- (org_id) WHERE status = 'ACTIVE'; the service seam converts the race's
-- unique violation to the typed break_glass_already_active). Census
-- HOLDS at 45/150 (an index adds neither a table nor a policy).
-- v1.2.80 (2026-12-17) — the P241 sole-filer break-glass record rung
-- (M07-deeper, LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09): the NEW
-- core.filing_break_glass — the explicit, time-limited (7-day window),
-- expiring, audited, independently reviewed emergency grant for the
-- sole-filer strict-four-eyes shape (three org-scoped policies, no
-- DELETE; the four lifecycle vocabulary words; the append_event
-- whitelist member). Census 44/147 → 45/150.
-- v1.2.79 (2026-12-17) — the P240 claim-then-verify UEN lifecycle
-- rung (M06-deeper — the register's next row: LSG11-M04 / LSG13-M04 /
-- LSG14-M04 / LSG15-M08, the four reports' global-UEN-uniqueness
-- finding): the NEW core.uen_claim (the reservation lifecycle's own
-- evidence trail — status PENDING/VERIFIED/EXPIRED/RELEASED/
-- TRANSFERRED, the expires_at time-limited window, the
-- supersedes_claim_id transfer chain) + the NEW
-- core.release_expired_uen_claims() SECURITY DEFINER sweeper (the
-- lazy expiry release: the reservation IS the org row's uen, so the
-- UNIQUE and the neutral duplicate gate keep protecting by
-- construction) + the one-time deactivated-org sweep (LSG11-M04's
-- own live evidence) + THREE org-scoped RLS policies (SELECT/INSERT/
-- UPDATE — NO DELETE, immutable lifecycle evidence) + the audit
-- vocabulary's THREE lifecycle words (UEN_CLAIM_VERIFIED /
-- UEN_CLAIM_TRANSFERRED / UEN_CLAIM_RELEASED at every action-CHECK
-- site) + the append_event whitelist's ('core','uen_claim') — ONE
-- table + THREE policies, the census MOVES 43/144 → 44/147 (the
-- register's second object move).
-- v1.2.78 (2026-12-17) — the P239 settlement-allocation ledger rung
-- (M05-deeper — the register's recommended next row: LSG11-M08 /
-- LSG13-M02 / LSG14-M05 / LSG15-M06, the four reports' one-shot pay
-- seam): the NEW append-only gst.settlement_allocation (idempotency
-- UNIQUE (return_id, idempotency_key), PAYMENT/REFUND directions,
-- POSTED/REVERSED statuses, the reverses_allocation_id
-- controlled-correction link) + the NEW
-- gst.enforce_allocation_append_only trigger (DELETE never applies;
-- UPDATE is the POSTED→REVERSED flip ONLY; the correction INSERT
-- needs a POSTED same-return target) + THREE org-scoped RLS
-- policies (SELECT/INSERT/UPDATE — NO DELETE, append-only) — ONE
-- table + THREE policies, the census MOVES 42/141 → 43/144 (the
-- first object move since P197).
-- v1.2.77 (2026-12-17) — the P236 journal-invariant backstop rung
-- (the four 2026-12-17 independent audit reports reconciled + the
-- session-477 fresh-eyes pass): journal.validate_balance gains the
-- per-line base-vs-transaction consistency arm + the per-currency
-- transaction-balance arm; the NEW journal.enforce_period_date_window
-- trigger ties entry_date to the fiscal period's window; the NEW
-- journal.force_posting_txid trigger coerces the posting lineage at
-- INSERT (the backfill sentinel 0 becomes backfill-only); the END
-- banner re-pins + the ON_ERROR_STOP header — THREE trigger bodies,
-- the census HOLDS at 42/141.
-- v1.2.76 (2026-12-17) — the P235 tombstone-backstop rung (the
-- session-475 fresh-eyes audit over the P234 changes, validated at
-- source + live DB): the immutability trigger EXPIRED terminality
-- — the DELETE guard widens with the tombstone own message
-- + the NEW UPDATE arm refuses OLD.status = 'EXPIRED' outright —
-- ONE piece, the census HOLDS at 42/141 (a trigger body moves no
-- count).
-- v1.2.75 (2026-12-16) — the P233 terminality-and-truth rung (the
-- session-471 fresh-eyes audit over the P232 changes, validated at
-- source): the evidence-append clause hardens from the LIKE prefix
-- test to the LITERAL prefix test — ONE piece, the census HOLDS at 42/141
-- (a trigger body moves no count).
--   (a) the evidence-append clause of gst.prevent_filed_return_mutation:
--       v1.2.74 notes test was a LIKE prefix pattern (the historical
--       notes string concatenated with a % wildcard) — it
--       treated a wildcard character inside the HISTORICAL notes (operator
--       override text lands in notes at filing) as a pattern wildcard — a
--       rewrite of the wildcard region passed. The literal test —
--       left(NEW.notes, length(COALESCE(OLD.notes,''))) IS NOT DISTINCT
--       FROM COALESCE(OLD.notes,'') — refuses any rewrite; the NULL→text
--       introduction stays sanctioned (the zero-length prefix, the service
--       zero-notes shape of the stamp). The P232 rung re-application site
--       moved forward to this rung (the p228 identical-bodies invariant
--       holds: §11e + the LATEST rung, code-identical).
--   Consumer-visible (service-level, this wave): generate_f5 refuses the
--       EXPIRED tombstone (the force-recompute resurrection closed);
--       create_f8_final refuses the degenerate segment typed
--       (f8_degenerate_segment); the create race answers with the winner;
--       the declaration/schedule gate locks (select_for_update).
--       The gates: tests/gst/test_expired_terminality_p233.py +
--       test_f8_segment_repairs_p233.py.

-- v1.2.74 (2026-12-16) — the P232 F8-creation-route rung (the register's
-- head statutory item LSG9-M04 + the P231-regression repairs, validated
-- at source session 469): the trigger's evidence-append clause + the
-- status-CHECK widening + the fresh-install FK dedup (the census HOLDS
-- at 42/141).
--   (a) gst.prevent_filed_return_mutation's THIRD sanctioned write: an
--       AMENDED row may receive the append-only supersession evidence
--       (notes + declaration amendments, status unchanged) — the
--       amend-then-F7 lifecycle's filing lived as an unhandled 500
--       pre-P232 (the ADR-P231 stamp assumption never covered the
--       P158 amend-first flow).
--   (b) gst."return".status gains 'EXPIRED' — the F7 request tombstone
--       (IRAS: an unfiled request is deleted after its 14-day window;
--       the tombstone preserves the revision history — never a DELETE).
--   (c) The CREATE TABLE's source_return_id drops the inline REFERENCES
--       — the v1.2.73 named DO-block FK is the sole constraint (fresh
--       installs previously landed a duplicate auto-named NO-ACTION FK).
-- Consumer-visible: the public POST returns/create-f8/ route (the
-- step-up-gated deregistration journey, scope gst_registration);
-- file_return refuses an undeclared F8 (typed
-- retained_assets_undeclared); a schedule mutation voids the standing
-- declaration; request_f7 retires an expired request and mints the
-- successor; extend_f7_deadline refuses a past date.

-- v1.2.73 (2026-12-16) — the P231 F7-supersession rung (the register's
-- first statutory redesign; LSG9-M03, validated at source session 467):
-- the amendment-request lifecycle's own lineage + the unique-constraint
-- split. THREE ADDITIVE COLUMNS + ONE CONSTRAINT SWAP (the census HOLDS
-- at 42/141).
--   (a) gst."return".source_return_id / requested_at / revision_no —
--       the F7's lineage triple: the corrected record (an F5/F7/F8),
--       the request clock's anchor (the IRAS 14-day expiry runs from
--       the request), the period's amendment sequence (F5→F7→F7
--       produces distinct linked records).
--   (b) The table-level UNIQUE(org, return_type, period) is replaced
--       by uq_gst_return_f5_f8_period (the old F5/F8 semantics
--       exactly) + uq_gst_return_f7_active (one ACTIVE F7 per period,
--       unlimited historical — the successive-supersession contract).
-- Consumer-visible: request_f7 mints a SUCCESSOR after a terminal F7
-- (never reuses the FILED UUID); filing an F7 marks its source
-- AMENDED (the amend_return shape, same transaction); file_return
-- refuses an expired request (typed f7_request_expired — day 14
-- files, day 15 refuses) with the IRAS-officer extension seam
-- (extend-f7-deadline); the detail serializer exposes the lineage
-- triple (read-only). The design record: ADR-P231-F7-supersession.

-- v1.2.72 (2026-12-16) — the P229 register-retirement rung (the session
-- 463 findings, validated at source + on the live DBs): the
-- access-revocation cutoff column + the §15 reference-grant
-- revocations. ONE ADDITIVE COLUMN + GRANT EDITS (the census HOLDS
-- at 42/141).
--   (a) core.app_user.access_revoked_before (X1) — the resource-layer
--       revocation closes the standing register's V10 (R3 LSG9-L01):
--       the four-event logout-everywhere family now kills the
--       outstanding ACCESS tokens too, not just the refresh
--       rotation; the 401 code is access_revoked, the remedy is the
--       re-login (a token minted in a LATER second than the stamp
--       lives; a same-second mint survives — the sub-second residual,
--       the iat-claims-carry-whole-seconds trade).
--   (b) The four §15 REVOKEs (X2) — LSG10-I04 retired: no DELETE on
--       core.app_user; the three reference tables read-only to the
--       app role. PUBLIC holds nothing on any of the four (pinned
--       by the gate census).
-- No API-surface change beyond the post-event 401 contract; no
-- serializer ever reads or writes the cutoff column (the service
-- layer's stamp seam is the sole writer).

-- v1.2.71 (2026-12-16) — the P228 P227-residuals rung (the session
-- 461 findings, validated at source + on the live DBs):
-- the STORED box-13 out-of-scope column + the twin RC dead-term
-- removal. ONE ADDITIVE COLUMN + FUNCTION-BODY EDITS (the census
-- HOLDS at 42/141).
--   (a) gst."return".box13_out_of_scope (W1) — the compute-side OOS
--       figure, persisted (the P227 V8 read-time derivation was
--       FALSE on legacy pre-P183 rows: the v1.2.49 rung added the
--       basis/variance pair as DEFAULT 0 with no backfill, so a
--       legacy row derived its ENTIRE revenue as out-of-scope; the
--       legacy and computed-pure-OS shapes are stored-identical —
--       only the compute can know, and only if it persists). Legacy
--       rows keep DEFAULT 0; the serializer reads the stored value.
--   (b) gst.compute_f5_return — the INSERT gains box13_out_of_scope
--       (v_box13_out_of_scope, the figure the P227 ordering fix
--       already computes) + the five dead `(v_box1 - v_rc_value)`
--       apportionment terms REMOVED (W3 — the RC deemed-supply joins
--       Box 1 AFTER the apportionment block; the dead subtraction
--       was always 0 and the pre-RC reading is the explicit P145
--       N1-excluded intent; numerically identity-preserving).
-- The gates: tests/gst/test_oos_stored_disclosure_p228.py,
-- tests/invariants/test_twin_rc_exclusion_p228.py, and the p148
-- family (the rate-50 RC parity row holds through the edit).

-- v1.2.70 (2026-12-16) — the P227 fresh-eyes-audit rung (this
-- session's own findings, validated at source + on the live DBs):
-- the fresh-load seal-clobber fix + the posting_txid immutability
-- arm + the compute_f5_return OOS truth. FUNCTION-BODY ONLY (no new
-- tables/columns/constraints/policies — the census HOLDS at 42/141).
--   (a) §11c journal.prevent_mutation — the posting_txid guard (V2):
--       a NON-NULL posting_txid may never change (the NULL-allowance
--       arm keeps the v1.2.69 backfill NULL -> sentinel 0 legal on a
--       fresh load). An app-role re-stamp
--       (UPDATE journal.entry SET posting_txid = txid_current() in
--       the same transaction as a line INSERT) previously defeated
--       the v1.2.69 seal — the identity column was NOT in the
--       immutability guard list (a tamper-resistance regression vs
--       the v1.2.68 clock seal, which guarded posted_at).
--   (b) gst.compute_f5_return — the OOS SELECT INTO moves ABOVE the
--       variance assignment (V3: the pre-v1.2.70 order computed
--       v_box13_gl_variance while v_box13_out_of_scope was still its
--       := 0 initializer — the OOS subtraction was dead code and the
--       stored variance read OOS revenue as UNEXPLAINED, the exact
--       LSG10-L03 false positive on the twin side) and the
--       tc.is_output filter drops from the OOS sum (V4: the Python
--       compute's document-side definition is the one truth).
--   (c) the v1.2.68 rung block's seal_line_insert + trigger DDL
--       REMOVED (V1 — the CRITICAL fresh-load find): the newest-first
--       changelog ladder executed the older rung's clock-seal
--       definition LAST on a fresh top-to-bottom load, silently
--       clobbering the v1.2.69 txid seal (reproduced on a scratch
--       load: exit 0, census 42/141, 0 PUBLIC-EXECUTE definers — and
--       the DEFEATED clock body). The canonical definition lives in
--       the v1.2.69 block alone. The ladder-ordering lesson: an
--       older rung must NEVER define an object a newer rung
--       rewrites.
-- Live-database application (the §13 ladder discipline — the P226
-- twin precedent: the canonical bodies live in §11c + the
-- compute_f5_return definition; re-apply BOTH on upgrade):
--   v1.2.69  -> apply v1.2.70 (P227 — re-run the §11c
--               journal.prevent_mutation body (CREATE OR REPLACE)
--               + the gst.compute_f5_return body (CREATE OR
--               REPLACE) on BOTH databases; the (c) edit is
--               file-order only — the live DBs already carry the
--               txid seal via the incremental path).
-- The gates: tests/security/test_schema_ladder_order_p227.py +
-- tests/security/test_posting_txid_immutability_p227.py + the
-- p148 twin rows (the pin flip + the pure-OS + mis-coded rows).

-- v1.2.69 (2026-12-16) — the P226 P224-doctrine-completion rung (the
-- 2026-12-16 audit reports 1+2: LSG9-M01/LSG9-M02 + LSG10-M02/LSG10-M03,
-- validated live by report 2 and at source this session): the
-- fiscal-year tenancy pair + the period/year pairing + the
-- same-transaction lineage seal (posting_txid) + the definer EXECUTE
-- hygiene (the P220 pattern x7). ADDITIVE + data-inert (the census
-- HOLDS at 42/141 — constraints, columns, triggers and privileges are
-- not policies). The gates:
-- tests/security/test_journal_year_tenancy_seal_p226.py (the N1/N2/N4/N5
-- probes + the controls) + tests/security/test_definer_privileges_p226.py
-- (the definer census).
--   (a) core.fiscal_year      UNIQUE (id, org_id) — the composite parent key
--   (b) journal.entry FK (fiscal_year_id, org_id) -> core.fiscal_year
--       (id, org_id) — the entry's year belongs to the entry's org (N1:
--       an org-A entry carrying org B's fiscal year)
--   (c) core.fiscal_period    UNIQUE (id, fiscal_year_id) — the pairing key
--   (d) journal.entry FK (fiscal_period_id, fiscal_year_id) ->
--       core.fiscal_period (id, fiscal_year_id) — the entry's period
--       belongs to the entry's OWN fiscal year (N2: FY2025 declared with
--       a period of another year)
--   (e) journal.entry.posting_txid BIGINT NOT NULL DEFAULT txid_current()
--       — the posting-transaction identity. Legacy rows (an upgraded
--       live DB) backfill to the sentinel 0: never appendable, the
--       correct posture for already-posted entries.
--   (f) journal.seal_line_insert REWRITTEN — a line may only join an
--       entry whose posting_txid EQUALS the current txid_current() (the
--       N4 t0/t1/t2 interleaving + the N5 future-posted_at shapes are
--       refused by IDENTITY, not by a clock; the posted_at comparison
--       is retired — subsumed; the service layer's single-transaction
--       posting — entry + all lines in ONE transaction.atomic() —
--       passes untouched)
--   (g) REVOKE EXECUTE ... FROM PUBLIC on the seven remaining SECURITY
--       DEFINER functions (report 1's LSG9-L01 / report 2's LSG10-L01;
--       each keeps its ledgersg_app grant — the P220 pattern, applied
--       to the family)
DO $$ BEGIN
    ALTER TABLE core.fiscal_year ADD CONSTRAINT uq_fiscal_year_id_org UNIQUE (id, org_id);
EXCEPTION WHEN duplicate_object OR duplicate_table THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE journal.entry ADD CONSTRAINT fk_entry_fiscal_year_org
        FOREIGN KEY (fiscal_year_id, org_id) REFERENCES core.fiscal_year (id, org_id) NOT VALID;
EXCEPTION WHEN duplicate_object OR duplicate_table THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE core.fiscal_period ADD CONSTRAINT uq_fiscal_period_id_year UNIQUE (id, fiscal_year_id);
EXCEPTION WHEN duplicate_object OR duplicate_table THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE journal.entry ADD CONSTRAINT fk_entry_period_year
        FOREIGN KEY (fiscal_period_id, fiscal_year_id) REFERENCES core.fiscal_period (id, fiscal_year_id) NOT VALID;
EXCEPTION WHEN duplicate_object OR duplicate_table THEN NULL; END $$;
ALTER TABLE journal.entry VALIDATE CONSTRAINT fk_entry_fiscal_year_org;
ALTER TABLE journal.entry VALIDATE CONSTRAINT fk_entry_period_year;

-- (e) the posting-transaction identity: new rows stamp txid_current()
-- at INSERT (the DEFAULT); the backfill assigns legacy rows the
-- sentinel 0 (never appendable — the seal refuses any later line; the
-- immutability trigger's guard list is untouched: posting_txid is not
-- a statutory column and the backfill UPDATE changes nothing it
-- guards). NULL (the ADD COLUMN intermediate state) is refused by the
-- NOT NULL constraint.
ALTER TABLE journal.entry ADD COLUMN IF NOT EXISTS posting_txid BIGINT;
UPDATE journal.entry SET posting_txid = 0 WHERE posting_txid IS NULL;
ALTER TABLE journal.entry ALTER COLUMN posting_txid SET NOT NULL;
ALTER TABLE journal.entry ALTER COLUMN posting_txid SET DEFAULT txid_current();

-- (f) the lineage seal: the posting IDENTITY, not a clock. A line may
-- only join an entry in the entry's OWN posting transaction — the
-- entry's posting_txid must equal the current txid_current(). The
-- N4 interleaving (A open at t0, B posts+commits at t1, A appends at
-- t2 — the parent's posted_at is AFTER A's xact_start, so the
-- retired clock comparison admitted it) and the N5 future-posted_at
-- shape (the clock never catches up) are both refused by the IDENTITY
-- mismatch. The legacy sentinel 0 never matches a live xid. The
-- service layer's posting path (entry + lines in ONE transaction)
-- passes: both stamps carry the same xid.
CREATE OR REPLACE FUNCTION journal.seal_line_insert()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_posting_txid BIGINT;
BEGIN
    SELECT e.posting_txid INTO v_posting_txid
      FROM journal.entry e WHERE e.id = NEW.entry_id;
    IF v_posting_txid IS NULL THEN
        -- a never-posted entry (the posting transaction itself will
        -- insert these lines; posted_at is NOT NULL so this arm is the
        -- defensive shape only)
        RETURN NEW;
    END IF;
    IF v_posting_txid <> txid_current() THEN
        RAISE EXCEPTION 'Journal entry % was posted in a different transaction; lines may only be added in the entry''s own posting transaction. Create a reversal entry instead.', NEW.entry_id;
    END IF;
    RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS trg_journal_line_insert_seal ON journal.line;
CREATE TRIGGER trg_journal_line_insert_seal
    BEFORE INSERT ON journal.line
    FOR EACH ROW EXECUTE FUNCTION journal.seal_line_insert();

-- (g) the definer EXECUTE hygiene: the blanket §15 grant leaves the
-- default PUBLIC execute riding under every SECURITY DEFINER function
-- (any role on the cluster could invoke the body AS the owner). The
-- P220 pair closed the resolver; this rung closes the remaining
-- seven. Each keeps (or gains) its explicit ledgersg_app grant — the
-- DISCOVERY this rung shipped: audit.append_event had NEVER carried
-- one (the app-role writer path in
-- apps/core/models/audit_event_log.py rode PUBLIC execute — the
-- revoke alone would have broken the audit writer's direct calls;
-- the explicit grant is the pair's second half, the P220 shape).
-- The schema-loading superuser keeps EXECUTE implicitly as the owner.
REVOKE EXECUTE ON FUNCTION audit.append_event(UUID, TEXT, TEXT, TEXT, UUID, TEXT, TEXT, UUID, JSONB, JSONB, INET, TEXT, TEXT) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION audit.append_event(UUID, TEXT, TEXT, TEXT, UUID, TEXT, TEXT, UUID, JSONB, JSONB, INET, TEXT, TEXT) TO ledgersg_app;
REVOKE EXECUTE ON FUNCTION audit.log_change() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION audit.log_change() TO ledgersg_app;
REVOKE EXECUTE ON FUNCTION core.claim_webauthn_credential(TEXT) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION core.claim_webauthn_credential(TEXT) TO ledgersg_app;
REVOKE EXECUTE ON FUNCTION core.list_organisation_ids(BOOLEAN, BOOLEAN) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION core.list_organisation_ids(BOOLEAN, BOOLEAN) TO ledgersg_app;
REVOKE EXECUTE ON FUNCTION core.list_overdue_breach_org_ids() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION core.list_overdue_breach_org_ids() TO ledgersg_app;
REVOKE EXECUTE ON FUNCTION core.purge_expired_pdpa_tokens(INT) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION core.purge_expired_pdpa_tokens(INT) TO ledgersg_app;
REVOKE EXECUTE ON FUNCTION gst.list_inflight_transmission_pairs() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION gst.list_inflight_transmission_pairs() TO ledgersg_app;

-- v1.2.68 (2026-12-15) — the P224 journal-line tenancy/immutability INSERT
-- rung (report 5 LSG8-M01, validated live session 452): the composite-FK
-- family + the insert seal — the audit's four probes (T8c/T11/T12/T13,
-- reproduced with real COMMITs as ledgersg_app on the live v1.2.67 stack)
-- closed at the database level. ADDITIVE + data-inert (no column changes,
-- no data migration; the census HOLDS at 42/141 — constraints and
-- triggers are not policies). The gate:
-- tests/invariants/test_journal_insert_seal_p224.py (8 rows).
--   (a) journal.entry  UNIQUE (id, org_id)            — the composite parent key
--   (b) journal.line   FK (entry_id, org_id) -> entry — a line's org == its entry's org (T8c)
--   (c) journal.line   FK (account_id, org_id) -> coa.account (id, org_id) — the account belongs to the org (T12)
--   (d) journal.entry FK (fiscal_period_id, org_id) -> core.fiscal_period (id, org_id) — the period belongs to the org (T13, INSERT arm; the P95 UPDATE guard stays)
--   (e) trg_journal_line_insert_seal — BEFORE INSERT on journal.line: the
--       parent entry must have been posted in the CURRENT transaction
--       (posted_at >= tx_start); the append-after-posting path (T11) is
--       refused while the service layer's single-transaction posting
--       (entry + lines INSERTed together, posted_at == tx start) passes.
-- The NOT VALID -> VALIDATE discipline: the constraints land NOT VALID
-- (a legacy row can never abort the rung) then VALIDATE in the same
-- block (a fresh load is clean; a legacy drift surfaces at VALIDATE
-- as a named error instead of a silent bypass).
DO $$ BEGIN
    ALTER TABLE journal.entry ADD CONSTRAINT uq_entry_id_org UNIQUE (id, org_id);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE coa.account ADD CONSTRAINT uq_account_id_org UNIQUE (id, org_id);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE core.fiscal_period ADD CONSTRAINT uq_fiscal_period_id_org UNIQUE (id, org_id);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE journal.line ADD CONSTRAINT fk_line_entry_org
        FOREIGN KEY (entry_id, org_id) REFERENCES journal.entry (id, org_id) NOT VALID;
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE journal.line ADD CONSTRAINT fk_line_account_org
        FOREIGN KEY (account_id, org_id) REFERENCES coa.account (id, org_id) NOT VALID;
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    ALTER TABLE journal.entry ADD CONSTRAINT fk_entry_fiscal_period_org
        FOREIGN KEY (fiscal_period_id, org_id) REFERENCES core.fiscal_period (id, org_id) NOT VALID;
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
ALTER TABLE journal.line   VALIDATE CONSTRAINT fk_line_entry_org;
ALTER TABLE journal.line   VALIDATE CONSTRAINT fk_line_account_org;
ALTER TABLE journal.entry VALIDATE CONSTRAINT fk_entry_fiscal_period_org;

-- (e) the insert seal: P227 — this rung's ORIGINAL body carried the
-- seal here as a clock comparison (posted_at vs the posting
-- transaction's start), and the v1.2.69 rung above REWROTE the same
-- function as the posting_txid IDENTITY seal. On the newest-first
-- changelog ladder a fresh top-to-bottom load executed THIS block's
-- older definition LAST — silently clobbering the v1.2.69 seal with
-- the retired clock body (the P227 CRITICAL find, reproduced on a
-- scratch load: exit 0, census 42/141, 0 PUBLIC-EXECUTE definers —
-- and the DEFEATED seal). The function + trigger DDL now lives in
-- the v1.2.69 block ALONE (its canonical home — the newest body).
-- The ladder-ordering lesson (pinned by
-- tests/security/test_schema_ladder_order_p227.py): an older rung
-- must NEVER define an object a newer rung rewrites.

-- v1.2.67 (2026-12-15) — the P221 IGDS evidence rung (report 3 A3-M05 /
-- report 2 M-03 / the register LSG-04, held since P217): the approval
-- evidence triple on core.organisation (ADD COLUMN ONLY x3 + one CHECK —
-- the census HOLDS at 42/141, the P111/P203 precedent):
-- igds_approval_reference VARCHAR(100) + igds_approval_date DATE +
-- igds_attestation_text VARCHAR(500). The CHECK (NOT VALID — the
-- existing rows are grandfathered, the P134 house shape for additive
-- CHECKs): evidence NULL when the approval is off, the reference
-- present when on. The write surface: the settings PATCH requires the
-- reference + a not-future date when flipping the approval ON; the
-- un-approval clears the triple; the toggle emits the typed critical
-- audit rows (IGDS_APPROVAL_DECLARED / IGDS_APPROVAL_WITHDRAWN, the
-- P126 doctrine); every read surface gains igds_verification =
-- 'declared' (the operator own claim, labelled as such — declared, not
-- IRAS-verified). The gate: tests/core/test_igds_evidence_p221.py
-- (14 rows).
ALTER TABLE core.organisation
    ADD CONSTRAINT chk_igds_evidence
    CHECK (
        (igds_approved = FALSE AND igds_approval_reference IS NULL)
        OR (igds_approved = TRUE AND igds_approval_reference IS NOT NULL)
    ) NOT VALID;

-- v1.2.67a (P222, 2026-12-15 — the external mirror-refresh wave, bug
-- #4's own demanded regression shape): the missing-comma doctrine —
-- after any rung that re-derives the audit vocabulary, diff the LIVE
-- pg_get_constraintdef word list against the file's final block; a
-- word-literal line inside a vocabulary list WITHOUT its trailing
-- comma (another word line following) is the concatenation class
-- (Postgres merges adjacent literals across the newline into one
-- bogus word — invisible to every count-based gate, caught only by
-- execution on a fresh load). The six latent sites this wave closed
-- (the blocks 2-7 tails) + the standing gate
-- tests/security/test_audit_vocab_live_census_p222.py (11 rows).
-- v1.2.67 (2026-12-15) — the P221 IGDS evidence-model rung (report 3
-- A3-M05 / report 2 M-03 / the register LSG-04, held since P217): the
-- approval evidence triple on core.organisation — igds_approval_reference
-- VARCHAR(100) + igds_approval_date DATE + igds_attestation_text
-- VARCHAR(500) + the chk_igds_evidence CHECK (NOT VALID, the existing
-- rows grandfathered: evidence NULL when off, the reference present when
-- on; ADD COLUMN ONLY x3 + one CHECK — the census HOLDS at 42/141, the
-- P111/P203 precedent). The write surface requires the reference + a
-- not-future date when flipping the approval ON (IRAS requires
-- Comptroller approval — an evidence-free self-declaration is exactly
-- the finding); the un-approval clears the triple; the toggle emits
-- the typed critical audit rows; every read surface gains
-- igds_verification = 'declared' (declared, not IRAS-verified). The
-- gate: tests/core/test_igds_evidence_p221.py (14 rows).
-- v1.2.66 (2026-12-15) — the P220 MFA resolver binding + EXECUTE-hygiene
-- rung (report 4 LSG-L02, the row held REGISTERED since P216): the
-- resolver trusted its argument — the WHERE filtered on the SUPPLIED
-- UUID, never consulting app.current_user_id (every live caller
-- happened to pass its own id, but an injection as the app role could
-- enumerate another user's org/role bindings — defence in depth, the
-- report's own framing). The rung: (1) the WHERE gains the GUC-binding
-- arm — a non-NULL app.current_user_id that MISMATCHES the argument
-- answers the EMPTY set (never an error: the empty answer is
-- indistinguishable from "no bindings", no fingerprint text); a NULL
-- GUC (the operator/CLI path with no login context) keeps the argument
-- path (the documented trusted-caller contract). (2) The
-- function-specific EXECUTE pair — REVOKE from PUBLIC, GRANT to
-- ledgersg_app (the blanket §15 grant left PostgreSQL's default PUBLIC
-- execute riding under it; the live DB showed PUBLIC + app + owner all
-- holding EXECUTE). (3) The comment re-worded to the enforced truth
-- (the GUC-matching caller's own bindings — the absolute "foreign
-- returns nothing" claim the argument-trust gap never enforced). The
-- gates: tests/security/test_mfa_resolver_execute_binding_p220.py (8
-- rows — the mismatched-argument truth rows, the matching + NULL-GUC
-- controls, the EXECUTE-posture rows, the schema-file pins). FUNCTION
-- ONLY: no table, no policy, no trigger, no index — the census HOLDS
-- at 42/141 (the P134 role-rung precedent). The callers pass their own
-- actor id everywhere (verified by grep — the consult is called only
-- through enforced_mfa_bindings(user.id)), so NO app-code change rides
-- this rung.

-- v1.2.65 (2026-12-14) — the P211 out-of-band security-notification rung
-- (audit report 1's F-09, the LOW row that waited on the owner's SMTP
-- side through P207/P209/P210 — the AgentMail credentials arrived this
-- session): core.email_outbox.kind's CHECK widens with the three
-- notification kinds — MFA_DEVICE_LOCKED (the TOTP lock + the passkey
-- twin's lock), MFA_DISABLED (the disarm), RECOVERY_CODE_USED (the
-- single-use consume, the body carrying "N codes left"). The dispatch
-- rides the P197 outbox seam (send_via_outbox — queue-in-transaction +
-- best-effort dispatch, the availability doctrine; the bounded-retry
-- drain). CONSTRAINT-WIDENING ONLY: the rung replaces the kind CHECK,
-- adds NO object — the census HOLDS at 42/141. The gates:
-- tests/core/test_security_notifications_p211.py.

ALTER TABLE core.email_outbox DROP CONSTRAINT IF EXISTS email_outbox_kind_check;
ALTER TABLE core.email_outbox
    ADD CONSTRAINT email_outbox_kind_check CHECK (kind IN (
        'VERIFICATION_EMAIL', 'PASSWORD_RESET',
        'INVITATION', 'BREACH_ALERT',
        'FILING_REMINDER', 'INVOICE',
        'MFA_DEVICE_LOCKED', 'MFA_DISABLED',
        'RECOVERY_CODE_USED'));

-- v1.2.64 (2026-12-14) — the P210 global-role seed-idempotence rung
-- (the external API authorization audit's finding 4, validated live on
-- the audit's own substrate: two identical NULL-org Owner rows seeded
-- 11 minutes apart). The §14a system-roles seed becomes the GUARDED
-- form — each of the five global-role INSERTs carries
-- WHERE NOT EXISTS (SELECT 1 FROM core.role WHERE org_id IS NULL AND
-- name = ...) so a re-run of the seed block (the VPS re-bootstrap
-- class) is a no-op instead of silently appending a second
-- Owner/Admin/Accountant/Bookkeeper/Viewer row (Postgres UNIQUE(org,
-- name) treats NULL orgs as DISTINCT — the dedupe the constraint
-- could never make). NO new object: the census HOLDS at 42/141; the
-- rung is DATA-SEED only, nothing applies to an existing DB (the
-- guards live in the file the fresh loads read). The gates:
-- tests/security/test_role_seed_idempotence_p210.py.

-- v1.2.63 (2026-12-14) — the P209 operator-unlock audit word rung
-- (FUNCTION rider + CONSTRAINT rider, audit-2 R9-L2 — the 2026-12-13
-- report Low): the auth-shape action vocabulary gains
-- MFA_DEVICE_OPERATOR_UNLOCK — the mfa_unlock_totp_device management
-- command lands its audit row through the auth
-- shape (entity app_user, entity_id = the acting user — the device
-- row is user-scoped, never org-bearing; the append_event whitelist
-- never takes totp_device as an org source). The CHECK constraint
-- re-derives with the word (the P194 drop+re-add form; the census
-- HOLDS at 42/141 — no new object, the constraint is replaced).
-- The gates: tests/security/test_mfa_operator_unlock_p209.py.

ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P211 (v1.2.65): the recovery-code consume word (the single-
        -- source doctrine).
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word (every action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));

-- v1.2.62 (2026-12-14) — the P207 MFA-policy resolver rung (FUNCTION
-- ONLY, audit 4's R8-H3 — the 2026-12-13 reports' highest remaining
-- finding): core.resolve_enforced_mfa_bindings(p_user_id) — the SECURITY
-- DEFINER resolver the audit's own fix names. The org-policy MFA consult
-- (enforced_mfa_bindings) read core.organisation_setting for the
-- require_mfa_for_roles knob rows; on the auth routes the middleware sets
-- only app.current_user_id (no org GUC), so under the ledgersg_app role
-- the table's generic SELECT policy (org_id = core.current_org_id())
-- returned NO rows — a factor-less past-window listed member was treated
-- as binding-free at login/refresh (the fail-open). The resolver returns
-- only the caller's own accepted org/role binding rows (the triple the
-- refusal already disclosed — no new tenant data; a foreign consult
-- returns nothing), the pinned search_path + STABLE (the append_event M-6a
-- discipline), owned by the schema-loading superuser (the §19 doctrine:
-- SECURITY DEFINER bypasses RLS for its own reads). The RLS policy is
-- untouched (the audit's "do not weaken" row). FUNCTION ONLY — the census
-- HOLDS at 42/141 (the P134 role-rung precedent). The service consult
-- rewires to the function; the app-role HTTP regression (a non-privileged
-- listed role + the expired window, login AND refresh) is the live :8001
-- proof. The gates: tests/security/test_mfa_policy_resolver_p207.py.

-- v1.2.61 (2026-12-13) — the P204 regime-evidence rung (ADD COLUMN
-- ONLY ×5, the P203 forward register's snapshot row): the monthly
-- gst.threshold_snapshot gains the class evidence — registration_regime
-- (the org word), rc_imported_services_value (the RC completed-CY
-- imported read), ovr_b2c_remote_value (the OVR trailing-12-month B2C
-- slice), ovr_global_turnover_declared (the operator declaration,
-- NULL when none), regime_alert_level (the class ladder word). The
-- existing columns keep their domestic meaning for every org; the
-- domestic alert_level column is untouched (zero drift for every
-- existing reader). record_snapshot threads the regime dispatch; the
-- beat sweep unchanged; the two API snapshot bodies gain the five
-- additive keys (the 3.99.11 contract); the quote→invoice conversion
-- carries the quote supply_class (the class-loss rider). The census
-- HOLDS at 42/141. The gates: tests/gst/test_regime_snapshots_p204.py.

-- v1.2.60 (2026-12-13) — the P203 RC/OVR regime rung (ADD COLUMN ONLY
-- ×2, the ADR-P202 execution contract): core.organisation gains
-- gst_registration_regime (the NONE/DOMESTIC/RC/OVR vocabulary — the
-- org's own registration class) and invoicing.document gains
-- supply_class (the STANDARD/IMPORTED_SERVICE/IMPORTED_LVG/
-- REMOTE_SERVICE/LVG vocabulary — the two assessables' flags at the
-- document grain). The RC monitor reads the purchase-side imported
-- classes against the SG$1M 12-month threshold (IRAS e-Tax Guide
-- *GST: Reverse Charge* 10th ed. §10.1.1); the OVR monitor reads
-- the sales-side B2C slice (the §3.2 non-GST-registered SG customer
-- test) against S$100K with the global figure operator-declared; the
-- turnover-status endpoint dispatches on the regime (the 3.99.10
-- additive contract). The F5 box mapping VERIFIED against the 10th
-- ed. §11.1.1 (Box 1/5/14 value, Box 6 output, Box 7 input claim,
-- Box 11 the refund claims) — the compute is UNTOUCHED (P95/A02
-- already renders the RC rows in exactly those boxes). The census
-- HOLDS at 42/141. The gates: tests/core/test_regime_vocabularies_p203.py
-- + tests/gst/test_rc_ovr_regime_p203.py.

-- v1.2.59 (2026-12-13) — the P202 scope-stamped step-up-window rung
-- (ADD-COLUMN-ONLY, report 7's R5-I2): core.app_user gains
-- mfa_step_up_scope — the window key's third member. Both factor
-- arms accept the optional registry-validated scope and stamp it
-- beside the lineage pair; the gate's coverage rule — a window
-- covers its OWN scope plus every NON-stamped scope, and the two
-- crown jewels (filing / role_grants) demand a window stamped for
-- themselves (one fresh code no longer opens every gated seam). A
-- NULL stamp keeps the shared model for ordinary scopes and
-- re-steps-up for the stamped pair — fail-closed, additive,
-- non-breaking. The census HOLDS at 42/141. The gates:
-- tests/security/test_step_up_scope_stamp_p202.py.

-- v1.2.58 (2026-12-13) — the P201 F5↔FILED-F8 cross-type overlap rung
-- (TRIGGER-BODY-ONLY, audits 2026-12-12_6 LSG-M-02 / _3 N-5): the
-- ``gst.enforce_gst_period_overlap`` sibling predicate extends
-- across types — an F5 candidate refuses against F5 siblings of any
-- status AND against FILED/AMENDED F8 siblings (the final return's
-- segment is the statutory record; the P196 control's own shape — an
-- F5 filing over a FILED F8 — is now refused at create, compute,
-- file, and direct SQL). F7s stay exempt (the P153 amendment
-- contract); a LIVE F8 still re-derives (the P196 doctrine). The
-- v1.2.53 comment's extension claim corrected in passing (the §1
-- block loads btree_gist). The census HOLDS at 42/141. The gates:
-- tests/gst/test_f5_f8_overlap_guard_p201.py.

-- v1.2.57 (2026-12-12) — the P198 passkey-arm probe-ladder rung
-- (ADD-COLUMN-ONLY, the M-2 twin — P194's own forward row):
-- core.webauthn_credential gains the three v1.2.54 totp_device
-- ladder columns verbatim (failed_attempts / locked_until /
-- lock_count). The no-ceremony webauthn_required probe charges the
-- user's WHOLE live credential set with the F() + conditional-UPDATE
-- lock (the P146/F-01a doctrine); the escalating window 15 min →
-- 1 h → 24 h keys on the cumulative lock_count; the all-locked
-- probe answers the typed webauthn_locked; the finish gates the
-- PRESENTED locked credential (an unlocked sibling still finishes —
-- the multi-device recovery path); a successful assertion resets the
-- whole live set's ladder. The account lockout counter stays
-- untouched. The census HOLDS at 42/141. The gates:
-- tests/security/test_webauthn_probe_ladder_rung_p198.py.

-- v1.2.56 (2026-12-12) — the P197 generic email-outbox rung
-- (ADD-TABLE-ONLY, the standing register's own row: the census moves
-- 41/137/35 -> 42/141/36 — one table, its four §17b policies, its
-- P133-class trigger): core.email_outbox is the durable TRANSPORT
-- evidence every outbound email kind shares (the kind vocabulary:
-- VERIFICATION_EMAIL / PASSWORD_RESET / INVITATION / BREACH_ALERT /
-- FILING_REMINDER / INVOICE) — the PENDING → claim/lease → SENT
-- lifecycle with the bounded retry and the terminal FAILED, the P186
-- doctrine generalized. gst.reminder_delivery stays the
-- filing-reminder BUSINESS evidence (the dedup triple). org_id NULL
-- is the honest pre-org shape (the P132 name-guarded NULL); the
-- policies carry the P101b auth-namespace OR-arm. NO new vocabulary
-- word — the trigger's own lifecycle rows are the evidence. The
-- gates: tests/core/test_email_outbox_rung_p197.py.

-- v1.2.55 (2026-12-12) — the P195 F8 retained-asset conjunct rung
-- (ADD-COLUMN-ONLY, report 2's H-06):
-- ``gst.retained_asset.acquired_as_going_concern`` — the INCOMING
-- going-concern fact (assets obtained as part of the business assets
-- transferred to the registrant as a going concern from a
-- GST-registered person) JOINING ``input_tax_claimed`` in the $10,000
-- open-market-value test (IRAS "Cancelling GST Registration": the
-- class is the conjunct). DISTINCT from the outgoing
-- ``going_concern_transfer`` exception flag; the MES/A3PL
-- deemed-claimed class rides ``input_tax_claimed`` itself. The census
-- holds at 41/137/35. The gates:
-- tests/gst/test_f8_going_concern_acquisition_p195.py.

-- v1.2.54 (2026-12-12) — the P194 TOTP device-lock ladder rung
-- (ADD-COLUMN-ONLY, report 1's M-3): ``core.totp_device.lock_count`` —
-- the cumulative lock count the service-level escalation keys on
-- (15 min → 1 h → 24 h; the recovery-code reset clears it). The census
-- holds at 41/137/35.

-- v1.2.53 (2026-12-12) — the P193 F5 period-overlap rung (TRIGGER-ONLY,
-- the census UNCHANGED at 41/137/35 — one function + one trigger, no
-- tables, no columns): report 1's H-1 / report 2's H-02 — gst."return"
-- gains the enforce_gst_period_overlap() BEFORE-INSERT/UPDATE backstop
-- (F5-vs-F5 only, closed-interval predicate, the org-row FOR UPDATE
-- serialisation; F7s share the amended F5's window BY DESIGN and F8s
-- are their own type — the predicate never bites across types). The
-- service-level pair ships in the same release:
-- create_return_periods' frequency binding (the org's own
-- gst_filing_frequency is THE pattern — a conflicting body is the
-- typed 400 filing_frequency_conflict) + overlap refusal (the typed
-- 409 overlapping_period), and the generate_f5/file_return
-- filed-overlap gates (the typed 409 overlapping_filed_period). The
-- live application: the idempotent block above (both databases; a
-- v1.2.52 host re-runs it per the §13 ladder). The gates:
-- tests/gst/test_period_overlap_p193.py.

-- v1.2.52 (2026-12-11) — the P189 retained-asset schedule rung
-- (ADDITIVE-ONLY, the second new table of the register era: the
-- census moves 40/133/35 -> 41/137/35 — one table, its four
-- policies, its P133-class trigger, ONE new JSONB column on
-- gst."return"): audit 2's M-08 — gst.retained_asset is the F8's
-- retained-asset schedule (the open market value, the
-- input_tax_claimed historical fact, the going_concern_transfer
-- flag; UNIQUE(return_id, description); the $10,000 test scopes to
-- the CLAIMED class) + gst."return".retained_asset_declaration is
-- the operator's three explicit declarations (the stated total,
-- the explicit ZERO, the going-concern EXCEPTION — the audit's
-- "explicit zero/exception declarations and filing-declaration
-- evidence", the P151 NULL-is-honest shape). The checklist is a
-- READ surface (never_blocks_filing — the reg-28/P111 disclosure
-- doctrine); the platform never computes the output tax (the
-- supply is the operator's Box 1/6 override, the P111 doctrine).
-- The live application: the idempotent block above (both
-- databases). The gates:
-- tests/gst/test_retained_asset_schedule_p189.py.

-- v1.2.51 (2026-12-11) — the P186 filing-reminder outbox rung
-- (ADDITIVE-ONLY, the FIRST new table since P139: the census moves
-- 39/129/34 -> 40/133/35 — one table, its four policies, its
-- P133-class trigger): audit 2's M-05 — gst.reminder_delivery is the
-- durable delivery evidence the stateless dedup never had:
-- UNIQUE(return_id, milestone_day, recipient_email) makes every
-- sweep retry idempotent (a same-day rerun or a post-failure retry
-- dedupes what was already delivered); the claim-first order
-- (INSERT ... ON CONFLICT DO NOTHING -> send -> stamp sent_at) with
-- the 15-minute lease recovers crashed workers; the milestone key is
-- the SET MEMBER (14 / 3 / -1), never the calendar date. The REMINDER_SENT
-- vocabulary word joins every action-CHECK site (the P152 DNC
-- precedent); the append_event entity whitelist gains the
-- org-bearing ('gst', 'reminder_delivery') pair (the P96/P104
-- live-row doctrine). The live application: the idempotent block
-- above (both databases). The gates:
-- tests/gst/test_reminder_outbox_p186.py.

-- v1.2.50 (2026-12-11) — the P185 ceremony-serialization rung
-- (INDEX-ONLY, the census UNCHANGED at 39/129/34): audit 2's
-- M-03 — core.webauthn_challenge gains the partial-unique index
-- uq_webauthn_challenge_live_kind (ONE unconsumed challenge row
-- per (user, kind) — the DDL backstop for the begin paths' new
-- per-user FOR UPDATE lock; the supersede now consumes ALL
-- unconsumed same-kind rows so the index predicate stays
-- IMMUTABLE; an unlocked begin's IntegrityError answers as the
-- typed webauthn_challenge_conflict, never a duplicate-row
-- outcome). The TOTP side rides the existing uq_totp_device_live.
-- The live application: the idempotent CREATE UNIQUE INDEX above
-- (both databases); the begin-path locks + the mfa_reseal_devices
-- command (audit 2's M-02, the reseal completion) ship in the same
-- release. The gates:
-- tests/security/test_mfa_ceremony_serialization_p185.py.

-- v1.2.49 (2026-12-11) — the P183 Box-13 P&L-sourcing rung
-- (ADDITIVE-ONLY, the census UNCHANGED at 39/129/34): audit 2's
-- H-03 + audit 1's AUD-06/M-08, ADR-P183-governed — gst."return"
-- gains box13_document_basis (the pre-P183 document-sum — the
-- disclosed reconciliation basis) and box13_gl_variance (the GL
-- figure minus the document basis — the disclosed divergence,
-- WARNed through the P120 pattern). Box 13's own figure moves to
-- the P&L basis (the GL journal read on REVENUE-typed accounts,
-- base_credit − base_debit, entry_date within the F5 window — the
-- IRAS exclusions ride the COA: the type-7 OTHER_INCOME family and
-- the asset/liability families never feed it); the supply-side
-- boxes are UNCHANGED. The live application: the idempotent ALTER
-- above (both databases); the service layer + the SQL twin ship in
-- the same release. The gates:
-- tests/gst/test_box13_gl_sourcing_p183.py.

-- v1.2.48 (2026-12-11) — the P182 registration-monitor statutory
-- basis rung (ADDITIVE-ONLY, the census UNCHANGED at 39/129/34):
-- audit 2's H-02, the standing register's head, ADR-P182-governed —
-- gst.threshold_snapshot gains statutory_cy_revenue (the completed
-- calendar year's capital-asset-excluded taxable turnover — the
-- strict > S$1m IRAS retrospective test, the CRITICAL driver) and
-- forecast_amount (the operator-declared evidenced forecast that
-- drove the WARNING level — the refusal-to-invent doctrine: the
-- platform never invents the expectation, the operator declares it
-- through the P157 policy key gst_registration_forecast). The
-- rolling_12m_revenue column keeps its own true name (the
-- informational run-rate); threshold_pct is redefined to the
-- statutory calendar-year pct (its own "the retrospective basis"
-- comment stays true — the calendar year IS the retrospective basis
-- now). The live application: the idempotent ALTER above (both
-- databases); the service layer ships in the same release. The
-- gates: tests/gst/test_turnover_monitor_statutory_p182.py.

-- v1.2.47 (2026-12-11) — the P178 Box 13 statutory CHECK rung
-- (CONSTRAINT-ONLY, the census UNCHANGED at 39/129/34): audit 1's
-- M-08 residual leg — the FILED/AMENDED record's Box 13
-- non-negativity pinned at the schema layer. The P146 service gates
-- (the negative-override entry refusal + the filing-boundary
-- refusal) already refuse the negative position at the statutory
-- boundary; the CHECK is the belt-and-braces pin the derived-total
-- CHECK family (chk_box4_total / chk_box8_net / chk_box18_net /
-- chk_box20_total) already embodies: the schema enforces what the
-- service guarantees, so a future regression cannot file a negative
-- Box 13 (IRAS accepts no negative value in Box 13 — the myTax form
-- rejects it). DRAFT/COMPUTED/REVIEWED rows keep the honest negative
-- computed position the filing boundary refuses (the compute path is
-- untouched). The live application: a v1.2.46 host re-runs the
-- DO-block (idempotent, the duplicate_object handler — the P104
-- precedent; apply as the SUPERUSER — the §13 role rule); both live
-- DBs probed first: ZERO negative box13 rows. The gates:
-- tests/security/test_box13_statutory_check_p178.py.

-- v1.2.46 (2026-12-11) — the P177 lister-default footgun rung
-- (FUNCTION-ONLY, the census UNCHANGED at 39/129/34): the F-4
-- forward item, four cycles of proof in the repo's own history —
-- core.list_organisation_ids' p_active_only BOOLEAN DEFAULT TRUE was
-- a trap every new sweep caller had to remember to route around
-- (P174 introduced it; P175 discovered the default had silently
-- narrowed three statutory sweeps and restored the explicit FALSE at
-- the call sites; P176's reminder service had to remember FALSE all
-- over again). The rung flips the default to FALSE: the all-orgs
-- statutory semantics (a deactivation is an operational state, not a
-- data freeze) is the default and the SAFE failure direction — a
-- forgotten argument over-includes (an extra sweep on a deactivated
-- org), never under-includes (a statutory alert silently not firing,
-- the exact death the P174 cycle found). Active-only becomes the
-- explicit opt-in; every call site in the tree already passes its
-- argument explicitly (the peppol trio FALSE, the turnover monitor
-- TRUE+TRUE, the reminder FALSE — behaviour-identical under the
-- flip). The live application: a v1.2.45 host re-runs the CREATE OR
-- REPLACE (idempotent, the §13 ladder; apply as the schema-loading
-- SUPERUSER — the §13 role rule). The gates:
-- tests/security/test_lister_default_rung_p177.py.

-- v1.2.45 (2026-12-10) — the P174 beat-sweep RLS-discovery rung
-- (FUNCTION-ONLY, the census UNCHANGED at 39/129/34): the audit
-- re-validation's live find — six of the eight seeded beat tasks'
-- discovery queries ran outside any tenant_context, so under the
-- documented ledgersg_app serving role (the RLS-proving contained
-- stack) they saw ZERO rows and silently never ran: the statutory
-- s26D breach-clock alert, the IRAS-ack SLA alert, the OVERDUE
-- marking, the Peppol status-poll backstop, the M-07 turnover
-- snapshots, and the seeded transmission-cleanup row (a guaranteed
-- daily no-op whose description inverted the task's own retention
-- doctrine). The fix (the §19 purge precedent): three SECURITY
-- DEFINER discovery functions — core.list_organisation_ids (the org
-- lister, with the turnover sweep's own unregistered filter) ·
-- gst.list_inflight_transmission_pairs (the TRANSMITTING pairs) ·
-- core.list_overdue_breach_org_ids (the s26D orgs) — search_path
-- pinned, EXECUTE granted to the runtime role; every task body
-- keeps its per-org tenant_context loop. The tasks re-wired onto
-- them; the doctrine-contradicting worker comment corrected; the
-- cleanup task's unscoped call becomes the all-orgs sweep (the beat
-- row becomes functional). The pytest superuser connection was the
-- blind spot — the app-role live-DB proof (the P160 two-connection
-- shape) pins the blindness AND the seam. The gates:
-- tests/security/test_beat_rls_discovery_p174.py. A v1.2.44 host
-- re-runs the three CREATE OR REPLACE blocks (idempotent).

-- v1.2.44 (2026-12-12) — the P160 pre-auth MFA read hardening rung
-- (POLICY-ONLY, the census UNCHANGED at 39/129/34): audit 1 L-03
-- SELECT residual — the four token-artifact SELECT policies
-- (totp_device, totp_recovery_code, webauthn_credential,
-- webauthn_challenge) retire the bare `current_org_id() IS NULL`
-- branch; the owner conjunct (`current_user_id() = user_id`) is the
-- only admission, and the pre-auth seams (the login gate device
-- read, the recovery-code fallback, the ceremony begins/finish) set
-- the user GUC inside the read own transaction (the
-- organisation-creation set_config flow precedent). A v1.2.43 host
-- re-runs the four CREATE POLICY blocks (DROP POLICY IF EXISTS +
-- CREATE POLICY — idempotent).

-- v1.2.43 (2026-12-10) — the P158 attributable-RC catalogue rung
-- (DATA-ONLY, the census UNCHANGED at 39/129/34): audit 1's L-07 —
-- the RS-AT system row ("Reverse Charge — Attributable",
-- is_claimable TRUE + is_residual_input_tax FALSE +
-- is_reverse_charge TRUE, Boxes 5/7): the IRAS e-Tax Guide "GST:
-- Reverse Charge Tax on Imported Services" §4.1 direct attribution —
-- imported services directly attributable to the making of taxable
-- supplies claim their input tax IN FULL; the mixed-use RS row keeps
-- the P120 fail-closed residual default (the audit's "Verified
-- (conservative)" direction stands). The full 3-band rate history
-- (9%/8%/7%, the P131 doctrine — the retrospective attribution
-- resolves on historical dates). The FUNCTION-BODY rider of the same
-- rung: the L-08 twin flip — gst.compute_f5_return's purchase-side
-- CASE arms net the buyer's PURCHASE_DEBIT_NOTE (the IRAS "Invoicing
-- Customers" confirmation: a debit note is issued "to a supplier from
-- whom credit is due" and "must show the same details required for
-- credit notes") + the Box-14 RC block gains the document-type sign
-- (the pre-existing PCN-RC divergence between the two truths closes);
-- CREATE OR REPLACE with an UNCHANGED signature (no overload trap).
-- The gates: tests/gst/test_rc_attribution_p158.py +
-- tests/gst/test_purchase_debit_note_p158.py.

-- v1.2.42 (2026-12-09) — the P156 partial-exemption completion rung
-- (COLUMN-ONLY, the census UNCHANGED at 39/129/34): audit 1's M-09 —
-- gst.tax_code.is_reg33_exempt (the P123 ES33/ESN33 split consumed:
-- reg-33 exempt supplies ride the apportionment numerator when the
-- Regulation 35 Test passes, IRAS guide paras 4.1-4.2 + 7.1(d)(i)) +
-- gst."return".reg35_test_satisfied (the para 6.2 flag, the fn-4
-- N1-excluded basis) + gst."return".exempt_incidental_supplies (the
-- reg 29(3) self-assessed incidental declaration, deducted from the
-- DENOMINATOR per N2/N3, CanFileGST-gated with a reason) +
-- gst."return".exempt_reg33_supplies (the stored reg-33 workings + the
-- LPA's annual input). The SQL twin gst.compute_f5_return mirrors the
-- branch (the p_incidental_exempt param arrives at the twin's own
-- call). The longer-period adjustment proposal (paras 8.9-8.10) rides
-- the P153 F7-proposal template as a PURE READ —
-- GET /gst/returns/{id}/lpa-proposal/. The gates:
-- tests/gst/test_partial_exemption_completion_p156.py +
-- tests/gst/test_lpa_proposal_p156.py.

-- v1.2.41 (2026-12-09) — the P152 DNC-check evidence rung
-- (COLUMN-ONLY, the census UNCHANGED at 39/129/34): audit 2's H-03 —
-- invoicing."contact".dnc_attestation (JSONB): the operator's statutory
-- DNC-registry check as a system record ({checked_at, source,
-- ticket, checked_by}); the registry channels (SMS/PHONE) must carry
-- it freshly (30 days) before marketing_clearance clears (the typed
-- reasons gain dnc_check_missing / dnc_check_stale; EMAIL keeps the
-- consent + unsubscribe regime — the registry does not cover email
-- addresses). The gates: tests/security/test_dnc_attestation_p152.py.

-- v1.2.40 (2026-12-09) — the P151 structured filing declaration
-- rung (COLUMN-ONLY, the census UNCHANGED at 39/129/34): audit 2's
-- H-02 (the short-term fix) + M-02 — core.gst_return.filing_declaration
-- (JSONB): the 21 boxes as filed, the computed snapshot with its
-- SHA-256, the structured overrides array ({box, computed, filed,
-- reason, filer, at}), the myTax confirmation, and the amendments
-- array (amend_return appends {reason, filer, at, previous_status}).
-- The notes line is retained for display. The gates:
-- tests/gst/test_filing_declaration_p151.py.

-- v1.2.39 (2026-12-09) — the P150 privileged-seam MFA enforcement
-- rung (COLUMN-ONLY, the census UNCHANGED at 39/129/34): audit 2's
-- H-01 — the factor-less privileged role-holder no longer passes the
-- sensitive seams silently. core.app_user.mfa_enrolment_deadline
-- (the 14-day grandfather, seeded for existing factor-less privileged
-- members by the rung itself); the gate's factor-less path gains the
-- privileged check; the typed mfa_enrolment_required 403 (the
-- enrolment remedy in details); the org-creation bootstrap stamps the
-- creator. The gates: tests/core/test_mfa_enrolment_gate_p150.py.

-- v1.2.38 (2026-12-09) — the P149 payment + sid-bound step-up rung
-- (COLUMN-ONLY, the census UNCHANGED at 39/129/34). Leg A — the
-- payment rung (audit 1's M-10, the P148 product call's registered
-- completion): gst.return gains paid_at / payment_amount /
-- payment_reference; the service restores at the dropped path under
-- the file_return template (select_for_update + the FILED/AMENDED
-- gate + the one-shot gate + the amount gate + the step-up seam,
-- scope 'gst_payment'); the route family returns. Leg B — the
-- sid-bound step-up window (audit 1's M-06b / report _3's F-12):
-- core.app_user gains mfa_step_up_sid; the sid claim is minted once
-- per login lineage and preserved by the refresh rotation; the gate
-- binds the stamp to the sid; the device-row stamp retires from the
-- gate; a sid-less token always refuses (fail-closed). The gates:
-- tests/gst/test_gst_payment_p149.py +
-- tests/core/test_step_up_sid_p149.py.

-- v1.2.37 (2026-12-09) — the P148 SQL-twin alignment rung (the
-- deferred audit 1's L-07, extended by audit report _3's F-06).
-- FUNCTION-BODY-ONLY: gst.compute_f5_return aligned with the Python
-- truth (calculation_service + return_service) on six seams — the
-- legacy fallback, the positive status list, the P95 RC
-- deemed-supply into Boxes 1/6, Box 13's mapped-lines join, Box 9
-- manual-only, the P145 RC-excluded apportionment basis, and the
-- recompute idempotence. The census UNCHANGED at 39/129/34. The
-- gates: tests/invariants/test_twin_alignment_p148.py (the six
-- behavioral pins + the source gates).

-- v1.2.36 (2026-12-09) — the P147 MFA write-policy rung (the deferred
-- audit 1's L-03's sharpened half). POLICY-EXPRESSION-ONLY: the four
-- MFA-table write-policy pairs (totp_device, totp_recovery_code,
-- webauthn_credential, webauthn_challenge — INSERT + UPDATE each) gain
-- ``AND core.current_user_id() = user_id``; the read policies are
-- UNCHANGED (the pre-auth login gate's own reads). The domain census
-- UNCHANGED at 39 objects / 129 policies / 34 covered tables. The
-- gates: tests/security/test_mfa_rls_write_policies_p147.py (the
-- behavioral pair — the org-less user-less context cannot write; the
-- user-scoped context still does — plus the source gate + the rung
-- pin).

-- v1.2.35 (2026-12-09) — the P142 passkey passwordless login (the register's
-- ---------------------------------------------------------------------------
-- head). The email-identified, password-free ceremony: the email
-- identifies the user, the passkey's possession proof authenticates,
-- the password is never involved. This rung is CONSTRAINT-ONLY:
-- core.webauthn_challenge.kind's CHECK admits 'passwordless' (the
-- challenge row's newest kind — minted by begin_passwordless,
-- consumed by the shared finish's login mint). The domain census
-- UNCHANGED at 39 objects / 129 policies / 34 covered tables — no
-- tables, no columns, no policies (the P137 constraint-class
-- precedent). The gates: tests/security/
-- test_passwordless_login_p142.py + test_webauthn_login_gates_p142.py
-- (this session's live find: the webauthn login-begin path carried NO
-- login_user gate family — the P101 lockout and the P141 forced-reset
-- escalation were bypassable through the direct passkey two-factor
-- path; repaired in the same sprint).

-- v1.2.34 (2026-12-09) — the P141 breach-alert forced-reset escalation
-- ---------------------------------------------------------------------------
-- (the P140 plan's §4 register row 1: the P138 breach-corpus
-- screening's escalation half.) The security-alert email + the
-- BREACH_ALERT audit row + the breach_alerted_at once-stamp existed;
-- the forced password reset on the next login did NOT — a corpus-hit
-- user kept signing in with the very password the corpus implicates,
-- forever. This rung lands the data layer: core.app_user.
-- password_reset_required_at (columns + vocabulary only — the domain
-- census UNCHANGED at 39 objects / 129 policies / 34 covered tables;
-- the P137 column-only precedent). The gates:
-- tests/security/test_forced_reset_p141.py + the web half (the login
-- page's password_reset_required branch) + the Docker
-- census-coherence gate (test_docker_backend_stack_p141.py — the
-- container cluster's 37/123 staleness repaired in the same sprint:
-- a fresh container first-boot of the current schema would have
-- ABORTED in 02-test-db.sh's verify_or_die on a correctly-loaded
-- database).

-- v1.2.33 (2026-12-08) — the P139 WebAuthn/passkey surface (audit
-- 2's H-02's third leg: the browser-credential core)
-- ---------------------------------------------------------------------------
-- "No TOTP/WebAuthn/passkey … one phished password yields full
-- filing/payment/export control; weakens the PDPA s24
-- reasonable-protection story for privileged roles." The fix list's
-- LAST auth leg — WebAuthn for approvers/admins — lands the data
-- layer: core.webauthn_credential (the COSE public key — public by
-- design, never sealed; the sign_count monotonic counter — the
-- clone-detection doctrine; the revoke residue; one live row per
-- credential id, many per user) + core.webauthn_challenge (the
-- Fernet-SEALED server challenge under MFA_ENCRYPTION_KEY —
-- single-use, 120s TTL, the registration/login/step_up kinds) +
-- core.app_user.mfa_step_up_at (the user-level step-up stamp — the
-- P137 window opened by EITHER factor, the totp device-row stamp
-- kept) — both tables in the P133 token-artifact class (the audit
-- trigger + the redaction ride each: the covered census 32 -> 34;
-- the domain census 37 -> 39 / 123 -> 129) + the vocabulary's
-- MFA_PASSKEY_ADDED / MFA_PASSKEY_REMOVED words. The gates:
-- tests/security/test_webauthn_p139.py +
-- tests/security/test_privileged_role_enforcement_p139.py (the
-- grant-time enforcement for the seven control flags).

-- v1.2.32 (2026-12-08) — the P137 step-up window + the breach-alert
-- once-stamp (audit 2's H-02's second leg, part 1)
-- ---------------------------------------------------------------------------
-- "No step-up for filing/payments/exports/role grants, no
-- breach-corpus screening … one phished password yields full
-- filing/payment/export control." The second leg's first part lands
-- its data layer here (columns + vocabulary only — the domain census
-- is UNCHANGED at 37 objects / 123 policies / 32 covered tables):
-- core.totp_device.last_step_up_at (the 5-minute re-verification
-- window's stamp — the GitHub-sudo pattern riding the P136 TOTP core)
-- + core.app_user.breach_alerted_at (the breach-alert once-stamp —
-- the login-screen's dedup) + the audit vocabulary's MFA_STEP_UP /
-- BREACH_ALERT words (auth-shape on core.app_user, the P101
-- precedent). The §P136 section additionally carries the explicit
-- app-role GRANTs for the two totp tables (the session-284 live
-- catch, re-landed by P138: a rung is self-contained regardless of
-- the applying role). The gates:
-- tests/security/test_mfa_step_up_p137.py +
-- tests/security/test_breach_screening_p137.py. The WebAuthn/passkey
-- leg rides the next sprint (the audit's own "1-2 sprints" roadmap).

-- v1.2.31 (2026-12-08) — the P136 MFA/TOTP core (audit 2's H-02's
-- first leg: opt-in TOTP)
-- ---------------------------------------------------------------------------
-- "Single-factor authentication only … No TOTP/WebAuthn/passkey, no
-- step-up for filing/payments/exports/role grants, no breach-corpus
-- screening … one phished password yields full filing/payment/export
-- control." The fix list's first leg — opt-in TOTP — lands the data
-- layer: core.totp_device (the Fernet-sealed secret under
-- MFA_ENCRYPTION_KEY, the one-live-device-per-user partial index, the
-- anti-replay timestep counter, the device-scoped 5x/15-min lockout)
-- + core.totp_recovery_code (the 8 single-use sha256 rows, the raw
-- codes shown ONCE at activation) — both in the P133 token-artifact
-- class (the audit trigger + the redaction ride each: the covered
-- census 30 -> 32) + the action vocabulary's MFA_ENABLED/MFA_DISABLED.
-- The first new TABLES since v1.2.10: the domain census 35 -> 37
-- objects / 117 -> 123 policies. The gates:
-- tests/security/test_mfa_totp_p136.py. The WebAuthn + step-up +
-- breach-corpus legs ride the second sprint (the audit's own "1-2
-- sprints" roadmap — the plan's §4 register).

-- v1.2.30 (2026-12-08) — the P134 app-role DB timeouts (audit 1's
-- F-05, the executable half — the request-transaction guardrails)
-- ---------------------------------------------------------------------------
-- "One DB transaction spans the entire org-scoped request … Fix: keep
-- the middleware, but move non-DB I/O to on_commit hooks or Celery
-- tasks, set statement_timeout / idle_in_transaction_session_timeout
-- on the app role, and add a query/time budget test for the PDF route."
-- The executable half this rung: ALTER ROLE ledgersg_app SET
-- statement_timeout = '30s' + idle_in_transaction_session_timeout =
-- '60s' — the request-spanning C-03 transaction (kept, per the audit's
-- own fix) is now bounded; a hung render or pathological statement
-- releases its locks + connection in bounded time. The SMTP/AP
-- deferral groundwork already stood (send_invoice_email_task +
-- transmit_peppol_invoice_task via queue_task's on_commit — the
-- P7/P18 legs, verified in the P134 §0 ledger). ROLE-LEVEL ONLY: no
-- table DDL, no policy change — 35 domain objects / 117 policies
-- unchanged. The gates: tests/security/test_app_role_timeouts_p134.py
-- + tests/performance/test_pdf_route_time_budget_p134.py (the
-- PDF-route time budget — the audit's third named half).

-- v1.2.29 (2026-12-08) — the P133 audit-coverage transient
-- security-artifact rung (audit 2's M-01, the third ladder rung —
-- THE LADDER'S CLOSE) + the log_change token_hash redaction
-- ---------------------------------------------------------------------------
-- "DB audit coverage 14 of ~36 mutating tables … Fix: continue ladder
-- documents → journals → payments → banking, each with a RED-first
-- direct-SQL test." The third rung: the six transient
-- security-artifact tables — core.email_invitation,
-- core.password_reset_token, core.email_verification_token,
-- core.consent_record, core.pdpa_breach_log,
-- gst.peppol_transmission_log — DB audit coverage 24 → 30 tables.
-- THE LADDER'S CLOSE: the four deliberate exclusions are named and
-- pinned as the final design posture (audit.event_log — the trail
-- itself; core.currency / coa.account_type / coa.account_sub_type —
-- the non-UUID PK static catalogues) — 30 of 34 domain tables, the
-- register CLOSED. One shared-writer extension rides the same rung:
-- the token_hash REDACTION (the three token-artifact tables' payload
-- pair drops the sha256 hex — the P97 envelope doctrine; the
-- consumption/expiry FACTS ride changed_fields). The gates:
-- tests/audit/test_trigger_coverage_p133.py.

-- v1.2.28 (2026-12-08) — the P132 audit-coverage core/gst rung
-- (audit 2's M-01, the second ladder rung) + the log_change
-- org-less/redaction extensions
-- ---------------------------------------------------------------------------
-- "DB audit coverage 14 of ~36 mutating tables … Fix: continue ladder
-- documents → journals → payments → banking, each with a RED-first
-- direct-SQL test." The second rung: the six core/gst tables —
-- core.app_user, core.exchange_rate, core.document_sequence,
-- core.organisation_setting, gst.threshold_snapshot,
-- gst.organisation_peppol_settings — DB audit coverage 18 → 24
-- tables. core.currency EXCLUDED by design (the non-UUID PK shape —
-- registered forward). Two shared-writer extensions ride the same
-- rung: the org-less fallback is now NAME-GUARDED (only
-- core.organisation anchors its own id; every other org-less table
-- anchors NULL) and the app_user payload is REDACTED (to_jsonb -
-- 'password': the change FACT rides changed_fields; the hash never
-- lands in the immutable trail). The gates:
-- tests/audit/test_trigger_coverage_p132.py.

-- v1.2.27 (2026-12-08) — the P131 historical-rate-bands + override-seam
-- + audit-coverage rung (audit 1's F-06, audit 2's M-03 + M-01's first
-- ladder rung)
-- ---------------------------------------------------------------------------
-- "Only ``SR`` and ``TX`` have 8 %/7 % rows. Other positive-rate codes
-- (``BL``, ``IM``, ``DS``, ``RC``, ``TX-E``, ``TX-RE``, …) are seeded
-- at 9 % from 2024-01-01 only … back-dated entry or migration of
-- 2023-or-earlier transactions using those codes is impossible." The
-- fix: the six missing codes' bands in BOTH eras (8 %: 2023; 7 %:
-- 2007–2022), every row mirroring its code's current-row semantics
-- (the IO/claim/RC flags, the F5 boxes, the P120 residual posture for
-- RS), plus the §13-ladder rung (the guarded INSERT … SELECT with the
-- WHERE NOT EXISTS anti-join — the P109 idempotence pattern). The
-- gates: tests/gst/test_historical_rate_bands_p131.py.
-- Audit 2's M-03: "Period-lock override GUC lacks a dedicated alerting
-- seam … operator override … with no described alert/approval/audit
-- row … legitimate correction indistinguishable from misuse without
-- voluntary record." The fix: the ticket GUC
-- (ledgersg.period_lock_override_ticket — an override without a
-- non-empty ticket reference is REFUSED, fail-closed) + the
-- audit.period_lock_override_evidence() AFTER trigger pair on
-- journal.line / journal.entry (every write landing under the
-- override emits a dedicated PERIOD_LOCK_OVERRIDE audit row through
-- the SECURITY DEFINER writer, org-anchored on the journal entry —
-- append_event's entity whitelist gains ('journal', 'entry'), the
-- live-row doctrine; the event_log action vocabulary gains the word
-- via the P101c double-name drop-list re-ADD) + the P121 test's
-- gated-contract update. The gates:
-- tests/security/test_period_lock_override_seam_p131.py.
-- Audit 2's M-01's first ladder rung: the four banking/invoicing
-- triggers — trg_audit_bank_account, trg_audit_bank_transaction,
-- trg_audit_payment_allocation, trg_audit_document_attachment —
-- extend the DB audit coverage from 14 to 18 tables (the same
-- generic SECURITY DEFINER audit.log_change(), DROP+CREATE — the
-- §13 idempotence pattern). The gates:
-- tests/audit/test_trigger_coverage_p131.py.
-- **No table, no view, no policy change: 35 domain objects / 117
-- policies UNCHANGED (seed DML + triggers + one CHECK re-ADD + one
-- function CREATE + the whitelist CREATE OR REPLACE).** A v1.2.26
-- host re-runs this block via the §13 ladder.

-- v1.2.26 (2026-12-07) — the P126 audit-coverage extension (audit 1's M-03)
-- ---------------------------------------------------------------------------
-- "Audit-trail coverage is partial and app-level emission is fail-open …
-- Fix by extending audit.log_change to coa.account, gst.tax_code,
-- core.fiscal_year/period, core.user_organisation, core.role." Both
-- halves: (1) the six triggers above extend the DB audit coverage
-- from 8 to 14 tables (the same generic SECURITY DEFINER function —
-- no function change; the org-less fallback covers system rows; each
-- trigger re-adds via DROP+CREATE, the P119 §13-ladder idempotence
-- pattern); (2) AuditEventLog.emit gains critical=True — a
-- security-relevant emission that cannot land is logged at ERROR and
-- re-raised, so the privileged mutation and its audit row are ATOMIC
-- (the membership audit helper passes it for every privileged
-- mutation; the fail-open default is unchanged for observability
-- rows). The gates: tests/audit/test_trigger_coverage_p126.py +
-- tests/audit/test_emit_fail_closed_p126.py. **No table, no view, no
-- policy change: 35 domain objects / 117 policies UNCHANGED
-- (triggers only).** A v1.2.25 host re-runs this block via the §13
-- ladder.

-- v1.2.25 (2026-12-07) — the P125 SGD base-amount backfill (audit 2's H-02)
-- ---------------------------------------------------------------------------
-- The H-02 fix's final registered legs: "excluding fallback rows or
-- gating behind REVIEWED, adding a regression test, and backfilling
-- history". P125 lands the gate (file_return refuses a plain filing
-- of a return whose legacy_fallback_rows > 0 unless the status is
-- REVIEWED — return_service.py, the P108 house pattern) + this rung
-- (the history backfill): the unstamped lines on SGD documents get
-- their provably-correct base amounts (the 1.0 rate — line_amount IS
-- the SGD base); FX documents' unstamped lines are deliberately NOT
-- stamped (the historical rate is unknowable post-hoc — those rows
-- stay governed by the count + the gate). Idempotent by construction
-- (a stamped row no longer matches the WHERE). The gates:
-- tests/gst/test_fallback_filing_gate_p125.py +
-- tests/gst/test_sgd_base_backfill_p125.py. **No table, no view, no
-- policy change: 35 domain objects / 117 policies UNCHANGED (data
-- DML only).** A v1.2.24 host re-runs this block via the §13 ladder.

-- v1.2.24 (2026-12-07) — the P123 tax-code catalogue (audit 1's M-01)
-- ---------------------------------------------------------------------------
-- "Tax-code catalogue: gaps and two sources of truth … IM exists only
-- in the Python seed … ZP, EP, OP, RS, TX-RE, TX-E exist only as
-- system rows … ES differs … The reserved-code guard covers only the 8
-- Python codes." All four fix legs: (1) the SQL seed is the SINGLE
-- source — the service's module-level IRAS_TAX_CODES dict is retired;
-- the reserved guard, the org-creation seed and the IRAS-info
-- accessor read the system rows; (2) the seed INSERTs set
-- is_gst_charged + name EXPLICITLY (the blind DEFAULT TRUE had
-- landed on every system row — the ?is_gst_charged=false API filter
-- returned nothing; name was NULL everywhere) + the idempotent
-- correction UPDATE above repairs existing hosts; (3) IM joins the
-- system catalogue; (4) DS / ES33 / ESN33 / ME join as
-- vendor-verified additions (NetSuite's Singapore GST implementation
-- of the IRAS list; NG does not exist in the sourced catalogue —
-- not added, matching the audit's "Assumed pending confirmation").
-- The parity gate: tests/gst/test_tax_code_catalogue_parity_p123.py
-- pins the live DB's current system rows against the literal
-- catalogue spec. **No table, no view, no policy change: 35 domain
-- objects / 117 policies UNCHANGED (seed DML only).** A v1.2.23 host
-- re-runs this block via the §13 ladder rung.

-- v1.2.23 (2026-12-07) — the P122 known-role-password hardening
-- ---------------------------------------------------------------------------
-- (audit 1's M-05, Medium): "Known database-role password shipped in
-- the schema and compose defaults … A deployment that loads the
-- schema without rotating leaves the roles reachable by anyone who
-- can reach port 5432." The §15 roles are created NOLOGIN — the
-- placeholder string is GONE from this file — and the passwords
-- arrive ONLY from the bootstrap seam (psql meta-variables: --set=
-- app_password=… / --set=owner_password=…; the Docker path:
-- docker-initdb/03-app-role.sh from the required POSTGRES_APP_
-- PASSWORD): absent variables leave the roles NOLOGIN (fail-closed).
-- The companion boot guard (ledgersg.E096, config/settings/
-- production.py — the E095 precedent) refuses to serve when the
-- placeholder still authenticates. Existing deployments are
-- untouched (IF NOT EXISTS skips; no forced rotation — E096 is what
-- catches an unrotated production).
--
-- **No table, no view, no policy change: 35 domain objects / 117
-- policies UNCHANGED** (role DDL only). A v1.2.22 host re-runs the
-- idempotent §15 block unchanged (the §13 ladder row documents the
-- step).

-- v1.2.22 (2026-12-07) — the P121 period-lock DB trigger (audit 2
-- ---------------------------------------------------------------------------
-- H-04, High, the registered P15 hardening item): "The GST period
-- lock is application code, not a database trigger — any writer that
-- skips the guard can back-post into a filed period." The service
-- guard covers the three posting paths; THIS is the storage backstop:
-- core.enforce_gst_period_lock() (a BEFORE trigger function with the
-- §11e privileged-bypass GUC seam — ledgersg.period_lock_override, a
-- session setting the service layer never sets) + two trigger
-- attachments: BEFORE INSERT OR UPDATE on journal.line (every posting
-- fact) and BEFORE INSERT OR UPDATE OF entry_date, org_id on
-- journal.entry (the earliest refusal — no orphan headers — and the
-- re-basing path). A FILED/AMENDED gst.return covering the posting
-- date refuses the write at the DB level (check_violation) — the
-- filed F5's statutory figures keep matching its ledger basis.
--
-- **No table, no view, no policy change: 35 domain objects / 117
-- policies UNCHANGED** (one function + two triggers). A v1.2.21 host
-- re-runs the idempotent §11f block (the §13 ladder row documents
-- the step).

-- v1.2.21 (2026-12-07) — the P120 reverse-charge attribution (audit 1
-- ---------------------------------------------------------------------------
-- H-01, High, Verified): the RS code claimed 100 % of reverse-charge
-- input tax in F5 Box 7, but reverse charge applies ONLY to businesses
-- not entitled to full input-tax recovery — the full code-claim
-- overstated Box 7 and understated Box 8 (net GST under-declared). The
-- audit's fix, verbatim: "Default RC input tax to not claimable until
-- attributed, and feed the residual part into the existing
-- standard-method apportionment."
--
-- The fix (data-level, no DDL): the RS seed flips is_claimable FALSE
-- (fail-closed) and the idempotent P120 UPDATE block re-seeds the
-- system row AND every org-scoped RS copy (is_claimable FALSE +
-- is_residual_input_tax TRUE) — the RC GST then rides the P109
-- residual pool, apportioned at return compute by the standard method.
-- The self-charge mechanics (Boxes 14/1/6) are UNCHANGED. The audit's
-- own example, pinned by tests/gst/test_rc_apportionment_p120.py:
-- SR 5,500 + ES 4,500 + an RS service 5,000 → rate 70 %, RC GST 450 →
-- Box 6 = 945 incl. the self-charge, Box 7 = 315 (the apportioned
-- claim — never the raw 450).
--
-- The sprint's second leg (audit 2's H-02 / audit 1's L-02): the
-- FX-fallback disclosure — gst.return gains legacy_fallback_rows
-- (INTEGER NOT NULL DEFAULT 0, the idempotent ALTER above): the count
-- of contributing document lines whose base amount is missing while
-- the line amount is non-zero (the exact rows the transaction-currency
-- COALESCE fallback reads). get_f5_box_amounts returns the count,
-- generate_f5 stores it and WARNs when it fires (the operator
-- channel), and the detail serializer surfaces it — the silent
-- FX-history misstatement risk becomes a visible figure. The fallback
-- ARITHMETIC is unchanged (disclosure only; the exclusion/gating legs
-- are registered forward).
--
-- **No table, no policy change: 35 domain objects / 117 policies
-- UNCHANGED** (one data-level UPDATE + one additive column). A v1.2.20
-- host re-runs the P120 UPDATE block + the ALTER (the §13 ladder row
-- documents the step).

-- v1.2.20 (2026-12-07) — the P119 statutory-record DB-immutability layer
-- ---------------------------------------------------------------------------
-- Audit 1 (docs/Independent_Code_Review_Audit_Report_2026-12-07_1.md)
-- finding H-02 (High, Verified at the DB layer): the journal's
-- immutability triggers stopped at the journal — a FILED gst.return row
-- could be rewritten and deleted at SQL level with no exception and no
-- DELETE audit row, journal.entry headers were deletable (lines were
-- protected, headers not), and posted invoicing documents carried only
-- application-layer protection.
--
-- The fix (§11e): (1) gst.prevent_filed_return_mutation — a
-- FILED/AMENDED row is immutable except the amendment transition
-- (FILED→AMENDED + notes, byte-identical otherwise) and a direct DELETE
-- is refused (org-level FK cascades pass via the pg_trigger_depth()
-- seam, verified live: direct depth 1, cascade depth ≥ 2); (2)
-- journal.prevent_entry_deletion — headers join the lines' contract;
-- (3) invoicing.prevent_line_mutation_when_posted — posted document
-- lines are frozen (the approval flow's FX stamping runs pre-status-
-- save, so the legal path passes); (4)
-- invoicing.prevent_number_mutation_when_posted — the legal number is
-- frozen after approval (IRAS sequentiality). Plus the §15 pair:
-- REVOKE DELETE ON gst.return, journal.entry FROM ledgersg_app (the
-- serving credential cannot delete statutory records at all; the
-- document DELETE stays granted for the P114 PDPA retention-floor
-- erasure path), and trg_audit_gst_return gains DELETE coverage
-- (audit.log_change already handled it). No table, no column, no
-- policy change: **35 domain objects / 117 policies UNCHANGED.** A
-- v1.2.19 host re-runs the idempotent §11e block + the §15 REVOKE
-- pair (the §13 ladder row in docs/DEPLOYMENT.md).

-- v1.2.19 (2026-12-07) — the P111 prescribed-periods + F7/F8 + IGDS batch
-- ---------------------------------------------------------------------------
-- R1-M-08's three seams (the audits' open statutory register, the
-- statutory bases re-verified against the PRIMARY sources):
--
-- 1. **Prescribed accounting periods** — core.organisation gains
--    gst_prescribed_offset_months (SMALLINT NULL, CHECK 0-11): NULL =
--    calendar-aligned (unchanged); 0-11 = the IRAS-assigned quarter
--    anchor (IRAS "GST Filing Due Dates": special periods can start
--    mid-cycle — the page's own 5 Apr→5 Jul example; "Changing GST
--    Accounting Periods" requires the written IRAS request).
--    create_return_periods anchors QUARTERLY on (month-1-offset) mod 3;
--    MONTHLY is offset-free. NO table or policy change.
-- 2. **IGDS gating** — core.organisation gains igds_approved (BOOLEAN
--    NOT NULL DEFAULT FALSE, CHECK igds_approved → gst_registered): the
--    F5's Boxes 18-21 are the IGDS section (the e-Tax Guide's Appendix
--    D — "the IGDS Section of your GST returns"); a NON-IGDS filer
--    leaves them blank ("The form GST F5 Return has fifteen boxes that
--    you must fill"). generate_f5 derives box18/box20 ONLY for IGDS
--    orgs; the override path (REVIEWED-gated) is unchanged.
-- 3. **F7/F8 generation paths** (code, no schema change): the F7 error
--    disclosure (the $3,000 net-error + 5%-of-Box-4 concession
--    thresholds, the 5-year window, the 14-day issue window — IRAS
--    "Correcting Errors Made in GST Return (Filing GST F7)") and the
--    F8 final return (the last-registration segment, due 1 month after
--    period end, the $10,000 assets-on-hand rule — IRAS "Cancelling
--    GST Registration"). Both disclosure-only, never filing blockers.
--
-- **35 domain objects / 117 policies UNCHANGED.** Applied as the
-- idempotent ALTER/DO block above; the §13 ladder row documents the
-- v1.2.18 → v1.2.19 step.

-- v1.2.18 (2026-12-07) — the P110 fresh-boot ordering fix
-- ---------------------------------------------------------------------------
-- The contained-backend-stack reliability batch's schema leg: the P107
-- upgrade block's ALTER pair on core.pdpa_breach_log is now
-- to_regclass-GUARDED. The table is created in the P104 end-of-file
-- section (the late-entity convention), so the unguarded ALTERs were a
-- FORWARD REFERENCE — invisible on the tolerant load paths (plain
-- `psql -f`, CI) but FATAL on the Docker initdb path (the official
-- entrypoint's `psql -v ON_ERROR_STOP=1` under `set -Eeo pipefail`:
-- the load aborts, 02-test-db.sh/03-app-role.sh never run, the
-- restart loop then skips initdb entirely — a silently-broken
-- 30-object database behind a "healthy" pg_isready; reproduced live
-- on PG 17 this session). The end-state is UNCHANGED: fresh loads get
-- the pair inline in the CREATE TABLE (the guard skips with a
-- NOTICE), existing v1.2.14-v1.2.17 hosts still get their ALTERs —
-- **35 domain objects / 117 policies UNCHANGED**.
--
-- Applied as the in-place guard above; a v1.2.17 host re-running this
-- file's upgrade sections is unaffected (the guard's ALTERs are
-- IF NOT EXISTS no-ops there).

-- v1.2.17 (2026-12-07) — the P109 partial-exemption apportionment batch
-- ---------------------------------------------------------------------------
-- The 2026-12-06 audits' biggest open statutory gap closed (R1-M-02's
-- real cut + the M-03 TX-RE split): gst.tax_code gains
-- is_residual_input_tax + the TX-RE system seed (residual purchases
-- BELONG in Box 5 — the TX-E contrast — but never claim Box 7 by
-- code; the claim is the standard method's job); gst.return gains the
-- attribution block (residual_input_tax, apportionment_rate — the
-- WHOLE percent per IRAS para 7.2 — apportioned_input_tax,
-- de_minimis_satisfied); BOTH F5 implementations (the Python
-- get_f5_box_amounts/generate_f5 and this file's
-- gst.compute_f5_return) apply the standard method (taxable supplies
-- / total supplies) and compute the reg-28 De Minimis flag. NO table
-- or policy change: one column + one seed row + four columns —
-- **35 domain objects / 117 policies UNCHANGED**.
--
-- Applied as the in-place edits above + the P109 idempotent block (a
-- v1.2.16 host re-runs it; every statement is a no-op on a second
-- pass).

-- v1.2.16 (2026-12-06) — the P108 F5 statutory-truth batch
-- ---------------------------------------------------------------------------
-- Two independent-audit findings closed (R1-M-04 + R2-H-01b, and
-- R1-M-03): (1) the time-of-supply basis — invoicing.document gains
-- tax_point_date (the IRAS earlier-of rule: invoice issuance or
-- payment receipt, whichever is EARLIER; stamped at the issue date
-- on approval, moved back to the payment date when a pre-invoice
-- deposit is allocated); BOTH F5 implementations (the Python
-- get_f5_box_amounts and this file's gst.compute_f5_return) switch
-- their period basis to COALESCE(tax_point_date, document_date) —
-- NULL rows keep the document_date basis (the honest history).
-- (2) the TX-E Box 5 exclusion — the seed's "Input Tax Denied" code
-- drops f5_purchase_box (IRAS: disallowed-expense purchases do NOT
-- enter Box 5); the P108 block's UPDATE carries the fix to existing
-- hosts. NO table or policy change: one nullable column + a
-- data-level seed fix — **35 domain objects / 117 policies
-- UNCHANGED**.
--
-- Applied as the in-place edits above + the P108 idempotent block (a
-- v1.2.15 host re-runs it; both statements are no-ops on a second
-- pass).

-- v1.2.15 (2026-12-06) — the P107 breach-clock batch
-- ---------------------------------------------------------------------------
-- The 2026-12-06 independent audit's M-07 (report 1) closed: the PDPA
-- s26 breach log gains the notification clock — core.pdpa_breach_log
-- carries assessed_notifiable_at (the first notifiable assessment's
-- stamp — first-notifiable-wins, a re-assessment cannot extend the
-- statutory window) + pdpc_due_at (the s26D(1) deadline: notify the
-- PDPC no later than 3 calendar days after the assessment day — the
-- deadline is the END of the 3rd calendar day, SGT). The read surface
-- derives clock_status (NOT_RUNNING / NOTIFIED / OVERDUE /
-- DUE_IN_N_DAYS); the pdpa-breach-clock-sweep beat row alerts daily.
-- NO table or policy change: two nullable columns on the existing
-- table — **35 domain objects / 117 policies UNCHANGED**.
--
-- Applied as the in-place edit above + the P107 idempotent block (a
-- v1.2.14 host re-runs it; ADD COLUMN IF NOT EXISTS is a no-op).

-- v1.2.14 (2026-12-06) — the P106 audit-trail diff batch
-- ---------------------------------------------------------------------------
-- The 2026-12-06 independent audit's H-05 (report 2) closed at the source:
-- audit.append_event — the SECURITY DEFINER writer every service-level
-- emission rides — now computes the changed-field diff from its old/new
-- payloads (the audit.log_change trigger's own semantics; single-sided
-- payloads land '{}') and lands it in changed_fields; the column gains
-- DEFAULT '{}' NOT NULL (the P106c block backfills the pre-P106 NULL
-- rows — the P105 session counted 246 — then sets the contract), so the
-- NULL class is structurally impossible. No table or policy change: a
-- fresh load lands the SAME 35 domain objects / 117 policies as
-- v1.2.13. (The sprint's other schema-adjacent edits — the
-- peppol_participant_id comment's SGUEN form — ride the same version.)
--
-- Applied as the in-place edits + the P106c idempotent block above.

-- v1.2.13 (2026-12-06) — the P104 admin-unlock + breach-log batch
-- ---------------------------------------------------------------------------
-- The P103 forward register's items landed: (A) the admin unlock
-- console — the audit action vocabulary admits ACCOUNT_UNLOCKED on
-- the core.app_user auth shape (the P101 precedent; no table change —
-- the lockout pair already carried the columns); (B) the PDPA
-- breach-notification log — core.pdpa_breach_log lands (the s26
-- record surface: discovered_at clock, the five s26A breach classes,
-- the significant-scale affected_count, the three-outcome s26B
-- assessment, the two duty stamps, the OPEN/ASSESSED/CLOSED lifecycle;
-- §17b-pattern RLS) with the PDPA_BREACH_LOGGED / PDPA_BREACH_UPDATED
-- vocabulary pair on its own org-bearing row (the entity whitelist
-- gains the table). A fresh load lands **35 domain objects / 117
-- policies** (34 + the breach log; 113 + its four policies).
--
-- Applied as the in-place edits above (idempotent; a v1.2.12 host
-- re-runs the P101c re-add block + the append_event re-definition
-- + the CREATE TABLE IF NOT EXISTS).

-- v1.2.12 (2026-12-06) — the P103 IRAS-ack + retention-completion batch
-- ---------------------------------------------------------------------------
-- M-06 (the independent audit's "schema repeats policy sections")
-- remediated: the two dead duplicate policy blocks are REMOVED — §12's
-- organisation special-case (superseded by §17's hardened P95/A04 set;
-- last-writer-wins made it dead weight on every fresh load) and §18's
-- byte-identical re-creation of §17f's event_log SELECT+INSERT pair
-- (the section stays as the scoping rationale; §19's writer lifecycle
-- unchanged). The single-source standing gate pins it:
-- tests/security/test_schema_rls_generator_drift_p103.py (one CREATE
-- POLICY per (name, table); the §12 generator's list disjoint from the
-- hand-written targets; every live org_id table enabled+forced+policed;
-- the two action-CHECK word lists equal). NO end-state change: a fresh
-- load lands the same 34 domain objects / 113 policies as v1.2.11.
-- M-07/M-08 (the same sprint): the audit action vocabulary admits
-- PEPPOL_ACK (the IRAS/MLR acknowledgment ingested on
-- gst.peppol_transmission_log's own org-bearing row — the P96 live-row
-- doctrine; the append_event entity whitelist gains the table) and
-- the subject-access export gains the hash-anchored integrity block
-- (sha256 of the canonical subjects JSON, anchored in the DATA_EXPORT
-- audit row — the tamper-evidence the audit named).
--
-- Applied as the in-place edits above (idempotent; a v1.2.11 host
-- re-runs the P101c re-add block + the append_event re-definition).

-- v1.2.11 (2026-12-06) — the P102 PDPA batch
-- ---------------------------------------------------------------------------
-- M-03 (the independent audit's "No dedicated PDPA surface evidenced")
-- remediated: core.consent_record lands (one live MARKETING consent per
-- (contact, purpose, channel) — a fresh grant supersedes, a withdrawal
-- stamps; the partial unique index uq_consent_record_live backstops the
-- race; §12 tenant RLS; the org derived for append_event from the row
-- itself — the entity whitelist gains ('core','consent_record') and
-- ('invoicing','contact')). invoicing.contact gains do_not_contact (the
-- org-side DNC suppression flag); core.role gains can_view_contact_pii
-- (the read-scoped masking flag — FALSE for the Viewer system seed: the
-- read-only reports role reads masked email/phone/fax). The audit action
-- vocabulary admits CONSENT_GRANT / CONSENT_WITHDRAW / DATA_EXPORT /
-- DATA_ERASE. The service seam: the consent grant/withdraw + the DNC
-- marketing-clearance probe + the subject-access export (always-calm, no
-- enumeration, can_export_data-gated) + the retention-floor-aware
-- erasure (the PII redacted, the IRAS 5-year floor keeps uen/gst_reg/
-- peppol_id and every anchored financial row; the audit row carries the
-- field LIST, never the values) + the common/masking.py module (the NRIC
-- mask moved from the bank serializer + mask_email/mask_phone) + the
-- purge_expired_pdpa_tokens beat task (the first enforced
-- purpose-expiry row of docs/PDPA_RETENTION_MATRIX.md).
-- Standing gates: tests/security/test_pdpa_p102.py + the pdpa-doc truth
-- gate + the P91 schema-doc drift set (DEPLOYMENT §4 count 33 -> 34).
--
-- Applied as §21 (idempotent; a v1.2.10 host applies §21 in place).

-- v1.2.10 (2026-12-06) — the P101 account-security batch
-- ---------------------------------------------------------------------------
-- A14 (the independent audit's account-security gaps) remediated:
-- core.app_user gains failed_login_attempts / locked_until (the lockout
-- pair: five consecutive failed logins lock the account for fifteen
-- minutes — the typed account_locked error; a success or a lock expiry
-- resets the window) and email_verified_at (the soft-flag contract —
-- login and register-returns-tokens are unchanged; the flag surfaces on
-- every user object). core.password_reset_token + core.email_verification_token
-- land as the P89 email_invitation shape (the sha256-hashed single-use
-- capability, the raw token delivered by email ONLY, 30-minute/24-hour
-- TTLs, one live token per user). The audit action vocabulary admits
-- PASSWORD_RESET / EMAIL_VERIFIED / ACCOUNT_LOCKED on the append_event
-- auth shape (the P11 LOGIN/LOGOUT precedent). The always-calm reset
-- request (identical 200 for registered and unregistered emails — no
-- user enumeration); the confirm revokes every outstanding refresh
-- token (H-05) and clears the lockout state. The rate-limit keying:
-- RATELIMIT_IP_META_KEY documented with the trusted-proxy resolver
-- (the RIGHTMOST XFF entry — never the client-supplied first element);
-- the default stays REMOTE_ADDR (spoof-resistant).
-- -------------------------------------------------------------------------

-- v1.2.9 (2026-12-06) — the P100 number-at-approval batch
-- ---------------------------------------------------------------------------
-- §7c: invoicing.document gains chk_document_number_allocation — the
-- type-aware, status-gated CHECK enforcing audit A18: the legal number
-- is allocated at APPROVAL for the six FISCAL types (SALES_INVOICE,
-- SALES_CREDIT_NOTE, SALES_DEBIT_NOTE, PURCHASE_INVOICE,
-- PURCHASE_CREDIT_NOTE, PURCHASE_DEBIT_NOTE); their pre-approval rows
-- (DRAFT/SENT) carry non-legal DRAFT-<hex12> references so an abandoned
-- draft never consumes the issued series (IRAS: tax invoices serially
-- numbered, gaps explainable); their APPROVED/settled rows MUST carry
-- the legal number (the journal, the emailed tax-invoice PDF, and the
-- Peppol transmission all sit behind APPROVED). The NON-fiscal types
-- (SALES_QUOTE, PURCHASE_ORDER) keep creation-time numbering — their
-- number is the customer-facing identifier by design and no IRAS
-- seriality duty attaches. SENT and VOID each accept BOTH histories
-- (pre-approval rows carry their reference; post-approval rows — an
-- InvoiceNow-transmitted document restored to SENT on unallocation, a
-- voided-after-issue row — retain their legal number; a
-- voided-as-draft row never had one). The payment allocator refuses a
-- SENT row still carrying its pre-approval reference (unissued — the
-- H-1 refusal class: money settles only against issued documents).
-- The existing-database ALTER path renumbers legacy DRAFT fiscal rows
-- to DRAFT- references (their old numbers were never legally issued)
-- and then (re-)adds the constraint; the sequence counters are NOT
-- rewound — historical gaps stay explainable as pre-v1.2.9 legacy and
-- never recur.
-- -------------------------------------------------------------------------

-- v1.2.8 (2026-12-06) — the P99 F5 Boxes 16-21 set
-- ---------------------------------------------------------------------------
-- §5b: gst.return gains the current IRAS F5 form's Boxes 16-21 — the
-- low-value-goods / imported-goods half the schema never modelled
-- (audit A11): box16_lvg_marketplace / box17_lvg_own_supply (the LVG
-- value boxes, manual at filing), box18_net_gst_copy (= box8, derived),
-- box19_deferred_import_gst (manual), box20_total_tax (= box18 + box19,
-- derived), box21_imports_under_scheme (manual) — plus the status-gated
-- CHECKs chk_box18_net / chk_box20_total beside the existing box4/box8
-- pair, the existing-database ALTER path, and the compute_f5_return
-- INSERT extended to write the derived pair (a 15-box INSERT would
-- violate the new CHECKs at status COMPUTED).
--
-- v1.2.7 (2026-12-05) — the P96 exact-balance/audit-trail set
-- ---------------------------------------------------------------------------
-- §10d: journal.validate_balance goes EXACT (v_diff <> 0 raises) — the
-- 0.0001 tolerance waved real imbalances through (audit A17's probe P7
-- committed a 100.0001/100.0000 entry) while multi-line FX conversions
-- could exceed it at COMMIT (per-line 4-dp money() rounding, up to
-- n x 0.00005 residue); the service layer posts the FX conversion
-- residue as an explicit rounding line on 6990 Rounding Difference
-- (two implementations, one truth — create_entry's typed pre-check and
-- the trigger both demand exact equality).
-- audit.append_event: the emission whitelist gains core.user_organisation
-- and core.email_invitation — the P96 membership audit trail (audit A13):
-- invite/accept/revoke/role-change (and the email-invitation grant/claim)
-- emit through the SECURITY DEFINER writer, the audited rows themselves
-- carrying org_id.
--
-- v1.2.6 (2026-12-05) — the P95 statutory-currency/least-privilege set
-- ---------------------------------------------------------------------------
-- §15c: the django_celery_beat tables (the P94 beat container's
-- DatabaseScheduler reads them at boot — the v1.2.5 omission crash-looped
-- the beat container on a fresh volume), granted to ledgersg_app.
-- §17: the three tenant-root SELECT policies (organisation,
-- user_organisation, role) lose the NULL-context read-all branch (the
-- 2026-12-05 independent audit A04, verified live: no-context sessions
-- read every organisation incl. the plaintext AP key) — membership/org
-- context only; the middleware sets app.current_user_id early.
-- §11c: journal.prevent_mutation pins the FULL header (reference,
-- posted_at, fiscal_year_id, fiscal_period_id, org_id, reversal_of_id)
-- — A08's cross-tenant fiscal_period_id move is closed — and the
-- is_reversed/reversed_by_id pair may only transition through the
-- entry's OWN reversal (reversal_of_id = OLD.id).
-- core.organisation: gst_dereg_date (A12's dead guard goes live).
--
-- Applied earlier in this script (§15c, §17, §11c, the organisation
-- ALTER block).

-- v1.2.5 (2026-12-04) — §20: the email-token invitations (P89)
-- ---------------------------------------------------------------------------
-- The P87 invite model's registered boundary closed: core.email_invitation
-- (org_id, email, role_id, token_hash UNIQUE, invited_by, invited_at,
-- expires_at, accepted_at/accepted_by, revoked_at) + the partial unique
-- index keeping ONE outstanding invitation per (org, email) + the §17b
-- RLS policy set (the NULL-context SELECT branch for the auth-namespace
-- claim read; org-scoped writes). The invite endpoint dispatches: an
-- existing user takes the P87 membership path unchanged; an unregistered
-- email takes the email-token path (201 with the discriminated payload —
-- the raw token never returned to the inviter, delivered by email via the
-- console backend in dev). The claim endpoint (the auth namespace, the
-- P87 accept-surface constraint) requires the token AND the email match,
-- and creates the accepted membership carrying the P85 invalidation seam.
-- Standing gates: tests/core/test_email_invitations_p89.py (the service
-- contracts) + tests/core/test_email_invitation_endpoints_p89.py.
--
-- Applied as §20 (idempotent; a v1.2.4 host applies §20 in place).

-- v1.2.4 (2026-12-01) — §19: the audit-log SECURITY DEFINER writer (P65/BE-M1)
-- ---------------------------------------------------------------------------
-- The write-surface closure, completing §18's scoping. Two app-role-reachable
-- shapes remained open under the scoped INSERT policy (both proven live in
-- session 150): the NULL-org noise forgery (a direct INSERT with arbitrary
-- action/entity/payload, org_id NULL — row id 716) and the context-setting
-- bypass (set_config('app.current_org_id', X) + a matching INSERT — the
-- policy's ground truth is caller-controllable). The full closure the
-- register carried since P64: audit.append_event (SECURITY DEFINER, the
-- log_change discipline) is the ONLY INSERT path, with the org DERIVED from
-- the audited subject — the entity row's own org for the whitelisted banking
-- tables, the acting user's default membership for the LOGIN/LOGOUT auth
-- shape — never a parameter, never the context. The INSERT policy is
-- DROPPED (direct INSERT by any non-superuser role is denied); the SELECT
-- policy stays byte-identical; the trigger path is unaffected. The Python
-- emission layer migrates to AuditEventLog.emit (the typed helper — the
-- 11 ORM sites drop the org_id argument; _emit_auth_audit sheds the P64
-- SET LOCAL machinery). Standing gate:
-- tests/security/test_audit_log_secdef_writers_p65.py (the P64 gate's
-- inverted scenarios updated in place — it now rejects strictly more).
--
-- Applied as §19 (idempotent; a v1.2.3 host applies §19 in place).
--
-- v1.2.3 (2026-12-01) — §18: the audit-log INSERT policy scoping (P64/BE-M1)
-- ---------------------------------------------------------------------------
-- The INSERT forgery surface closed (registered P16, proven live session 148):
-- WITH CHECK (TRUE) let ledgersg_app fabricate audit rows for ANY org. The
-- scoped INSERT + SELECT policies keep the two legitimate shapes (the
-- pre-org auth row; the org-scoped emission under the tenant context) and
-- reject everything else — foreign-org forgeries above all. The second face
-- the same session exposed: the ORM's INSERT ... RETURNING read is governed
-- by the SELECT policy, so the pre-org LOGIN/LOGOUT row never landed in
-- production under the app role (silently swallowed; the suite ran as the
-- superuser and never saw it) — the SELECT NULL branch restores it. No
-- column changes; models unaffected; the conformance gate's scope is column
-- shapes. Standing gate: tests/security/test_audit_log_insert_policy_p64.py.
--
-- Applied as §18 (idempotent; a v1.2.2 host applies §18 in place).

-- v1.2.2 (2026-11-27) — §15c Completion: the ENABLE_ADMIN surface (P18/BE-L1)
-- ---------------------------------------------------------------------------
-- §15c gained public.django_session and public.django_admin_log (idempotent,
-- granted to ledgersg_app). The P17 ENABLE_ADMIN gate (dev default TRUE,
-- production FALSE) mounts /admin/ whose login + LogEntry writes hit exactly
-- these tables — on a schema-only fresh host the opt-in 500ed. The API never
-- touches sessions (JWT + HttpOnly refresh cookies), so the flush path is
-- unchanged. django_celery_beat tables stay omitted (no beat in the
-- documented runtime; enabling DatabaseScheduler is a documented decision).
--
-- Applied earlier in this script as §15c.

-- v1.2.1 (2026-11-27) — Django Framework Tables (P17 fresh-host remediation)
-- ---------------------------------------------------------------------------
-- §15c: public.django_content_type, public.auth_permission and
-- public.django_migrations, hand-written (SQL-First; MIGRATE = False
-- means Django never creates them). The flush command's post_migrate
-- signal (auth create_permissions) queries django_content_type; on any
-- environment built by the documented setup the table was missing and
-- every transactional pytest teardown ERRORED. Framework tables are
-- global (no RLS) — the §15b token-blacklist posture.
--
-- Applied earlier in this script as §15c.

-- v1.2.0 (2026-11-26) — RLS Completion (H-6 + M-6a remediation, P15 sprint)
-- ---------------------------------------------------------------------------
-- Six tenant-data tables gained working RLS (§17): core.organisation (the
-- §12 policies were inert — RLS was never ENABLED), core.user_organisation,
-- core.role, gst.organisation_peppol_settings, gst.tax_code, audit.event_log
-- (append-only: UPDATE/DELETE refused at the policy layer). The SECURITY
-- DEFINER function audit.log_change now pins search_path = pg_catalog,
-- audit, public. Design tradeoffs documented in §17's header (NULL-context
-- reads on organisation/user_organisation for the pre-context routes; the
-- application layer's membership checks remain the gate there).
--
-- Applied earlier in this script as §17.

-- v1.1.0 (2026-11-21) — Monetary Capacity Widening (H-03 remediation, P3 sprint)
-- ---------------------------------------------------------------------------
-- All 47 monetary columns widened from NUMERIC(10,4) (cap S$999,999.9999) to
-- NUMERIC(19,4) (cap ~10^15). The GST registration threshold is S$1M turnover;
-- the old width could not hold a GST-registered organisation's F5 Box 13
-- revenue or any >= S$1M line/document/journal amount. document_line.quantity
-- and discount_amount included. discount_pct (NUMERIC(5,2)) and
-- exchange_rate (NUMERIC(12,6)) intentionally unchanged. See §16 for the
-- in-place migration (incl. the amount_due generated-column sequence).

-- v1.0.2 (2026-11-21) — JWT Refresh-Token Blacklist (H-05 remediation)
-- ---------------------------------------------------------------
-- Adds the djangorestframework-simplejwt token_blacklist tables as
-- hand-written DDL (SQL-First: the app's bundled migrations are never run;
-- MIGRATE = False). Field definitions mirror
-- rest_framework_simplejwt.token_blacklist.models (5.5.1) mapped onto
-- core.app_user. Placed in the public schema (Django default table names).
--
-- Applied earlier in this script as §15b.

-- v1.0.1 (2026-02-24) — Post-Validation Remediation
-- ---------------------------------------------------
-- 1. CRITICAL: Changed gst.calculate() and gst.calculate_line() from IMMUTABLE
--    to STABLE (they query gst.tax_code table, not truly immutable)
-- 2. CRITICAL: Added is_bcrs_deposit BOOLEAN to invoicing.document_line
--    (Beverage Container Recycling Scheme support, effective Apr 2026)
-- 3. CRITICAL: Added journal balance constraint trigger (trg_journal_line_balance_check)
--    DEFERRABLE INITIALLY DEFERRED — validates balance at transaction commit
-- 4. HIGH: Updated gst.compute_f5_return() to:
--    - Exclude BCRS deposit lines from all F5 boxes
--    - Compute all 15 boxes (added 9-12, 15 for special schemes)
-- 5. HIGH: Converted invoicing.document.amount_due to GENERATED ALWAYS AS
--    (total_amount - amount_paid) STORED — eliminates atomicity risk
-- 6. MEDIUM: Added audit.org_event_log view for org-scoped audit access
-- 7. MEDIUM: Added gst.peppol_transmission_log table for InvoiceNow retry tracking
-- 8. LOW: Added locked_at, locked_by, closed_at, closed_by to core.fiscal_period

-- v1.0.0 (Initial Release)
-- -------------------------
-- Initial schema with core, coa, gst, journal, invoicing, banking, audit schemas
-- Full RLS implementation, double-entry integrity, GST F5 support (boxes 1-8, 13-14)


-- ═══════════════════════════════════════════════════════════════════════════
-- §P249. The GST InvoiceNow coverage ledger rung (v1.2.85 — the
-- 2026-12-18 audit reports' LSG16-H03 High, validated and remediated
-- per docs/REMEDIATION_PLAN_2026-12-18_P249.md). The distinct
-- compliance ledger the audit asked for: one row per covered
-- document, BOTH directions (the supplies AND the purchases),
-- Peppol and non-Peppol, with the statutory deadline pair (P263:
-- pre-filing the FILING DUE date — the statutory outer bound, never
-- the document's own payment term; post-filing the earlier of the
-- ACTUAL filing date and the filing due date), the submission
-- evidence, the honest exclusions, and the never-submitted coverage
-- the transmission log cannot see. The census read 46 → 47/151 at
-- this rung's own era; the LIVE pair is 48/157 (P251's logout-
-- scoping rung) — the census surfaces live in
-- scripts/status_manifest.json + the health checker, never in
-- hand-written era comments (P264/F2, the N-13 fix).
-- ─────────────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS gst.invoicenow_coverage_document (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id              UUID NOT NULL REFERENCES core.organisation(id) ON DELETE RESTRICT,
    gst_return_id       UUID NOT NULL REFERENCES gst.return(id) ON DELETE RESTRICT,
    direction           VARCHAR(8) NOT NULL
                         CHECK (direction IN ('OUTWARD', 'INWARD')),
    channel             VARCHAR(12) NOT NULL
                         CHECK (channel IN ('PEPPOL', 'NON_PEPPOL')),
    document_type       VARCHAR(16) NOT NULL
                         CHECK (document_type IN ('INVOICE', 'CREDIT_NOTE', 'DEBIT_NOTE')),
    document_ref        VARCHAR(50) NOT NULL,
    document_date       DATE NOT NULL,
    counterparty_name   VARCHAR(200) NOT NULL,
    counterparty_uen   VARCHAR(20),
    supply_type         VARCHAR(24) NOT NULL
                         CHECK (supply_type IN ('STANDARD_RATED', 'ZERO_RATED', 'EXEMPT', 'OUT_OF_SCOPE', 'MIXED_REVIEW_REQUIRED', 'UNKNOWN_REVIEW_REQUIRED')),
    -- P281: the component composition (NULL = the family absent)
    component_sr_net    NUMERIC(19,4) NULL,
    component_sr_gst    NUMERIC(19,4) NULL,
    component_zr_net    NUMERIC(19,4) NULL,
    component_zr_gst    NUMERIC(19,4) NULL,
    component_es_net    NUMERIC(19,4) NULL,
    component_es_gst    NUMERIC(19,4) NULL,
    component_os_net    NUMERIC(19,4) NULL,
    component_os_gst    NUMERIC(19,4) NULL,
    net_amount          NUMERIC(19,4) NOT NULL DEFAULT 0,
    gst_amount          NUMERIC(19,4) NOT NULL DEFAULT 0,
    deadline            DATE NOT NULL,
    submitted_at        TIMESTAMPTZ,
    evidence_ref        VARCHAR(100),
    exclusion_reason    TEXT,
    source_document_id  UUID REFERENCES invoicing.document(id) ON DELETE SET NULL,
    created_by_id       UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    -- P279 (the v1.2.93 rung): the controlled supersession family —
    -- declaration_status (the terminal state), the chain's
    -- supersedes_declaration_id, and the reason/at/by columns the
    -- audit report demands
    declaration_status          TEXT NOT NULL DEFAULT 'ACTIVE'
        CONSTRAINT chk_declaration_status
        CHECK (declaration_status IN ('ACTIVE', 'SUPERSEDED')),
    supersedes_declaration_id  UUID REFERENCES gst.invoicenow_coverage_document(id),
    supersession_reason        TEXT,
    superseded_at              TIMESTAMPTZ,
    superseded_by_id           UUID REFERENCES core.app_user(id) ON DELETE SET NULL
);
-- P279: the partial unique — one EFFECTIVE declaration per key (the
-- superseded chain keeps its immutable identity without blocking
-- the successor). A partial unique cannot ride the CREATE TABLE
-- inline or ALTER TABLE ADD CONSTRAINT — the partial form is a
-- UNIQUE INDEX (Django's own UniqueConstraint(condition=) idiom).
ALTER TABLE gst.invoicenow_coverage_document
    DROP CONSTRAINT IF EXISTS uq_invoicenow_coverage_document;
DROP INDEX IF EXISTS gst.uq_invoicenow_coverage_document;
CREATE UNIQUE INDEX uq_invoicenow_coverage_document
    ON gst.invoicenow_coverage_document
    (org_id, gst_return_id, direction, document_type, document_ref)
    WHERE declaration_status = 'ACTIVE';

DROP TRIGGER IF EXISTS trg_invoicenow_coverage_updated_at ON gst.invoicenow_coverage_document;
CREATE TRIGGER trg_invoicenow_coverage_updated_at
    BEFORE UPDATE ON gst.invoicenow_coverage_document
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

CREATE INDEX IF NOT EXISTS idx_invoicenow_coverage_org_return
    ON gst.invoicenow_coverage_document(org_id, gst_return_id);
CREATE INDEX IF NOT EXISTS idx_invoicenow_coverage_deadline
    ON gst.invoicenow_coverage_document(org_id, deadline);

COMMENT ON TABLE gst.invoicenow_coverage_document
    IS 'P249/LSG16-H03 (v1.2.85): the GST InvoiceNow coverage ledger — the distinct compliance ledger for covered supplies AND purchases, including documents not issued through Peppol (the audit''s own remedy''s first item). The deadline is the EARLIER of the return''s actual filing date and its filing due date (the P263 statutory pair — the pre-P263 comment stated the superseded document-due arm; a customer payment term is not an arm of the IRAS rule). The submission status is COMPUTED at the read (the service''s coverage_position): a row without evidence past its deadline is OVERDUE_NEVER_SUBMITTED — the "required documents never attempted" the transmission-log exception queue cannot see. is_configured (the settings row) is the AP presence only; C5/IRAS activation and SG Peppol Directory onboarding are the organisation''s own setup — never verified here (the H03 naming honesty).';
COMMENT ON COLUMN gst.invoicenow_coverage_document.deadline
    IS 'P249/P263: the earlier of the return''s actual filing date and its filing_due_date — IRAS''s InvoiceNow submission deadline rule for covered documents (pre-filing the provisional outer bound IS the filing_due_date; the document''s own due date left the rule at P263).';
COMMENT ON COLUMN gst.invoicenow_coverage_document.evidence_ref
    IS 'P249: the AP/IRAS submission evidence (the Peppol rows carry the transmission log''s iras_submission_id; the non-Peppol declarations carry the org''s own submission receipt).';
COMMENT ON COLUMN gst.invoicenow_coverage_document.exclusion_reason
    IS 'P249: the honest exclusion — why this document is out of the InvoiceNow obligation (an approved-scheme import, an out-of-scope supply). An exclusion without a reason never lands (the row is evidence, never a silent default).';

GRANT SELECT, INSERT, UPDATE ON gst.invoicenow_coverage_document TO ledgersg_app;

-- the RLS posture (the P241 rung's own shape — enabled + forced,
-- three org-scoped policies; NO DELETE: the coverage rows are
-- evidence, the append-only doctrine) + the P133-class audit
-- trigger (the shared immutable-trail writer).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'gst' AND c.relname = 'invoicenow_coverage_document'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE gst.invoicenow_coverage_document ENABLE ROW LEVEL SECURITY;
        ALTER TABLE gst.invoicenow_coverage_document FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P249: RLS enabled on gst.invoicenow_coverage_document';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_invoicenow_coverage ON gst.invoicenow_coverage_document;
DROP POLICY IF EXISTS rls_insert_invoicenow_coverage ON gst.invoicenow_coverage_document;
DROP POLICY IF EXISTS rls_update_invoicenow_coverage ON gst.invoicenow_coverage_document;
-- P285/E2 (v1.2.97): the rebuild's DELETE — the app role's stale-row
-- sweep becomes REAL under FORCE RLS (the pre-P285 shape carried the
-- §3 blanket DELETE grant but NO DELETE policy: every rebuild
-- delete silently deleted 0 rows — the stale source-linked rows
-- lived forever). The P279 doctrine holds: a MANUAL declaration
-- stays append-only to the serving role (the retention operator
-- alone may name a manual row — the purge path; the guard function
-- is the belt under the policy).
-- (the DELETE policy itself lands at the file's END — the fresh
-- load's is_manual ALTER comes later in this file)

CREATE POLICY rls_select_invoicenow_coverage ON gst.invoicenow_coverage_document
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_invoicenow_coverage ON gst.invoicenow_coverage_document
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_invoicenow_coverage ON gst.invoicenow_coverage_document
    FOR UPDATE USING (org_id = core.current_org_id());

-- The P133-class audit trigger: the coverage lifecycle on the
-- immutable trail.
DROP TRIGGER IF EXISTS trg_audit_invoicenow_coverage ON gst.invoicenow_coverage_document;
CREATE TRIGGER trg_audit_invoicenow_coverage
    AFTER INSERT OR UPDATE OR DELETE ON gst.invoicenow_coverage_document
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- the v1.2.85 fresh-boot seed (the ledger family's convention: each
-- rung appends its own row; the apply script's stamp overwrites).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.85', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- ─────────────────────────────────────────────────────────────────────────────
-- §P251. The logout access-token scoping rung (v1.2.86 — the register's
-- last design row, per docs/REMEDIATION_PLAN_2026-12-18_P251.md; the
-- audit family: the five 2026-12-18 reports' "access token survives
-- logout" rows — LSG18-M01 et al). The sid-keyed revocation artifact:
-- one row per logged-out session LINEAGE. The P149 sid claim is
-- minted once per login (apps/core/services/auth_service.py
-- generate_tokens) and PRESERVED by the refresh rotation — every
-- access token in the lineage carries it, so the row needs NO new
-- claims and NO migration of outstanding tokens.
--
-- [CLASSIFICATION: NEW TABLE + RLS + POLICIES — the census moves
-- 47/154 → 48/157]
--
-- (a) the table: UNIQUE (user_id, sid) — the lineage's own identity;
--     NO DELETE (immutable evidence, the P239/P240/P241 precedent).
CREATE TABLE IF NOT EXISTS core.session_revoke (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES core.app_user(id) ON DELETE CASCADE,
    sid         VARCHAR(64) NOT NULL,
    reason      VARCHAR(30) NOT NULL DEFAULT 'LOGOUT',
    revoked_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, sid)
);

CREATE INDEX IF NOT EXISTS idx_session_revoke_lookup
    ON core.session_revoke (user_id, sid);

COMMENT ON TABLE core.session_revoke
    IS 'P251 (v1.2.86): the sid-keyed logout revocation — one row per logged-out session lineage (the P149 sid claim). The resource layer (CORSJWTAuthentication.get_user) refuses every tv-carrying access token whose sid names a revoked lineage (the typed 401 access_revoked, beside the P243 epoch check); the refresh rotation refuses a revoked-lineage refresh token (the cross-artifact fence). Exactly the logged-out lineage dies — the other devices'' sessions (a DIFFERENT sid) keep working (the P105 doctrine: logout is a per-session act, never logout-everywhere — that is the change-password/MFA-event semantics via token_version). NO DELETE — immutable evidence.';
COMMENT ON COLUMN core.session_revoke.sid
    IS 'P251: the P149 session-LINEAGE id — the sid claim minted once per login and preserved by the refresh rotation; the lineage''s own identity, never a global epoch.';
COMMENT ON COLUMN core.session_revoke.reason
    IS 'P251: the emission''s word — LOGOUT at this rung (the operator session-revoke console may carry its own word at a later rung).';

-- (b) the RLS posture — enabled + forced, three user-scoped policies,
--     NO DELETE (immutable evidence; absence is the backstop).
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'core' AND c.relname = 'session_revoke'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE core.session_revoke ENABLE ROW LEVEL SECURITY;
        ALTER TABLE core.session_revoke FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P251: RLS enabled on core.session_revoke';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_session_revoke ON core.session_revoke;
DROP POLICY IF EXISTS rls_insert_session_revoke ON core.session_revoke;
DROP POLICY IF EXISTS rls_update_session_revoke ON core.session_revoke;

CREATE POLICY rls_select_session_revoke ON core.session_revoke
    FOR SELECT USING (user_id = core.current_user_id());
CREATE POLICY rls_insert_session_revoke ON core.session_revoke
    FOR INSERT WITH CHECK (user_id = core.current_user_id());
CREATE POLICY rls_update_session_revoke ON core.session_revoke
    FOR UPDATE USING (user_id = core.current_user_id());

-- The P133-class audit trigger: the revocation lifecycle on the
-- immutable trail.
DROP TRIGGER IF EXISTS trg_audit_session_revoke ON core.session_revoke;
CREATE TRIGGER trg_audit_session_revoke
    AFTER INSERT OR UPDATE OR DELETE ON core.session_revoke
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- The P138 self-contained-rung convention: the explicit app-role grant
-- (the §15 master block covers fresh loads; this covers the ladder
-- re-run on an existing host). NO DELETE — immutable evidence.
GRANT SELECT, INSERT, UPDATE ON core.session_revoke TO ledgersg_app;
REVOKE DELETE ON core.session_revoke FROM ledgersg_app;

-- the v1.2.86 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.86', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- ════════════════════════════════════════════════════════════════════════════
-- SCHEMA RUNG v1.2.87 (2026-12-18, P253 — the TOTP future-window availability
-- fix, audit report _4's LSG18-L06a). ADD COLUMN ONLY — the census HOLDS
-- 48/157 (the P214 app-tier doctrine: an ADD COLUMN rung adds no table, no
-- policy, no audit-covered object). The new column records the ONE-SHOT
-- availability exception's own state: the start of the timestep window a +1
-- (future-skew) acceptance JUMPED OVER — the window whose code was never
-- consumed yet the pre-P253 pin refused it for up to ~30 s (the audit's
-- availability nit). NULL = no pending exception (the standing posture for
-- every pre-rung row and every normal verify). The service sets it on a
-- future-jump acceptance and clears it the moment the skipped window's code
-- is accepted (one-shot: the same window's code cannot verify twice — the
-- anti-replay doctrine holds; self-expiring: a rolled window leaves the
-- column stale and the exception dead). NO policy (the device row is
-- user-owned, the P149 ownership doctrine unchanged); NO audit trigger
-- addition (the verify seam is not a mutation of record; the P184 critical
-- emissions are the audit surface). (b) The P253 legacy recovery-code
-- revocation needs NO rung: the force-re-mint rides the existing revoked_at
-- column (the pre-P145 10-char rows are revoked at the login consume seam
-- — the audit's own named remedy, force re-mint at the next use).
ALTER TABLE core.totp_device
    ADD COLUMN IF NOT EXISTS skipped_window_start TIMESTAMPTZ;

COMMENT ON COLUMN core.totp_device.skipped_window_start IS
    'P253 (v1.2.87): the ONE-SHOT availability exception''s state — the start of the timestep window a +1 (future-skew) acceptance jumped over (NULL = no pending exception). Set at the future-jump acceptance; cleared the moment the skipped window''s code verifies; self-expiring across the window roll. The pre-P253 pin refused the never-consumed current window''s code for up to ~30 s (audit report _4 LSG18-L06a).';

-- the v1.2.87 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.87', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;


-- RUNG v1.2.88 (2026-12-19, P264 — the PR1/PR-2/PR3 validated merge:
-- Wave E's §P264a provenance + immutability, Wave D's §P264b bank
-- import identity). The census HOLDS 48/157 (an ADD COLUMN, two
-- CHECKs, a function, a trigger and two partial unique indexes add
-- no tables and no policies).

-- §P264a (PR-2's RUNG-2, N-10 + A04/A07 + N-03/A06): the EXPLICIT
-- provenance column. Never infer manual rows from source_document_id
-- — that FK is ON DELETE SET NULL, so deleting a source document
-- would silently reclassify a derived row as manual and freeze it
-- forever (the pre-P264 build overwrote every manual-declaration
-- field except evidence_ref on each F5 recompute).
ALTER TABLE gst.invoicenow_coverage_document
    ADD COLUMN IF NOT EXISTS is_manual BOOLEAN NOT NULL DEFAULT FALSE;


-- ============================================================================
-- §P278a — the retention rung's standalone block (P278, report 2's
-- LSG26-M05): the statutory evidence chain's ten FKs flip
-- ON DELETE CASCADE → ON DELETE RESTRICT. An org with live statutory
-- records REFUSES deletion (the IRAS five-year retention doctrine);
-- the archived-org path (is_active=False) is the honest cessation.
-- The ledger families stay CASCADE (their retention is the register's
-- separate design row). A constraint DROP/ADD moves no table, no
-- policy — the census HOLDS 48/157. The held-volume apply path:
-- scripts/apply_p278_rung.py (the pre-flight + the stamp); this
-- block is the fresh-load + psql -f form (IF EXISTS — re-run safe).
-- ============================================================================
ALTER TABLE gst."return"
    DROP CONSTRAINT IF EXISTS return_org_id_fkey;
ALTER TABLE gst."return"
    ADD CONSTRAINT return_org_id_fkey
    FOREIGN KEY (org_id) REFERENCES core.organisation(id)
    ON DELETE RESTRICT;

ALTER TABLE invoicing.document
    DROP CONSTRAINT IF EXISTS document_org_id_fkey;
ALTER TABLE invoicing.document
    ADD CONSTRAINT document_org_id_fkey
    FOREIGN KEY (org_id) REFERENCES core.organisation(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.peppol_transmission_log
    DROP CONSTRAINT IF EXISTS peppol_transmission_log_org_id_fkey;
ALTER TABLE gst.peppol_transmission_log
    ADD CONSTRAINT peppol_transmission_log_org_id_fkey
    FOREIGN KEY (org_id) REFERENCES core.organisation(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.peppol_transmission_log
    DROP CONSTRAINT IF EXISTS peppol_transmission_log_document_id_fkey;
ALTER TABLE gst.peppol_transmission_log
    ADD CONSTRAINT peppol_transmission_log_document_id_fkey
    FOREIGN KEY (document_id) REFERENCES invoicing.document(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.retained_asset
    DROP CONSTRAINT IF EXISTS retained_asset_org_id_fkey;
ALTER TABLE gst.retained_asset
    ADD CONSTRAINT retained_asset_org_id_fkey
    FOREIGN KEY (org_id) REFERENCES core.organisation(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.retained_asset
    DROP CONSTRAINT IF EXISTS retained_asset_return_id_fkey;
ALTER TABLE gst.retained_asset
    ADD CONSTRAINT retained_asset_return_id_fkey
    FOREIGN KEY (return_id) REFERENCES gst."return"(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_org_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_org_id_fkey
    FOREIGN KEY (org_id) REFERENCES core.organisation(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_return_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_return_id_fkey
    FOREIGN KEY (return_id) REFERENCES gst."return"(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.invoicenow_coverage_document
    DROP CONSTRAINT IF EXISTS invoicenow_coverage_document_org_id_fkey;
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT invoicenow_coverage_document_org_id_fkey
    FOREIGN KEY (org_id) REFERENCES core.organisation(id)
    ON DELETE RESTRICT;

ALTER TABLE gst.invoicenow_coverage_document
    DROP CONSTRAINT IF EXISTS invoicenow_coverage_document_gst_return_id_fkey;
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT invoicenow_coverage_document_gst_return_id_fkey
    FOREIGN KEY (gst_return_id) REFERENCES gst."return"(id)
    ON DELETE RESTRICT;

-- v1.2.91 (P275 Wave A — the two-way model's BUILD side): the
-- persisted content identity. content_checksum: a stable 16-hex
-- truncated SHA-256 over the row's own materialised content
-- fields (the P270 comparison basis) — the staleness read's
-- cached basis, never a new rule (the field comparison stays the
-- authority). build_version: the schema version stamped by BOTH
-- writers at materialisation. NULLable: the pre-rung population
-- stays NULL until its next build/declaration.
ALTER TABLE gst.invoicenow_coverage_document
    ADD COLUMN IF NOT EXISTS content_checksum CHAR(16),
    ADD COLUMN IF NOT EXISTS build_version VARCHAR(12);

-- the backfill: rows with no source document but a declaring user
-- are the manual declarations (the pre-rung population; every
-- post-rung manual row carries is_manual = TRUE at insert).
-- PRE-FLIGHT (run before applying to a HELD volume; adjudicate, do
-- not blind-update):
--   SELECT id, document_ref, source_document_id, created_by_id
--     FROM gst.invoicenow_coverage_document
--    WHERE source_document_id IS NULL;
UPDATE gst.invoicenow_coverage_document
   SET is_manual = TRUE
 WHERE source_document_id IS NULL AND created_by_id IS NOT NULL;

COMMENT ON COLUMN gst.invoicenow_coverage_document.is_manual IS
    'P264 (v1.2.88): the EXPLICIT provenance discriminator — TRUE only for manual declarations (declare_document stamps it; the source build never sets it). Never infer from source_document_id (that FK is ON DELETE SET NULL — N-10). A manual row OWNS its identity: the build skips it entirely, and the coverage_guard_manual_evidence trigger makes its UPDATE/DELETE refuse (append-only evidence).';

-- (b) the invariants the table comment already promised (N-03/A06):
-- an exclusion without a reason never lands; only a standard-rated
-- supply carries GST.
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT ck_coverage_exclusion_has_reason
    CHECK (supply_type <> 'OUT_OF_SCOPE'
           OR (exclusion_reason IS NOT NULL AND btrim(exclusion_reason) <> ''));

ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT ck_coverage_gst_only_standard CHECK (supply_type IN ('STANDARD_RATED', 'MIXED_REVIEW_REQUIRED') OR gst_amount = 0);

-- (c) the manual-evidence immutability trigger (the
-- enforce_allocation_append_only idiom): a manual declaration's
-- UPDATE and DELETE refuse at the source — the append-only doctrine
-- the table comment claims. Source-derived rows stay refreshable
-- (is_manual = FALSE) — the build's update_or_create is the legal
-- mutation for exactly those rows. The DELETE grant was never given
-- (the §15 grant lists SELECT/INSERT/UPDATE only) — the trigger is
-- the DB-level guard, not a re-grant.
CREATE OR REPLACE FUNCTION gst.coverage_guard_manual_evidence()
RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        -- v1.2.91 (P275 Wave C — the resolved deletion policy): the
        -- append-only guard is the MANUAL row's own; a SOURCE-LINKED
        -- row is the build's materialisation (not evidence) and the
        -- build's own deletion policy owns it (the ledger mirrors
        -- the return at build time).
        -- P282 (v1.2.96): the AUTHORISED PURGE carve-out — the
        -- manual declaration is statutory evidence too; past the
        -- five-year retention floor the separately authorised purge
        -- (the command's session setting, the audit row riding it)
        -- is the sole deletion path.
        -- P285/E3 (v1.2.97): the GUC's own gate — the carve-out
        -- requires the RETENTION ROLE alongside the setting (the GUC
        -- is settable by any session; only the provisioned operator
        -- role holds the grant), and the floor/hold checks ride the
        -- child guard too (the parent return must be past its floor
        -- and off hold — the Singapore civil date, never the DB
        -- timezone's now()::date).
        IF current_setting('app.retention_purge', true) = 'authorised'
           AND pg_has_role(session_user, 'ledgersg_retention', 'member')
           AND EXISTS (
               SELECT 1 FROM gst."return" r
               WHERE r.id = OLD.gst_return_id
                 AND r.retention_until IS NOT NULL
                 AND r.retention_until
                     <= (now() AT TIME ZONE 'Asia/Singapore')::date
                 AND r.legal_hold = FALSE
           )
        THEN
            RETURN OLD;
        END IF;
        IF OLD.is_manual THEN
            RAISE EXCEPTION
                'gst.invoicenow_coverage_document % is manual evidence — append-only (P264): DELETE never applies (org=%, ref=%).',
                OLD.id, OLD.org_id, OLD.document_ref;
        END IF;
        RETURN OLD;
    END IF;
    IF OLD.is_manual THEN
        -- v1.2.91 (P275 Wave D — the registered UPGRADE seam's DB half):
        -- a manual row's UPDATE is permitted EXACTLY for the ONE-SHOT
        -- evidence fill: evidence_ref/submitted_at may move from NULL
        -- to a value (never re-point); every other column is frozen
        -- (the append-only doctrine intact).
        IF NEW.evidence_ref IS NOT DISTINCT FROM OLD.evidence_ref
           AND NEW.submitted_at IS NOT DISTINCT FROM OLD.submitted_at
           AND to_jsonb(OLD) - 'evidence_ref' - 'submitted_at'
                          - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'evidence_ref' - 'submitted_at'
                            - 'updated_at'
        THEN
            RETURN NEW;  -- the frozen no-op (a touch write with no change)
        END IF;
        IF (NEW.evidence_ref IS DISTINCT FROM OLD.evidence_ref
            AND OLD.evidence_ref IS NULL AND NEW.evidence_ref IS NOT NULL)
           AND to_jsonb(OLD) - 'evidence_ref' - 'submitted_at'
                          - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'evidence_ref' - 'submitted_at'
                            - 'updated_at'
        THEN
            RETURN NEW;  -- the one-shot upgrade (submit_manual_evidence's own carve)
        END IF;
        -- v1.2.93 (P279 — report 2's LSG26-H06): the ONE-SHOT
        -- supersession flip. The terminal state moves ACTIVE →
        -- SUPERSEDED with the reason/at/by columns filling; every
        -- other column stays frozen (the immutable original
        -- doctrine intact — the correction is a NEW successor row,
        -- never an edit of the original's content).
        IF NEW.declaration_status = 'SUPERSEDED'
           AND OLD.declaration_status = 'ACTIVE'
           AND NEW.supersession_reason IS NOT NULL
           AND NEW.superseded_at IS NOT NULL
           AND NEW.superseded_by_id IS NOT NULL
           AND to_jsonb(OLD) - 'declaration_status' - 'supersession_reason'
                          - 'superseded_at' - 'superseded_by_id'
                          - 'evidence_ref' - 'submitted_at' - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'declaration_status' - 'supersession_reason'
                            - 'superseded_at' - 'superseded_by_id'
                            - 'evidence_ref' - 'submitted_at' - 'updated_at'
        THEN
            RETURN NEW;  -- the one-shot supersession flip (the terminal state)
        END IF;
        RAISE EXCEPTION
            'gst.invoicenow_coverage_document % UPDATE refused — a manual declaration is immutable (P264; the carve-outs are the one-shot evidence fill and the one-shot v1.2.93 supersession flip only; org=%, ref=%).',
            OLD.id, OLD.org_id, OLD.document_ref;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_coverage_guard_manual ON gst.invoicenow_coverage_document;
CREATE TRIGGER trg_coverage_guard_manual
    BEFORE UPDATE OR DELETE ON gst.invoicenow_coverage_document
    FOR EACH ROW EXECUTE FUNCTION gst.coverage_guard_manual_evidence();

-- §P264b (PR-2's RUNG-3, A09 + N-04): the bank import identity — TWO
-- partial unique indexes, TWO namespaces (never COALESCE external_id
-- and reference into one expression — a bank reference must not
-- collide with another bank's external identifier), org_id included
-- for the composite tenant convention. Rows with NO identity stay
-- allowed: two identical same-day S$5 charges are legitimate
-- transactions (the description fallback keeps its application-level
-- dedupe). PRE-FLIGHT (run before applying to a HELD volume;
-- existing duplicates are evidence of past double-imports —
-- adjudicate them, never DELETE ... USING blindly on a statutory
-- ledger):
--   SELECT org_id, bank_account_id, transaction_date, amount,
--          btrim(external_id) AS ident, count(*)
--     FROM banking.bank_transaction
--    WHERE external_id IS NOT NULL AND btrim(external_id) <> ''
--    GROUP BY 1,2,3,4,5 HAVING count(*) > 1;
--   SELECT org_id, bank_account_id, transaction_date, amount,
--          btrim(reference) AS ident, count(*)
--     FROM banking.bank_transaction
--    WHERE (external_id IS NULL OR btrim(external_id) = '')
--      AND reference IS NOT NULL AND btrim(reference) <> ''
--    GROUP BY 1,2,3,4,5 HAVING count(*) > 1;
CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_external_identity
    ON banking.bank_transaction
       (org_id, bank_account_id, transaction_date, amount, btrim(external_id))
    WHERE external_id IS NOT NULL AND btrim(external_id) <> '';

CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_reference_identity
    ON banking.bank_transaction
       (org_id, bank_account_id, transaction_date, amount, btrim(reference))
    WHERE (external_id IS NULL OR btrim(external_id) = '')
      AND reference IS NOT NULL AND btrim(reference) <> '';

-- the v1.2.88 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.88', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;


-- RUNG v1.2.89 (2026-12-20, P265 — the standing-register closure,
-- Wave C: the allocation linkage re-pointing guard; R14 M04's
-- residual, the P263 §3 item 5 register row; the P264 wave closed
-- only the coverage sibling of the immutability family).
-- TRIGGER-BODY-ONLY — the census HOLDS 48/157 (a CREATE OR REPLACE
-- FUNCTION moves no table, no policy, no audit-covered object; the
-- P201 v1.2.58 precedent). The historical P245 section above stays
-- verbatim (the rung-ladder doctrine — evidence, never edited); the
-- LAST-occurrence discipline makes THIS block the body a fresh load
-- applies.

-- §P265a: the attach-once linkage guard — each linked_* column may
-- fill from NULL exactly once (the fresh cash-evidence attachment)
-- or hold still; a re-point (value → a DIFFERENT value) and an
-- unlink (value → NULL) refuse at the DB. The fresh-attachment
-- carve-out (the P245 status-unchanged linked_* attachment) keeps
-- its purpose; the evidence re-write closes.
CREATE OR REPLACE FUNCTION gst.enforce_allocation_append_only()
RETURNS trigger AS $$
DECLARE
    v_target_status  TEXT;
    v_target_return   UUID;
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION
            'gst.settlement_allocation % is append-only — settlement evidence is immutable (P239): DELETE never applies; a mistaken allocation is REVERSED by a correction row (reverses_allocation_id), never erased.',
            OLD.id;
    ELSIF TG_OP = 'UPDATE' THEN
        IF OLD.status = NEW.status
           AND to_jsonb(OLD) - 'linked_payment_id'
                        - 'linked_bank_transaction_id'
                        - 'linked_journal_entry_id' - 'linked_at'
                        - 'linked_by' - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'linked_payment_id'
                            - 'linked_bank_transaction_id'
                            - 'linked_journal_entry_id' - 'linked_at'
                            - 'linked_by' - 'updated_at'
           AND (NEW.linked_payment_id IS NOT DISTINCT FROM OLD.linked_payment_id
                OR (OLD.linked_payment_id IS NULL AND NEW.linked_payment_id IS NOT NULL))
           AND (NEW.linked_bank_transaction_id IS NOT DISTINCT FROM OLD.linked_bank_transaction_id
                OR (OLD.linked_bank_transaction_id IS NULL AND NEW.linked_bank_transaction_id IS NOT NULL))
           AND (NEW.linked_journal_entry_id IS NOT DISTINCT FROM OLD.linked_journal_entry_id
                OR (OLD.linked_journal_entry_id IS NULL AND NEW.linked_journal_entry_id IS NOT NULL))
           -- v1.2.90 (P274 — the attribution freeze, the six reports'
           -- convergent DB-01/M01 family): once ANY cash-evidence FK is
           -- attached, the ATTRIBUTION tuple (linked_at/linked_by) is
           -- immutable — the pre-v1.2.90 fast path stripped both from
           -- the jsonb diff and carried no predicate on them, so a
           -- post-attachment rewrite of WHO linked evidence and WHEN
           -- passed the trigger (the audit's direct-SQL exhibit).
           -- Attribution may be set only with the FIRST attachment.
           AND (
                (NEW.linked_at IS NOT DISTINCT FROM OLD.linked_at
                 AND NEW.linked_by IS NOT DISTINCT FROM OLD.linked_by)
                OR (OLD.linked_payment_id IS NULL
                    AND OLD.linked_bank_transaction_id IS NULL
                    AND OLD.linked_journal_entry_id IS NULL)
           )
        THEN
            RETURN NEW;
        END IF;
        IF NOT (OLD.status = 'POSTED' AND NEW.status = 'REVERSED') THEN
            IF OLD.status = NEW.status
               AND (NEW.linked_payment_id IS DISTINCT FROM OLD.linked_payment_id
                    OR NEW.linked_bank_transaction_id IS DISTINCT FROM OLD.linked_bank_transaction_id
                    OR NEW.linked_journal_entry_id IS DISTINCT FROM OLD.linked_journal_entry_id)
            THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation % UPDATE refused — the cash-evidence linkage is ATTACH-ONCE (P265): a linked_* column may fill from NULL exactly once and never re-point or unlink; the correction row (REVERSED + replacement) is the sole remedy.',
                    OLD.id;
            END IF;
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — the ONLY legal mutations are the POSTED to REVERSED correction flip (P239) and the fresh P245 cash-evidence linkage (the status-unchanged linked_* attachment); REVERSED is terminal and a POSTED row''s figures are immutable.',
                OLD.id;
        END IF;
        IF to_jsonb(OLD) - 'status' - 'updated_at'
           IS DISTINCT FROM to_jsonb(NEW) - 'status' - 'updated_at'
        THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — a column beside status/updated_at drifted (P239: the correction flip is the sole figure mutation; the P245 linkage rides its own carve-out); amounts, dates and references never rewrite.',
                OLD.id;
        END IF;
        RETURN NEW;
    ELSE  -- INSERT
        IF NEW.reverses_allocation_id IS NOT NULL THEN
            SELECT status, return_id
              INTO v_target_status, v_target_return
              FROM gst.settlement_allocation
             WHERE id = NEW.reverses_allocation_id;
            IF NOT FOUND OR v_target_status <> 'POSTED' OR v_target_return <> NEW.return_id THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation INSERT refused — the reverses target % must be a POSTED row on the SAME return (P239: the wrong-return and double-reversal forgeries refuse at the source).',
                    NEW.reverses_allocation_id;
            END IF;
        END IF;
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- the v1.2.89 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.89', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.90 (2026-12-20, P274 — the eight independent reports'            ║
-- ║  attribution-freeze closure). The census HOLDS 48/157 (trigger-only).        ║
-- ╚════════════════════════════════════════════════════════════════════════════╝
-- The six-report convergent finding (R1-DB-01 / R2-M01 / R5-R16-M03 /
-- R6-LSG27-M01 / R7-M01 / R8-AUD-M01, each validated at source):
-- gst.enforce_allocation_append_only's fast path stripped
-- linked_at/linked_by from the jsonb comparison and carried NO
-- predicate on them — after the first attachment (and equally on a
-- same-status row), a rewrite of WHO attached the cash evidence and
-- WHEN passed the trigger (the audit's direct-SQL exhibit: a
-- post-attachment linked_by rewrite was accepted). v1.2.90 freezes
-- the attribution tuple once ANY linked_* FK is set; it may be
-- written only WITH the first attachment. The reversal flip's drift
-- check already refuses linked_* mutations there. The base
-- definition above carries the same v2 body (fresh loads); this
-- rung re-applies it for held volumes.
--
-- The same rung aligns audit.append_event's default-org resolution
-- with ORDER BY accepted_at DESC, created_at DESC (the R16-M02
-- determinism arm — the base definition above carries the ordered
-- read; the P274 service-level demotion is the held volumes' primary
-- guard, this read merely stops being arbitrary).

CREATE OR REPLACE FUNCTION gst.enforce_allocation_append_only()
RETURNS trigger AS $$
DECLARE
    v_target_status  TEXT;
    v_target_return   UUID;
BEGIN
    IF TG_OP = 'DELETE' THEN
        -- P282 (v1.2.96): the AUTHORISED PURGE carve-out — the sole
        -- deletion path (past the five-year retention floor, the
        -- separately authorised purge command's session setting)
        -- P285/E3 (v1.2.97): the GUC's own gate — the carve-out
        -- requires the RETENTION ROLE alongside the setting (the GUC
        -- is settable by any session; only the provisioned operator
        -- role holds the grant), and the floor/hold checks ride the
        -- child guard too (the parent return must be past its floor
        -- and off hold — the Singapore civil date, never the DB
        -- timezone's now()::date).
        IF current_setting('app.retention_purge', true) = 'authorised'
           AND pg_has_role(session_user, 'ledgersg_retention', 'member')
           AND EXISTS (
               SELECT 1 FROM gst."return" r
               WHERE r.id = OLD.return_id
                 AND r.retention_until IS NOT NULL
                 AND r.retention_until
                     <= (now() AT TIME ZONE 'Asia/Singapore')::date
                 AND r.legal_hold = FALSE
           )
        THEN
            RETURN OLD;
        END IF;
        RAISE EXCEPTION
            'gst.settlement_allocation % is append-only — settlement evidence is immutable (P239): DELETE never applies; a mistaken allocation is REVERSED by a correction row (reverses_allocation_id), never erased.',
            OLD.id;
    ELSIF TG_OP = 'UPDATE' THEN
        IF OLD.status = NEW.status
           AND to_jsonb(OLD) - 'linked_payment_id'
                        - 'linked_bank_transaction_id'
                        - 'linked_journal_entry_id' - 'linked_at'
                        - 'linked_by' - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'linked_payment_id'
                            - 'linked_bank_transaction_id'
                            - 'linked_journal_entry_id' - 'linked_at'
                            - 'linked_by' - 'updated_at'
           AND (NEW.linked_payment_id IS NOT DISTINCT FROM OLD.linked_payment_id
                OR (OLD.linked_payment_id IS NULL AND NEW.linked_payment_id IS NOT NULL))
           AND (NEW.linked_bank_transaction_id IS NOT DISTINCT FROM OLD.linked_bank_transaction_id
                OR (OLD.linked_bank_transaction_id IS NULL AND NEW.linked_bank_transaction_id IS NOT NULL))
           AND (NEW.linked_journal_entry_id IS NOT DISTINCT FROM OLD.linked_journal_entry_id
                OR (OLD.linked_journal_entry_id IS NULL AND NEW.linked_journal_entry_id IS NOT NULL))
           -- v1.2.90: the attribution freeze — see the rung header
           AND (
                (NEW.linked_at IS NOT DISTINCT FROM OLD.linked_at
                 AND NEW.linked_by IS NOT DISTINCT FROM OLD.linked_by)
                OR (OLD.linked_payment_id IS NULL
                    AND OLD.linked_bank_transaction_id IS NULL
                    AND OLD.linked_journal_entry_id IS NULL)
           )
        THEN
            RETURN NEW;
        END IF;
        IF NOT (OLD.status = 'POSTED' AND NEW.status = 'REVERSED') THEN
            IF OLD.status = NEW.status
               AND (NEW.linked_payment_id IS DISTINCT FROM OLD.linked_payment_id
                    OR NEW.linked_bank_transaction_id IS DISTINCT FROM OLD.linked_bank_transaction_id
                    OR NEW.linked_journal_entry_id IS DISTINCT FROM OLD.linked_journal_entry_id)
            THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation % UPDATE refused — the cash-evidence linkage is ATTACH-ONCE (P265): a linked_* column may fill from NULL exactly once and never re-point or unlink; the correction row (REVERSED + replacement) is the sole remedy.',
                    OLD.id;
            END IF;
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — the ONLY legal mutations are the POSTED to REVERSED correction flip (P239) and the fresh P245 cash-evidence linkage (the status-unchanged linked_* attachment); REVERSED is terminal and a POSTED row''s figures are immutable.',
                OLD.id;
        END IF;
        IF to_jsonb(OLD) - 'status' - 'updated_at'
           IS DISTINCT FROM to_jsonb(NEW) - 'status' - 'updated_at'
        THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — a column beside status/updated_at drifted (P239: the correction flip is the sole figure mutation; the P245 linkage rides its own carve-out); amounts, dates and references never rewrite.',
                OLD.id;
        END IF;
        RETURN NEW;
    ELSE  -- INSERT
        IF NEW.reverses_allocation_id IS NOT NULL THEN
            SELECT status, return_id
              INTO v_target_status, v_target_return
              FROM gst.settlement_allocation
             WHERE id = NEW.reverses_allocation_id;
            IF NOT FOUND OR v_target_status <> 'POSTED' OR v_target_return <> NEW.return_id THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation INSERT refused — the reverses target % must be a POSTED row on the SAME return (P239: the wrong-return and double-reversal forgeries refuse at the source).',
                    NEW.reverses_allocation_id;
            END IF;
        END IF;
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- the 1.2.90 seed (P285/F4, report 6's M09): this is the RUNG STANDALONE block's own seed — the documented standalone-upgrade apply (psql -f on this section) stamps STANDALONE-UPGRADE provenance, never FRESH-BOOT (a held volume's upgrade is not a fresh boot; the checksum sentinel stays FRESH-BOOT — the apply script's stamp overwrites the row with the live hash).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.90', 'FRESH-BOOT', 'STANDALONE-UPGRADE')
ON CONFLICT (version) DO NOTHING;


-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.91 (2026-12-20, P275 — the two-way model's BUILD side).           ║
-- ║  The census HOLDS 48/157 (two columns + a trigger body).                     ║
-- ╚════════════════════════════════════════════════════════════════════════════╝
-- The registered model's landing (docs/REMEDIATION_PLAN_2026-12-20_P275.md):
-- (a) the persisted content identity — gst.invoicenow_coverage_document
-- gains content_checksum CHAR(16) (a stable 16-hex truncated SHA-256
-- over the materialised content fields — the P270 comparison basis)
-- + build_version VARCHAR(12) (the schema version at materialisation;
-- both writers stamp them); (b) the manual-evidence ONE-SHOT upgrade
-- carve-out — gst.coverage_guard_manual_evidence permits a manual
-- row's evidence_ref/submitted_at fill from NULL exactly once, every
-- other column frozen (the append-only doctrine intact). The base
-- definitions above carry the same bodies (fresh loads); this rung
-- re-applies them for held volumes.

ALTER TABLE gst.invoicenow_coverage_document
    ADD COLUMN IF NOT EXISTS content_checksum CHAR(16),
    ADD COLUMN IF NOT EXISTS build_version VARCHAR(12);

CREATE OR REPLACE FUNCTION gst.coverage_guard_manual_evidence()
RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        -- v1.2.91 (P275 Wave C — the resolved deletion policy): the
        -- append-only guard is the MANUAL row's own; a SOURCE-LINKED
        -- row is the build's materialisation (not evidence) and the
        -- build's own deletion policy owns it (the ledger mirrors
        -- the return at build time).
        -- P282 (v1.2.96): the AUTHORISED PURGE carve-out — the
        -- manual declaration is statutory evidence too; past the
        -- five-year retention floor the separately authorised purge
        -- (the command's session setting, the audit row riding it)
        -- is the sole deletion path.
        -- P285/E3 (v1.2.97): the GUC's own gate — the carve-out
        -- requires the RETENTION ROLE alongside the setting (the GUC
        -- is settable by any session; only the provisioned operator
        -- role holds the grant), and the floor/hold checks ride the
        -- child guard too (the parent return must be past its floor
        -- and off hold — the Singapore civil date, never the DB
        -- timezone's now()::date).
        IF current_setting('app.retention_purge', true) = 'authorised'
           AND pg_has_role(session_user, 'ledgersg_retention', 'member')
           AND EXISTS (
               SELECT 1 FROM gst."return" r
               WHERE r.id = OLD.gst_return_id
                 AND r.retention_until IS NOT NULL
                 AND r.retention_until
                     <= (now() AT TIME ZONE 'Asia/Singapore')::date
                 AND r.legal_hold = FALSE
           )
        THEN
            RETURN OLD;
        END IF;
        IF OLD.is_manual THEN
            RAISE EXCEPTION
                'gst.invoicenow_coverage_document % is manual evidence — append-only (P264): DELETE never applies (org=%, ref=%).',
                OLD.id, OLD.org_id, OLD.document_ref;
        END IF;
        RETURN OLD;
    END IF;
    IF OLD.is_manual THEN
        -- v1.2.91 (P275 Wave D — the registered UPGRADE seam's DB half):
        -- a manual row's UPDATE is permitted EXACTLY for the ONE-SHOT
        -- evidence fill: evidence_ref/submitted_at may move from NULL
        -- to a value (never re-point); every other column is frozen
        -- (the append-only doctrine intact).
        IF NEW.evidence_ref IS NOT DISTINCT FROM OLD.evidence_ref
           AND NEW.submitted_at IS NOT DISTINCT FROM OLD.submitted_at
           AND to_jsonb(OLD) - 'evidence_ref' - 'submitted_at'
                          - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'evidence_ref' - 'submitted_at'
                            - 'updated_at'
        THEN
            RETURN NEW;  -- the frozen no-op (a touch write with no change)
        END IF;
        IF (NEW.evidence_ref IS DISTINCT FROM OLD.evidence_ref
            AND OLD.evidence_ref IS NULL AND NEW.evidence_ref IS NOT NULL)
           AND to_jsonb(OLD) - 'evidence_ref' - 'submitted_at'
                          - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'evidence_ref' - 'submitted_at'
                            - 'updated_at'
        THEN
            RETURN NEW;  -- the one-shot upgrade (submit_manual_evidence's own carve)
        END IF;
        -- v1.2.93 (P279 — report 2's LSG26-H06): the ONE-SHOT
        -- supersession flip. The terminal state moves ACTIVE →
        -- SUPERSEDED with the reason/at/by columns filling; every
        -- other column stays frozen (the immutable original
        -- doctrine intact — the correction is a NEW successor row,
        -- never an edit of the original's content).
        IF NEW.declaration_status = 'SUPERSEDED'
           AND OLD.declaration_status = 'ACTIVE'
           AND NEW.supersession_reason IS NOT NULL
           AND NEW.superseded_at IS NOT NULL
           AND NEW.superseded_by_id IS NOT NULL
           AND to_jsonb(OLD) - 'declaration_status' - 'supersession_reason'
                          - 'superseded_at' - 'superseded_by_id'
                          - 'evidence_ref' - 'submitted_at' - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'declaration_status' - 'supersession_reason'
                            - 'superseded_at' - 'superseded_by_id'
                            - 'evidence_ref' - 'submitted_at' - 'updated_at'
        THEN
            RETURN NEW;  -- the one-shot supersession flip (the terminal state)
        END IF;
        RAISE EXCEPTION
            'gst.invoicenow_coverage_document % UPDATE refused — a manual declaration is immutable (P264; the carve-outs are the one-shot evidence fill and the one-shot v1.2.93 supersession flip only; org=%, ref=%).',
            OLD.id, OLD.org_id, OLD.document_ref;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- the 1.2.91 seed (P285/F4, report 6's M09): this is the RUNG STANDALONE block's own seed — the documented standalone-upgrade apply (psql -f on this section) stamps STANDALONE-UPGRADE provenance, never FRESH-BOOT (a held volume's upgrade is not a fresh boot; the checksum sentinel stays FRESH-BOOT — the apply script's stamp overwrites the row with the live hash).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.91', 'FRESH-BOOT', 'STANDALONE-UPGRADE')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.92 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.92', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.93 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.93', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.94 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.94', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.95 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.95', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.96 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.96', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.97 fresh-boot seed (P285 — the RLS purge rung: the
-- coverage DELETE policy (the rebuild's stale-row sweep becomes
-- real; a manual declaration stays append-only), the retention
-- guards' role gate (pg_has_role alongside the GUC; the floor/hold
-- checks ride every child guard; the SGT civil date basis), the
-- ledgersg_retention operator role with narrow DELETE grants. The
-- census MOVES 48/157 → 48/158 (one DELETE policy).)
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.97', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- P285/E3 (v1.2.97) — the retention operator role: the AUTHORISED-
-- PURGE guards require pg_has_role(session_user, 'ledgersg_retention',
-- 'member') ALONGSIDE the app.retention_purge setting (the GUC is
-- settable by any session; the role is the operator's own). NOLOGIN;
-- narrow DELETE grants on the retention families only. The dev/test
-- role keeps its posture (the membership grant below is guarded by
-- the role's existence — the sandbox demo posture per the owner's
-- instruction); ledgersg_app NEVER holds it — the one-line tamper
-- switch dies for the serving role in production.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'ledgersg_retention') THEN
        CREATE ROLE ledgersg_retention NOLOGIN;
    END IF;
END $$;
GRANT DELETE ON gst."return" TO ledgersg_retention;
GRANT DELETE ON gst.invoicenow_coverage_document TO ledgersg_retention;
GRANT DELETE ON gst.settlement_allocation TO ledgersg_retention;
GRANT DELETE ON gst.retained_asset TO ledgersg_retention;
GRANT DELETE ON gst.reminder_delivery TO ledgersg_retention;
DO $$
BEGIN
    IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'ledgersg') THEN
        GRANT ledgersg_retention TO ledgersg;
    END IF;
END $$;

-- P285/E2 (v1.2.97): the coverage DELETE policy — placed at the
-- file's END because the fresh load's is_manual ALTER lands later
-- than the base policy block above (the held-volume rung applies
-- it directly)
DROP POLICY IF EXISTS rls_delete_invoicenow_coverage ON gst.invoicenow_coverage_document;
CREATE POLICY rls_delete_invoicenow_coverage ON gst.invoicenow_coverage_document
    FOR DELETE USING (
        org_id = core.current_org_id()
        AND (
            NOT is_manual
            OR pg_has_role(session_user, 'ledgersg_retention', 'member')
        )
    );

-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.98 (2026-12-22, P286 — the registered rung family).               ║
-- ║  The census HOLDS 48 objects / 158 policies.                                 ║
-- ╚════════════════════════════════════════════════════════════════════════════╝
-- The three registered arms (docs/REMEDIATION_PLAN_2026-12-22_P286.md
-- §1 Wave D): (a) the six auth-table DELETE REVOKEs (§15's canonical
-- block above carries them for fresh loads; this section re-applies
-- for held volumes — report 5's H-04 extension, the least-privilege
-- answer, no code path deletes these rows); (b) the one-default
-- partial unique index — the duplicate ADJUDICATION first (demote
-- all-but-newest per user: a pre-P285 held volume can carry legacy
-- multi-default rows), then the index (report 4's F-M01 schema half);
-- (c) journal.entry's org FK CASCADE → RESTRICT (report 5's L-01 —
-- the immutable GL never reads as org-delete-cascadable; the
-- no-delete trigger stays belt-and-braces; the retention path is
-- untouched: per-row, its own role + guards).

-- (a) the six REVOKEs (idempotent — a REVOKE of a privilege the role
-- lacks is a no-op)
REVOKE DELETE ON core.totp_device FROM ledgersg_app;
REVOKE DELETE ON core.totp_recovery_code FROM ledgersg_app;
REVOKE DELETE ON core.webauthn_credential FROM ledgersg_app;
REVOKE DELETE ON core.webauthn_challenge FROM ledgersg_app;
REVOKE DELETE ON core.password_reset_token FROM ledgersg_app;
REVOKE DELETE ON core.email_verification_token FROM ledgersg_app;

-- (b1) the duplicate adjudication — keep exactly ONE default per user
-- (the newest by accepted_at, then created_at, then id — the
-- deterministic keeper; every other default row demotes). Idempotent:
-- a compliant volume demotes nothing.
UPDATE core.user_organisation m
SET is_default = FALSE, updated_at = now()
WHERE m.is_default
  AND m.id <> (
      SELECT k.id FROM core.user_organisation k
      WHERE k.user_id = m.user_id AND k.is_default
      ORDER BY COALESCE(k.accepted_at, k.created_at) DESC,
               k.created_at DESC, k.id DESC
      LIMIT 1
  );

-- (b2) the one-default partial unique index
CREATE UNIQUE INDEX IF NOT EXISTS uq_user_organisation_one_default
    ON core.user_organisation (user_id) WHERE is_default;

-- (c) the journal.entry org FK swap — drop whatever org FK the volume
-- carries (the fresh load's inline RESTRICT included — idempotent),
-- re-add as RESTRICT. A dirty volume (orphaned entries — the test
-- DB's committed-outside-the-test-transaction rows) falls back to
-- NOT VALID: the forward protection holds (every VALID reference
-- RESTRICTS the org delete), and NO statutory record is ever deleted
-- to make a constraint land.
DO $$
DECLARE
    fk_name TEXT;
    orphan_count BIGINT;
BEGIN
    FOR fk_name IN
        SELECT conname FROM pg_constraint
        WHERE conrelid = 'journal.entry'::regclass
          AND contype = 'f'
          AND confrelid = 'core.organisation'::regclass
          AND conkey = ARRAY[
              (SELECT attnum FROM pg_attribute
               WHERE attrelid = 'journal.entry'::regclass
                 AND attname = 'org_id')
          ]::smallint[]
    LOOP
        EXECUTE format('ALTER TABLE journal.entry DROP CONSTRAINT %I', fk_name);
    END LOOP;
    BEGIN
        ALTER TABLE journal.entry ADD CONSTRAINT journal_entry_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT;
    EXCEPTION WHEN foreign_key_violation THEN
        SELECT count(*) INTO orphan_count FROM journal.entry e
        WHERE NOT EXISTS (
            SELECT 1 FROM core.organisation o WHERE o.id = e.org_id
        );
        RAISE NOTICE
            'P286/D3: % orphaned journal.entry rows — the FK lands NOT VALID (forward-enforced; validate after the cleanup)',
            orphan_count;
        ALTER TABLE journal.entry ADD CONSTRAINT journal_entry_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT NOT VALID;
    END;
END $$;

-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.99 (2026-12-22, P288 — the recovery's own honesty).               ║
-- ║  The census HOLDS 48 objects / 158 policies.                                 ║
-- ╚══════════════════════════════════════════════════════════════════════════════╝
-- The one arm (docs/REMEDIATION_PLAN_2026-12-22_P288.md §1 Wave
-- A9): the audit vocabulary's CHECK re-derives with the --verify
-- recovery arm's own action word RETENTION_PURGE_RECOVERED — the
-- P287 two-phase purge's resumable-publish recovery completed
-- archives with NO audit row (the P126 doctrine violated: an
-- unauditable privileged mutation does not happen). The fresh
-- re-derive carries the word at EVERY action-CHECK site (the
-- single-source doctrine; the p103/p222 gates hold). A CHECK word
-- moves no table, no policy — the census holds.

ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        -- P211 (v1.2.65): the recovery-code consume word (the single-
        -- source doctrine).
        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK',
        -- P240 (v1.2.79): the claim-then-verify lifecycle
        -- vocabulary — the operator verify/transfer/release
        -- evidence words (every action-CHECK site identical).
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        -- P241 (v1.2.80): the sole-filer break-glass lifecycle
        -- vocabulary — the explicit act, the filing that rode it,
        -- the independent review, the cancellation (every
        -- action-CHECK site identical).
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        -- P282 (v1.2.96): the retention policy's operator-shell
        -- vocabulary — the authorised post-floor purge + the legal
        -- hold's own toggle (every action-CHECK site identical).
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        -- P288 (v1.2.99): the --verify recovery arm's own action
        -- word — the resumable-publish recovery completes a
        -- committed purge from the surviving staging sibling, and
        -- the completion lands its own CRITICAL audit row (every
        -- action-CHECK site identical).
        'RETENTION_PURGE_RECOVERED'
    ));

-- the v1.2.98 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.98', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.99 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.99', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.100 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.100', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.101 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.101', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.102 fresh-boot seed (the ledger family's convention).
-- P318/D (the 2026-12-27 audit report 3's L-01): the pre-fix block
-- inserted 1.2.103 under the 1.2.102 comment — a fresh boot's rung
-- ledger skipped 1.2.102 entirely (an upgraded volume carries both
-- rows; a fresh one carried only 1.2.103). The rung row now lands
-- with its own convention block; the E111 numeric-tuple gate was
-- silent either way (the MAX matched the header) but the ledger's
-- own per-rung history was wrong.
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.102', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.103 fresh-boot seed (the ledger family's convention).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.103', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.104 fresh-boot seed (the ledger family's convention: the
-- file's OWN header rung lands with the sentinel checksum).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.104', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.100 (2026-12-23, P294 — the payment's own retention).             ║
-- ║  The census HOLDS 48 objects / 158 policies.                                 ║
-- ╚══════════════════════════════════════════════════════════════════════════════╝
-- The one arm (docs/REMEDIATION_PLAN_2026-12-23_P294.md §1 Wave
-- D1, report 5 L-01 open half): the banking.payment org FK CASCADE →
-- RESTRICT — the v1.2.98 (c) arm identical DO-block shape (the
-- immutable statutory payment record never reads as
-- org-delete-cascadable; no code path deletes organisations — the
-- lifecycle is soft-deactivate; the retention purge path is
-- untouched: per-row, its own role + guards).

-- the banking.payment org FK swap — drop whatever org FK the volume
-- carries (the fresh load's inline RESTRICT included — idempotent),
-- re-add as RESTRICT. A dirty volume (orphaned payments) falls back
-- to NOT VALID: the forward protection holds (every VALID reference
-- RESTRICTS the org delete), and NO statutory record is ever deleted
-- to make a constraint land (the v1.2.98 doctrine).
DO $$
DECLARE
    fk_name TEXT;
    orphan_count BIGINT;
BEGIN
    FOR fk_name IN
        SELECT conname FROM pg_constraint
        WHERE conrelid = 'banking.payment'::regclass
          AND contype = 'f'
          AND confrelid = 'core.organisation'::regclass
          AND conkey = ARRAY[
              (SELECT attnum FROM pg_attribute
               WHERE attrelid = 'banking.payment'::regclass
                 AND attname = 'org_id')
          ]::smallint[]
    LOOP
        EXECUTE format('ALTER TABLE banking.payment DROP CONSTRAINT %I', fk_name);
    END LOOP;
    BEGIN
        ALTER TABLE banking.payment ADD CONSTRAINT banking_payment_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT;
    EXCEPTION WHEN foreign_key_violation THEN
        SELECT count(*) INTO orphan_count FROM banking.payment p
        WHERE NOT EXISTS (
            SELECT 1 FROM core.organisation o WHERE o.id = p.org_id
        );
        RAISE NOTICE
            'P294/D1: % orphaned banking.payment rows — the FK lands NOT VALID (forward-enforced; validate after the cleanup)',
            orphan_count;
        ALTER TABLE banking.payment ADD CONSTRAINT banking_payment_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT NOT VALID;
    END;
END $$;


-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.101 (2026-12-23, P295 — the recovery's own completion).           ║
-- ║  The census HOLDS 48 objects / 158 policies.                                 ║
-- ╚══════════════════════════════════════════════════════════════════════════════╝
-- The one arm (docs/REMEDIATION_PLAN_2026-12-23_P295.md §1 Wave
-- D1, the P294 register's standing row): the PARTIAL unique index
-- on the recovery row's completion link — the retention-purge
-- recovery audit row (RETENTION_PURGE_RECOVERED) carried
-- idempotency only at the application layer (the check-then-emit
-- guard; its own docstring names the residual: both racers check
-- before either commits). The DB layer decides now: ONE recovery
-- row per completed purge row, ever. The dirty-volume doctrine
-- applies verbatim (the v1.2.98/v1.2.100 family): audit rows are
-- immutable and NO-DELETE — the rung counts existing duplicates
-- FIRST; zero creates the index; more answers the
-- duplicate-evidence NOTICE and skips. Never deletes a statutory
-- audit row to land a constraint.

DO $$
DECLARE
    duplicate_count BIGINT;
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_indexes
        WHERE schemaname = 'audit'
          AND indexname = 'uq_event_log_recovery_completes'
    ) THEN
        RAISE NOTICE
            'P295/D1: uq_event_log_recovery_completes already present — the idempotent no-op';
        RETURN;
    END IF;
    SELECT count(*) INTO duplicate_count
    FROM (
        SELECT new_data ->> 'completes' AS link
        FROM audit.event_log
        WHERE action = 'RETENTION_PURGE_RECOVERED'
          AND new_data ->> 'completes' IS NOT NULL
        GROUP BY new_data ->> 'completes'
        HAVING count(*) > 1
    ) d;
    IF duplicate_count > 0 THEN
        RAISE NOTICE
            'P295/D1: % completion links already carry duplicate RETENTION_PURGE_RECOVERED rows — the index is SKIPPED (the duplicate-evidence posture; audit rows are immutable and never deleted to land a constraint); reconcile the duplicates by hand, then re-run',
            duplicate_count;
        RETURN;
    END IF;
    CREATE UNIQUE INDEX uq_event_log_recovery_completes
        ON audit.event_log ((new_data ->> 'completes'))
        WHERE action = 'RETENTION_PURGE_RECOVERED';
END $$;


-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.102 (2026-12-26, P310 — the apportionment's own provenance).      ║
-- ║  The census HOLDS 48 objects / 158 policies.                                 ║
-- ╚══════════════════════════════════════════════════════════════════════════════╝
-- The one arm (docs/REMEDIATION_PLAN_2026-12-26_P310.md §1 Wave
-- C1, the 2026-12-26 audit reports 4/5's H-02/H-03 row, r4
-- verified live): journal.entry.source_type gains
-- 'GST_APPORTIONMENT' — the honest provenance for the filing
-- seam's statutory adjustment entry (the P109 register's own
-- "the operator books the input-tax adjustment journal" landed at
-- the platform seam: Dr 1600 / Cr the residual pool's expense
-- accounts pro-rata, largest-remainder to the exact total; the
-- amendment seam posts its reversal). The CHECK move changes
-- neither the object nor the policy count — the census HOLDS
-- 48/158 (the p294/p295 precedent). Idempotent: the constraint
-- already carrying the value answers the no-op NOTICE; every
-- existing source_type value stays valid (the list is a superset).

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'journal.entry'::regclass
          AND conname = 'entry_source_type_check'
          AND pg_get_constraintdef(oid) LIKE '%GST_APPORTIONMENT%'
    ) THEN
        RAISE NOTICE
            'P310/C1: entry_source_type_check already carries GST_APPORTIONMENT — the idempotent no-op';
    ELSE
        ALTER TABLE journal.entry DROP CONSTRAINT entry_source_type_check;
        ALTER TABLE journal.entry ADD CONSTRAINT entry_source_type_check
            CHECK (source_type IN (
                'MANUAL', 'SALES_INVOICE', 'PURCHASE_INVOICE',
                'SALES_CREDIT_NOTE', 'PURCHASE_CREDIT_NOTE',
                'SALES_DEBIT_NOTE', 'PURCHASE_DEBIT_NOTE',
                'PAYMENT_RECEIVED', 'PAYMENT_MADE',
                'BANK_FEE', 'FX_REVALUATION',
                'YEAR_END', 'OPENING_BALANCE', 'REVERSAL',
                'GST_APPORTIONMENT'
            ));
    END IF;
END $$;



-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.108 (2026-12-30, P332 — the posture rung: VALIDATE + REVOKE).    ║
-- ║  RUNG v1.2.107 (2026-12-30, P331 — the audit auth-shape vocabulary word).   ║
-- ║  RUNG v1.2.106 (2026-12-29, P325 — the statutory-retention RESTRICT five).  ║
-- ║  RUNG v1.2.105 (2026-12-29, P324 — the filing-evidence integrity columns).  ║
-- ║  RUNG v1.2.104 (2026-12-27, P318 — the fresh-boot 1.2.102 ledger-seed row). ║
-- ║  The census HOLDS 48 objects / 158 policies.                                ║
-- ╚══════════════════════════════════════════════════════════════════════════════╝
-- The P332 arm (docs/REMEDIATION_PLAN_2026-12-30_P332.md §1 B — r4's
-- S-1 + S-5, validated live): the posture rung. chk_igds_evidence is
-- VALIDATED (the P221 grandfathering is over — zero violating rows on
-- every live volume at P332; a violating row refuses the rung loudly,
-- never a silent skip); the dead table-level INSERT grant of
-- ledgersg_app on audit.event_log is REVOKED (both writers are SECURITY
-- DEFINER). Idempotent: a validated constraint and an absent grant
-- answer the no-op NOTICE. The held-volume apply path is
-- scripts/apply_p332_rung.py (the twin-source doctrine — the block
-- below verbatim). Census-blind — the census HOLDS 48/158.

-- The P331 arm (docs/REMEDIATION_PLAN_2026-12-30_P331.md §1 A, r4's
-- L-06, validated live): a FUNCTION-BODY rung — the §9 audit.append_event
-- definition above is re-created with RECOVERY_CODE_USED joined to the
-- core.app_user auth-shape whitelist (the CHECK vocabulary carried the
-- word; the definer's own list lagged it, so the consume path's emission
-- was refused 42501 and dropped fail-open). The held-volume apply path
-- is scripts/apply_p331_rung.py — it extracts THIS file's LAST
-- append_event definition verbatim (the p274 doctrine: never a second
-- source) and re-creates the function; a fresh load already carries
-- the body. A function-body move is census-blind — the census HOLDS
-- 48/158.

-- The P325 Wave C arm (docs/REMEDIATION_PLAN_2026-12-29_P325.md §1 Wave C, the
-- 2026-12-28 audit report 5's L-4, validated live: 18 org FKs still CASCADE):
-- the five STATUTORY-EVIDENCE org FKs move CASCADE -> RESTRICT — core
-- .consent_record (the PDPA consent evidence), core.pdpa_breach_log (the
-- breach assessment records), core.filing_break_glass (the break-glass
-- audit trail), core.uen_claim (the UEN identity-claim evidence), gst
-- .reminder_delivery (the statutory reminder delivery log). The
-- cascade-intended THIRTEEN (the L-4 classification, documented at the
-- v1.2.106 changelog row): banking.bank_account, coa.account, core
-- .document_sequence, core.email_invitation, core.exchange_rate, core
-- .fiscal_period, core.fiscal_year, core.organisation_setting, core
-- .role, core.user_organisation, gst.organisation_peppol_settings,
-- gst.tax_code, invoicing.contact — the intended org-teardown shape
-- (the EMPTY-org lane only; the downstream NO ACTION web — journal
-- .line -> coa.account, journal.entry -> the fiscal pair — already
-- refuses the deletion for any org with history). The ORM PROTECT
-- mirrors land on the five models the same rung (the P282/P318/P324
-- convention — the collector never deletes the evidence rows). Five
-- FK-action moves are census-blind — the census HOLDS 48/158.

DO $$
DECLARE
    t record;
BEGIN
    FOR t IN
        SELECT tbl, fkey FROM (VALUES
            ('core.consent_record', 'consent_record_org_id_fkey'),
            ('core.pdpa_breach_log', 'pdpa_breach_log_org_id_fkey'),
            ('core.filing_break_glass', 'filing_break_glass_org_id_fkey'),
            ('core.uen_claim', 'uen_claim_org_id_fkey'),
            ('gst.reminder_delivery', 'reminder_delivery_org_id_fkey')
        ) AS v(tbl, fkey)
    LOOP
        IF EXISTS (
            SELECT 1 FROM pg_constraint
            WHERE conrelid = t.tbl::regclass
              AND conname = t.fkey
              AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'
        ) THEN
            RAISE NOTICE 'P325: % org FK already RESTRICT — the idempotent no-op', t.tbl;
        ELSE
            EXECUTE format(
                'ALTER TABLE %s DROP CONSTRAINT IF EXISTS %I',
                t.tbl, t.fkey
            );
            EXECUTE format(
                'ALTER TABLE %s ADD CONSTRAINT %I '
                'FOREIGN KEY (org_id) REFERENCES core.organisation(id) '
                'ON DELETE RESTRICT',
                t.tbl, t.fkey
            );
        END IF;
    END LOOP;
END $$;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'chk_igds_evidence'
          AND conrelid = 'core.organisation'::regclass
          AND NOT convalidated
    ) THEN
        ALTER TABLE core.organisation VALIDATE CONSTRAINT chk_igds_evidence;
        RAISE NOTICE 'P332: chk_igds_evidence VALIDATED';
    ELSE
        RAISE NOTICE 'P332: chk_igds_evidence already validated — the idempotent no-op';
    END IF;
    REVOKE INSERT ON audit.event_log FROM ledgersg_app;
    RAISE NOTICE 'P332: audit.event_log INSERT revoked from ledgersg_app';
END $$;

-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.105 (2026-12-29, P324 — the filing-evidence integrity columns).  ║
-- ║  RUNG v1.2.104 (2026-12-27, P318 — the fresh-boot 1.2.102 ledger-seed row). ║
-- ║  RUNG v1.2.103 (2026-12-27, P312 — the statutory-evidence org-FK RESTRICT). ║
-- ║  The census HOLDS 48 objects / 158 policies.                                ║
-- ╚════════════════════════════════════════════════════════════════════════════╝
-- The P324 Wave A arm (docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave A,
-- the 2026-12-28 audit report 5's N-2, re-validated at source this session):
-- the two evidence columns the declaration-snapshot fix rides —
-- column-add-only, the idempotent IF NOT EXISTS shape the v1.2.40/v1.2.52
-- column rungs set (gst."return".computed_boxes_snapshot — the immutable
-- full-21-box snapshot persisted AT THE COMPUTE, before any review
-- override writes the row; gst."return".review_evidence — the per-box
-- review-stage override records). NULL = a pre-rung row (the honest
-- no-snapshot state; the declaration falls back to the row-at-filing
-- read with the snapshot_source disclosure — the P151 NULL-declaration
-- doctrine). Two ADD COLUMNs move neither the object nor the policy
-- count — the census HOLDS 48/158.

ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS computed_boxes_snapshot JSONB;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS review_evidence JSONB;

-- the v1.2.105 fresh-boot seed (the ledger family's convention: the
-- file's OWN header rung lands with the sentinel checksum).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.105', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.106 fresh-boot seed (the ledger family's convention: the
-- file's OWN header rung lands with the sentinel checksum).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.106', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.107 fresh-boot seed (the P331 audit auth-shape vocabulary
-- rung — a function-body move; the ledger family's convention: the
-- file's OWN header rung lands with the sentinel checksum).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.107', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- the v1.2.108 fresh-boot seed (the P332 posture rung — the ledger
-- family's convention: the file's OWN header rung lands with the sentinel
-- checksum).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.108', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;


-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  RUNG v1.2.104 (2026-12-27, P318 — the fresh-boot 1.2.102 ledger-seed row).  ║
-- ║  RUNG v1.2.103 (2026-12-27, P312 — the statutory-evidence org-FK RESTRICT).  ║
-- ║  The census HOLDS 48 objects / 158 policies.                                 ║
-- ╚══════════════════════════════════════════════════════════════════════════════╝
-- The P312 Wave C arm (the P311 plan's own registered row, re-validated at
-- HEAD): the two statutory-evidence org FKs move CASCADE -> RESTRICT —
-- gst.threshold_snapshot (the ADR-P182 turnover evidence) and
-- banking.bank_transaction (the imported bank-feed evidence). An org with
-- statutory rows refuses deletion (the p286 journal.entry + p294
-- banking.payment precedents). The FK-action move changes neither the
-- object nor the policy count — the census HOLDS 48/158.

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'gst.threshold_snapshot'::regclass
          AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'
          AND conname LIKE '%org_id%'
    ) THEN
        RAISE NOTICE
            'P312/C1: threshold_snapshot org FK already RESTRICT — the idempotent no-op';
    ELSE
        ALTER TABLE gst.threshold_snapshot DROP CONSTRAINT IF EXISTS threshold_snapshot_org_id_fkey;
        ALTER TABLE gst.threshold_snapshot ADD CONSTRAINT threshold_snapshot_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id) ON DELETE RESTRICT;
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'banking.bank_transaction'::regclass
          AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'
          AND conname LIKE '%org_id%'
    ) THEN
        RAISE NOTICE
            'P312/C2: bank_transaction org FK already RESTRICT — the idempotent no-op';
    ELSE
        ALTER TABLE banking.bank_transaction DROP CONSTRAINT IF EXISTS bank_transaction_org_id_fkey;
        ALTER TABLE banking.bank_transaction ADD CONSTRAINT bank_transaction_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id) ON DELETE RESTRICT;
    END IF;
END $$;


-- v1.2.109 (2026-12-31) — the P336 rung (per docs/REMEDIATION_PLAN_2026-12-31_P336.md
-- §1 Wave C; the five new independent reports' schema-side rows, each re-validated
-- at source this wave):
-- (a) the security notices' outbox kind CHECK widens by the two factor-ADDED words
--     (MFA_ENABLED, MFA_PASSKEY_ADDED — the 2026-12-31_1 report's MFA-05);
-- (b) the audit schema's DEFAULT privileges hand future audit tables SELECT only —
--     the INSERT half (the P65 append-only doctrine's residual) is REVOKED;
--     audit.append_event is SECURITY DEFINER and never needs the app role's INSERT;
-- (c) gst.prevent_filed_return_mutation: the FILED→AMENDED transition carries the
--     P232 append-only conditions (GST-02);
-- (d) core.claim_webauthn_credential resolves the LIVE row first (MFA-04's SQL twin);
-- (e) the pre-FILED compute snapshot is immutable (GST-08):
--     gst."return".computed_boxes_snapshot may change only in the statement that
--     re-stamps computed_at (the P324 evidence column gains its DB-level guard);
-- (f) the 1.2.90 / 1.2.91 ledger rows are stamped fresh-boot ON THE WHOLE-FILE
--     LOAD ONLY (the STANDALONE-UPGRADE label was the standalone block's own,
--     never a fresh boot's); the relabel is the load's own tail BELOW the
--     fresh-boot seed anchor, so the rung applier's held-volume path
--     (marker → seed) EXCLUDES this tail and a held volume keeps its genuine
--     STANDALONE-UPGRADE provenance (the P337 fix; P338 scopes the claim to
--     the load that actually runs it — the applier's payload once read it).
-- CONSTRAINT-WIDENING, ACL, FUNCTION-BODY and TRIGGER moves — NO new object: the
-- census HOLDS 48/158. The gates: tests/security/test_p336_schema_rung_p336.py.

ALTER TABLE core.email_outbox DROP CONSTRAINT IF EXISTS email_outbox_kind_check;
ALTER TABLE core.email_outbox
    ADD CONSTRAINT email_outbox_kind_check CHECK (kind IN (
        'VERIFICATION_EMAIL', 'PASSWORD_RESET',
        'INVITATION', 'BREACH_ALERT',
        'FILING_REMINDER', 'INVOICE',
        'MFA_DEVICE_LOCKED', 'MFA_DISABLED',
        'RECOVERY_CODE_USED',
        'MFA_ENABLED', 'MFA_PASSKEY_ADDED'));

ALTER DEFAULT PRIVILEGES IN SCHEMA audit REVOKE INSERT ON TABLES FROM ledgersg_app;

CREATE OR REPLACE FUNCTION gst.prevent_filed_return_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.status = 'EXPIRED' AND pg_trigger_depth() <= 1 THEN
            RAISE EXCEPTION
                'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it cannot be deleted — the tombstone preserves the revision history (the successor F7 is the live request for the period).';
        END IF;
        IF OLD.status IN ('FILED', 'AMENDED') AND pg_trigger_depth() <= 1 THEN
            -- P282 (v1.2.96): the AUTHORISED PURGE — the sole
            -- deletion path past the statutory record's permanence
            -- (past the five-year retention floor, not on legal
            -- hold, the purge command's session setting; the audit
            -- row rides the command).
            -- P285/E3 (v1.2.97): the GUC's own gate — the carve-out
            -- now requires the RETENTION ROLE alongside the setting
            -- (the GUC is settable by any session; only the
            -- provisioned operator role holds the grant), and the
            -- floor comparison rides the Singapore civil date
            -- ((now() AT TIME ZONE 'Asia/Singapore')::date — the
            -- app.sgt_date() shape), never the DB timezone's
            -- now()::date.
            IF current_setting('app.retention_purge', true) = 'authorised'
               AND pg_has_role(session_user, 'ledgersg_retention', 'member')
               AND OLD.legal_hold = FALSE
               AND OLD.retention_until IS NOT NULL
               AND OLD.retention_until <= (now() AT TIME ZONE 'Asia/Singapore')::date
            THEN
                RETURN OLD;
            END IF;
            RAISE EXCEPTION
                'A % gst.return row is the statutory record of what was filed with IRAS; it cannot be deleted (corrections go through the amendment flow; the sole exception is the authorised post-floor purge — P282).', OLD.status;
        END IF;
        RETURN OLD;
    END IF;

    IF OLD.status = 'EXPIRED' THEN
        RAISE EXCEPTION
            'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it is terminal and never mutates — the successor F7 is the live request for the period.';
    END IF;

    IF OLD.status IN ('FILED', 'AMENDED') THEN
        -- P282 (v1.2.96): the retention METADATA arm — the derived
        -- stamp + the legal hold are NEVER statutory evidence (the
        -- stamp is computed; the hold is the owner's administrative
        -- flag). An UPDATE that changes only these (+ updated_at)
        -- passes before the evidence comparisons below: the hold's
        -- own toggle path + the rung's own back-fill.
        IF (to_jsonb(OLD) - 'retention_until' - 'legal_hold' - 'updated_at')
            IS NOT DISTINCT FROM
           (to_jsonb(NEW) - 'retention_until' - 'legal_hold' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        -- P336/C4 (v1.2.109, the 2026-12-31_1 report's GST-02): the
        -- transition carries the SAME append-only conditions the
        -- AMENDED-row arm below enforces — the notes may only GROW by
        -- a literal prefix and the filing declaration may only GAIN
        -- entries (JSONB containment). The pre-P336 arm excluded
        -- filing_declaration from the comparison with no containment
        -- test: the statutory declaration could be REWRITTEN across
        -- the transition.
        IF OLD.status = 'FILED'
           AND NEW.status = 'AMENDED'
           AND left(NEW.notes, length(COALESCE(OLD.notes, '')))
               IS NOT DISTINCT FROM COALESCE(OLD.notes, '')
           AND (
               (OLD.filing_declaration IS NULL AND NEW.filing_declaration IS NULL)
               OR (
                   OLD.filing_declaration IS NOT NULL
                   AND OLD.filing_declaration <@ NEW.filing_declaration
               )
           )
           AND (to_jsonb(OLD) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        IF OLD.paid_at IS NULL
           AND (to_jsonb(OLD) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        -- P232 (v1.2.74): the AMENDED-row evidence append —
        -- APPEND-ONLY, enforced at the DB level (the P119 doctrine:
        -- a rewrite is refused): the notes string may only GROW (a
        -- LITERAL prefix append — P233/v1.2.75: the prefix test is
        -- left()/IS NOT DISTINCT FROM, never a LIKE pattern; a
        -- wildcard character inside the historical notes must not
        -- open a rewrite window, and the NULL→text introduction is
        -- sanctioned by the explicit zero-length-prefix argument,
        -- the zero-notes shape of the service stamp) and the
        -- declaration may only GAIN entries (JSONB containment —
        -- the old object must stay whole inside the new one); a
        -- NULL pair stays NULL (an introduction is refused). The
        -- service stamp (the supersession evidence) is the shape
        -- this sanctions.
        IF OLD.status = 'AMENDED'
           AND NEW.status = 'AMENDED'
           AND left(NEW.notes, length(COALESCE(OLD.notes, '')))
               IS NOT DISTINCT FROM COALESCE(OLD.notes, '')
           AND (
               (OLD.filing_declaration IS NULL AND NEW.filing_declaration IS NULL)
               OR (
                   OLD.filing_declaration IS NOT NULL
                   AND OLD.filing_declaration <@ NEW.filing_declaration
               )
           )
           AND (to_jsonb(OLD) - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION
            'A % gst.return row is the statutory record; only the amendment transition (FILED to AMENDED + the notes trail), the one-shot payment recording, or the append-only AMENDED-row evidence (P232) may touch it.', OLD.status;
    END IF;
    RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION core.claim_webauthn_credential(p_credential_id TEXT)
RETURNS UUID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = core, pg_temp
AS $$
DECLARE
    v_user_id UUID;
BEGIN
    -- P336 (v1.2.109): the LIVE row resolves first — a credential id
    -- that ever names more than one row (the pre-P336 re-registration
    -- shape, or a credential moved between accounts after removal)
    -- must never resolve to a REMOVED row and fail its real owner's
    -- sign-in; the removed rows still resolve (the caller refuses them
    -- typed) when no live row exists.
    SELECT user_id INTO v_user_id
      FROM core.webauthn_credential
     WHERE credential_id = p_credential_id AND revoked_at IS NULL;
    IF v_user_id IS NULL THEN
        SELECT user_id INTO v_user_id
          FROM core.webauthn_credential
         WHERE credential_id = p_credential_id;
    END IF;
    IF v_user_id IS NULL THEN
        RETURN NULL;
    END IF;
    PERFORM set_config('app.current_user_id', v_user_id::TEXT, true);
    RETURN v_user_id;
END;
$$;

CREATE OR REPLACE FUNCTION gst.prevent_snapshot_rewrite()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = gst, pg_temp
AS $$
BEGIN
    -- P336/C5 (v1.2.109, GST-08): the compute-time snapshot is evidence.
    -- It may change ONLY in the statement that re-stamps computed_at
    -- (the compute's own write); every other UPDATE leaves it byte-equal.
    -- A NULL→value introduction is the compute's own shape (re-stamps too).
    IF OLD.computed_boxes_snapshot IS DISTINCT FROM NEW.computed_boxes_snapshot
       AND NEW.computed_at IS NOT DISTINCT FROM OLD.computed_at
    THEN
        RAISE EXCEPTION
            'gst.return.computed_boxes_snapshot is the compute-time evidence (P324) and may change only in the statement that re-stamps computed_at (P336).';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_return_snapshot_immutable ON gst."return";
CREATE TRIGGER trg_return_snapshot_immutable
    BEFORE UPDATE ON gst."return"
    FOR EACH ROW EXECUTE FUNCTION gst.prevent_snapshot_rewrite();

-- the v1.2.109 fresh-boot seed (the P336 rung — the ledger family's
-- convention: the file's OWN header rung lands with the sentinel checksum).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.109', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;

-- (f) the 1.2.90 / 1.2.91 ledger rows are stamped fresh-boot. This is
-- the WHOLE-FILE LOAD's own correction and sits BELOW the fresh-boot
-- seed anchor ON PURPOSE (P337, the P336 review's L5): the standalone
-- blocks above stamp their seeds STANDALONE-UPGRADE, which is false on
-- a fresh boot (every block ran) — but TRUE on a held volume upgraded
-- through them. The rung applier (scripts/apply_p336_rung.py) extracts
-- marker → seed comment, so a held volume never has its genuine
-- STANDALONE-UPGRADE provenance rewritten as a fresh boot.
UPDATE core.schema_rung_history
   SET applied_by = 'fresh-boot'
 WHERE version IN ('1.2.90', '1.2.91')
   AND applied_by = 'STANDALONE-UPGRADE';

-- ╔══════════════════════════════════════════════════════════════════════════════╗
-- ║  END OF SCHEMA SCRIPT                                                      ║
-- ║  LedgerSG v1.2.109 — PostgreSQL 16+ Database Initialization                ║
-- ╚════════════════════════════════════════════════════════════════════════════╝
