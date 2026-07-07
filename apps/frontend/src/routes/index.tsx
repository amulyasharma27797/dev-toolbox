import { createBrowserRouter, Navigate } from "react-router-dom";

import { AppShell } from "@/components/layout/AppShell";
import { DashboardPage } from "@/pages/DashboardPage";
import { LoginPage } from "@/pages/LoginPage";
import { PlaceholderPage } from "@/pages/PlaceholderPage";
import { RegisterPage } from "@/pages/RegisterPage";
import { Base64Page } from "@/pages/tools/Base64Page";
import { JsonFormatterPage } from "@/pages/tools/JsonFormatterPage";
import { JwtDecoderPage } from "@/pages/tools/JwtDecoderPage";
import { RegexTesterPage } from "@/pages/tools/RegexTesterPage";
import { UuidGeneratorPage } from "@/pages/tools/UuidGeneratorPage";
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
          { path: "tools/json-formatter", element: <JsonFormatterPage /> },
          { path: "tools/jwt-decoder", element: <JwtDecoderPage /> },
          { path: "tools/base64", element: <Base64Page /> },
          { path: "tools/regex-tester", element: <RegexTesterPage /> },
          { path: "tools/uuid-generator", element: <UuidGeneratorPage /> },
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
