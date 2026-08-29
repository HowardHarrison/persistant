/**
 * Progress hub — summary cards linking to Calendar, Habits, and Journal.
 */

import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ROUTES } from '../../app/router/routes'
import { ApiError } from '../../lib/api/client'
import { getProgressHub, type ProgressHub } from '../../lib/api/progress'
import './Progress.css'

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

/** Progress overview hub. */
export function ProgressIndexPage() {
  const [data, setData] = useState<ProgressHub | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    const run = async () => {
      setLoading(true)
      setError(null)
      try {
        const next = await getProgressHub()
        if (!cancelled) {
          setData(next)
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.message : 'Unable to load Progress.')
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }
    void run()
    return () => {
      cancelled = true
    }
  }, [])

  if (loading) {
    return (
      <section className="progress" aria-busy="true">
        <p className="progress__muted">Loading Progress…</p>
      </section>
    )
  }

  if (error) {
    return (
      <section className="progress">
        <p className="progress__error" role="alert">
          {error}
        </p>
      </section>
    )
  }

  if (!data) {
    return null
  }

  return (
    <section className="progress">
      <header className="progress__header">
        <h1 className="font-display">Progress</h1>
        <p className="progress__lede">
          Track your calendar, habits, and daily journal in one place.
        </p>
      </header>

      <div className="progress__cards">
        <Link className="progress__card" to={ROUTES.progress.calendar}>
          <span className="progress__card-label">Calendar</span>
          <span className="progress__card-value">{data.activity_count_month}</span>
          <p className="progress__card-meta">
            activities in {MONTH_NAMES[data.month - 1]} {data.year}
          </p>
        </Link>

        <Link className="progress__card" to={ROUTES.progress.habits}>
          <span className="progress__card-label">Habits</span>
          <span className="progress__card-value">
            {data.habits_checked_in_today}/{data.habit_count}
          </span>
          <p className="progress__card-meta">checked in today</p>
        </Link>

        <Link className="progress__card" to={ROUTES.progress.notes}>
          <span className="progress__card-label">Journal</span>
          <span className="progress__card-value">{data.journal_count}</span>
          <p className="progress__card-meta">life journal entries</p>
        </Link>
      </div>
    </section>
  )
}
