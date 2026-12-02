"use client";
import { usePathname } from "next/navigation";
import Link from "next/link";
import clsx from "clsx";

const NAV = [
  {
    section: "OVERVIEW",
    items: [
      { href: "/",        label: "Dashboard",        icon: "▦" },
      { href: "/players", label: "Player List",       icon: "☰" },
    ],
  },
  {
    section: "AI TOOLS",
    items: [
      { href: "/compare",  label: "H2H Compare",      icon: "⇄" },
      { href: "/lookalike",label: "Lookalike Finder",  icon: "◎" },
      { href: "/budget",   label: "Budget Simulator",  icon: "₹" },
      { href: "/gap",      label: "Gap Analysis",      icon: "△" },
    ],
  },
];

export default function Sidebar() {
  const path = usePathname();

  return (
    <aside className="sidebar">
      {/* Branding strip */}
      <div className="px-4 py-4 border-b border-white/10">
        <p className="text-xs text-gray-500 uppercase tracking-widest font-mono">Navigation</p>
      </div>

      {/* Nav groups */}
      <nav className="flex-1 overflow-y-auto py-3 space-y-5">
        {NAV.map((group) => (
          <div key={group.section}>
            <p className="px-4 mb-1 text-[10px] text-gray-500 uppercase tracking-widest font-semibold">
              {group.section}
            </p>
            {group.items.map((item) => {
              const active = path === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={clsx(
                    "sidebar-link",
                    active && "sidebar-link-active"
                  )}
                >
                  <span className="sidebar-icon">{item.icon}</span>
                  <span>{item.label}</span>
                  {active && (
                    <span className="ml-auto w-1.5 h-1.5 rounded-full bg-carbon-blue" />
                  )}
                </Link>
              );
            })}
          </div>
        ))}
      </nav>

      {/* Bottom info */}
      <div className="px-4 py-4 border-t border-white/10 space-y-1">
        <p className="text-[10px] text-gray-500 font-mono uppercase tracking-widest">
          IBM watsonx · Granite 3-8B
        </p>
        <div className="flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
          <span className="text-[11px] text-gray-400">API live · 55 players</span>
        </div>
      </div>
    </aside>
  );
}
