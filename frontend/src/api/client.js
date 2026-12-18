import axios from 'axios'
import { useAuthStore } from '../store/auth'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({ baseURL: API_URL })

// Stable per-browser session id for anonymous tracking (search history, views, recs)
const SESSION_HEADER = 'X-Session-Id'
const SESSION_STORAGE_KEY = 'shopwave_anon_session_id'
const WINDOW_NAME_SESSION_PREFIX = 'ecommerce-anon-session:'
let volatileAnonSessionId = null

function createAnonSessionId() {
  return globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}-${Math.random().toString(36).slice(2)}`
}

function readWindowSessionId() {
  try {
    const windowName = window.name
    if (typeof windowName !== 'string' || !windowName.startsWith(WINDOW_NAME_SESSION_PREFIX)) return null
    const sessionId = windowName.slice(WINDOW_NAME_SESSION_PREFIX.length)
    return /^[A-Za-z0-9_-]{16,128}$/.test(sessionId) ? sessionId : null
  } catch {
    return null
  }
}

function writeWindowSessionId(sessionId) {
  try {
    if (!window.name || window.name.startsWith(WINDOW_NAME_SESSION_PREFIX)) {
      window.name = `${WINDOW_NAME_SESSION_PREFIX}${sessionId}`
    }
  } catch {
    // window.name can be restricted by embedded browsers; in-memory still covers SPA navigation.
  }
}

function getOrCreateAnonSession() {
  // Never share a process-wide fallback during server-side rendering.
  if (typeof window === 'undefined') return null

  if (volatileAnonSessionId) return volatileAnonSessionId

  const windowSessionId = readWindowSessionId()
  if (windowSessionId) {
    volatileAnonSessionId = windowSessionId
    return windowSessionId
  }

  try {
    const storage = window.localStorage
    if (!storage) throw new Error('localStorage unavailable')
    let sid = storage.getItem(SESSION_STORAGE_KEY)
    if (!sid) {
      sid = createAnonSessionId()
      storage.setItem(SESSION_STORAGE_KEY, sid)
    }
    volatileAnonSessionId = sid
    return sid
  } catch {
    // Preserve the same browser-tab session across document reloads where possible.
    volatileAnonSessionId = createAnonSessionId()
    writeWindowSessionId(volatileAnonSessionId)
    return volatileAnonSessionId
  }
}

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  const sid = getOrCreateAnonSession()
  if (sid) config.headers[SESSION_HEADER] = sid
  return config
})

let refreshing = null

api.interceptors.response.use(
  (r) => r,
  async (error) => {
    const original = error.config
    const status = error?.response?.status
    const refreshToken = useAuthStore.getState().refreshToken

    if (status === 401 && !original._retry && refreshToken) {
      original._retry = true
      try {
        refreshing =
          refreshing ||
          axios.post(`${API_URL}/api/auth/refresh`, { token: refreshToken })
        const { data } = await refreshing
        refreshing = null
        useAuthStore.getState().setAccessToken(data.access_token)
        original.headers.Authorization = `Bearer ${data.access_token}`
        return api(original)
      } catch (e) {
        refreshing = null
        useAuthStore.getState().logout()
      }
    }
    return Promise.reject(error)
  }
)

export { API_URL }
