import "./globals.css";
import type { ReactNode } from "react";
import Image from "next/image";
import nashLogo from "../assets/icon-02-primary.png";

export const metadata = {
  title: "Nash Paints AI Assistant",
  description:
    "Ask the Nash Paints AI Consultant, explore products, and preview virtual repaints.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-np-gray text-np-black">
        <div className="min-h-screen flex flex-col">
          <header className="border-b border-neutral-800 bg-np-black text-white">
            <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
              <div className="flex items-center gap-2">
                <Image
                  src={nashLogo}
                  alt="Nash Paints Logo"
                  width={32}
                  height={32}
                  className="h-8 w-8 object-contain"
                />
                <div className="flex flex-col leading-tight">
                  <span className="text-sm font-semibold uppercase tracking-[0.18em] text-np-red">
                    Nash Paints
                  </span>
                  <span className="text-xs text-neutral-300">
                    AI Colour & Coatings Consultant
                  </span>
                </div>
              </div>
            </div>
          </header>
          <main className="flex-1 overflow-hidden">{children}</main>
        </div>
      </body>
    </html>
  );
}
