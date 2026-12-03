/**
 * /auth/callback
 *
 * Landing page after Google OAuth redirect.
 * The backend redirects here with the access token in the URL hash:
 *   /auth/callback#access_token=<jwt>
 *
 * AuthProvider reads the hash on mount and handles the token —
 * this route just shows a loading state while that happens.
 */
import { useEffect } from "react";
import { useNavigate } from "react-router";
import { useAuth } from "~/lib/auth";

export const meta = () => [{ title: "Signing you in…" }];

export default function AuthCallback() {
  const { status } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (status === "authenticated") navigate("/", { replace: true });
    if (status === "unauthenticated") navigate("/auth?error=google_failed", { replace: true });
  }, [status, navigate]);

  return (
    <main className="workspace-gate" aria-live="polite">
      <span className="workspace-gate-brand">
        <span className="brand-mark" aria-hidden="true">
          <span /><span /><span />
        </span>
        <span>SiraMap</span>
      </span>
      <span className="workspace-gate-spinner" aria-hidden="true" />
      <h1>Signing you in…</h1>
    </main>
  );
}
