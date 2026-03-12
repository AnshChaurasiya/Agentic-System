/**
 * Model Store - State management for AI models
 * 
 * Manages model data with Zustand:
 * - Model list with pagination
 * - CRUD operations
 * - Loading and error states
 */

import { create } from 'zustand';
import { devtools } from 'zustand/middleware';

import {
  Model,
  ModelCreate,
  ModelFilters,
  ModelListResponse,
  ModelUpdate,
} from '@/types/model';

/**
 * Model store state
 */
interface ModelState {
  // Data
  models: Model[];
  currentModel: Model | null;
  total: number;
  skip: number;
  limit: number;
  
  // UI state
  isLoading: boolean;
  error: string | null;
  
  // Actions
  fetchModels: (filters?: ModelFilters) => Promise<void>;
  getModel: (id: number) => Promise<void>;
  createModel: (data: ModelCreate) => Promise<Model>;
  updateModel: (id: number, data: ModelUpdate) => Promise<Model>;
  deleteModel: (id: number) => Promise<void>;
  clearError: () => void;
  reset: () => void;
}

/**
 * Initial state
 */
const initialState = {
  models: [],
  currentModel: null,
  total: 0,
  skip: 0,
  limit: 100,
  isLoading: false,
  error: null,
};

/**
 * Model store with Zustand
 */
export const useModelStore = create<ModelState>()(
  devtools(
    (set, get) => ({
      ...initialState,
      
      /**
       * Fetch models with optional filters
       */
      fetchModels: async (filters?: ModelFilters) => {
        set({ isLoading: true, error: null });
        
        try {
          // Build query params
          const params = new URLSearchParams();
          if (filters?.model_type) params.append('model_type', filters.model_type);
          if (filters?.is_active !== undefined) params.append('is_active', String(filters.is_active));
          if (filters?.skip !== undefined) params.append('skip', String(filters.skip));
          if (filters?.limit !== undefined) params.append('limit', String(filters.limit));
          
          // Fetch from API
          const response = await fetch(`/api/v1/models?${params.toString()}`, {
            headers: {
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch models');
          }
          
          const data: ModelListResponse = await response.json();
          
          set({
            models: data.models,
            total: data.total,
            skip: data.skip,
            limit: data.limit,
            isLoading: false,
          });
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to fetch models';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Get a specific model
       */
      getModel: async (id: number) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch(`/api/v1/models/${id}`, {
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
            },
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to fetch model');
          }
          
          const model: Model = await response.json();
          
          set({
            currentModel: model,
            isLoading: false,
          });
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to fetch model';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Create a new model
       */
      createModel: async (data: ModelCreate) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch('/api/v1/models', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
            body: JSON.stringify(data),
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to create model');
          }
          
          const model: Model = await response.json();
          
          // Add to list
          set((state) => ({
            models: [model, ...state.models],
            total: state.total + 1,
            isLoading: false,
          }));
          
          return model;
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to create model';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Update a model
       */
      updateModel: async (id: number, data: ModelUpdate) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch(`/api/v1/models/${id}`, {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
            body: JSON.stringify(data),
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to update model');
          }
          
          const model: Model = await response.json();
          
          // Update in list
          set((state) => ({
            models: state.models.map((m) => m.id === id ? model : m),
            currentModel: state.currentModel?.id === id ? model : state.currentModel,
            isLoading: false,
          }));
          
          return model;
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to update model';
          set({ error: message, isLoading: false });
          throw error;
        }
      },
      
      /**
       * Delete a model
       */
      deleteModel: async (id: number) => {
        set({ isLoading: true, error: null });
        
        try {
          const response = await fetch(`/api/v1/models/${id}`, {
            method: 'DELETE',
            headers: {
              'Authorization': `Bearer ${typeof window !== "undefined" ? window.localStorage.getItem('access_token') : ""}`,
            },
          });
          
          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to delete model');
          }
          
          // Remove from list
          set((state) => ({
            models: state.models.filter((m) => m.id !== id),
            total: state.total - 1,
            currentModel: state.currentModel?.id === id ? null : state.currentModel,
            isLoading: false,
          }));
        } catch (error) {
          const message = error instanceof Error ? error.message : 'Failed to delete model';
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
    { name: 'ModelStore' }
  )
);
