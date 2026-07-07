import { Link } from "react-router-dom";

import { useHistoryList } from "@/api/history";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { formatToolLabel } from "@/types/history";

export function RecentHistoryWidget() {
  const { data, isLoading } = useHistoryList({ page: 1, pageSize: 5 });

  const items = data?.items ?? [];

  return (
    <Card>
      <CardHeader className="flex flex-row items-start justify-between gap-4">
        <div>
          <CardTitle>Recent activity</CardTitle>
          <CardDescription>Your last five tool executions.</CardDescription>
        </div>
        <Button asChild variant="outline" size="sm">
          <Link to="/history">View all</Link>
        </Button>
      </CardHeader>
      <CardContent>
        {isLoading ? <p className="text-sm text-muted-foreground">Loading recent history…</p> : null}

        {!isLoading && items.length === 0 ? (
          <p className="text-sm text-muted-foreground">No tool runs yet. Try a quick link below.</p>
        ) : null}

        {!isLoading && items.length > 0 ? (
          <ul className="space-y-3">
            {items.map((entry) => (
              <li key={entry.id} className="flex items-start justify-between gap-4 border-b pb-3 last:border-0 last:pb-0">
                <div className="min-w-0">
                  <p className="font-medium">{formatToolLabel(entry.tool)}</p>
                  <p className="text-sm text-muted-foreground truncate">
                    {entry.operation}
                    {entry.output_preview ? ` · ${entry.output_preview}` : ""}
                  </p>
                </div>
                <time className="shrink-0 text-xs text-muted-foreground whitespace-nowrap">
                  {new Date(entry.created_at).toLocaleString()}
                </time>
              </li>
            ))}
          </ul>
        ) : null}
      </CardContent>
    </Card>
  );
}
