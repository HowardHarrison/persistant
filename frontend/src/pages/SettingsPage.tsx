/**
 * Settings page: profile + AI provider API key configuration.
 */

import { useEffect, useId, useRef, useState, type FormEvent } from 'react'
import { ApiError } from '../lib/api/client'
import {
  deleteAvatar,
  getDisplayInitials,
  getMe,
  resolveAvatarUrl,
  updateMe,
  uploadAvatar,
  type CurrentUserResponse,
} from '../lib/api/auth'
import {
  deleteAiCredential,
  getAiCredentialStatus,
  saveAiCredential,
  type AiCredentialStatus,
} from '../lib/api/settings'
import './SettingsPage.css'

/**
 * Authenticated settings screen for profile and encrypted AI API key storage.
 */
export function SettingsPage() {
  const avatarInputId = useId()
  const avatarInputRef = useRef<HTMLInputElement>(null)

  const [user, setUser] = useState<CurrentUserResponse | null>(null)
  const [displayName, setDisplayName] = useState('')
  const [profileLoading, setProfileLoading] = useState(true)
  const [savingName, setSavingName] = useState(false)
  const [uploadingAvatar, setUploadingAvatar] = useState(false)
  const [removingAvatar, setRemovingAvatar] = useState(false)
  const [profileError, setProfileError] = useState<string | null>(null)
  const [profileMessage, setProfileMessage] = useState<string | null>(null)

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
      setProfileLoading(true)
      setLoading(true)
      setProfileError(null)
      setError(null)

      const [profileResult, aiResult] = await Promise.allSettled([
        getMe(),
        getAiCredentialStatus(),
      ])

      if (cancelled) {
        return
      }

      if (profileResult.status === 'fulfilled') {
        setUser(profileResult.value)
        setDisplayName(profileResult.value.display_name)
      } else {
        const err = profileResult.reason
        if (err instanceof ApiError) {
          setProfileError(err.message)
        } else {
          setProfileError('Unable to load profile.')
        }
      }

      if (aiResult.status === 'fulfilled') {
        setStatus(aiResult.value)
      } else {
        const err = aiResult.reason
        if (err instanceof ApiError) {
          setError(err.message)
        } else {
          setError('Unable to load AI settings.')
        }
      }

      setProfileLoading(false)
      setLoading(false)
    }

    void run()
    return () => {
      cancelled = true
    }
  }, [])

  const applyUser = (next: CurrentUserResponse) => {
    setUser(next)
    setDisplayName(next.display_name)
  }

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

  const handleSaveName = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const trimmed = displayName.trim()
    if (trimmed.length < 1 || trimmed.length > 80) {
      setProfileError('Display name must be between 1 and 80 characters.')
      return
    }

    setSavingName(true)
    setProfileError(null)
    setProfileMessage(null)
    try {
      const next = await updateMe({ display_name: trimmed })
      applyUser(next)
      setProfileMessage('Display name saved.')
    } catch (err) {
      if (err instanceof ApiError) {
        setProfileError(err.message)
      } else {
        setProfileError('Unable to save display name.')
      }
    } finally {
      setSavingName(false)
    }
  }

  const handleAvatarChange = async (file: File | undefined) => {
    if (!file) {
      return
    }

    setUploadingAvatar(true)
    setProfileError(null)
    setProfileMessage(null)
    try {
      const next = await uploadAvatar(file)
      applyUser(next)
      setProfileMessage('Avatar updated.')
    } catch (err) {
      if (err instanceof ApiError) {
        setProfileError(err.message)
      } else {
        setProfileError('Unable to upload avatar.')
      }
    } finally {
      setUploadingAvatar(false)
      if (avatarInputRef.current) {
        avatarInputRef.current.value = ''
      }
    }
  }

  const handleRemoveAvatar = async () => {
    setRemovingAvatar(true)
    setProfileError(null)
    setProfileMessage(null)
    try {
      const next = await deleteAvatar()
      applyUser(next)
      setProfileMessage('Avatar removed.')
    } catch (err) {
      if (err instanceof ApiError) {
        setProfileError(err.message)
      } else {
        setProfileError('Unable to remove avatar.')
      }
    } finally {
      setRemovingAvatar(false)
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

  const avatarSrc = resolveAvatarUrl(user?.avatar_url ?? null)
  const initials = getDisplayInitials(displayName || user?.display_name || 'Account')

  return (
    <section className="settings">
      <header className="settings__header">
        <h1 className="font-display">Settings</h1>
        <p className="settings__lede">
          Update your profile and store your AI provider key encrypted on the
          server. The key is never shown again after you save.
        </p>
      </header>

      <div className="settings__card">
        <h2>Profile</h2>

        {profileLoading ? <p className="settings__muted">Loading profile…</p> : null}

        {!profileLoading ? (
          <form className="settings__form" onSubmit={handleSaveName}>
            <div className="settings__avatar-row">
              <div className="settings__avatar-preview" aria-hidden={avatarSrc ? undefined : true}>
                {avatarSrc ? (
                  <img
                    className="settings__avatar-image"
                    src={avatarSrc}
                    alt=""
                    width={72}
                    height={72}
                  />
                ) : (
                  <span className="settings__avatar-initials">{initials}</span>
                )}
              </div>
              <div className="settings__avatar-actions">
                <input
                  ref={avatarInputRef}
                  id={avatarInputId}
                  className="settings__file-input"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  disabled={uploadingAvatar || removingAvatar}
                  onChange={(event) => {
                    void handleAvatarChange(event.target.files?.[0])
                  }}
                />
                <label
                  className="settings__button settings__button--secondary"
                  htmlFor={avatarInputId}
                  aria-disabled={uploadingAvatar || removingAvatar}
                >
                  {uploadingAvatar ? 'Uploading…' : 'Change'}
                </label>
                {user?.avatar_url ? (
                  <button
                    type="button"
                    className="settings__button settings__button--danger"
                    onClick={() => {
                      void handleRemoveAvatar()
                    }}
                    disabled={removingAvatar || uploadingAvatar}
                  >
                    {removingAvatar ? 'Removing…' : 'Remove'}
                  </button>
                ) : null}
              </div>
            </div>

            <label className="settings__label" htmlFor="profile-display-name">
              Display name
            </label>
            <input
              id="profile-display-name"
              className="settings__input"
              type="text"
              autoComplete="nickname"
              maxLength={80}
              value={displayName}
              onChange={(event) => setDisplayName(event.target.value)}
            />

            <label className="settings__label" htmlFor="profile-email">
              Email
            </label>
            <input
              id="profile-email"
              className="settings__input"
              type="email"
              value={user?.email ?? ''}
              disabled
              readOnly
            />
            <p className="settings__hint">Email cannot be changed yet.</p>

            {profileError ? (
              <p className="settings__error" role="alert">
                {profileError}
              </p>
            ) : null}
            {profileMessage ? (
              <p className="settings__message" role="status">
                {profileMessage}
              </p>
            ) : null}

            <div className="settings__actions">
              <button
                type="submit"
                className="settings__button settings__button--primary"
                disabled={savingName || uploadingAvatar || removingAvatar}
              >
                {savingName ? 'Saving…' : 'Save name'}
              </button>
            </div>
          </form>
        ) : null}
      </div>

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
