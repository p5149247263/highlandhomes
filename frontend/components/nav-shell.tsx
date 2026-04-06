import Link from "next/link";
import { ReactNode } from "react";

const links = [
  { href: "/", label: "Executive Overview" },
  { href: "/lead-conversion", label: "Lead Conversion" },
  { href: "/upgrade-propensity", label: "Upgrade Propensity" },
  { href: "/sales-forecast", label: "Sales Forecast" },
  { href: "/pipeline", label: "Data / Pipeline View" }
];

export function NavShell({ children }: { children: ReactNode }) {
  return (
    <div className="mx-auto flex min-h-screen w-full max-w-[1500px] gap-4 px-4 py-4 lg:gap-6">
      <aside className="sticky top-4 hidden h-[calc(100vh-2rem)] w-72 rounded-2xl bg-ink p-6 text-white shadow-panel lg:block">
        <p className="text-xs uppercase tracking-[0.2em] text-teal-100">Highland Homes</p>
        <h1 className="mt-2 text-2xl font-semibold">ML Decision Cockpit</h1>
        <p className="mt-3 text-sm text-slate-300">
          Buyer Journey Engagement, Conversion Intelligence, and Community Sales Outlook.
        </p>
        <nav className="mt-8 space-y-2">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="block rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm transition hover:bg-white/15"
            >
              {link.label}
            </Link>
          ))}
        </nav>
      </aside>

      <main className="page-enter flex-1 pb-10">
        <div className="mb-4 rounded-2xl bg-gradient-to-r from-accent to-teal-500 p-4 text-white shadow-panel lg:hidden">
          <h1 className="text-xl font-semibold">Highland Homes ML Decision Cockpit</h1>
          <p className="text-sm text-teal-50">Executive + analyst ready demo</p>
          <div className="mt-3 flex flex-wrap gap-2">
            {links.map((link) => (
              <Link key={link.href} href={link.href} className="rounded-md bg-white/15 px-3 py-1 text-xs">
                {link.label}
              </Link>
            ))}
          </div>
        </div>
        {children}
      </main>
    </div>
  );
}
