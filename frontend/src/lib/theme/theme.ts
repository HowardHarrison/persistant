/**
 * Light/dark theme helpers persisted in localStorage.
 */

export type ThemeMode = 'light' | 'dark'

const STORAGE_KEY = 'persistant.theme'

/**
 * Reads the stored theme or falls back to the OS preference.
 */
export function getInitialTheme(): ThemeMode {
  const stored = localStorage.getItem(STORAGE_KEY)
  if (stored === 'light' || stored === 'dark') {
    return stored
  }

  return window.matchMedia('(prefers-color-scheme: dark)').matches
    ? 'dark'
    : 'light'
}

/**
 * Applies the theme to the document root and persists the choice.
 */
export function applyTheme(theme: ThemeMode): void {
  document.documentElement.setAttribute('data-theme', theme)
  localStorage.setItem(STORAGE_KEY, theme)
}

/**
 * Toggles between light and dark themes.
 */
export function toggleTheme(current: ThemeMode): ThemeMode {
  const next: ThemeMode = current === 'light' ? 'dark' : 'light'
  applyTheme(next)
  return next
}
