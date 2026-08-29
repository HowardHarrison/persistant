/**
 * Sign-in gate for unsigned users (demo session placeholder).
 */

import { useState, type FormEvent } from 'react'
import { Navigate, useNavigate, useSearchParams } from 'react-router-dom'
import { useTheme } from '../../app/theme/ThemeContext'
import { ROUTES } from '../../app/router/routes'
import {
  hasSession,
  setSessionToken,
} from '../../lib/auth/session'
import { toggleTheme } from '../../lib/theme/theme'
import './SignInPage.css'

/**
 * Local sign-in page. Stores a client-side demo token until the backend
 * session endpoint is available.
 */
export function SignInPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const { theme, setTheme } = useTheme()
  const [displayName, setDisplayName] = useState('')
  const [error, setError] = useState<string | null>(null)

  if (hasSession()) {
    const returnUrl = searchParams.get('returnUrl') || ROUTES.dashboard
    return <Navigate to={returnUrl} replace />
  }

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const trimmed = displayName.trim()
    if (!trimmed) {
      setError('Display name is required.')
      return
    }

    // Temporary local token until POST /auth/session is wired.
    setSessionToken(`demo.${encodeURIComponent(trimmed)}`)
    const returnUrl = searchParams.get('returnUrl') || ROUTES.dashboard
    navigate(returnUrl, { replace: true })
  }

  return (
    <main className="sign-in">
      <div className="sign-in__panel">
        <div className="sign-in__header">
          <h1>Persistant</h1>
          <button
            type="button"
            className="sign-in__theme"
            onClick={() => setTheme(toggleTheme(theme))}
            aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
          >
            {theme === 'light' ? 'Dark' : 'Light'}
          </button>
        </div>
        <p className="sign-in__promise">
          Turn study notes and intentions into a clear daily plan.
        </p>
        <form className="sign-in__form" onSubmit={handleSubmit} noValidate>
          <label className="sign-in__label" htmlFor="display-name">
            Display name
          </label>
          <input
            id="display-name"
            name="displayName"
            className="sign-in__input"
            value={displayName}
            onChange={(event) => {
              setDisplayName(event.target.value)
              if (error) setError(null)
            }}
            autoComplete="nickname"
            required
          />
          {error ? (
            <p className="sign-in__error" role="alert">
              {error}
            </p>
          ) : null}
          <button type="submit" className="sign-in__submit">
            Sign in
          </button>
        </form>
      </div>
    </main>
  )
}
