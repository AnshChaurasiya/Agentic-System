/**
 * Dashboard Layout - Protected dashboard area
 * 
 * Provides:
 * - Authentication check
 * - Navigation sidebar
 * - Protected route wrapper
 */

'use client';

import { useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '@/hooks/useAuth';
import { ThemeToggle } from '@/components/theme-toggle';
import { Bot } from 'lucide-react';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, isLoading, logout } = useAuth();

  // Skip auth check for now to allow UI development
  const SKIP_AUTH = process.env.NEXT_PUBLIC_SKIP_AUTH === 'true';

  // Redirect to sign-in if not authenticated (unless skip auth is enabled)
  useEffect(() => {
    if (!SKIP_AUTH && !isLoading && !user) {
      router.push('/auth/sign-in');
    }
  }, [user, isLoading, router, SKIP_AUTH]);

  // Show loading state (unless skip auth is enabled)
  if (!SKIP_AUTH && (isLoading || !user)) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-muted-foreground">Loading...</p>
      </div>
    );
  }

  const navLinks = [
    { href: '/dashboard/models', label: 'Models', enabled: true },
    { href: '/dashboard/providers', label: 'Providers', enabled: true },
    { href: '/dashboard/agents', label: 'Agents', enabled: true },
    { href: '/dashboard/chat', label: 'Chat', enabled: true },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-background to-accent/5">
      {/* Navigation */}
      <nav className="border-b backdrop-blur-sm bg-background/80 sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-8">
            <Link href="/dashboard/models" className="flex items-center gap-2 group">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 text-white font-bold text-lg shadow-md group-hover:scale-105 transition-transform">
                <Bot className="h-5 w-5" />
              </div>
              <span className="text-xl font-bold bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text">
                AI Agent Platform
              </span>
            </Link>
            <div className="flex gap-4">
              {navLinks.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`text-sm px-3 py-1.5 rounded-md transition-all ${
                    pathname === link.href
                      ? 'bg-accent text-foreground font-medium'
                      : 'text-muted-foreground hover:text-foreground hover:bg-accent/50'
                  }`}
                >
                  {link.label}
                </Link>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-4">
            <ThemeToggle />
            {user && (
              <>
                <span className="text-sm text-muted-foreground">
                  {user.email}
                </span>
                <button
                  onClick={logout}
                  className="text-sm text-muted-foreground hover:text-foreground transition-colors"
                >
                  Logout
                </button>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">{children}</main>
    </div>
  );
}
