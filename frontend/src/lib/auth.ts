/**
 * Authentication Utilities
 * 
 * Token management and authentication helpers.
 */

import { storage } from "./utils";

// ==================== Token Management ====================

export const tokenManager = {
  /**
   * Get access token from storage.
   */
  getAccessToken: (): string | null => {
    if (typeof window === "undefined") return null;
    return window.localStorage.getItem("access_token");
  },

  /**
   * Get refresh token from storage.
   */
  getRefreshToken: (): string | null => {
    if (typeof window === "undefined") return null;
    return window.localStorage.getItem("refresh_token");
  },

  /**
   * Store tokens in storage.
   */
  setTokens: (accessToken: string, refreshToken: string): void => {
    if (typeof window === "undefined") return;
    window.localStorage.setItem("access_token", accessToken);
    window.localStorage.setItem("refresh_token", refreshToken);
  },

  /**
   * Clear tokens from storage.
   */
  clearTokens: (): void => {
    if (typeof window === "undefined") return;
    window.localStorage.removeItem("access_token");
    window.localStorage.removeItem("refresh_token");
  },

  /**
   * Check if user is authenticated (has valid token).
   */
  isAuthenticated: (): boolean => {
    const token = tokenManager.getAccessToken();
    if (!token) return false;

    // Check if token is expired
    return !isTokenExpired(token);
  },
};

// ==================== JWT Utilities ====================

/**
 * Decode JWT token (without verification).
 * 
 * WARNING: This does NOT verify the token's signature.
 * Use only for extracting non-sensitive data.
 * 
 * @param token - JWT token
 * @returns Decoded payload or null
 */
export function decodeToken(token: string): any {
  try {
    const base64Url = token.split(".")[1];
    const base64 = base64Url.replace(/-/g, "+").replace(/_/g, "/");
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split("")
        .map((c) => "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2))
        .join("")
    );
    return JSON.parse(jsonPayload);
  } catch (error) {
    console.error("Error decoding token:", error);
    return null;
  }
}

/**
 * Check if JWT token is expired.
 * 
 * @param token - JWT token
 * @returns True if expired
 */
export function isTokenExpired(token: string): boolean {
  const decoded = decodeToken(token);
  if (!decoded || !decoded.exp) return true;

  // exp is in seconds, Date.now() is in milliseconds
  return Date.now() >= decoded.exp * 1000;
}

/**
 * Get token expiration date.
 * 
 * @param token - JWT token
 * @returns Expiration date or null
 */
export function getTokenExpiration(token: string): Date | null {
  const decoded = decodeToken(token);
  if (!decoded || !decoded.exp) return null;

  return new Date(decoded.exp * 1000);
}

// ==================== Exports ====================

export default tokenManager;
