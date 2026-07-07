export type ApiErrorBody = {
  code: string;
  message: string;
  details?: unknown[];
};

export type ApiEnvelope<T> = {
  success: boolean;
  data: T | null;
  error: ApiErrorBody | null;
  meta?: Record<string, unknown> | null;
};

export type User = {
  id: string;
  email: string;
  display_name: string | null;
  created_at: string;
};

export type AuthPayload = {
  access_token: string;
  token_type: string;
  user: User;
};

export type AccessTokenPayload = {
  access_token: string;
  token_type: string;
};
