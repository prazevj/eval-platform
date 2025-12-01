"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, PlayCircle, Settings, FileText, List, Database } from "lucide-react";

export default function Navbar() {
  const pathname = usePathname();

  return (
    <nav className="bg-[#0c2340] shadow-lg" style={{ fontFamily: "'Open Sans', sans-serif" }}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-20">
          {/* Logo Section */}
          <div className="flex-shrink-0 flex items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-xl">L</span>
              </div>
            </div>
            <div className="h-10 w-px bg-blue-700 mx-2 hidden sm:block"></div>
            <span className="text-sm font-semibold text-white hidden sm:block tracking-wider" style={{ color: 'white' }}>
              LLMOps | Evaluation
            </span>
          </div>

          {/* Navigation Links */}
          <div className="hidden md:block">
            <div className="ml-10 flex items-baseline space-x-2">
              {[
                { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
                { href: "/rag", label: "RAG App", icon: FileText },
                { href: "/playground", label: "Playground", icon: PlayCircle },
                { href: "/metrics", label: "Metrics", icon: List },
                { href: "/testset", label: "Testset", icon: Database },
                { href: "/settings", label: "Settings", icon: Settings },
              ].map((link) => {
                const Icon = link.icon;
                const isActive = pathname === link.href;
                return (
                  <Link
                    key={link.href}
                    href={link.href}
                    className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-all duration-200 ${isActive
                      ? "bg-blue-900 text-white shadow-md scale-105"
                      : "text-blue-100 hover:bg-blue-800 hover:text-white hover:scale-105"
                      }`}
                    style={{ color: isActive ? 'white' : '#dbeafe' }}
                  >
                    <Icon size={18} />
                    <span style={{ color: 'white' }}>{link.label}</span>
                  </Link>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
}
