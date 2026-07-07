import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

function getApiDocsUrl(apiBase: string): string {
  const configured = import.meta.env.VITE_API_DOCS_URL;
  if (configured) {
    return configured;
  }
  if (apiBase.startsWith("http")) {
    return apiBase.replace(/\/api\/v1\/?$/, "/docs");
  }
  return "/docs";
}

const API_DOCS_URL = getApiDocsUrl(API_BASE);

type HealthResponse =
  | { success: boolean; data?: { status?: string } }
  | { status?: string };

export default function App() {
  const [apiStatus, setApiStatus] = useState<"loading" | "ok" | "error">("loading");

  useEffect(() => {
    fetch(`${API_BASE}/health`)
      .then((res) => (res.ok ? res.json() : Promise.reject(new Error("not ok"))))
      .then((body: HealthResponse) => {
        const status = "data" in body ? body.data?.status : body.status;
        setApiStatus(status === "ok" ? "ok" : "error");
      })
      .catch(() => setApiStatus("error"));
  }, []);

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-6 p-8">
      <div className="text-center space-y-2">
        <h1 className="text-4xl font-bold tracking-tight">Dev Toolbox</h1>
        <p className="text-muted-foreground max-w-md">
          Developer utilities monorepo — Phase 1 scaffold. Auth, tools, and history
          coming in later phases.
        </p>
      </div>

      <div className="rounded-lg border border-border bg-card p-6 text-card-foreground shadow-sm min-w-[280px]">
        <p className="text-sm font-medium mb-2">API status</p>
        <p className="text-sm text-muted-foreground">
          {apiStatus === "loading" && "Checking backend…"}
          {apiStatus === "ok" && "Backend is healthy"}
          {apiStatus === "error" && "Backend unreachable"}
        </p>
      </div>

      <Button variant="outline" onClick={() => window.open(API_DOCS_URL, "_blank")}>
        Open API docs
      </Button>
    </main>
  );
}
