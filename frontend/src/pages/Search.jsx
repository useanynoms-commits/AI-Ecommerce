import { useEffect, useState } from 'react'
import { Search as SearchIcon, Sparkles } from 'lucide-react'
import { api } from '../api/client'
import ProductCard from '../components/ProductCard'
import ProductFilters from '../components/ProductFilters'
import { ProductSkeletons } from '../components/Skeleton'
import { filterProducts } from '../lib/filterProducts'
import { useSsrData } from '../lib/ssr-data'

export default function Search() {
  const initial = useSsrData()?.search
  const [q, setQ] = useState(initial?.q || '')
  const [results, setResults] = useState(initial?.results || [])
  const [loading, setLoading] = useState(Boolean(initial?.q && !initial?.results))
  const [semantic, setSemantic] = useState(false)
  const [minPrice, setMinPrice] = useState('')
  const [maxPrice, setMaxPrice] = useState('')
  const [sort, setSort] = useState('relevance')
  const visibleResults = filterProducts(results, { minPrice, maxPrice, sort })

  useEffect(() => {
    if (!q.trim()) { setResults([]); setLoading(false); return }
    if (initial?.q === q && Array.isArray(initial?.results) && !semantic) { setLoading(false); return }
    setLoading(true)
    const controller = new AbortController()
    const timer = setTimeout(() => {
      const request = semantic
        ? api.post('/api/ai/semantic-search', { query: q, limit: 20 }, { signal: controller.signal })
        : api.get('/api/search/products', { params: { q }, signal: controller.signal })
      request.then((response) => { if (!controller.signal.aborted) setResults(response.data) })
        .catch(() => { if (!controller.signal.aborted) setResults([]) })
        .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    }, 260)
    return () => { clearTimeout(timer); controller.abort() }
  }, [q, semantic])

  return (
    <div className="search-page">
      <section className="search-intro">
        <h1>Find your next favourite.</h1>
        <p>Search by product name, or describe what you need.</p>
        <div className="search-controls">
          <label className="search-field">
            <SearchIcon size={19} aria-hidden="true" />
            <input autoFocus={false} type="search" value={q} onChange={(event) => setQ(event.target.value)} placeholder="What are you looking for?" aria-label="Search products" />
            {q && <button type="button" onClick={() => setQ('')} aria-label="Clear search">×</button>}
          </label>
          <label className="semantic-toggle">
            <input type="checkbox" checked={semantic} onChange={(event) => setSemantic(event.target.checked)} />
            <span className="semantic-toggle__switch" aria-hidden="true" />
            <span><Sparkles size={14} /> Describe my search</span>
          </label>
        </div>
      </section>

      <section className="search-results" aria-live="polite">
        <div className="section-heading section-heading--catalog">
          <div><h2>{q.trim() ? `Results for “${q}”` : 'What can we help you find?'}</h2></div>
          {!loading && q.trim() && <span>{visibleResults.length} {visibleResults.length === 1 ? 'result' : 'results'}</span>}
        </div>
        {q.trim() && <ProductFilters minPrice={minPrice} maxPrice={maxPrice} sort={sort} onMinPrice={setMinPrice} onMaxPrice={setMaxPrice} onSort={setSort} />}
        {!q.trim() ? (
          <div className="search-empty"><SearchIcon size={22} /><p>Enter a product name, or describe the feel, fit, or use you want.</p></div>
        ) : loading ? (
          <ProductSkeletons />
        ) : visibleResults.length === 0 ? (
          <div className="search-empty"><p>No matches yet. Try a shorter phrase or a different search.</p></div>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">{visibleResults.map((product) => <ProductCard key={product.id} p={product} />)}</div>
        )}
      </section>
    </div>
  )
}
