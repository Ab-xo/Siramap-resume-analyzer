/**
 * Thin API client — all calls go through here.
 * Access token is passed in from AuthContext memory (never localStorage).
 */

const API_BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(
  path: string,
  options: RequestInit & { token?: string } = {},
): Promise<T> {
  const { token, ...init } = options;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string> | undefined),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers,
    credentials: "include", // send/receive HTTP-only cookies
  });

  if (!res.ok) {
    let detail = "Something went wrong. Please try again.";
    try {
      const json = await res.json();
      detail = json.detail ?? detail;
    } catch {
      /* ignore parse failure */
    }
    throw new ApiError(res.status, detail);
  }

  // 204 No Content — return empty
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

// ── Types ──────────────────────────────────────────────────────────────────

export interface AuthUser {
  id: string;
  email: string;
  name: string;
  avatar_url: string | null;
  email_verified: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

// ── Auth endpoints ─────────────────────────────────────────────────────────

export const authApi = {
  register: (name: string, email: string, password: string) =>
    request<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ name, email, password }),
    }),

  login: (email: string, password: string) =>
    request<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  logout: (token: string) =>
    request<void>("/auth/logout", {
      method: "DELETE",
      token,
    }),

  refresh: () =>
    request<TokenResponse>("/auth/refresh", { method: "POST" }),

  getMe: (token: string) =>
    request<AuthUser>("/auth/me", { token }),

  updateProfile: (token: string, data: { name?: string; email?: string }) =>
    request<AuthUser>("/auth/profile", {
      method: "PATCH",
      body: JSON.stringify(data),
      token,
    }),

  deleteAccount: (token: string) =>
    request<void>("/auth/account", {
      method: "DELETE",
      token,
    }),

  /** Redirect browser to backend Google OAuth start */
  startGoogleLogin: () => {
    window.location.href = `${API_BASE}/auth/google`;
  },
};
