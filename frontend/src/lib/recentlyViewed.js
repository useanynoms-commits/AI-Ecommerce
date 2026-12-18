const STORAGE_KEY = 'shopwave_recently_viewed'
const MAX_ITEMS = 12

export function getRecentlyViewed() {
  try {
    const value = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    return Array.isArray(value) ? value : []
  } catch {
    return []
  }
}

export function pushRecentlyViewed(id) {
  if (id == null) return
  const ids = getRecentlyViewed().filter((item) => String(item) !== String(id))
  ids.unshift(id)
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(ids.slice(0, MAX_ITEMS)))
  } catch {
  }
}
