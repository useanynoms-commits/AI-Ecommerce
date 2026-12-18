import { Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'

export default function NotFound() {
  return (
    <section className="route-error">
      <p>Page not found</p>
      <h1>That page seems to have moved.</h1>
      <p>The address may be incorrect, or the page is no longer here.</p>
      <Link to="/" className="btn-primary"><ArrowLeft size={16} /> Back to the shop</Link>
    </section>
  )
}
