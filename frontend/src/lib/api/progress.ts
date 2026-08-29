/**
 * Progress API client (hub, calendar, habits, journal).
 */

import { apiRequest } from './client'

export type ProgressHub = {
  activity_count_month: number
  habit_count: number
  habits_checked_in_today: number
  journal_count: number
  year: number
  month: number
}

export type CalendarDay = {
  date: string
  activity_count: number
}

export type CalendarActivity = {
  id: string
  title: string
  notes: string | null
  starts_at: string
  ends_at: string | null
}

export type CalendarMonth = {
  year: number
  month: number
  days: CalendarDay[]
  activities: CalendarActivity[]
}

export type Habit = {
  id: string
  name: string
  checked_in_today: boolean
  created_at: string | null
}

export type JournalEntry = {
  id: string
  title: string
  body: string
  entry_date: string
  updated_at: string | null
}

/** Loads Progress hub summary counts. */
export async function getProgressHub(): Promise<ProgressHub> {
  return apiRequest<ProgressHub>('/progress', { method: 'GET' })
}

/** Loads a calendar month grid and activities. */
export async function getCalendarMonth(
  year: number,
  month: number,
): Promise<CalendarMonth> {
  return apiRequest<CalendarMonth>(
    `/progress/calendar?year=${year}&month=${month}`,
    { method: 'GET' },
  )
}

/** Creates a calendar activity. */
export async function createCalendarActivity(payload: {
  title: string
  notes?: string | null
  starts_at: string
  ends_at?: string | null
}): Promise<CalendarActivity> {
  return apiRequest<CalendarActivity>('/progress/calendar/activities', {
    method: 'POST',
    body: payload,
  })
}

/** Deletes a calendar activity. */
export async function deleteCalendarActivity(id: string): Promise<void> {
  await apiRequest<undefined>(`/progress/calendar/activities/${id}`, {
    method: 'DELETE',
  })
}

/** Lists habits with today's check-in flag. */
export async function listHabits(): Promise<{ habits: Habit[] }> {
  return apiRequest<{ habits: Habit[] }>('/progress/habits', { method: 'GET' })
}

/** Creates a habit. */
export async function createHabit(name: string): Promise<Habit> {
  return apiRequest<Habit>('/progress/habits', {
    method: 'POST',
    body: { name },
  })
}

/** Deletes a habit. */
export async function deleteHabit(id: string): Promise<void> {
  await apiRequest<undefined>(`/progress/habits/${id}`, { method: 'DELETE' })
}

/** Checks in a habit for today. */
export async function checkInHabit(id: string): Promise<void> {
  await apiRequest<undefined>(`/progress/habits/${id}/check-in`, {
    method: 'POST',
  })
}

/** Lists life-journal entries. */
export async function listJournalEntries(): Promise<{ entries: JournalEntry[] }> {
  return apiRequest<{ entries: JournalEntry[] }>('/progress/journal', {
    method: 'GET',
  })
}

/** Creates a journal entry. */
export async function createJournalEntry(payload: {
  title: string
  body: string
  entry_date: string
}): Promise<JournalEntry> {
  return apiRequest<JournalEntry>('/progress/journal', {
    method: 'POST',
    body: payload,
  })
}

/** Updates a journal entry. */
export async function updateJournalEntry(
  id: string,
  payload: { title?: string; body?: string; entry_date?: string },
): Promise<JournalEntry> {
  return apiRequest<JournalEntry>(`/progress/journal/${id}`, {
    method: 'PATCH',
    body: payload,
  })
}

/** Deletes a journal entry. */
export async function deleteJournalEntry(id: string): Promise<void> {
  await apiRequest<undefined>(`/progress/journal/${id}`, { method: 'DELETE' })
}
