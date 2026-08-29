/**
 * Shared route path constants for Persistant.
 */
export const ROUTES = {
  signIn: '/sign-in',
  signUp: '/sign-up',
  dashboard: '/',
  progress: {
    root: '/progress',
    calendar: '/progress/calendar',
    habits: '/progress/habits',
    notes: '/progress/notes',
  },
  studyNotes: '/study-notes',
  chat: '/chat',
  settings: '/settings',
} as const
