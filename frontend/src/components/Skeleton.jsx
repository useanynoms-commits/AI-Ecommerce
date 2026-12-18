export function Skeleton({ className = '' }) {
  return <span className={`skeleton-block ${className}`} aria-hidden="true" />
}

export function ProductSkeletons({ count = 4, row = false }) {
  return (
    <div role="status" aria-label="Loading products" className={row ? 'product-swipe-row' : 'grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4'}>
      {Array.from({ length: count }, (_, i) => (
        <div key={i} className="product-card skeleton-product">
          <Skeleton className="skeleton-product__image" />
          <div className="skeleton-product__details">
            <Skeleton className="skeleton-line" />
            <Skeleton className="skeleton-line skeleton-line--short" />
            <Skeleton className="skeleton-line skeleton-line--button" />
          </div>
        </div>
      ))}
    </div>
  )
}

export function HomeSkeleton() {
  return (
    <div className="home-page home-skeleton" aria-busy="true" aria-label="Loading storefront">
      <div className="home-skeleton__hero" aria-hidden="true">
        <div className="home-skeleton__copy">
          <Skeleton className="skeleton-line skeleton-line--short" />
          <Skeleton className="home-skeleton__title" />
          <Skeleton className="skeleton-line" />
          <Skeleton className="skeleton-line skeleton-line--short" />
          <Skeleton className="skeleton-line skeleton-line--button" />
        </div>
        <Skeleton className="home-skeleton__visual" />
      </div>
      <section className="category-section" aria-hidden="true">
        <Skeleton className="home-skeleton__heading" />
        <div className="category-list">
          {Array.from({ length: 6 }, (_, i) => <Skeleton key={i} className="home-skeleton__chip" />)}
        </div>
      </section>
      <section className="catalog-section">
        <Skeleton className="home-skeleton__heading" />
        <ProductSkeletons count={8} />
      </section>
    </div>
  )
}

export function ListSkeleton({ count = 3 }) {
  return (
    <div role="status" aria-label="Loading items" className="space-y-3">
      {Array.from({ length: count }, (_, i) => (
        <div key={i} className="card skeleton-list-item">
          <Skeleton className="skeleton-list-item__image" />
          <div className="skeleton-list-item__lines"><Skeleton className="skeleton-line" /><Skeleton className="skeleton-line skeleton-line--short" /></div>
        </div>
      ))}
    </div>
  )
}

export function ProductDetailSkeleton() {
  return (
    <div role="status" aria-label="Loading product" className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <Skeleton className="skeleton-detail-image" />
      <div className="skeleton-detail-copy">
        <Skeleton className="skeleton-line" /><Skeleton className="skeleton-line skeleton-line--short" />
        <Skeleton className="skeleton-line" /><Skeleton className="skeleton-line" />
        <Skeleton className="skeleton-line skeleton-line--button" />
      </div>
    </div>
  )
}
