/**
 * Top-level route table for Persistant.
 */

import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from '../../components/layout/AppShell'
import { ChatPage } from '../../pages/ChatPage'
import { DashboardPage } from '../../pages/DashboardPage'
import { SettingsPage } from '../../pages/SettingsPage'
import { SignInPage } from '../../pages/SignInPage'
import { SignUpPage } from '../../pages/SignUpPage'
import { StudyNotesPage } from '../../pages/StudyNotesPage'
import { CalendarPage } from '../../pages/progress/CalendarPage'
import { HabitsTrackPage } from '../../pages/progress/HabitsTrackPage'
import { NotesProgressPage } from '../../pages/progress/NotesProgressPage'
import { ProgressIndexPage } from '../../pages/progress/ProgressIndexPage'
import { RequireSession } from './RequireSession'
import { ROUTES } from './routes'

/**
 * Declares public and protected application routes.
 */
export function AppRouter() {
  return (
    <Routes>
      <Route path={ROUTES.signIn} element={<SignInPage />} />
      <Route path={ROUTES.signUp} element={<SignUpPage />} />
      <Route
        element={
          <RequireSession>
            <AppShell />
          </RequireSession>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="progress" element={<ProgressIndexPage />} />
        <Route path="progress/calendar" element={<CalendarPage />} />
        <Route path="progress/habits" element={<HabitsTrackPage />} />
        <Route path="progress/notes" element={<NotesProgressPage />} />
        <Route path="study-notes" element={<StudyNotesPage />} />
        <Route path="chat" element={<ChatPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>
      <Route path="*" element={<Navigate to={ROUTES.dashboard} replace />} />
    </Routes>
  )
}
