/**
 * Desktop sidebar navigation driven by shared nav config.
 */

import { NavLink, useLocation } from 'react-router-dom'
import { PRIMARY_NAV } from './nav-config'
import './Sidebar.css'

/**
 * Fixed left sidebar for viewports at or above 900px.
 */
export function Sidebar() {
  const { pathname } = useLocation()

  return (
    <aside className="sidebar" aria-label="Primary">
      <nav className="sidebar__nav">
        <ul className="sidebar__list">
          {PRIMARY_NAV.map((item) => {
            const Icon = item.icon
            const progressOpen =
              Boolean(item.children) && pathname.startsWith(item.to)

            return (
              <li key={item.to}>
                <NavLink
                  to={item.to}
                  end={item.end ?? false}
                  className={({ isActive }) =>
                    isActive || progressOpen
                      ? 'sidebar__link sidebar__link--active'
                      : 'sidebar__link'
                  }
                >
                  <Icon className="sidebar__icon" />
                  <span>{item.label}</span>
                </NavLink>
                {item.children ? (
                  <ul
                    className={
                      progressOpen
                        ? 'sidebar__sublist sidebar__sublist--open'
                        : 'sidebar__sublist'
                    }
                  >
                    {item.children.map((child) => (
                      <li key={child.to}>
                        <NavLink
                          to={child.to}
                          className={({ isActive }) =>
                            isActive
                              ? 'sidebar__sublink sidebar__sublink--active'
                              : 'sidebar__sublink'
                          }
                        >
                          {child.label}
                        </NavLink>
                      </li>
                    ))}
                  </ul>
                ) : null}
              </li>
            )
          })}
        </ul>
      </nav>
      <div className="sidebar__footer">
        <p className="sidebar__status" aria-live="polite">
          Keep going — small daily wins compound.
        </p>
      </div>
    </aside>
  )
}
