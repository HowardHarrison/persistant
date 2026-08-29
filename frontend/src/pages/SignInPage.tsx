/**
 * Sign-in gate for unsigned users (email / password).
 */

import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom'
import { useTheme } from '../app/theme/ThemeContext'
import { ROUTES } from '../app/router/routes'
import { ApiError } from '../lib/api/client'
import { logIn } from '../lib/api/auth'
import { hasSession, setSessionToken } from '../lib/auth/session'
import { toggleTheme } from '../lib/theme/theme'
import './SignInPage.css'

/**
 * Public sign-in page. Calls ``POST /auth/login`` and stores the bearer token.
 */
export function SignInPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const { theme, setTheme } = useTheme()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  if (hasSession()) {
    const returnUrl = searchParams.get('returnUrl') || ROUTES.dashboard
    return <Navigate to={returnUrl} replace />
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const trimmedEmail = email.trim()
    if (!trimmedEmail || !password) {
      setError('Email and password are required.')
      return
    }

    setSubmitting(true)
    setError(null)
    try {
      const result = await logIn({ email: trimmedEmail, password })
      setSessionToken(result.access_token)
      const returnUrl = searchParams.get('returnUrl') || ROUTES.dashboard
      navigate(returnUrl, { replace: true })
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message)
      } else {
        setError('Unable to sign in. Please try again.')
      }
    } finally {
      setSubmitting(false)
    }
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
          <label className="sign-in__label" htmlFor="email">
            Email
          </label>
          <input
            id="email"
            name="email"
            type="email"
            className="sign-in__input"
            value={email}
            onChange={(event) => {
              setEmail(event.target.value)
              if (error) setError(null)
            }}
            autoComplete="email"
            required
          />
          <label className="sign-in__label" htmlFor="password">
            Password
          </label>
          <input
            id="password"
            name="password"
            type="password"
            className="sign-in__input"
            value={password}
            onChange={(event) => {
              setPassword(event.target.value)
              if (error) setError(null)
            }}
            autoComplete="current-password"
            required
            minLength={8}
          />
          {error ? (
            <p className="sign-in__error" role="alert">
              {error}
            </p>
          ) : null}
          <button
            type="submit"
            className="sign-in__submit"
            disabled={submitting}
          >
            {submitting ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
        <p className="sign-in__footer">
          New here?{' '}
          <Link className="sign-in__link" to={ROUTES.signUp}>
            Create an account
          </Link>
        </p>
      </div>
    </main>
  )
}
