import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { JsonFormatterPage } from "@/pages/tools/JsonFormatterPage";

const mutateMock = vi.fn();

vi.mock("@/api/tools", () => ({
  useJsonToolMutation: () => ({
    mutate: mutateMock,
    isPending: false,
    error: null,
  }),
}));

describe("JsonFormatterPage", () => {
  it("renders input and output panels", () => {
    render(<JsonFormatterPage />);
    expect(screen.getByRole("heading", { name: /json formatter/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/value/i)).toBeInTheDocument();
    expect(screen.getByText(/run the tool to see output here/i)).toBeInTheDocument();
  });

  it("calls the JSON tool mutation on submit", async () => {
    const user = userEvent.setup();
    render(<JsonFormatterPage />);

    await user.click(screen.getByRole("button", { name: /^run$/i }));

    expect(mutateMock).toHaveBeenCalledWith(
      expect.objectContaining({ operation: "format" }),
      expect.any(Object),
    );
  });
});
