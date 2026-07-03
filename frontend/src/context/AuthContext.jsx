import { createContext, useContext, useState, useCallback, useEffect } from 'react'
import { authApi } from '../api/endpoints'
import { getToken, setToken as persistToken } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadCurrentUser = useCallback(async () => {
    const token = getToken()
    if (!token) {
      setLoading(false)
      return
    }
    try {
      const res = await authApi.me()
      setUser(res.data.data)
    } catch {
      persistToken(null)
      setUser(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadCurrentUser()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const login = useCallback(async (email, password) => {
    setError(null)
    try {
      const res = await authApi.login(email, password)
      const { token, user: loggedInUser } = res.data.data
      persistToken(token)
      setUser(loggedInUser)
      return true
    } catch (err) {
      setError(err.message || 'Login failed')
      return false
    }
  }, [])

  const register = useCallback(async (name, email, password, role) => {
    setError(null)
    try {
      await authApi.register(name, email, password, role)
      return await login(email, password)
    } catch (err) {
      setError(err.errors ? Object.values(err.errors).flat().join(' ') : err.message || 'Registration failed')
      return false
    }
  }, [login])

  const logout = useCallback(() => {
    persistToken(null)
    setUser(null)
  }, [])

  return (
    <AuthContext.Provider value={{ user, loading, error, login, register, logout, reload: loadCurrentUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
