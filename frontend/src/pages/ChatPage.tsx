/**
 * Chat page: gated AI conversation with in-memory thread.
 */

import {
  useEffect,
  useId,
  useRef,
  useState,
  type FormEvent,
  type KeyboardEvent,
} from 'react'
import { Link } from 'react-router-dom'
import { ROUTES } from '../app/router/routes'
import { ApiError } from '../lib/api/client'
import {
  sendChatMessage,
  type ChatHistoryItem,
} from '../lib/api/chat'
import { getAiCredentialStatus } from '../lib/api/settings'
import './ChatPage.css'

type ThreadMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
}

type GateState = 'checking' | 'gated' | 'ready' | 'error'

/**
 * Authenticated chat screen for habit/calendar draft assistance.
 */
export function ChatPage() {
  const composerId = useId()
  const threadEndRef = useRef<HTMLDivElement>(null)
  const [gate, setGate] = useState<GateState>('checking')
  const [gateError, setGateError] = useState<string | null>(null)
  const [messages, setMessages] = useState<ThreadMessage[]>([])
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [sendError, setSendError] = useState<string | null>(null)
  const [sendErrorCode, setSendErrorCode] = useState<string | undefined>()

  useEffect(() => {
    let cancelled = false

    const run = async () => {
      setGate('checking')
      setGateError(null)
      try {
        const status = await getAiCredentialStatus()
        if (cancelled) {
          return
        }
        setGate(status.configured ? 'ready' : 'gated')
      } catch (err) {
        if (cancelled) {
          return
        }
        setGate('error')
        setGateError(
          err instanceof ApiError
            ? err.message
            : 'Unable to check AI credential status.',
        )
      }
    }

    void run()
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    threadEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, sending])

  const handleSend = async () => {
    const trimmed = draft.trim()
    if (!trimmed || sending || gate !== 'ready') {
      return
    }

    const history: ChatHistoryItem[] = messages.map(({ role, content }) => ({
      role,
      content,
    }))

    const userMessage: ThreadMessage = {
      id: crypto.randomUUID(),
      role: 'user',
      content: trimmed,
    }

    setMessages((prev) => [...prev, userMessage])
    setDraft('')
    setSending(true)
    setSendError(null)
    setSendErrorCode(undefined)

    try {
      const { reply } = await sendChatMessage({
        message: trimmed,
        history: history.length > 0 ? history : undefined,
      })
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          content: reply,
        },
      ])
    } catch (err) {
      if (err instanceof ApiError) {
        setSendError(err.message)
        setSendErrorCode(err.code)
      } else {
        setSendError('Unable to send message.')
        setSendErrorCode(undefined)
      }
    } finally {
      setSending(false)
    }
  }

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    void handleSend()
  }

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      void handleSend()
    }
  }

  return (
    <div className="chat">
      <header className="chat__header">
        <h1 className="font-display">Chat</h1>
        <p className="chat__lede">
          Ask Persistant for habit or calendar drafts. Conversations stay in
          this session only.
        </p>
      </header>

      {gate === 'checking' ? (
        <div className="chat__panel chat__panel--status" role="status">
          <p className="chat__muted">Checking…</p>
        </div>
      ) : null}

      {gate === 'error' ? (
        <div className="chat__panel chat__panel--status" role="alert">
          <p className="chat__error">{gateError}</p>
        </div>
      ) : null}

      {gate === 'gated' ? (
        <div className="chat__panel chat__panel--gate">
          <h2>AI API key required</h2>
          <p className="chat__muted">
            Add an encrypted AI provider key in Settings before you can chat.
            Your key is never shown in plaintext after you save it.
          </p>
          <Link className="chat__button chat__button--primary" to={ROUTES.settings}>
            Open Settings
          </Link>
        </div>
      ) : null}

      {gate === 'ready' ? (
        <div className="chat__panel chat__panel--thread">
          <div className="chat__thread" aria-live="polite" aria-relevant="additions">
            {messages.length === 0 && !sending ? (
              <p className="chat__welcome">
                Say hello or ask for a habit streak idea, study plan draft, or
                calendar nudge. Messages clear when you refresh.
              </p>
            ) : null}

            <ul className="chat__messages">
              {messages.map((message) => (
                <li
                  key={message.id}
                  className={`chat__bubble chat__bubble--${message.role}`}
                >
                  <span className="chat__bubble-role">
                    {message.role === 'user' ? 'You' : 'Persistant'}
                  </span>
                  <p className="chat__bubble-text">{message.content}</p>
                </li>
              ))}
            </ul>

            {sending ? (
              <p className="chat__muted chat__thinking" role="status">
                Thinking…
              </p>
            ) : null}

            <div ref={threadEndRef} />
          </div>

          {sendError ? (
            <p className="chat__error" role="alert">
              {sendError}
              {sendErrorCode === 'AI_KEY_REQUIRED' ? (
                <>
                  {' '}
                  <Link className="chat__inline-link" to={ROUTES.settings}>
                    Open Settings
                  </Link>
                </>
              ) : null}
            </p>
          ) : null}

          <form className="chat__composer" onSubmit={handleSubmit}>
            <label className="visually-hidden" htmlFor={composerId}>
              Message
            </label>
            <textarea
              id={composerId}
              className="chat__textarea"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Write a message…"
              rows={2}
              maxLength={4000}
              disabled={sending}
              aria-disabled={sending}
            />
            <button
              type="submit"
              className="chat__button chat__button--primary"
              disabled={sending || !draft.trim()}
              aria-label="Send message"
            >
              {sending ? 'Sending…' : 'Send'}
            </button>
          </form>
        </div>
      ) : null}
    </div>
  )
}
