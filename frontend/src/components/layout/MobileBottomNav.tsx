/**
 * Mobile bottom navigation for primary destinations.
 */

import { NavLink } from 'react-router-dom'
import { ROUTES } from '../../app/router/routes'
import './MobileBottomNav.css'

const links = [
  { to: ROUTES.dashboard, label: 'Dashboard', end: true },
  { to: ROUTES.progress.root, label: 'Progress' },
  { to: ROUTES.studyNotes, label: 'Study' },
  { to: ROUTES.chat, label: 'Chat' },
  { to: ROUTES.settings, label: 'Settings' },
] as const

/**
 * Fixed bottom navigation bar for viewports below 900px.
 */
export function MobileBottomNav() {
  return (
    <nav className="mobile-bottom-nav" aria-label="Primary">
      {links.map((link) => (
        <NavLink
          key={link.to}
          to={link.to}
          end={'end' in link ? link.end : false}
          className={({ isActive }) =>
            isActive
              ? 'mobile-bottom-nav__link mobile-bottom-nav__link--active'
              : 'mobile-bottom-nav__link'
          }
        >
          {link.label}
        </NavLink>
      ))}
    </nav>
  )
}
