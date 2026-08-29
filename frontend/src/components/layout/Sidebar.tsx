/**
 * Desktop sidebar navigation with Progress submenu.
 */

import { NavLink } from 'react-router-dom'
import { ROUTES } from '../../app/router/routes'
import './Sidebar.css'

const primaryLinks = [
  { to: ROUTES.dashboard, label: 'Dashboard', end: true },
  { to: ROUTES.progress.root, label: 'Progress' },
  { to: ROUTES.studyNotes, label: 'Study Notes' },
  { to: ROUTES.chat, label: 'Chat Interface' },
  { to: ROUTES.settings, label: 'Settings' },
] as const

const progressLinks = [
  { to: ROUTES.progress.calendar, label: 'Calendar' },
  { to: ROUTES.progress.habits, label: 'Habits Track' },
  { to: ROUTES.progress.notes, label: 'Notes' },
] as const

/**
 * Fixed left sidebar for viewports at or above 900px.
 */
export function Sidebar() {
  return (
    <aside className="sidebar" aria-label="Primary">
      <nav className="sidebar__nav">
        <ul className="sidebar__list">
          {primaryLinks.map((link) => (
            <li key={link.to}>
              <NavLink
                to={link.to}
                end={'end' in link ? link.end : false}
                className={({ isActive }) =>
                  isActive ? 'sidebar__link sidebar__link--active' : 'sidebar__link'
                }
              >
                {link.label}
              </NavLink>
              {link.to === ROUTES.progress.root ? (
                <ul className="sidebar__sublist">
                  {progressLinks.map((child) => (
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
          ))}
        </ul>
      </nav>
      <p className="sidebar__status" aria-live="polite">
        AI: core mode until backend connects
      </p>
    </aside>
  )
}
