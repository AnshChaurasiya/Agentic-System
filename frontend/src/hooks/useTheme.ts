/**
 * Theme Hook
 * 
 * Custom React hook for accessing theme state and actions.
 * Provides convenient access to theme store with computed values.
 * 
 * @module hooks/useTheme
 */

'use client';

import { useThemeStore } from '@/store/themeStore';
import type { Theme } from '@/store/themeStore';

/**
 * Theme hook
 * 
 * Provides access to theme state and actions. Includes computed
 * values for the effective theme being displayed.
 * 
 * @returns Theme state and actions
 * 
 * @example
 * ```typescript
 * // Basic usage
 * const { theme, setTheme, toggleTheme } = useTheme();
 * 
 * // Get effective theme
 * const { effectiveTheme } = useTheme();
 * console.log(effectiveTheme); // 'light' or 'dark' (never 'system')
 * 
 * // Theme toggle button
 * <button onClick={toggleTheme}>
 *   {effectiveTheme === 'dark' ? '🌙' : '☀️'}
 * </button>
 * 
 * // Theme selector
 * <select value={theme} onChange={(e) => setTheme(e.target.value)}>
 *   <option value="light">Light</option>
 *   <option value="dark">Dark</option>
 *   <option value="system">System</option>
 * </select>
 * ```
 */
export function useTheme() {
  const themeStore = useThemeStore();
  
  const {
    theme,
    setTheme,
    toggleTheme,
    getEffectiveTheme
  } = themeStore;

  // Compute effective theme
  const effectiveTheme = getEffectiveTheme();

  return {
    // State
    theme,
    effectiveTheme,
    
    // Computed
    isLight: effectiveTheme === 'light',
    isDark: effectiveTheme === 'dark',
    isSystemTheme: theme === 'system',
    
    // Actions
    setTheme,
    toggleTheme,
    
    // Convenience setters
    setLightTheme: () => setTheme('light'),
    setDarkTheme: () => setTheme('dark'),
    setSystemTheme: () => setTheme('system')
  };
}
