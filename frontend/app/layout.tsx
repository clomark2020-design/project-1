import type { Metadata } from "next";
import {
  Activity,
  Bell,
  CandlestickChart,
  Gauge,
  History,
  ListChecks,
  Settings,
  Star,
  Trophy,
  Zap
} from "lucide-react";
import Link from "next/link";
import { ThemeToggle } from "@/components/ThemeToggle";
import "./globals.css";

export const metadata: Metadata = {
  title: "VCP/SEPA Screener",
  description: "NSE/BSE VCP and SEPA screening console"
};

const nav = [
  { href: "/", label: "Dashboard", icon: Gauge },
  { href: "/watchlist", label: "Watchlist", icon: Star },
  { href: "/signals", label: "Buy Signals", icon: Bell },
  { href: "/rankings", label: "Rankings", icon: Trophy },
  { href: "/stocks/SUNPHARMA", label: "Stock Detail", icon: CandlestickChart },
  { href: "/climax-setups", label: "Climax Setups", icon: Zap },
  { href: "/signal-log", label: "Signal Log", icon: History },
  { href: "/admin", label: "Admin", icon: Settings }
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="shell">
          <aside className="sidebar">
            <div className="brand-row">
              <div className="brand">
                <Activity size={24} />
                <span>VCP SEPA</span>
              </div>
              <ThemeToggle />
            </div>
            <nav className="nav">
              {nav.map((item) => {
                const Icon = item.icon;
                return (
                  <Link href={item.href} key={item.href}>
                    <Icon size={18} />
                    {item.label}
                  </Link>
                );
              })}
            </nav>
            <div className="list-row">
              <ListChecks size={18} />
              <span>Replay ready</span>
            </div>
          </aside>
          <main className="main">{children}</main>
        </div>
      </body>
    </html>
  );
}
