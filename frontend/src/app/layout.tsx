import type { Metadata } from "next";
import { AppShell } from "@/components/layout/app-shell";
import "./globals.css";

export const metadata: Metadata = {
  title: "VentureBoard — Multi-Agent AI Startup Simulator",
  description:
    "Startup feasibility and business intelligence platform combining deterministic economics, financial modeling, market intelligence, and multi-agent AI analysis.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full font-sans bg-[#F3F6F8] text-[#191919]">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
