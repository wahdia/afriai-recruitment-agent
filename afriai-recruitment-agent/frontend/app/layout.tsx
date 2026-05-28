import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "AfriAI Recruitment Agent",
  description: "Tri intelligent de candidatures par IA multi-agents",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
