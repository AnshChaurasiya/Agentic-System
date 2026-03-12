/**
 * Authentication State Management Store
 * 
 * Zustand store for managing authentication state across the application.
 * Handles user login, registration, logout, token management, and user profile.
 * 
 * Features:
 * - Persistent authentication state
 * - Automatic token management
 * - User profile management
 * - Loading and error states
 * - Token refresh on initialization
 * 
 * @module store/authStore
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { authAPI } from '@/lib/api';
import { tokenManager } from '@/lib/auth';
import type { User, LoginData, RegisterData } from '@/types/user';

/**
 * Authentication state interface
 */
interface AuthState {
  // State
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  login: (data: LoginData) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
  loadUser: () => Promise<void>;
  clearError: () => void;
  updateUser: (user: Partial<User>) => void;
}

/**
 * Authentication store with persistence
 * 
 * Automatically persists authentication state to localStorage and
 * loads user data on initialization if tokens are present.
 * 
 * @example
 * ```typescript
 * // In a component
 * const { user, login, logout } = useAuthStore();
 * 
 * // Login
 * await login({ email: 'user@example.com', password: 'password' });
 * 
 * // Check auth status
 * if (user) {
 *   console.log('Logged in as:', user.username);
 * }
 * ```
 */
export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      // Initial state
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      /**
       * Login user with email and password
       * 
       * @param data - Login credentials (email, password)
       * @throws Will set error state if login fails
       * 
       * @example
       * ```typescript
       * await login({
       *   email: 'user@example.com',
       *   password: 'SecurePass123!'
       * });
       * ```
       */
      login: async (data: LoginData) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await authAPI.login(data);
          
          // Store tokens
          tokenManager.setTokens(response.access_token, response.refresh_token);
          
          // Load user profile
          await get().loadUser();
        } catch (error: any) {
          const errorMessage = error.response?.data?.detail || 'Login failed';
          set({ error: errorMessage, isAuthenticated: false, user: null });
          throw error;
        } finally {
          set({ isLoading: false });
        }
      },

      /**
       * Register new user account
       * 
       * @param data - Registration data (email, username, password, full_name)
       * @throws Will set error state if registration fails
       * 
       * @example
       * ```typescript
       * await register({
       *   email: 'newuser@example.com',
       *   username: 'newuser',
       *   password: 'SecurePass123!',
       *   full_name: 'New User'
       * });
       * ```
       */
      register: async (data: RegisterData) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await authAPI.register(data);
          
          // Store tokens
          tokenManager.setTokens(response.access_token, response.refresh_token);
          
          // Load user profile
          await get().loadUser();
        } catch (error: any) {
          const errorMessage = error.response?.data?.detail || 'Registration failed';
          set({ error: errorMessage, isAuthenticated: false, user: null });
          throw error;
        } finally {
          set({ isLoading: false });
        }
      },

      /**
       * Logout user and clear all authentication data
       * 
       * Clears tokens from storage, resets state, and calls logout endpoint.
       * 
       * @example
       * ```typescript
       * await logout();
       * // User is now logged out
       * ```
       */
      logout: async () => {
        set({ isLoading: true, error: null });
        
        try {
          // Call logout endpoint (informational only, tokens are client-side)
          await authAPI.logout();
        } catch (error) {
          // Ignore logout errors
          console.warn('Logout endpoint failed:', error);
        } finally {
          // Always clear local state
          tokenManager.clearTokens();
          set({
            user: null,
            isAuthenticated: false,
            isLoading: false,
            error: null
          });
        }
      },

      /**
       * Load current user profile from API
       * 
       * Fetches user data if tokens are present. Automatically called
       * after login/register and on store initialization.
       * 
       * @throws Will clear auth state if token is invalid
       * 
       * @example
       * ```typescript
       * await loadUser();
       * // User profile is now in store
       * ```
       */
      loadUser: async () => {
        // Check if we have tokens
        if (!tokenManager.isAuthenticated()) {
          set({ user: null, isAuthenticated: false, isLoading: false });
          return;
        }

        set({ isLoading: true, error: null });
        
        try {
          const user = await authAPI.getCurrentUser();
          set({
            user,
            isAuthenticated: true,
            isLoading: false,
            error: null
          });
        } catch (error: any) {
          // Token is invalid, clear everything
          tokenManager.clearTokens();
          set({
            user: null,
            isAuthenticated: false,
            isLoading: false,
            error: 'Session expired. Please login again.'
          });
        }
      },

      /**
       * Clear error state
       * 
       * @example
       * ```typescript
       * clearError();
       * // error is now null
       * ```
       */
      clearError: () => {
        set({ error: null });
      },

      /**
       * Update user profile locally
       * 
       * Optimistically updates user data in store without API call.
       * Useful after profile update API calls.
       * 
       * @param user - Partial user data to update
       * 
       * @example
       * ```typescript
       * updateUser({ full_name: 'Updated Name' });
       * // User full_name is updated in store
       * ```
       */
      updateUser: (userData: Partial<User>) => {
        set((state) => ({
          user: state.user ? { ...state.user, ...userData } : null
        }));
      }
    }),
    {
      name: 'auth-storage', // localStorage key
      partialize: (state) => ({
        // Only persist user data, not loading/error states
        user: state.user,
        isAuthenticated: state.isAuthenticated
      })
    }
  )
);

/**
 * Initialize authentication on app load
 * 
 * Call this function in your root layout or app component to
 * automatically load user data if tokens are present.
 * 
 * @example
 * ```typescript
 * // In app/layout.tsx
 * useEffect(() => {
 *   initializeAuth();
 * }, []);
 * ```
 */
export const initializeAuth = async () => {
  const store = useAuthStore.getState();
  if (tokenManager.isAuthenticated() && !store.user) {
    await store.loadUser();
  }
};
