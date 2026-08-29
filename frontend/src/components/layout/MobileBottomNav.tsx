/**
 * Mobile bottom navigation for primary destinations.
 */

import { NavLink } from 'react-router-dom'
import { PRIMARY_NAV } from './nav-config'
import './MobileBottomNav.css'

/**
 * Fixed bottom navigation bar for viewports below 900px.
 */
export function MobileBottomNav() {
  return (
    <nav className="mobile-bottom-nav" aria-label="Primary">
      {PRIMARY_NAV.map((item) => {
        const Icon = item.icon
        return (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end ?? false}
            className={({ isActive }) =>
              isActive
                ? 'mobile-bottom-nav__link mobile-bottom-nav__link--active'
                : 'mobile-bottom-nav__link'
            }
          >
            <Icon className="mobile-bottom-nav__icon" />
            <span>{item.shortLabel ?? item.label}</span>
          </NavLink>
        )
      })}
    </nav>
  )
}
