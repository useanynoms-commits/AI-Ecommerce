import { useEffect, useState } from 'react'
import { ArrowRight, ArrowUpRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { formatPrice } from '../lib/format'
import { Skeleton } from './Skeleton'

export default function FeaturedCarousel({ initialItems }) {
  const [items, setItems] = useState(initialItems || [])
  const [idx, setIdx] = useState(0)
  const [failedImages, setFailedImages] = useState({})
  const [loading, setLoading] = useState(!initialItems)

  useEffect(() => {
    if (initialItems) return
    api.get('/api/products', { params: { featured: true, limit: 6 } }).then((r) => setItems(r.data)).catch(() => {}).finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (items.length < 2) return
    const timer = setInterval(() => setIdx((i) => (i + 1) % items.length), 6500)
    return () => clearInterval(timer)
  }, [items])

  if (loading) return <section className="feature-card" role="status" aria-label="Loading featured product"><div className="skeleton-detail-copy"><Skeleton className="skeleton-line" /><Skeleton className="skeleton-line skeleton-line--short" /><Skeleton className="skeleton-line skeleton-line--button" /></div><Skeleton className="skeleton-detail-image" /></section>
  if (!items.length) return null
  const product = items[idx]

  return (
    <section className="feature-card" aria-label="Featured product">
      <div className="feature-card__copy">
        <h2>{product.name}</h2>
        <p className="feature-card__description">{product.description || 'A featured item from our collection.'}</p>
        <div className="feature-card__buy"><span>{formatPrice(product.price)}</span><Link to={`/product/${product.id}`} className="btn-primary">View product <ArrowRight size={16} /></Link></div>
        {items.length > 1 && <div className="feature-card__pagination" aria-label="Featured products">
          {items.map((item, index) => <button key={item.id} type="button" className={index === idx ? 'is-current' : ''} onClick={() => setIdx(index)} aria-label={`Show featured product ${index + 1}`} aria-current={index === idx ? 'true' : undefined} />)}
        </div>}
      </div>
      <Link to={`/product/${product.id}`} className="feature-card__visual" aria-label={`View ${product.name}`}>
        {product.image_url && !failedImages[product.id] ? <img src={product.image_url} alt={product.name} fetchPriority="high" onError={() => setFailedImages((failed) => ({ ...failed, [product.id]: true }))} /> : <span className="feature-card__monogram">{product.name?.trim()?.charAt(0)?.toLowerCase() || 'e'}</span>}
        <span className="feature-card__visual-label">View details <ArrowUpRight size={15} /></span>
      </Link>
      <span className="feature-card__orb" aria-hidden="true" />
    </section>
  )
}
