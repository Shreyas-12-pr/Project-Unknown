import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SignalTrial — Project UNKNOWN",
  description: "Find out which past outages would look alike after a telemetry cut. Explore an interactive incident replay and scope a supervised offline assessment.",
  icons: {icon: "/favicon.svg"},
};

export default function Layout({children}: {children: React.ReactNode}) {
  return <html lang="en"><body>{children}</body></html>;
}
