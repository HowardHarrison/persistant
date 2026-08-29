/**
 * Study Notes: searchable list + block-based editor.
 */

import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { ApiError } from '../lib/api/client'
import {
  createStudyNote,
  deleteStudyNote,
  getStudyNote,
  listStudyNotes,
  updateStudyNote,
  type StudyNote,
  type StudyNoteBlock,
  type StudyNoteBlockType,
  type StudyNoteSummary,
} from '../lib/api/studyNotes'
import './StudyNotesPage.css'

function newBlock(type: StudyNoteBlockType): StudyNoteBlock {
  const id = crypto.randomUUID()
  if (type === 'bullets') {
    return { id, type, items: [''] }
  }
  if (type === 'code') {
    return { id, type, text: '', language: 'text' }
  }
  return { id, type, text: '' }
}

type EditorState = {
  id: string | null
  title: string
  subject: string
  blocks: StudyNoteBlock[]
}

function emptyEditorState(): EditorState {
  return {
    id: null,
    title: '',
    subject: '',
    blocks: [newBlock('paragraph')],
  }
}

/** Study notes workspace. */
export function StudyNotesPage() {
  const [notes, setNotes] = useState<StudyNoteSummary[]>([])
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const [editor, setEditor] = useState(emptyEditorState)

  const loadList = useCallback(async (q?: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await listStudyNotes(q)
      setNotes(result.notes)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load study notes.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadList()
  }, [loadList])

  const openNote = async (id: string) => {
    setError(null)
    try {
      const note: StudyNote = await getStudyNote(id)
      setEditor({
        id: note.id,
        title: note.title,
        subject: note.subject ?? '',
        blocks: note.blocks.length > 0 ? note.blocks : [newBlock('paragraph')],
      })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to open note.')
    }
  }

  const resetEditor = () => setEditor(emptyEditorState())

  const updateBlock = (index: number, patch: Partial<StudyNoteBlock>) => {
    setEditor((prev) => ({
      ...prev,
      blocks: prev.blocks.map((block, i) => (i === index ? { ...block, ...patch } : block)),
    }))
  }

  const moveBlock = (index: number, delta: number) => {
    setEditor((prev) => {
      const next = [...prev.blocks]
      const target = index + delta
      if (target < 0 || target >= next.length) {
        return prev
      }
      ;[next[index], next[target]] = [next[target], next[index]]
      return { ...prev, blocks: next }
    })
  }

  const removeBlock = (index: number) => {
    setEditor((prev) => ({
      ...prev,
      blocks: prev.blocks.filter((_, i) => i !== index),
    }))
  }

  const handleSearch = async (event: FormEvent) => {
    event.preventDefault()
    await loadList(query)
  }

  const handleSave = async (event: FormEvent) => {
    event.preventDefault()
    if (!editor.title.trim()) {
      setError('Title is required.')
      return
    }
    setSaving(true)
    setError(null)
    const payload = {
      title: editor.title.trim(),
      subject: editor.subject.trim() || null,
      blocks: editor.blocks,
    }
    try {
      if (editor.id) {
        await updateStudyNote(editor.id, payload)
      } else {
        const created = await createStudyNote(payload)
        setEditor((prev) => ({ ...prev, id: created.id }))
      }
      await loadList(query)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to save note.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    if (!editor.id) {
      resetEditor()
      return
    }
    setError(null)
    try {
      await deleteStudyNote(editor.id)
      resetEditor()
      await loadList(query)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete note.')
    }
  }

  return (
    <section className="study-notes">
      <header className="study-notes__header">
        <h1 className="font-display">Study Notes</h1>
        <p className="study-notes__lede">
          Capture learning with headings, paragraphs, bullets, and code blocks.
        </p>
      </header>

      {error ? (
        <p className="study-notes__error" role="alert">
          {error}
        </p>
      ) : null}

      <div className="study-notes__layout">
        <aside className="study-notes__sidebar">
          <form className="study-notes__search" onSubmit={handleSearch}>
            <label className="study-notes__label" htmlFor="study-search">
              Search
            </label>
            <input
              id="study-search"
              className="study-notes__input"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Title, subject, or content"
            />
            <button type="submit" className="study-notes__btn study-notes__btn--ghost">
              Search
            </button>
          </form>

          <button type="button" className="study-notes__btn" onClick={resetEditor}>
            New note
          </button>

          {loading ? (
            <p className="study-notes__muted">Loading…</p>
          ) : notes.length === 0 ? (
            <p className="study-notes__muted">No notes yet.</p>
          ) : (
            <ul className="study-notes__list">
              {notes.map((note) => (
                <li key={note.id}>
                  <button
                    type="button"
                    className={
                      editor.id === note.id
                        ? 'study-notes__list-item study-notes__list-item--active'
                        : 'study-notes__list-item'
                    }
                    onClick={() => void openNote(note.id)}
                  >
                    <strong>{note.title}</strong>
                    {note.subject ? (
                      <span className="study-notes__tag">{note.subject}</span>
                    ) : null}
                    <span className="study-notes__preview">{note.preview || 'Empty note'}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </aside>

        <form className="study-notes__editor" onSubmit={handleSave}>
          <label className="study-notes__label" htmlFor="note-title">
            Title
          </label>
          <input
            id="note-title"
            className="study-notes__input"
            value={editor.title}
            onChange={(e) => setEditor((prev) => ({ ...prev, title: e.target.value }))}
            required
          />

          <label className="study-notes__label" htmlFor="note-subject">
            Subject / tag (optional)
          </label>
          <input
            id="note-subject"
            className="study-notes__input"
            value={editor.subject}
            onChange={(e) => setEditor((prev) => ({ ...prev, subject: e.target.value }))}
            placeholder="e.g. Algorithms"
          />

          <div className="study-notes__blocks-header">
            <h2>Blocks</h2>
            <div className="study-notes__block-add">
              {(['heading', 'paragraph', 'bullets', 'code'] as StudyNoteBlockType[]).map(
                (type) => (
                  <button
                    key={type}
                    type="button"
                    className="study-notes__btn study-notes__btn--ghost"
                    onClick={() =>
                      setEditor((prev) => ({
                        ...prev,
                        blocks: [...prev.blocks, newBlock(type)],
                      }))
                    }
                  >
                    + {type}
                  </button>
                ),
              )}
            </div>
          </div>

          {editor.blocks.length === 0 ? (
            <p className="study-notes__muted">Add a block to start writing.</p>
          ) : (
            editor.blocks.map((block, index) => (
              <div key={block.id ?? index} className="study-notes__block">
                <div className="study-notes__block-toolbar">
                  <span className="study-notes__tag">{block.type}</span>
                  <button
                    type="button"
                    className="study-notes__btn study-notes__btn--ghost"
                    onClick={() => moveBlock(index, -1)}
                  >
                    Up
                  </button>
                  <button
                    type="button"
                    className="study-notes__btn study-notes__btn--ghost"
                    onClick={() => moveBlock(index, 1)}
                  >
                    Down
                  </button>
                  <button
                    type="button"
                    className="study-notes__btn study-notes__btn--danger"
                    onClick={() => removeBlock(index)}
                  >
                    Remove
                  </button>
                </div>

                {block.type === 'bullets' ? (
                  <textarea
                    className="study-notes__textarea"
                    value={(block.items ?? []).join('\n')}
                    onChange={(e) =>
                      updateBlock(index, {
                        items: e.target.value.split('\n'),
                      })
                    }
                    placeholder="One bullet per line"
                  />
                ) : (
                  <>
                    {block.type === 'code' ? (
                      <input
                        className="study-notes__input"
                        value={block.language ?? ''}
                        onChange={(e) => updateBlock(index, { language: e.target.value })}
                        placeholder="Language (e.g. python)"
                      />
                    ) : null}
                    <textarea
                      className={
                        block.type === 'heading'
                          ? 'study-notes__textarea study-notes__textarea--heading'
                          : 'study-notes__textarea'
                      }
                      value={block.text ?? ''}
                      onChange={(e) => updateBlock(index, { text: e.target.value })}
                      placeholder={
                        block.type === 'heading' ? 'Heading' : block.type === 'code' ? 'Code' : 'Paragraph'
                      }
                    />
                  </>
                )}
              </div>
            ))
          )}

          <div className="study-notes__actions">
            <button type="submit" className="study-notes__btn" disabled={saving}>
              {saving ? 'Saving…' : editor.id ? 'Save changes' : 'Create note'}
            </button>
            <button
              type="button"
              className="study-notes__btn study-notes__btn--danger"
              onClick={() => void handleDelete()}
            >
              {editor.id ? 'Delete note' : 'Clear'}
            </button>
          </div>
        </form>
      </div>
    </section>
  )
}
