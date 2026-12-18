export function filterProducts(products, { minPrice = '', maxPrice = '', sort = 'relevance' } = {}) {
  const min = minPrice === '' ? null : Number(minPrice)
  const max = maxPrice === '' ? null : Number(maxPrice)
  const filtered = products.filter((product) => {
    const price = Number(product.price)
    return (min === null || price >= min) && (max === null || price <= max)
  })
  if (sort === 'price-asc') return filtered.sort((a, b) => Number(a.price) - Number(b.price))
  if (sort === 'price-desc') return filtered.sort((a, b) => Number(b.price) - Number(a.price))
  if (sort === 'name-asc') return filtered.sort((a, b) => a.name.localeCompare(b.name))
  return filtered
}
