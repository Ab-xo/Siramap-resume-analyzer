import { useState, type FormEvent } from "react";
import { useNavigate, useSearchParams, Link } from "react-router";
import { useAuth } from "~/lib/auth";

export const meta = () => [
  { title: "SiraMap · Sign in" },
  { name: "description", content: "Sign in or create an account to analyze your resume." },
];

type Mode = "login" | "register";

// ── Google icon ────────────────────────────────────────────────────────────
const GoogleIcon = () => (
  <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">
    <path fill="#EA4335" d="M24 9.5c3.14 0 5.95 1.08 8.17 2.86l6.1-6.1C34.46 3.08 29.5 1 24 1 14.82 1 7.07 6.52 3.73 14.27l7.1 5.52C12.6 13.08 17.84 9.5 24 9.5z" />
    <path fill="#4285F4" d="M46.52 24.5c0-1.63-.15-3.2-.43-4.72H24v8.94h12.68c-.55 2.95-2.2 5.44-4.68 7.12l7.26 5.64C43.33 37.6 46.52 31.52 46.52 24.5z" />
    <path fill="#FBBC05" d="M10.83 28.21A14.6 14.6 0 0 1 9.5 24c0-1.46.25-2.87.68-4.21l-7.1-5.52A23.93 23.93 0 0 0 0 24c0 3.86.93 7.5 2.57 10.73l8.26-6.52z" />
    <path fill="#34A853" d="M24 47c5.5 0 10.12-1.82 13.5-4.95l-7.26-5.64c-1.82 1.22-4.14 1.95-6.24 1.95-6.16 0-11.4-3.58-13.17-8.73l-8.26 6.52C7.07 41.48 14.82 47 24 47z" />
  </svg>
);

// ── Brand mark ─────────────────────────────────────────────────────────────
const SiraMark = () => (
  <span className="brand-mark" aria-hidden="true">
    <span /><span /><span />
  </span>
);

