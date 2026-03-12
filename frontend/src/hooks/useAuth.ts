/**
 * Authentication Hook
 * 
 * Custom React hook for accessing authentication state and actions.
 * Provides convenient access to auth store with optional route protection.
 * 
 * Features:
 * - Access to user data and auth status
 * - Login, register, logout functions
 * - Optional automatic redirect for unauthenticated users
 * - Loading and error states
 * 
 * @module hooks/useAuth
 */

'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/authStore';

/**
 * Hook options interface
 */
interface UseAuthOptions {
  /**
   * If true, redirects unauthenticated users to sign-in page
   * @default false
   */
  requireAuth?: boolean;
  
  /**
   * Redirect path for unauthenticated users
   * @default '/auth/sign-in'
   */
  redirectTo?: string;
  
  /**
   * If true, redirects authenticated users (useful for auth pages)
   * @default false
   */
  redirectIfAuthenticated?: boolean;
  
  /**
   * Redirect path for authenticated users
   * @default '/'
   */
  redirectAuthTo?: string;
}

/**
 * Authentication hook with route protection
 * 
 * Provides access to authentication state and actions. Can automatically
 * redirect unauthenticated or authenticated users based on options.
 * 
 * @param options - Configuration options for authentication behavior
 * @returns Authentication state and actions
 * 
 * @example
 * ```typescript
 * // Basic usage (no protection)
 * const { user, isAuthenticated, login, logout } = useAuth();
 * 
 * // Protected route (requires authentication)
 * const { user } = useAuth({ requireAuth: true });
 * 
 * // Auth page (redirects if already authenticated)
 * const { login } = useAuth({ redirectIfAuthenticated: true });
 * 
 * // Custom redirect paths
 * const { user } = useAuth({
 *   requireAuth: true,
 *   redirectTo: '/login'
 * });
 * ```
 */
export function useAuth(options: UseAuthOptions = {}) {
  const {
    requireAuth = false,
    redirectTo = '/auth/sign-in',
    redirectIfAuthenticated = false,
    redirectAuthTo = '/'
  } = options;

  const router = useRouter();
  const authStore = useAuthStore();
  
  const {
    user,
    isAuthenticated,
    isLoading,
    error,
    login,
    register,
    logout,
    loadUser,
    clearError,
    updateUser
  } = authStore;

  /**
   * Handle authentication-based redirects
   */
  useEffect(() => {
    // Wait for initial load
    if (isLoading) return;

    // Redirect unauthenticated users on protected routes
    if (requireAuth && !isAuthenticated) {
      router.push(redirectTo);
      return;
    }

    // Redirect authenticated users on auth-only pages (like login/register)
    if (redirectIfAuthenticated && isAuthenticated) {
      router.push(redirectAuthTo);
      return;
    }
  }, [
    isAuthenticated,
    isLoading,
    requireAuth,
    redirectIfAuthenticated,
    redirectTo,
    redirectAuthTo,
    router
  ]);

  /**
   * Load user data on mount if tokens exist
   */
  useEffect(() => {
    // Only load if we have tokens but no user data
    if (!isLoading && !user && !isAuthenticated) {
      loadUser();
    }
  }, []);

  return {
    // State
    user,
    isAuthenticated,
    isLoading,
    error,
    
    // Actions
    login,
    register,
    logout,
    loadUser,
    clearError,
    updateUser,
    
    // Computed
    isAdmin: user?.is_admin ?? false,
    isVerified: user?.is_verified ?? false
  };
}

/**
 * Hook for protected routes (shorthand)
 * 
 * Convenience hook that automatically requires authentication.
 * Equivalent to: useAuth({ requireAuth: true })
 * 
 * @param redirectTo - Custom redirect path (default: '/auth/sign-in')
 * @returns Authentication state and actions
 * 
 * @example
 * ```typescript
 * // In a protected page component
 * const { user } = useRequireAuth();
 * 
 * return <div>Welcome, {user?.full_name}!</div>;
 * ```
 */
export function useRequireAuth(redirectTo?: string) {
  return useAuth({ requireAuth: true, redirectTo });
}

/**
 * Hook for authentication pages (shorthand)
 * 
 * Convenience hook that automatically redirects authenticated users.
 * Useful for login/register pages.
 * 
 * @param redirectTo - Where to redirect authenticated users (default: '/')
 * @returns Authentication state and actions
 * 
 * @example
 * ```typescript
 * // In sign-in page
 * const { login, isLoading, error } = useAuthPage();
 * 
 * const handleSubmit = async (data) => {
 *   await login(data); // Will auto-redirect on success
 * };
 * ```
 */
export function useAuthPage(redirectTo?: string) {
  return useAuth({ redirectIfAuthenticated: true, redirectAuthTo: redirectTo });
}
