import { createContext, useContext, useEffect, useState } from 'react'

const DEFAULT_BRAND = { name: 'E-Commerce', logo_data_url: null }
const BrandContext = createContext(DEFAULT_BRAND)

export function BrandProvider({ initialBrand = DEFAULT_BRAND, children }) {
  const [brand, setBrand] = useState(initialBrand)
  useEffect(() => {
    const update = (event) => setBrand({ ...DEFAULT_BRAND, ...event.detail })
    window.addEventListener('store-brand-update', update)
    return () => window.removeEventListener('store-brand-update', update)
  }, [])
  return <BrandContext.Provider value={brand}>{children}</BrandContext.Provider>
}

export function useBrand() {
  return useContext(BrandContext)
}
