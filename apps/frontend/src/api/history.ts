import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch, parseEnvelope, parseEnvelopeWithMeta } from "@/api/client";
import type { HistoryEntry, HistoryListMeta, HistoryListResult } from "@/types/history";

export const historyKeys = {
  all: ["history"] as const,
  list: (params: { page: number; pageSize: number; tool?: string }) =>
    ["history", "list", params] as const,
};

type ListParams = {
  page?: number;
  pageSize?: number;
  tool?: string;
};

async function fetchHistoryList(params: ListParams = {}): Promise<HistoryListResult> {
  const page = params.page ?? 1;
  const pageSize = params.pageSize ?? 20;
  const search = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
  });

  if (params.tool) {
    search.set("tool", params.tool);
  }

  const response = await apiFetch(`/history?${search.toString()}`);
  const { data, meta } = await parseEnvelopeWithMeta<HistoryEntry[]>(response);

  return {
    items: data,
    meta: {
      page: Number(meta?.page ?? page),
      page_size: Number(meta?.page_size ?? pageSize),
      total: Number(meta?.total ?? data.length),
    },
  };
}

async function deleteHistoryEntry(id: string): Promise<void> {
  const response = await apiFetch(`/history/${id}`, { method: "DELETE" });
  await parseEnvelope(response);
}

async function clearHistory(): Promise<number> {
  const response = await apiFetch("/history", { method: "DELETE" });
  const data = await parseEnvelope<{ deleted: number }>(response);
  return data.deleted;
}

export function useHistoryList(params: ListParams) {
  const page = params.page ?? 1;
  const pageSize = params.pageSize ?? 20;
  const tool = params.tool || undefined;

  return useQuery({
    queryKey: historyKeys.list({ page, pageSize, tool }),
    queryFn: () => fetchHistoryList({ page, pageSize, tool }),
  });
}

export function useDeleteHistoryEntryMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteHistoryEntry,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: historyKeys.all });
    },
  });
}

export function useClearHistoryMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: clearHistory,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: historyKeys.all });
    },
  });
}

export type { HistoryListMeta };
