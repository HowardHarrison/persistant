/**
 * Public sign-up page for new email/password accounts.
 */

import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useTheme } from '../app/theme/ThemeContext'
import { ROUTES } from '../app/router/routes'
import { ApiError } from '../lib/api/client'
import { signUp } from '../lib/api/auth'
import { hasSession, setSessionToken } from '../lib/auth/session'
import { toggleTheme } from '../lib/theme/theme'
import './SignInPage.css'

/**
 * Public sign-up page. Calls ``POST /auth/signup`` and stores the bearer token.
 */
export function SignUpPage() {
  const navigate = useNavigate()
  const { theme, setTheme } = useTheme()
  const [displayName, setDisplayName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  if (hasSession()) {
    return <Navigate to={ROUTES.dashboard} replace />
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const trimmedName = displayName.trim()
    const trimmedEmail = email.trim()
    if (!trimmedName || !trimmedEmail || !password) {
      setError('Display name, email, and password are required.')
      return
    }
    if (password.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }

    setSubmitting(true)
    setError(null)
    try {
      const result = await signUp({
        email: trimmedEmail,
        password,
        display_name: trimmedName,
      })
      setSessionToken(result.access_token)
      navigate(ROUTES.dashboard, { replace: true })
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message)
      } else {
        setError('Unable to create account. Please try again.')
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
          Create an account to save your study plan and progress.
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
            maxLength={80}
          />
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
            autoComplete="new-password"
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
            {submitting ? 'Creating account…' : 'Create account'}
          </button>
        </form>
        <p className="sign-in__footer">
          Already have an account?{' '}
          <Link className="sign-in__link" to={ROUTES.signIn}>
            Sign in
          </Link>
        </p>
      </div>
    </main>
  )
}
