import { useState } from "react";

import { useJwtDecodeMutation } from "@/api/tools";
import { ToolWorkbench } from "@/components/tools/ToolWorkbench";
import { formatToolOutput } from "@/lib/tool-output";

export function JwtDecoderPage() {
  const [input, setInput] = useState("");
  const [output, setOutput] = useState("");
  const mutation = useJwtDecodeMutation();

  const run = () => {
    mutation.mutate(
      { token: input },
      {
        onSuccess: (data) => setOutput(formatToolOutput(data.output)),
      },
    );
  };

  return (
    <ToolWorkbench
      title="JWT Decoder"
      description="Decode JWT header and payload segments without verifying the signature."
      inputLabel="JWT token"
      input={input}
      onInputChange={setInput}
      output={output}
      onRun={run}
      isLoading={mutation.isPending}
      error={mutation.error}
      runLabel="Decode"
    />
  );
}
