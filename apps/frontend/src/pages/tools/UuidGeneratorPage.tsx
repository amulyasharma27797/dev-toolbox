import { useState } from "react";

import { useUuidToolMutation } from "@/api/tools";
import { ToolWorkbench } from "@/components/tools/ToolWorkbench";
import { formatToolOutput } from "@/lib/tool-output";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function UuidGeneratorPage() {
  const [count, setCount] = useState("1");
  const [output, setOutput] = useState("");
  const mutation = useUuidToolMutation();

  const run = () => {
    const parsed = Number.parseInt(count, 10);
    mutation.mutate(
      { count: Number.isNaN(parsed) ? 1 : parsed },
      {
        onSuccess: (data) => setOutput(formatToolOutput(data.output)),
      },
    );
  };

  return (
    <ToolWorkbench
      title="UUID v4 Generator"
      description="Generate one or more random UUID v4 values (max 100 per request)."
      input={count}
      onInputChange={setCount}
      output={output}
      onRun={run}
      isLoading={mutation.isPending}
      error={mutation.error}
      inputLabel="Count"
      controls={
        <div className="space-y-2">
          <Label htmlFor="uuid-count">How many UUIDs?</Label>
          <Input
            id="uuid-count"
            type="number"
            min={1}
            max={100}
            value={count}
            onChange={(event) => setCount(event.target.value)}
          />
        </div>
      }
      runLabel="Generate"
    />
  );
}
