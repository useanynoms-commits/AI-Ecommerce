import ProtectedRoute from '../../src/components/ProtectedRoute'
import AdminLayout from '../../src/pages/admin/AdminLayout'
export default function AdminRoute() { return <ProtectedRoute roles={['admin', 'seller']}><AdminLayout /></ProtectedRoute> }
