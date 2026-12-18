import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import { api } from '../api/client'
import { formatPrice, errorMessage } from '../lib/format'
import { useAuthStore } from '../store/auth'
import { useCartStore } from '../store/cart'
import { pushRecentlyViewed } from '../lib/recentlyViewed'
import ProductRow from '../components/ProductRow'
import { ProductDetailSkeleton, Skeleton } from '../components/Skeleton'
import { useSsrData } from '../lib/ssr-data'

export default function ProductDetail() {
  const { id } = useParams()
  const initial = useSsrData()?.product
  const [product, setProduct] = useState(initial?.product || null)
  const [productError, setProductError] = useState(false)
  const [avg, setAvg] = useState(initial?.average || { average: 0, count: 0 })
  const [comments, setComments] = useState(initial?.comments || [])
  const [imageFailed, setImageFailed] = useState(null)
  const [loadedImage, setLoadedImage] = useState(null)
  const [newComment, setNewComment] = useState('')
  const [rating, setRating] = useState(5)
  const [qty, setQty] = useState(1)
  const [adding, setAdding] = useState(false)
  const { isAuthed } = useAuthStore()
  const addToCart = useCartStore((s) => s.add)
  const fetchCart = useCartStore((s) => s.fetch)
  const cartQuantity = useCartStore((s) => s.items
    .filter((item) => item.product_id === Number(id))
    .reduce((total, item) => total + item.quantity, 0))

  const refreshProduct = () => api.get(`/api/products/${id}`).then((r) => {
    setProduct(r.data)
    setProductError(false)
    setQty((current) => Math.min(current, Math.max(1, r.data.stock || 1)))
    return r.data
  })
  const refresh = () => {
    refreshProduct().catch(() => setProductError(true))
    api.get(`/api/ratings/product/${id}/average`).then((r) => setAvg(r.data)).catch(() => {})
    api.get(`/api/comments/product/${id}`).then((r) => setComments(r.data)).catch(() => {})
  }
  useEffect(() => {
    const controller = new AbortController()
    const options = { signal: controller.signal }
    setProductError(false)
    api.get(`/api/products/${id}`, options).then(({ data }) => {
      if (controller.signal.aborted) return
      setProduct(data)
      setQty((current) => Math.min(current, Math.max(1, data.stock || 1)))
    }).catch(() => { if (!controller.signal.aborted) setProductError(true) })
    api.get(`/api/ratings/product/${id}/average`, options).then(({ data }) => {
      if (!controller.signal.aborted) setAvg(data)
    }).catch(() => {})
    api.get(`/api/comments/product/${id}`, options).then(({ data }) => {
      if (!controller.signal.aborted) setComments(data)
    }).catch(() => {})
    return () => controller.abort()
  }, [id])
  useEffect(() => { pushRecentlyViewed(id) }, [id])

  const inStock = product && product.stock > 0
  const remainingForCustomer = Math.max(0, (product?.stock || 0) - cartQuantity)
  const canAddToCart = inStock && remainingForCustomer > 0
  const maxQty = remainingForCustomer || 1

  const onAddToCart = async () => {
    if (!canAddToCart || adding) return
    setAdding(true)
    try {
      await addToCart(Number(id), qty, product)
      toast.success('Added to cart')
    } catch (e) {
      if (e?.response?.status === 409) {
        await Promise.all([refreshProduct().catch(() => {}), fetchCart().catch(() => {})])
      }
      toast.error(errorMessage(e))
    } finally { setAdding(false) }
  }

  const onAddToWishlist = async () => {
    try {
      await api.post('/api/wishlist', { product_id: Number(id) })
      toast.success('Added to wishlist')
    } catch (e) { toast.error(errorMessage(e)) }
  }

  const submitRating = async () => {
    try { await api.post('/api/ratings', { product_id: Number(id), rating }); toast.success('Rating saved'); refresh() }
    catch (e) { toast.error(errorMessage(e)) }
  }

  const submitComment = async (e) => {
    e.preventDefault()
    if (!newComment.trim()) return
    try { await api.post('/api/comments', { product_id: Number(id), comment: newComment }); setNewComment(''); refresh() }
    catch (e) { toast.error(errorMessage(e)) }
  }

  const currentProduct = product && String(product.id) === String(id)
  if (!currentProduct && productError) return <div role="alert">Could not load this product. <button className="btn-secondary" onClick={refresh}>Retry</button></div>
  if (!currentProduct) return <ProductDetailSkeleton />

  const structuredData = {
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: product.name,
    description: product.description || '',
    image: product.image_url ? [product.image_url] : undefined,
    offers: { '@type': 'Offer', priceCurrency: 'INR', price: Number(product.price) || 0, availability: inStock ? 'https://schema.org/InStock' : 'https://schema.org/OutOfStock' },
  }

  return (
    <div className="product-detail-page animate-fade-in">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData).replace(/</g, '\\u003c') }} />
      <nav className="breadcrumb" aria-label="Breadcrumb"><Link to="/">Home</Link><span>/</span><Link to="/search">Shop</Link><span>/</span><span aria-current="page">{product.name}</span></nav>
      <div className="product-detail__layout grid grid-cols-1 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,.95fr)] gap-6 lg:gap-10">
        <div className="product-detail__image card aspect-square w-full min-w-0 overflow-hidden bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center">
          {product.image_url && product.image_url !== imageFailed ? (
            <>
              {loadedImage !== product.image_url && <Skeleton className="detail-image-skeleton" />}
              <img src={product.image_url} alt={product.name} className="w-full h-full object-cover" onLoad={() => setLoadedImage(product.image_url)} onError={() => setImageFailed(product.image_url)} />
            </>
          ) : (
            <span className="product-detail__image-fallback" aria-hidden="true">{product.name?.trim()?.charAt(0)?.toLowerCase() || 'e'}</span>
          )}
        </div>
        <div className="product-detail__info min-w-0">
          {product.is_featured && (
            <span className="badge mb-2 inline-block">Picked for you</span>
          )}
          <h1 className="text-3xl md:text-4xl font-bold">{product.name}</h1>
          <div className="mt-2 flex items-center gap-2 text-slate-500 text-sm">
            <span className="text-slate-700">{'★'.repeat(Math.round(avg.average))}{'☆'.repeat(5 - Math.round(avg.average))}</span>
            <span>{avg.average.toFixed?.(1) || avg.average} ({avg.count} reviews)</span>
          </div>
          <p className="mt-4 text-slate-700 leading-relaxed">{product.description || 'No description.'}</p>

          <div className="mt-6 flex items-baseline gap-3">
            <span className="product-detail__price text-4xl font-bold text-brand-600">{formatPrice(product.price)}</span>
            <span className={inStock ? (product.stock < 5 ? 'badge-warning' : 'badge-success') : 'badge-danger'}>
              {inStock ? (product.stock < 5 ? `Only ${product.stock} left!` : `${product.stock} in stock`) : 'Out of stock'}
            </span>
          </div>

          {canAddToCart && (
            <div className="product-detail__buy mt-6 flex items-center gap-3">
              <div className="flex items-center bg-slate-100 rounded-lg">
                <button type="button" onClick={() => setQty((q) => Math.max(1, q - 1))} className="w-10 h-10 hover:bg-slate-200 rounded-l-lg text-lg">−</button>
                <span className="w-12 text-center font-medium">{qty}</span>
                <button type="button" onClick={() => setQty((q) => Math.min(maxQty, q + 1))} disabled={qty >= maxQty} className="w-10 h-10 hover:bg-slate-200 rounded-r-lg text-lg disabled:opacity-30">+</button>
              </div>
              <button className="btn-gradient flex-1" disabled={adding} onClick={onAddToCart}>
                {adding ? 'Adding…' : 'Add to bag'}
              </button>
              <button className="btn-secondary" onClick={onAddToWishlist} aria-label="Add to wishlist">♡</button>
            </div>
          )}
          {!canAddToCart && (
            <div className="mt-6">
              <button disabled className="btn w-full bg-slate-200 text-slate-500 cursor-not-allowed">
                {!inStock ? 'Out of stock' : 'All available units are in your cart'}
              </button>
            </div>
          )}

          {isAuthed() && (
            <div className="mt-8 card p-4">
              <h3 className="font-semibold mb-2">Rate this product</h3>
              <div className="flex items-center gap-1">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button key={n} onClick={() => setRating(n)} className={`text-3xl transition ${n <= rating ? 'text-slate-800' : 'text-slate-300 hover:text-slate-500'}`} aria-label={`Rate ${n} out of 5`}>★</button>
                ))}
                <button className="btn-primary ml-3" onClick={submitRating}>Submit</button>
              </div>
            </div>
          )}

          <div className="mt-8">
            <h3 className="font-semibold mb-3">Reviews ({comments.length})</h3>
            {isAuthed() && (
              <form onSubmit={submitComment} className="flex gap-2 mb-4">
                <input className="input flex-1" placeholder="Share your thoughts…" value={newComment} onChange={(e) => setNewComment(e.target.value)} />
                <button className="btn-primary">Post</button>
              </form>
            )}
            {comments.length === 0 ? (
              <p className="text-sm text-slate-500">No reviews yet. Be the first!</p>
            ) : (
              <ul className="space-y-2">
                {comments.map((c) => (
                  <li key={c.id} className="card p-3 text-sm">
                    <div className="text-slate-400 text-xs mb-1">👤 User #{c.user_id}</div>
                    {c.comment}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </div>

      <div className="mt-12">
        <ProductRow title="Related products" subtitle="Similar items via AI" url={`/api/ai/related/${id}`} params={{ limit: 6 }} />
      </div>
    </div>
  )
}
