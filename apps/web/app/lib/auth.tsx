/**
 * AuthContext — replaces usePuterStore auth.
 *
 * Token rules:
 *   - access_token: in React state (memory only), never persisted
 *   - refresh_token: HTTP-only cookie managed by the server
 *
 * On mount: silently calls POST /auth/refresh.
 *   200 → restore session
 *   401 → user is not logged in
 */

import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from "react";
import { authApi, type AuthUser, type ApiError as ApiErrorType } from "./api";

// ── Types ──────────────────────────────────────────────────────────────────

export type AuthStatus = "checking" | "authenticated" | "unauthenticated" | "error";

interface AuthContextValue {
  user: AuthUser | null;
  accessToken: string | null;
  status: AuthStatus;
  error: string | null;
  isLoading: boolean;

  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  loginWithGoogle: () => void;
  logout: () => Promise<void>;
  updateProfile: (data: { name?: string; email?: string }) => Promise<void>;
  deleteAccount: () => Promise<void>;
  clearError: () => void;
}

// ── Context ────────────────────────────────────────────────────────────────

const AuthContext = createContext<AuthContextValue | null>(null);

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}

// ── Provider ───────────────────────────────────────────────────────────────

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [status, setStatus] = useState<AuthStatus>("checking");
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // ── Helpers ──────────────────────────────────────────────────────────────

  const setAuthenticated = (token: string, authUser: AuthUser) => {
    setAccessToken(token);
    setUser(authUser);
    setStatus("authenticated");
    setError(null);
  };

  const setUnauthenticated = () => {
    setAccessToken(null);
    setUser(null);
    setStatus("unauthenticated");
  };

  const extractError = (err: unknown): string => {
    if (err instanceof Error) return err.message;
    return "Something went wrong. Please try again.";
  };

  // ── Silent refresh on mount ───────────────────────────────────────────────

  useEffect(() => {
    let cancelled = false;

    const silentRefresh = async () => {
      try {
        const data = await authApi.refresh();
        if (!cancelled) setAuthenticated(data.access_token, data.user);
      } catch {
        if (!cancelled) setUnauthenticated();
      }
    };

    // Handle Google OAuth callback: token comes back in URL hash
    const hash = typeof window !== "undefined" ? window.location.hash : "";
    if (hash.includes("access_token=")) {
      const params = new URLSearchParams(hash.slice(1)); // strip '#'
      const token = params.get("access_token");
      if (token) {
        // Clear the hash from the URL immediately
        window.history.replaceState(null, "", window.location.pathname);
        authApi
          .getMe(token)
          .then((u) => { if (!cancelled) setAuthenticated(token, u); })
          .catch(() => { if (!cancelled) setUnauthenticated(); });
        return;
      }
    }

    void silentRefresh();
    return () => { cancelled = true; };
  }, []);

  // ── Actions ───────────────────────────────────────────────────────────────

  const login = useCallback(async (email: string, password: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await authApi.login(email, password);
      setAuthenticated(data.access_token, data.user);
    } catch (err) {
      setError(extractError(err));
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const register = useCallback(
    async (name: string, email: string, password: string) => {
      setIsLoading(true);
      setError(null);
      try {
        const data = await authApi.register(name, email, password);
        setAuthenticated(data.access_token, data.user);
      } catch (err) {
        setError(extractError(err));
        throw err;
      } finally {
        setIsLoading(false);
      }
    },
    [],
  );

  const loginWithGoogle = useCallback(() => {
    authApi.startGoogleLogin();
  }, []);

  const logout = useCallback(async () => {
    setIsLoading(true);
    try {
      if (accessToken) await authApi.logout(accessToken);
    } catch {
      /* best-effort — clear state regardless */
    } finally {
      setUnauthenticated();
      setIsLoading(false);
    }
  }, [accessToken]);

  const updateProfile = useCallback(
    async (data: { name?: string; email?: string }) => {
      if (!accessToken) return;
      setIsLoading(true);
      setError(null);
      try {
        const updated = await authApi.updateProfile(accessToken, data);
        setUser(updated);
      } catch (err) {
        setError(extractError(err));
        throw err;
      } finally {
        setIsLoading(false);
      }
    },
    [accessToken],
  );

  const deleteAccount = useCallback(async () => {
    if (!accessToken) return;
    setIsLoading(true);
    try {
      await authApi.deleteAccount(accessToken);
    } catch {
      /* best-effort */
    } finally {
      setUnauthenticated();
      setIsLoading(false);
    }
  }, [accessToken]);

  const clearError = useCallback(() => setError(null), []);

  return (
    <AuthContext.Provider
      value={{
        user,
        accessToken,
        status,
        error,
        isLoading,
        login,
        register,
        loginWithGoogle,
        logout,
        updateProfile,
        deleteAccount,
        clearError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
