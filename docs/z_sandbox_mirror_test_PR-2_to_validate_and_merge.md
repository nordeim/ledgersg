# PR-2: Fix `ledgersg_app` missing SELECT on `core.app_user` — login 500 → 401

**Validated against:** local `main` at `0086835c`, remote `origin` = `git@github.com:nordeim/ledgersg.git`
**Mirror run:** `docker compose -f docker/docker-compose-z-dev-sandbox.yml up --build --wait` from HEAD `0086835c`, all 4 containers healthy

**Problem:** `POST /api/v1/auth/login/` returned `HTTP 500 {"error":{"code":"internal_error","message":"An internal server error occurred"}}` for both wrong credentials and non-existent emails — instead of `401 invalid_credentials`. This affected both local (`http://127.0.0.1:8000`) and Cloudflare (`https://ledgersg-api.jesspete.shop`) access.

**Root cause:** `core.app_user` is created at line 320 of `database_schema.sql`, but `ALTER DEFAULT PRIVILEGES ... GRANT SELECT ... ON TABLES TO ledgersg_app` runs at line 5226. Since `ALTER DEFAULT PRIVILEGES` only applies to **future** tables, `core.app_user` (created before line 5226) never received `SELECT` for `ledgersg_app`. The API connects as `ledgersg_app`, so `AppUser.objects.filter(email=...)` in `auth_service.login_user()` raised `psycopg.errors.InsufficientPrivilege: permission denied for table app_user`. This `ProgrammingError` is not a `LedgerSGException`, so `custom_exception_handler` returned a generic 500 instead of the typed 401.

**Fix:** Add `GRANT SELECT ON core.app_user TO ledgersg_app;` to `database_schema.sql` immediately after the table's `COMMENT ON TABLE` (after line ~359, before the `CREATE TRIGGER` at line ~360). This ensures fresh schema loads include the grant.

**Files changed:**
- `apps/backend/database_schema.sql` — +1 line: `GRANT SELECT ON core.app_user TO ledgersg_app;`

**Validation evidence:**
- Before: `curl ... /api/v1/auth/login/` → `HTTP/1.1 500 {"error":{"code":"internal_error",...}}`
- After: `curl ... /api/v1/auth/login/` → `HTTP/1.1 401 {"error":{"code":"invalid_credentials","message":"Invalid email or password."}}`
- Verified on both `ledgersg_dev` and `test_ledgersg_dev`
- Verified through Cloudflare (`https://ledgersg-api.jesspete.shop/api/v1/auth/login/`) → HTTP/2 401

**Scope:** Single-table grant. Does not change any RLS policies, table ownership, or application logic. The grant is idempotent (re-running is a no-op).

**Risk:** Minimal — read-only SELECT on `core.app_user` for the least-privilege serving role. The role already had SELECT on 27 other tables; this restores the missing grant on the one table used by the login user-lookup path.

**Not in scope:** The other ~20 tables found missing SELECT for `ledgersg_app` (e.g. `core.organisation`, `core.role`, `coa.account`, etc.) — those are separate permission-gap issues and should be addressed in a follow-up audit, not this login-critical fix.

---

## PR Creation Steps

1. **Create branch** from `main`:
   ```bash
   git checkout -b fix/ledgersg-app-select-app-user-login-500
   ```

2. **Apply the schema change** — already applied to `apps/backend/database_schema.sql`:
   ```sql
   GRANT SELECT ON core.app_user TO ledgersg_app;
   ```

3. **Verify the schema change**:
   ```bash
   cd /home/project/Ledger-SG
   git diff apps/backend/database_schema.sql
   # Expected: +1 line "GRANT SELECT ON core.app_user TO ledgersg_app;"
   ```

4. **Test the fix** — rebuild the mirror or apply the grant manually to test DBs:
   ```sql
   -- On both ledgersg_dev and test_ledgersg_dev:
   GRANT SELECT ON core.app_user TO ledgersg_app;
   ```
   Then confirm `POST /api/v1/auth/login/` returns 401 instead of 500.

5. **Commit**:
   ```bash
   git add apps/backend/database_schema.sql
   git commit -m "fix(db): grant ledgersg_app SELECT on core.app_user — login 500 → 401"
   ```

6. **Push** and open PR against `main` on `origin`:
   ```bash
   git push origin fix/ledgersg-app-select-app-user-login-500
   ```

---

## Success Criteria

| Scenario | Before | After |
|----------|--------|-------|
| Wrong password login | 500 `internal_error` | 401 `invalid_credentials` |
| Non-existent email login | 500 `internal_error` | 401 `invalid_credentials` |
| Local (`127.0.0.1:8000`) | 500 | 401 |
| Cloudflare (`ledgersg-api.jesspete.shop`) | 500 | 401 |
