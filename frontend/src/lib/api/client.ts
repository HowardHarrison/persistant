/**
 * Typed fetch wrapper for the Persistant backend API.
 */

import { getSessionToken } from '../auth/session'

const DEFAULT_BASE_URL = 'http://127.0.0.1:8000/api/v1'

/**
 * Resolves the API base URL from Vite env or the local default.
 */
export function getApiBaseUrl(): string {
  return import.meta.env.VITE_API_BASE_URL ?? DEFAULT_BASE_URL
}

export class ApiError extends Error {
  readonly status: number
  readonly code?: string

  constructor(message: string, status: number, code?: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

type RequestOptions = Omit<RequestInit, 'body'> & {
  body?: unknown
  auth?: boolean
}

/**
 * Performs a JSON API request against the backend.
 *
 * @param path - Path relative to the API base URL (e.g. `/health/ready`)
 * @param options - Fetch options; `body` is JSON-serialized when present
 * @returns Parsed JSON response, or `undefined` for empty bodies
 * @throws {ApiError} When the response is not successful
 */
export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { body, auth = true, headers, ...rest } = options
  const requestHeaders = new Headers(headers)
  const isFormData = typeof FormData !== 'undefined' && body instanceof FormData

  // Let the browser set multipart boundary for FormData; JSON otherwise.
  if (body !== undefined && !isFormData) {
    requestHeaders.set('Content-Type', 'application/json')
  }

  if (auth) {
    const token = getSessionToken()
    if (token) {
      requestHeaders.set('Authorization', `Bearer ${token}`)
    }
  }

  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    ...rest,
    headers: requestHeaders,
    body:
      body === undefined
        ? undefined
        : isFormData
          ? (body as FormData)
          : JSON.stringify(body),
  })

  if (!response.ok) {
    let code: string | undefined
    let message = `Request failed with status ${response.status}`

    try {
      const payload = (await response.json()) as {
        error?: { code?: string; message?: string }
      }
      code = payload.error?.code
      if (payload.error?.message) {
        message = payload.error.message
      }
    } catch {
      // Keep the default message when the body is not JSON.
    }

    throw new ApiError(message, response.status, code)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}
