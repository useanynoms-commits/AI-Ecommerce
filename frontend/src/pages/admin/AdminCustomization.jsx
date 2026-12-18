import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { api } from '../../api/client'
import { applyStoreTheme, DEFAULT_STORE_THEME, THEME_FIELDS } from '../../lib/store-theme'
import { useBrand } from '../../context/BrandContext'
import { ListSkeleton } from '../../components/Skeleton'

const clamp = (value, min, max) => Math.min(max, Math.max(min, Number(value)))

function hexToHsl(hex) {
  const parts = hex.match(/[\da-f]{2}/gi)?.map((part) => parseInt(part, 16) / 255) || [0, 0, 0]
  const [r, g, b] = parts
  const max = Math.max(r, g, b), min = Math.min(r, g, b), delta = max - min
  const l = (max + min) / 2
  let h = 0, s = 0
  if (delta) {
    s = delta / (1 - Math.abs(2 * l - 1))
    if (max === r) h = 60 * (((g - b) / delta) % 6)
    else if (max === g) h = 60 * ((b - r) / delta + 2)
    else h = 60 * ((r - g) / delta + 4)
  }
  return { h: (h + 360) % 360, s: s * 100, l: l * 100 }
}

function hslToHex({ h, s, l }) {
  const hue = ((Number(h) % 360) + 360) % 360
  const saturation = clamp(s, 0, 100) / 100
  const lightness = clamp(l, 0, 100) / 100
  const chroma = (1 - Math.abs(2 * lightness - 1)) * saturation
  const x = chroma * (1 - Math.abs((hue / 60) % 2 - 1))
  const m = lightness - chroma / 2
  const rgb = hue < 60 ? [chroma, x, 0] : hue < 120 ? [x, chroma, 0] : hue < 180 ? [0, chroma, x] : hue < 240 ? [0, x, chroma] : hue < 300 ? [x, 0, chroma] : [chroma, 0, x]
  return `#${rgb.map((channel) => Math.round((channel + m) * 255).toString(16).padStart(2, '0')).join('')}`
}

const toHslMap = (colors) => Object.fromEntries(THEME_FIELDS.map(({ key }) => [key, hexToHsl(colors[key])]))

export default function AdminCustomization() {
  const brand = useBrand()
  const [colors, setColors] = useState(DEFAULT_STORE_THEME)
  const [hsl, setHsl] = useState(() => toHslMap(DEFAULT_STORE_THEME))
  const [saved, setSaved] = useState(DEFAULT_STORE_THEME)
  const [savedHsl, setSavedHsl] = useState(() => toHslMap(DEFAULT_STORE_THEME))
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get('/api/theme').then(({ data }) => {
      const next = { ...DEFAULT_STORE_THEME, ...data.colors }
      const nextHsl = toHslMap(next)
      setColors(next); setSaved(next); setHsl(nextHsl); setSavedHsl(nextHsl); applyStoreTheme(next)
    }).catch(() => toast.error('Could not load saved appearance settings.')).finally(() => setLoading(false))
  }, [])

  const update = (key, channel, value) => {
    const nextHsl = { ...hsl[key], [channel]: Number(value) }
    // Neutral colors have no visible hue; add a restrained tint when hue is changed.
    if (channel === 'h') {
      if (nextHsl.s < 3) nextHsl.s = 28
      if (nextHsl.l > 98) nextHsl.l = 94
      else if (nextHsl.l < 2) nextHsl.l = 6
    }
    const next = { ...colors, [key]: hslToHex(nextHsl) }
    setHsl((current) => ({ ...current, [key]: nextHsl }))
    setColors(next)
    applyStoreTheme(next)
  }

  const save = async () => {
    setSaving(true)
    try {
      const { data } = await api.put('/api/theme', { colors })
      const next = { ...DEFAULT_STORE_THEME, ...data.colors }
      const nextHsl = toHslMap(next)
      setColors(next); setSaved(next); setHsl(nextHsl); setSavedHsl(nextHsl); applyStoreTheme(next); toast.success('Store appearance saved.')
    } catch (error) { toast.error(error?.response?.data?.detail || 'Could not save appearance settings.') }
    finally { setSaving(false) }
  }

  const reset = () => {
    const nextHsl = toHslMap(DEFAULT_STORE_THEME)
    setColors(DEFAULT_STORE_THEME); setHsl(nextHsl); applyStoreTheme(DEFAULT_STORE_THEME)
  }
  const cancel = () => { setColors(saved); setHsl(savedHsl); applyStoreTheme(saved) }

  return <div className="appearance-page">
    <header className="appearance-heading">
      <div><p className="appearance-kicker">Store settings</p><h1>Store appearance</h1><p>Adjust color, see the live preview, then save your changes.</p></div>
      <div className="appearance-actions"><button className="btn-secondary" type="button" onClick={cancel} disabled={saving}>Discard changes</button><button className="btn-primary" type="button" onClick={save} disabled={loading || saving}>{saving ? 'Saving…' : 'Save appearance'}</button></div>
    </header>
    {loading ? <ListSkeleton /> : <>
      <div className="appearance-preview"><div className="appearance-preview__bar"><span className="appearance-preview__brand">{brand.logo_data_url ? <img src={brand.logo_data_url} alt="" /> : brand.name}</span><span>Discover　 Shop all　 Bag</span></div><div className="appearance-preview__body"><div><h2>Make everyday easier.</h2><p>Clear choices, considered essentials.</p><button type="button">Explore the collection　→</button></div><div className="appearance-preview__glass">A soft glass surface</div></div></div>
      <div className="appearance-grid">{THEME_FIELDS.map(({ key, label, help }) => {
        const color = hsl[key]
        return <section className="appearance-control" key={key}>
          <div className="appearance-control__head"><div><h2>{label}</h2><p>{help}</p></div><span className="appearance-swatch" style={{ backgroundColor: colors[key] }} aria-label={`${label} color ${colors[key]}`} /></div>
          <label className="appearance-slider">Hue <span>{Math.round(color.h)}°</span><input className="appearance-slider__hue" aria-label={`${label} hue`} type="range" min="0" max="359" step="1" value={Math.round(color.h) % 360} onChange={(event) => update(key, 'h', event.target.value)} /></label>
          <label className="appearance-slider">Saturation <span>{Math.round(color.s)}%</span><input className="appearance-slider__saturation" aria-label={`${label} saturation`} type="range" min="0" max="100" step="1" style={{ '--slider-hue': `${Math.round(color.h)}deg` }} value={Math.round(color.s)} onChange={(event) => update(key, 's', event.target.value)} /></label>
          <label className="appearance-slider">Lightness <span>{Math.round(color.l)}%</span><input className="appearance-slider__lightness" aria-label={`${label} lightness`} type="range" min="2" max="100" step="1" value={Math.round(color.l)} onChange={(event) => update(key, 'l', event.target.value)} /></label>
        </section>
      })}</div>
      <div className="appearance-footer"><p>Hue spans the full spectrum. Lower saturation keeps colors subtle.</p><button type="button" className="btn-ghost" onClick={reset}>Reset to the default palette</button></div>
    </>}
  </div>
}
