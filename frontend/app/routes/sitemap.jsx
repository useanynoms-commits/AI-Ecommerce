const API_URL = (typeof process !== 'undefined' && (process.env.API_URL || process.env.VITE_API_URL)) || import.meta.env.VITE_API_URL || 'http://localhost:8000'

function xml(value) {
  return String(value).replace(/[<>&"']/g, (char) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;', "'": '&apos;' })[char])
}

export async function loader({ request }) {
  const origin = new URL(request.url).origin
  let products = []
  try {
    const response = await fetch(new URL('/api/products?limit=1000', API_URL), { headers: { Accept: 'application/json' } })
    if (response.ok) products = await response.json()
  } catch { /* the public storefront remains available if the catalog API is offline */ }
  const urls = [
    `<url><loc>${xml(new URL('/', origin))}</loc><changefreq>daily</changefreq><priority>1.0</priority></url>`,
    ...products.map((product) => `<url><loc>${xml(new URL(`/product/${encodeURIComponent(product.id)}`, origin))}</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>`),
  ]
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls.join('')}</urlset>`, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8', 'Cache-Control': 'public, max-age=300, stale-while-revalidate=3600' },
  })
}

