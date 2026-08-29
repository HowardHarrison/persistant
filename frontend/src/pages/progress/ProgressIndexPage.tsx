import { Navigate } from 'react-router-dom'
import { ROUTES } from '../../app/router/routes'

/**
 * Progress parent route redirects to Calendar by default.
 */
export function ProgressIndexPage() {
  return <Navigate to={ROUTES.progress.calendar} replace />
}
