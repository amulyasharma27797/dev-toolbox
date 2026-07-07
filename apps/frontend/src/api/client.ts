import type { ApiEnvelope } from "@/types/api";

export const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

export class ApiError extends Error {
  code: string;
  status: number;

  constructor(code: string, message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

let accessToken: string | null = null;
let refreshPromise: Promise<string | null> | null = null;

export function getAccessToken(): string | null {
  return accessToken;
}

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export async function parseEnvelope<T>(response: Response): Promise<T> {
  const body = (await response.json()) as ApiEnvelope<T>;

  if (!response.ok || !body.success || body.data === null) {
    throw new ApiError(
      body.error?.code ?? "request_failed",
      body.error?.message ?? "Request failed",
      response.status,
    );
  }

  return body.data;
}

export async function parseEnvelopeWithMeta<T>(
  response: Response,
): Promise<{ data: T; meta: Record<string, unknown> | null }> {
  const body = (await response.json()) as ApiEnvelope<T>;

  if (!response.ok || !body.success || body.data === null) {
    throw new ApiError(
      body.error?.code ?? "request_failed",
      body.error?.message ?? "Request failed",
      response.status,
    );
  }

  return { data: body.data, meta: body.meta ?? null };
}

async function refreshAccessToken(): Promise<string | null> {
  if (!refreshPromise) {
    refreshPromise = (async () => {
      try {
        const response = await fetch(`${API_BASE}/auth/refresh`, {
          method: "POST",
          credentials: "include",
        });

        if (!response.ok) {
          setAccessToken(null);
          return null;
        }

        const data = await parseEnvelope<{ access_token: string }>(response);
        setAccessToken(data.access_token);
        return data.access_token;
      } catch {
        setAccessToken(null);
        return null;
      } finally {
        refreshPromise = null;
      }
    })();
  }

  return refreshPromise;
}

type ApiFetchOptions = RequestInit & {
  auth?: boolean;
  retryOnUnauthorized?: boolean;
};

export async function apiFetch(path: string, options: ApiFetchOptions = {}): Promise<Response> {
  const { auth = true, retryOnUnauthorized = true, headers, ...init } = options;
  const requestHeaders = new Headers(headers);

  if (auth && accessToken) {
    requestHeaders.set("Authorization", `Bearer ${accessToken}`);
  }

  if (init.body && !requestHeaders.has("Content-Type")) {
    requestHeaders.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: requestHeaders,
    credentials: "include",
  });

  if (response.status === 401 && auth && retryOnUnauthorized && accessToken) {
    const newToken = await refreshAccessToken();
    if (newToken) {
      return apiFetch(path, { ...options, retryOnUnauthorized: false });
    }
  }

  return response;
}

export function getApiDocsUrl(): string {
  const configured = import.meta.env.VITE_API_DOCS_URL;
  if (configured) {
    return configured;
  }
  if (API_BASE.startsWith("http")) {
    return API_BASE.replace(/\/api\/v1\/?$/, "/docs");
  }
  return "/docs";
}
