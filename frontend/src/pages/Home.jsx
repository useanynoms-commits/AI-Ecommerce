import { useEffect, useState } from 'react'
import { api } from '../api/client'
import ProductCard from '../components/ProductCard'
import FeaturedCarousel from '../components/FeaturedCarousel'
import ProductRow from '../components/ProductRow'
import CouponStrip from '../components/CouponStrip'
import ProductFilters from '../components/ProductFilters'
import { HomeSkeleton, ProductSkeletons } from '../components/Skeleton'
import { getRecentlyViewed } from '../lib/recentlyViewed'
import { filterProducts } from '../lib/filterProducts'
import { useSsrData } from '../lib/ssr-data'

export default function Home() {
  const initial = useSsrData()?.home
  const [products, setProducts] = useState(initial?.products || [])
  const [categories, setCategories] = useState(initial?.categories || [])
  const [activeCat, setActiveCat] = useState(null)
  const [loading, setLoading] = useState(!initial?.products)
  const [hasLoaded, setHasLoaded] = useState(Boolean(initial?.products))
  const [recent, setRecent] = useState([])
  const [coupons, setCoupons] = useState(initial?.coupons || [])
  const [minPrice, setMinPrice] = useState('')
  const [maxPrice, setMaxPrice] = useState('')
  const [sort, setSort] = useState('relevance')
  const visibleProducts = filterProducts(products, { minPrice, maxPrice, sort })
  useEffect(() => {
    if (initial?.coupons) return
    api.get('/api/coupons/available').then((r) => setCoupons(r.data)).catch(() => {})
  }, [])

  useEffect(() => {
    if (initial?.categories) return
    api.get('/api/categories').then((r) => setCategories(r.data)).catch(() => {})
  }, [])

  useEffect(() => {
    if (initial?.products && activeCat === null) {
      setProducts(initial.products)
      setLoading(false)
      setHasLoaded(true)
      return
    }
    setLoading(true)
    const controller = new AbortController()
    const params = activeCat ? { category: activeCat } : {}
    api.get('/api/products', { params, signal: controller.signal })
      .then((r) => setProducts(r.data))
      .catch(() => { if (!controller.signal.aborted) setProducts([]) })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
          setHasLoaded(true)
        }
      })
    return () => controller.abort()
  }, [activeCat])

  useEffect(() => {
    const ids = getRecentlyViewed()
    if (ids.length === 0) return
    Promise.all(ids.slice(0, 8).map((id) => api.get(`/api/products/${id}`).then((r) => r.data).catch(() => null)))
      .then((arr) => setRecent(arr.filter(Boolean)))
  }, [])

  if (loading && !hasLoaded) return <HomeSkeleton />

  return (
    <div className="home-page">
      <CouponStrip coupons={coupons} />
      <FeaturedCarousel initialItems={initial?.featured} />

      <ProductRow
        title="Popular with shoppers"
        subtitle="Items many shoppers are exploring"
        url="/api/ai/recommendations"
        params={{ limit: 8 }}
      />

      {recent.length > 0 && (
        <ProductRow title="Recently viewed" subtitle="Pick up where you left off" products={recent} />
      )}

      <section className="category-section">
        <div className="section-heading"><div><h2>Shop by category</h2><p className="section-guidance">Choose a category to narrow the collection.</p></div></div>
        <div className="category-list">
          <button
            onClick={() => setActiveCat(null)}
            className={`chip ${activeCat === null ? 'bg-brand-600 text-white border-brand-600' : 'bg-white border-slate-300 hover:border-brand-300'}`}
          >All products</button>
          {categories.map((c) => (
            <button
              key={c.id}
              onClick={() => setActiveCat(c.id)}
              className={`chip ${activeCat === c.id ? 'bg-brand-600 text-white border-brand-600' : 'bg-white border-slate-300 hover:border-brand-300'}`}
            >{c.name}</button>
          ))}
        </div>
      </section>

      <section className="catalog-section">
        <div className="section-heading section-heading--catalog"><div><h2>{activeCat ? 'Products in this category' : 'Shop all products'}</h2></div><span>{visibleProducts.length ? `${visibleProducts.length} products` : ''}</span></div>
      <ProductFilters minPrice={minPrice} maxPrice={maxPrice} sort={sort} onMinPrice={setMinPrice} onMaxPrice={setMaxPrice} onSort={setSort} />
      {loading ? (
        <ProductSkeletons count={8} />
      ) : visibleProducts.length === 0 ? (
        <div className="text-center py-20 card">
          <p className="text-slate-500">No products match these filters. Adjust the price range to see more.</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {visibleProducts.map((p) => <ProductCard key={p.id} p={p} />)}
        </div>
      )}
      </section>
    </div>
  )
}
