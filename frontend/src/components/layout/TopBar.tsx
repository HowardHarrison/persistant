/**
 * Top application bar: brand, motivation chips, theme toggle, and profile menu.
 */

import { useCallback, useEffect, useId, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useTheme } from '../../app/theme/ThemeContext'
import {
  getDisplayInitials,
  getMe,
  logOut,
  resolveAvatarUrl,
  type CurrentUserResponse,
} from '../../lib/api/auth'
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
  const navigate = useNavigate()
  const menuId = useId()
  const menuRef = useRef<HTMLDivElement>(null)
  const [menuOpen, setMenuOpen] = useState(false)
  const [user, setUser] = useState<CurrentUserResponse | null>(null)

  const loadUser = useCallback(async () => {
    try {
      const me = await getMe()
      setUser(me)
    } catch {
      // Keep previous avatar/name if refresh fails.
    }
  }, [])

  useEffect(() => {
    void loadUser()
  }, [loadUser])

  useEffect(() => {
    const onFocus = () => {
      void loadUser()
    }
    window.addEventListener('focus', onFocus)
    return () => window.removeEventListener('focus', onFocus)
  }, [loadUser])

  useEffect(() => {
    if (!menuOpen) {
      return
    }

    const onPointerDown = (event: MouseEvent) => {
      const target = event.target as Node | null
      if (menuRef.current && target && !menuRef.current.contains(target)) {
        setMenuOpen(false)
      }
    }

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setMenuOpen(false)
      }
    }

    document.addEventListener('mousedown', onPointerDown)
    document.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('mousedown', onPointerDown)
      document.removeEventListener('keydown', onKeyDown)
    }
  }, [menuOpen])

  const handleThemeToggle = () => {
    setTheme(toggleTheme(theme))
  }

  const handleSignOut = async () => {
    setMenuOpen(false)
    try {
      await logOut()
    } catch {
      // Always clear local session even if the API revoke fails.
    } finally {
      clearSessionToken()
      onSignOut?.()
    }
  }

  const handleSettings = () => {
    setMenuOpen(false)
    navigate(ROUTES.settings)
  }

  const displayName = user?.display_name?.trim() || 'Account'
  const avatarSrc = resolveAvatarUrl(user?.avatar_url ?? null)
  const initials = getDisplayInitials(displayName)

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

        <div className="top-bar__profile" ref={menuRef}>
          <button
            type="button"
            className="top-bar__avatar-button"
            aria-label="Account menu"
            aria-haspopup="menu"
            aria-expanded={menuOpen}
            aria-controls={menuId}
            onClick={() => setMenuOpen((open) => !open)}
          >
            {avatarSrc ? (
              <img
                className="top-bar__avatar-image"
                src={avatarSrc}
                alt=""
                width={36}
                height={36}
              />
            ) : (
              <span className="top-bar__avatar-initials" aria-hidden="true">
                {initials}
              </span>
            )}
          </button>

          {menuOpen ? (
            <div
              id={menuId}
              className="top-bar__menu"
              role="menu"
              aria-label="Account"
            >
              <button
                type="button"
                className="top-bar__menu-item"
                role="menuitem"
                onClick={handleSettings}
              >
                Settings
              </button>
              <button
                type="button"
                className="top-bar__menu-item top-bar__menu-item--danger"
                role="menuitem"
                onClick={() => {
                  void handleSignOut()
                }}
              >
                Sign out
              </button>
            </div>
          ) : null}
        </div>
      </div>
    </header>
  )
}
