/**
 * Requires a local demo session before rendering workspace routes.
 */

import { Navigate, useLocation } from 'react-router-dom'
import type { ReactNode } from 'react'
import { ROUTES } from './routes'
import { hasSession } from '../../lib/auth/session'

type RequireSessionProps = {
  children: ReactNode
}

/**
 * Redirects unsigned users to the sign-in gate with a return URL.
 */
export function RequireSession({ children }: RequireSessionProps) {
  const location = useLocation()

  if (!hasSession()) {
    const returnUrl = `${location.pathname}${location.search}`
    return (
      <Navigate
        to={`${ROUTES.signIn}?returnUrl=${encodeURIComponent(returnUrl)}`}
        replace
      />
    )
  }

  return children
}
