import { createContext, useContext, useState, useCallback } from 'react'
import { authAPI } from '../services/api'

const Ctx = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem('user')) } catch { return null }
  })

  const persist = (data) => {
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(data.user))
    setUser(data.user)
  }

  const login    = useCallback(async (email, pw) => { const {data} = await authAPI.login(email, pw);    persist(data) }, [])
  const register = useCallback(async (name, email, pw) => { const {data} = await authAPI.register(name, email, pw); persist(data) }, [])
  const logout   = useCallback(() => { localStorage.clear(); setUser(null) }, [])

  return <Ctx.Provider value={{ user, login, register, logout }}>{children}</Ctx.Provider>
}

export const useAuth = () => useContext(Ctx)
