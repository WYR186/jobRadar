"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

const NAV_ITEMS = [
  { href: "/", label: "Dashboard" },
  { href: "/jobs", label: "Jobs" },
  { href: "/archive", label: "Archive" },
  { href: "/resumes", label: "Resumes" },
  { href: "/preferences", label: "Preferences" },
  { href: "/notifications", label: "Notifications" }
];

interface AppShellProps {
  children: ReactNode;
}

function pageTitleFor(pathname: string): string {
  if (pathname.startsWith("/jobs/")) {
    return "Job Decision Detail";
  }
  if (pathname.startsWith("/jobs")) {
    return "Decision Jobs List";
  }
  if (pathname.startsWith("/notifications")) {
    return "Notifications & Digest Center";
  }
  if (pathname.startsWith("/archive")) {
    return "Export & Archive Center";
  }
  if (pathname.startsWith("/resumes")) {
    return "Resume Manager";
  }
  if (pathname.startsWith("/preferences")) {
    return "Preferences & Risk Controls";
  }
  return "Decision Dashboard";
}

function isActive(pathname: string, href: string): boolean {
  if (href === "/") {
    return pathname === "/";
  }
  if (href === "/jobs") {
    return pathname.startsWith("/jobs");
  }
  return pathname.startsWith(href);
}

export function AppShell({ children }: AppShellProps): JSX.Element {
  const pathname = usePathname();
  const pageTitle = pageTitleFor(pathname);

  return (
    <div className="app-root">
      <aside className="rail">
        <div className="brand-block">
          <p className="eyebrow">Decision Support</p>
          <h1 className="brand">JobRadar</h1>
          <p className="subtitle">Sponsor-aware career dashboard for F1/OPT hiring cycles.</p>
        </div>

        <nav className="rail-nav" aria-label="Primary">
          {NAV_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`rail-link ${isActive(pathname, item.href) ? "active" : ""}`}
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </aside>

      <div className="content-area">
        <header className="topbar">
          <p className="topbar-title">{pageTitle}</p>
          <p className="topbar-meta">International Student Job Intelligence · Decision-first UI</p>
        </header>
        <main className="main-content">{children}</main>
      </div>
    </div>
  );
}
