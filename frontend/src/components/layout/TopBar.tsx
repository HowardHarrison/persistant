/**
 * Top application bar: brand, theme toggle, and profile actions.
 */

import { Link } from 'react-router-dom'
import { useTheme } from '../../app/theme/ThemeContext'
import { logOut } from '../../lib/api/auth'
import { clearSessionToken } from '../../lib/auth/session'
import { toggleTheme } from '../../lib/theme/theme'
import { ROUTES } from '../../app/router/routes'
import './TopBar.css'

type TopBarProps = {
  onSignOut?: () => void
}

/**
 * Renders the persistent top bar for signed-in workspace routes.
 */
export function TopBar({ onSignOut }: TopBarProps) {
  const { theme, setTheme } = useTheme()

  const handleThemeToggle = () => {
    setTheme(toggleTheme(theme))
  }

  const handleSignOut = async () => {
    try {
      await logOut()
    } catch {
      // Always clear local session even if the API revoke fails.
    } finally {
      clearSessionToken()
      onSignOut?.()
    }
  }

  return (
    <header className="top-bar" role="banner">
      <Link className="top-bar__brand" to={ROUTES.dashboard}>
        Persistant
      </Link>
      <div className="top-bar__actions">
        <button
          type="button"
          className="top-bar__button"
          onClick={handleThemeToggle}
          aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
        >
          {theme === 'light' ? 'Dark' : 'Light'}
        </button>
        <Link className="top-bar__button" to={ROUTES.settings}>
          Settings
        </Link>
        <button type="button" className="top-bar__button" onClick={handleSignOut}>
          Sign out
        </button>
      </div>
    </header>
  )
}
