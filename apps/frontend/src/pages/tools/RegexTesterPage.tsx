import { useState } from "react";

import { useRegexToolMutation } from "@/api/tools";
import { ToolWorkbench } from "@/components/tools/ToolWorkbench";
import { formatToolOutput } from "@/lib/tool-output";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function RegexTesterPage() {
  const [pattern, setPattern] = useState("");
  const [flags, setFlags] = useState("i");
  const [testString, setTestString] = useState("");
  const [output, setOutput] = useState("");
  const mutation = useRegexToolMutation();

  const run = () => {
    mutation.mutate(
      { pattern, test_string: testString, flags: flags || undefined },
      {
        onSuccess: (data) => setOutput(formatToolOutput(data.output)),
      },
    );
  };

  return (
    <ToolWorkbench
      title="Regex Tester"
      description="Test a regular expression against a string and inspect matches."
      input={testString}
      onInputChange={setTestString}
      output={output}
      onRun={run}
      isLoading={mutation.isPending}
      error={mutation.error}
      inputLabel="Test string"
      controls={
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="regex-pattern">Pattern</Label>
            <Input
              id="regex-pattern"
              value={pattern}
              onChange={(event) => setPattern(event.target.value)}
              placeholder="(\\w+)"
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="regex-flags">Flags</Label>
            <Input
              id="regex-flags"
              value={flags}
              onChange={(event) => setFlags(event.target.value)}
              placeholder="i"
            />
          </div>
        </div>
      }
      runLabel="Test regex"
      canRun={pattern.trim().length > 0}
    />
  );
}
