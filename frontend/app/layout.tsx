import type { Metadata } from "next";

import { NavShell } from "@/components/nav-shell";
import "./globals.css";

export const metadata: Metadata = {
  title: "Highland Homes ML Demo",
  description: "Executive ML and analytics dashboard for homebuilder decision support"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <NavShell>{children}</NavShell>
      </body>
    </html>
  );
}
