import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, endpoints } from "@/lib/api-client";

/**
 * P105/C — the user-session read hooks (the "where am I signed in"
 * console — the account-security surface).
 *
 * The caller's OWN active sessions (the outstanding refresh tokens,
 * only the not-yet-blacklisted rows) with `is_current` marking the
 * row whose jti equals the browser's live refresh cookie (the backend
 * derives the marker from the HttpOnly cookie the browser sends on
 * `/api/v1/auth/` paths — the frontend never touches the token). The
 * single-session revoke is the stale-device sign-out; the
 * current-session refusal (`current_session_refused`) surfaces inline
 * — the Sign out button owns that flow.
 */

export interface SessionRow {
  jti: string;
  created_at: string;
  expires_at: string;
  is_current: boolean;
}

export interface SessionsResponse {
  results: SessionRow[];
  count: number;
}

/** The caller's active sessions (newest first). */
export function useSessions() {
  return useQuery({
    queryKey: ["auth", "sessions"],
    queryFn: () => api.get<SessionsResponse>(endpoints.auth.sessions),
  });
}

/** Sign out ONE other session (the stale-device console). */
export function useRevokeSession() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (jti: string) =>
      api.delete<{ message: string; jti: string }>(endpoints.auth.sessionRevoke(jti)),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["auth", "sessions"] });
    },
  });
}
