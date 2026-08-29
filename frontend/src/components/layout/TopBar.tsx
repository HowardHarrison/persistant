/**
 * Top application bar: brand, motivation chips, theme toggle, and profile actions.
 */

import { Link } from 'react-router-dom'
import { useTheme } from '../../app/theme/ThemeContext'
import { logOut } from '../../lib/api/auth'
import { clearSessionToken } from '../../lib/auth/session'
import { toggleTheme } from '../../lib/theme/theme'
import { ROUTES } from '../../app/router/routes'
import { MOCK_MOTIVATION } from './nav-config'
import { IconStreak, IconTheme, IconXp } from './NavIcons'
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
      <Link className="top-bar__brand font-display" to={ROUTES.dashboard}>
        <span className="top-bar__mark" aria-hidden="true" />
        Persistant
      </Link>

      <div className="top-bar__motivation" aria-label="Learning progress">
        <span className="top-bar__chip top-bar__chip--streak" title="Day streak">
          <IconStreak className="top-bar__chip-icon" />
          <span className="top-bar__chip-value">{MOCK_MOTIVATION.streakDays}</span>
          <span className="top-bar__chip-label">day streak</span>
        </span>
        <span className="top-bar__chip top-bar__chip--xp" title="Experience points">
          <IconXp className="top-bar__chip-icon" />
          <span className="top-bar__chip-value">
            {MOCK_MOTIVATION.xp.toLocaleString()}
          </span>
          <span className="top-bar__chip-label">XP</span>
        </span>
      </div>

      <div className="top-bar__actions">
        <button
          type="button"
          className="top-bar__icon-button"
          onClick={handleThemeToggle}
          aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`}
        >
          <IconTheme />
        </button>
        <Link className="top-bar__button" to={ROUTES.settings}>
          Settings
        </Link>
        <button type="button" className="top-bar__button top-bar__button--ghost" onClick={handleSignOut}>
          Sign out
        </button>
      </div>
    </header>
  )
}
