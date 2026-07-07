import { ChevronDown, ChevronRight, Trash2 } from "lucide-react";
import { useState } from "react";

import {
  useClearHistoryMutation,
  useDeleteHistoryEntryMutation,
  useHistoryList,
} from "@/api/history";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { ApiError } from "@/api/client";
import { HISTORY_TOOLS, formatToolLabel, type HistoryEntry } from "@/types/history";

const PAGE_SIZE = 10;

function formatTimestamp(value: string): string {
  return new Date(value).toLocaleString();
}

function truncatePreview(value: string | null, max = 80): string {
  if (!value) {
    return "—";
  }
  return value.length > max ? `${value.slice(0, max)}…` : value;
}

function HistoryRow({
  entry,
  expanded,
  onToggle,
  onDelete,
  isDeleting,
}: {
  entry: HistoryEntry;
  expanded: boolean;
  onToggle: () => void;
  onDelete: () => void;
  isDeleting: boolean;
}) {
  return (
    <>
      <tr className="border-b">
        <td className="px-3 py-3">
          <Button type="button" variant="ghost" size="sm" onClick={onToggle} aria-label="Toggle details">
            {expanded ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
          </Button>
        </td>
        <td className="px-3 py-3 font-medium">{formatToolLabel(entry.tool)}</td>
        <td className="px-3 py-3 text-muted-foreground">{entry.operation}</td>
        <td className="px-3 py-3 text-sm text-muted-foreground">{truncatePreview(entry.output_preview)}</td>
        <td className="px-3 py-3 text-sm text-muted-foreground whitespace-nowrap">
          {formatTimestamp(entry.created_at)}
        </td>
        <td className="px-3 py-3 text-right">
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={onDelete}
            disabled={isDeleting}
            aria-label="Delete entry"
          >
            <Trash2 className="h-4 w-4 text-red-600" />
          </Button>
        </td>
      </tr>
      {expanded ? (
        <tr className="border-b bg-muted/40">
          <td colSpan={6} className="px-6 py-4">
            <div className="grid gap-4 md:grid-cols-2">
              <div>
                <p className="mb-2 text-sm font-medium">Input preview</p>
                <pre className="max-h-48 overflow-auto rounded-md bg-background p-3 text-xs whitespace-pre-wrap">
                  {entry.input_preview || "—"}
                </pre>
              </div>
              <div>
                <p className="mb-2 text-sm font-medium">Output preview</p>
                <pre className="max-h-48 overflow-auto rounded-md bg-background p-3 text-xs whitespace-pre-wrap">
                  {entry.output_preview || "—"}
                </pre>
              </div>
            </div>
          </td>
        </tr>
      ) : null}
    </>
  );
}

export function HistoryPage() {
  const [page, setPage] = useState(1);
  const [toolFilter, setToolFilter] = useState("");
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [confirmClear, setConfirmClear] = useState(false);
  const [pendingDeleteId, setPendingDeleteId] = useState<string | null>(null);

  const { data, isLoading, error } = useHistoryList({
    page,
    pageSize: PAGE_SIZE,
    tool: toolFilter || undefined,
  });

  const deleteMutation = useDeleteHistoryEntryMutation();
  const clearMutation = useClearHistoryMutation();

  const total = data?.meta.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const errorMessage = error instanceof ApiError ? error.message : null;

  const handleToolFilterChange = (value: string) => {
    setToolFilter(value);
    setPage(1);
    setExpandedId(null);
  };

  const handleDelete = async (id: string) => {
    if (pendingDeleteId !== id) {
      setPendingDeleteId(id);
      return;
    }

    await deleteMutation.mutateAsync(id);
    setPendingDeleteId(null);
    setExpandedId((current) => (current === id ? null : current));
  };

  const handleClearAll = async () => {
    if (!confirmClear) {
      setConfirmClear(true);
      return;
    }

    await clearMutation.mutateAsync();
    setConfirmClear(false);
    setPage(1);
    setExpandedId(null);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Execution history</h1>
          <p className="text-muted-foreground">Browse, filter, and manage your recent tool runs.</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <label className="text-sm text-muted-foreground" htmlFor="history-tool-filter">
            Tool
          </label>
          <select
            id="history-tool-filter"
            className="h-9 rounded-md border bg-background px-3 text-sm"
            value={toolFilter}
            onChange={(event) => handleToolFilterChange(event.target.value)}
          >
            {HISTORY_TOOLS.map((tool) => (
              <option key={tool.value || "all"} value={tool.value}>
                {tool.label}
              </option>
            ))}
          </select>
          <Button
            type="button"
            variant={confirmClear ? "destructive" : "outline"}
            onClick={() => void handleClearAll()}
            disabled={clearMutation.isPending || total === 0}
          >
            {confirmClear ? "Confirm clear all" : "Clear all"}
          </Button>
          {confirmClear ? (
            <Button type="button" variant="ghost" onClick={() => setConfirmClear(false)}>
              Cancel
            </Button>
          ) : null}
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>History entries</CardTitle>
          <CardDescription>
            {total === 0 ? "No tool runs recorded yet." : `${total} total entr${total === 1 ? "y" : "ies"}`}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? <p className="text-sm text-muted-foreground">Loading history…</p> : null}
          {errorMessage ? <p className="text-sm text-red-600">{errorMessage}</p> : null}

          {!isLoading && !errorMessage && total === 0 ? (
            <p className="text-sm text-muted-foreground">
              Run a tool from the sidebar to populate your history.
            </p>
          ) : null}

          {!isLoading && !errorMessage && total > 0 ? (
            <div className="space-y-4">
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b text-muted-foreground">
                      <th className="px-3 py-2 w-10" />
                      <th className="px-3 py-2">Tool</th>
                      <th className="px-3 py-2">Operation</th>
                      <th className="px-3 py-2">Output preview</th>
                      <th className="px-3 py-2">Created</th>
                      <th className="px-3 py-2 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data?.items.map((entry) => (
                      <HistoryRow
                        key={entry.id}
                        entry={entry}
                        expanded={expandedId === entry.id}
                        onToggle={() =>
                          setExpandedId((current) => (current === entry.id ? null : entry.id))
                        }
                        onDelete={() => void handleDelete(entry.id)}
                        isDeleting={deleteMutation.isPending && pendingDeleteId === entry.id}
                      />
                    ))}
                  </tbody>
                </table>
              </div>

              {pendingDeleteId ? (
                <p className="text-sm text-amber-700">
                  Click delete again to confirm removing this entry, or choose another row.
                </p>
              ) : null}

              <div className="flex items-center justify-between">
                <p className="text-sm text-muted-foreground">
                  Page {page} of {totalPages}
                </p>
                <div className="flex gap-2">
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    disabled={page <= 1}
                    onClick={() => setPage((current) => current - 1)}
                  >
                    Previous
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    disabled={page >= totalPages}
                    onClick={() => setPage((current) => current + 1)}
                  >
                    Next
                  </Button>
                </div>
              </div>
            </div>
          ) : null}
        </CardContent>
      </Card>
    </div>
  );
}
