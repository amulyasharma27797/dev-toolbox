import { Copy } from "lucide-react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { ApiError } from "@/api/client";

type ToolWorkbenchProps = {
  title: string;
  description: string;
  inputLabel?: string;
  input: string;
  onInputChange: (value: string) => void;
  output: string;
  controls?: ReactNode;
  onRun: () => void;
  isLoading: boolean;
  error: unknown;
  runLabel?: string;
  canRun?: boolean;
};

function formatOutput(value: string) {
  return value || "Run the tool to see output here.";
}

export function ToolWorkbench({
  title,
  description,
  inputLabel = "Input",
  input,
  onInputChange,
  output,
  controls,
  onRun,
  isLoading,
  error,
  runLabel = "Run",
  canRun,
}: ToolWorkbenchProps) {
  const errorMessage = error instanceof ApiError ? error.message : null;
  const runnable = canRun ?? Boolean(input.trim());

  const copyOutput = async () => {
    if (!output) {
      return;
    }
    await navigator.clipboard.writeText(output);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">{title}</h1>
        <p className="text-muted-foreground">{description}</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>{inputLabel}</CardTitle>
            <CardDescription>Enter the value to process.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {controls}
            <div className="space-y-2">
              <Label htmlFor="tool-input">Value</Label>
              <Textarea
                id="tool-input"
                value={input}
                onChange={(event) => onInputChange(event.target.value)}
                placeholder="Paste input here"
              />
            </div>
            <Button type="button" onClick={onRun} disabled={isLoading || !runnable}>
              {isLoading ? "Running…" : runLabel}
            </Button>
            {errorMessage ? <p className="text-sm text-red-600">{errorMessage}</p> : null}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-start justify-between gap-4">
            <div>
              <CardTitle>Output</CardTitle>
              <CardDescription>Result from the server-side tool.</CardDescription>
            </div>
            <Button type="button" variant="outline" size="sm" onClick={() => void copyOutput()} disabled={!output}>
              <Copy className="h-4 w-4" />
              Copy
            </Button>
          </CardHeader>
          <CardContent>
            <pre className="max-h-[420px] overflow-auto rounded-md bg-muted p-4 text-sm whitespace-pre-wrap">
              {formatOutput(output)}
            </pre>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
