/**
 * Progress Notes — life journal (not Study Notes).
 */

import { useEffect, useState, type FormEvent } from 'react'
import { ApiError } from '../../lib/api/client'
import {
  createJournalEntry,
  deleteJournalEntry,
  listJournalEntries,
  updateJournalEntry,
  type JournalEntry,
} from '../../lib/api/progress'
import './Progress.css'

function todayIsoDate(): string {
  return new Date().toISOString().slice(0, 10)
}

/** Life journal list and editor. */
export function NotesProgressPage() {
  const [entries, setEntries] = useState<JournalEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [title, setTitle] = useState('')
  const [body, setBody] = useState('')
  const [entryDate, setEntryDate] = useState(todayIsoDate())
  const [editingId, setEditingId] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await listJournalEntries()
      setEntries(result.entries)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load journal.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load()
  }, [])

  const resetForm = () => {
    setTitle('')
    setBody('')
    setEntryDate(todayIsoDate())
    setEditingId(null)
  }

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault()
    if (!title.trim() || !body.trim()) {
      setError('Title and body are required.')
      return
    }
    setSaving(true)
    setError(null)
    try {
      if (editingId) {
        await updateJournalEntry(editingId, {
          title: title.trim(),
          body: body.trim(),
          entry_date: entryDate,
        })
      } else {
        await createJournalEntry({
          title: title.trim(),
          body: body.trim(),
          entry_date: entryDate,
        })
      }
      resetForm()
      await load()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to save entry.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="progress">
      <header className="progress__header">
        <h1 className="font-display">Journal</h1>
        <p className="progress__lede">
          Write about daily life — reflections, moods, and moments. Separate from Study Notes.
        </p>
      </header>

      {error ? (
        <p className="progress__error" role="alert">
          {error}
        </p>
      ) : null}

      <div className="progress__panel">
        <h2>{editingId ? 'Edit entry' : 'New entry'}</h2>
        <form className="progress__form" onSubmit={handleSubmit}>
          <label className="progress__label" htmlFor="journal-date">
            Date
          </label>
          <input
            id="journal-date"
            className="progress__input"
            type="date"
            value={entryDate}
            onChange={(e) => setEntryDate(e.target.value)}
            required
          />
          <label className="progress__label" htmlFor="journal-title">
            Title
          </label>
          <input
            id="journal-title"
            className="progress__input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
          <label className="progress__label" htmlFor="journal-body">
            Entry
          </label>
          <textarea
            id="journal-body"
            className="progress__textarea"
            value={body}
            onChange={(e) => setBody(e.target.value)}
            required
          />
          <div className="progress__actions">
            <button type="submit" className="progress__btn" disabled={saving}>
              {saving ? 'Saving…' : editingId ? 'Update entry' : 'Save entry'}
            </button>
            {editingId ? (
              <button
                type="button"
                className="progress__btn progress__btn--ghost"
                onClick={resetForm}
              >
                Cancel
              </button>
            ) : null}
          </div>
        </form>
      </div>

      <div className="progress__panel">
        <h2>Entries</h2>
        {loading ? (
          <p className="progress__muted">Loading journal…</p>
        ) : entries.length === 0 ? (
          <p className="progress__muted">No journal entries yet.</p>
        ) : (
          <ul className="progress__list">
            {entries.map((entry) => (
              <li key={entry.id} className="progress__list-item">
                <div>
                  <strong>{entry.title}</strong>
                  <p className="progress__list-meta">{entry.entry_date}</p>
                  <p className="progress__list-meta">{entry.body}</p>
                </div>
                <div className="progress__actions">
                  <button
                    type="button"
                    className="progress__btn progress__btn--ghost"
                    onClick={() => {
                      setEditingId(entry.id)
                      setTitle(entry.title)
                      setBody(entry.body)
                      setEntryDate(entry.entry_date)
                    }}
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    className="progress__btn progress__btn--danger"
                    onClick={() => {
                      void (async () => {
                        try {
                          await deleteJournalEntry(entry.id)
                          if (editingId === entry.id) {
                            resetForm()
                          }
                          await load()
                        } catch (err) {
                          setError(
                            err instanceof ApiError
                              ? err.message
                              : 'Unable to delete entry.',
                          )
                        }
                      })()
                    }}
                  >
                    Delete
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  )
}
