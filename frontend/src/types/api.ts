/**
 * API Types
 * 
 * TypeScript interfaces for API responses and errors.
 */

import type { User } from "./user";

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface UserResponse extends User {}

export interface APIError {
  detail: string;
  status_code?: number;
  errors?: Array<{
    loc: string[];
    msg: string;
    type: string;
  }>;
}

export interface MessageResponse {
  message: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}
