import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import App from "@/App";
import { AuthProvider } from "@/contexts/AuthProvider";
import { ThemeProvider } from "@/contexts/ThemeProvider";

vi.mock("@/api/auth", () => ({
  refreshSession: vi.fn().mockResolvedValue(null),
  fetchMe: vi.fn(),
  useLoginMutation: () => ({ mutateAsync: vi.fn(), isPending: false, error: null }),
  useRegisterMutation: () => ({ mutateAsync: vi.fn(), isPending: false, error: null }),
  useLogoutMutation: () => ({ mutateAsync: vi.fn(), isPending: false }),
  authKeys: { me: ["auth", "me"] },
}));

function renderApp() {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return render(
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>
          <App />
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>,
  );
}

describe("App", () => {
  it("redirects unauthenticated users to login", async () => {
    renderApp();
    expect(await screen.findByRole("heading", { name: /sign in/i })).toBeInTheDocument();
  });
});
