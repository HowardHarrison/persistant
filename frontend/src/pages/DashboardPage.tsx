/**
 * Dashboard home: greeting, motivation, plan, habits, and recent notes.
 */

import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ROUTES } from '../app/router/routes'
import { ApiError } from '../lib/api/client'
import { getDashboard, type DashboardData } from '../lib/api/dashboard'
import './DashboardPage.css'

/**
 * Returns a time-of-day greeting label.
 */
function greetingForNow(date = new Date()): string {
  const hour = date.getHours()
  if (hour < 12) {
    return 'Good morning'
  }
  if (hour < 18) {
    return 'Good afternoon'
  }
  return 'Good evening'
}

/**
 * Authenticated dashboard bound to ``GET /dashboard``.
 */
export function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    const run = async () => {
      setLoading(true)
      setError(null)
      try {
        const next = await getDashboard()
        if (!cancelled) {
          setData(next)
        }
      } catch (err) {
        if (cancelled) {
          return
        }
        if (err instanceof ApiError) {
          setError(err.message)
        } else {
          setError('Unable to load your dashboard.')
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
      <section className="dashboard" aria-busy="true">
        <p className="dashboard__muted">Loading your dashboard…</p>
      </section>
    )
  }

  if (error) {
    return (
      <section className="dashboard">
        <p className="dashboard__error" role="alert">
          {error}
        </p>
      </section>
    )
  }

  if (!data) {
    return null
  }

  const continueItem = data.continue

  return (
    <section className="dashboard">
      <header className="dashboard__hero">
        <p className="dashboard__eyebrow">{greetingForNow()}</p>
        <h1 className="font-display dashboard__title">{data.display_name}</h1>
        <div className="dashboard__motivation" aria-label="Learning progress">
          <span className="dashboard__chip dashboard__chip--streak">
            {data.streak_days} day streak
          </span>
          <span className="dashboard__chip dashboard__chip--xp">
            {data.xp.toLocaleString()} XP
          </span>
        </div>
      </header>

      <div className="dashboard__continue">
        {continueItem ? (
          <Link className="dashboard__continue-link" to={continueItem.href}>
            <span className="dashboard__continue-label">Continue learning</span>
            <span className="dashboard__continue-title">{continueItem.title}</span>
          </Link>
        ) : (
          <div className="dashboard__continue-empty">
            <span className="dashboard__continue-label">Continue learning</span>
            <p className="dashboard__muted">
              Nothing queued yet. Start a note or open chat when you are ready.
            </p>
            <div className="dashboard__continue-actions">
              <Link className="dashboard__btn" to={ROUTES.studyNotes}>
                Study notes
              </Link>
              <Link className="dashboard__btn dashboard__btn--ghost" to={ROUTES.chat}>
                Chat
              </Link>
            </div>
          </div>
        )}
      </div>

      <div className="dashboard__grid">
        <section className="dashboard__panel" aria-labelledby="dash-plan">
          <h2 id="dash-plan">Today’s plan</h2>
          {data.today_plan.length === 0 ? (
            <p className="dashboard__muted">No plan items for today yet.</p>
          ) : (
            <ul className="dashboard__list">
              {data.today_plan.map((item) => (
                <li key={item.id} className="dashboard__list-item">
                  <span
                    className={
                      item.done
                        ? 'dashboard__check dashboard__check--done'
                        : 'dashboard__check'
                    }
                    aria-hidden="true"
                  />
                  <span className={item.done ? 'dashboard__done' : undefined}>
                    {item.title}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="dashboard__panel" aria-labelledby="dash-habits">
          <h2 id="dash-habits">Habits today</h2>
          {data.habits.length === 0 ? (
            <p className="dashboard__muted">No habits tracked yet.</p>
          ) : (
            <ul className="dashboard__list">
              {data.habits.map((habit) => (
                <li key={habit.id} className="dashboard__list-item">
                  <span
                    className={
                      habit.completed
                        ? 'dashboard__check dashboard__check--done'
                        : 'dashboard__check'
                    }
                    aria-hidden="true"
                  />
                  <span className={habit.completed ? 'dashboard__done' : undefined}>
                    {habit.name}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section
          className="dashboard__panel dashboard__panel--wide"
          aria-labelledby="dash-notes"
        >
          <h2 id="dash-notes">Recent notes</h2>
          {data.recent_notes.length === 0 ? (
            <p className="dashboard__muted">No recent notes yet.</p>
          ) : (
            <ul className="dashboard__list">
              {data.recent_notes.map((note) => (
                <li key={note.id}>
                  <Link className="dashboard__note-link" to={note.href}>
                    {note.title}
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </section>
  )
}
