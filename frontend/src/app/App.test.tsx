/**
 * Smoke test: unsigned users land on the sign-in gate.
 */

import { render, screen } from '@testing-library/react'
import { describe, expect, it, beforeEach } from 'vitest'
import App from '../App'
import { clearSessionToken } from '../lib/auth/session'

describe('App shell gate', () => {
  beforeEach(() => {
    clearSessionToken()
    localStorage.clear()
  })

  it('shows the Persistant sign-in gate when unsigned', () => {
    render(<App />)
    expect(
      screen.getByRole('heading', { name: 'Persistant' }),
    ).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Sign in' })).toBeInTheDocument()
  })
})
