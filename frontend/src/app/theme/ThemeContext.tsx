/**
 * Theme context for light/dark mode across the shell.
 */

import { createContext, useContext } from 'react'
import type { ThemeMode } from '../../lib/theme/theme'

type ThemeContextValue = {
  theme: ThemeMode
  setTheme: (theme: ThemeMode) => void
}

export const ThemeContext = createContext<ThemeContextValue | null>(null)

/**
 * Accesses the current theme and setter from React context.
 *
 * @throws When used outside {@link AppProviders}
 */
export function useTheme(): ThemeContextValue {
  const value = useContext(ThemeContext)
  if (!value) {
    throw new Error('useTheme must be used within AppProviders')
  }
  return value
}
