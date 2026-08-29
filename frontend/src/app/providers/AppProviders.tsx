/**
 * Application-wide React providers (Query + Router + theme bootstrap).
 */

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useEffect, useState, type ReactNode } from 'react'
import { BrowserRouter } from 'react-router-dom'
import {
  applyTheme,
  getInitialTheme,
  type ThemeMode,
} from '../../lib/theme/theme'
import { ThemeContext } from '../theme/ThemeContext'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 30_000,
    },
  },
})

type AppProvidersProps = {
  children: ReactNode
}

/**
 * Wraps the app with QueryClient, Router, and theme context.
 */
export function AppProviders({ children }: AppProvidersProps) {
  const [theme, setTheme] = useState<ThemeMode>(() => getInitialTheme())

  useEffect(() => {
    applyTheme(theme)
  }, [theme])

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeContext.Provider value={{ theme, setTheme }}>
        <BrowserRouter>{children}</BrowserRouter>
      </ThemeContext.Provider>
    </QueryClientProvider>
  )
}
