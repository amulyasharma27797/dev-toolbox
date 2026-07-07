import { useState } from "react";

import { useJsonToolMutation } from "@/api/tools";
import { ToolWorkbench } from "@/components/tools/ToolWorkbench";
import { formatToolOutput } from "@/lib/tool-output";
import { Button } from "@/components/ui/button";
import type { JsonOperation } from "@/types/tools";

const operations: { value: JsonOperation; label: string }[] = [
  { value: "format", label: "Format" },
  { value: "minify", label: "Minify" },
  { value: "validate", label: "Validate" },
];

export function JsonFormatterPage() {
  const [input, setInput] = useState('{"hello":"world"}');
  const [operation, setOperation] = useState<JsonOperation>("format");
  const [output, setOutput] = useState("");
  const mutation = useJsonToolMutation();

  const run = () => {
    mutation.mutate(
      { input, operation },
      {
        onSuccess: (data) => setOutput(formatToolOutput(data.output)),
      },
    );
  };

  return (
    <ToolWorkbench
      title="JSON Formatter"
      description="Format, minify, or validate JSON using the backend tool service."
      input={input}
      onInputChange={setInput}
      output={output}
      onRun={run}
      isLoading={mutation.isPending}
      error={mutation.error}
      controls={
        <div className="flex flex-wrap gap-2">
          {operations.map((item) => (
            <Button
              key={item.value}
              type="button"
              size="sm"
              variant={operation === item.value ? "default" : "outline"}
              onClick={() => setOperation(item.value)}
            >
              {item.label}
            </Button>
          ))}
        </div>
      }
    />
  );
}
