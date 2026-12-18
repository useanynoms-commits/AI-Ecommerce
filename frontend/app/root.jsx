import { Links, Meta, Outlet, Scripts, ScrollRestoration, useLoaderData } from 'react-router'
import stylesheetUrl from '../src/index.css?url'
import Navbar from '../src/components/Navbar'
import ChatWidget from '../src/components/ChatWidget'
import { Toaster } from 'react-hot-toast'
import { DEFAULT_STORE_THEME, themeVariables } from '../src/lib/store-theme'
import { BrandProvider } from '../src/context/BrandContext'
import SiteFooter from '../src/components/SiteFooter'

const API_URL = (typeof process !== 'undefined' && (process.env.API_URL || process.env.VITE_API_URL)) || import.meta.env.VITE_API_URL || 'http://localhost:8000'
const DEFAULT_BRAND = { name: 'E-Commerce', logo_data_url: null }

export async function loader() {
  try {
    const [themeResponse, brandResponse] = await Promise.all([
      fetch(new URL('/api/theme', API_URL), { headers: { Accept: 'application/json' } }),
      fetch(new URL('/api/brand', API_URL), { headers: { Accept: 'application/json' } }),
    ])
    const theme = themeResponse.ok ? { ...DEFAULT_STORE_THEME, ...(await themeResponse.json()).colors } : DEFAULT_STORE_THEME
    const brand = brandResponse.ok ? { ...DEFAULT_BRAND, ...(await brandResponse.json()) } : DEFAULT_BRAND
    return { theme, brand }
  } catch {}
  return { theme: DEFAULT_STORE_THEME, brand: DEFAULT_BRAND }
}

export const links = () => [{ rel: 'stylesheet', href: stylesheetUrl }]

export const meta = () => [
  { title: 'E-Commerce | Thoughtful finds for everyday life' },
  { name: 'description', content: 'Explore a carefully selected range of everyday essentials, with easy delivery and secure checkout.' },
  { name: 'theme-color', content: '#ffffff' },
]

export function Layout({ children }) {
  return (
    <html lang="en-IN">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="color-scheme" content="light" />
        <Meta />
        <Links />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body>
        {children}
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  )
}

export default function Root() {
  const { theme = DEFAULT_STORE_THEME, brand = DEFAULT_BRAND } = useLoaderData() || {}
  return (
    <div className="app-shell" style={themeVariables(theme)}>
      <BrandProvider initialBrand={brand}>
        <div className="app-content-source" data-glass-source>
          <Navbar />
          <main className="page-frame">
            <Outlet />
          </main>
          <SiteFooter />
        </div>
      </BrandProvider>
      <ChatWidget />
      <Toaster position="top-right" />
    </div>
  )
}

export function ErrorBoundary({ error }) {
  const message = error?.statusText || error?.message || 'Please try again in a moment.'
  return (
    <main className="route-error">
      <p>Something went wrong</p>
      <h1>We couldn’t load this page.</h1>
      <p>{message}</p>
      <a href="/" className="btn-primary">Back to the shop</a>
    </main>
  )
}
