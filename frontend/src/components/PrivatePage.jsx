import ProtectedRoute from './ProtectedRoute'

export default function PrivatePage({ Page }) {
  return <ProtectedRoute><Page /></ProtectedRoute>
}
