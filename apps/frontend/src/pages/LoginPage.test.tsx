import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { LoginPage } from "@/pages/LoginPage";
import { renderWithProviders } from "@/test/utils";

vi.mock("@/api/auth", () => ({
  useLoginMutation: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
    error: null,
  }),
  useRegisterMutation: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
    error: null,
  }),
  useLogoutMutation: () => ({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
  authKeys: { me: ["auth", "me"] },
  refreshSession: vi.fn().mockResolvedValue(null),
  fetchMe: vi.fn(),
}));

vi.mock("@/hooks/useAuth", () => ({
  useAuth: () => ({
    user: null,
    isLoading: false,
    isAuthenticated: false,
    setUser: vi.fn(),
    logout: vi.fn(),
  }),
}));

describe("LoginPage", () => {
  it("renders the sign-in form", () => {
    renderWithProviders(<LoginPage />, { route: "/login" });
    expect(screen.getByRole("heading", { name: /sign in/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
  });

  it("shows validation errors on empty submit", async () => {
    const user = userEvent.setup();
    renderWithProviders(<LoginPage />, { route: "/login" });

    await user.click(screen.getByRole("button", { name: /sign in/i }));

    expect(await screen.findByText(/enter a valid email address/i)).toBeInTheDocument();
    expect(screen.getByText(/password is required/i)).toBeInTheDocument();
  });
});

describe("LoginPage auth bootstrap", () => {
  it("finishes loading on public route", async () => {
    renderWithProviders(<LoginPage />, { route: "/login" });
    await waitFor(() => {
      expect(screen.queryByText(/loading session/i)).not.toBeInTheDocument();
    });
  });
});
