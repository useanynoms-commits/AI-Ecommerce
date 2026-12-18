import { ArrowUpRight, ShoppingBag, Sparkles } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import toast from 'react-hot-toast'
import { errorMessage, formatPrice } from '../lib/format'
import { useCartStore } from '../store/cart'
import { api } from '../api/client'
import { Skeleton } from './Skeleton'

export default function ProductCard({ p }) {
  const [failedImage, setFailedImage] = useState(null)
  const [loadedImage, setLoadedImage] = useState(null)
  const [adding, setAdding] = useState(false)
  const [stock, setStock] = useState(p.stock)
  useEffect(() => setStock(p.stock), [p.stock])
  const inStock = stock > 0
  const cartQuantity = useCartStore((s) => s.items
    .filter((item) => item.product_id === Number(p.id))
    .reduce((total, item) => total + item.quantity, 0))
  const remainingForCustomer = Math.max(0, stock - cartQuantity)
  const canAdd = inStock && remainingForCustomer > 0
  const addToCart = useCartStore((s) => s.add)
  const fetchCart = useCartStore((s) => s.fetch)

  const handleAddToBag = async () => {
    if (!canAdd || adding) return

    setAdding(true)
    try {
      await addToCart(Number(p.id), 1, p)
      toast.success('Added to your bag')
    } catch (error) {
      if (error?.response?.status === 409) {
        api.get(`/api/products/${p.id}`).then((response) => setStock(response.data.stock)).catch(() => {})
        fetchCart().catch(() => {})
      }
      toast.error(errorMessage(error))
    } finally {
      setAdding(false)
    }
  }

  return (
    <article className="product-card">
      <Link to={`/product/${p.id}`} prefetch="intent" className="product-card__image-link" aria-label={`View ${p.name}`}>
        {p.is_featured && <span className="product-card__flag"><Sparkles size={12} /> Picked for you</span>}
        {!inStock && <span className="product-card__stock product-card__stock--empty">Sold out</span>}
        <div className="product-card__image">
          {p.image_url && failedImage !== p.image_url ? <>
            {loadedImage !== p.image_url && <Skeleton className="product-image-skeleton" />}
            <img src={p.image_url} alt={p.name} loading="lazy" decoding="async" onLoad={() => setLoadedImage(p.image_url)} onError={() => setFailedImage(p.image_url)} />
          </> : <div className="product-card__placeholder" aria-hidden="true"><span>{p.name?.trim()?.charAt(0)?.toLowerCase() || 'e'}</span></div>}
          <span className="product-card__arrow" aria-hidden="true"><ArrowUpRight size={17} /></span>
        </div>
      </Link>
      <div className="product-card__details">
        <div className="product-card__name-row">
          <Link to={`/product/${p.id}`} className="product-card__name">{p.name}</Link>
          <span className="product-card__price">{formatPrice(p.price)}</span>
        </div>
        <p className="product-card__description">{p.description || 'A considered essential for everyday.'}</p>
        <div className="product-card__actions">
          <span className={`product-card__stock${canAdd ? '' : ' product-card__stock--empty'}`}>{!inStock ? 'Currently unavailable' : canAdd ? 'Ready to ship' : 'All available units are in your bag'}</span>
          <button
            type="button"
            className="product-card__add"
            onClick={handleAddToBag}
            disabled={!canAdd || adding}
            aria-label={canAdd ? `Add ${p.name} to bag` : !inStock ? `${p.name} is sold out` : `All available ${p.name} units are in your bag`}
          >
            <ShoppingBag size={14} aria-hidden="true" />
            {adding ? 'Adding…' : !inStock ? 'Sold out' : canAdd ? 'Add to bag' : 'In your bag'}
          </button>
        </div>
      </div>
    </article>
  )
}
