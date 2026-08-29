/**
 * Session token storage for the authenticated workspace gate.
 * Token value comes from the backend; never hardcode credentials here.
 */

const STORAGE_KEY = 'persistant.session.token'

/**
 * Returns the current demo session bearer token, if any.
 */
export function getSessionToken(): string | null {
  return localStorage.getItem(STORAGE_KEY)
}

/**
 * Persists a demo session token issued by the backend.
 */
export function setSessionToken(token: string): void {
  localStorage.setItem(STORAGE_KEY, token)
}

/**
 * Clears the local demo session.
 */
export function clearSessionToken(): void {
  localStorage.removeItem(STORAGE_KEY)
}

/**
 * Whether the client currently holds a session token.
 */
export function hasSession(): boolean {
  return Boolean(getSessionToken())
}
