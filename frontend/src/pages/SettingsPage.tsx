/**
 * Settings page: AI provider API key configuration.
 */

import { useEffect, useState, type FormEvent } from 'react'
import { ApiError } from '../lib/api/client'
import {
  deleteAiCredential,
  getAiCredentialStatus,
  saveAiCredential,
  type AiCredentialStatus,
} from '../lib/api/settings'
import './SettingsPage.css'

/**
 * Authenticated settings screen for encrypted AI API key storage.
 */
export function SettingsPage() {
  const [status, setStatus] = useState<AiCredentialStatus | null>(null)
  const [apiKey, setApiKey] = useState('')
  const [provider, setProvider] = useState<'openai'>('openai')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [removing, setRemoving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [message, setMessage] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    const run = async () => {
      setLoading(true)
      setError(null)
      try {
        const next = await getAiCredentialStatus()
        if (!cancelled) {
          setStatus(next)
        }
      } catch (err) {
        if (cancelled) {
          return
        }
        if (err instanceof ApiError) {
          setError(err.message)
        } else {
          setError('Unable to load AI settings.')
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

  const reloadStatus = async () => {
    setError(null)
    try {
      const next = await getAiCredentialStatus()
      setStatus(next)
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message)
      } else {
        setError('Unable to load AI settings.')
      }
    }
  }
  const handleSave = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const trimmed = apiKey.trim()
    if (trimmed.length < 8) {
      setError('Enter a valid API key (at least 8 characters).')
      return
    }

    setSaving(true)
    setError(null)
    setMessage(null)
    try {
      await saveAiCredential({ provider, api_key: trimmed })
      setApiKey('')
      setMessage('API key saved securely.')
      await reloadStatus()
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message)
      } else {
        setError('Unable to save API key.')
      }
    } finally {
      setSaving(false)
    }
  }

  const handleRemove = async () => {
    setRemoving(true)
    setError(null)
    setMessage(null)
    try {
      await deleteAiCredential()
      setMessage('API key removed.')
      await reloadStatus()
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message)
      } else {
        setError('Unable to remove API key.')
      }
    } finally {
      setRemoving(false)
    }
  }

  return (
    <section className="settings">
      <header className="settings__header">
        <h1 className="font-display">Settings</h1>
        <p className="settings__lede">
          Store your AI provider key encrypted on the server. It is never shown
          again after you save.
        </p>
      </header>

      <div className="settings__card">
        <h2>AI provider</h2>

        {loading ? <p className="settings__muted">Loading…</p> : null}

        {!loading && status ? (
          <p className="settings__status" aria-live="polite">
            {status.configured
              ? `Configured · ${status.provider} · ${status.key_hint}`
              : 'Not configured'}
          </p>
        ) : null}

        <form className="settings__form" onSubmit={handleSave}>
          <label className="settings__label" htmlFor="ai-provider">
            Provider
          </label>
          <select
            id="ai-provider"
            className="settings__input"
            value={provider}
            onChange={(event) => setProvider(event.target.value as 'openai')}
          >
            <option value="openai">OpenAI</option>
          </select>

          <label className="settings__label" htmlFor="ai-api-key">
            API key
          </label>
          <input
            id="ai-api-key"
            className="settings__input"
            type="password"
            autoComplete="off"
            spellCheck={false}
            placeholder={status?.configured ? 'Enter a new key to replace' : 'sk-…'}
            value={apiKey}
            onChange={(event) => setApiKey(event.target.value)}
          />

          {error ? (
            <p className="settings__error" role="alert">
              {error}
            </p>
          ) : null}
          {message ? (
            <p className="settings__message" role="status">
              {message}
            </p>
          ) : null}

          <div className="settings__actions">
            <button
              type="submit"
              className="settings__button settings__button--primary"
              disabled={saving}
            >
              {saving ? 'Saving…' : 'Save key'}
            </button>
            {status?.configured ? (
              <button
                type="button"
                className="settings__button settings__button--danger"
                onClick={handleRemove}
                disabled={removing}
              >
                {removing ? 'Removing…' : 'Remove key'}
              </button>
            ) : null}
          </div>
        </form>
      </div>
    </section>
  )
}