// ── Main component ─────────────────────────────────────────────────────────
const Auth = () => {
  const { login, register, loginWithGoogle, isLoading, error, clearError, status } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const next = searchParams.get("next") ?? "/";
  const googleError = searchParams.get("error");

  const [mode, setMode] = useState<Mode>("login");
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  // Redirect if already authenticated
  if (status === "authenticated") {
    navigate(next, { replace: true });
    return null;
  }

  // ── Validation ─────────────────────────────────────────────────────────
  const validate = (data: FormData): boolean => {
    const errs: Record<string, string> = {};
    const name = String(data.get("name") ?? "").trim();
    const email = String(data.get("email") ?? "").trim();
    const password = String(data.get("password") ?? "");
    const confirm = String(data.get("confirm") ?? "");

    if (mode === "register" && name.length < 2) errs.name = "Name must be at least 2 characters.";
    if (!email.includes("@")) errs.email = "Enter a valid email address.";
    if (password.length < 8) errs.password = "Password must be at least 8 characters.";
    if (mode === "register" && password !== confirm) errs.confirm = "Passwords do not match.";

    setFieldErrors(errs);
    return Object.keys(errs).length === 0;
  };

  // ── Submit ─────────────────────────────────────────────────────────────
  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    clearError();
    const data = new FormData(event.currentTarget);
    if (!validate(data)) return;

    const email = String(data.get("email")).trim();
    const password = String(data.get("password"));

    try {
      if (mode === "register") {
        const name = String(data.get("name")).trim();
        await register(name, email, password);
      } else {
        await login(email, password);
      }
      navigate(next, { replace: true });
    } catch {
      // error already set in AuthContext
    }
  };

  const switchMode = (next: Mode) => {
    clearError();
    setFieldErrors({});
    setMode(next);
  };

  const isChecking = status === "checking";

  return (
    <main className="auth-page">
      <div className="auth-card">

        {/* ── Brand ── */}
        <div className="auth-brand">
          <SiraMark />
          <span className="brand-name">SiraMap</span>
        </div>

        {/* ── Heading ── */}
        <div className="auth-heading">
          <p className="eyebrow">Your career signal workspace</p>
          <h1>{mode === "login" ? "Welcome back." : "Create your account."}</h1>
          <h2>
            {mode === "login"
              ? "Sign in to access your resume analyses and career insights."
              : "Start mapping your resume to the roles you care about."}
          </h2>
        </div>

        {/* ── Mode tabs ── */}
        <div className="auth-tabs" role="tablist">
          <button
            role="tab"
            aria-selected={mode === "login"}
            className={`auth-tab ${mode === "login" ? "auth-tab-active" : ""}`}
            onClick={() => switchMode("login")}
            type="button"
          >
            Sign in
          </button>
          <button
            role="tab"
            aria-selected={mode === "register"}
            className={`auth-tab ${mode === "register" ? "auth-tab-active" : ""}`}
            onClick={() => switchMode("register")}
            type="button"
          >
            Create account
          </button>
        </div>

        {/* ── Google OAuth error banner ── */}
        {googleError && (
          <p className="auth-error" role="alert">
            {googleError === "google_denied"
              ? "Google sign-in was cancelled."
              : googleError === "google_not_configured"
                ? "Google sign-in isn't configured yet. Ask the administrator to configure the API credentials."
                : "Google sign-in failed. Please try again."}
          </p>
        )}

        {/* ── API error banner ── */}
        {error && (
          <p className="auth-error" role="alert">{error}</p>
        )}

        {/* ── Loading overlay while restoring session ── */}
        {isChecking ? (
          <p className="auth-checking">Restoring your session…</p>
        ) : (
          <>
            {/* ── Google button ── */}
            <button
              type="button"
              className="auth-google-button"
              onClick={loginWithGoogle}
              disabled={isLoading}
            >
              <GoogleIcon />
              {mode === "login" ? "Continue with Google" : "Sign up with Google"}
            </button>

            {/* ── Divider ── */}
            <div className="auth-divider">
              <span />
              <span>or</span>
              <span />
            </div>

            {/* ── Email / password form ── */}
            <form className="auth-form" onSubmit={handleSubmit} noValidate>
              {mode === "register" && (
                <div className="auth-field">
                  <label htmlFor="auth-name">Full name</label>
                  <input
                    id="auth-name"
                    name="name"
                    type="text"
                    autoComplete="name"
                    placeholder="Your name"
                    aria-invalid={!!fieldErrors.name}
                    aria-describedby={fieldErrors.name ? "err-name" : undefined}
                  />
                  {fieldErrors.name && (
                    <span id="err-name" className="auth-field-error" role="alert">
                      {fieldErrors.name}
                    </span>
                  )}
                </div>
              )}

              <div className="auth-field">
                <label htmlFor="auth-email">Email address</label>
                <input
                  id="auth-email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  placeholder="you@example.com"
                  aria-invalid={!!fieldErrors.email}
                  aria-describedby={fieldErrors.email ? "err-email" : undefined}
                />
                {fieldErrors.email && (
                  <span id="err-email" className="auth-field-error" role="alert">
                    {fieldErrors.email}
                  </span>
                )}
              </div>

              <div className="auth-field">
                <label htmlFor="auth-password">Password</label>
                <input
                  id="auth-password"
                  name="password"
                  type="password"
                  autoComplete={mode === "login" ? "current-password" : "new-password"}
                  placeholder={mode === "login" ? "Your password" : "At least 8 characters"}
                  aria-invalid={!!fieldErrors.password}
                  aria-describedby={fieldErrors.password ? "err-password" : undefined}
                />
                {fieldErrors.password && (
                  <span id="err-password" className="auth-field-error" role="alert">
                    {fieldErrors.password}
                  </span>
                )}
              </div>

              {mode === "register" && (
                <div className="auth-field">
                  <label htmlFor="auth-confirm">Confirm password</label>
                  <input
                    id="auth-confirm"
                    name="confirm"
                    type="password"
                    autoComplete="new-password"
                    placeholder="Repeat password"
                    aria-invalid={!!fieldErrors.confirm}
                    aria-describedby={fieldErrors.confirm ? "err-confirm" : undefined}
                  />
                  {fieldErrors.confirm && (
                    <span id="err-confirm" className="auth-field-error" role="alert">
                      {fieldErrors.confirm}
                    </span>
                  )}
                </div>
              )}

              <button
                type="submit"
                className="auth-button"
                disabled={isLoading}
              >
                {isLoading
                  ? (mode === "login" ? "Signing in…" : "Creating account…")
                  : (mode === "login" ? "Sign in" : "Create account")}
              </button>
            </form>
          </>
        )}

        {/* ── Footer note ── */}
        <p className="auth-footnote">
          Private by design · Your data stays in your account
        </p>
      </div>

      {/* ── Page footer ── */}
      <div className="auth-page-footer">
        <span>© 2026 SiraMap</span>
        <span className="footer-dot-sep">·</span>
        <Link to="/">Back to home</Link>
      </div>
    </main>
  );
};

export default Auth;
