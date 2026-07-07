export type ToolOperationResult = {
  output: unknown;
  operation: string;
};

export type JsonOperation = "format" | "minify" | "validate";
export type Base64Operation = "encode" | "decode";
