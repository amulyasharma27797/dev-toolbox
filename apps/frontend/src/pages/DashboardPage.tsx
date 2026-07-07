import { Link } from "react-router-dom";

import { getApiDocsUrl } from "@/api/client";
import { RecentHistoryWidget } from "@/components/history/RecentHistoryWidget";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/hooks/useAuth";

const quickLinks = [
  { to: "/tools/json-formatter", label: "JSON Formatter" },
  { to: "/tools/jwt-decoder", label: "JWT Decoder" },
  { to: "/tools/base64", label: "Base64 Encode / Decode" },
  { to: "/tools/regex-tester", label: "Regex Tester" },
  { to: "/tools/uuid-generator", label: "UUID Generator" },
  { to: "/history", label: "Execution History" },
];

export function DashboardPage() {
  const { user } = useAuth();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Welcome back</h1>
        <p className="text-muted-foreground">
          {user?.display_name || user?.email}, your developer utilities workspace is ready.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Quick links</CardTitle>
          <CardDescription>Jump straight into your developer utilities.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-2">
          {quickLinks.map((link) => (
            <Button key={link.to} asChild variant="outline">
              <Link to={link.to}>{link.label}</Link>
            </Button>
          ))}
          <Button variant="outline" onClick={() => window.open(getApiDocsUrl(), "_blank")}>
            API docs
          </Button>
        </CardContent>
      </Card>

      <RecentHistoryWidget />
    </div>
  );
}
