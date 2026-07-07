import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch, parseEnvelope, setAccessToken } from "@/api/client";
import type { AccessTokenPayload, AuthPayload, User } from "@/types/api";

export const authKeys = {
  me: ["auth", "me"] as const,
};

export async function registerUser(input: {
  email: string;
  password: string;
  display_name?: string;
}): Promise<AuthPayload> {
  const response = await apiFetch("/auth/register", {
    method: "POST",
    auth: false,
    body: JSON.stringify(input),
  });
  const data = await parseEnvelope<AuthPayload>(response);
  setAccessToken(data.access_token);
  return data;
}

export async function loginUser(input: {
  email: string;
  password: string;
}): Promise<AuthPayload> {
  const response = await apiFetch("/auth/login", {
    method: "POST",
    auth: false,
    body: JSON.stringify(input),
  });
  const data = await parseEnvelope<AuthPayload>(response);
  setAccessToken(data.access_token);
  return data;
}

export async function logoutUser(): Promise<void> {
  const response = await apiFetch("/auth/logout", { method: "POST" });
  await parseEnvelope<{ message: string }>(response);
  setAccessToken(null);
}

export async function refreshSession(): Promise<AccessTokenPayload | null> {
  const response = await apiFetch("/auth/refresh", {
    method: "POST",
    auth: false,
    retryOnUnauthorized: false,
  });

  if (!response.ok) {
    setAccessToken(null);
    return null;
  }

  const data = await parseEnvelope<AccessTokenPayload>(response);
  setAccessToken(data.access_token);
  return data;
}

export async function fetchMe(): Promise<User> {
  const response = await apiFetch("/auth/me");
  return parseEnvelope<User>(response);
}

export function useMe(enabled: boolean) {
  return useQuery({
    queryKey: authKeys.me,
    queryFn: fetchMe,
    enabled,
    retry: false,
  });
}

export function useLoginMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: loginUser,
    onSuccess: (data) => {
      queryClient.setQueryData(authKeys.me, data.user);
    },
  });
}

export function useRegisterMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: registerUser,
    onSuccess: (data) => {
      queryClient.setQueryData(authKeys.me, data.user);
    },
  });
}

export function useLogoutMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: logoutUser,
    onSuccess: () => {
      queryClient.setQueryData(authKeys.me, null);
      queryClient.removeQueries({ queryKey: authKeys.me });
    },
  });
}
