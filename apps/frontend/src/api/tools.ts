import { useMutation } from "@tanstack/react-query";

import { apiFetch, parseEnvelope } from "@/api/client";
import type { Base64Operation, JsonOperation, ToolOperationResult } from "@/types/tools";

async function postTool<TBody extends object>(path: string, body: TBody): Promise<ToolOperationResult> {
  const response = await apiFetch(path, {
    method: "POST",
    body: JSON.stringify(body),
  });
  return parseEnvelope<ToolOperationResult>(response);
}

export function useJsonToolMutation() {
  return useMutation({
    mutationFn: ({ input, operation }: { input: string; operation: JsonOperation }) =>
      postTool("/tools/json", { input, operation }),
  });
}

export function useJwtDecodeMutation() {
  return useMutation({
    mutationFn: ({ token }: { token: string }) => postTool("/tools/jwt/decode", { token }),
  });
}

export function useBase64ToolMutation() {
  return useMutation({
    mutationFn: ({ input, operation }: { input: string; operation: Base64Operation }) =>
      postTool("/tools/base64", { input, operation }),
  });
}

export function useRegexToolMutation() {
  return useMutation({
    mutationFn: ({
      pattern,
      test_string,
      flags,
    }: {
      pattern: string;
      test_string: string;
      flags?: string;
    }) => postTool("/tools/regex", { pattern, test_string, flags }),
  });
}

export function useUuidToolMutation() {
  return useMutation({
    mutationFn: ({ count }: { count: number }) => postTool("/tools/uuid", { count }),
  });
}
