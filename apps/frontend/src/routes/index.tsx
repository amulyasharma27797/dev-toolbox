import { createBrowserRouter, Navigate } from "react-router-dom";

import { AppShell } from "@/components/layout/AppShell";
import { DashboardPage } from "@/pages/DashboardPage";
import { LoginPage } from "@/pages/LoginPage";
import { PlaceholderPage } from "@/pages/PlaceholderPage";
import { RegisterPage } from "@/pages/RegisterPage";
import { ProtectedRoute, PublicRoute } from "@/routes/ProtectedRoute";

export const router = createBrowserRouter([
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <AppShell />,
        children: [
          { index: true, element: <DashboardPage /> },
          { path: "history", element: <PlaceholderPage title="History" /> },
          {
            path: "tools/json-formatter",
            element: <PlaceholderPage title="JSON Formatter" />,
          },
          {
            path: "tools/jwt-decoder",
            element: <PlaceholderPage title="JWT Decoder" />,
          },
          { path: "tools/base64", element: <PlaceholderPage title="Base64" /> },
          {
            path: "tools/regex-tester",
            element: <PlaceholderPage title="Regex Tester" />,
          },
          {
            path: "tools/uuid-generator",
            element: <PlaceholderPage title="UUID Generator" />,
          },
        ],
      },
    ],
  },
  {
    element: <PublicRoute />,
    children: [
      { path: "login", element: <LoginPage /> },
      { path: "register", element: <RegisterPage /> },
    ],
  },
  { path: "*", element: <Navigate to="/" replace /> },
]);
