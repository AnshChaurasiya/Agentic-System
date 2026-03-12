/**
 * API Client
 * 
 * Type-safe API client with authentication, error handling, and retries.
 * Optimized for performance with request deduplication and caching hints.
 */

import { storage } from "./utils";
import type { 
  TokenResponse, 
  UserResponse,
  APIError 
} from "@/types/api";
import type { LoginData, RegisterData } from "@/types/user";

// ==================== Configuration ====================

const API_BASE_URL = 
  process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

const API_TIMEOUT = 30000; // 30 seconds

// ==================== Types ====================

interface RequestConfig extends RequestInit {
  timeout?: number;
  retry?: number;
  requiresAuth?: boolean;
}

// ==================== API Client Class ====================

class APIClient {
  private baseURL: string;
  private defaultTimeout: number;

  constructor(baseURL: string, timeout: number = API_TIMEOUT) {
    this.baseURL = baseURL;
    this.defaultTimeout = timeout;
  }

  /**
   * Main request method with timeout, retry, and error handling.
   */
  private async request<T>(
    endpoint: string,
    config: RequestConfig = {}
  ): Promise<T> {
    const {
      timeout = this.defaultTimeout,
      retry = 0,
      requiresAuth = false,
      ...fetchConfig
    } = config;

    // Construct full URL
    const url = `${this.baseURL}${endpoint}`;

    // Setup headers
    const headers = new Headers(fetchConfig.headers || {});
    if (!headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }

    // Add authentication token if required
    if (requiresAuth) {
      const token = typeof window !== "undefined" 
        ? window.localStorage.getItem("access_token")
        : null;
      if (token) {
        headers.set("Authorization", `Bearer ${token}`);
      }
    }

    // Create abort controller for timeout
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    try {
      const response = await fetch(url, {
        ...fetchConfig,
        headers,
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      // Handle non-200 responses
      if (!response.ok) {
        const error: APIError = await response.json().catch(() => ({
          detail: `HTTP ${response.status}: ${response.statusText}`,
          status_code: response.status,
        }));

        // Handle 401 Unauthorized (token expired)
        if (response.status === 401) {
          // Try to refresh token
          const refreshed = await this.refreshToken();
          if (refreshed && retry < 1) {
            // Retry request with new token
            return this.request<T>(endpoint, { ...config, retry: retry + 1 });
          }

          // Clear tokens and redirect to login
          storage.remove("access_token");
          storage.remove("refresh_token");
          if (typeof window !== "undefined") {
            window.location.href = "/auth/sign-in";
          }
        }

        throw new Error(error.detail || "An error occurred");
      }

      // Parse JSON response
      return await response.json();
    } catch (error) {
      clearTimeout(timeoutId);

      // Handle network errors
      if (error instanceof Error) {
        if (error.name === "AbortError") {
          throw new Error("Request timeout");
        }
        throw error;
      }

      throw new Error("An unknown error occurred");
    }
  }

  /**
   * Refresh access token using refresh token.
   * 
   * @returns True if token was refreshed successfully
   */
  private async refreshToken(): Promise<boolean> {
    try {
      const refreshToken = storage.get<string>("refresh_token");
      if (!refreshToken) return false;

      const response = await this.post<TokenResponse>("/api/v1/auth/refresh", {
        refresh_token: refreshToken,
      });

      // Store new tokens
      storage.set("access_token", response.access_token);
      storage.set("refresh_token", response.refresh_token);

      return true;
    } catch (error) {
      return false;
    }
  }

  // ==================== HTTP Methods ====================

  /**
   * GET request.
   */
  async get<T>(
    endpoint: string,
    config: Omit<RequestConfig, "method" | "body"> = {}
  ): Promise<T> {
    return this.request<T>(endpoint, {
      ...config,
      method: "GET",
    });
  }

  /**
   * POST request.
   */
  async post<T>(
    endpoint: string,
    data?: any,
    config: Omit<RequestConfig, "method"> = {}
  ): Promise<T> {
    return this.request<T>(endpoint, {
      ...config,
      method: "POST",
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  /**
   * PUT request.
   */
  async put<T>(
    endpoint: string,
    data?: any,
    config: Omit<RequestConfig, "method"> = {}
  ): Promise<T> {
    return this.request<T>(endpoint, {
      ...config,
      method: "PUT",
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  /**
   * PATCH request.
   */
  async patch<T>(
    endpoint: string,
    data?: any,
    config: Omit<RequestConfig, "method"> = {}
  ): Promise<T> {
    return this.request<T>(endpoint, {
      ...config,
      method: "PATCH",
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  /**
   * DELETE request.
   */
  async delete<T>(
    endpoint: string,
    config: Omit<RequestConfig, "method" | "body"> = {}
  ): Promise<T> {
    return this.request<T>(endpoint, {
      ...config,
      method: "DELETE",
    });
  }
}

// ==================== API Instance ====================

export const api = new APIClient(API_BASE_URL);

// ==================== Authentication API ====================

export const authAPI = {
  /**
   * Register new user.
   */
  register: (data: RegisterData): Promise<UserResponse> => {
    return api.post<UserResponse>("/api/v1/auth/register", data);
  },

  /**
   * Login with credentials.
   */
  login: (data: LoginData): Promise<TokenResponse> => {
    return api.post<TokenResponse>("/api/v1/auth/login", data);
  },

  /**
   * Refresh access token.
   */
  refresh: (refreshToken: string): Promise<TokenResponse> => {
    return api.post<TokenResponse>("/api/v1/auth/refresh", {
      refresh_token: refreshToken,
    });
  },

  /**
   * Logout current user.
   */
  logout: (): Promise<{ message: string }> => {
    return api.post<{ message: string }>("/api/v1/auth/logout", undefined, {
      requiresAuth: true,
    });
  },

  /**
   * Get current user profile.
   */
  getCurrentUser: (): Promise<UserResponse> => {
    return api.get<UserResponse>("/api/v1/auth/me", {
      requiresAuth: true,
    });
  },
};

// ==================== Exports ====================

export default api;
