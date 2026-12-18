import { ArrowUpRight, ShoppingBag, Sparkles } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import toast from 'react-hot-toast'
import { errorMessage, formatPrice } from '../lib/format'
import { useCartStore } from '../store/cart'

export default function ProductCard({ p }) {
  const [imageFailed, setImageFailed] = useState(false)
  const [adding, setAdding] = useState(false)
  const inStock = p.stock > 0
  const addToCart = useCartStore((s) => s.add)

  const handleAddToBag = async () => {
    if (!inStock || adding) return

    setAdding(true)
    try {
      await addToCart(Number(p.id), 1)
      toast.success('Added to your bag')
    } catch (error) {
      toast.error(errorMessage(error))
    } finally {
      setAdding(false)
    }
  }

  return (
    <article className="product-card">
      <Link to={`/product/${p.id}`} className="product-card__image-link" aria-label={`View ${p.name}`}>
        {p.is_featured && <span className="product-card__flag"><Sparkles size={12} /> Picked for you</span>}
        {!inStock && <span className="product-card__stock product-card__stock--empty">Sold out</span>}
        <div className="product-card__image">
          {p.image_url && !imageFailed ? <img src={p.image_url} alt={p.name} loading="lazy" decoding="async" onError={() => setImageFailed(true)} /> : <div className="product-card__placeholder" aria-hidden="true"><span>{p.name?.trim()?.charAt(0)?.toLowerCase() || 'e'}</span></div>}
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
          <span className={`product-card__stock${inStock ? '' : ' product-card__stock--empty'}`}>{inStock ? 'Ready to ship' : 'Currently unavailable'}</span>
          <button
            type="button"
            className="product-card__add"
            onClick={handleAddToBag}
            disabled={!inStock || adding}
            aria-label={inStock ? `Add ${p.name} to bag` : `${p.name} is sold out`}
          >
            <ShoppingBag size={14} aria-hidden="true" />
            {adding ? 'Adding…' : inStock ? 'Add to bag' : 'Sold out'}
          </button>
        </div>
      </div>
    </article>
  )
}
