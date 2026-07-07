import { History, LayoutDashboard } from "lucide-react";
import { NavLink } from "react-router-dom";

import { cn } from "@/lib/utils";

type SidebarProps = {
  onNavigate?: () => void;
};

const mainLinks = [{ to: "/", label: "Dashboard", icon: LayoutDashboard }];

const toolLinks = [
  { to: "/tools/json-formatter", label: "JSON Formatter" },
  { to: "/tools/jwt-decoder", label: "JWT Decoder" },
  { to: "/tools/base64", label: "Base64" },
  { to: "/tools/regex-tester", label: "Regex Tester" },
  { to: "/tools/uuid-generator", label: "UUID Generator" },
];

function linkClassName({ isActive }: { isActive: boolean }) {
  return cn(
    "flex items-center gap-2 rounded-md px-3 py-2 text-sm transition-colors hover:bg-muted",
    isActive && "bg-muted font-medium",
  );
}

export function Sidebar({ onNavigate }: SidebarProps) {
  return (
    <nav className="flex h-full flex-col gap-6 p-4">
      <div className="space-y-1">
        {mainLinks.map(({ to, label, icon: Icon }) => (
          <NavLink key={to} to={to} className={linkClassName} onClick={onNavigate}>
            <Icon className="h-4 w-4" />
            {label}
          </NavLink>
        ))}
        <NavLink to="/history" className={linkClassName} onClick={onNavigate}>
          <History className="h-4 w-4" />
          History
        </NavLink>
      </div>

      <div>
        <p className="mb-2 px-3 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
          Tools
        </p>
        <div className="space-y-1">
          {toolLinks.map(({ to, label }) => (
            <NavLink key={to} to={to} className={linkClassName} onClick={onNavigate}>
              {label}
            </NavLink>
          ))}
        </div>
      </div>
    </nav>
  );
}
