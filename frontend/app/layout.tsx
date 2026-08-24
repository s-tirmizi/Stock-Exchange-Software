import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/nav/Sidebar";
import RealtimeTicker from "@/components/realtime/RealtimeTicker";
import DemoBanner from "@/components/ui/DemoBanner";

export const metadata: Metadata = {
  title: "PSX NOVA — Real-Time Pakistan Commercial Banks Intelligence",
  description: "Institutional-grade real-time intelligence for the PSX Commercial Banks sector.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a href="#main" className="skip-link">
          Skip to content
        </a>
        <div className="bg-grid" />
        <div className="relative z-10 flex min-h-screen">
          <Sidebar />
          <div className="flex min-w-0 flex-1 flex-col">
            <DemoBanner />
            <RealtimeTicker />
            <main id="main" className="flex-1">
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}
