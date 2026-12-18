import { SlidersHorizontal } from 'lucide-react'

export default function ProductFilters({ minPrice, maxPrice, sort, onMinPrice, onMaxPrice, onSort }) {
  return (
    <div className="product-filters" aria-label="Filter and sort products">
      <div className="product-filters__prices">
        <label><span>Min price</span><span className="product-filters__input"><b>₹</b><input type="number" min="0" inputMode="numeric" value={minPrice} onChange={(e) => onMinPrice(e.target.value)} placeholder="0" /></span></label>
        <label><span>Max price</span><span className="product-filters__input"><b>₹</b><input type="number" min="0" inputMode="numeric" value={maxPrice} onChange={(e) => onMaxPrice(e.target.value)} placeholder="Any" /></span></label>
      </div>
      <label className="product-filters__sort"><SlidersHorizontal size={15} aria-hidden="true" /><span>Sort</span>
        <select value={sort} onChange={(e) => onSort(e.target.value)} aria-label="Sort products">
          <option value="relevance">Recommended</option><option value="price-asc">Price: low to high</option><option value="price-desc">Price: high to low</option><option value="name-asc">Name: A to Z</option>
        </select>
      </label>
    </div>
  )
}
