/**
 * Auth API client for public signup/login and session endpoints.
 */

import { apiRequest, getApiBaseUrl } from './client'

export type AuthTokenResponse = {
  access_token: string
  token_type: string
  display_name: string
  expires_in: number
  user_id: string
}

export type CurrentUserResponse = {
  id: string
  email: string
  display_name: string
  avatar_url: string | null
}

export type SignUpPayload = {
  email: string
  password: string
  display_name: string
}

export type LogInPayload = {
  email: string
  password: string
}

export type UpdateMePayload = {
  display_name: string
}

/**
 * Resolves an API avatar path to a browser-loadable URL.
 *
 * Relative paths (e.g. `/api/v1/media/avatars/…`) are prefixed with the API
 * origin: `window.location.origin` when the API base is same-origin (`/api/v1`),
 * otherwise the host from `getApiBaseUrl()` with the `/api/v1` suffix stripped.
 *
 * @param avatarUrl - Path or absolute URL from `GET /auth/me`, or null
 * @returns Absolute URL, or null when no avatar
 */
export function resolveAvatarUrl(avatarUrl: string | null | undefined): string | null {
  if (!avatarUrl) {
    return null
  }
  if (/^https?:\/\//i.test(avatarUrl)) {
    return avatarUrl
  }
  if (!avatarUrl.startsWith('/')) {
    return avatarUrl
  }

  const base = getApiBaseUrl().replace(/\/$/, '')
  if (base.startsWith('/')) {
    return `${window.location.origin}${avatarUrl}`
  }

  const apiOrigin = base.replace(/\/api\/v1$/, '')
  return `${apiOrigin}${avatarUrl}`
}

/**
 * Builds two-letter initials from a display name for avatar fallbacks.
 *
 * @param displayName - User display name
 * @returns Uppercase initials (1–2 characters)
 */
export function getDisplayInitials(displayName: string): string {
  const parts = displayName.trim().split(/\s+/).filter(Boolean)
  if (parts.length === 0) {
    return '?'
  }
  if (parts.length === 1) {
    return parts[0].slice(0, 2).toUpperCase()
  }
  const first = parts[0][0] ?? ''
  const last = parts[parts.length - 1][0] ?? ''
  return `${first}${last}`.toUpperCase()
}

/**
 * Registers a new account and returns a bearer session.
 *
 * @param payload - Email, password, and display name
 * @returns Auth token payload from the backend
 */
export async function signUp(payload: SignUpPayload): Promise<AuthTokenResponse> {
  return apiRequest<AuthTokenResponse>('/auth/signup', {
    method: 'POST',
    body: payload,
    auth: false,
  })
}

/**
 * Logs in with email and password and returns a bearer session.
 *
 * @param payload - Email and password
 * @returns Auth token payload from the backend
 */
export async function logIn(payload: LogInPayload): Promise<AuthTokenResponse> {
  return apiRequest<AuthTokenResponse>('/auth/login', {
    method: 'POST',
    body: payload,
    auth: false,
  })
}

/**
 * Fetches the current authenticated user profile.
 *
 * @returns Current user profile
 */
export async function getMe(): Promise<CurrentUserResponse> {
  return apiRequest<CurrentUserResponse>('/auth/me')
}

/**
 * Updates the current user's profile fields (display name).
 *
 * @param payload - Fields to patch
 * @returns Updated user profile
 */
export async function updateMe(payload: UpdateMePayload): Promise<CurrentUserResponse> {
  return apiRequest<CurrentUserResponse>('/auth/me', {
    method: 'PATCH',
    body: payload,
  })
}

/**
 * Uploads a new avatar image for the current user (multipart field `file`).
 *
 * @param file - Image file (JPEG, PNG, or WebP)
 * @returns Updated user profile with new `avatar_url`
 */
export async function uploadAvatar(file: File): Promise<CurrentUserResponse> {
  const formData = new FormData()
  formData.append('file', file)
  return apiRequest<CurrentUserResponse>('/auth/me/avatar', {
    method: 'POST',
    body: formData,
  })
}

/**
 * Removes the current user's avatar.
 *
 * @returns Updated user profile with `avatar_url: null`
 */
export async function deleteAvatar(): Promise<CurrentUserResponse> {
  return apiRequest<CurrentUserResponse>('/auth/me/avatar', {
    method: 'DELETE',
  })
}

/**
 * Revokes the current bearer session on the backend.
 */
export async function logOut(): Promise<void> {
  await apiRequest<void>('/auth/session', { method: 'DELETE' })
}
