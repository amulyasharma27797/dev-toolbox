import { useState } from "react";

import { useBase64ToolMutation } from "@/api/tools";
import { ToolWorkbench } from "@/components/tools/ToolWorkbench";
import { formatToolOutput } from "@/lib/tool-output";
import { Button } from "@/components/ui/button";
import type { Base64Operation } from "@/types/tools";

const operations: { value: Base64Operation; label: string }[] = [
  { value: "encode", label: "Encode" },
  { value: "decode", label: "Decode" },
];

export function Base64Page() {
  const [input, setInput] = useState("Hello, Dev Toolbox");
  const [operation, setOperation] = useState<Base64Operation>("encode");
  const [output, setOutput] = useState("");
  const mutation = useBase64ToolMutation();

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
      title="Base64 Encode / Decode"
      description="Convert text to Base64 or decode Base64 back to UTF-8 text."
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
