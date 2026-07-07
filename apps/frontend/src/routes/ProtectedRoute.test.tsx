import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Route, Routes } from "react-router-dom";

import * as AuthHooks from "@/hooks/useAuth";
import { ProtectedRoute } from "@/routes/ProtectedRoute";
import { renderWithProviders } from "@/test/utils";

vi.mock("@/api/auth", () => ({
  refreshSession: vi.fn().mockResolvedValue(null),
  fetchMe: vi.fn(),
  useLogoutMutation: () => ({ mutateAsync: vi.fn() }),
  authKeys: { me: ["auth", "me"] },
}));

function ProtectedContent() {
  return <div>Protected content</div>;
}

describe("ProtectedRoute", () => {
  it("redirects unauthenticated users to login", async () => {
    renderWithProviders(
      <Routes>
        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<ProtectedContent />} />
        </Route>
        <Route path="/login" element={<div>Login page</div>} />
      </Routes>,
      { route: "/" },
    );

    expect(await screen.findByText("Login page")).toBeInTheDocument();
  });

  it("renders protected content when authenticated", async () => {
    vi.spyOn(AuthHooks, "useAuth").mockReturnValue({
      user: {
        id: "user-1",
        email: "user@example.com",
        display_name: "User",
        created_at: "2026-01-01T00:00:00Z",
      },
      isLoading: false,
      isAuthenticated: true,
      setUser: vi.fn(),
      logout: vi.fn(),
    });

    renderWithProviders(
      <Routes>
        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<ProtectedContent />} />
        </Route>
      </Routes>,
      { route: "/" },
    );

    expect(await screen.findByText("Protected content")).toBeInTheDocument();
  });
});
