/**
 * Root application component.
 */

import { AppProviders } from './app/providers/AppProviders'
import { AppRouter } from './app/router/AppRouter'

/**
 * Composes providers and the route tree.
 */
function App() {
  return (
    <AppProviders>
      <AppRouter />
    </AppProviders>
  )
}

export default App
