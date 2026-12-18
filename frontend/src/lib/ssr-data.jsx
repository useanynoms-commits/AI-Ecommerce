import { createContext, useContext } from 'react'

const SsrDataContext = createContext(null)

export function SsrDataProvider({ value, children }) {
  return <SsrDataContext.Provider value={value}>{children}</SsrDataContext.Provider>
}

export function useSsrData() {
  return useContext(SsrDataContext)
}
