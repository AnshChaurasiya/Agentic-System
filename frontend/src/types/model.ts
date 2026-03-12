/**
 * Model Type Definitions
 * 
 * TypeScript types for AI model management.
 * Mirrors backend Pydantic schemas.
 */

/**
 * Model Types - Supported AI model providers
 */
export type ModelType = 
  | 'local'          // Local GGUF model
  | 'openai'         // OpenAI models (GPT-3.5, GPT-4, etc.)
  | 'anthropic'      // Anthropic models (Claude)
  | 'claude'         // Alias for Anthropic
  | 'huggingface'    // HuggingFace Inference API
  | 'openrouter'     // OpenRouter API
  | 'custom';        // Custom provider

/**
 * Base model properties
 */
export interface ModelBase {
  name: string;
  model_type: ModelType;
  model_path: string;
  model_size?: number | null;
  quantization?: string | null;
  context_window?: number | null;
  parameters?: Record<string, any> | null;
}

/**
 * Model creation payload
 */
export interface ModelCreate extends ModelBase {}

/**
 * Model update payload (all fields optional)
 */
export interface ModelUpdate {
  name?: string;
  model_path?: string;
  model_size?: number | null;
  quantization?: string | null;
  context_window?: number | null;
  parameters?: Record<string, any> | null;
  is_active?: boolean;
}

/**
 * Model response (from API)
 */
export interface Model extends ModelBase {
  id: number;
  user_id: number;
  created_at: string;
  is_active: boolean;
}

/**
 * Model list response with pagination
 */
export interface ModelListResponse {
  models: Model[];
  total: number;
  skip: number;
  limit: number;
}

/**
 * Model filter options
 */
export interface ModelFilters {
  model_type?: ModelType;
  is_active?: boolean;
  skip?: number;
  limit?: number;
}

/**
 * Model size utilities
 */
export const formatModelSize = (bytes: number | null | undefined): string => {
  if (!bytes) return 'Unknown';
  
  const units = ['B', 'KB', 'MB', 'GB', 'TB'];
  let size = bytes;
  let unitIndex = 0;
  
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024;
    unitIndex++;
  }
  
  return `${size.toFixed(2)} ${units[unitIndex]}`;
};

/**
 * Model type labels (for UI)
 */
export const MODEL_TYPE_LABELS: Record<ModelType, string> = {
  local: 'Local Model',
  openai: 'OpenAI',
  anthropic: 'Anthropic',
  claude: 'Claude',
  huggingface: 'HuggingFace',
  openrouter: 'OpenRouter',
  custom: 'Custom',
};

/**
 * Common quantization levels
 */
export const QUANTIZATION_LEVELS = [
  'Q2_K',
  'Q3_K_S',
  'Q3_K_M',
  'Q3_K_L',
  'Q4_K_S',
  'Q4_K_M',
  'Q5_K_S',
  'Q5_K_M',
  'Q6_K',
  'Q8_0',
  'F16',
  'F32',
] as const;

export type QuantizationLevel = typeof QUANTIZATION_LEVELS[number];
