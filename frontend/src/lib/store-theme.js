export const DEFAULT_STORE_THEME = {
  button: '#303a45',
  accent: '#687d8e',
  header: '#ffffff',
  background: '#f6f7f8',
  section: '#eef1f3',
  card: '#ffffff',
}

export const THEME_FIELDS = [
  { key: 'button', label: 'Primary buttons', help: 'Add to bag, checkout, and primary actions' },
  { key: 'accent', label: 'Links and selection', help: 'Selected filters, links, and small highlights' },
  { key: 'header', label: 'Header', help: 'Navigation and search area' },
  { key: 'background', label: 'Page background', help: 'The base color behind every page' },
  { key: 'section', label: 'Section surfaces', help: 'Hero, feature panels, and grouped content' },
  { key: 'card', label: 'Product cards', help: 'Cards and shopping panels' },
]

const CSS_NAMES = {
  button: '--theme-button', accent: '--theme-accent', header: '--theme-header',
  background: '--theme-background', section: '--theme-section', card: '--theme-card',
}

export function applyStoreTheme(colors = DEFAULT_STORE_THEME) {
  if (typeof document === 'undefined') return
  const target = document.querySelector('.app-shell') || document.documentElement
  for (const [key, cssName] of Object.entries(CSS_NAMES)) {
    const value = /^#[\da-f]{6}$/i.test(colors?.[key] || '') ? colors[key] : DEFAULT_STORE_THEME[key]
    target.style.setProperty(cssName, value)
  }
}

export function themeVariables(colors = DEFAULT_STORE_THEME) {
  return Object.fromEntries(Object.entries(CSS_NAMES).map(([key, cssName]) => [cssName, colors?.[key] || DEFAULT_STORE_THEME[key]]))
}
