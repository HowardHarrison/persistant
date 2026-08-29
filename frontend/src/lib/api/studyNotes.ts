/**
 * Study notes API client.
 */

import { apiRequest } from './client'

export type StudyNoteBlockType = 'heading' | 'paragraph' | 'bullets' | 'code'

export type StudyNoteBlock = {
  id?: string
  type: StudyNoteBlockType
  text?: string
  items?: string[]
  language?: string
}

export type StudyNoteSummary = {
  id: string
  title: string
  subject: string | null
  preview: string
  updated_at: string | null
}

export type StudyNote = {
  id: string
  title: string
  subject: string | null
  blocks: StudyNoteBlock[]
  created_at: string | null
  updated_at: string | null
}

/** Lists study notes with optional search query. */
export async function listStudyNotes(
  q?: string,
): Promise<{ notes: StudyNoteSummary[] }> {
  const suffix = q && q.trim() ? `?q=${encodeURIComponent(q.trim())}` : ''
  return apiRequest<{ notes: StudyNoteSummary[] }>(`/study-notes${suffix}`, {
    method: 'GET',
  })
}

/** Loads one study note. */
export async function getStudyNote(id: string): Promise<StudyNote> {
  return apiRequest<StudyNote>(`/study-notes/${id}`, { method: 'GET' })
}

/** Creates a study note. */
export async function createStudyNote(payload: {
  title: string
  subject?: string | null
  blocks: StudyNoteBlock[]
}): Promise<StudyNote> {
  return apiRequest<StudyNote>('/study-notes', {
    method: 'POST',
    body: payload,
  })
}

/** Updates a study note. */
export async function updateStudyNote(
  id: string,
  payload: {
    title?: string
    subject?: string | null
    blocks?: StudyNoteBlock[]
  },
): Promise<StudyNote> {
  return apiRequest<StudyNote>(`/study-notes/${id}`, {
    method: 'PATCH',
    body: payload,
  })
}

/** Deletes a study note. */
export async function deleteStudyNote(id: string): Promise<void> {
  await apiRequest<undefined>(`/study-notes/${id}`, { method: 'DELETE' })
}
