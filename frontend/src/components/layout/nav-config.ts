/**
 * Shared primary navigation config for sidebar and mobile bottom nav.
 */

import type { ComponentType, SVGProps } from 'react'
import { ROUTES } from '../../app/router/routes'
import {
  IconChat,
  IconDashboard,
  IconNotes,
  IconProgress,
  IconSettings,
} from './NavIcons'

export type NavIcon = ComponentType<SVGProps<SVGSVGElement>>

export type NavChild = {
  to: string
  label: string
}

export type NavItem = {
  to: string
  label: string
  /** Shorter label for compact mobile bottom nav. */
  shortLabel?: string
  end?: boolean
  icon: NavIcon
  children?: readonly NavChild[]
}

/** Primary destinations shown in the app shell chrome. */
export const PRIMARY_NAV: readonly NavItem[] = [
  {
    to: ROUTES.dashboard,
    label: 'Dashboard',
    shortLabel: 'Home',
    end: true,
    icon: IconDashboard,
  },
  {
    to: ROUTES.progress.root,
    label: 'Progress',
    icon: IconProgress,
    children: [
      { to: ROUTES.progress.calendar, label: 'Calendar' },
      { to: ROUTES.progress.habits, label: 'Habits Track' },
      { to: ROUTES.progress.notes, label: 'Journal' },
    ],
  },
  {
    to: ROUTES.studyNotes,
    label: 'Study Notes',
    shortLabel: 'Study',
    icon: IconNotes,
  },
  {
    to: ROUTES.chat,
    label: 'Chat',
    icon: IconChat,
  },
  {
    to: ROUTES.settings,
    label: 'Settings',
    icon: IconSettings,
  },
] as const

/** Mock motivation stats until profile/progress APIs exist. */
export const MOCK_MOTIVATION = {
  streakDays: 7,
  xp: 1240,
} as const
