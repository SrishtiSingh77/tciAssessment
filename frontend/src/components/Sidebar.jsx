import { FileText, LayoutDashboard, Sparkles, Users } from "lucide-react";
import { NavLink } from "react-router-dom";
import { cn } from "../lib/utils";

const links = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/candidates", label: "Candidates", icon: Users },
  { to: "/reports", label: "Reports", icon: FileText },
];

export function Sidebar() {
  return (
    <aside className="fixed inset-y-0 left-0 z-20 hidden w-56 bg-black text-white lg:block">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,rgba(255,255,255,0.08),transparent_34%)]" />
      <div className="relative flex h-20 items-center gap-3 px-5">
        <div className="grid h-9 w-9 place-items-center rounded-md bg-white/10">
          <Sparkles className="h-5 w-5" />
        </div>
        <div>
          <h1 className="font-bold">AI HR Screener</h1>
        </div>
      </div>
      <nav className="relative space-y-2 px-3">
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            className={({ isActive }) =>
              cn("flex items-center gap-3 rounded-md px-3 py-3 text-sm font-semibold text-white/70 transition hover:bg-white/10 hover:text-white", isActive && "bg-white text-black shadow-lg shadow-black/20")
            }
          >
            <link.icon className="h-4 w-4" />
            {link.label}
          </NavLink>
        ))}
      </nav>
      <div className="absolute bottom-5 left-3 right-3 border-t border-white/15 pt-4">
        <div className="flex items-center gap-3 px-2">
          <div className="grid h-9 w-9 place-items-center rounded-full bg-white text-sm font-bold text-black">H</div>
          <div>
            <p className="text-sm font-semibold">HR Admin</p>
            <p className="text-xs text-white/60">hr@company.com</p>
          </div>
        </div>
      </div>
    </aside>
  );
}
