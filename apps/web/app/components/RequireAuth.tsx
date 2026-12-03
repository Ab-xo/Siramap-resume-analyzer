/**
 * RequireAuth — wrap any route that needs authentication.
 *
 * - "checking"       → show loading spinner (silent refresh in progress)
 * - "authenticated"  → render children
 * - "unauthenticated"→ redirect to /auth?next=<currentPath>
 * - "error"          → show error with retry
 */
import { useEffect } from "react";
import { useNavigate, useLocation } from "react-router";
import { useAuth } from "~/lib/auth";

interface RequireAuthProps {
  children: React.ReactNode;
}

export default function RequireAuth({ children }: RequireAuthProps) {
  const { status, error } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    if (status === "unauthenticated") {
      const next = encodeURIComponent(location.pathname + location.search);
      navigate(`/auth?next=${next}`, { replace: true });
    }
  }, [status, navigate, location]);

  if (status === "checking") {
    return (
      <main className="workspace-gate" aria-live="polite">
        <span className="workspace-gate-brand">
          <span className="brand-mark" aria-hidden="true">
            <span /><span /><span />
          </span>
          <span>SiraMap</span>
        </span>
        <span className="workspace-gate-spinner" aria-hidden="true" />
        <h1>Restoring your workspace…</h1>
      </main>
    );
  }

  if (status === "error") {
    return (
      <main className="workspace-gate" aria-live="polite">
        <span className="workspace-gate-brand">
          <span className="brand-mark" aria-hidden="true">
            <span /><span /><span />
          </span>
          <span>SiraMap</span>
        </span>
        <h1>We couldn't confirm your sign-in.</h1>
        <p role="alert">{error ?? "Check your connection and try again."}</p>
        <a className="workspace-button workspace-button-primary" href="/auth">
          Sign in again
        </a>
      </main>
    );
  }

  if (status === "authenticated") {
    return <>{children}</>;
  }

  // unauthenticated — redirect is in progress via useEffect
  return null;
}
