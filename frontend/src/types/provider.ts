/**
 * Provider Token Type Definitions
 * 
 * TypeScript types for cloud provider API token management.
 * Mirrors backend Pydantic schemas.
 */

/**
 * Provider Types - Supported cloud AI providers
 */
export type ProviderType = 
  | 'openai'         // OpenAI API
  | 'anthropic'      // Anthropic Claude API
  | 'claude'         // Alias for Anthropic
  | 'huggingface'    // HuggingFace Inference API
  | 'openrouter'     // OpenRouter API
  | 'cohere'         // Cohere API
  | 'replicate'      // Replicate API
  | 'custom';        // Custom provider

/**
 * Base provider token properties
 */
export interface ProviderTokenBase {
  provider_name: ProviderType;
  token_metadata?: Record<string, any> | null;
}

/**
 * Provider token creation payload
 * 
 * Note: api_token is sent to backend but NEVER returned
 */
export interface ProviderTokenCreate extends ProviderTokenBase {
  api_token: string;  // Plain text token (encrypted by backend)
}

/**
 * Provider token update payload (all fields optional)
 */
export interface ProviderTokenUpdate {
  api_token?: string;  // New API token (will be re-encrypted)
  token_metadata?: Record<string, any> | null;
  is_active?: boolean;
}

/**
 * Provider token response (from API)
 * 
 * Security: Encrypted token is NEVER returned
 */
export interface ProviderToken extends ProviderTokenBase {
  id: number;
  user_id: number;
  created_at: string;
  updated_at: string;
  is_active: boolean;
  // Note: encrypted_token is NOT included for security
}

/**
 * Provider token list response with pagination
 */
export interface ProviderTokenListResponse {
  tokens: ProviderToken[];
  total: number;
  skip: number;
  limit: number;
}

/**
 * Provider token filter options
 */
export interface ProviderTokenFilters {
  is_active?: boolean;
  skip?: number;
  limit?: number;
}

/**
 * Provider type labels (for UI)
 */
export const PROVIDER_TYPE_LABELS: Record<ProviderType, string> = {
  openai: 'OpenAI',
  anthropic: 'Anthropic',
  claude: 'Claude',
  huggingface: 'HuggingFace',
  openrouter: 'OpenRouter',
  cohere: 'Cohere',
  replicate: 'Replicate',
  custom: 'Custom Provider',
};

/**
 * Provider documentation URLs
 */
export const PROVIDER_DOCS: Record<ProviderType, string> = {
  openai: 'https://platform.openai.com/api-keys',
  anthropic: 'https://console.anthropic.com/settings/keys',
  claude: 'https://console.anthropic.com/settings/keys',
  huggingface: 'https://huggingface.co/settings/tokens',
  openrouter: 'https://openrouter.ai/keys',
  cohere: 'https://dashboard.cohere.com/api-keys',
  replicate: 'https://replicate.com/account/api-tokens',
  custom: '',
};

/**
 * Provider icons (for UI)
 */
export const PROVIDER_ICONS: Record<ProviderType, string> = {
  openai: '🤖',
  anthropic: '🧠',
  claude: '🧠',
  huggingface: '🤗',
  openrouter: '🔀',
  cohere: '📊',
  replicate: '🔁',
  custom: '⚙️',
};

/**
 * Mask API token for display
 * Shows first 4 and last 4 characters
 */
export const maskApiToken = (token: string): string => {
  if (!token || token.length < 12) {
    return '••••••••';
  }
  
  const first = token.slice(0, 4);
  const last = token.slice(-4);
  const masked = '•'.repeat(Math.min(token.length - 8, 20));
  
  return `${first}${masked}${last}`;
};
