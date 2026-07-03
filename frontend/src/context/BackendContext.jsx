import { createContext, useContext, useState, useCallback } from 'react'
import { BACKENDS, getSelectedBackend, setSelectedBackend, setToken } from '../api/client'

const BackendContext = createContext(null)

export function BackendProvider({ children }) {
  const [backend, setBackendState] = useState(getSelectedBackend())

  const switchBackend = useCallback((key) => {
    if (!BACKENDS[key] || key === backend) return
    // Switching backends means switching databases entirely - the session
    // token from one backend is meaningless on the other, so we log out.
    setSelectedBackend(key)
    setToken(null)
    setBackendState(key)
    window.location.reload()
  }, [backend])

  return (
    <BackendContext.Provider value={{ backend, backends: BACKENDS, switchBackend }}>
      {children}
    </BackendContext.Provider>
  )
}

export function useBackend() {
  const ctx = useContext(BackendContext)
  if (!ctx) throw new Error('useBackend must be used within BackendProvider')
  return ctx
}
