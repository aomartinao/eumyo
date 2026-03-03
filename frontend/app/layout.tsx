import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "EUMYO Opportunity Landscape",
  description: "Interactive map of youth opportunities across Europe"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
