/**
 * Auth API client for public signup/login and session endpoints.
 */

import { apiRequest } from './client'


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
 * Revokes the current bearer session on the backend.
 */
export async function logOut(): Promise<void> {
  await apiRequest<void>('/auth/session', { method: 'DELETE' })
}
