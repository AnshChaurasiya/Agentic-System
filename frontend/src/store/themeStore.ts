/**
 * Theme State Management Store
 * 
 * Zustand store for managing application theme (light/dark mode).
 * Supports system theme detection and manual override.
 * 
 * Features:
 * - Light/Dark/System theme modes
 * - Persistent theme preference
 * - Automatic system theme detection
 * - Smooth theme transitions
 * 
 * @module store/themeStore
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

/**
 * Available theme modes
 */
export type Theme = 'light' | 'dark' | 'system';

/**
 * Theme state interface
 */
interface ThemeState {
  // State
  theme: Theme;
  
  // Actions
  setTheme: (theme: Theme) => void;
  toggleTheme: () => void;
  getEffectiveTheme: () => 'light' | 'dark';
}

/**
 * Get system color scheme preference
 * 
 * @returns 'light' or 'dark' based on system preference
 */
const getSystemTheme = (): 'light' | 'dark' => {
  if (typeof window === 'undefined') return 'light';
  
  return window.matchMedia('(prefers-color-scheme: dark)').matches
    ? 'dark'
    : 'light';
};

/**
 * Apply theme to document
 * 
 * Adds/removes 'dark' class on document element for CSS styling.
 * 
 * @param theme - Theme to apply ('light' or 'dark')
 */
const applyTheme = (theme: 'light' | 'dark') => {
  if (typeof document === 'undefined') return;
  
  const root = document.documentElement;
  
  if (theme === 'dark') {
    root.classList.add('dark');
  } else {
    root.classList.remove('dark');
  }
};

/**
 * Theme store with persistence
 * 
 * Automatically persists theme preference to localStorage and
 * applies theme on initialization.
 * 
 * @example
 * ```typescript
 * // In a component
 * const { theme, setTheme, toggleTheme } = useThemeStore();
 * 
 * // Set specific theme
 * setTheme('dark');
 * 
 * // Toggle between light and dark
 * toggleTheme();
 * 
 * // Use system preference
 * setTheme('system');
 * ```
 */
export const useThemeStore = create<ThemeState>()(
  persist(
    (set, get) => ({
      // Initial state
      theme: 'system',

      /**
       * Set theme mode
       * 
       * @param theme - Theme mode to set ('light', 'dark', or 'system')
       * 
       * @example
       * ```typescript
       * setTheme('dark');  // Force dark mode
       * setTheme('light'); // Force light mode
       * setTheme('system'); // Use system preference
       * ```
       */
      setTheme: (theme: Theme) => {
        set({ theme });
        
        // Apply effective theme to document
        const effectiveTheme = theme === 'system' ? getSystemTheme() : theme;
        applyTheme(effectiveTheme);
      },

      /**
       * Toggle between light and dark themes
       * 
       * If current theme is 'system', switches to opposite of system theme.
       * Otherwise, toggles between 'light' and 'dark'.
       * 
       * @example
       * ```typescript
       * toggleTheme(); // Switches light ↔ dark
       * ```
       */
      toggleTheme: () => {
        const { theme } = get();
        const currentEffective = theme === 'system' ? getSystemTheme() : theme;
        const newTheme = currentEffective === 'light' ? 'dark' : 'light';
        
        set({ theme: newTheme });
        applyTheme(newTheme);
      },

      /**
       * Get the effective theme being displayed
       * 
       * @returns 'light' or 'dark' - the actual theme being applied
       * 
       * @example
       * ```typescript
       * const effectiveTheme = getEffectiveTheme();
       * console.log(effectiveTheme); // 'light' or 'dark'
       * ```
       */
      getEffectiveTheme: () => {
        const { theme } = get();
        return theme === 'system' ? getSystemTheme() : theme;
      }
    }),
    {
      name: 'theme-storage', // localStorage key
      onRehydrateStorage: () => (state) => {
        // Apply theme after rehydration
        if (state) {
          const effectiveTheme = state.theme === 'system' ? getSystemTheme() : state.theme;
          applyTheme(effectiveTheme);
        }
      }
    }
  )
);

/**
 * Initialize theme system
 * 
 * Sets up system theme change listener and applies initial theme.
 * Call this function in your root layout or app component.
 * 
 * @example
 * ```typescript
 * // In app/layout.tsx
 * useEffect(() => {
 *   initializeTheme();
 * }, []);
 * ```
 */
export const initializeTheme = () => {
  if (typeof window === 'undefined') return;

  // Apply initial theme
  const store = useThemeStore.getState();
  const effectiveTheme = store.getEffectiveTheme();
  applyTheme(effectiveTheme);

  // Listen for system theme changes
  const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
  
  const handleChange = () => {
    const { theme } = useThemeStore.getState();
    if (theme === 'system') {
      const systemTheme = getSystemTheme();
      applyTheme(systemTheme);
    }
  };

  // Modern browsers
  if (mediaQuery.addEventListener) {
    mediaQuery.addEventListener('change', handleChange);
  } else {
    // Legacy browsers
    mediaQuery.addListener(handleChange);
  }

  return () => {
    if (mediaQuery.removeEventListener) {
      mediaQuery.removeEventListener('change', handleChange);
    } else {
      mediaQuery.removeListener(handleChange);
    }
  };
};
