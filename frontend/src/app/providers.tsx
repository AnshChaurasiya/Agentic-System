/**
 * Client Providers Component
 * 
 * Wraps the application with client-side providers.
 * Must be a separate 'use client' component for Next.js App Router.
 */

'use client';

import { useEffect } from 'react';
import { ThemeProvider } from 'next-themes';
import { initializeAuth } from '@/store/authStore';

/**
 * Client-side providers wrapper
 * 
 * Initializes authentication and provides theme context.
 */
export function ClientProviders({ children }: { children: React.ReactNode }) {
  useEffect(() => {
    // Initialize auth (load user if tokens exist)
    initializeAuth();
  }, []);

  return (
    <ThemeProvider 
      attribute="class" 
      defaultTheme="system" 
      enableSystem
      disableTransitionOnChange
    >
      {children}
    </ThemeProvider>
  );
}
