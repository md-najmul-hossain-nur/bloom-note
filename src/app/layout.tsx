import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Little Note — notes, stories & date invites",
  description: "Send notes, stories, and date invites to your favourite person.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body suppressHydrationWarning>{children}</body>
    </html>
  );
}
