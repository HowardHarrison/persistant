/**
 * Habits track: create, check in once per day, delete.
 */

import { useEffect, useState, type FormEvent } from 'react'
import { ApiError } from '../../lib/api/client'
import {
  checkInHabit,
  createHabit,
  deleteHabit,
  listHabits,
  type Habit,
} from '../../lib/api/progress'
import './Progress.css'

/** Habits list with daily check-in. */
export function HabitsTrackPage() {
  const [habits, setHabits] = useState<Habit[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [name, setName] = useState('')
  const [saving, setSaving] = useState(false)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await listHabits()
      setHabits(result.habits)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load habits.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load()
  }, [])

  const handleCreate = async (event: FormEvent) => {
    event.preventDefault()
    if (!name.trim()) {
      setError('Habit name is required.')
      return
    }
    setSaving(true)
    setError(null)
    try {
      await createHabit(name.trim())
      setName('')
      await load()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to create habit.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="progress">
      <header className="progress__header">
        <h1 className="font-display">Habits Track</h1>
        <p className="progress__lede">Build small daily wins. Check in once per day.</p>
      </header>

      {error ? (
        <p className="progress__error" role="alert">
          {error}
        </p>
      ) : null}

      <div className="progress__panel">
        <h2>New habit</h2>
        <form className="progress__form" onSubmit={handleCreate}>
          <label className="progress__label" htmlFor="habit-name">
            Name
          </label>
          <input
            id="habit-name"
            className="progress__input"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Morning walk"
            required
          />
          <div className="progress__actions">
            <button type="submit" className="progress__btn" disabled={saving}>
              {saving ? 'Saving…' : 'Add habit'}
            </button>
          </div>
        </form>
      </div>

      <div className="progress__panel">
        <h2>Today</h2>
        {loading ? (
          <p className="progress__muted">Loading habits…</p>
        ) : habits.length === 0 ? (
          <p className="progress__muted">No habits yet. Add one above.</p>
        ) : (
          <ul className="progress__list">
            {habits.map((habit) => (
              <li key={habit.id} className="progress__habit-row">
                <div>
                  <strong>{habit.name}</strong>
                  <div>
                    <span
                      className={
                        habit.checked_in_today
                          ? 'progress__badge progress__badge--done'
                          : 'progress__badge'
                      }
                    >
                      {habit.checked_in_today ? 'Done today' : 'Not yet'}
                    </span>
                  </div>
                </div>
                <div className="progress__actions">
                  <button
                    type="button"
                    className="progress__btn"
                    disabled={habit.checked_in_today}
                    onClick={() => {
                      void (async () => {
                        try {
                          await checkInHabit(habit.id)
                          await load()
                        } catch (err) {
                          setError(
                            err instanceof ApiError
                              ? err.message
                              : 'Unable to check in.',
                          )
                        }
                      })()
                    }}
                  >
                    Check in
                  </button>
                  <button
                    type="button"
                    className="progress__btn progress__btn--danger"
                    onClick={() => {
                      void (async () => {
                        try {
                          await deleteHabit(habit.id)
                          await load()
                        } catch (err) {
                          setError(
                            err instanceof ApiError
                              ? err.message
                              : 'Unable to delete habit.',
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
