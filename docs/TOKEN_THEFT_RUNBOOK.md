# Token-Theft Runbook — LEDGERSG

> **Audience:** the operator on call. **Scope:** suspected or
> confirmed theft of a LEDGERSG session artifact — the JWT
> access token, the HttpOnly refresh cookie, or both.
> **Source:** audit 2's M-03 (Accepted risk) — the recommended
> companion procedure. P117, 2026-12-07.
>
> **The design in one line:** the access token lives in JS
> memory only (zero exposure **at rest** — never storage); the
> refresh token lives in an HttpOnly cookie; every refresh
> rotates and the server tracks the outstanding set.

## 1. The triage table — what was actually stolen?

| Artifact stolen | Blast radius | Containment | Immediate action |
|---|---|---|---|
| **Access token only** (in-memory, ≤15-minute expiry, HS256) | ≤ **15 minutes** of API access, scoped to the victim's org roles. No renewal: the token cannot mint its successor. | Time + revocation of the underlying session. | §3.1 — wait-out + monitor, or escalate straight to §3.2 if the org is sensitive. |
| **Refresh cookie** (HttpOnly, the 7-day session) | The full **7-day session**: the thief mints fresh access tokens until the session is revoked or the password changes. | Server-side revocation — the outstanding set is tracked. | §3.2 — the response ladder's main rung. |
| **Both** | The 7-day session + immediate API access. | Full revocation. | §3.3 — logout-all, then §3.4 if credential compromise is suspected. |
| **Login credentials** (not a token) | The thief can establish NEW sessions. | Password change + sessions purge. | §3.4 — the escalation rung. |
| **Neither, but XSS suspected** | Potential future token access (the in-memory token is readable from script during its ≤15-minute life). | CSP (enforced) + evidence gathering. | §4 — the detection surfaces. |

**The honest statement (the audit's ask):** the zero-JWT-exposure
mandate means zero exposure **at rest** — the token is never in
storage. In flight it is exactly as readable as any JS variable
for its 15-minute life. An XSS-class compromise therefore grants
a **bounded 15-minute window**, not the session; the refresh
cookie — HttpOnly, script-unreadable — is the artifact whose
theft matters more, and it is the one the response ladder below
revokes.

## 2. The artifact map (where each thing lives)

| Artifact | Where | Lifetime | Readable by JS |
|---|---|---|---|
| Access token | JS memory (the module-level auth state in `api-client.ts`) | 15 min | Yes (by design — it must ride the `Authorization` header) |
| Refresh token | HttpOnly cookie (`refresh_token`) | 7 days, rotated per refresh | No |
| Session record | Server (the outstanding-token set, P105 `outstand()`) | Until revoked | — |

## 3. The response ladder

### 3.1 Access-token-only theft — wait-out + monitor

1. Confirm the scope: the token expires within 15 minutes of
   issue. If the event is more than 15 minutes old, the token is
   already dead — log and close.
2. Watch the audit event log (`audit.event_log`: LOGIN/LOGOUT/
   session emissions) and the org's API activity for the window.
3. Optional hardening: revoke the victim's session anyway
   (§3.2) — cheap and removes the renewal path.

### 3.2 Refresh-cookie theft — revoke the session

The P105 session console, from the victim's own browser or any
authenticated client of the victim's account:

```bash
# The victim's active sessions (is_current derives from the
# HttpOnly cookie's jti):
curl -H "Authorization: Bearer <access>" \
  https://<host>/api/v1/auth/sessions/

# Revoke the stolen session (its jti from the list above):
curl -X POST -H "Authorization: Bearer <access>" \
  https://<host>/api/v1/auth/sessions/<jti>/
```

If the jti is unknown or the whole account should be fenced:

```bash
# Logout-all: revokes EVERY outstanding refresh token
# server-side (apps/core/views/auth.py — the logout path).
curl -X POST -H "Authorization: Bearer <access>" \
  https://<host>/api/v1/auth/logout/
```

The victim re-authenticates; the thief's cookie is now dead.

### 3.3 Both artifacts — logout-all, then monitor

Run §3.2's logout-all immediately. The access token still has
its ≤15-minute window — monitor per §3.1 until it lapses.

> **P251 update (schema v1.2.86):** the logout seam is now scoped —
> `POST /auth/logout/` writes ONE `core.session_revoke` row for the
> session lineage (the `sid` claim, preserved by the refresh rotation),
> and the resource layer refuses that lineage's access tokens with the
> typed 401 `access_revoked` IMMEDIATELY — the ≤15-minute window at
> §3.1 is CLOSED for the logged-out lineage (the other devices'
> sessions — a different sid — are untouched; the logout-everywhere
> posture stays the password-change rung §3.4). The rotation refuses a
> revoked-lineage refresh token with the typed `refresh_revoked`
> (the cross-artifact fence: a retained successor cannot resurrect
> a logged-out lineage). The §3.1 monitoring run is now only needed
> for a theft where the thief holds a token from a lineage that was
> NOT logged out.

### 3.4 Credential compromise — the password change

The escalation rung: the password change revokes every
outstanding token (access + refresh, all sessions) and stamps
`password_changed_at`. Use it whenever the theft vector may
include the credentials themselves (phishing, device compromise,
dumped vault).

```bash
curl -X POST -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" \
  -d '{"current_password": "...", "new_password": "..."}' \
  https://<host>/api/v1/auth/change-password/
```

## 4. The detection surfaces

- **The audit event log** — LOGIN/LOGOUT/session emissions carry
  the request context (IP, user-agent, path); anomalous
  geography or user-agents around the victim are the leading
  indicator. The CSV export (P107) with the SHA-256 digest
  trailer preserves the evidence for the incident record.
- **The sessions console** — `GET /api/v1/auth/sessions/` shows
  every active session; an unrecognized `is_current: false`
  entry is a live intruder session (revoke per §3.2).
- **The CSP report endpoint** — the enforced CSP (P97/A15) +
  the P106-hardened sink (the 8 KB cap, the whitelisted log
  subset). A burst of violation reports from a tenant is the
  XSS-suspicion signal; the report body carries the violating
  document URI — the first artifact of the forensics.

## 5. The tripwires (the standing conditions)

- **The Trusted Types/DOMPurify condition** (the audit's own
  conditional): the CSP today is script-src-enforced with no
  HTML rendering surface (zero `dangerouslySetInnerHTML`). The
  day any HTML-notes rendering ships, the CSP must gain the
  enforced `require-trusted-types-for 'script'` directive (or
  the rendered HTML must pass through DOMPurify) BEFORE the
  feature lands. This runbook's triage table assumes that
  invariant holds.
- **The storage invariant**: the access token never touches
  storage (the P4/D-2 closure retired the last `localStorage`
  read). Any new `localStorage`/`sessionStorage` token access
  is a regression of the at-rest mandate — treat as an incident,
  not a style issue.
- **The rotation invariant**: every refresh rotates and the
  server tracks the outstanding set (P105). A client that
  reuses a rotated refresh token is either a bug or a thief —
  the rotation table's revocation-on-reuse is the automatic
  fence; verify it fired.
