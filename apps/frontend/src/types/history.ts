export type HistoryEntry = {
  id: string;
  tool: string;
  operation: string;
  input_preview: string | null;
  output_preview: string | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
};

export type HistoryListMeta = {
  page: number;
  page_size: number;
  total: number;
};

export type HistoryListResult = {
  items: HistoryEntry[];
  meta: HistoryListMeta;
};

export const HISTORY_TOOLS = [
  { value: "", label: "All tools" },
  { value: "json_formatter", label: "JSON Formatter" },
  { value: "jwt_decoder", label: "JWT Decoder" },
  { value: "base64", label: "Base64" },
  { value: "regex_tester", label: "Regex Tester" },
  { value: "uuid_generator", label: "UUID Generator" },
] as const;

export function formatToolLabel(tool: string): string {
  return HISTORY_TOOLS.find((item) => item.value === tool)?.label ?? tool;
}
