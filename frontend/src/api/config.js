// Keep browser requests and server-rendered loaders pointed at the same API.
// API_URL is read by the Netlify/server runtime; VITE_API_URL is embedded in
// the browser bundle. The localhost fallback keeps the local production build usable.
const configuredApiUrl =
  (typeof process !== 'undefined' && (process.env.API_URL || process.env.VITE_API_URL)) ||
  import.meta.env.VITE_API_URL

export const API_URL = (configuredApiUrl || 'http://localhost:8000').replace(/\/+$/, '')
