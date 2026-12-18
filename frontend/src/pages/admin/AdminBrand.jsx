import { useEffect, useState } from 'react'
import { ListSkeleton } from '../../components/Skeleton'
import toast from 'react-hot-toast'
import { api } from '../../api/client'

const DEFAULT = { name: 'E-Commerce', logo_data_url: null }
const LIMIT = 900 * 1024

function readFile(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result)
    reader.onerror = () => reject(new Error('Could not read this file.'))
    reader.readAsDataURL(file)
  })
}

export default function AdminBrand() {
  const [brand, setBrand] = useState(DEFAULT)
  const [saved, setSaved] = useState(DEFAULT)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get('/api/brand').then(({ data }) => { setBrand(data); setSaved(data) })
      .catch(() => toast.error('Could not load brand settings.')).finally(() => setLoading(false))
  }, [])

  const chooseLogo = async (event) => {
    const file = event.target.files?.[0]
    event.target.value = ''
    if (!file) return
    const extension = file.name.split('.').pop()?.toLowerCase()
    const mimeByExtension = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', svg: 'image/svg+xml' }
    if (!mimeByExtension[extension]) return toast.error('Choose a PNG, JPG, or SVG image.')
    if (file.size > LIMIT) return toast.error('Logo must be smaller than 900 KB.')
    try {
      const logo_data_url = await readFile(file)
      const encodedMime = /^data:([^;]+);base64,/.exec(logo_data_url)?.[1]
      if (encodedMime !== mimeByExtension[extension]) return toast.error('The file type does not match its extension.')
      setBrand((current) => ({ ...current, logo_data_url }))
    } catch (error) { toast.error(error.message) }
  }

  const save = async () => {
    setSaving(true)
    try {
      const { data } = await api.put('/api/brand', brand)
      setBrand(data); setSaved(data)
      window.dispatchEvent(new CustomEvent('store-brand-update', { detail: data }))
      toast.success('Brand settings saved.')
    } catch (error) { toast.error(error?.response?.data?.detail || 'Could not save brand settings.') }
    finally { setSaving(false) }
  }

  const discard = () => setBrand(saved)

  return <div className="brand-settings-page">
    <header className="appearance-heading">
      <div><h1>My Brand</h1><p>Set the name and logo shoppers see across your store.</p></div>
      <div className="appearance-actions"><button type="button" className="btn-secondary" onClick={discard} disabled={saving || loading}>Discard changes</button><button type="button" className="btn-primary" onClick={save} disabled={saving || loading || !brand.name.trim()}>{saving ? 'Saving…' : 'Save brand'}</button></div>
    </header>
    {loading ? <ListSkeleton /> : <section className="brand-settings-card">
      <label className="brand-field">Brand name<input type="text" maxLength={80} value={brand.name} onChange={(event) => setBrand((current) => ({ ...current, name: event.target.value }))} placeholder="Your store name" /></label>
      <div className="brand-logo-row">
        <div><h2>Logo</h2><p>PNG, JPG, or SVG · up to 900 KB</p></div>
        <div className="brand-logo-preview" aria-label="Brand preview">
          {brand.logo_data_url ? <img src={brand.logo_data_url} alt={`${brand.name || 'Brand'} logo preview`} /> : <span>{brand.name || 'Your brand name'}</span>}
        </div>
      </div>
      <div className="brand-logo-actions">
        <label className="btn-secondary brand-upload">Upload logo<input type="file" accept=".png,.jpg,.jpeg,.svg,image/png,image/jpeg,image/svg+xml" onChange={chooseLogo} /></label>
        {brand.logo_data_url && <button type="button" className="btn-ghost" onClick={() => setBrand((current) => ({ ...current, logo_data_url: null }))}>Remove logo</button>}
      </div>
      <p className="brand-note">Without a logo, your brand name appears as a clean typography wordmark.</p>
    </section>}
  </div>
}
