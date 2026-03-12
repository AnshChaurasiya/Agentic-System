/**
 * Provider Token Store - State management for provider tokens
 * 
 * Manages provider token data with Zustand:
 * - Provider token list with pagination
 * - CRUD operations
 * - Loading and error states
 */

import { create } from 'zustand';
import { devtools } from 'zustand/middleware';

import {
  ProviderToken,
  ProviderTokenCreate,
  ProviderTokenFilters,
  ProviderTokenListResponse,
  ProviderTokenUpdate,
} from '@/types/provider';

/**
 * Provider token store state
 */
interface ProviderTokenState {
  // Data
  providers: ProviderToken[];
  currentProvider: ProviderToken | null;
  total: number;
  skip: number;
  limit: number;
  
  // UI state
  isLoading: boolean;
  error: string | null;
  
  // Actions
  fetchProviders: (filters?: ProviderTokenFilters) => Promise<void>;
  getProvider: (id: number) => Promise<void>;
  createProvider: (data: ProviderTokenCreate) => Promise<ProviderToken>;
  updateProvider: (id: number, data: ProviderTokenUpdate) => Promise<ProviderToken>;
  deleteProvider: (id: number) => Promise<void>;
  clearError: () => void;
  reset: () => void;
}

/**
 * Initial state
 */
const initialState = {
  providers: [],
  currentProvider: null,
  total: 0,
  skip: 0,
  limit: 100,
  isLoading: false,
  error: null,
};

/**
 * Provider token store with Zustand
 */
export const useProviderStore = create<ProviderTokenState>()(
  devtools(
    (set, get) => ({
      ...initialState,
      
      /**
       * Fetch provider tokens with optional filters
       */
      fetchProviders: async (filters?: ProviderTokenFilters) => {
        set({ isLoading: true, error: null });
        
        try {
          // Build query params
          const params = new URLSearchParams();
          if (filters?.is_active !== undefined) params.append('is_active', String(filters.is_active));
          if (filters?.skip !== undefined) params.append('skip', String(filters.skip));
          if (filters?.limit !== undefined) params.append('limit', String(filters.limit));
          
          // Fetch from API
          const response = await fetch(`/api/v1/providers?${params.toString()}`, {
            headers: {
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch provider tokens');
          }
          
          const data: ProviderTokenListResponse = await response.json();
          
          set({
            providers: data.tokens,
            total: data.total,
            skip: data.skip,
            limit: data.limit,
            isLoading: false,
          });
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to fetch provider tokens';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Get a specific provider token
       */
      getProvider: async (id: number) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch(`/api/v1/providers/${id}`, {
            headers: {
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch provider token');
          }
          
          const provider: ProviderToken = await response.json();
          
          set({
            currentProvider: provider,
            isLoading: false,
          });
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to fetch provider token';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Create a new provider token
       */
      createProvider: async (data: ProviderTokenCreate) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch('/api/v1/providers', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
            body: JSON.stringify(data),
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to create provider token');
          }
          
          const provider: ProviderToken = await response.json();
          
          // Add to list
          set((state) => ({
            providers: [provider, ...state.providers],
            total: state.total + 1,
            isLoading: false,
          }));
          
          return provider;
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to create provider token';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Update a provider token
       */
      updateProvider: async (id: number, data: ProviderTokenUpdate) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch(`/api/v1/providers/${id}`, {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
            body: JSON.stringify(data),
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to update provider token');
          }
          
          const provider: ProviderToken = await response.json();
          
          // Update in list
          set((state) => ({
            providers: state.providers.map((p) => p.id === id ? provider : p),
            currentProvider: state.currentProvider?.id === id ? provider : state.currentProvider,
            isLoading: false,
          }));
          
          return provider;
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to update provider token';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Delete a provider token
       */
      deleteProvider: async (id: number) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch(`/api/v1/providers/${id}`, {
            method: 'DELETE',
            headers: {
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to delete provider token');
          }
          
          // Remove from list
          set((state) => ({
            providers: state.providers.filter((p) => p.id !== id),
            total: state.total - 1,
            currentProvider: state.currentProvider?.id === id ? null : state.currentProvider,
            isLoading: false,
          }));
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to delete provider token';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Clear error
       */
      clearError: () => set({ error: null }),
      
      /**
       * Reset store
       */
      reset: () => set(initialState),
    }),
    { name: 'ProviderTokenStore' }
  )
);

