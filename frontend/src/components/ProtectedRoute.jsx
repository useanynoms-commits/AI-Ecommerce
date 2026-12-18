import { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'

export default function ProtectedRoute({ children, roles }) {
  const { isAuthed, user } = useAuthStore()
  const [hydrated, setHydrated] = useState(false)

  useEffect(() => {
    if (useAuthStore.persist.hasHydrated()) {
      setHydrated(true)
      return
    }

    const unsubscribe = useAuthStore.persist.onFinishHydration(() => setHydrated(true))
    useAuthStore.persist.rehydrate()
    return unsubscribe
  }, [])

  // Avoid redirecting during SSR or the first client render before saved auth
  // state has been restored from storage.
  if (!hydrated) {
    return <div className="min-h-48 grid place-items-center text-sm text-slate-500" role="status" aria-live="polite">Checking your session…</div>
  }
  if (!isAuthed()) return <Navigate to="/login" replace />
  if (roles && !roles.includes(user?.role)) return <Navigate to="/" replace />
  return children
}
