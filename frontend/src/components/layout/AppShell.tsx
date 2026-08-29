/**
 * Application shell: top bar, sidebar, and main content region.
 */

import { Outlet, useNavigate } from 'react-router-dom'
import { ROUTES } from '../../app/router/routes'
import { MobileBottomNav } from './MobileBottomNav'
import { Sidebar } from './Sidebar'
import { TopBar } from './TopBar'
import './AppShell.css'

/**
 * Layout wrapper for authenticated workspace routes.
 */
export function AppShell() {
  const navigate = useNavigate()

  return (
    <div className="app-shell">
      <TopBar onSignOut={() => navigate(ROUTES.signIn, { replace: true })} />
      <div className="app-shell__body">
        <Sidebar />
        <main className="app-shell__main" id="main-content">
          <div className="app-shell__main-inner">
            <Outlet />
          </div>
        </main>
      </div>
      <MobileBottomNav />
    </div>
  )
}
