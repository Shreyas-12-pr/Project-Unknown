import type { Metadata } from "next";
import {canonical, title, description} from "./publication";
import "./globals.css";

export const metadata: Metadata = {
  title,description,
  icons: {icon: "/favicon.svg"},
  robots: {index: Boolean(canonical), follow: Boolean(canonical)},
  ...(canonical?{alternates:{canonical}}:{}),
  openGraph:{type:"website",siteName:"SignalTrial",title,description,url:canonical},
  twitter:{card:"summary",title,description}
};

export default function Layout({children}: {children: React.ReactNode}) {
  return <html lang="en"><body>{children}</body></html>;
}
