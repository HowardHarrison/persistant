/**
 * Calendar page: month grid + create/delete activities.
 */

import { useEffect, useMemo, useState, type FormEvent } from 'react'
import { ApiError } from '../../lib/api/client'
import {
  createCalendarActivity,
  deleteCalendarActivity,
  getCalendarMonth,
  type CalendarMonth,
} from '../../lib/api/progress'
import './Progress.css'

const DOW = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
const MONTH_NAMES = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December',
]

function toLocalInputValue(date: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

/** Calendar / agenda with month grid. */
export function CalendarPage() {
  const now = new Date()
  const [year, setYear] = useState(now.getFullYear())
  const [month, setMonth] = useState(now.getMonth() + 1)
  const [data, setData] = useState<CalendarMonth | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [title, setTitle] = useState('')
  const [notes, setNotes] = useState('')
  const [startsAt, setStartsAt] = useState(toLocalInputValue(now))
  const [saving, setSaving] = useState(false)

  const load = async (y: number, m: number) => {
    setLoading(true)
    setError(null)
    try {
      setData(await getCalendarMonth(y, m))
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load calendar.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load(year, month)
  }, [year, month])

  const leadingBlanks = useMemo(() => {
    if (!data) {
      return 0
    }
    return new Date(data.year, data.month - 1, 1).getDay()
  }, [data])

  const shiftMonth = (delta: number) => {
    const cursor = new Date(year, month - 1 + delta, 1)
    setYear(cursor.getFullYear())
    setMonth(cursor.getMonth() + 1)
  }

  const handleCreate = async (event: FormEvent) => {
    event.preventDefault()
    if (!title.trim()) {
      setError('Title is required.')
      return
    }
    setSaving(true)
    setError(null)
    try {
      await createCalendarActivity({
        title: title.trim(),
        notes: notes.trim() || null,
        starts_at: new Date(startsAt).toISOString(),
      })
      setTitle('')
      setNotes('')
      await load(year, month)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to create activity.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (id: string) => {
    setError(null)
    try {
      await deleteCalendarActivity(id)
      await load(year, month)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete activity.')
    }
  }

  return (
    <section className="progress">
      <header className="progress__header">
        <h1 className="font-display">Calendar</h1>
        <p className="progress__lede">Plan activities and see your month at a glance.</p>
      </header>

      <div className="progress__toolbar">
        <div className="progress__month-nav">
          <button type="button" className="progress__btn progress__btn--ghost" onClick={() => shiftMonth(-1)}>
            Prev
          </button>
          <strong>
            {MONTH_NAMES[month - 1]} {year}
          </strong>
          <button type="button" className="progress__btn progress__btn--ghost" onClick={() => shiftMonth(1)}>
            Next
          </button>
        </div>
      </div>

      {error ? (
        <p className="progress__error" role="alert">
          {error}
        </p>
      ) : null}

      <div className="progress__panel">
        <h2>Add activity</h2>
        <form className="progress__form" onSubmit={handleCreate}>
          <label className="progress__label" htmlFor="cal-title">
            Title
          </label>
          <input
            id="cal-title"
            className="progress__input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
          <label className="progress__label" htmlFor="cal-starts">
            Starts
          </label>
          <input
            id="cal-starts"
            className="progress__input"
            type="datetime-local"
            value={startsAt}
            onChange={(e) => setStartsAt(e.target.value)}
            required
          />
          <label className="progress__label" htmlFor="cal-notes">
            Notes (optional)
          </label>
          <textarea
            id="cal-notes"
            className="progress__textarea"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
          />
          <div className="progress__actions">
            <button type="submit" className="progress__btn" disabled={saving}>
              {saving ? 'Saving…' : 'Add activity'}
            </button>
          </div>
        </form>
      </div>

      {loading || !data ? (
        <p className="progress__muted">Loading calendar…</p>
      ) : (
        <>
          <div className="progress__panel">
            <h2>Month</h2>
            <div className="progress__grid" aria-label="Month grid">
              {DOW.map((label) => (
                <div key={label} className="progress__dow">
                  {label}
                </div>
              ))}
              {Array.from({ length: leadingBlanks }).map((_, index) => (
                <div key={`blank-${index}`} className="progress__day progress__day--empty" />
              ))}
              {data.days.map((day) => {
                const dayNum = Number(day.date.slice(-2))
                return (
                  <div
                    key={day.date}
                    className={
                      day.activity_count > 0
                        ? 'progress__day progress__day--active'
                        : 'progress__day'
                    }
                  >
                    <span>{dayNum}</span>
                    {day.activity_count > 0 ? (
                      <span className="progress__day-count">{day.activity_count}</span>
                    ) : null}
                  </div>
                )
              })}
            </div>
          </div>

          <div className="progress__panel">
            <h2>Activities</h2>
            {data.activities.length === 0 ? (
              <p className="progress__muted">No activities this month.</p>
            ) : (
              <ul className="progress__list">
                {data.activities.map((activity) => (
                  <li key={activity.id} className="progress__list-item">
                    <div>
                      <strong>{activity.title}</strong>
                      <p className="progress__list-meta">
                        {new Date(activity.starts_at).toLocaleString()}
                        {activity.notes ? ` · ${activity.notes}` : ''}
                      </p>
                    </div>
                    <button
                      type="button"
                      className="progress__btn progress__btn--danger"
                      onClick={() => void handleDelete(activity.id)}
                    >
                      Delete
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </section>
  )
}
