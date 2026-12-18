import { Outlet, useLoaderData } from 'react-router'
import { SsrDataProvider } from '../../src/lib/ssr-data'

const API_URL = (typeof process !== 'undefined' && (process.env.API_URL || process.env.VITE_API_URL)) || import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function getJson(path, fallback) {
  try {
    const response = await fetch(new URL(path, API_URL), { headers: { Accept: 'application/json' } })
    if (!response.ok) return fallback
    return await response.json()
  } catch {
    return fallback
  }
}

export async function loader({ request }) {
  const url = new URL(request.url)
  const path = url.pathname
  const canonical = new URL(path, url.origin).toString()
  if (path === '/') {
    const [products, featured, categories, coupons] = await Promise.all([
      getJson('/api/products?limit=50', []),
      getJson('/api/products?featured=true&limit=6', []),
      getJson('/api/categories', []),
      getJson('/api/coupons/available', []),
    ])
    return { kind: 'home', path, canonical, home: { products, featured, categories, coupons } }
  }
  if (path === '/search') {
    const q = url.searchParams.get('q') || ''
    const results = q ? await getJson(`/api/search/products?q=${encodeURIComponent(q)}`, []) : []
    return { kind: 'search', path, canonical: new URL('/search', url.origin).toString(), search: { q, results } }
  }
  const productMatch = path.match(/^\/product\/(\d+)\/?$/)
  if (productMatch) {
    const id = productMatch[1]
    const [product, average, comments] = await Promise.all([
      getJson(`/api/products/${id}`, null),
      getJson(`/api/ratings/product/${id}/average`, { average: 0, count: 0 }),
      getJson(`/api/comments/product/${id}`, []),
    ])
    return { kind: 'product', path, canonical, product: { product, average, comments } }
  }
  return { kind: 'page', path, canonical }
}

export function meta({ data }) {
  if (data?.kind === 'product' && data.product?.product) {
    const product = data.product.product
    const description = (product.description || `Shop ${product.name} at E-Commerce.`).slice(0, 155)
    return [
      { title: `${product.name} | E-Commerce` },
      { name: 'description', content: description },
      { property: 'og:title', content: `${product.name} | E-Commerce` },
      { property: 'og:description', content: description },
      { property: 'og:type', content: 'product' },
      { property: 'og:url', content: data.canonical },
      { tagName: 'link', rel: 'canonical', href: data.canonical },
      ...(product.image_url ? [{ property: 'og:image', content: product.image_url }] : []),
    ]
  }
  if (data?.kind === 'search') {
    return [
      { title: data.search?.q ? `Search: ${data.search.q} | E-Commerce` : 'Search | E-Commerce' },
      { name: 'description', content: 'Search the E-Commerce collection for products that fit your everyday.' },
      { name: 'robots', content: 'noindex,follow' },
      { tagName: 'link', rel: 'canonical', href: data.canonical },
    ]
  }
  const privatePath = /^\/(admin|cart|checkout|orders|wishlist)(\/|$)/.test(data?.path || '')
  const titles = {
    '/login': 'Sign in | E-Commerce',
    '/register': 'Create an account | E-Commerce',
    '/cart': 'Your bag | E-Commerce',
    '/checkout': 'Checkout | E-Commerce',
    '/checkout/success': 'Order confirmed | E-Commerce',
    '/checkout/cancel': 'Checkout cancelled | E-Commerce',
    '/orders': 'Your orders | E-Commerce',
    '/wishlist': 'Saved items | E-Commerce',
    '/admin': 'Store studio | E-Commerce',
  }
  return [
    { title: titles[data?.path] || 'E-Commerce | Thoughtful finds for everyday life' },
    { name: 'description', content: 'Explore a carefully selected range of everyday essentials, with easy delivery and secure checkout.' },
    { property: 'og:title', content: 'E-Commerce | Thoughtful finds for everyday life' },
    { property: 'og:description', content: 'A simpler way to find the things you will use every day.' },
    { property: 'og:type', content: 'website' },
    ...(data?.canonical ? [{ property: 'og:url', content: data.canonical }, { tagName: 'link', rel: 'canonical', href: data.canonical }] : []),
    ...(privatePath ? [{ name: 'robots', content: 'noindex,nofollow' }] : []),
  ]
}

export default function SiteLayout() {
  const data = useLoaderData()
  return <SsrDataProvider value={data}><Outlet /></SsrDataProvider>
}
