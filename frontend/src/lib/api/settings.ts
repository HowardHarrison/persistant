/**
 * Settings API client for AI credential management.
 */

import { apiRequest } from './client'

export type AiCredentialStatus = {
  configured: boolean
  provider: string | null
  key_hint: string | null
}

export type SaveAiCredentialPayload = {
  provider: 'openai'
  api_key: string
}

/**
 * Loads whether the current user has a stored AI API key (never plaintext).
 */
export async function getAiCredentialStatus(): Promise<AiCredentialStatus> {
  return apiRequest<AiCredentialStatus>('/settings/ai-credential', {
    method: 'GET',
  })
}

/**
 * Encrypts and stores the user's AI API key on the server.
 *
 * @param payload - Provider and plaintext API key (write-only)
 */
export async function saveAiCredential(
  payload: SaveAiCredentialPayload,
): Promise<void> {
  await apiRequest<undefined>('/settings/ai-credential', {
    method: 'PUT',
    body: payload,
  })
}

/**
 * Removes the user's stored AI API key.
 */
export async function deleteAiCredential(): Promise<void> {
  await apiRequest<undefined>('/settings/ai-credential', {
    method: 'DELETE',
  })
}
