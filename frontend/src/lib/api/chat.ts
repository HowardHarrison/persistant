/**
 * Chat API client for in-session AI messages (no server persistence).
 */

import { apiRequest } from './client'

export type ChatHistoryItem = {
  role: 'user' | 'assistant'
  content: string
}

export type SendChatMessagePayload = {
  message: string
  history?: ChatHistoryItem[]
}

export type ChatMessageResponse = {
  reply: string
}

/**
 * Sends a chat message with optional prior turns for multi-turn context.
 *
 * @param payload - Current message and history before this turn
 * @returns Assistant reply text
 */
export async function sendChatMessage(
  payload: SendChatMessagePayload,
): Promise<ChatMessageResponse> {
  return apiRequest<ChatMessageResponse>('/chat/messages', {
    method: 'POST',
    body: payload,
  })
}
