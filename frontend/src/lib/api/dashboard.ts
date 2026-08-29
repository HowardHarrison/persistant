/**
 * Dashboard API client.
 */

import { apiRequest } from './client'

export type ContinueItem = {
  title: string
  href: string
}

export type PlanItem = {
  id: string
  title: string
  done: boolean
}

export type HabitItem = {
  id: string
  name: string
  completed: boolean
}

export type NoteItem = {
  id: string
  title: string
  href: string
}

export type DashboardData = {
  display_name: string
  streak_days: number
  xp: number
  continue: ContinueItem | null
  today_plan: PlanItem[]
  habits: HabitItem[]
  recent_notes: NoteItem[]
}

/**
 * Loads the authenticated user's dashboard overview.
 */
export async function getDashboard(): Promise<DashboardData> {
  return apiRequest<DashboardData>('/dashboard', { method: 'GET' })
}
